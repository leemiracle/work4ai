<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-Math · page 6 Usage Guide · fetched 2026-11-18 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides practical instructions for using the Qwen2.5-Math models to solve mathematical problems. It covers installation, inference with various frameworks, and guidance on choosing the appropriate model and reasoning approach for your use case. For information about the model family and their capabilities, see [Model Family](#2), and for details on evaluation methods, see [Evaluation Framework](#5).

## Installation and Setup

To use Qwen2.5-Math models, you need to have the following requirements:

- Python 3.8 or higher
- `transformers` library version 4.37.0 or higher (mandatory requirement)

You can install the required packages with:

```bash
pip install transformers>=4.37.0
```

For the mathematical reward model, you'll also need to set `trust_remote_code=True` when loading the model.

Sources: [README.md:37-47]()

## Model Selection

When using Qwen2.5-Math, you need to select the appropriate model based on your computational resources and use case.

### Model Types

Qwen2.5-Math offers two types of models:

1. **Base Models**: These are better suited for few-shot inference and as starting points for fine-tuning.
   - Qwen2.5-Math-1.5B
   - Qwen2.5-Math-7B
   - Qwen2.5-Math-72B

2. **Instruction-tuned Models**: These are optimized for direct interaction with zero-shot inference.
   - Qwen2.5-Math-1.5B-Instruct
   - Qwen2.5-Math-7B-Instruct
   - Qwen2.5-Math-72B-Instruct

3. **Reward Model**: Used for evaluation and ranking multiple solutions.
   - Qwen2.5-Math-RM-72B

### Model Inference Architecture

```mermaid
flowchart TD
    A["User Input"] --> B["Model Selection"]
    
    B --> C["Base Models"]
    B --> D["Instruction-tuned Models"]
    
    C --> E["Few-shot Prompting"]
    D --> F["Zero-shot Prompting"]
    
    E --> G["Reasoning Approach"]
    F --> G
    
    G --> H["Chain-of-Thought (CoT)"]
    G --> I["Tool-integrated Reasoning (TIR)"]
    
    H --> J["Response Generation"]
    I --> J
    
    style A stroke-width:2px
    style B stroke-width:2px
    style G stroke-width:2px
```

Sources: [README.md:51-56]()

## Reasoning Approaches

Qwen2.5-Math models support two main reasoning approaches:

1. **Chain-of-Thought (CoT)**: The model performs step-by-step reasoning in natural language to solve math problems.
   - Best for problems that require logical deduction and can be solved through verbal reasoning
   - More interpretable for humans
   - Specified with system prompt: "Please reason step by step, and put your final answer within \\boxed{}."

2. **Tool-integrated Reasoning (TIR)**: The model leverages external tools like Python interpreters to solve problems.
   - Best for problems involving complex calculations, equations, or symbolic manipulation
   - More accurate for problems requiring precise computation
   - Specified with system prompt: "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}."

### Reasoning Flow Comparison

```mermaid
flowchart LR
    subgraph "CoT"
        A1["Math Problem"] --> B1["Natural Language Reasoning"]
        B1 --> C1["Step-by-Step Solution"]
        C1 --> D1["Final Answer"]
    end
    
    subgraph "TIR"
        A2["Math Problem"] --> B2["Problem Analysis"]
        B2 --> C2["Python Code Generation"]
        C2 --> D2["Code Execution"]
        D2 --> E2["Final Answer"]
    end
    
    style A1 stroke-width:1px
    style A2 stroke-width:1px
    style D1 stroke-width:1px
    style E2 stroke-width:1px
```

Sources: [README.md:78-87]()

## Inference with Transformers

### Basic Inference with Instruction-tuned Models

Here's how to use the instruction-tuned models with Hugging Face Transformers:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Select model size based on your resources
model_name = "Qwen/Qwen2.5-Math-7B-Instruct"  # Available sizes: 1.5B, 7B, 72B
device = "cuda"  # The device to load the model onto

# Load model and tokenizer
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Prepare your math problem
prompt = "Find the value of $x$ that satisfies the equation $4x+5 = 6x+7$."

# Create messages with the desired reasoning approach
# For Chain-of-Thought reasoning:
messages = [
    {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
    {"role": "user", "content": prompt}
]

# Apply chat template and generate response
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)
model_inputs = tokenizer([text], return_tensors="pt").to(device)

# Generate response
generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=512
)
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
]

# Decode the response
response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
print(response)
```

For Tool-integrated Reasoning, simply change the system prompt to:

```python
messages = [
    {"role": "system", "content": "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}."},
    {"role": "user", "content": prompt}
]
```

Note: For 72B models, you may need multiple GPUs:

```python
# For 72B models
export CUDA_VISIBLE_DEVICES="0,1,2,3"  # Use multiple GPUs
model_name = "Qwen/Qwen2.5-Math-72B-Instruct"
```

Sources: [README.md:58-105]()

### Generation Parameters

For optimal results with Qwen2.5-Math-Instruct models when using sampling strategies like majority voting (Maj@k) or reward model ranking (RM@k), use the following generation parameters:

```python
# For Qwen2.5-Math-Instruct models
generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=512,
    temperature=0.7,  # Lower than the default
    top_p=0.8,        # Lower than the default
    num_return_sequences=8  # For maj@8 or RM@8
)
```

Note that these parameters differ from those recommended for Qwen2-Math-Instruct models, which use `temperature=1.0` and `top_p=0.9`.

Sources: [README.md:110-112]()

### Using the Reward Model

The mathematical reward model, Qwen2.5-Math-RM-72B, can be used to rank multiple solutions generated with different sampling parameters. Here's how to use it:

```python
import torch
from transformers import AutoModel, AutoTokenizer

model_name = "Qwen/Qwen2.5-Math-RM-72B"
device = "auto"  # The device to load the model onto

# Load the reward model with trust_remote_code
model = AutoModel.from_pretrained(
    model_name, 
    device_map=device, 
    torch_dtype=torch.bfloat16,
    trust_remote_code=True,
).eval()

tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)

# Prepare a conversation with a math problem and solution
chat = [
    {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
    {"role": "user", "content": "Janet's ducks lay 16 eggs per day. She eats three for breakfast every morning and bakes muffins for her friends every day with four. She sells the remainder at the farmers' market daily for $2 per fresh duck egg. How much in dollars does she make every day at the farmers' market?"},
    {"role": "assistant", "content": "To determine how much Janet makes from selling the duck eggs at the farmers' market, we need to follow these steps:\n\n1. Calculate the total number of eggs laid by the ducks each day.\n2. Determine how many eggs Janet eats and bakes for herself each day.\n3. Find out how many eggs are left to be sold.\n4. Calculate the revenue from selling the remaining eggs at $2 per egg.\n\nLet's start with the first step:\n\n1. Janet's ducks lay 16 eggs per day.\n\nNext, we calculate how many eggs Janet eats and bakes for herself each day:\n\n2. Janet eats 3 eggs for breakfast every morning.\n3. Janet bakes 4 eggs for her friends every day.\n\nSo, the total number of eggs Janet eats and bakes for herself each day is:\n\\[ 3 + 4 = 7 \\text{ eggs} \\]\n\nNow, we find out how many eggs are left to be sold:\n\\[ 16 - 7 = 9 \\text{ eggs} \\]\n\nFinally, we calculate the revenue from selling the remaining eggs at $2 per egg:\n\\[ 9 \\times 2 = 18 \\text{ dollars} \\]\n\nTherefore, Janet makes \\boxed{18} dollars every day at the farmers' market."}
]

# Convert the conversation to the format expected by the model
conversation_str = tokenizer.apply_chat_template(
    chat, 
    tokenize=False, 
    add_generation_prompt=False
)

# Encode the conversation
input_ids = tokenizer.encode(
    conversation_str, 
    return_tensors="pt", 
    add_special_tokens=False
).to(model.device)

# Get the reward score
outputs = model(input_ids=input_ids)
print(outputs[0])  # This will output the reward score
```

To implement RM@k, you would:
1. Generate k different solutions for a problem using the instruction model
2. Score each solution with the reward model
3. Select the solution with the highest score

Sources: [README.md:107-150]()

## Inference Pipeline

The following diagram shows the complete inference pipeline for using Qwen2.5-Math models:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    participant RewardModel as "Qwen2.5-Math-RM-72B (Optional)"
    
    User->>Tokenizer: Create problem prompt
    Tokenizer->>Tokenizer: apply_chat_template()
    Tokenizer->>Model: Tokenized input
    
    alt Single Generation (Greedy)
        Model->>Model: generate(temperature=0, top_p=1)
        Model->>Tokenizer: Generated token IDs
        Tokenizer->>User: Single solution
    else Multiple Generations (Maj@k or RM@k)
        Model->>Model: generate(temperature=0.7, top_p=0.8, num_return_sequences=k)
        Model->>Tokenizer: k sets of generated token IDs
        Tokenizer->>User: k different solutions
        
        opt If using RM@k
            User->>RewardModel: Send k solutions for scoring
            RewardModel->>User: Return scores for each solution
            User->>User: Select solution with highest score
        end
        
        opt If using Maj@k
            User->>User: Group similar answers
            User->>User: Select most common answer
        end
    end
    
    Note over User,RewardModel: Final answer is obtained from the boxed content in the solution
```

Sources: [README.md:62-150]()

## Inference with ModelScope

ModelScope is recommended for users in mainland China as it helps solve issues with downloading checkpoints. The usage pattern is similar to Hugging Face Transformers but uses ModelScope's `snapshot_download` function to reliably download the model:

```python
from modelscope import snapshot_download, AutoModelForCausalLM, AutoTokenizer
import torch

# Download the model
model_dir = snapshot_download('qwen/Qwen2.5-Math-7B-Instruct')

# Load the model and tokenizer
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map='auto',
    torch_dtype=torch.bfloat16,
    trust_remote_code=True
)

# The rest of the inference code is the same as with Hugging Face Transformers
```

Sources: [README.md:152-153]()

## Local Demo with Qwen-Agent

For an interactive experience with the Tool-integrated Reasoning (TIR) capabilities of Qwen2.5-Math, you can use the Qwen-Agent project. This allows you to run code locally and see how the model integrates with tools:

1. Clone the Qwen-Agent repository:
```bash
git clone https://github.com/QwenLM/Qwen-Agent.git
cd Qwen-Agent
```

2. Follow the installation instructions in the Qwen-Agent repository

3. Configure the demo to use a Qwen2.5-Math model and the TIR system prompt

The Qwen-Agent provides a user interface where you can input math problems and see how the model uses Python code execution to solve them.

Sources: [README.md:155-157]()

## Advanced Usage

### Sampling Strategies for Improved Accuracy

Qwen2.5-Math supports three main sampling strategies, each with its own trade-offs:

1. **Greedy Decoding**: Generates a single deterministic output by always selecting the most probable token.
   - Fastest method
   - Less accurate on complex problems
   - Suitable for simple or well-defined problems

2. **Majority Voting (Maj@k)**: Generates k different solutions and selects the most common answer.
   - Requires generating k solutions (typically k=8)
   - More accurate than greedy decoding
   - Suitable for problems with a clear consensus answer

3. **Reward Model Ranking (RM@k)**: Generates k different solutions, scores them with the reward model, and selects the highest-scoring solution.
   - Requires both the main model and the reward model
   - Most accurate method
   - Suitable for complex problems where quality varies among solutions

#### Sampling Strategy Comparison

```mermaid
graph TD
    A["Input Math Problem"] --> B["Generate Solutions"]
    
    B --> C["Greedy (1 solution)"]
    B --> D["Maj@k (k solutions)"]
    B --> E["RM@k (k solutions)"]
    
    C --> F["Single Output"]
    
    D --> G["Group Similar Answers"]
    G --> H["Select Most Common Answer"]
    
    E --> I["Score Each Solution with RM"]
    I --> J["Select Highest-Scoring Solution"]
    
    F --> K["Final Answer"]
    H --> K
    J --> K
    
    style A stroke-width:2px
    style B stroke-width:2px
    style K stroke-width:2px
```

### Resource Requirements

The model size and inference strategy you choose will depend on your available computational resources:

| Model | Parameters | Min. GPU Memory (FP16) | Recommended GPUs | Suggested Batch Size |
|-------|------------|------------------------|------------------|----------------------|
| Qwen2.5-Math-1.5B-Instruct | 1.5B | 3GB | Single GPU | 1-8 |
| Qwen2.5-Math-7B-Instruct | 7B | 14GB | Single GPU | 1-4 |
| Qwen2.5-Math-72B-Instruct | 72B | 150GB | Multiple GPUs | 1 |
| Qwen2.5-Math-RM-72B | 72B | 150GB | Multiple GPUs | 1 |

For the 72B models, you'll typically need to distribute the model across multiple GPUs:

```bash
export CUDA_VISIBLE_DEVICES="0,1,2,3"  # Use multiple GPUs
```

Sources: [README.md:47](), [README.md:244-248]()

## Troubleshooting and Tips

1. **Answer Extraction**: Models are trained to format their final answers within `\boxed{}`. You can extract the answer using a simple regex pattern:
   ```python
   import re
   answer_match = re.search(r'\\boxed\{(.*?)\}', response)
   if answer_match:
       answer = answer_match.group(1)
   ```

2. **Version Compatibility**: Ensure you're using `transformers>=4.37.0` as earlier versions don't support Qwen2 codes.

3. **Memory Issues**: If you encounter out-of-memory errors:
   - Try a smaller model variant (1.5B or 7B instead of 72B)
   - Reduce batch size
   - Use `device_map="auto"` to let the library handle memory allocation
   - Consider quantization (8-bit or 4-bit) for reduced memory usage

4. **Chinese vs. English Problems**: Qwen2.5-Math supports both Chinese and English math problems with the same prompting approach. No special handling is needed to switch between languages.

Sources: [README.md:26](), [README.md:37-45]()

---

