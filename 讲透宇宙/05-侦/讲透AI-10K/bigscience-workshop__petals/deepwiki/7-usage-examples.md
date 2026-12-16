<!-- source: DeepWiki mcp.deepwiki.com · repo bigscience-workshop/petals · page 7 Usage Examples · fetched 2026-11-19 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prompt-tuning-personachat.ipynb](examples/prompt-tuning-personachat.ipynb)
- [examples/prompt-tuning-sst2.ipynb](examples/prompt-tuning-sst2.ipynb)
- [src/petals/client/remote_generation.py](src/petals/client/remote_generation.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_full_model.py](tests/test_full_model.py)
- [tests/test_priority_pool.py](tests/test_priority_pool.py)

</details>



This page provides practical examples of how to use Petals for both inference and fine-tuning of large language models in a distributed manner. These examples will help you quickly get started with leveraging Petals for various natural language processing tasks. For information about system architecture, see [System Architecture](#2).

## Basic Inference

The most basic usage of Petals involves loading a distributed model and using it for inference:

```python
from transformers import AutoTokenizer
from petals import AutoDistributedModelForCausalLM

# Choose any model available at https://health.petals.dev
model_name = "meta-llama/Meta-Llama-3.1-405B-Instruct"

# Connect to a distributed network hosting model layers
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoDistributedModelForCausalLM.from_pretrained(model_name)

# Run the model as if it were on your computer
inputs = tokenizer("A cat sat", return_tensors="pt")["input_ids"]
outputs = model.generate(inputs, max_new_tokens=5)
print(tokenizer.decode(outputs[0]))  # A cat sat on a mat...
```

The `AutoDistributedModelForCausalLM` class is the main entry point for using Petals. It automatically connects to a distributed network of Petals servers hosting the model blocks.

Sources: [README.md:13-28]()

## Text Generation Flow

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "AutoDistributedModelForCausalLM" as Model
    participant "RemoteSequential" as RemoteSeq
    participant "DHT (Distributed Hash Table)" as DHT
    participant "Servers" as Servers
    
    Client->>Model: from_pretrained(model_name)
    Model->>RemoteSeq: Initialize
    RemoteSeq->>DHT: Query for servers hosting model blocks
    DHT-->>RemoteSeq: Return server addresses
    Client->>Model: generate(inputs, max_new_tokens=5)
    
    loop For each token
        Model->>RemoteSeq: Forward pass through layers
        RemoteSeq->>Servers: Request forward pass through remote blocks
        Servers-->>RemoteSeq: Return intermediate outputs
        RemoteSeq-->>Model: Aggregate results
        Model->>Model: Sample next token
    end
    
    Model-->>Client: Return generated text
```

Sources: [README.md:13-28](), [tests/test_full_model.py:80-94]()

## Generation Parameters

Petals supports the same generation parameters as Hugging Face Transformers, including:

| Parameter | Description | Example Value |
|-----------|-------------|--------------|
| `max_new_tokens` | Maximum number of tokens to generate | 5, 10, 50 |
| `do_sample` | Whether to use sampling | True, False |
| `temperature` | Sampling temperature (higher = more random) | 0.6, 1.0, 1.5 |
| `top_k` | Sample from top k most probable tokens | 50, 100 |
| `top_p` | Sample from tokens with cumulative probability < top_p | 0.9, 0.95 |
| `repetition_penalty` | Penalize repeated tokens | 1.2 |
| `num_beams` | Number of beams for beam search | 5 |

Example of using sampling parameters:

```python
# With sampling
outputs = model.generate(
    inputs,
    max_new_tokens=20,
    do_sample=True,
    temperature=0.7,
    top_k=50,
    top_p=0.95
)

# Greedy decoding (no sampling)
outputs = model.generate(
    inputs,
    max_new_tokens=20,
    do_sample=False
)
```

Sources: [tests/test_full_model.py:96-142]()

## Inference Sessions

For interactive generation or chat applications, it's more efficient to use an inference session. This allows the model to retain its attention cache across multiple generation calls:

```python
# Create an inference session with maximum sequence length
with model.inference_session(max_length=512) as session:
    # Initial prompt
    inputs = tokenizer("User: Tell me about quantum physics\nAssistant:", return_tensors="pt")["input_ids"]
    
    # Generate the first response
    outputs = model.generate(inputs, max_new_tokens=100, session=session)
    print(tokenizer.decode(outputs[0]))
    
    # Continue the conversation with new input
    new_inputs = tokenizer("\nUser: How does it relate to classical physics?\nAssistant:", return_tensors="pt")["input_ids"]
    outputs = model.generate(new_inputs, max_new_tokens=100, session=session)
    print(tokenizer.decode(outputs[0]))
```

The session maintains the attention state across multiple calls, making generation much more efficient than processing the entire context from scratch each time.

```mermaid
flowchart TB
    subgraph "Inefficient Approach (Without Sessions)"
        A1["Initial Prompt"] --> B1["Process all tokens through all servers"]
        B1 --> C1["Generate first token"]
        C1 --> D1["New Prompt = Initial Prompt + first token"]
        D1 --> E1["Process all tokens through all servers"]
        E1 --> F1["Generate second token"]
    end
    
    subgraph "Efficient Approach (With Sessions)"
        A2["Initial Prompt"] --> B2["Process all tokens through all servers"]
        B2 --> C2["Generate first token"]
        C2 --> D2["Process only new token using cached attention state"]
        D2 --> E2["Generate second token"]
    end
```

Sources: [src/petals/client/remote_generation.py:56-149](), [tests/test_full_model.py:80-94]()

## Multi-Call Generation

You can also generate tokens incrementally by making multiple calls to `.generate()` within a single inference session. This is useful for interactive applications where you want to display tokens as they're generated:

```python
with model.inference_session(max_length=512) as session:
    # First call with initial input
    inputs = tokenizer("A cat sat", return_tensors="pt")["input_ids"]
    outputs = model.generate(inputs, max_new_tokens=1, session=session)
    print(tokenizer.decode(outputs[0][-1:]), end="")  # Print just the new token
    
    # Subsequent calls with None as input
    for _ in range(20):
        outputs = model.generate(None, max_new_tokens=1, session=session)
        print(tokenizer.decode(outputs[0][-1:]), end="")  # Print just the new token
```

This approach lets you generate tokens one by one while maintaining the efficiency of a shared attention cache.

Sources: [src/petals/client/remote_generation.py:83-149](), [examples/prompt-tuning-personachat.ipynb:283-302]()

## Prompt Tuning Examples

Petals supports Parameter-Efficient Fine-Tuning (PEFT) techniques, especially prompt tuning. Prompt tuning involves training a small set of continuous prompt tokens while keeping the rest of the model frozen.

```mermaid
flowchart LR
    subgraph "Prompt Tuning Architecture"
        P["Learnable Prompt Tokens"] --> M["Frozen Pre-trained Model"]
        I["Input Tokens"] --> M
        M --> O["Output"]
    end
    
    subgraph "Flow"
        T1["1. Initialize prompt tokens"] --> T2["2. Pass input + prompt through model"]
        T2 --> T3["3. Calculate loss"]
        T3 --> T4["4. Update only prompt tokens"]
        T4 --> T2
    end
```

Sources: [examples/prompt-tuning-sst2.ipynb:1-124](), [examples/prompt-tuning-personachat.ipynb:1-124]()

### Text Classification Example

This example shows how to fine-tune a LLaMA model for sentiment classification on the Stanford Sentiment Treebank (SST-2) dataset:

```python
from transformers import LlamaTokenizer, get_scheduler
from petals import DistributedLlamaForSequenceClassification
from datasets import load_dataset
from torch.optim import AdamW
from torch.utils.data import DataLoader

# Load model and tokenizer
model_name = "enoch/llama-65b-hf"
tokenizer = LlamaTokenizer.from_pretrained(model_name)
tokenizer.pad_token = tokenizer.unk_token

# Initialize model with prompt tuning configuration
model = DistributedLlamaForSequenceClassification.from_pretrained(
    model_name,
    pre_seq_len=8,  # Number of learnable prefix tokens
    tuning_mode='ptune'  # Use prompt tuning
).to('cuda')

# Load and preprocess SST-2 dataset
dataset = load_dataset("glue", "sst2")
tokenized_datasets = dataset.map(lambda examples: tokenizer(
    examples["sentence"], padding='max_length', truncation=True, return_token_type_ids=False
), batched=True)

# Create data loaders
train_dataloader = DataLoader(
    tokenized_datasets["train"].remove_columns(["sentence", "idx"]),
    batch_size=32, shuffle=True
)

# Initialize optimizer and scheduler
optimizer = AdamW(model.parameters(), lr=1e-2)
lr_scheduler = get_scheduler(
    "linear", optimizer, num_warmup_steps=0, 
    num_training_steps=len(train_dataloader) * 3
)

# Training loop
for epoch in range(3):
    model.train()
    for batch in train_dataloader:
        batch = {k: v.to('cuda') for k, v in batch.items()}
        outputs = model(**batch)
        loss = outputs.loss
        loss.backward()
        optimizer.step()
        lr_scheduler.step()
        optimizer.zero_grad()
```

The model learns to classify text sentiment by tuning only the prompt tokens, not the entire model.

Sources: [examples/prompt-tuning-sst2.ipynb:121-320]()

### Chatbot Example

This example demonstrates fine-tuning BLOOM to create a personalized chatbot using the Personachat dataset:

```python
from transformers import BloomTokenizerFast, get_scheduler
from petals import DistributedBloomForCausalLM
from datasets import load_dataset
from torch.optim import AdamW
from torch.utils.data import DataLoader

# Load model and tokenizer
model_name = "bigscience/bloom-7b1-petals"
tokenizer = BloomTokenizerFast.from_pretrained(model_name)
tokenizer.pad_token = tokenizer.unk_token

# Initialize model with prompt tuning configuration
model = DistributedBloomForCausalLM.from_pretrained(
    model_name,
    pre_seq_len=16,  # Number of learnable prefix tokens
    tuning_mode='ptune'  # Use prompt tuning
).to('cuda')

# Load and preprocess Personachat dataset
dataset = load_dataset("bavard/personachat_truecased")

# Create data loaders and preprocess data
# (See notebook for full preprocessing details)

# Initialize optimizer
optimizer = AdamW(model.parameters(), lr=1e-2)
lr_scheduler = get_scheduler(
    "linear", optimizer, num_warmup_steps=0, 
    num_training_steps=len(train_dataloader)
)

# Training loop
for batch in train_dataloader:
    batch = {k: v.to('cuda') for k, v in batch.items()}
    model.train()
    outputs = model(**batch)
    loss = outputs.loss
    loss.backward()
    optimizer.step()
    lr_scheduler.step()
    optimizer.zero_grad()
```

After training, you can use the model for interactive chat:

```python
with model.inference_session(max_length=512) as sess:
    while True:
        user_input = input("User: ")
        inputs = tokenizer(f"{user_input}\n-----\n", return_tensors='pt').to('cuda')
        
        # Generate response token by token
        while True:
            outputs = model.generate(
                inputs if inputs is not None else None,
                temperature=0.6,
                do_sample=True,
                top_k=100,
                max_new_tokens=1,
                session=sess
            )
            new_token = tokenizer.decode(outputs[0, -1:])
            print(new_token, end="", flush=True)
            if new_token == "\n":
                break
            inputs = None  # Only provide input for the first generate call
```

This implementation demonstrates token-by-token generation, which allows for displaying the model's response incrementally.

Sources: [examples/prompt-tuning-personachat.ipynb:125-302]()

## Advanced Usage and Optimization

### Choosing Server Selection Strategy

When connecting to a distributed network, you can specify a strategy for selecting servers:

```python
from petals import AutoDistributedModelForCausalLM

# For lowest latency (prioritize closest servers)
model = AutoDistributedModelForCausalLM.from_pretrained(
    "bigscience/bloom-petals",
    sequence_manager_config={"routing_strategy": "min_latency"}
)

# For maximum throughput (distribute load across more servers)
model = AutoDistributedModelForCausalLM.from_pretrained(
    "bigscience/bloom-petals",
    sequence_manager_config={"routing_strategy": "max_throughput"}
)
```

The `min_latency` strategy prioritizes faster response times by selecting the nearest servers, while `max_throughput` focuses on handling larger batches by distributing them across more servers.

```mermaid
flowchart TD
    subgraph "Client"
        S["Sequence Manager"]
    end
    
    subgraph "min_latency strategy"
        S -->|"Prioritize"| N1["Nearest Server"]
        S -->|"If unavailable"| N2["Second Nearest"]
        S -->|"Last resort"| N3["Distant Server"]
    end
    
    subgraph "max_throughput strategy"
        S -->|"Distribute evenly"| T1["Server 1"]
        S -->|"Distribute evenly"| T2["Server 2"]
        S -->|"Distribute evenly"| T3["Server 3"]
    end
```

Sources: [README.md:85-88](), [tests/test_full_model.py:33-37]()

### Using Inference Session Contexts

You can create and manage inference sessions manually for more complex scenarios:

```python
# Create a session for a specific maximum length
session = model.inference_session(max_length=1024)

# Use the session for generating text
with session:
    # Initial generation
    outputs1 = model.generate(inputs1, max_new_tokens=10)
    
    # Process some data, then continue generation
    processed_data = process_function(outputs1)
    
    # Continue with another input in the same session
    outputs2 = model.generate(inputs2, max_new_tokens=10)
    
    # Sample a single token at a time for interactive use
    for _ in range(5):
        next_token = model.generate(None, max_new_tokens=1)
        print(tokenizer.decode(next_token[0, -1:]), end="")
```

This approach gives you fine-grained control over the inference session's lifecycle.

Sources: [src/petals/client/remote_generation.py:70-82](), [tests/test_full_model.py:167-175]()

## Connection to the Petals Architecture

The usage examples described on this page interact with several key components of the Petals system:

```mermaid
flowchart TD
    subgraph "Client-Side Components"
        ADM["AutoDistributedModelForCausalLM"]
        RS["RemoteSequential"]
        RSM["RemoteSequenceManager"]
        IS["InferenceSession"]
        RGM["RemoteGenerationMixin"]
    end
    
    subgraph "Server-Side Components"
        PS["Petals Server"]
        MC["ModuleContainer"]
        TB["TransformerBackend"]
        MCache["MemoryCache"]
    end
    
    subgraph "Infrastructure"
        DHT["Distributed Hash Table"]
    end
    
    U["User Code"] --> ADM
    ADM --> RS
    RS --> RSM
    RSM --> DHT
    DHT --> PS
    RS --> IS
    IS <--> PS
    
    PS --> MC
    MC --> TB
    TB --> MCache
    
    RGM --> ADM
    
    classDef main fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class ADM,RS,RSM,IS,PS,MC,TB,MCache,DHT main;
```

This diagram shows how user code interacts with Petals' main components:

1. `AutoDistributedModelForCausalLM` provides the main interface for users
2. `RemoteSequential` manages the sequence of remote model blocks 
3. `RemoteSequenceManager` handles routing and server discovery via the DHT
4. `InferenceSession` manages the remote attention states during generation
5. Server components handle the actual model block execution and caching

Sources: [README.md:85-95](), [src/petals/client/remote_generation.py:56-83]()

---

