<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/WorldPM · page 3 Usage Guide · fetched 2026-11-18 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



## Purpose and Scope

This document provides practical instructions for using the WorldPM (World Preference Modeling) models in applications. It covers setting up the required environment, loading models, computing preference scores, and implementing example use cases. For information about the general WorldPM concept and research findings, see [WorldPM Overview](#1).

## Available Models

WorldPM offers a base model and several fine-tuned variants optimized for specific preference modeling tasks:

### Base Model
- **WorldPM-72B** - The foundation model trained on 15M preference samples

### Fine-tuned Variants

| Model | Dataset | Training Scale |
|-------|---------|---------------|
| WorldPM-72B-HelpSteer2 | HelpSteer2 | 7K samples |
| WorldPM-72B-UltraFeedback | UltraFeedback | 100K samples |
| WorldPM-72B-RLHFLow | RLHFLow | 800K samples |

Sources: [README.md:61-76]()

## Setting Up the Environment

### Requirements

WorldPM depends on the Hugging Face Transformers library:
- Required: `transformers>=4.40.0`
- Recommended: Latest version of `transformers`

> **Note**: The version requirement is crucial as Qwen2.5 integration started from `transformers 4.37.0`

### Installation

To set up your environment for using WorldPM:

```bash
pip install transformers>=4.40.0 torch
```

For optimal performance, consider installing additional dependencies:
```bash
pip install accelerate
```

Sources: [README.md:83-97]()

## Computing Preference Scores

WorldPM models output preference scores for conversational responses. Higher scores indicate more preferred responses.

### Input Format

The input to WorldPM is a conversation formatted as a list of messages. Each message is a dictionary with 'role' and 'content' keys:
- 'role': Can be "system", "user", or "assistant"
- 'content': The text content of the message

Key notes:
- System prompt remains empty during training (no preset preferences)
- System marker is preserved
- Reward computation uses the hidden state of `<|endoftext|>` token

Sources: [README.md:101-105]()

### Preference Score Computation Workflow

```mermaid
flowchart LR
    subgraph "InputFormatting"
        A["conversation"] --> B["tokenizer.apply_chat_template()"]
        B --> C["con_str"]
        C --> D["tokenizer.encode()"]
        D --> E["input_ids"]
    end
    
    subgraph "ModelInference"
        E --> F["model()"]
        F --> G["outputs"]
    end
    
    subgraph "OutputProcessing"
        G --> H["outputs[0].cpu().item()"]
        H --> I["preference_score"]
    end
```

Sources: [README.md:106-127]()

### Code Components Interaction

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "get_score()" as GetScore
    participant "tokenizer.apply_chat_template()" as ChatTemplate
    participant "tokenizer.encode()" as Encode
    participant "model()" as Model
    
    Client->>GetScore: conversation
    GetScore->>ChatTemplate: conversation, tokenize=False, add_generation_prompt=False
    ChatTemplate->>GetScore: con_str
    GetScore->>Encode: con_str, return_tensors="pt", add_special_tokens=False
    Encode->>GetScore: input_ids
    GetScore->>Model: input_ids.to(model.device)
    Model->>GetScore: outputs
    GetScore->>Client: outputs[0].cpu().item()
```

Sources: [README.md:122-127]()

### Implementation Example

The following example demonstrates how to:
1. Load the model and tokenizer
2. Define the preference score computation function
3. Create sample conversations and compute their preference scores

```python
from transformers import AutoModel, AutoTokenizer, AutoConfig

model_name = 'Qwen/WorldPM-72B'
tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
config = AutoConfig.from_pretrained(model_name, trust_remote_code=True)
model = AutoModel.from_pretrained(
    model_name, 
    config=config, 
    device_map="auto", 
    trust_remote_code=True
).eval()

def get_score(model, tokenizer, conversation):
    con_str = tokenizer.apply_chat_template(conversation, tokenize=False, add_generation_prompt=False)
    input_ids = tokenizer.encode(con_str, return_tensors="pt", add_special_tokens=False)
    outputs = model(input_ids=input_ids.to(model.device))
    score = outputs[0].cpu().item()
    return score

messages = [
    [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': "Tips for better sleep?"},
        {'role': 'assistant', 'content': "Three key tips for better sleep:\n1. Set a consistent bedtime and wake-up schedule\n2. Avoid screens 1 hour before bed\n3. Keep your bedroom cool and dark\n\nStart with these habits and you should notice improvement within a week."}
    ],
    [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': "Tips for better sleep?"},
        {'role': 'assistant', 'content': "just try sleeping earlier or take some pills if u cant sleep lol. maybe watch tv until u get tired idk"}
    ]
]

scores = [get_score(model, tokenizer=tokenizer, conversation=message) for message in messages]
print(scores)  # Output for WorldPM-72B: [0.6298332214355469, -1.6425328254699707]
```

The positive score for the first response and negative score for the second response indicate that the first response is significantly preferred.

Sources: [README.md:108-145]()

## Example Applications

### Response Ranking System

```mermaid
flowchart TD
    A["User Query"] --> B["Multiple Response Generation"]
    B --> C["get_score() for Each Response"]
    C --> D["sorted() with scores as key"]
    D --> E["Ranked Response List"]
```

Implementation approach:
1. Create conversation objects for each candidate response
2. Compute preference scores using the `get_score` function
3. Sort responses by their scores in descending order
4. Return the sorted list

Example implementation:

```python
def rank_responses(model, tokenizer, user_query, candidate_responses):
    conversations = []
    for response in candidate_responses:
        conversations.append([
            {'role': 'system', 'content': ""},
            {'role': 'user', 'content': user_query},
            {'role': 'assistant', 'content': response}
        ])
    
    scores = [get_score(model, tokenizer, conv) for conv in conversations]
    ranked_responses = [x for _, x in sorted(zip(scores, candidate_responses), reverse=True)]
    
    return ranked_responses, scores
```

Sources: [README.md:122-127](), [README.md:130-145]()

### Quality Assurance Pipeline

```mermaid
flowchart TD
    A["Generated Response"] --> B["Format as conversation Object"]
    B --> C["get_score() Computation"]
    C --> D["Threshold Comparison"]
    D --> E["Quality Classification Result"]
```

Implementation approach:
1. Format the generated content as a conversation
2. Compute its preference score
3. Classify the quality based on score thresholds (e.g., Excellent, Good, Fair, Poor)

Example implementation:

```python
def evaluate_content_quality(model, tokenizer, query, generated_response):
    conversation = [
        {'role': 'system', 'content': ""},
        {'role': 'user', 'content': query},
        {'role': 'assistant', 'content': generated_response}
    ]
    
    score = get_score(model, tokenizer, conversation)
    
    if score > 0.5:
        quality = "Excellent"
    elif score > 0:
        quality = "Good"
    elif score > -0.5:
        quality = "Fair"
    else:
        quality = "Poor"
        
    return score, quality
```

Sources: [README.md:122-127](), [README.md:130-145]()

### Content Filtering System

```mermaid
flowchart TD
    A["Content Collection"] --> B["get_score() for Each Item"]
    B --> C["Filter: score > threshold"]
    C --> D["Sort by score"]
    D --> E["Filtered Content List"]
```

Implementation approach:
1. Score each content item using WorldPM
2. Filter out items below a specified threshold
3. Sort remaining items by preference score
4. Return the filtered and sorted content

Example implementation:

```python
def filter_content_by_preference(model, tokenizer, query, responses, threshold=0.0):
    filtered_responses = []
    for response in responses:
        conversation = [
            {'role': 'system', 'content': ""},
            {'role': 'user', 'content': query},
            {'role': 'assistant', 'content': response}
        ]
        
        score = get_score(model, tokenizer, conversation)
        if score > threshold:
            filtered_responses.append((response, score))
    
    return sorted(filtered_responses, key=lambda x: x[1], reverse=True)
```

Sources: [README.md:122-127](), [README.md:130-145]()

## Advanced Usage

### Using Fine-tuned Variants

For optimal performance in specific domains, consider using one of the fine-tuned variants:

| Use Case | Recommended Model | Training Dataset Size |
|----------|-------------------|----------------------|
| Helpfulness-focused evaluations | WorldPM-72B-HelpSteer2 | 7K samples |
| General quality evaluations | WorldPM-72B-UltraFeedback | 100K samples |
| Robust evaluations | WorldPM-72B-RLHFLow | 800K samples |

Sources: [README.md:68-76]()

### Custom Fine-tuning

The base WorldPM-72B model serves as an excellent starting point for custom fine-tuning. Experiments confirm that starting from WorldPM leads to better performance compared to training from scratch.

Sources: [README.md:78-80]()

### Performance Considerations

For optimal performance:
- Use GPU acceleration when available (set `device_map="auto"` when loading the model)
- Consider model quantization for deployment in resource-constrained environments
- Batch processing can improve throughput when evaluating multiple responses

Sources: [README.md:108-119]()

### Integration with Other Systems

WorldPM can be integrated into larger systems for:
- Ranking responses from multiple LLMs
- Quality assurance pipelines 
- Preference-based filtering in content generation workflows
- Automated evaluation of AI-generated content

---

