<!-- source: DeepWiki mcp.deepwiki.com · repo bigscience-workshop/petals · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.cfg](setup.cfg)
- [src/petals/__init__.py](src/petals/__init__.py)

</details>



Petals is a distributed system that enables running very large language models (LLMs) across multiple machines in a BitTorrent-style setup. This overview introduces the core concepts, architecture, and functionality of Petals, allowing users and developers to understand how the system makes multi-billion parameter models accessible on consumer hardware.

For more detailed information about installation and initial setup, see [Installation and Setup](#1.1). For explanations of specific terminology, see [Key Concepts and Terminology](#1.2).

## What is Petals?

Petals is a decentralized framework that allows running and fine-tuning large language models such as Llama 3.1 (up to 405B), Mixtral (8x22B), Falcon (40B+), and BLOOM (176B) by distributing the model layers across multiple machines. This approach eliminates the need for high-end hardware, making powerful AI accessible on regular computers.

```mermaid
graph TD
    subgraph "Petals at a Glance"
        A["User with<br>Regular Computer"] -->|"Uses"| B["Petals Client<br>Library"]
        B -->|"Connects to"| C["Distributed<br>Network"]
        D["Contributor 1<br>Hosting Blocks 1-3"] -->|"Joins"| C
        E["Contributor 2<br>Hosting Blocks 4-7"] -->|"Joins"| C
        F["Contributor 3<br>Hosting Blocks 8-10"] -->|"Joins"| C
        C -->|"Enables"| G["LLM Inference<br>& Fine-tuning"]
    end
```

Sources: [README.md:1-46](), [README.md:84-88]()

## Core Features

- **Distributed Inference**: Run very large language models by connecting to a network of peers hosting different parts of the model
- **Collaborative Computing**: Join a swarm of users sharing their GPU resources to collectively serve massive models
- **Fine-tuning Capabilities**: Employ parameter-efficient fine-tuning methods on large models
- **HuggingFace Integration**: Works with the Transformers library, providing a familiar interface for ML practitioners
- **Public and Private Deployment**: Use the public swarm for general purposes or create private swarms for sensitive data

Sources: [README.md:11-38](), [README.md:84-88]()

## System Architecture

Petals implements a decentralized architecture where large language models are split into blocks that can be distributed across multiple servers. These servers form a collaborative network, discovered through a Distributed Hash Table (DHT).

```mermaid
graph TD
    subgraph "Code Architecture Overview"
        Client["AutoDistributedModelForCausalLM"] -->|"Creates"| RemoteSeq["RemoteSequential"]
        RemoteSeq -->|"Manages"| SeqManager["RemoteSequenceManager"]
        SeqManager -->|"Queries"| DHT["Distributed Hash Table<br>(Peer Discovery)"]
        
        DHT -->|"Discovers"| Server["Server"]
        Server -->|"Creates"| ModuleContainer["ModuleContainer"]
        ModuleContainer -->|"Loads"| TransformerBackend["TransformerBackend"]
        TransformerBackend -->|"Processes"| ModelBlock["Model Block<br>(e.g., LlamaDecoderLayer)"]
        
        RemoteSeq -->|"Creates"| InfSession["InferenceSession"]
        InfSession -->|"Communicates with"| Server
        
        ModelBlock -->|"Uses"| MemoryCache["MemoryCache<br>(Attention States)"]
    end
```

Sources: [README.md:84-97]()

## Key Components

### Client-Side Components

| Component | Description |
|-----------|-------------|
| `AutoDistributedModelForCausalLM` | Main entry point that mimics HuggingFace's Transformers API |
| `RemoteSequential` | Manages sequence of model layers distributed across servers |
| `RemoteSequenceManager` | Handles routing and server discovery |
| `InferenceSession` | Manages state during model inference |
| `RemoteGenerationMixin` | Extends models with text generation capabilities |

Sources: [src/petals/__init__.py:15-17]()

### Server-Side Components

| Component | Description |
|-----------|-------------|
| `Server` | Main server class that hosts model blocks |
| `ModuleContainer` | Manages transformer blocks and their execution |
| `TransformerBackend` | Handles the execution of model blocks |
| `MemoryCache` | Optimizes memory usage by caching attention states |
| `BlockSelection` | Handles load balancing across the network |

Sources: [setup.cfg:35-52]()

## How It Works

When a user runs inference with Petals, the following sequence occurs:

1. The client queries the DHT to discover servers hosting different parts of the model
2. The `RemoteSequenceManager` determines the optimal routing path through the network
3. The input is processed sequentially through servers hosting different blocks
4. For text generation, attention caching is used to optimize subsequent token predictions

```mermaid
sequenceDiagram
    participant User
    participant Client as "Petals Client"
    participant DHT as "Distributed Hash Table"
    participant Server1 as "Server 1 (Blocks 1-3)"
    participant Server2 as "Server 2 (Blocks 4-6)"
    
    User->>Client: model.generate(inputs)
    Client->>DHT: Query for block locations
    DHT-->>Client: Server information
    Client->>Server1: Forward(input_ids)
    Server1->>Server1: Process through blocks 1-3
    Server1-->>Client: Intermediate output
    Client->>Server2: Forward(intermediate_output)
    Server2->>Server2: Process through blocks 4-6
    Server2-->>Client: Final output
    Client->>User: Generated text
```

Sources: [README.md:84-88](), [README.md:11-28]()

## Basic Usage

To use Petals for inference, users can import the necessary components from the library and interact with distributed models similar to regular HuggingFace models:

```python
from transformers import AutoTokenizer
from petals import AutoDistributedModelForCausalLM

# Connect to a distributed network hosting model layers
model_name = "meta-llama/Meta-Llama-3.1-405B-Instruct"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoDistributedModelForCausalLM.from_pretrained(model_name)

# Run the model as if it were on your computer
inputs = tokenizer("A cat sat", return_tensors="pt")["input_ids"]
outputs = model.generate(inputs, max_new_tokens=5)
print(tokenizer.decode(outputs[0]))
```

Sources: [README.md:13-28]()

## Hosting Model Blocks

To contribute to the Petals network, users can host model blocks on their GPUs:

```bash
# Install Petals
pip install git+https://github.com/bigscience-workshop/petals

# Run a server hosting part of a model
python -m petals.cli.run_server meta-llama/Meta-Llama-3.1-405B-Instruct
```

This adds capacity to the network and helps with the collaborative hosting of large models.

Sources: [README.md:40-82]()

## Performance and Limitations

Petals achieves reasonably interactive performance for inference tasks. Single-batch inference can reach up to 6 tokens/sec for Llama 2 (70B) and up to 4 tokens/sec for Falcon (180B), which is sufficient for interactive applications like chatbots.

While distributed inference is slower than running models on a single powerful machine, Petals makes these models accessible to users who don't have access to high-end hardware. It's particularly suitable for:

- Research and experimentation with large models
- Building interactive applications with large LLMs
- Fine-tuning large models for specific tasks

Sources: [README.md:84-88](), [README.md:117-119]()

## Privacy and Security Considerations

When using the public Petals swarm, data is processed across multiple machines owned by different people. For sensitive applications, users can set up private swarms among trusted parties. The system is designed to prevent code execution on hosting machines, maintaining security for those contributing their hardware.

Sources: [README.md:36-38](), [README.md:78-80]()

---

