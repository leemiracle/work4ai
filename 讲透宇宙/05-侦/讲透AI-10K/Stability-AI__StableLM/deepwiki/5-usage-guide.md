<!-- source: DeepWiki mcp.deepwiki.com · repo Stability-AI/StableLM · page 5 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides comprehensive instructions on using StableLM models for inference. It covers model selection, environment setup, basic and advanced usage patterns for different StableLM variants. For information about model architecture details, see [Model Architecture](#2) and for training information, see [Training Process](#3).

## Model Availability and Selection

```mermaid
flowchart TD
    Start["Select StableLM Model"]
    
    ModelSize{"Select by Size"}
    Start --> ModelSize
    
    Size3B["3B Parameters"]
    Size7B["7B Parameters"]
    Size13B["13B Parameters"]
    
    ModelSize --> Size3B
    ModelSize --> Size7B
    ModelSize --> Size13B
    
    Type3B{"Select by Type"}
    Type7B{"Select by Type"}
    Type13B{"Select by Type"}
    
    Size3B --> Type3B
    Size7B --> Type7B
    Size13B --> Type13B
    
    Base3B["Base Model\nstablelm-base-alpha-3b"]
    Tuned3B["Tuned Model\nstablelm-tuned-alpha-3b"]
    Alpha3Bv2["Alpha v2\nstablelm-base-alpha-3b-v2"]
    SLM3B4E1T["Multi-epoch\nstablelm-3b-4e1t"]
    
    Base7B["Base Model\nstablelm-base-alpha-7b"]
    Tuned7B["Tuned Model\nstablelm-tuned-alpha-7b"]
    Alpha7Bv2["Alpha v2\nstablelm-base-alpha-7b-v2"]
    
    StableVicuna["StableVicuna-13B"]
    
    Type3B --> Base3B
    Type3B --> Tuned3B
    Type3B --> Alpha3Bv2
    Type3B --> SLM3B4E1T
    
    Type7B --> Base7B
    Type7B --> Tuned7B
    Type7B --> Alpha7Bv2
    
    Type13B --> StableVicuna
    
    Use1["General text generation"]
    Use2["Conversational AI"]
    Use3["Improved general capabilities"]
    Use4["Highest performance 3B model"]
    
    Base3B --> Use1
    Base7B --> Use1
    
    Tuned3B --> Use2
    Tuned7B --> Use2
    StableVicuna --> Use2
    
    Alpha3Bv2 --> Use3
    Alpha7Bv2 --> Use3
    
    SLM3B4E1T --> Use4
```

Sources: [README.md:28-160]()

The table below summarizes the available models with their Hugging Face repository paths:

| Model Size | Model Type | Hugging Face Path | Best For |
|------------|------------|-------------------|----------|
| 3B | StableLM-3B-4E1T | stabilityai/stablelm-3b-4e1t | General text generation, best performing 3B model |
| 3B | StableLM-Base-Alpha | stabilityai/stablelm-base-alpha-3b | Base model for fine-tuning |
| 3B | StableLM-Tuned-Alpha | stabilityai/stablelm-tuned-alpha-3b | Conversational use cases |
| 3B | StableLM-Base-Alpha-v2 | stabilityai/stablelm-base-alpha-3b-v2 | Improved general capabilities |
| 7B | StableLM-Base-Alpha | stabilityai/stablelm-base-alpha-7b | Base model for fine-tuning |
| 7B | StableLM-Tuned-Alpha | stabilityai/stablelm-tuned-alpha-7b | Conversational use cases |
| 7B | StableLM-Base-Alpha-v2 | stabilityai/stablelm-base-alpha-7b-v2 | Improved general capabilities |
| 13B | StableVicuna | CarperAI/stable-vicuna-13b-delta | Conversational use cases (requires delta patching) |

## Basic Inference

StableLM models can be used through the Hugging Face Transformers library with minimal setup:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer
    participant Model
    participant Generator
    
    User->>Tokenizer: "Input prompt"
    Tokenizer->>Model: "Tokenized input IDs"
    Model->>Generator: "Generate with parameters"
    
    loop Token generation
        Generator->>Model: "Request next token logits"
        Model->>Generator: "Return token probabilities"
        Generator->>Generator: "Sample next token"
        Generator->>Generator: "Check stopping criteria"
    end
    
    Generator->>Tokenizer: "Generated token IDs"
    Tokenizer->>User: "Decoded text output"
```

Sources: [README.md:162-202]()

Basic usage example:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria, StoppingCriteriaList

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("stabilityai/stablelm-tuned-alpha-7b")
model = AutoModelForCausalLM.from_pretrained("stabilityai/stablelm-tuned-alpha-7b")
model.half().cuda()  # Convert to float16 and move to GPU

# Define stopping criteria
class StopOnTokens(StoppingCriteria):
    def __call__(self, input_ids, scores, **kwargs):
        stop_ids = [50278, 50279, 50277, 1, 0]
        return input_ids[0][-1] in stop_ids

# Create a prompt
prompt = "Write a short story about time travel:"

# Tokenize input
inputs = tokenizer(prompt, return_tensors="pt").to("cuda")

# Generate text
outputs = model.generate(
    **inputs,
    max_new_tokens=256,
    temperature=0.7,
    do_sample=True,
    stopping_criteria=StoppingCriteriaList([StopOnTokens()])
)

# Decode and print the output
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
```

## Prompt Formatting for Different Model Variants

Proper prompt formatting is crucial for optimal results, especially with conversation-tuned models:

```mermaid
graph TD
    subgraph "StableLM-Tuned-Alpha Prompt Structure"
        SystemPrompt["System Instructions\n<|SYSTEM|>..."]
        UserPrompt["User Query\n<|USER|>..."]
        AssistantPrompt["Assistant Response\n<|ASSISTANT|>"]
    end
    
    SystemPrompt -->|"Defines behavior"| UserPrompt
    UserPrompt -->|"Provides query"| AssistantPrompt
    AssistantPrompt -->|"Generation starts here"| Output["Generated Text"]
```

Sources: [README.md:168-202]()

### Base Models

When using base models (`stablelm-base-alpha-*`, `stablelm-3b-4e1t`), prompts can be provided directly:

```python
prompt = "Write a short story about artificial intelligence:"
```

### Tuned Models

Tuned models (`stablelm-tuned-alpha-*`) require a specific conversation format with system instructions:

```python
system_prompt = """<|SYSTEM|># StableLM Tuned (Alpha version)
- StableLM is a helpful and harmless open-source AI language model developed by StabilityAI.
- StableLM is excited to be able to help the user, but will refuse to do anything that could be considered harmful to the user.
- StableLM is more than just an information source, StableLM is also able to write poetry, short stories, and make jokes.
- StableLM will refuse to participate in anything that could harm a human.
"""

user_query = "What's your mood today?"
prompt = f"{system_prompt}<|USER|>{user_query}<|ASSISTANT|>"
```

## Generation Parameters

Fine-tune text generation with these key parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| max_new_tokens | Maximum number of new tokens to generate | 64-512 |
| temperature | Controls randomness (higher = more random) | 0.7-1.0 |
| do_sample | Whether to use sampling or greedy decoding | True |
| top_p | Nucleus sampling parameter | 0.8-0.95 |
| top_k | Top-k sampling parameter | 40-50 |
| repetition_penalty | Penalizes repeated tokens | 1.1-1.2 |

Example configuration:

```python
outputs = model.generate(
    **inputs,
    max_new_tokens=128,
    temperature=0.7,
    do_sample=True,
    top_p=0.9,
    top_k=40,
    repetition_penalty=1.1,
    stopping_criteria=StoppingCriteriaList([StopOnTokens()])
)
```

## Common Use Cases

### Conversational AI

For building a chatbot, use this implementation pattern:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria, StoppingCriteriaList

class StopOnTokens(StoppingCriteria):
    def __call__(self, input_ids, scores, **kwargs):
        stop_ids = [50278, 50279, 50277, 1, 0]
        return input_ids[0][-1] in stop_ids

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("stabilityai/stablelm-tuned-alpha-7b")
model = AutoModelForCausalLM.from_pretrained("stabilityai/stablelm-tuned-alpha-7b", 
                                            torch_dtype=torch.float16,
                                            device_map="auto")

# Initialize system prompt
system_prompt = """<|SYSTEM|># StableLM Tuned (Alpha version)
- StableLM is a helpful and harmless open-source AI language model developed by StabilityAI.
- StableLM is excited to be able to help the user, but will refuse to do anything that could be considered harmful to the user.
- StableLM is more than just an information source, StableLM is also able to write poetry, short stories, and make jokes.
- StableLM will refuse to participate in anything that could harm a human.
"""

# Maintain conversation history
conversation_history = ""
while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit", "bye"]:
        break
        
    # Format the prompt with conversation history
    prompt = f"{system_prompt}{conversation_history}<|USER|>{user_input}<|ASSISTANT|>"
    inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
    
    # Generate response
    outputs = model.generate(
        **inputs,
        max_new_tokens=512,
        temperature=0.7,
        do_sample=True,
        stopping_criteria=StoppingCriteriaList([StopOnTokens()])
    )
    
    # Extract the assistant's response
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    assistant_response = response.split("<|ASSISTANT|>")[-1].strip()
    print(f"Assistant: {assistant_response}")
    
    # Update conversation history
    conversation_history += f"<|USER|>{user_input}<|ASSISTANT|>{assistant_response}"
```

Sources: [README.md:168-202](), [README.md:211-240]()

### Creative Writing

For creative writing tasks (stories, poetry, etc.), consider:

1. Using higher temperature (0.8-0.9) for more creativity
2. Increasing max_new_tokens for longer outputs
3. Using a more descriptive prompt

Example for generating a fictional story:

```python
prompt = "Write a short story about a programmer who fell in love with a deep neural network:"
inputs = tokenizer(prompt, return_tensors="pt").to("cuda")

outputs = model.generate(
    **inputs,
    max_new_tokens=500,
    temperature=0.9,
    do_sample=True,
    top_p=0.92,
    repetition_penalty=1.1
)

story = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(story)
```

Sources: [README.md:269-337]()

### Code Generation

For code generation, use lower temperature settings:

```python
prompt = "Write a Python function that calculates the Fibonacci sequence up to n terms:"
inputs = tokenizer(prompt, return_tensors="pt").to("cuda")

outputs = model.generate(
    **inputs,
    max_new_tokens=200,
    temperature=0.2,  # Lower temperature for more precise code
    do_sample=True,
    top_p=0.95
)

code = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(code)
```

Sources: [README.md:372-393]()

## Troubleshooting

### Memory Issues

If you encounter CUDA out-of-memory errors:

1. Convert model to lower precision:
   ```python
   model = model.half()  # or model.to(dtype=torch.float16)
   ```

2. Use a smaller model variant (3B instead of 7B)

3. Use `device_map="auto"` for automatic model sharding:
   ```python
   model = AutoModelForCausalLM.from_pretrained("stabilityai/stablelm-tuned-alpha-7b", 
                                               device_map="auto")
   ```

4. Reduce generation parameters:
   ```python
   max_new_tokens=128  # Use smaller value
   ```

### Generation Quality Issues

If output quality is poor:

1. Adjust temperature (lower for more focused, higher for more creative outputs)
2. Try different prompt formulations
3. For conversational tasks, use tuned variants instead of base models
4. Ensure proper prompt formatting with special tokens for tuned models

## Model Limitations

StableLM models have several limitations to be aware of:

1. Base models may generate inappropriate content without proper prompt engineering
2. Context window is limited to 4096 tokens
3. Models can hallucinate or provide incorrect information
4. Performance may degrade with specialized domain knowledge

For known issues with specific tasks, see the failure modes section in the repository documentation [README.md:394-425]().

## License Information

When using StableLM models, be aware of their different licenses:

- Base model checkpoints: CC BY-SA-4.0 (allows commercial use with attribution)
- Fine-tuned checkpoints (Tuned-Alpha variants): CC BY-NC-SA-4.0 (non-commercial use only)
- StableVicuna: CC BY-NC-SA-4.0 (non-commercial use only)

For more detailed licensing information, see [License and Legal Information](#6).

Sources: [README.md:442-448]()

---

