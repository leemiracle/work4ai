# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.cfg](setup.cfg)
- [src/petals/__init__.py](src/petals/__init__.py)

</details>



This page provides detailed instructions for installing and configuring Petals, a distributed system for running large language models across multiple machines. This guide covers both client-side installation (for inference and fine-tuning) and server-side setup (for contributing GPU resources to the network). For information about the system architecture and key concepts, see [System Architecture](#2) and [Key Concepts and Terminology](#1.2).

## System Requirements

Before installing Petals, ensure your system meets the following requirements:

| Component | Client Requirements | Server Requirements |
|-----------|---------------------|---------------------|
| Python    | 3.8 - 3.11          | 3.8 - 3.11          |
| GPU       | Optional            | Recommended (NVIDIA/AMD/Apple) |
| RAM       | 8GB+ (16GB+ recommended) | 16GB+ (depends on model blocks) |
| Disk Space| 2GB+ for dependencies | 10GB+ (depends on model blocks) |
| Network   | Stable internet connection | Stable internet connection with public IP |

Sources: [setup.cfg:1-64](), [README.md:48-72]()

## Installation Diagram

```mermaid
flowchart TB
    Start["Start Installation"] --> NeedServer{"Need to run\na server?"}
    
    NeedServer -->|"No (Client only)"| InstallClient["Install Petals Client"]
    NeedServer -->|"Yes"| Platform{"Choose\nPlatform"}
    
    Platform -->|"Linux + Anaconda"| LinuxSetup["Setup PyTorch\nwith CUDA"]
    Platform -->|"Windows + WSL"| WindowsSetup["Follow WSL Guide"]
    Platform -->|"Docker"| DockerSetup["Run Docker Image"]
    Platform -->|"macOS + M1/M2"| MacSetup["Use Homebrew"]
    
    LinuxSetup --> InstallServer["Install Petals\nServer"]
    WindowsSetup --> InstallServer
    DockerSetup --> InstallServer
    MacSetup --> InstallServer
    
    InstallClient --> ChooseModel["Choose Model\n(e.g., Llama 3.1, Mixtral)"]
    InstallServer --> ConfigServer["Configure Server\n(model, blocks, etc.)"]
    
    ChooseModel --> RunClient["Run Client\nApplication"]
    ConfigServer --> RunServer["Run Server"]
```

Sources: [README.md:11-28](), [README.md:42-72]()

## Client Installation

To use Petals for inference or fine-tuning with large language models, you need to install the client package.

### Installation Methods

You can install Petals using pip:

```bash
pip install petals
```

For the latest development version, install directly from GitHub:

```bash
pip install git+https://github.com/bigscience-workshop/petals
```

Sources: [README.md:48-53](), [setup.cfg:30-53]()

### Dependencies

Petals has several key dependencies that will be automatically installed:

- PyTorch (>=1.12)
- Transformers (==4.43.1)
- Hivemind (for distributed computing)
- PEFT (for parameter-efficient fine-tuning)
- Other libraries for tensor parallelism and networking

Sources: [setup.cfg:34-52](), [src/petals/__init__.py:11-26]()

## Client Usage Diagram

```mermaid
graph LR
    subgraph "Client Application"
        App["Python Application"]
        App -->|"import"| PetalsClient["petals.AutoDistributedModelForCausalLM"]
        App -->|"import"| HFTokenizer["transformers.AutoTokenizer"]
    end
    
    subgraph "Remote Infrastructure"
        DHT["Distributed Hash Table"]
        Server1["Remote Server 1\n(Model Blocks)"]
        Server2["Remote Server 2\n(Model Blocks)"]
        Server3["Remote Server 3\n(Model Blocks)"]
    end
    
    PetalsClient -->|"from_pretrained()"| DHT
    DHT -->|"peer discovery"| Server1
    DHT -->|"peer discovery"| Server2
    DHT -->|"peer discovery"| Server3
    
    PetalsClient -->|"forward pass"| Server1
    Server1 -->|"intermediate output"| Server2
    Server2 -->|"intermediate output"| Server3
    Server3 -->|"final output"| PetalsClient
```

Sources: [README.md:13-28]()

### Basic Client Example

Here's a minimal example of using Petals for inference:

```python
from transformers import AutoTokenizer
from petals import AutoDistributedModelForCausalLM

# Choose a model available in the Petals network
model_name = "meta-llama/Meta-Llama-3.1-405B-Instruct"

# Connect to the distributed network
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoDistributedModelForCausalLM.from_pretrained(model_name)

# Generate text
inputs = tokenizer("A cat sat", return_tensors="pt")["input_ids"]
outputs = model.generate(inputs, max_new_tokens=5)
print(tokenizer.decode(outputs[0]))  # Result: A cat sat on a mat...
```

Sources: [README.md:13-28]()

## Server Setup

Running a server allows you to contribute GPU resources to the Petals network, helping to host model layers for others to use.

### Installation by Platform

#### Linux with Anaconda

```bash
# Set up PyTorch with CUDA
conda install pytorch pytorch-cuda=11.7 -c pytorch -c nvidia

# Install Petals
pip install git+https://github.com/bigscience-workshop/petals

# Run a server with Llama 3.1 (405B)
python -m petals.cli.run_server meta-llama/Meta-Llama-3.1-405B-Instruct
```

Sources: [README.md:48-54]()

#### Windows with WSL

For Windows users, you'll need to use Windows Subsystem for Linux (WSL). Follow the guide on the Wiki for detailed instructions:
[Run Petals server on Windows](https://github.com/bigscience-workshop/petals/wiki/Run-Petals-server-on-Windows)

Sources: [README.md:56-57]()

#### Docker

```bash
sudo docker run -p 31330:31330 --ipc host --gpus all --volume petals-cache:/cache --rm \
    learningathome/petals:main \
    python -m petals.cli.run_server --port 31330 meta-llama/Meta-Llama-3.1-405B-Instruct
```

Sources: [README.md:58-64]()

#### macOS with Apple M1/M2

```bash
brew install python
python3 -m pip install git+https://github.com/bigscience-workshop/petals
python3 -m petals.cli.run_server meta-llama/Meta-Llama-3.1-405B-Instruct
```

Sources: [README.md:66-72]()

## Server Configuration Diagram

```mermaid
graph TD
    subgraph "Server Setup Process"
        Install["Install Petals"] --> Auth["HuggingFace Authentication\n(if needed)"]
        Auth --> RunServer["Run Server\npetals.cli.run_server"]
        RunServer --> LoadModel["Load Model Blocks"]
        LoadModel --> ConnectDHT["Connect to DHT"]
        ConnectDHT --> ServeRequests["Process Client Requests"]
    end
    
    subgraph "Server Configuration Options"
        Config1["--port (31330)"]
        Config2["--block_indices (auto)"]
        Config3["--tensor_parallel_devices (all GPUs)"]
        Config4["--public_name (for recognition)"]
        Config5["--dht_prefix (swarm name)"]
    end
    
    RunServer --> Config1
    RunServer --> Config2
    RunServer --> Config3
    RunServer --> Config4
    RunServer --> Config5
```

Sources: [README.md:42-83]()

### Server Configuration Options

When running a server, you can customize its behavior with these parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--port` | Port to listen for incoming connections | 31330 |
| `--block_indices` | Specific model blocks to host | Auto-selected based on GPU memory |
| `--tensor_parallel_devices` | GPUs to use for hosting | All available GPUs |
| `--public_name` | Your name/handle to display on the network | None |
| `--dht_prefix` | Specify a different swarm (network) | Default public swarm |

Example with options:

```bash
python -m petals.cli.run_server \
    --port 31330 \
    --block_indices 0 1 2 3 \
    --tensor_parallel_devices 0 1 \
    --public_name "YourName" \
    --dht_prefix "custom_swarm" \
    meta-llama/Meta-Llama-3.1-405B-Instruct
```

Sources: [README.md:78-83]()

## Hugging Face Authentication

For models like Meta's Llama series that require authentication, you'll need to set up Hugging Face credentials:

1. Request access to the model (e.g., [Llama 3.1](https://huggingface.co/meta-llama/Meta-Llama-3.1-405B-Instruct))
2. Log in to Hugging Face CLI:
   ```bash
   huggingface-cli login
   ```
3. Enter your access token when prompted

This authentication is required for both client usage and server hosting of gated models.

Sources: [README.md:34-34](), [README.md:46-46]()

## Private Swarms

For sensitive data or custom deployments, you can set up a private swarm:

1. Choose a unique `--dht_prefix` value for your swarm
2. Run servers with this prefix value
3. Configure clients to use the same prefix

For more details, see the [Launch your own swarm](https://github.com/bigscience-workshop/petals/wiki/Launch-your-own-swarm) guide.

Sources: [README.md:36-36](), [README.md:114-114]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| "No blocks available" error | Check [health.petals.dev](https://health.petals.dev) to see if the model is available in the network |
| Authentication errors | Ensure you've run `huggingface-cli login` and have access to the model |
| CUDA out of memory | Try hosting fewer blocks or use `--block_indices` to specify specific blocks |
| Slow generation speed | Check your internet connection or try a different model |

For more troubleshooting information, check the [FAQ](https://github.com/bigscience-workshop/petals/wiki/FAQ:-Frequently-asked-questions).

Sources: [README.md:75-75](), [README.md:96-96]()

## Next Steps

After installation, you might want to explore:

- [Key Concepts and Terminology](#1.2) to understand the components of Petals
- [System Architecture](#2) for an overview of how Petals works
- [Client Components](#4) to learn about client-side features
- [Server Components](#3) to understand server-side operations

Sources: [README.md:99-116]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/petals/client/routing/sequence_info.py](src/petals/client/routing/sequence_info.py)
- [src/petals/data_structures.py](src/petals/data_structures.py)
- [src/petals/server/block_selection.py](src/petals/server/block_selection.py)
- [src/petals/utils/dht.py](src/petals/utils/dht.py)

</details>



This document explains the fundamental concepts and terminology used in the Petals system. It provides a comprehensive overview of the key components and mechanisms that enable distributed inference and fine-tuning of large language models across multiple machines.

For installation instructions, see [Installation and Setup](#1.1). For a detailed overview of the system architecture, see [System Architecture](#2).

## 1. Core Concepts

Petals is a distributed system that allows running large language models (LLMs) across multiple machines, similar to BitTorrent. The system splits large models into blocks that are hosted on different servers, allowing clients to perform inference and fine-tuning by connecting to these distributed servers.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        LLM["Large Language Model"]
        Swarm["Server Swarm"]
        Block["Model Block"]
        Inference["Distributed Inference"]
        FineTuning["Distributed Fine-tuning"]
    end

    subgraph "Petals Implementation"
        AutoDistModel["AutoDistributedModelForCausalLM"]
        DHT["Distributed Hash Table"]
        ModuleContainer["ModuleContainer"]
        ServerInfoObj["ServerInfo"]
        RemoteSpan["RemoteSpanInfo"]
    end

    LLM --> AutoDistModel
    Block --> ModuleContainer
    Swarm --> DHT
    Inference --> RemoteSpan
    FineTuning --> ServerInfoObj
```

Sources: [README.md:1-40](), [src/petals/data_structures.py:15-24]()

### 1.1 Key Terminology

| Term | Definition |
|------|------------|
| **Block** | A portion of a neural network model (e.g., a transformer layer) that can be hosted on a server |
| **Server** | A machine that hosts one or more model blocks and serves them to clients |
| **Swarm** | A distributed network of servers collectively hosting all blocks of a model |
| **Client** | An application that connects to servers to perform inference or fine-tuning |
| **DHT** | Distributed Hash Table, used for peer discovery and coordination |
| **Throughput** | Performance measure of a server, measured in requests per second (RPS) |
| **Span** | A continuous sequence of blocks hosted by a single server |
| **UID** | Unique identifier for a module/block in the system |

Sources: [README.md:84-86](), [src/petals/data_structures.py:9-11]()

## 2. Model Distribution Architecture

Petals distributes large language models by splitting them into blocks (typically transformer layers) that can be hosted on different machines. This enables running models that would be too large for a single machine.

```mermaid
graph TD
    subgraph "Model Structure"
        Model["Large Language Model"]
        Model --> Block1["Block 0-3: Embedding + Early Layers"]
        Model --> Block2["Block 4-7: Middle Layers"]
        Model --> Block3["Block 8-11: Late Layers"]
        Model --> Block4["Block 12+: Output Layers"]
    end

    subgraph "Physical Distribution"
        Server1["Server 1 (peer_id)"]
        Server2["Server 2 (peer_id)"]
        Server3["Server 3 (peer_id)"]
        
        Block1 --> Server1
        Block2 --> Server1
        Block3 --> Server2
        Block4 --> Server3
    end

    subgraph "Client Access"
        Client["Client Application"]
        Client --> Server1
        Client --> Server2
        Client --> Server3
    end
```

Sources: [README.md:85-91](), [src/petals/data_structures.py:78-104]()

### 2.1 Block UIDs and Identification

Each block in the model has a unique identifier (UID) that follows a specific format:

```
model_name.transformer.h.4.self_attention
```

Where:
- `model_name` is the name of the model
- `transformer.h.4` specifies the 4th transformer layer
- `self_attention` specifies the self-attention component

UIDs are used throughout the system to identify and locate specific blocks hosted by servers.

Sources: [src/petals/data_structures.py:9-17]()

## 3. Server Architecture

Servers are the backbone of the Petals system, hosting model blocks and serving them to clients. Each server can host one or more consecutive blocks of a model.

### 3.1 Server States

Servers can be in one of three states:

```mermaid
stateDiagram-v2
    [*] --> OFFLINE
    OFFLINE --> JOINING: "Server starts"
    JOINING --> ONLINE: "Blocks loaded"
    ONLINE --> JOINING: "Changing blocks"
    ONLINE --> OFFLINE: "Server stops"
    JOINING --> OFFLINE: "Server stops"
```

| State | Description |
|-------|-------------|
| `OFFLINE` | Server is not active or not reachable |
| `JOINING` | Server is starting up and loading model blocks |
| `ONLINE` | Server is fully operational and serving requests |

Sources: [src/petals/data_structures.py:33-37]()

### 3.2 Server Information

Servers announce their capabilities and status to the network using the `ServerInfo` data structure, which includes:

- **State**: Current server state (OFFLINE, JOINING, ONLINE)
- **Throughput**: Performance measure in requests per second
- **Block Range**: The range of blocks hosted by the server (start_block, end_block)
- **Public Name**: Optional identifier for the server
- **Additional Metadata**: Version, supported adapters, cache information, etc.

Sources: [src/petals/data_structures.py:42-74]()

## 4. Client Components

Clients connect to the Petals network to perform inference or fine-tuning using the distributed model. The client architecture is designed to provide a seamless interface similar to Hugging Face Transformers.

### 4.1 Remote Execution

The client orchestrates the execution of the model across multiple servers:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Manager as "RemoteSequenceManager"
    participant DHT as "Distributed Hash Table"
    participant Server1 as "Server 1 (Blocks 0-3)"
    participant Server2 as "Server 2 (Blocks 4-7)"
    
    Client->>DHT: "Query block locations"
    DHT-->>Client: "Server information"
    Client->>Manager: "make_sequence()"
    Manager-->>Client: "Optimal routing path"
    
    Client->>Server1: "Forward(input_ids)"
    Server1->>Server1: "Process blocks 0-3"
    Server1-->>Client: "Intermediate output"
    
    Client->>Server2: "Forward(intermediate_output)"
    Server2->>Server2: "Process blocks 4-7" 
    Server2-->>Client: "Final output"
```

Sources: [src/petals/client/routing/sequence_info.py:12-35]()

### 4.2 Remote Sequence Management

The `RemoteSequenceInfo` class stores information about which servers hold specific layers and helps optimize routing:

- **Block UIDs**: Unique identifiers for each block in the sequence
- **Block Infos**: Information about each block and the servers hosting it
- **Spans**: Continuous sequences of blocks hosted by a single server
- **Routing Optimization**: Determining the optimal path through servers based on latency or throughput

Sources: [src/petals/client/routing/sequence_info.py:13-67]()

## 5. Network Communication

### 5.1 Distributed Hash Table (DHT)

The Distributed Hash Table (DHT) serves as the backbone of Petals' peer discovery mechanism:

```mermaid
graph TD
    subgraph "DHT Functions"
        declare["declare_active_modules()"]
        get["get_remote_module_infos()"]
        compute["compute_spans()"]
    end
    
    subgraph "Data Structures"
        modInfo["RemoteModuleInfo"]
        servInfo["ServerInfo"]
        spans["RemoteSpanInfo"]
    end
    
    subgraph "Network Entities"
        server["Server"]
        client["Client"]
        peer["PeerID"]
    end
    
    server --> declare
    declare --> modInfo
    client --> get
    get --> modInfo
    modInfo --> compute
    compute --> spans
    server --> servInfo
    servInfo --> modInfo
    peer --> spans
```

Servers announce their hosted blocks to the DHT, and clients query the DHT to discover which servers host the blocks they need to access.

Sources: [src/petals/utils/dht.py:28-132]()

### 5.2 Span Computation

Spans represent continuous sequences of blocks hosted by a single server. The system computes these spans to optimize routing:

```python
# Simplified example of span computation
spans = {}
for block_idx, module_info in enumerate(module_infos):
    for peer_id, server_info in module_info.servers.items():
        if peer_id not in spans:
            # Create new span
            spans[peer_id] = RemoteSpanInfo(
                peer_id=peer_id, 
                start=block_idx, 
                end=block_idx + 1, 
                server_info=server_info
            )
        else:
            # Extend existing span
            spans[peer_id].end = max(spans[peer_id].end, block_idx + 1)
```

Sources: [src/petals/utils/dht.py:134-153]()

## 6. Load Balancing

The system dynamically balances load across the network by selecting which blocks each server should host based on network-wide throughput optimization.

### 6.1 Block Selection Algorithm

Servers periodically evaluate whether they should host a different set of blocks to improve overall swarm performance:

```mermaid
flowchart TD
    A["Compute current throughputs"] --> B["Find bottleneck throughput"]
    B --> C["Remove server from swarm"]
    C --> D["Find optimal block position"]
    D --> E["Place server at new position"]
    E --> F["Simulate other servers moving"]
    F --> G{"Is new balance better?"}
    G -->|"Yes"| H["Switch to new blocks"]
    G -->|"No"| I["Keep current blocks"]
```

The algorithm attempts to maximize the minimum throughput across all blocks in the model, ensuring that no part of the model becomes a bottleneck.

Sources: [src/petals/server/block_selection.py:22-95]()

### 6.2 Throughput Calculation

The system calculates throughput for each block by summing the throughput of all servers hosting that block:

```python
throughputs = np.zeros(total_blocks)
for span in sorted(spans.values(), key=lambda span: span.peer_id):
    throughputs[span.start : span.end] += span.throughput
```

This helps identify which parts of the model need more computational resources.

Sources: [src/petals/server/block_selection.py:12-20](), [src/petals/server/block_selection.py:46-48]()

## 7. Usage Patterns

### 7.1 Basic Usage

The typical usage pattern for Petals involves:

1. Connecting to a distributed model
2. Running inference or fine-tuning
3. Receiving results as if the model were local

```python
# Connect to a distributed model
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoDistributedModelForCausalLM.from_pretrained(model_name)

# Run inference
inputs = tokenizer("Input text", return_tensors="pt")["input_ids"]
outputs = model.generate(inputs, max_new_tokens=50)
result = tokenizer.decode(outputs[0])
```

This familiar interface hides the complexity of the distributed architecture.

Sources: [README.md:13-28]()

### 7.2 Hosting Blocks

To contribute to the network, users can host blocks of a model:

```bash
python -m petals.cli.run_server model_name
```

The system will automatically select which blocks to host based on network needs.

Sources: [README.md:40-83]()

## Summary

Petals enables distributed inference and fine-tuning of large language models by splitting them into blocks and distributing them across multiple servers. The system uses a Distributed Hash Table for peer discovery, optimizes routing through remote sequence management, and balances load across the network using dynamic block selection algorithms.

By understanding these key concepts and terminology, you can effectively utilize and contribute to the Petals ecosystem.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/petals/cli/run_server.py](src/petals/cli/run_server.py)
- [src/petals/server/server.py](src/petals/server/server.py)

</details>



This document provides a comprehensive overview of the Petals distributed architecture, which enables large language models to run across multiple machines in a peer-to-peer fashion. It covers the server-side components, communication protocols, and key system workflows that enable distributed inference and fine-tuning of large language models. For information about client components, see [Client Components](#4). For details on the Distributed Hash Table, see [Distributed Hash Table](#2.1).

## Core Architecture Concept

Petals implements a distributed architecture for running large language models (LLMs) that would typically be too large to fit on a single consumer-grade GPU. It splits large transformer models into blocks that can be hosted on different machines, allowing multiple users to collaborate in running inference or fine-tuning.

```mermaid
flowchart TB
    subgraph "Client"
        ClientApp["Client Application"]
        ClientLib["AutoDistributedModelForCausalLM"]
    end

    subgraph "Distributed Network"
        DHT[("Distributed Hash Table\n(Peer Discovery)")]
        
        subgraph "Server 1"
            Server1["Server"]
            MC1["ModuleContainer"]
            Block1["Blocks 0-3"]
        end
        
        subgraph "Server 2"
            Server2["Server"]
            MC2["ModuleContainer"]
            Block2["Blocks 4-7"]
        end
        
        subgraph "Server 3"
            Server3["Server"]
            MC3["ModuleContainer"]
            Block3["Blocks 8-11"]
        end
    end
    
    ClientApp --> ClientLib
    ClientLib --> DHT
    DHT <--> Server1
    DHT <--> Server2
    DHT <--> Server3
    
    Server1 --> MC1 --> Block1
    Server2 --> MC2 --> Block2
    Server3 --> MC3 --> Block3
    
    ClientLib -.-> Server1
    ClientLib -.-> Server2
    ClientLib -.-> Server3
```

Sources: [src/petals/server/server.py:46-429](), [README.md:84-91]()

## Server Component Architecture

The server-side architecture of Petals consists of several key components that work together to serve transformer model blocks over the network. The primary classes are `Server` and `ModuleContainer`, which manage lifecycle, block selection, and request handling.

```mermaid
classDiagram
    class Server {
        +ModuleContainer module_container
        +DHT dht
        +ServerInfo server_info
        +run()
        +shutdown()
        -_choose_blocks()
        -_should_choose_other_blocks()
    }
    
    class ModuleContainer {
        +Dict module_backends
        +List conn_handlers
        +Runtime runtime
        +run()
        +shutdown()
        +is_healthy()
    }
    
    class TransformerBackend {
        +block
        +memory_cache
    }
    
    class TransformerConnectionHandler {
        +handle_inference_session()
        +handle_requests()
    }
    
    class MemoryCache {
        +allocate()
        +free()
    }
    
    class ModuleAnnouncerThread {
        +announce()
        +run()
    }
    
    Server --> ModuleContainer : creates
    ModuleContainer --> "1..*" TransformerConnectionHandler : manages
    ModuleContainer --> "1..*" TransformerBackend : contains
    ModuleContainer --> ModuleAnnouncerThread : uses
    TransformerBackend --> MemoryCache : uses
```

Sources: [src/petals/server/server.py:46-429](), [src/petals/server/server.py:431-676]()

### Server

The `Server` class is the main entry point for running a Petals server. It:

1. Initializes connection to the DHT for peer discovery
2. Determines which transformer blocks to serve
3. Creates and manages the `ModuleContainer`
4. Monitors the swarm balance and server health
5. Handles automatic block rebalancing based on network needs

The server can be started with the CLI tool `run_server.py` with various configuration options:

```bash
python -m petals.cli.run_server model_name_or_path
```

Key configuration options include:
- Number of blocks to serve
- Block indices for specific blocks
- Device selection (CUDA, MPS, CPU)
- Quantization type (for memory efficiency)
- Throughput configuration
- Memory cache size

Sources: [src/petals/server/server.py:46-429](), [src/petals/cli/run_server.py:19-235]()

### ModuleContainer

The `ModuleContainer` class manages the actual transformer blocks that a server hosts. It:

1. Loads model blocks from Hugging Face Hub or local storage
2. Creates `TransformerBackend` instances for each block
3. Manages connection handlers for client requests
4. Announces available blocks to the DHT
5. Handles session lifetime and request execution

```mermaid
sequenceDiagram
    participant Server
    participant ModuleContainer
    participant TransformerBackend
    participant DHT
    
    Server->>ModuleContainer: create(block_indices=[0,1,2])
    ModuleContainer->>DHT: announce blocks joining
    
    loop For each block index
        ModuleContainer->>TransformerBackend: load_pretrained_block()
        TransformerBackend->>TransformerBackend: convert_block()
    end
    
    ModuleContainer->>DHT: announce blocks online
    
    Note over ModuleContainer: Starts connection handlers
    
    Server->>ModuleContainer: is_healthy()
    alt If imbalanced or unhealthy
        Server->>ModuleContainer: shutdown()
        Server->>ModuleContainer: create() with new blocks
    end
```

Sources: [src/petals/server/server.py:431-676]()

### Memory Management

Petals uses a specialized memory management system to efficiently handle attention caches and model weights. The core components are:

1. **MemoryCache**: Manages memory allocation for attention key/value states between inference steps
2. **Block Quantization**: Optional quantization (INT8, NF4) to reduce memory footprint
3. **Tensor Parallelism**: Option to split blocks across multiple GPUs

Memory requirements are automatically calculated based on:
- Model hidden size
- Number of blocks
- Selected data type (e.g., float16, bfloat16, int8)
- Available GPU memory

The server estimates the maximum number of blocks it can serve based on available memory and reserves space for:
- Model weights
- Attention caches
- Autograd memory for backward passes

Sources: [src/petals/server/server.py:275-326]()

## Block Selection and Load Balancing

Petals implements a dynamic block selection algorithm to maintain an optimal distribution of model blocks across the swarm.

```mermaid
flowchart TD
    A["Server Startup"] --> B["Query DHT for current block distribution"]
    B --> C["Identify underserved blocks"]
    C --> D["Choose blocks to maximize swarm efficiency"]
    D --> E["Load selected blocks"]
    
    F["Periodic Balance Check"] --> G["Check swarm balance quality"]
    G --> H{"Is swarm imbalanced?"}
    H -- "Yes" --> I["Shutdown current blocks"]
    I --> B
    H -- "No" --> J["Continue serving current blocks"]
```

Key aspects of the load balancing system:

1. **Block Selection**: When a server starts, it queries the DHT to determine which blocks are underserved in the network
2. **Balance Quality**: A balance quality threshold (default 0.75) determines when rebalancing is triggered
3. **Dynamic Rebalancing**: Servers periodically check the swarm balance and may switch to serving different blocks
4. **Block Announcements**: Servers announce their blocks to the DHT for peer discovery

The balance quality represents the ratio of current swarm throughput to optimal throughput. A value of 0.75 means rebalancing is triggered when throughput falls below 75% of optimal.

Sources: [src/petals/server/server.py:404-419](), [src/petals/cli/run_server.py:143-148]()

## Connection Handling and Request Processing

Petals servers process several types of requests from clients through the `TransformerConnectionHandler` class:

| Request Type | Description |
|---|---|
| `forward` | Single forward pass through model blocks |
| `backward` | Backward pass for gradient computation |
| `inference_step` | Forward step with attention caching |
| `inference_session` | Multi-step inference session |

```mermaid
sequenceDiagram
    participant Client
    participant ConnectionHandler
    participant TransformerBackend
    participant MemoryCache
    
    Client->>ConnectionHandler: forward(hidden_states)
    ConnectionHandler->>TransformerBackend: forward(hidden_states)
    TransformerBackend->>MemoryCache: allocate()
    TransformerBackend->>TransformerBackend: process hidden states
    TransformerBackend->>Client: return outputs
    
    Client->>ConnectionHandler: start_inference_session()
    ConnectionHandler->>ConnectionHandler: create session
    
    loop For each inference step
        Client->>ConnectionHandler: inference_step(token_id, session_id)
        ConnectionHandler->>TransformerBackend: forward with cache
        TransformerBackend->>MemoryCache: retrieve cached states
        TransformerBackend->>MemoryCache: update cached states
        TransformerBackend->>Client: return next token
    end
    
    Client->>ConnectionHandler: terminate_session(session_id)
    ConnectionHandler->>MemoryCache: free session resources
```

Each connection handler operates in a separate process to maximize throughput and responsiveness. The server can be configured to run multiple connection handlers in parallel based on workload needs.

Sources: [src/petals/server/server.py:574-603]()

## Request Flow Through the System

The following diagram depicts the end-to-end flow of a request through the Petals system during inference:

```mermaid
flowchart LR
    Client["Client App\n(AutoDistributedModel)"] --> |1. Query for blocks| DHT

    subgraph "Server 1 (Blocks 0-2)"
        S1["Server"] --> MC1["ModuleContainer"]
        MC1 --> CH1["Connection\nHandlers"]
        CH1 --> TB1["TransformerBackend"]
        TB1 --> B1["Model Blocks"]
    end

    subgraph "Server 2 (Blocks 3-5)"
        S2["Server"] --> MC2["ModuleContainer"]
        MC2 --> CH2["Connection\nHandlers"]
        CH2 --> TB2["TransformerBackend"]
        TB2 --> B2["Model Blocks"]
    end

    DHT --> |2. Return block locations| Client
    Client --> |3. Send input to first block| CH1
    CH1 --> |4. Process through blocks 0-2| TB1
    TB1 --> |5. Return intermediate output| Client
    Client --> |6. Send intermediate output| CH2
    CH2 --> |7. Process through blocks 3-5| TB2
    TB2 --> |8. Return final output| Client
```

For inference sessions (e.g., chat), the client maintains connections with all necessary servers and passes activations sequentially through the model blocks, maintaining attention caches on each server for efficient token generation.

Sources: [src/petals/server/server.py:574-603](), [README.md:84-91]()

## System Lifecycle

The Petals server follows a specific lifecycle from startup to shutdown:

1. **Initialization**: Parse configuration, connect to DHT, determine hardware capabilities
2. **Block Selection**: Choose which model blocks to serve based on swarm balance
3. **Block Loading**: Load selected model blocks from Hugging Face Hub or local storage
4. **Announcement**: Announce available blocks to the DHT
5. **Request Handling**: Process forward/backward/inference requests from clients
6. **Monitoring**: Check server health and swarm balance periodically
7. **Rebalancing**: If needed, switch to serving different blocks
8. **Shutdown**: Gracefully terminate connections and free resources

```mermaid
stateDiagram-v2
    [*] --> Initializing: Server started
    Initializing --> Joining: Block selection
    Joining --> Online: Block loading complete
    Online --> Rebalancing: Swarm imbalanced
    Rebalancing --> Joining: Choose new blocks
    Online --> Offline: Shutdown requested
    Rebalancing --> Offline: Shutdown requested
    Offline --> [*]
```

The server state is tracked in the `ServerInfo` object and announced to the DHT, allowing clients to discover available and healthy servers.

Sources: [src/petals/server/server.py:328-385](), [src/petals/server/server.py:645-671]()

## Integration Points

Petals integrates with several external systems:

1. **Hugging Face Hub**: For downloading model weights and configuration
2. **PyTorch**: For tensor operations and GPU acceleration
3. **Hivemind**: For distributed communication and DHT implementation
4. **PEFT**: For Parameter-Efficient Fine-Tuning support

The server can also be configured to use:
- Custom model implementations
- Quantization libraries (for INT8/NF4 quantization)
- Tensor parallelism across multiple GPUs

Sources: [src/petals/server/server.py:46-196](), [src/petals/cli/run_server.py:150-154]()

## Configuration Parameters

The Petals server is highly configurable through command-line parameters or a configuration file. Key parameters include:

| Parameter | Description | Default |
|---|---|---|
| `num_blocks` | Number of blocks to serve | Based on available GPU memory |
| `block_indices` | Specific blocks to serve | Chosen dynamically |
| `torch_dtype` | Data type for calculations | auto (based on model) |
| `device` | Computing device | cuda if available, else cpu |
| `throughput` | Server throughput in RPS | auto (evaluated on first run) |
| `quant_type` | Weight quantization format | NF4 for CUDA, NONE otherwise |
| `update_period` | DHT announcement interval | 60 seconds |
| `attn_cache_tokens` | Maximum tokens in attention cache | 16384 or 4096 (model dependent) |
| `balance_quality` | Threshold for rebalancing | 0.75 |

These parameters allow tuning the server for different hardware capabilities and use cases.

Sources: [src/petals/cli/run_server.py:21-166]()

## Summary

The Petals server architecture enables distributed execution of large language models across multiple machines in a peer-to-peer network. Key features include:

1. **Distributed Execution**: Split models across multiple devices and servers
2. **Dynamic Load Balancing**: Automatic block selection based on network needs
3. **Efficient Memory Management**: Optimized attention caching and memory allocation
4. **Peer Discovery**: DHT-based server discovery and coordination
5. **API Compatibility**: Implements Hugging Face Transformers-compatible interfaces

This architecture allows running models that would be too large for a single consumer device, making powerful AI models accessible to a wider audience through collaborative computing.

---

# Page: Distributed Hash Table

# Distributed Hash Table

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/client/routing/sequence_info.py](src/petals/client/routing/sequence_info.py)
- [src/petals/client/routing/sequence_manager.py](src/petals/client/routing/sequence_manager.py)
- [src/petals/data_structures.py](src/petals/data_structures.py)
- [src/petals/server/block_selection.py](src/petals/server/block_selection.py)
- [src/petals/utils/dht.py](src/petals/utils/dht.py)

</details>



## Purpose and Overview

The Distributed Hash Table (DHT) in Petals serves as the decentralized peer discovery and coordination mechanism that enables clients to locate servers hosting specific model blocks. It is a critical infrastructure component that allows the system to operate without a central point of failure while efficiently managing large language model blocks distributed across multiple servers.

This page explains how the DHT works in Petals, including its data structures, server-DHT interactions, client-DHT interactions, and routing strategies. For information about how load balancing works across the DHT, see [Swarm Balancing](#2.2).

Sources: [src/petals/client/routing/sequence_manager.py:15-17](), [src/petals/utils/dht.py:1-4]()

## DHT Architecture and Components

```mermaid
graph TB
    subgraph "DHT Infrastructure"
        DHT["DHT (hivemind.DHT)"]
        DHTNode["DHTNode"]
    end
    
    subgraph "Server Side"
        Server["Petals Server"]
        Server -->|"declare_active_modules()"| DHT
        Server -->|"Stores"| ModuleUIDs["Module UIDs"]
        Server -->|"Announces"| ServerInfo["ServerInfo (state, throughput, etc.)"]
    end
    
    subgraph "Client Side"
        Client["Client Application"]
        SeqManager["RemoteSequenceManager"]
        SeqInfo["RemoteSequenceInfo"]
        Client -->|"Creates"| SeqManager
        SeqManager -->|"get_remote_module_infos()"| DHT
        SeqManager -->|"Maintains"| SeqInfo
        SeqInfo -->|"Used for"| Routing["Routing Strategies"]
    end
    
    DHT <-->|"Store/Retrieve"| DHTNode
```

The DHT in Petals is built on top of the Hivemind library and primarily consists of the following components:

1. **DHT and DHTNode**: The core distributed hash table functionality provided by Hivemind
2. **Server-side Components**: How servers announce their blocks to the DHT
3. **Client-side Components**: How clients discover servers and maintain routing information

Sources: [src/petals/client/routing/sequence_manager.py:15-17](), [src/petals/client/routing/sequence_manager.py:87-100](), [src/petals/utils/dht.py:28-71]()

## Data Structures

The DHT relies on several key data structures to represent information about model blocks and the servers hosting them:

| Data Structure | Purpose | Key Fields |
|----------------|---------|------------|
| `ModuleUID` | String identifier for model blocks | Format: `{dht_prefix}{UID_DELIMITER}{index}` |
| `ServerInfo` | Information about a server | state, throughput, start_block, end_block, etc. |
| `RemoteModuleInfo` | Information about a remote module | uid, servers (dict of PeerID -> ServerInfo) |
| `RemoteSpanInfo` | Chain of blocks served by one peer | peer_id, start, end, server_info |
| `ServerState` | Enum for server states | OFFLINE, JOINING, ONLINE |

```mermaid
classDiagram
    class ModuleUID {
        String uid
    }
    
    class ServerState {
        <<enum>>
        OFFLINE
        JOINING
        ONLINE
    }
    
    class ServerInfo {
        ServerState state
        float throughput
        int start_block
        int end_block
        str public_name
        str version
        float network_rps
        float forward_rps
        float inference_rps
        List~str~ adapters
        str torch_dtype
        str quant_type
        bool using_relay
        int cache_tokens_left
        Dict~str,float~ next_pings
    }
    
    class RemoteModuleInfo {
        ModuleUID uid
        Dict~PeerID,ServerInfo~ servers
    }
    
    class RemoteSpanInfo {
        PeerID peer_id
        int start
        int end
        ServerInfo server_info
        length()
        state()
        throughput()
    }
    
    RemoteModuleInfo --> ModuleUID
    RemoteModuleInfo --> ServerInfo
    RemoteSpanInfo --> ServerInfo
    ServerInfo --> ServerState
```

Sources: [src/petals/data_structures.py:1-107]()

## Server-DHT Interaction

Servers interact with the DHT by announcing their presence and the model blocks they host. This is done through the `declare_active_modules` function:

```mermaid
sequenceDiagram
    participant Server as "Petals Server"
    participant DHT as "Distributed Hash Table"
    
    Server->>Server: Initialize with block_ids
    Server->>Server: Create ServerInfo(state, throughput, etc.)
    
    loop Periodically
        Server->>DHT: declare_active_modules(uids, server_info, expiration_time)
        DHT-->>DHT: Store (uid, peer_id) → server_info
        DHT-->>Server: Return store status
    end
    
    Note over Server,DHT: If server doesn't update within expiration_time, it's considered offline
```

Key aspects of server-DHT interaction:

1. **Module Announcement**: Servers call `declare_active_modules` to announce which model blocks they host
2. **ServerInfo**: When announcing, servers provide their `ServerInfo` which includes:
   - `state`: The server state (OFFLINE, JOINING, ONLINE)
   - `throughput`: The server's processing throughput
   - Other metadata (start_block, end_block, available adapters, etc.)
3. **Expiration Time**: Announcements have an expiration time, so servers must periodically update their status
4. **DHT Storage Format**: In the DHT, data is stored as `(uid, peer_id) → server_info`

Sources: [src/petals/utils/dht.py:28-71]()

## Client-DHT Interaction

Clients discover servers and retrieve information about model blocks through the `RemoteSequenceManager` class:

```mermaid
flowchart TD
    Client["Client Application"] -->|"Creates"| RemoteSeq["RemoteSequential"]
    RemoteSeq -->|"Creates"| SeqManager["RemoteSequenceManager"]
    
    subgraph "RemoteSequenceManager"
        Init["__init__()"]
        Update["_update()"]
        MakeSeq["make_sequence()"]
        
        Init -->|"Initializes"| DHT["DHT client"]
        Init -->|"Initializes"| SeqInfo["RemoteSequenceInfo"]
        Init -->|"Starts"| UpdateThread["_SequenceManagerUpdateThread"]
        
        UpdateThread -->|"Periodically calls"| Update
        Update -->|"get_remote_module_infos()"| DHT
        Update -->|"Updates"| SeqInfo
        
        MakeSeq -->|"Uses"| SeqInfo
        MakeSeq -->|"Returns"| SpanSeq["List[RemoteSpanInfo]"]
    end
    
    SeqManager -->|"Returns routing info"| RemoteSeq
```

Key components and processes:

1. **RemoteSequenceManager**:
   - Initializes a DHT client for peer discovery
   - Maintains a `RemoteSequenceInfo` object with information about available servers
   - Periodically updates this information through the `_update` method
   - Provides methods to form sequences of servers (routing) through `make_sequence`

2. **RemoteSequenceInfo**:
   - Stores information about which servers hold any given model block
   - Contains:
     - `block_uids`: The UIDs of all blocks in the sequence
     - `block_infos`: Information about each block (RemoteModuleInfo)
     - `spans_by_priority`: List of RemoteSpanInfo objects sorted by priority
     - `spans_containing_block`: For each block index, a list of spans containing that block

3. **Discovery Process**:
   - `RemoteSequenceManager` calls `get_remote_module_infos` to query the DHT
   - For each model block, it retrieves information about servers hosting it
   - It then updates its `RemoteSequenceInfo` with this data
   - Updates happen periodically in a background thread (`_SequenceManagerUpdateThread`)

Sources: [src/petals/client/routing/sequence_manager.py:59-66](), [src/petals/client/routing/sequence_manager.py:340-386](), [src/petals/client/routing/sequence_info.py:1-67]()

## Routing Strategies

Once the client has discovered servers hosting the required model blocks, it needs to decide how to route requests. The `RemoteSequenceManager.make_sequence` method provides two routing strategies:

1. **Min Latency (`mode="min_latency"`)**:
   - Optimizes for minimal inference latency
   - Uses Dijkstra's algorithm to find the path with the lowest total latency
   - Takes into account network latency, server throughput, and cache availability
   - Ideal for text generation and interactive applications

2. **Max Throughput (`mode="max_throughput"`)**:
   - Optimizes for maximum processing throughput
   - Prefers longer spans (more blocks on the same server) to minimize network hops
   - Ideal for batch processing tasks

```mermaid
graph TD
    Start["/make_sequence(mode='min_latency')"]
    BuildGraph["Build inference graph with Dijkstra"]
    FindPath["Find shortest path through graph"]
    CreateSeq["Create sequence of RemoteSpanInfo"]
    End["Return routing path"]
    
    Start --> BuildGraph
    BuildGraph -->|"Add client→server edges"| BuildGraph
    BuildGraph -->|"Add server→server edges"| BuildGraph
    BuildGraph -->|"Add computation costs"| BuildGraph
    BuildGraph --> FindPath
    FindPath --> CreateSeq
    CreateSeq --> End
    
    subgraph "Graph nodes"
        StartN["'start' (client)"]
        Block1Server1["(server1, block1)"]
        Block1Server2["(server2, block1)"]
        Block2Server1["(server1, block2)"]
        Block2Server2["(server2, block2)"]
        EndN["'end' (client)"]
    end
    
    subgraph "Edge weights"
        ClientServer["Client→Server: network RTT/2"]
        ServerServer["Server→Server: network RTT/2"]
        Computation["Computation: 1/server_rps"]
        CacheMiss["Cache penalty: alloc_delay"]
    end
```

Sources: [src/petals/client/routing/sequence_manager.py:138-215](), [src/petals/client/routing/sequence_manager.py:216-301](), [src/petals/client/routing/sequence_manager.py:302-324]()

## Load Balancing and Block Selection

Servers use the DHT to make intelligent decisions about which blocks to serve:

```mermaid
flowchart TD
    Server["Petals Server"] -->|"Queries"| DHT["Distributed Hash Table"]
    DHT -->|"Returns"| ModuleInfos["List[RemoteModuleInfo]"]
    
    Server -->|"Calls"| ChooseBlocks["choose_best_blocks()"]
    ModuleInfos -->|"Input"| ChooseBlocks
    ChooseBlocks -->|"Calls"| ComputeSpans["compute_spans()"]
    ComputeSpans -->|"Returns"| Spans["Dict[PeerID, RemoteSpanInfo]"]
    
    Spans -->|"Input"| ComputeThroughputs["compute_throughputs()"]
    ComputeThroughputs -->|"Returns"| Throughputs["numpy.ndarray of throughputs"]
    
    Throughputs -->|"Input"| ChooseBestStart["_choose_best_start()"]
    ChooseBestStart -->|"Returns"| StartBlock["optimal start block"]
    
    StartBlock -->|"Used to select"| FinalBlocks["List of block indices to serve"]
    FinalBlocks -->|"Hosted by"| Server
```

The load balancing process involves:

1. **Block Selection**:
   - Servers query the DHT to get information about all model blocks
   - They use `choose_best_blocks` to determine which blocks they should serve
   - This function aims to maximize the minimum throughput across all blocks

2. **Throughput Calculation**:
   - For each block, the system calculates the total throughput based on all servers hosting it
   - It identifies blocks with the lowest throughput (bottlenecks)

3. **Optimal Placement**:
   - Servers choose to host blocks that would maximize the minimum throughput
   - This ensures that all blocks have adequate serving capacity

4. **Dynamic Rebalancing**:
   - Servers periodically check if they should switch to serving different blocks
   - The `should_choose_other_blocks` function simulates the impact of moving a server's blocks
   - If moving would significantly improve balance, the server switches blocks

This mechanism ensures that the network dynamically adapts to changes in server availability and load.

Sources: [src/petals/server/block_selection.py:1-96](), [src/petals/utils/dht.py:134-153]()

## DHT Resilience and Error Handling

The DHT implementation includes mechanisms for handling failures and ensuring resilience:

1. **Server Banning**: 
   - Clients maintain a `banned_peers` blacklist
   - Servers that fail to respond are temporarily banned
   - The ban duration increases exponentially with consecutive failures

2. **Error Recovery**:
   - If all servers for a block are banned, the ban is ignored to avoid client-side errors
   - The system includes retry mechanisms with exponential backoff

3. **Continuous Monitoring**:
   - The `ping_aggregator` regularly pings servers to check their availability
   - This information is used to update the routing graph

These mechanisms ensure that the system can continue to operate even when some servers are unreliable or go offline.

Sources: [src/petals/client/routing/sequence_manager.py:356-371](), [src/petals/client/routing/sequence_manager.py:388-406](), [src/petals/client/routing/sequence_manager.py:468-471]()

## Conclusion

The Distributed Hash Table in Petals provides a robust, decentralized mechanism for peer discovery and coordination. It enables clients to locate servers hosting specific model blocks, form efficient routing paths, and adapt to changes in server availability. The DHT's design ensures that the Petals network can operate without central points of failure while efficiently distributing the load across all participating servers.

---

# Page: Swarm Balancing

# Swarm Balancing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/server/server.py](src/petals/server/server.py)
- [src/petals/server/throughput.py](src/petals/server/throughput.py)

</details>



Swarm Balancing is the mechanism by which Petals dynamically allocates model blocks (transformer layers) across servers to optimize resource utilization, load distribution, and system performance. This page details how Petals servers determine which blocks to host, how they measure their throughput capacity, and how the system self-balances when needed.

For information about how the Distributed Hash Table (DHT) is used for peer discovery, see [Distributed Hash Table](#2.1).

## How Swarm Balancing Works

```mermaid
flowchart TD
    subgraph "Server Startup"
        A["Server starts"] --> B["Measure throughput<br>(compute & network)"]
        B --> C["Choose optimal<br>blocks to serve"]
        C --> D["Announce blocks<br>via DHT"]
    end
    
    subgraph "Periodic Balancing"
        E["Random interval<br>(~120 sec)"] --> F["Check swarm<br>balance"]
        F --> G{"Imbalance<br>detected?"}
        G -->|"Yes"| H["Shutdown current<br>blocks"]
        H --> C
        G -->|"No"| E
    end
    
    subgraph "Resource Monitoring"
        I["ModuleContainer"] --> J["Report cache usage"]
        J --> K["Update ServerInfo"]
        K --> D
    end
```

Sources: [src/petals/server/server.py:45-429]()

The swarm balancing system consists of three main components:

1. **Block Selection**: Determines which model blocks a server should host based on current network needs
2. **Throughput Measurement**: Calculates a server's capacity to process requests
3. **Dynamic Rebalancing**: Periodically checks and adjusts block allocation across the swarm

## Block Selection Process

When a server starts, it first decides which blocks to serve using the `_choose_blocks()` method. This process works in one of two ways:

1. **Fixed Block Assignment**: If `strict_block_indices` is specified, the server always hosts those exact blocks
2. **Dynamic Assignment**: Otherwise, the server selects blocks that will most improve the swarm's balance

```mermaid
flowchart TD
    Start["Server initialization"] --> A{"strict_block_indices<br>specified?"}
    A -->|"Yes"| B["Use specified blocks"]
    A -->|"No"| C["Random delay to avoid<br>race conditions"]
    C --> D["Query DHT for current<br>block distribution"]
    D --> E["Call block_selection.choose_best_blocks()"]
    E --> F["Load selected blocks"]
    B --> F
    
    F --> G["Announce blocks to DHT"]
    
    subgraph "Periodic Rebalancing"
        H["Random interval<br>(~120 sec)"] --> I["Call should_choose_other_blocks()"]
        I --> J{"Rebalance<br>needed?"}
        J -->|"Yes"| K["Shutdown current blocks"]
        K --> C
        J -->|"No"| H
    end
```

Sources: [src/petals/server/server.py:403-411](), [src/petals/server/server.py:413-418]()

### Balance Quality Factor

The `balance_quality` parameter (default: 0.75) controls how aggressively the system rebalances:

- Higher values (closer to 1.0) lead to more frequent rebalancing, creating a more evenly distributed swarm
- Lower values reduce rebalancing frequency, which decreases transition overhead but may result in suboptimal distribution

## Server Throughput Measurement

```mermaid
flowchart TD
    A["get_server_throughput()"] --> B["Check cached throughput"]
    B --> C{"Cache<br>available?"}
    C -->|"No"| D["measure_throughput_info()"]
    D --> E["Measure compute<br>throughput"]
    E --> F["Measure network<br>throughput"]
    F --> G["Calculate effective<br>throughput"]
    G --> H["Store in cache"]
    C -->|"Yes"| I["Load from cache"]
    H --> J["Report to DHT"]
    I --> J
    
    subgraph "Compute Measurement"
        K["measure_compute_rps()"] --> L["Load model block"]
        L --> M["Run inference benchmark"]
        M --> N["Return tokens/sec"]
    end
    
    subgraph "Network Measurement"
        O["measure_network_rps()"] --> P["Run speedtest"]
        P --> Q["Calculate tokens/sec<br>based on bandwidth"]
    end
```

Sources: [src/petals/server/throughput.py:37-108](), [src/petals/server/throughput.py:110-145]()

Each server measures and reports its throughput capabilities, which determines how many requests it can handle:

1. **Compute Throughput**: Benchmarks how many tokens per second the server can process
2. **Network Throughput**: Measures download/upload speeds and converts to tokens per second
3. **Effective Throughput**: The minimum of compute and network throughput

The throughput is adjusted based on:
- Hardware type (GPU vs CPU)
- Network conditions (relay penalties)
- The number of blocks hosted
- Average block usage in requests

Throughput information is cached at `<cache_dir>/throughput_v5.json` to avoid repeated measurements, improving startup times.

## Block Selection Decision Making

The code makes block selection decisions in two main functions:

1. `choose_best_blocks()`: Selects which blocks a server should host when starting up
2. `should_choose_other_blocks()`: Determines if a server should change the blocks it's hosting

```mermaid
classDiagram
    class Server {
        +converted_model_name_or_path
        +num_blocks
        +strict_block_indices
        +balance_quality
        +device
        +throughput
        +run()
        +_choose_blocks()
        +_should_choose_other_blocks()
    }
    
    class BlockSelection {
        +choose_best_blocks()
        +should_choose_other_blocks()
    }
    
    class ModuleContainer {
        +module_backends
        +dht_announcer
        +run()
        +shutdown()
    }
    
    class ModuleAnnouncerThread {
        +module_uids
        +server_info
        +ping_aggregator
        +announce()
        +_ping_next_servers()
    }
    
    Server --> BlockSelection : uses
    Server --> ModuleContainer : creates/restarts
    ModuleContainer --> ModuleAnnouncerThread : uses
    ModuleAnnouncerThread --> "DHT" : announces to
    BlockSelection --> "DHT" : queries
```

Sources: [src/petals/server/server.py:45-429]()

## Swarm Balancing Lifecycle

The complete lifecycle of the swarm balancing process:

1. **Initialization**:
   - Server starts and measures its throughput capabilities
   - Server queries the DHT for the current block distribution
   - Server selects which blocks to host based on swarm needs

2. **Block Management**:
   - Server loads selected blocks and initializes `ModuleContainer`
   - Server announces its blocks and throughput to the DHT
   - Server begins processing inference requests

3. **Periodic Rebalancing**:
   - At random intervals (averaging `mean_balance_check_period`, typically 120 seconds)
   - Server checks if the swarm is still well-balanced
   - If imbalanced, server shuts down current blocks and selects new ones

4. **Network Awareness**:
   - Servers ping each other to measure latency
   - This information is used by clients for routing optimization
   - Servers announcing blocks after their current set are prioritized for pinging

This continuous process ensures the swarm remains balanced even as servers join or leave.

## Throughput Calculation Details

Server throughput is calculated as:

```
throughput = min(compute_throughput, network_throughput) / average_blocks_used
```

Where:
- `compute_throughput`: Measured tokens/second the server can process per block
- `network_throughput`: Tokens/second the network can handle
- `average_blocks_used`: `(num_blocks + 1) / 2` (statistical average)

For servers accessible only via relay, network throughput is further reduced by the `relay_penalty` (default: 0.2) to account for additional latency.

| Throughput Component | Measurement Method | Cached? |
|----------------------|-------------------|---------|
| Compute (Inference) | Benchmark with 1 token | Yes |
| Compute (Forward) | Benchmark with 1024 tokens | Yes |
| Network | Speedtest download/upload | Yes |

Sources: [src/petals/server/throughput.py:37-108](), [src/petals/server/throughput.py:110-145]()

## Implementation Notes

1. **Race Condition Prevention**:
   - Random delays are added before block selection to prevent multiple servers from choosing the same blocks simultaneously
   - `mean_block_selection_delay` (default: 5 seconds) controls the average delay

2. **Memory Management**:
   - After rebalancing, servers explicitly clean up memory to prevent leaks
   - For GPU servers, `torch.cuda.empty_cache()` is called to free VRAM

3. **Auto-Detection**:
   - The number of blocks a server can host is auto-detected based on available RAM/VRAM
   - A server estimates how many blocks it can fit in memory, considering both model weights and attention cache

4. **Health Monitoring**:
   - Servers continuously check subprocess health
   - If any subprocess crashes, the server automatically restarts

Sources: [src/petals/server/server.py:275-326](), [src/petals/server/server.py:386-402]()

By continuously adjusting which blocks are hosted by which servers, Petals maintains an efficiently balanced distributed system that can adapt to changing network conditions and server availability.

---

# Page: Server Components

# Server Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/cli/run_server.py](src/petals/cli/run_server.py)
- [src/petals/server/server.py](src/petals/server/server.py)

</details>



This page details the main components of a Petals server, which is responsible for hosting and serving model blocks in the distributed inference system. For information about the client components that connect to these servers, see [Client Components](#4).

The server components form the backbone of the Petals system, enabling large language models to be distributed across multiple machines. Each server hosts one or more blocks (layers) of a transformer model and collaborates with other servers to process inference and fine-tuning requests.

## Server Architecture Overview

The following diagram shows the key components that make up a Petals server:

```mermaid
graph TD
    subgraph "Petals Server"
        Server["Server Class"] -->|"Creates & manages"| ModuleContainer["ModuleContainer"]
        Server -->|"Selects blocks"| BlockSelection["Block Selection"]
        
        ModuleContainer -->|"Loads"| TransformerBackend["TransformerBackend"]
        ModuleContainer -->|"Starts"| ConnHandler["TransformerConnectionHandler"]
        ModuleContainer -->|"Uses"| MemoryCache["MemoryCache"]
        ModuleContainer -->|"Announces via"| DHTAnnouncer["ModuleAnnouncerThread"]
        
        TransformerBackend -->|"Executes"| ModelBlock["Model Block"]
        ConnHandler -->|"Handles"| RPCRequests["RPC Requests"]
        
        DHTAnnouncer -->|"Updates"| DHT["Distributed Hash Table"]
    end
```

Sources: [src/petals/server/server.py:45-429](), [src/petals/server/server.py:431-672]()

## Main Server Components

### Server Class

The `Server` class is the main entry point for running a Petals server. It is responsible for:

1. Initializing the DHT (Distributed Hash Table) connection
2. Determining which model blocks to serve
3. Creating and managing the `ModuleContainer`
4. Periodically checking the network balance and restarting with different blocks if necessary

```mermaid
flowchart TD
    RunServer["run_server.py"]-->|"Creates"| Server["Server"]
    Server-->|"1. Connects to"| DHT["DHT"]
    Server-->|"2. Selects"| Blocks["Model Blocks"]
    Server-->|"3. Creates"| ModuleContainer["ModuleContainer"]
    Server-->|"4. Monitors"| Balance["Network Balance"]
    Balance-->|"If imbalanced"| Restart["Restart ModuleContainer \nwith different blocks"]
```

Sources: [src/petals/server/server.py:45-429](), [src/petals/cli/run_server.py:19-231]()

### Block Selection

The server dynamically selects which blocks (layers) of the model to serve based on:

- The server's hardware capabilities (`num_blocks` parameter)
- The current distribution of blocks across the network (for load balancing)
- Explicit configuration (when `block_indices` is specified)

The server determines the optimal number of blocks to serve based on:
- Available GPU memory
- Model size
- Memory required for attention caching
- Memory needed for PEFT adapters (if used)

Sources: [src/petals/server/server.py:275-326](), [src/petals/server/server.py:403-418]()

### ModuleContainer

The `ModuleContainer` class manages the core functionality of serving model blocks:

1. Loading model blocks into memory
2. Converting blocks to appropriate format (quantization if specified)
3. Creating `TransformerBackend` instances for each block
4. Starting connection handlers to process requests
5. Announcing block availability to the DHT

```mermaid
classDiagram
    class ModuleContainer {
        +module_backends: Dict[str, TransformerBackend]
        +conn_handlers: List[TransformerConnectionHandler]
        +runtime: RuntimeWithDeduplicatedPools
        +dht_announcer: ModuleAnnouncerThread
        +create()
        +run()
        +run_in_background()
        +shutdown()
    }
    
    ModuleContainer --> TransformerBackend : manages
    ModuleContainer --> TransformerConnectionHandler : starts
    ModuleContainer --> RuntimeWithDeduplicatedPools : uses
    ModuleContainer --> ModuleAnnouncerThread : announces through
```

Sources: [src/petals/server/server.py:431-672]()

### Block Loading and Management

When a server starts, it:

1. Loads the model configuration from Hugging Face
2. Determines which blocks to serve based on hardware and network balance
3. Loads those blocks using `load_pretrained_block`
4. Optimizes the blocks with `convert_block` (handles quantization and tensor parallelism)
5. Creates `TransformerBackend` instances for each block

Memory consumption from blocks is carefully managed based on:
- Model architecture (hidden size, number of key-value groups)
- Data type (float32, float16, bfloat16)
- Quantization (None, Int8, NF4)
- Tensor parallelism configuration

Sources: [src/petals/server/server.py:484-533]()

## Memory Management

### Memory Cache

The `MemoryCache` system is crucial for efficient inference, particularly for autoregressive text generation. It:

1. Stores attention key/value pairs from previous steps
2. Allows for efficient processing of subsequential tokens
3. Manages memory allocation and deallocation
4. Enforces timeout policies when memory is exhausted

The cache size is configured through:
- `attn_cache_tokens`: Number of tokens that can be cached
- Cache size calculation: `2 * hidden_size * attn_cache_tokens / num_key_value_groups`

```mermaid
graph TD
    subgraph "Memory Management"
        Server["Server"] -->|"Allocates"| CacheMem["Cache Memory"]
        
        ModuleContainer -->|"Creates"| MemoryCache["MemoryCache"]
        
        TransformerBackend -->|"Uses"| MemoryCache
        ModelBlock -->|"Stores KV pairs in"| MemoryCache
        
        MemoryCache -->|"Manages"| CacheMem
    end
```

Sources: [src/petals/server/server.py:206-214](), [src/petals/server/server.py:466]()

## Connection Handling

### TransformerConnectionHandler

The `TransformerConnectionHandler` manages communication between clients and model blocks:

1. Receives inference and training requests
2. Routes requests to appropriate backends
3. Manages inference sessions and their state
4. Enforces timeouts and resource limits

Each server creates multiple handlers (controlled by `num_handlers` parameter) to process requests in parallel.

```mermaid
sequenceDiagram
    participant Client
    participant ConnectionHandler as "TransformerConnectionHandler"
    participant Backend as "TransformerBackend"
    participant MemCache as "MemoryCache"
    
    Client->>ConnectionHandler: RPC request
    ConnectionHandler->>Backend: Forward/Backward call
    Backend->>MemCache: Allocate/use cache
    Backend->>Backend: Process tensors
    Backend->>ConnectionHandler: Return result
    ConnectionHandler->>Client: RPC response
```

Sources: [src/petals/server/server.py:581-596]()

## DHT Integration and Announcement

### ModuleAnnouncerThread

The `ModuleAnnouncerThread` handles server participation in the network:

1. Periodically announces block availability to the DHT
2. Reports server status (online/joining/offline)
3. Shares performance metrics like throughput
4. Pings other servers to measure latency
5. Publishes model metadata to the network

This information is used by clients to discover available servers and optimize routing.

```mermaid
graph TD
    subgraph "DHT Integration"
        MAThread["ModuleAnnouncerThread"] -->|"Periodically announces"| DHT["Distributed Hash Table"]
        MAThread -->|"Reports"| ServerInfo["ServerInfo"]
        MAThread -->|"Measures"| Latency["Latency to other servers"]
        MAThread -->|"Publishes"| ModelInfo["ModelInfo"]
        
        ServerInfo -->|"Contains"| Status["Server Status"]
        ServerInfo -->|"Contains"| Throughput["Throughput"]
        ServerInfo -->|"Contains"| BlockRange["Block Range"]
        ServerInfo -->|"Contains"| CacheInfo["Cache Availability"]
    end
```

Sources: [src/petals/server/server.py:674-767]()

## Performance Optimization

The server implements several optimizations to maximize performance:

### Throughput Estimation

Servers report their estimated throughput (requests per second) to help clients make optimal routing decisions. This can be:
- Manually specified
- Automatically estimated based on hardware benchmarks
- Re-evaluated with the "eval" mode

Sources: [src/petals/server/server.py:234-266](), [src/petals/cli/run_server.py:108-115]()

### Runtime Optimization

The `RuntimeWithDeduplicatedPools` class optimizes resource usage by:
- Allowing multiple backends to share task pools
- Efficiently managing worker processes
- Handling batched requests

Sources: [src/petals/server/server.py:770-775]()

### Tensor Parallelism

For servers with multiple GPUs, the system supports tensor parallelism:
- Splitting model blocks across multiple devices
- Reducing per-GPU memory requirements
- Enabling efficient parallel computation

```mermaid
graph TD
    subgraph "Tensor Parallelism (Multiple GPUs)"
        Server -->|"Creates with"| TPDevices["tensor_parallel_devices"]
        TPDevices -->|"Splits blocks across"| GPU1["GPU 1"]
        TPDevices -->|"Splits blocks across"| GPU2["GPU 2"]
        TPDevices -->|"Splits blocks across"| GPUn["GPU n"]
        
        GPU1 ---|"Synchronized computation"| GPU2
        GPU2 ---|"Synchronized computation"| GPUn
    end
```

Sources: [src/petals/server/server.py:182-187](), [src/petals/cli/run_server.py:154-157]()

### Quantization

To reduce memory usage, servers can quantize model weights:
- Int8 quantization (from LLM.int8 paper)
- NF4 quantization (4-bit, from QLoRA paper)
- Automatically selected based on hardware (NF4 for CUDA, none for CPU)

Sources: [src/petals/server/server.py:189-192](), [src/petals/cli/run_server.py:150-153]()

## Configuration Parameters

The server can be configured with numerous parameters to optimize performance and resource usage:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_blocks` | Number of blocks to serve | Auto-determined based on GPU memory |
| `inference_max_length` | Maximum sequence length | 8192 for multi-query attention models, 2048 for others |
| `attn_cache_tokens` | Max tokens in attention cache | 16384 for multi-query attention models, 4096 for others |
| `torch_dtype` | Data type for computation | Auto (based on model) |
| `quant_type` | Quantization method | NF4 for CUDA, none for CPU |
| `num_handlers` | Connection handlers | 8 |
| `update_period` | DHT announcement frequency | 60 seconds |
| `balance_quality` | Rebalance threshold | 0.75 |

Sources: [src/petals/cli/run_server.py:20-167]()

## Server Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialize: "Server()"
    Initialize --> ChooseBlocks: "run()"
    ChooseBlocks --> CreateContainer: "ModuleContainer.create()"
    CreateContainer --> Ready: "ready.wait()"
    Ready --> Running: "Process requests"
    Running --> CheckBalance: "Every mean_balance_check_period"
    CheckBalance --> Running: "Balanced"
    CheckBalance --> ChooseBlocks: "Imbalanced"
    Running --> Shutdown: "shutdown()"
    Shutdown --> [*]
```

Sources: [src/petals/server/server.py:328-385](), [src/petals/server/server.py:420-428]()

## Integration with PEFT Adapters

Servers can load and serve PEFT (Parameter-Efficient Fine-Tuning) adapters:
- Supports LoRA adapters specified via the `adapters` parameter
- Adapters are loaded when blocks are initialized
- Memory requirements are calculated for adapters when determining `num_blocks`

Sources: [src/petals/server/server.py:306-316](), [src/petals/cli/run_server.py:164-165]()

This page has provided an overview of the server components in Petals. For more detailed information about specific aspects of server functionality, see the subsections on [Block Management](#3.1), [Memory Caching](#3.2), [Request Handling](#3.3), and [Performance Optimization](#3.4).

---

# Page: Block Management

# Block Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/models/mixtral/block.py](src/petals/models/mixtral/block.py)
- [src/petals/models/mixtral/model.py](src/petals/models/mixtral/model.py)
- [src/petals/server/block_utils.py](src/petals/server/block_utils.py)
- [src/petals/server/from_pretrained.py](src/petals/server/from_pretrained.py)
- [src/petals/utils/misc.py](src/petals/utils/misc.py)

</details>



## Purpose and Scope

This document explains how Petals server manages model blocks - the core units of distributed computation in Petals. Block Management encompasses loading pretrained model blocks from sources like Hugging Face Hub, creating the appropriate block objects for different model architectures, and managing their memory allocation and initialization.

For information about how blocks interact with the memory cache, see [Memory Caching](#3.2). For details on how blocks handle inference requests, see [Request Handling](#3.3).

## Overview of Block Management

```mermaid
flowchart TD
    subgraph "Block Management Architecture"
        load_pretrained_block["load_pretrained_block()"] -->|"Creates"| ModelBlock["Model Block Instance"]
        load_pretrained_block -->|"Uses"| get_model_block["get_model_block()"]
        load_pretrained_block -->|"Loads weights via"| load_state_dict["_load_state_dict_from_repo()"]
        
        get_model_block -->|"Initializes"| ModelBlock
        get_model_block -->|"Determines type with"| block_class["config.block_class"]
        
        get_block_size["get_block_size()"] -->|"Calculates"| MemoryRequirements["Memory Requirements"]
        
        ModelBlock -->|"Implemented as"| ArchSpecificBlocks["Architecture-Specific Blocks"]
        ArchSpecificBlocks -->|"Example"| WrappedMixtralBlock
    end
```

Sources: [src/petals/server/from_pretrained.py:35-75](), [src/petals/server/block_utils.py:56-65]()

Block Management in Petals centers around three key functions:
- `load_pretrained_block`: Main entry point for loading model blocks
- `get_model_block`: Creates appropriate block objects based on model architecture
- `get_block_size`: Calculates memory requirements for blocks

## Block Loading Process

```mermaid
sequenceDiagram
    participant Server as "Petals Server"
    participant LoadFunction as "load_pretrained_block()"
    participant ConfigResolver as "AutoDistributedConfig"
    participant BlockCreator as "get_model_block()"
    participant StateLoader as "_load_state_dict_from_repo()"
    participant HFHub as "Hugging Face Hub"
    participant Cache as "Disk Cache"
    
    Server->>LoadFunction: Request block load(model_name, block_index)
    LoadFunction->>ConfigResolver: from_pretrained(model_name)
    ConfigResolver-->>LoadFunction: Return config
    LoadFunction->>LoadFunction: resolve_block_dtype(config, torch_dtype)
    
    LoadFunction->>BlockCreator: Create empty block(config, layer_idx)
    BlockCreator-->>LoadFunction: Return empty block structure
    
    LoadFunction->>StateLoader: Load state dict(model_name, block_prefix)
    
    StateLoader->>Cache: Check for cached weights
    alt Cache hit
        Cache-->>StateLoader: Return cached weights
    else Cache miss
        StateLoader->>HFHub: Request model weights
        HFHub-->>StateLoader: Return model weights
        StateLoader->>Cache: Save to disk cache
    end
    
    StateLoader-->>LoadFunction: Return state_dict
    
    LoadFunction->>LoadFunction: Transfer parameters to block
    LoadFunction-->>Server: Return initialized block
```

Sources: [src/petals/server/from_pretrained.py:35-75](), [src/petals/server/from_pretrained.py:81-124]()

The block loading process involves several steps:

1. **Configuration Resolution**: If no configuration is provided, it's loaded from the model repository using `AutoDistributedConfig.from_pretrained()`.

2. **Data Type Resolution**: The function determines the appropriate torch data type using `resolve_block_dtype()`. This defaults to `bfloat16` if not specified, optimizing memory usage while maintaining numerical stability.

3. **Empty Block Initialization**: An empty block structure is created with `get_model_block()` using the accelerate library's `init_empty_weights()` context manager to avoid allocating memory for weights.

4. **State Dictionary Loading**: Model parameters are loaded from the repository or local cache using `_load_state_dict_from_repo()`, which handles both sharded (using index files) and non-sharded model formats.

5. **Parameter Setting**: Parameters are transferred to the block with the appropriate data type using `set_module_tensor_to_device()`.

## Block Creation

The `get_model_block` function creates model blocks based on the model's configuration and block class.

```mermaid
flowchart TD
    subgraph "get_model_block() Implementation"
        GetModelBlock["get_model_block(config, layer_idx=0)"] -->|"Checks"| BlockClassCheck{"config.block_class?"}
        
        BlockClassCheck -->|"WrappedMixtralBlock"| MixtralCase["Set attn_implementation"]
        MixtralCase --> CreateMixtral["config.block_class(config, layer_idx)"]
        
        BlockClassCheck -->|"Other"| OtherCase["config.block_class(config)"]
        
        CreateMixtral --> ReturnBlock["Return block instance"]
        OtherCase --> ReturnBlock
    end
```

Sources: [src/petals/server/block_utils.py:56-65]()

Block creation is architecture-specific:

1. The function checks the `block_class` specified in the configuration to determine what type of block to create.

2. For Mixtral models (`WrappedMixtralBlock`), it:
   - Configures the attention implementation using `_autoset_attn_implementation()`
   - Creates the block with both configuration and layer index parameters

3. For other architectures, it simply instantiates the block using only the configuration.

4. The created block is an empty shell that will have weights loaded later.

## Block Size Calculation

The `get_block_size` function calculates memory or disk space requirements for model blocks.

```mermaid
flowchart TD
    subgraph "get_block_size() Implementation"
        GetBlockSize["get_block_size(config, location)"] -->|"Creates empty"| EmptyBlock["get_model_block(config)"]
        EmptyBlock -->|"Counts"| ParamCount["Sum param.numel() for all parameters"]
        
        ParamCount -->|"Checks"| LocationCheck{"location?"}
        LocationCheck -->|"memory"| MemorySize["Calculate memory size"]
        LocationCheck -->|"disk"| DiskSize["Calculate disk size"]
        
        MemorySize -->|"Checks"| QuantCheck{"quant_type?"}
        QuantCheck -->|"NONE"| NoQuant["Use full dtype size"]
        QuantCheck -->|"INT8"| Int8Quant["Use 1 byte per value"]
        QuantCheck -->|"NF4"| NF4Quant["Use 4.25/8 bytes per value"]
        
        NoQuant -->|"Uses"| GetDtypeSize["get_size_in_bytes(dtype)"]
        Int8Quant --> BytesPerValue["Set bytes_per_value"]
        NF4Quant --> BytesPerValue
        
        DiskSize -->|"Uses default"| DefaultDtype["resolve_block_dtype(config, 'auto')"]
        DefaultDtype --> GetDtypeSize
        
        GetDtypeSize --> Calculate["n_params * bytes_per_value * (1 + eps)"]
        BytesPerValue --> Calculate
        
        Calculate --> ReturnSize["Return block size in bytes"]
    end
```

Sources: [src/petals/server/block_utils.py:22-53](), [src/petals/utils/misc.py:17-21]()

The size calculation process:

1. Creates an empty block to determine parameter count using `get_model_block()`
2. Calculates the number of parameters by summing `param.numel()` for all parameters
3. Applies different calculations based on the requested location:
   - **Memory calculation**: Considers quantization type
     - No quantization: Uses full data type size
     - INT8 quantization: Uses 1 byte per parameter
     - NF4 quantization: Uses 4.25/8 bytes per parameter
   - **Disk calculation**: Uses the default data type size
4. Calculates total size with a small overhead factor (eps=0.01) to account for metadata

The data type size is determined by `get_size_in_bytes()` which handles special cases for boolean and quantized types, and uses `torch.finfo` or `torch.iinfo` for standard types.

## Model-Specific Block Implementations

Different model architectures require specialized block implementations in Petals.

```mermaid
classDiagram
    class TransformerBlock {
        <<interface>>
        forward()
    }
    
    class MixtralDecoderLayer {
        self_attn
        mlp
        forward()
    }
    
    class WrappedMixtralBlock {
        layer_idx: int
        sliding_window: int
        _attn_implementation: str
        forward(hidden_states, attention_mask, layer_past)
        _reorder_cache_from_bloom()
        _reorder_cache_to_bloom()
    }
    
    TransformerBlock <|-- MixtralDecoderLayer
    MixtralDecoderLayer <|-- WrappedMixtralBlock
```

Sources: [src/petals/models/mixtral/block.py:13-113]()

Here's how the Mixtral implementation works:

1. `WrappedMixtralBlock` extends the Hugging Face `MixtralDecoderLayer` class
2. It adds Petals-specific functionality:
   - Stores the `layer_idx` for proper identification in the model sequence
   - Overrides `forward()` to handle attention masks and key-value caches in distributed setting
   - Implements cache reordering methods (`_reorder_cache_from_bloom()` and `_reorder_cache_to_bloom()`)
3. During forward pass, it:
   - Manages past key values from previous inference steps
   - Prepares appropriate attention masks based on the attention implementation 
   - Processes the hidden states through the block's layers
   - Reorders the key-value cache for compatibility with Petals' caching system

## Block Loading Flow in Practice

```mermaid
flowchart TD
    subgraph "Block Loading Flow"
        ServerStart["Server Startup"] -->|"Decides which blocks to load"| LoadDecision
        
        LoadDecision -->|"For each block"| LoadPretrained["load_pretrained_block()"]
        
        LoadPretrained -->|"1. Creates structure"| GetBlock["get_model_block()"]
        LoadPretrained -->|"2. Loads weights"| LoadStateDict["_load_state_dict_from_repo()"]
        
        LoadStateDict --> FindIndex["_find_index_file()"]
        FindIndex -->|"Checks local cache"| CacheCheck{"Cached?"}
        
        CacheCheck -->|"Yes"| UseCache["Use cached weights"]
        CacheCheck -->|"No"| DownloadWeights["Download from HF Hub"]
        
        DownloadWeights -->|"Manages space with"| FreeDiskSpace["free_disk_space_for()"]
        FreeDiskSpace --> StoreCache["Store in disk cache"]
        
        UseCache --> LoadWeights["_load_state_dict_from_local_file()"]
        StoreCache --> LoadWeights
        
        LoadWeights -->|".bin format"| PyTorchLoad["torch.load()"]
        LoadWeights -->|".safetensors format"| SafetensorsLoad["safetensors.safe_open()"]
        
        PyTorchLoad --> ReturnDict["Return state_dict"]
        SafetensorsLoad --> ReturnDict
    end
```

Sources: [src/petals/server/from_pretrained.py:35-75](), [src/petals/server/from_pretrained.py:81-124](), [src/petals/server/from_pretrained.py:131-156](), [src/petals/server/from_pretrained.py:162-214]()

The practical block loading flow includes several key features:

1. **Efficient Index File Handling**: The system first looks for an index file (either `.index.json` or direct model files) to determine what weights files need to be loaded.

2. **Format Support**: Petals supports both PyTorch's native `.bin` format and the more secure `.safetensors` format.

3. **Sharded Models**: For large models, the system handles sharded weights where different parameters are stored in separate files.

4. **Disk Space Management**: Before downloading, the system calculates required space and may clear older cached files using `free_disk_space_for()` to ensure there's enough room.

5. **Error Resilience**: The loading process includes retry logic with delays to handle network issues when fetching weights.

6. **Block Prefix Filtering**: When loading from sharded models, only parameters matching the specified block prefix are loaded, conserving memory.

## Technical Considerations

When working with Block Management in Petals, consider these technical aspects:

| Consideration | Details | Impact |
|--------------|---------|--------|
| Memory Efficiency | Blocks use `bfloat16` by default | Reduces memory usage by ~50% vs float32 |
| Quantization | Supports INT8 and NF4 quantization | Can reduce memory usage by up to 8x |
| Caching Strategy | Uses disk caching with LRU eviction | Minimizes repeated downloads |
| Error Handling | Implements retries for network issues | Improves reliability |
| Authentication | Supports HF Hub private models | Enables use of proprietary models |
| Block Sizes | Different architectures have different block sizes | Affects server memory requirements |

Sources: [src/petals/server/block_utils.py:12-19](), [src/petals/server/block_utils.py:22-53](), [src/petals/server/from_pretrained.py:162-214]()

## Conclusion

Block Management in Petals provides a robust system for loading and managing model blocks from different model architectures. It carefully balances memory efficiency, loading speed, and disk space usage to enable distributed inference on large language models. By supporting various formats, handling errors gracefully, and providing architecture-specific optimizations, it forms a critical foundation for the Petals server infrastructure.

---

# Page: Memory Caching

# Memory Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/prompt-tuning-personachat.ipynb](examples/prompt-tuning-personachat.ipynb)
- [examples/prompt-tuning-sst2.ipynb](examples/prompt-tuning-sst2.ipynb)
- [src/petals/server/backend.py](src/petals/server/backend.py)
- [src/petals/server/handler.py](src/petals/server/handler.py)
- [src/petals/server/memory_cache.py](src/petals/server/memory_cache.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_priority_pool.py](tests/test_priority_pool.py)

</details>



## Overview and Purpose

The Memory Caching system in Petals is designed to optimize the efficiency of distributed language model inference, particularly for autoregressive text generation. Its primary purpose is to store and manage attention key-value (KV) pairs across multiple inference steps, which significantly reduces computation time and memory usage during sequence generation.

When generating text with a large language model, storing past attention states avoids recomputing them for each new token, which is critical for achieving reasonable throughput during text generation. The memory caching mechanism in Petals addresses this need while efficiently handling distributed execution across multiple servers and managing limited GPU memory.

Sources: [src/petals/server/memory_cache.py:1-7](), [src/petals/server/backend.py:111-144]()

## Memory Cache Architecture

```mermaid
graph TD
    subgraph "MemoryCache System"
        MemCache["MemoryCache"]
        AllocCache["allocate_cache()"]
        UseCache["use_cache()"]
        FreeCache["_free()"]
        WaitMem["_wait_until_available()"]
        
        MemCache --> AllocCache
        MemCache --> UseCache
        AllocCache --> FreeCache
        AllocCache -->|"when memory full"| WaitMem
    end
    
    subgraph "Processes"
        ConnHandler["ConnectionHandler<br>(Worker Process)"]
        RuntimeProc["Runtime Process"]
    end
    
    ConnHandler -->|"Requests allocation"| AllocCache
    AllocCache -->|"Sends handles via pipe"| RuntimeProc
    RuntimeProc -->|"Uses tensors"| UseCache
    
    subgraph "Memory Management"
        LockMeta["_lock_metadata<br>(mp.Lock)"]
        LockMem["_lock_acquire_memory<br>(mp.Lock)"]
        CurrentSize["_current_size<br>(mp.Value)"]
        HandleCounter["_handle_counter<br>(mp.Value)"]
        Pipe["IPC Pipe"]
        FreedEvent["_memory_freed_event<br>(mp.Event)"]
    end
    
    AllocCache -->|"Acquires"| LockMeta
    AllocCache -->|"Acquires"| LockMem
    AllocCache -->|"Updates"| CurrentSize
    AllocCache -->|"Increments"| HandleCounter
    AllocCache -->|"Sends via"| Pipe
    FreeCache -->|"Sets"| FreedEvent
    WaitMem -->|"Waits on"| FreedEvent
```

The Memory Cache architecture is designed to work across multiple processes in a distributed environment. It uses multiprocessing primitives to safely manage shared memory state between the connection handler processes (which handle client requests) and the runtime process (which executes model operations).

Key components:
- **Memory Allocation Controls**: Uses locks and counters to track memory usage
- **IPC Communication**: Uses pipes to communicate between processes
- **Handle System**: Assigns unique handles to allocated tensors for reference
- **Event Signaling**: Uses events to notify waiting processes when memory becomes available

Sources: [src/petals/server/memory_cache.py:26-38](), [src/petals/server/memory_cache.py:71-107]()

## The MemoryCache Class

The `MemoryCache` class is the central component of the caching system, providing methods to allocate, use, and free memory for tensor storage. 

```mermaid
classDiagram
    class MemoryCache {
        +max_size_bytes: int
        +max_alloc_timeout: float
        -_lock_metadata: mp.Lock
        -_current_size: mp.Value
        -_enqueued_size: mp.Value
        -_handle_counter: mp.Value
        -_allocated_tensors: Dict[Handle, torch.Tensor]
        -_pipe_recv, _pipe_send: mp.Pipe
        -_lock_acquire_memory: mp.Lock
        -_memory_freed_event: mp.Event
        +current_size_bytes(): int
        +bytes_left(): int
        +handle_counter(): int
        +allocate_cache(*descriptors, timeout): AsyncContextManager
        +use_cache(*handles): ContextManager
        -_schedule_alloc(alloc_size, *descriptors, timeout): Sequence[Handle]
        -_wait_for_free_memory(alloc_size, timeout): AsyncContextManager
        -_free(alloc_size, alloc_task): None
        -_wait_until_available(allocated_size, timeout): None
    }
    
    class TensorDescriptor {
        +shape: Tuple
        +dtype: torch.dtype
        +device: torch.device
        +make_zeros(): torch.Tensor
    }
    
    class Handle {
        <<integer>>
    }
    
    class AllocationFailed {
        <<exception>>
    }
    
    MemoryCache --> TensorDescriptor: uses to describe tensors
    MemoryCache --> Handle: generates for each tensor
    MemoryCache --> AllocationFailed: raises on failure
```

Key properties and methods:
- **`max_size_bytes`**: Maximum memory allowed for the cache
- **`allocate_cache`**: Async context manager to allocate cache tensors based on descriptors
- **`use_cache`**: Context manager to access previously allocated tensors
- **`get_allocation_size`**: Calculate the memory required for a set of tensor descriptors
- **`_wait_until_available`**: Wait for sufficient memory to become available

Memory is allocated and tracked using handles, which are unique integer identifiers that refer to specific tensors in memory.

Sources: [src/petals/server/memory_cache.py:26-38](), [src/petals/server/memory_cache.py:71-108](), [src/petals/server/memory_cache.py:196-221]()

## Cache Allocation Process

The cache allocation process is an asynchronous operation that manages memory resources across multiple processes:

```mermaid
sequenceDiagram
    participant Client
    participant ConnectionHandler as "ConnectionHandler Process"
    participant MemoryCache
    participant RuntimeProcess as "Runtime Process"
    
    Client->>ConnectionHandler: Start inference_session
    ConnectionHandler->>MemoryCache: allocate_cache(*descriptors, timeout)
    MemoryCache->>MemoryCache: _wait_for_free_memory(alloc_size, timeout)
    
    alt Memory Available
        MemoryCache->>MemoryCache: _schedule_alloc(alloc_size, *descriptors)
        MemoryCache->>MemoryCache: Generate handles
        MemoryCache-->>RuntimeProcess: Send handles and descriptors via pipe
        MemoryCache-->>ConnectionHandler: Return handles
        ConnectionHandler->>RuntimeProcess: Forward inference request
        
        RuntimeProcess->>MemoryCache: use_cache(*handles)
        MemoryCache->>MemoryCache: Check pipe for new allocations
        MemoryCache->>MemoryCache: Create tensors from descriptors
        MemoryCache-->>RuntimeProcess: Return tensor references
        
        RuntimeProcess->>RuntimeProcess: Process inference step
        RuntimeProcess->>MemoryCache: Exit use_cache context
    else Memory Unavailable
        MemoryCache->>MemoryCache: Wait on _memory_freed_event
        Note over MemoryCache: If timeout occurs
        MemoryCache-->>ConnectionHandler: Raise AllocationFailed
    end
    
    ConnectionHandler->>MemoryCache: Exit allocate_cache context
    MemoryCache->>MemoryCache: _free(alloc_size, handles)
    MemoryCache-->>RuntimeProcess: Send deallocation signal
    MemoryCache->>MemoryCache: Set _memory_freed_event
```

The process involves several key steps:
1. **Request Allocation**: Connection handler requests memory allocation for a specific inference session
2. **Wait if Necessary**: If memory is not available, the system waits until sufficient memory is freed or times out
3. **Resource Management**: The system tracks allocated memory and enforces constraints on maximum usage
4. **Automatic Cleanup**: Memory is automatically freed when the allocation context is exited

This process ensures efficient memory usage while preventing resource exhaustion.

Sources: [src/petals/server/memory_cache.py:71-108](), [src/petals/server/memory_cache.py:118-144](), [src/petals/server/memory_cache.py:169-178]()

## Integration with Transformer Inference

The Memory Cache is tightly integrated with the transformer inference process, particularly for handling attention key-value pairs that need to be maintained between inference steps.

### TransformerBackend and Memory Cache

The `TransformerBackend` class uses the Memory Cache to store attention state during inference:

```mermaid
graph TD
    subgraph "TransformerBackend"
        InferenceStep["inference_step()"]
        GetDescriptors["get_inference_cache_descriptors()"]
        EstimateChunk["_estimate_max_chunk_length()"]
        ReorderCache["_reorder_cache_inplace()"]
        SelectLayer["_select_layer_past()"]
        UpdateCache["_update_cache_inplace()"]
    end
    
    subgraph "Memory Management"
        MemCache["MemoryCache"]
        UseCache["use_cache()"]
        AllocateCache["allocate_cache()"]
    end
    
    InferenceStep -->|"Uses"| UseCache
    InferenceStep -->|"Calls"| EstimateChunk
    InferenceStep -->|"Calls"| ReorderCache
    InferenceStep -->|"Calls"| SelectLayer
    InferenceStep -->|"Calls"| UpdateCache
    
    TransformHandler["TransformerConnectionHandler"] -->|"Calls"| AllocateCache
    TransformHandler -->|"Calls"| InferenceStep
    
    GetDescriptors -->|"Defines cache shapes"| AllocateCache
```

Key operations:
- **Cache Descriptors Creation**: `get_inference_cache_descriptors` defines the tensor shapes needed for caching attention states
- **Cache Access**: `inference_step` uses the allocated cache through the `use_cache` context manager
- **Cache Manipulation**: Helper methods update and maintain the cache during inference

Sources: [src/petals/server/backend.py:88-98](), [src/petals/server/backend.py:111-144](), [src/petals/server/backend.py:171-181]()

### Memory Management During Inference

During the inference process, memory is carefully managed to optimize performance:

```mermaid
graph TD
    subgraph "Inference Process"
        AllocCaches["_allocate_cache context"]
        ChunkInputs["Chunk long sequences"]
        ProcessChunks["Process each chunk"]
        UpdateKV["Update KV cache"]
    end
    
    subgraph "Memory Optimization"
        EstimateSize["_estimate_max_chunk_length"]
        ReorderCache["_reorder_cache_inplace"]
        SelectPast["_select_layer_past"]
        UpdateCache["_update_cache_inplace"]
    end
    
    AllocCaches -->|"Begin inference"| ChunkInputs
    ChunkInputs -->|"Based on"| EstimateSize
    ChunkInputs -->|"Process sequentially"| ProcessChunks
    ProcessChunks -->|"For each chunk"| UpdateKV
    
    ReorderCache -->|"Manage beam search"| AllocCaches
    SelectPast -->|"Extract prefix from cache"| ProcessChunks
    UpdateKV -->|"Uses"| UpdateCache
```

Key techniques:
1. **Chunking Long Sequences**: Inputs are divided into chunks to avoid OOM errors
2. **Prefix Caching**: Previous token states are stored and reused
3. **In-place Updates**: Cache tensors are updated in-place to avoid memory allocation
4. **Beam Search Support**: Cache reordering for beam search during generation

Sources: [src/petals/server/backend.py:111-144](), [src/petals/server/backend.py:146-152](), [src/petals/server/handler.py:132-196]()

## Handling Inference Sessions

The `TransformerConnectionHandler` manages inference sessions and coordinates memory cache allocation between client requests and server processing:

```mermaid
graph TD
    subgraph "Connection Handler"
        RpcInference["rpc_inference()"]
        AllocateCache["_allocate_cache context"]
        IterateSteps["_iterate_inference_steps()"]
        PushOutputs["_push_outputs()"]
    end
    
    subgraph "Memory Cache"
        MemCache["MemoryCache"]
        CacheAlloc["allocate_cache()"]
        CacheUse["use_cache()"]
    end
    
    subgraph "Backend Processing"
        TBackend["TransformerBackend"]
        InferenceStep["inference_step()"]
        IterateRPC["iterate_rpc_inference()"]
    end
    
    RpcInference -->|"Creates"| AllocateCache
    AllocateCache -->|"Uses"| CacheAlloc
    RpcInference -->|"Calls"| IterateSteps
    IterateSteps -->|"Provides inputs to"| IterateRPC
    IterateRPC -->|"Calls"| InferenceStep
    InferenceStep -->|"Uses"| CacheUse
    IterateRPC -->|"May call"| PushOutputs
```

The inference session handling process involves:
1. **Session Initialization**: Allocating memory for the entire session based on batch size and sequence length
2. **Incremental Processing**: Handling each inference step incrementally, reusing cached states
3. **Managing State**: Tracking and updating cached key-value pairs through the session
4. **Optimized Propagation**: Pushing intermediate outputs between servers when model blocks are distributed

Sources: [src/petals/server/handler.py:132-196](), [src/petals/server/handler.py:246-308](), [src/petals/server/handler.py:533-547]()

## Memory Cache Parameters and Tuning

The Memory Cache system can be tuned through several parameters to optimize performance and resource utilization:

| Parameter | Description | Impact |
|-----------|-------------|--------|
| `max_size_bytes` | Maximum memory allowed for cache | Controls total memory usage; should be set based on available GPU memory |
| `max_alloc_timeout` | Maximum time to wait for memory allocation | Prevents indefinite waiting when memory is constrained |
| `inference_max_length` | Maximum sequence length for inference | Affects cache size allocation; larger values require more memory |
| `max_chunk_size_bytes` | Maximum bytes for processing chunks | Controls memory usage during processing; helps avoid OOM errors |
| `batch_size` | Number of sequences processed in parallel | Affects cache allocation size; larger batches need more memory |

Efficient cache sizing is critical for performance:
- Too small: Frequent cache misses, reduced throughput
- Too large: Memory wastage, potential OOM errors

The system calculates cache requirements based on model architecture (number of heads, hidden dimensions) and inference parameters (batch size, sequence length).

Sources: [src/petals/server/backend.py:88-98](), [src/petals/server/backend.py:146-152](), [src/petals/server/memory_cache.py:26-38]()

## Error Handling and Resource Management

The Memory Cache system includes robust error handling and resource management mechanisms:

```mermaid
graph TD
    subgraph "Error States"
        AllocationFailed["AllocationFailed Exception"]
        Timeout["TimeoutError"]
        OOM["Out of Memory Condition"]
    end
    
    subgraph "Recovery Mechanisms"
        SoftFail["Graceful Failure with Error Message"]
        RetryLogic["Timeout with Retry Option"]
        ResourceRelease["Automatic Resource Release"]
    end
    
    subgraph "Prevention Strategies"
        ChunkSize["Optimize Chunk Size"]
        MaxLength["Limit Max Sequence Length"]
        CacheBudget["Enforce Memory Budget"]
    end
    
    Timeout -->|"May cause"| AllocationFailed
    OOM -->|"Prevented by"| CacheBudget
    
    AllocationFailed -->|"Results in"| SoftFail
    CacheBudget -->|"Enforced by"| MaxLength
    OOM -->|"Mitigated by"| ChunkSize
    Timeout -->|"Handled with"| RetryLogic
    AllocationFailed -->|"Triggers"| ResourceRelease
```

Key error handling features:
1. **Allocation Failure Detection**: The `AllocationFailed` exception is raised when memory cannot be allocated
2. **Timeout Management**: Configurable timeouts prevent indefinite waiting for resources
3. **Automatic Cleanup**: Resources are automatically released when contexts are exited, even in error cases
4. **Deadlock Prevention**: Careful lock ordering and event signaling prevent deadlocks

These mechanisms ensure system stability and graceful degradation under heavy load or resource constraints.

Sources: [src/petals/server/memory_cache.py:169-194](), [src/petals/server/memory_cache.py:224-225](), [tests/test_cache.py:25-73]()

## Practical Application in Text Generation

The Memory Cache system significantly improves performance in text generation scenarios, where autoregressive inference requires maintaining state across many generation steps:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant MemCache as "Memory Cache"
    participant Model
    
    Client->>Server: Start inference session (batch_size, max_length)
    Server->>MemCache: allocate_cache(batch_size, max_length)
    MemCache-->>Server: cache handles
    
    Note over Client,Model: Initial Forward Pass
    Client->>Server: Forward(input_ids)
    Server->>MemCache: use_cache(handles)
    MemCache-->>Server: cache tensors
    Server->>Model: Forward with empty past
    Model->>MemCache: Store KV pairs at prefix_length=0
    Server-->>Client: hidden_states
    
    loop For each new token
        Client->>Server: InferenceStep(new_token)
        Server->>MemCache: use_cache(handles)
        MemCache-->>Server: cached KV pairs
        Server->>Model: Forward with cached past
        Model->>MemCache: Update KV pairs at prefix_length+=1
        Server-->>Client: next_token_logits
        Client->>Client: Sample next token
    end
    
    Client->>Server: End session
    Server->>MemCache: Free cache
```

By maintaining KV cache, the system avoids recomputing attention scores for previously processed tokens. This provides several benefits:
1. **Reduced Computation**: Only new tokens need full computation
2. **Faster Generation**: Significant speed improvement for long sequences
3. **Memory Efficiency**: Reusing cached states reduces peak memory usage
4. **Optimized Network Traffic**: Minimizes data transfer between distributed servers

The examples in the repository demonstrate how this caching mechanism enables efficient interactive text generation on distributed models.

Sources: [examples/prompt-tuning-personachat.ipynb:279-302](), [examples/prompt-tuning-sst2.ipynb:301-320](), [src/petals/server/handler.py:246-308]()

## Testing and Reliability

The Memory Cache system includes comprehensive tests to ensure reliability:

| Test Category | Description | Key Aspects Tested |
|---------------|-------------|-------------------|
| Timeout Handling | Tests behavior when memory allocation times out | Proper timeout enforcement, cleanup after timeout |
| Unlimited Timeout | Tests behavior with infinite allocation timeouts | Waiting until memory becomes available |
| Cache Usage | Tests allocation, access, and freeing of cached tensors | Proper tensor handling, memory tracking |
| Concurrency | Tests multiple simultaneous allocation requests | Race condition handling, proper queuing |
| Edge Cases | Tests zero-sized tensors, immediate timeouts | Robust handling of special cases |
| Error Recovery | Tests system behavior after allocation failures | Proper error propagation, resource cleanup |

These tests verify that the caching system operates correctly under various conditions and properly manages resources even in failure scenarios.

Sources: [tests/test_cache.py:24-184]()

## Conclusion

The Memory Caching system is a critical component of Petals that enables efficient distributed inference for large language models. By carefully managing GPU memory across multiple processes and optimizing the reuse of attention states, it significantly improves performance for autoregressive text generation while preventing memory-related failures.

The system's architecture balances flexibility, performance, and resource constraints through:
- Efficient memory allocation and tracking
- Asynchronous operation and timeout management
- Optimized tensor reuse for inference
- Cross-process coordination and communication

These capabilities allow Petals to provide high-performance inference services for large language models across distributed servers with limited GPU memory resources.

---

# Page: Request Handling

# Request Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/server/backend.py](src/petals/server/backend.py)
- [src/petals/server/handler.py](src/petals/server/handler.py)
- [src/petals/server/memory_cache.py](src/petals/server/memory_cache.py)

</details>



This document details how the Petals server processes different types of requests, including forward passes, backward passes, and text generation (inference). It covers the connection handling, request routing, execution, and memory management involved in processing these requests. For information about block management and loading, see [Block Management](#3.1), and for details on the memory caching system, see [Memory Caching](#3.2).

## Request Types

The Petals server handles four primary types of RPC (Remote Procedure Call) requests:

| Request Type | Purpose | Method |
|-------------|---------|--------|
| Forward | Standard forward pass for model inference | `rpc_forward` / `rpc_forward_stream` |
| Backward | Backward pass for gradient computation during training | `rpc_backward` / `rpc_backward_stream` |
| Inference | Stateful text generation with attention cache | `rpc_inference` |
| Push | Direct tensor transfer between servers | `rpc_push` |

Sources: [src/petals/server/handler.py:352-410](), [src/petals/server/handler.py:434-488](), [src/petals/server/handler.py:132-196](), [src/petals/server/handler.py:310-318]()

## Request Handling Architecture

### Request Handler Overview

```mermaid
graph TD
    Client["Client Application"] -->|"Makes RPC requests"| ConHandler["TransformerConnectionHandler"]
    
    subgraph "Server"
        ConHandler -->|"Routes to"| ForwardPool["Forward Task Pool"]
        ConHandler -->|"Routes to"| BackwardPool["Backward Task Pool"]
        ConHandler -->|"Routes to"| InferencePool["Inference Task Pool"]
        
        ForwardPool -->|"Executes"| BackendForward["backend.forward()"]
        BackwardPool -->|"Executes"| BackendBackward["backend.backward()"]
        InferencePool -->|"Executes"| BackendInference["backend.inference_step()"]
        
        ConHandler -->|"Allocates"| MemCache["Memory Cache"]
        BackendInference -->|"Uses"| MemCache
    end
```

The `TransformerConnectionHandler` is the central component that receives and processes RPC requests from clients. It routes these requests to appropriate task pools based on their type, which then execute the corresponding methods in the `TransformerBackend`.

Sources: [src/petals/server/handler.py:55-93](), [src/petals/server/backend.py:24-36]()

### Connection Handler Initialization

```mermaid
sequenceDiagram
    participant Server as "Server"
    participant Handler as "TransformerConnectionHandler"
    participant TaskPool as "PrioritizedTaskPool"
    participant Backend as "TransformerBackend"
    
    Server->>+Handler: "__init__(module_backends, ...)"
    Handler->>Handler: "Initialize request timeout settings"
    Handler->>Handler: "Setup handler event queues"
    
    Handler->>+Backend: "Access from module_backends"
    Note over Handler,Backend: Each backend corresponds to a model block
    Backend-->>-Handler: "Return backend instances"
    
    Handler->>TaskPool: "Get task pools from backends"
    Note over Handler,TaskPool: Each backend has forward, backward, and inference pools
    
    Handler->>-Server: "Handler ready for requests"
```

Sources: [src/petals/server/handler.py:60-92]()

## Request Processing Flow

### Forward Request Handling

```mermaid
graph TD
    subgraph "Forward Request Processing"
        Client["Client"] -->|"rpc_forward(request)"| Handler["TransformerConnectionHandler"]
        Handler -->|"Deserialize tensors"| Tensors["Flat inputs"]
        Handler -->|"Extract metadata"| Metadata["Request metadata"]
        
        Tensors --> ForwardFunc["run_rpc_forward()"]
        Metadata --> ForwardFunc
        ForwardFunc -->|"Submit to"| TaskPool["Forward Task Pool"]
        
        TaskPool -->|"Execute"| Backend["TransformerBackend.forward()"]
        Backend -->|"Process tensors"| Output["Hidden states"]
        
        Output --> Serialize["_serialize_outputs()"]
        Serialize --> Response["ExpertResponse"]
        Response --> Client
    end
```

The forward request process:

1. Client sends `rpc_forward` request with input tensors
2. Handler deserializes inputs and extracts metadata
3. Request is submitted to the forward task pool
4. TransformerBackend processes the inputs
5. Outputs are serialized and sent back to the client

Sources: [src/petals/server/handler.py:352-378](), [src/petals/server/backend.py:101-104]()

### Inference Request Handling

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "TransformerConnectionHandler"
    participant Cache as "MemoryCache"
    participant Backend as "TransformerBackend"
    
    Client->>+Handler: "rpc_inference(request)"
    Handler->>Handler: "Extract metadata and session_id"
    
    Handler->>+Cache: "allocate_cache(batch_size, max_length)"
    Cache-->>-Handler: "Return cache handles"
    
    alt Session with ID exists
        Handler->>Handler: "Use existing session"
    else New session
        Handler->>Handler: "Create new session in _managed_session"
    end
    
    loop For each inference step
        alt New request from client
            Client->>Handler: "Next token"
        else Pushed from another server
            Note over Handler: "Receive from _session_queue"
        end
        
        Handler->>+Backend: "inference_step(hidden_states, ...)"
        Backend->>Cache: "use_cache() with handles"
        Cache-->>Backend: "Return cached KV tensors"
        Backend->>Backend: "Process with attention cache"
        Backend-->>-Handler: "Return output hidden states"
        
        opt Push to next server
            Handler->>Handler: "_push_outputs()"
        end
        
        Handler-->>Client: "Yield response"
    end
    
    Handler->>Cache: "Free cache"
    Handler-->>-Client: "End session"
```

The inference request process:

1. Client initiates an inference session with initial inputs
2. Handler allocates memory cache for attention key/value states
3. For each step in generation:
   - Receive new token from client or from another server (push)
   - Process through model blocks with cached attention
   - Optionally push outputs to the next server
   - Return output to client
4. Free cache when session ends

Sources: [src/petals/server/handler.py:132-196](), [src/petals/server/handler.py:247-305](), [src/petals/server/backend.py:112-144]()

## Memory Management During Inference

The attention cache is a critical component for efficient text generation, as it allows the model to avoid recomputing attention for previously processed tokens.

### Cache Allocation Process

```mermaid
graph TD
    subgraph "Attention Cache Allocation"
        InferenceReq["Inference Request"] -->|"Start"| AllocCache["allocate_cache()"]
        
        AllocCache -->|"Calculate"| CacheSize["Required cache size per device"]
        CacheSize -->|"Check"| MemAvail["Available memory"]
        
        MemAvail -->|"If sufficient"| Schedule["_schedule_alloc()"]
        Schedule -->|"Acquire lock"| MetadataLock["_lock_metadata"]
        
        MetadataLock -->|"Reserve"| Handles["Create cache handles"]
        Handles -->|"Allocate tensors"| Tensors["Create cache tensors"]
        
        Tensors --> UseCache["use_cache()"]
        UseCache -->|"During inference"| InferenceStep["inference_step()"]
        
        InferenceStep -->|"End"| FreeCache["Free cache"]
    end
```

Sources: [src/petals/server/memory_cache.py:71-107](), [src/petals/server/memory_cache.py:195-221]()

### Cache Usage in Inference

```mermaid
graph TD
    subgraph "Inference Step with Cache"
        Start["inference_step() start"] -->|"1. Get cache"| UseCache["use_cache(cache_handles)"]
        UseCache -->|"2. Reorder if needed"| Reorder["_reorder_cache_inplace()"]
        
        Reorder -->|"3. Extract past KVs"| SelectPast["_select_layer_past()"]
        SelectPast -->|"4. Process input"| ForwardChunk["module.forward()"]
        
        ForwardChunk -->|"5. Update cache"| UpdateCache["_update_cache_inplace()"]
        UpdateCache -->|"6. Return"| Output["Return output hidden states"]
    end
```

The inference step uses the memory cache to store attention key/value states:

1. Access allocated cache tensors
2. Reorder cache if hypothesis IDs are provided
3. Extract past key/values at the correct prefix position
4. Process input through model blocks
5. Update cache with new key/value states
6. Return output hidden states

Sources: [src/petals/server/backend.py:112-144](), [src/petals/server/backend.py:154-181]()

## Task Pools and Batching

Petals uses task pools to efficiently batch and process requests, which improves throughput.

```mermaid
graph TD
    subgraph "Request Batching System"
        Request1["Request 1"] -->|"Submit"| TaskPool["PrioritizedTaskPool"]
        Request2["Request 2"] -->|"Submit"| TaskPool
        Request3["Request 3"] -->|"Submit"| TaskPool
        
        TaskPool -->|"Batch when possible"| BatchedTask["Batched Task"]
        TaskPool -->|"Prioritize by points"| Priority["Task Priority"]
        
        BatchedTask -->|"Execute"| ProcessFunc["Processing Function"]
        ProcessFunc -->|"Return results"| TaskPool
        
        TaskPool -->|"Unbatch"| Results["Individual Results"]
        Results -->|"Return to"| Clients["Client Responses"]
    end
```

Each `TransformerBackend` maintains three task pools:

1. **Forward Pool**: Handles forward pass requests
2. **Backward Pool**: Handles backward pass requests 
3. **Inference Pool**: Handles inference steps for text generation

These pools can be merged (especially inference pools) to improve batching efficiency when processing requests across multiple blocks.

Sources: [src/petals/server/backend.py:52-63](), [src/petals/server/backend.py:201-214]()

## Session Management for Inference

For inference requests, Petals maintains sessions to track state across multiple steps of text generation.

```mermaid
graph TD
    subgraph "Inference Session Management"
        Client["Client"] -->|"Create session"| Handler["TransformerConnectionHandler"]
        
        Handler -->|"1. Create"| SessionQueue["_session_queues[session_id]"]
        Handler -->|"2. Track"| SessionHandler["_session_handlers[session_id]"]
        
        SessionQueue -->|"Receive tokens"| GetFromQueue["_get_from_session_queue()"]
        Client -->|"New tokens"| PutIntoQueue["_put_into_session_queue()"]
        
        subgraph "Server-to-Server Communication"
            Server1["Server 1"] -->|"Push outputs"| RpcPush["rpc_push()"]
            RpcPush -->|"Put in queue"| PutIntoQueue
        end
        
        GetFromQueue -->|"Process"| InferenceStep["inference_step()"]
        InferenceStep -->|"Generate output"| Client
    end
```

Session management enables:

1. Stateful processing across multiple inference steps
2. Direct server-to-server communication through the push mechanism
3. Efficient coordination between handlers in multi-process setups

Sources: [src/petals/server/handler.py:197-244](), [src/petals/server/handler.py:310-318](), [src/petals/server/handler.py:320-350]()

## Cross-Server Communication

For large models distributed across multiple servers, Petals uses a push mechanism to transfer activations directly between servers.

```mermaid
sequenceDiagram
    participant Client
    participant Server1 as "Server 1 (Blocks 0-3)"
    participant Server2 as "Server 2 (Blocks 4-7)"
    participant Server3 as "Server 3 (Blocks 8-11)"
    
    Client->>Server1: "rpc_inference(input)"
    Server1->>Server1: "Process blocks 0-3"
    
    opt Direct pushing enabled
        Server1->>Server2: "rpc_push(hidden_states, session_id)"
        Server2->>Server2: "Process blocks 4-7"
        Server2->>Server3: "rpc_push(hidden_states, session_id)"
        Server3->>Server3: "Process blocks 8-11"
        Server3->>Client: "Final output"
    else Client routing
        Server1->>Client: "Output from blocks 0-3"
        Client->>Server2: "rpc_inference(hidden_states)"
        Server2->>Client: "Output from blocks 4-7"
        Client->>Server3: "rpc_inference(hidden_states)"
        Server3->>Client: "Final output"
    end
```

The push mechanism allows servers to communicate directly with each other, reducing the need for client intermediation and improving efficiency for distributed inference.

Sources: [src/petals/server/handler.py:320-350](), [src/petals/server/handler.py:310-318]()

## Error Handling and Timeouts

Petals implements several timeout mechanisms to ensure system stability:

| Timeout Type | Purpose | Default Value |
|--------------|---------|---------------|
| Request Timeout | Maximum time for overall request processing | Set during initialization |
| Session Timeout | Maximum time a session can be inactive | Set during initialization |
| Step Timeout | Maximum time to wait for next inference step | Set during initialization |
| Allocation Timeout | Maximum time to wait for cache allocation | Configurable per request |

These timeouts help prevent resource exhaustion and ensure that unresponsive clients don't block server resources indefinitely.

Sources: [src/petals/server/handler.py:60-92](), [src/petals/server/handler.py:138-144](), [src/petals/server/handler.py:291-305]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/models/bloom/block.py](src/petals/models/bloom/block.py)
- [src/petals/models/llama/block.py](src/petals/models/llama/block.py)
- [src/petals/server/throughput.py](src/petals/server/throughput.py)
- [tests/test_optimized_layers.py](tests/test_optimized_layers.py)

</details>



## Purpose and Scope

This page documents the server-side performance optimizations implemented in Petals to enhance throughput and reduce latency when serving large language model blocks. It focuses on the technical approaches used to maximize computational efficiency, optimize memory usage, and handle network constraints. For client-side optimizations and routing strategies, see [Routing and Sequence Management](#4.3).

## Throughput Measurement System

Petals implements a sophisticated throughput measurement system that allows servers to report their capabilities accurately to the network. This information is crucial for efficient load balancing and request routing.

```mermaid
flowchart TD
    subgraph "Throughput Measurement System"
        MT["measure_throughput_info"] --> MCR["measure_compute_rps"]
        MT --> MNR["measure_network_rps"]
        
        MCR --> |"Measures"| FC["Forward Throughput"]
        MCR --> |"Measures"| IC["Inference Throughput"]
        MNR --> |"Measures"| NT["Network Throughput"]
        
        FC --> CR["Compute RPS"]
        IC --> CR
        NT --> NR["Network RPS"]
        
        CR --> TH["Server Throughput"]
        NR --> TH
        
        TH --> |"Adjusted by"| RP["Relay Penalty"]
        TH --> |"Limited by"| BU["Blocks Used"]
    end
    
    TH --> DHT["Report to DHT"]
    
    class MT,MCR,MNR,TH highlight
```

Diagram: Throughput Measurement in Petals

Sources: [src/petals/server/throughput.py:37-108]()

### Compute Throughput Measurement

The system measures two types of computation performance:

1. **Forward Pass Throughput**: Measures how many tokens per second the server can process during a full forward pass with multiple tokens (batch processing)
2. **Inference Throughput**: Measures performance during token-by-token generation

The actual throughput calculation considers that most requests will only use a subset of the blocks hosted on a server:

```
average_blocks_used = (num_blocks + 1) / 2
throughput = forward_rps / average_blocks_used
```

Sources: [src/petals/server/throughput.py:98-100]()

### Network Throughput Measurement

The system also measures network bandwidth using speedtest to determine the maximum number of tokens that can be transmitted per second:

```python
network_rps = min(download_speed, upload_speed) / bits_per_request
```

If a server is only reachable through a relay, a penalty factor is applied to account for the additional latency:

```python
network_rps = network_rps * (relay_penalty if reachable_via_relay else 1)
```

The final reported throughput is the minimum of compute and network throughput:

```python
throughput = min(compute_throughput, network_rps)
```

Sources: [src/petals/server/throughput.py:147-175](), [src/petals/server/throughput.py:102-103]()

## Model-Specific Optimizations

Petals implements model-specific optimizations for different model architectures, particularly for LLaMA and BLOOM models.

```mermaid
classDiagram
    class WrappedModelBlock {
        <<interface>>
        +forward(hidden_states, attention_mask, use_cache, layer_past)
    }
    
    class LlamaDecoderLayer {
        +forward()
    }
    
    class OptimizedLlamaDecoderLayer {
        -pre_attn_graph
        -post_attn_graph
        +_optimized_input_layernorm()
        +_optimized_output_layernorm()
        +forward()
    }
    
    class WrappedLlamaBlock {
        +forward()
        -_reorder_cache_from_bloom_to_llama()
        -_reorder_cache_from_llama_to_bloom()
    }
    
    class BloomBlock {
        +forward()
    }
    
    class WrappedBloomBlock {
        +forward()
    }
    
    class OptimizedLlamaAttention {
        -_rotary_graph
        +_optimized_apply_rotary()
        +forward()
    }
    
    WrappedModelBlock <|.. WrappedLlamaBlock
    WrappedModelBlock <|.. WrappedBloomBlock
    LlamaDecoderLayer <|-- OptimizedLlamaDecoderLayer
    OptimizedLlamaDecoderLayer <|-- WrappedLlamaBlock
    BloomBlock <|-- WrappedBloomBlock
    OptimizedLlamaDecoderLayer *-- OptimizedLlamaAttention
```

Diagram: Optimized Model Block Hierarchy

Sources: [src/petals/models/llama/block.py:32-300](), [src/petals/models/bloom/block.py:15-45]()

### LLaMA Optimizations

LLaMA models in Petals feature several optimizations:

1. **CUDA Graph Optimization**: For operations like rotary position embeddings and layer normalization, CUDA graphs are used to optimize recurring operations during inference. This eliminates overheads from re-executing the same computation patterns.

2. **Token-by-Token Generation Optimization**: Special code paths are activated when generating tokens one at a time (sequence length = 1), which is common during autoregressive generation:

```python
if hidden_states.size(1) == 1 and torch.is_inference_mode_enabled() and hidden_states.device.type == "cuda":
    hidden_states = self._optimized_input_layernorm(hidden_states)
else:
    hidden_states = self.input_layernorm(hidden_states)
```

3. **Cache Format Adaptation**: The wrapped block handles translation between different cache formats used in different model architectures, allowing for a unified interface:

```python
def _reorder_cache_from_bloom_to_llama(self, key_value: Tuple[torch.Tensor], batch_size: int, seq_length: int):
    # Convert from Bloom format to LLaMA format
    key_states, value_states = key_value
    key_states = key_states.permute(0, 2, 1)
    key_states = key_states.view(batch_size, self.self_attn.num_key_value_heads, seq_length, self.self_attn.head_dim)
    value_states = value_states.view(*key_states.shape)
    return (key_states, value_states)
```

Sources: [src/petals/models/llama/block.py:130-156](), [src/petals/models/llama/block.py:184-209](), [src/petals/models/llama/block.py:280-300]()

### BLOOM Optimizations

BLOOM models use a simpler wrapper that adapts the Hugging Face implementation to the Petals interface:

- Handles attention masks and alibi tensors automatically
- Adapts to the expected interface for key-value caching

While less extensively optimized than LLaMA, the wrapper ensures consistent behavior across model families.

Sources: [src/petals/models/bloom/block.py:15-45]()

## Memory and Computation Optimizations

Petals implements several strategies to optimize memory usage and computation efficiency.

### CUDA Graphs for Inference

For GPU inference, Petals uses CUDA graphs to optimize frequently executed operations:

```mermaid
flowchart TD
    subgraph "Without CUDA Graphs"
        OP1["Launch Operation"] --> KL1["CUDA Kernel Launch"]
        KL1 --> OH1["Overhead"]
        OH1 --> EX1["Execution"]
        EX1 --> OH2["Overhead"]
        OH2 --> RT1["Return to Python"]
    end
    
    subgraph "With CUDA Graphs"
        OP2["Launch Graph"] --> EX2["Graph Execution"]
        EX2 --> RT2["Return to Python"]
    end
```

Diagram: CUDA Graph Optimization

Sources: [src/petals/models/llama/block.py:32-42](), [src/petals/models/llama/block.py:140-155]()

The system creates optimized graph functions for:

1. **Rotary Position Embeddings**: Used in transformer models for positional encoding
2. **Layer Normalization**: Used throughout transformer networks to stabilize activations

### Tensor Parallelism

Petals supports tensor parallelism across multiple devices to accelerate computation. The throughput measurement takes into account the configuration of tensor-parallel devices:

```python
cache_key = f"model_{model_name}"
cache_key += f"_device_{get_device_name(device).replace(' ', '_')}"
cache_key += f"_dtype_{get_dtype_name(dtype, quant_type)}"
if len(tensor_parallel_devices) > 1:
    for i, device_i in enumerate(tensor_parallel_devices):
        cache_key += f"_tp{i}_{get_device_name(device_i).replace(' ', '_')}"
```

When computing throughput metrics, the system aggregates performance across all devices used for tensor parallelism.

Sources: [src/petals/server/throughput.py:66-70](), [src/petals/server/throughput.py:205-233]()

### Quantization Support

Petals supports various quantization types to reduce memory usage and potentially accelerate computation. The throughput measurement takes into account the quantization type used:

```python
def get_dtype_name(dtype: torch.dtype, quant_type: QuantType) -> str:
    name = str(dtype).replace("torch.", "")
    if quant_type != QuantType.NONE:
        name += f", quantized to {quant_type.name.lower()}"
    return name
```

Sources: [src/petals/server/throughput.py:251-255]()

## Network-Aware Optimizations

Petals is designed to operate in a distributed environment where network conditions can significantly impact performance.

```mermaid
flowchart TD
    subgraph "Network Throughput Factors"
        DS["Download Speed"] --> MIN["min(download, upload)"]
        US["Upload Speed"] --> MIN
        
        MIN --> DIV["Divide by bits_per_request"]
        DIV --> NR["Network RPS"]
        
        NR --> RP{"Reachable via Relay?"}
        RP -->|"Yes"| PEN["Apply Relay Penalty"]
        RP -->|"No"| NRP["No Penalty"]
        
        PEN --> FNR["Final Network RPS"]
        NRP --> FNR
    end
    
    subgraph "Throughput Decision"
        CT["Compute Throughput"] --> COMP
        FNR --> COMP{"Compare"}
        
        COMP -->|"min()"| FT["Final Throughput"]
    end
```

Diagram: Network-Aware Throughput Calculation

Sources: [src/petals/server/throughput.py:147-175](), [src/petals/server/throughput.py:102-103]()

### Network Throughput Measurement

The system measures network throughput using a separate process to avoid interfering with the main application:

```python
def _measure_bits_per_second(pipe_send: mp.Pipe):
    try:
        s = speedtest.Speedtest()
        s.get_servers()
        s.get_best_server()
        s.download()
        s.upload()
        pipe_send.send(s.results.dict())
    except Exception as e:
        pipe_send.send({"exception": repr(e)})
```

The network throughput calculation considers that clients usually send 16-bit tensors for forward/backward passes:

```python
bits_per_request = config.hidden_size * 16
```

Sources: [src/petals/server/throughput.py:178-187](), [src/petals/server/throughput.py:150]()

### Relay Penalties

When a server is only reachable through a relay, a penalty factor (default: 0.2) is applied to account for the additional latency:

```python
network_rps = throughput_info["network_rps"] * (relay_penalty if reachable_via_relay else 1)
```

This ensures that routing decisions take into account the potential performance impact of going through relay nodes.

Sources: [src/petals/server/throughput.py:102]()

### Caching Mechanism

Throughput measurements are cached to avoid repeated measurements:

```python
if cache_key not in cache:
    cache[cache_key] = measure_throughput_info(
        config, device, dtype, quant_type=quant_type, tensor_parallel_devices=tensor_parallel_devices
    )
    
    try:
        os.makedirs(cache_path.parent, exist_ok=True)
        with open(cache_path, "w") as cache_fd:
            json.dump(cache, cache_fd)
    except Exception:
        logger.exception(f"Failed to save throughput info in {cache_path}")
```

This ensures that the system doesn't repeatedly perform computationally expensive benchmarks when the underlying hardware and configuration haven't changed.

Sources: [src/petals/server/throughput.py:82-92]()

## Performance Testing

Petals includes tests to ensure that optimized implementations produce the same outputs as the unoptimized ones, ensuring correctness while improving performance:

```python
def test_optimized_block(device):
    # ...
    with torch.inference_mode():
        for length in [10, 1, 1, 1]:
            dummy_input = torch.randn(1, length, config.hidden_size, device=device, dtype=dtype)
            block_output, cache = block(dummy_input, layer_past=cache, use_cache=True)
            unopt_block_output, unopt_cache = unopt_block(dummy_input, layer_past=unopt_cache, use_cache=True)
            assert torch.allclose(block_output, unopt_block_output, atol=1e-6, rtol=0), length
            assert torch.allclose(cache[0], unopt_cache[0], atol=1e-6, rtol=0), length
            assert torch.allclose(cache[1], unopt_cache[1], atol=1e-6, rtol=0), length
```

These tests ensure that optimizations don't introduce numerical instabilities or incorrect results.

Sources: [tests/test_optimized_layers.py:187-224]()

---

# Page: Client Components

# Client Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/client/__init__.py](src/petals/client/__init__.py)
- [src/petals/client/inference_session.py](src/petals/client/inference_session.py)
- [src/petals/client/remote_forward_backward.py](src/petals/client/remote_forward_backward.py)
- [src/petals/client/remote_sequential.py](src/petals/client/remote_sequential.py)
- [src/petals/client/routing/__init__.py](src/petals/client/routing/__init__.py)
- [src/petals/client/sequential_autograd.py](src/petals/client/sequential_autograd.py)
- [src/petals/dht_utils.py](src/petals/dht_utils.py)

</details>



The Client Components in Petals provide the interface and functionality that allow applications to interact with distributed language models running across the network. This page documents the client-side architecture, which manages connections to remote servers, orchestrates distributed model execution, and presents a PyTorch-compatible API to developers.

For server-side implementation details, see [Server Components](#3).

## Overview of Client Architecture

The Petals client architecture is designed to make distributed inference and training feel like working with a regular Hugging Face Transformers model. It abstracts away the complexities of distributed execution, routing, and fault tolerance while maintaining compatibility with the PyTorch ecosystem.

```mermaid
graph TD
    subgraph "Client Components"
        RemoteSeq["RemoteSequential"] -->|"Uses"| SeqManager["RemoteSequenceManager"]
        RemoteSeq -->|"Creates"| InfSession["InferenceSession"]
        InfSession -->|"Creates"| ServerSessions["_ServerInferenceSession(s)"]
        
        SeqManager -->|"Discovers servers"| DHT["Distributed Hash Table"]
        SeqManager -->|"Manages"| RoutingInfo["RemoteSpanInfo"]
        
        ServerSessions -->|"Makes RPC calls"| RemoteFB["Remote Forward/Backward"]
        
        RemoteSeq -->|"Uses for training"| SeqAutograd["_RemoteSequentialAutogradFunction"]
        SeqAutograd -->|"Distributes work"| SeqForward["sequential_forward"]
        SeqAutograd -->|"Distributes work"| SeqBackward["sequential_backward"]
    end
    
    subgraph "Server Network"
        DHT --- Servers["Petals Servers"]
        ServerSessions -->|"Communicates with"| Servers
        RemoteFB -->|"Calls RPCs on"| Servers
    end
```

Sources: [src/petals/client/remote_sequential.py:20-112](), [src/petals/client/inference_session.py:26-220]()

## Key Components and Their Relationships

The client architecture consists of several interconnected components that work together to provide a seamless interface to distributed language models:

```mermaid
classDiagram
    class RemoteSequential {
        +sequence_manager
        +active_session
        +forward()
        +inference_session()
        +use_session()
    }
    
    class RemoteSequenceManager {
        +block_uids
        +make_sequence()
        +get_request_metadata()
        +on_request_success()
        +on_request_failure()
    }
    
    class InferenceSession {
        +num_blocks
        +position
        +step()
        +close()
    }
    
    class _ServerInferenceSession {
        +session_id
        +span
        +uid
        +position
        +step()
        +close()
    }
    
    class _RemoteSequentialAutogradFunction {
        +forward()
        +backward()
    }
    
    RemoteSequential --> RemoteSequenceManager : manages
    RemoteSequential --> InferenceSession : creates
    InferenceSession --> _ServerInferenceSession : creates
    RemoteSequential ..> _RemoteSequentialAutogradFunction : uses for training
```

Sources: [src/petals/client/remote_sequential.py:20-112](), [src/petals/client/inference_session.py:26-220](), [src/petals/client/sequential_autograd.py:223-277]()

## RemoteSequential: Main Interface

The `RemoteSequential` class serves as the primary interface for clients interacting with distributed language models. It mimics the behavior of PyTorch's `nn.Sequential` but operates on remote model blocks.

### Initialization and Configuration

`RemoteSequential` is initialized with a `ClientConfig` and optionally a custom `RemoteSequenceManager`. If no sequence manager is provided, it creates one based on the configuration.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant RemoteSeq as "RemoteSequential"
    participant SeqManager as "RemoteSequenceManager"
    participant DHT as "Distributed Hash Table"
    
    Client->>RemoteSeq: "__init__(config, ...)"
    alt Custom sequence_manager provided
        RemoteSeq->>RemoteSeq: Use provided sequence_manager
    else No custom sequence_manager
        RemoteSeq->>RemoteSeq: Generate block_uids from config
        RemoteSeq->>SeqManager: "Create new(config, block_uids, dht, ...)"
        SeqManager->>DHT: Connect
    end
    Client->>RemoteSeq: "forward(inputs, prompts)"
    alt active_session exists
        RemoteSeq->>RemoteSeq: "active_session.step(inputs, prompts)"
    else No active session
        RemoteSeq->>RemoteSeq: "_RemoteSequentialAutogradFunction.apply()"
    end
```

Sources: [src/petals/client/remote_sequential.py:20-49]()

### Forward Pass and Sessions

`RemoteSequential` supports two modes of operation:
1. **Default mode**: Uses `_RemoteSequentialAutogradFunction` for regular forward/backward passes
2. **Session mode**: Uses an `InferenceSession` for multi-step inference (useful for text generation)

The session mode is activated using context managers:

```python
with model.inference_session(max_length=512):
    outputs = model(inputs)  # Uses InferenceSession internally
```

Sources: [src/petals/client/remote_sequential.py:52-95]()

## InferenceSession: Managing Multi-Step Inference

The `InferenceSession` class manages multi-step inference across a sequence of remote transformer blocks. It provides fault tolerance and handles server failures transparently.

### Session Structure and Operation

```mermaid
graph TD
    subgraph "InferenceSession"
        Step["step()"] --> UpdateSeq["_update_sequence()"]
        UpdateSeq --> MakeSeq["sequence_manager.make_sequence()"]
        UpdateSeq --> EnterSessions["_enter_server_sessions()"]
        Step --> ServerStep["server_session.step()"]
    end
    
    subgraph "For each server in path"
        ServerSession["_ServerInferenceSession"] --> RPC["RPC inference"]
        ServerSession --> Cache["Maintains history & position"]
    end
    
    Step -->|"Input tensor"| ServerSession
    ServerSession -->|"Output tensor"| Step
```

Sources: [src/petals/client/inference_session.py:220-414]()

### Key Features of InferenceSession

1. **Fault Tolerance**: Automatically retries on server failures
2. **Position Tracking**: Maintains a consistent position across all servers
3. **Caching**: Servers maintain attention caches for efficient processing
4. **Server-to-Server Communication**: Optionally enables direct server-to-server communication

The session creates a series of `_ServerInferenceSession` instances, each managing the connection to a specific server that hosts one or more model blocks.

Sources: [src/petals/client/inference_session.py:284-362]()

## _ServerInferenceSession: Server-Specific Connection

Each `_ServerInferenceSession` represents a connection to a specific server hosting a span of model blocks. It handles:

1. Creating and maintaining an RPC connection
2. Sending input tensors to the server
3. Receiving output tensors
4. Managing server-side caching

```mermaid
sequenceDiagram
    participant InfSession as "InferenceSession"
    participant ServerSession as "_ServerInferenceSession"
    participant Server as "Petals Server"
    
    InfSession->>ServerSession: "create(span, uid, ...)"
    ServerSession->>Server: "stub.rpc_inference()"
    ServerSession-->>InfSession: Return session
    
    InfSession->>ServerSession: "step(inputs, prompts, hypo_ids)"
    ServerSession->>ServerSession: Update history
    ServerSession->>ServerSession: Serialize inputs
    ServerSession->>Server: Send request
    Server-->>ServerSession: Return outputs
    ServerSession->>ServerSession: Update position
    ServerSession-->>InfSession: Return outputs
```

Sources: [src/petals/client/inference_session.py:26-218]()

## Distributed Autograd Function

For training and single-pass inference, Petals uses `_RemoteSequentialAutogradFunction`, a custom PyTorch autograd function that:

1. Splits input data into batches for efficient processing
2. Performs parallel forward passes across servers
3. Handles gradient propagation during backward passes

```mermaid
graph TD
    subgraph "Forward Pass"
        Forward["forward()"] --> SplitBatches["Split into batches"]
        SplitBatches --> GatherForward["_gather_forward()"]
        GatherForward --> ParForward["Parallel sequential_forward()"]
        ParForward --> CatOutputs["Concatenate outputs"]
    end
    
    subgraph "Backward Pass"
        Backward["backward()"] --> SplitGrads["Split gradients"]
        SplitGrads --> GatherBackward["_gather_backward()"]
        GatherBackward --> ParBackward["Parallel sequential_backward()"]
        ParBackward --> CatGrads["Concatenate gradients"]
    end
```

Sources: [src/petals/client/sequential_autograd.py:223-277]()

### Sequential Forward and Backward

The `sequential_forward` and `sequential_backward` functions manage distributed execution across servers:

1. Construct a routing path using `make_sequence()`
2. Execute forward/backward passes on each server
3. Handle server failures with retries and rerouting

These functions ensure fault tolerance by reconstructing paths when servers fail.

Sources: [src/petals/client/sequential_autograd.py:26-196]()

## Remote Forward and Backward Calls

At the lowest level, the client components use RPC calls to execute operations on remote servers:

```mermaid
flowchart TD
    subgraph "Remote Function Calls"
        RunForward["run_remote_forward()"] --> SerializeF["Serialize tensors"]
        SerializeF --> SizeCheck["Check payload size"]
        SizeCheck --> ForwardChoice{"Size > threshold?"}
        ForwardChoice -->|"Yes"| StreamF["_forward_stream()"]
        ForwardChoice -->|"No"| UnaryF["_forward_unary()"]
        
        RunBackward["run_remote_backward()"] --> SerializeB["Serialize tensors"]
        SerializeB --> SizeCheckB["Check payload size"]
        SizeCheckB --> BackwardChoice{"Size > threshold?"}
        BackwardChoice -->|"Yes"| StreamB["_backward_stream()"]
        BackwardChoice -->|"No"| UnaryB["_backward_unary()"]
    end
    
    UnaryF -->|"RPC call"| ServerF["Server rpc_forward"]
    StreamF -->|"Streaming RPC"| ServerF
    
    UnaryB -->|"RPC call"| ServerB["Server rpc_backward"]
    StreamB -->|"Streaming RPC"| ServerB
```

Sources: [src/petals/client/remote_forward_backward.py:67-149]()

### Adaptive Payload Handling

The RPC functions automatically choose between:
- **Unary mode**: For smaller payloads, using single RPC calls
- **Streaming mode**: For larger payloads, splitting them into chunks

This ensures efficient handling of both small and large tensor operations.

Sources: [src/petals/client/remote_forward_backward.py:21-65]()

## Data Flow During Inference

The following diagram illustrates the flow of data during a typical inference operation:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant RemoteSeq as "RemoteSequential"
    participant InfSession as "InferenceSession"
    participant ServerSessions as "_ServerInferenceSession(s)"
    participant Servers as "Petals Servers"
    
    Client->>RemoteSeq: "model.inference_session(max_length=512)"
    RemoteSeq->>InfSession: Create InferenceSession
    Client->>RemoteSeq: "model(inputs)"
    RemoteSeq->>InfSession: "step(inputs)"
    
    InfSession->>InfSession: Create ServerSessions if needed
    
    loop For each server in sequence
        InfSession->>ServerSessions: "step(inputs, prompts)"
        ServerSessions->>Servers: RPC request with inputs
        Servers->>Servers: Process through blocks
        Servers-->>ServerSessions: Return outputs
        ServerSessions-->>InfSession: Return outputs
        InfSession->>InfSession: inputs = outputs (for next server)
    end
    
    InfSession-->>RemoteSeq: Return final outputs
    RemoteSeq-->>Client: Return outputs
```

Sources: [src/petals/client/inference_session.py:284-362](), [src/petals/client/remote_sequential.py:52-58]()

## Summary

The Petals client components provide a PyTorch-compatible interface to distributed language models. They handle the complexities of:

| Component | Responsibility |
|-----------|----------------|
| `RemoteSequential` | Main interface mimicking PyTorch modules |
| `RemoteSequenceManager` | Server discovery and routing |
| `InferenceSession` | Multi-step inference and fault tolerance |
| `_ServerInferenceSession` | Server-specific connection management |
| `_RemoteSequentialAutogradFunction` | Distributed autograd for training |
| Remote RPC functions | Low-level communication with servers |

This architecture enables seamless interaction with large language models distributed across multiple machines, with built-in fault tolerance and efficient routing.

Sources: [src/petals/client/__init__.py:1-4](), [src/petals/client/remote_sequential.py:20-112](), [src/petals/client/inference_session.py:26-414](), [src/petals/client/sequential_autograd.py:26-277]()

---

# Page: Remote Sequential Execution

# Remote Sequential Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/client/__init__.py](src/petals/client/__init__.py)
- [src/petals/client/remote_sequential.py](src/petals/client/remote_sequential.py)
- [src/petals/client/routing/__init__.py](src/petals/client/routing/__init__.py)
- [src/petals/dht_utils.py](src/petals/dht_utils.py)
- [tests/test_block_exact_match.py](tests/test_block_exact_match.py)
- [tests/test_chained_calls.py](tests/test_chained_calls.py)
- [tests/test_remote_sequential.py](tests/test_remote_sequential.py)

</details>



Remote Sequential Execution is a core mechanism in Petals that enables distributed inference of large language models across multiple servers. This page explains how the `RemoteSequential` class orchestrates the execution of transformer blocks hosted across different nodes in the network, allowing models too large for a single machine to be run collaboratively.

For information about how the client routes specific requests to appropriate servers, see [Routing and Sequence Management](#4.3). For details about how inference sessions manage state during text generation, see [Inference Sessions](#4.2).

## 1. Overview of Remote Sequential Execution

The Remote Sequential Execution system allows transformer layers to be distributed across multiple machines while maintaining the sequential processing pattern required by these models. It provides a familiar PyTorch `nn.Module`-like interface that hides the complexities of distributed execution.

```mermaid
flowchart TB
    subgraph "Client Application"
        App["Application Code"]
    end

    subgraph "RemoteSequential System"
        RS["RemoteSequential"]
        RSM["RemoteSequenceManager"]
        IS["InferenceSession"]
        AF["_RemoteSequentialAutogradFunction"]
    end

    subgraph "Network"
        DHT["Distributed Hash Table"]
        S1["Server 1 (Blocks 0-3)"]
        S2["Server 2 (Blocks 4-7)"]
        S3["Server 3 (Blocks 8-11)"]
    end

    App -->|"model(inputs)"| RS
    RS -->|"forward()"| AF
    RS -->|"Creates"| IS
    RS -->|"Uses"| RSM
    
    RSM -->|"Query Peers"| DHT
    RSM -->|"Routing"| IS
    
    AF -->|"Forward Call"| S1
    AF -->|"Forward Call"| S2
    AF -->|"Forward Call"| S3
    
    IS -->|"Step Call"| S1
    IS -->|"Step Call"| S2
    IS -->|"Step Call"| S3
```

Sources: [src/petals/client/remote_sequential.py:1-112](), [tests/test_remote_sequential.py:1-131]()

## 2. RemoteSequential Class

The `RemoteSequential` class is a PyTorch module that represents a sequence of transformer blocks hosted by the swarm. It serves as the primary interface for remote execution of model layers.

### 2.1 Initialization

`RemoteSequential` can be initialized either with a custom `RemoteSequenceManager` or by providing parameters to create one:

```mermaid
classDiagram
    class RemoteSequential {
        +config: ClientConfig
        +sequence_manager: RemoteSequenceManager
        +_active_session: ContextVar
        +forward(inputs, prompts)
        +inference_session()
        +use_session(session)
        +__getitem__(ix)
        +__len__()
    }
    
    class RemoteSequenceManager {
        +block_uids: tuple
        +make_sequence()
        +__getitem__(ix)
        +__len__()
    }
    
    class InferenceSession {
        +step(inputs, prompts)
        +position: int
    }
    
    RemoteSequential --> RemoteSequenceManager : uses
    RemoteSequential --> InferenceSession : creates
```

The initialization parameters:
- `config`: A `ClientConfig` object with model configuration
- `sequence_manager`: Optional pre-configured sequence manager
- `dht`: Optional DHT instance for peer discovery
- `start_block` and `end_block`: Optional indices to select a subset of blocks
- Additional keyword arguments passed to `RemoteSequenceManager`

Sources: [src/petals/client/remote_sequential.py:20-49]()

### 2.2 Forward Pass

The `forward` method handles the main computation through the distributed model blocks:

```mermaid
sequenceDiagram
    participant App as Application
    participant RS as RemoteSequential
    participant AF as _RemoteSequentialAutogradFunction
    participant SM as SequenceManager
    participant S1 as Server 1
    participant S2 as Server 2

    App->>RS: forward(inputs)
    alt No active inference session
        RS->>AF: apply(inputs, prompts, sequence_manager)
        AF->>SM: make_sequence(mode="min_latency")
        SM-->>AF: execution_order
        AF->>S1: forward(inputs)
        S1-->>AF: intermediate_outputs
        AF->>S2: forward(intermediate_outputs)
        S2-->>AF: final_outputs
        AF-->>RS: outputs
    else With active inference session
        RS->>RS: active_session.step(inputs)
    end
    RS-->>App: outputs
```

The forward method supports:
- Standard inputs in the shape `[batch_size, seq_length, hidden_size]`
- Optional prompts for prefix-tuning or prompt tuning
- Automatic handling of autograd for backpropagation
- Using active inference sessions when available

Sources: [src/petals/client/remote_sequential.py:52-58](), [tests/test_remote_sequential.py:15-62]()

## 3. Inference Sessions

Inference sessions in `RemoteSequential` provide an optimized way to perform autoregressive generation by maintaining state across multiple forward passes.

### 3.1 Using Inference Sessions

`RemoteSequential` provides context managers for working with inference sessions:

```mermaid
sequenceDiagram
    participant App as Application
    participant RS as RemoteSequential
    participant IS as InferenceSession
    participant S1 as Server 1
    participant S2 as Server 2

    App->>RS: with inference_session(max_length=100)
    RS->>IS: Create session
    IS->>S1: Initialize cache
    IS->>S2: Initialize cache
    S1-->>IS: OK
    S2-->>IS: OK
    IS-->>RS: Active session
    RS-->>App: Yield session
    
    loop For each token
        App->>RS: forward(next_token)
        RS->>IS: step(next_token)
        IS->>S1: InferenceStep with cache
        S1-->>IS: Intermediate output
        IS->>S2: InferenceStep with cache
        S2-->>IS: Final output
        IS-->>RS: Output
        RS-->>App: Next token embedding
    end
    
    App->>RS: Exit context
    RS->>IS: Close session
    IS->>S1: Release cache
    IS->>S2: Release cache
```

Key features of inference sessions:
- Efficient token-by-token processing with server-side caching
- Enforces maximum sequence length for resource management
- Maintains position tracking for proper context handling

Sources: [src/petals/client/remote_sequential.py:86-95](), [tests/test_block_exact_match.py:13-43](), [tests/test_chained_calls.py:46-77]()

### 3.2 Session Management

`RemoteSequential` provides two context managers for session handling:
- `inference_session()`: Creates a new session with specified parameters
- `use_session(session)`: Uses an existing session

These methods use a context variable to track the active session during execution.

Sources: [src/petals/client/remote_sequential.py:60-95]()

## 4. Working with Remote Blocks

The `RemoteSequential` class provides several ways to work with specific blocks or subsets of blocks.

### 4.1 Slicing and Indexing

You can use standard Python slicing syntax to create new `RemoteSequential` instances that operate on subsets of the original blocks:

```mermaid
graph TD
    subgraph "Client"
        RS["RemoteSequential (0-11)"]
        RS1["first_half = RS[:6]"]
        RS2["second_half = RS[6:]"]
        RS3["single_block = RS[3]"]
    end
    
    subgraph "Servers"
        B0["Block 0"]
        B1["Block 1"]
        B2["..."]
        B3["Block 3"]
        B4["..."]
        B5["Block 5"]
        B6["Block 6"]
        B7["..."]
        B11["Block 11"]
    end
    
    RS -.-> B0
    RS -.-> B1
    RS -.-> B2
    RS -.-> B3
    RS -.-> B4
    RS -.-> B5
    RS -.-> B6
    RS -.-> B7
    RS -.-> B11
    
    RS1 --> B0
    RS1 --> B1
    RS1 --> B2
    RS1 --> B3
    RS1 --> B4
    RS1 --> B5
    
    RS2 --> B6
    RS2 --> B7
    RS2 --> B11
    
    RS3 --> B3
```

This enables:
- Splitting models into segments for staged processing
- Working with specific blocks for targeted operations
- Creating pipelines of block subsets

Sources: [src/petals/client/remote_sequential.py:97-101](), [tests/test_remote_sequential.py:31-36](), [tests/test_chained_calls.py:20-21]()

### 4.2 Iterating Through Blocks

`RemoteSequential` supports iteration, allowing you to process each block individually:

```python
# Example of iterating through blocks
remote_sequential = RemoteSequential(config)
for block in remote_sequential:
    # Each block is a RemoteSequential with a single layer
    result = block(inputs)
```

This is implemented through the `__iter__` method which yields single-block `RemoteSequential` instances.

Sources: [src/petals/client/remote_sequential.py:103-108]()

## 5. Advanced Features

### 5.1 Custom Sequence Managers

For specialized use cases, you can provide a custom `RemoteSequenceManager` to control routing strategies, apply compression, or implement custom protocols:

```mermaid
graph TD
    subgraph "Custom Sequence Management"
        RSM["RemoteSequenceManager"]
        CSM["CustomSequenceManager<br>extends RemoteSequenceManager"]
        CS["Custom Strategies"]
        CP["Custom Protocols"]
        CC["Custom Compression"]
    end
    
    RSM --> CS
    CSM --> RSM
    CSM --> CP
    CSM --> CC
    
    RS["RemoteSequential"] --> CSM
```

This enables:
- Custom compression for low-bandwidth scenarios
- Specialized routing for specific network topologies
- Protocol modifications for experimental features

Sources: [tests/test_remote_sequential.py:64-85]()

### 5.2 Handling Prompts

`RemoteSequential` supports passing prompts during forward passes, which can be used for prefix-tuning, prompt-tuning, or injecting context at specific layers:

```mermaid
sequenceDiagram
    participant App as Application
    participant RS as RemoteSequential
    participant B1 as Block 1
    participant B2 as Block 2
    
    App->>RS: forward(inputs_with_prompts, prompts=intermediate_prompts)
    RS->>B1: forward(inputs_with_prompts + prompts[0])
    B1-->>RS: intermediate_outputs
    RS->>B2: forward(intermediate_outputs + prompts[1])
    B2-->>RS: final_outputs
    RS-->>App: outputs
```

Prompts can be:
- Added to the input sequence (prefix prompts)
- Injected at specific layers (intermediate prompts)
- Used for efficient parameter-efficient fine-tuning techniques

Sources: [src/petals/client/remote_sequential.py:52-53](), [tests/test_remote_sequential.py:89-131]()

## 6. Performance Considerations

When using `RemoteSequential`, consider:

1. **Batch Size and Sequence Length**: Larger batches increase throughput but may consume more memory on servers
2. **Network Latency**: Each server hop adds latency, so minimize unnecessary communications
3. **Inference Sessions**: Always use inference sessions for autoregressive generation to leverage caching
4. **Block Distribution**: How blocks are distributed across servers affects performance

The `RemoteSequential` class provides efficient abstractions that hide much of this complexity, but understanding these considerations can help optimize performance for specific use cases.

Sources: [tests/test_remote_sequential.py:48-62](), [tests/test_block_exact_match.py:13-43]()

---

# Page: Inference Sessions

# Inference Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/client/inference_session.py](src/petals/client/inference_session.py)
- [src/petals/client/remote_forward_backward.py](src/petals/client/remote_forward_backward.py)
- [src/petals/client/remote_generation.py](src/petals/client/remote_generation.py)
- [src/petals/client/sequential_autograd.py](src/petals/client/sequential_autograd.py)
- [tests/test_full_model.py](tests/test_full_model.py)

</details>



This page documents Petals' inference session system - a critical component that manages distributed inference across multiple servers hosting different parts of large language models. Inference sessions maintain state between servers during text generation, handle server failures gracefully, and optimize performance for multi-step inference processes.

For information on how Petals manages the routing of inference requests across servers, see [Routing and Sequence Management](#4.3).

## Overview

Inference sessions in Petals enable efficient execution of large language models distributed across multiple servers. They allow clients to maintain state (like attention caches) on the servers during text generation, avoiding the need to reprocess the entire input sequence for each new token.

```mermaid
flowchart TD
    subgraph "Client Application"
        App["Client Application"] --> Model["AutoDistributedModel"]
        Model --> RemoteGeneration["RemoteGenerationMixin"]
        RemoteGeneration --> RSeq["RemoteSequential"]
        RSeq --> SeqManager["RemoteSequenceManager"]
        SeqManager --> DHT["Distributed Hash Table"]
        RSeq --> InfSession["InferenceSession"]
        InfSession --> ServerSession["_ServerInferenceSession"]
    end
    
    subgraph "Petals Network"
        ServerSession -->|"RPC Calls"| Server1["Server 1 (Blocks 1-3)"]
        ServerSession -->|"RPC Calls"| Server2["Server 2 (Blocks 4-6)"]
        ServerSession -->|"RPC Calls"| Server3["Server 3 (Blocks 7-9)"]
        DHT <-->|"Server Discovery"| Server1
        DHT <-->|"Server Discovery"| Server2
        DHT <-->|"Server Discovery"| Server3
    end
```

Sources:
- [src/petals/client/inference_session.py:220-414](src/petals/client/inference_session.py:220-414)
- [src/petals/client/remote_generation.py:56-166](src/petals/client/remote_generation.py:56-166)

## Session Lifecycle

### Creation and Initialization

Inference sessions are typically created using a context manager pattern. The session initializes connections to servers hosting different parts of the model.

```mermaid
sequenceDiagram
    participant Client
    participant InfSession as "InferenceSession"
    participant SeqManager as "SequenceManager"
    participant ServerSess as "_ServerInferenceSession"
    participant Server
    
    Client->>InfSession: inference_session(max_length=...)
    InfSession->>SeqManager: make_sequence(mode="min_latency")
    SeqManager-->>InfSession: optimal_spans
    
    loop For each span
        InfSession->>ServerSess: create(span, ...)
        ServerSess->>Server: rpc_inference(session_id=...)
        Server-->>ServerSess: connection established
        ServerSess-->>InfSession: session_object
    end
    
    InfSession-->>Client: session
```

The session initialization includes:
1. Determining the optimal distribution of model blocks across servers
2. Establishing connections to each server 
3. Creating server-side sessions with unique IDs
4. Setting up the maximum sequence length for processing

Sources:
- [src/petals/client/inference_session.py:220-283](src/petals/client/inference_session.py:220-283)
- [src/petals/client/inference_session.py:249-279](src/petals/client/inference_session.py:249-279)

### Usage

Once created, the session is used for inference by calling `step()` with input tensors. The session manages routing the inputs through the appropriate server sessions and handling any failures.

```python
with model.inference_session(max_length=512) as session:
    # First forward pass with the full input
    outputs = session.step(inputs)
    
    # Subsequent steps only need to process new tokens
    next_token_output = session.step(next_token)
```

Sources:
- [tests/test_full_model.py:54-63](tests/test_full_model.py:54-63)
- [src/petals/client/inference_session.py:284-363](src/petals/client/inference_session.py:284-363)

### Cleanup

When the session is no longer needed, it should be closed to free up resources on both the client and server sides. This happens automatically when using the context manager pattern.

```python
# Explicit closing
session = model.inference_session(max_length=512)
try:
    outputs = session.step(inputs)
finally:
    session.close()
    
# Context manager (preferred)
with model.inference_session(max_length=512) as session:
    outputs = session.step(inputs)
# Session automatically closed here
```

Sources:
- [src/petals/client/inference_session.py:393-404](src/petals/client/inference_session.py:393-404)

## Data Flow in Inference Sessions

### Single Step Flow

```mermaid
sequenceDiagram
    participant Client
    participant InfSession as "InferenceSession"
    participant Server1 as "Server 1 (Blocks 1-3)"
    participant Server2 as "Server 2 (Blocks 4-6)"
    participant Server3 as "Server 3 (Blocks 7-9)"
    
    Client->>InfSession: step(inputs)
    InfSession->>Server1: step(inputs, step_id, session_id)
    Server1->>Server1: Process through blocks 1-3
    Server1-->>InfSession: hidden_states_1
    
    InfSession->>Server2: step(hidden_states_1, step_id, session_id)
    Server2->>Server2: Process through blocks 4-6
    Server2-->>InfSession: hidden_states_2
    
    InfSession->>Server3: step(hidden_states_2, step_id, session_id)
    Server3->>Server3: Process through blocks 7-9
    Server3-->>InfSession: outputs
    
    InfSession-->>Client: outputs
```

During an inference step:

1. The input tensor is processed sequentially through servers hosting different blocks
2. Each server:
   - Processes the input through its blocks
   - Maintains the attention cache for efficient subsequent processing
   - Returns the intermediate output to the client
3. The final output is returned to the client application

Sources:
- [src/petals/client/inference_session.py:284-363](src/petals/client/inference_session.py:284-363)
- [src/petals/client/inference_session.py:98-172](src/petals/client/inference_session.py:98-172)

### Session State Management

A key feature of inference sessions is their ability to maintain state across multiple inference steps, which is essential for efficient autoregressive text generation.

```mermaid
flowchart TD
    subgraph "Client State"
        clientHist["session.history"]
        position["session._position"]
        outputIDs["session.output_ids"]
    end
    
    subgraph "Server 1 State"
        server1Sess["_ServerInferenceSession"]
        server1Cache["AttentionCache"]
        server1Position["session.position"]
        server1Hist["session.history"]
    end
    
    subgraph "Server 2 State"
        server2Sess["_ServerInferenceSession"]
        server2Cache["AttentionCache"] 
        server2Position["session.position"]
        server2Hist["session.history"]
    end
    
    clientHist -->|"Maintained for recovery"| server1Hist
    position -->|"Synchronized"| server1Position
    position -->|"Synchronized"| server2Position
    
    server1Sess -->|"Manages"| server1Cache
    server2Sess -->|"Manages"| server2Cache
    
    server1Sess -->|"Next Session Link"| server2Sess
```

Key state elements:
1. **Position tracking**: Both client and servers track the position in the sequence
2. **History**: Input tensors are saved to enable recovery from server failures
3. **Session IDs**: Unique identifiers for each server session
4. **Attention caches**: Maintained on servers for efficient processing

Sources:
- [src/petals/client/inference_session.py:52-95](src/petals/client/inference_session.py:52-95)
- [src/petals/client/inference_session.py:220-248](src/petals/client/inference_session.py:220-248)

## Fault Tolerance

Inference sessions implement robust fault tolerance mechanisms to handle server failures during inference.

```mermaid
sequenceDiagram
    participant Client
    participant InfSession as "InferenceSession"
    participant SeqManager as "SequenceManager"
    participant Server1 as "Server 1"
    participant Server2 as "Server 2 (Fails)"
    participant Server3 as "Server 3 (New)"
    
    Client->>InfSession: step(inputs)
    InfSession->>Server1: step(inputs)
    Server1-->>InfSession: hidden_states_1
    
    InfSession->>Server2: step(hidden_states_1)
    Server2->>Server2: Process fails
    Server2--xInfSession: Connection error
    
    InfSession->>SeqManager: make_sequence(retry)
    SeqManager-->>InfSession: new_spans
    InfSession->>Server3: create()
    Server3-->>InfSession: new_session
    
    InfSession->>Server3: step(hidden_states_1)
    Note right of InfSession: Using cached inputs
    Server3-->>InfSession: outputs
    
    InfSession-->>Client: outputs
```

Key fault tolerance mechanisms:

1. **Automatic retries**: When a server fails, the session attempts to reconnect or find alternative servers
2. **Input caching**: The session keeps a history of inputs to regenerate attention caches when switching servers
3. **Dynamic routing**: The sequence manager can find alternative paths through the network when servers fail
4. **State recovery**: Session state can be reconstructed when moving to new servers

Sources:
- [src/petals/client/inference_session.py:284-392](src/petals/client/inference_session.py:284-392)
- [src/petals/client/inference_session.py:364-392](src/petals/client/inference_session.py:364-392)

## Text Generation Integration

Inference sessions are tightly integrated with text generation in Petals through the `RemoteGenerationMixin` class.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Model as "DistributedModel"
    participant GenMixin as "RemoteGenerationMixin"
    participant InfSession as "InferenceSession"
    participant Server as "Petals Servers"
    
    App->>Model: generate(input_ids, max_new_tokens=5)
    Model->>GenMixin: generate()
    
    alt No Active Session
        GenMixin->>InfSession: inference_session(max_length=...)
    else Has Active Session
        Note over GenMixin: Reuse existing session
    end
    
    loop For each new token
        GenMixin->>Model: forward(next_token)
        Model->>InfSession: step(next_token)
        InfSession->>Server: Process token
        Server-->>InfSession: outputs
        InfSession-->>Model: outputs
        Model->>GenMixin: logits
        GenMixin->>GenMixin: sample next token
    end
    
    GenMixin-->>App: generated_sequence
```

Key features:

1. **Session reuse**: Multiple `generate()` calls can reuse the same session
2. **Stateful generation**: The session maintains state across multiple generation steps
3. **Attention caching**: Only new tokens need to be processed, not the entire sequence
4. **Seamless integration**: Works with standard Hugging Face generation methods

Sources:
- [src/petals/client/remote_generation.py:56-166](src/petals/client/remote_generation.py:56-166)
- [tests/test_full_model.py:80-94](tests/test_full_model.py:80-94)

## Implementation Details

### Class Structure

```mermaid
classDiagram
    class InferenceSession {
        -_sequence_manager: RemoteSequenceManager
        -_server_sessions: List[_ServerInferenceSession]
        -_position: int
        -_max_length: int
        -output_ids: Tensor
        -past_key_values: RemotePastKeyValues
        +__init__(sequence_manager, max_length)
        +__enter__() InferenceSession
        +step(inputs, prompts, hypo_ids) Tensor
        +_update_sequence(server_idx, block_idx, attempt_no)
        +close()
        +__exit__()
    }
    
    class _ServerInferenceSession {
        -span: RemoteSpanInfo
        -uid: ModuleUID
        -rpc_info: RPCInfo
        -_inputs_queue: asyncio.Queue
        -_outputs_stream: AsyncIterator
        -session_id: str
        -_position: int
        -history: Tensor
        -next_session: _ServerInferenceSession
        +__init__(config, span, uid, rpc_info, ...)
        +step(inputs, prompts, hypo_ids) Tensor
        +close()
    }
    
    class RemoteGenerationMixin {
        +inference_session() ContextManager
        +use_session(session) ContextManager
        +generate(inputs, ..., session=None) Tensor
    }
    
    class RemotePastKeyValues {
        -_seen_tokens: int
        +get_seq_length() int
        +update_seen(new_seen)
    }
    
    RemoteGenerationMixin --> InferenceSession : uses
    InferenceSession *-- _ServerInferenceSession : manages
    RemoteGenerationMixin --> RemotePastKeyValues : uses
```

Key components:

1. **InferenceSession**: 
   - Manages the overall inference process
   - Coordinates multiple server sessions
   - Handles routing and fault tolerance

2. **_ServerInferenceSession**:
   - Manages connection to a single server
   - Handles state for a specific span of model blocks
   - Implements the low-level communication protocol

3. **RemoteGenerationMixin**:
   - Extends model classes with generation capabilities
   - Integrates with the Hugging Face generation interface
   - Manages session creation and reuse

4. **RemotePastKeyValues**:
   - Tracks token positions for efficient generation
   - Compatible with HuggingFace's generation implementation

Sources:
- [src/petals/client/inference_session.py:220-414](src/petals/client/inference_session.py:220-414)
- [src/petals/client/inference_session.py:26-172](src/petals/client/inference_session.py:26-172)
- [src/petals/client/remote_generation.py:20-164](src/petals/client/remote_generation.py:20-164)

### Key Methods

1. **InferenceSession.step()**
   - Processes input tensors through distributed model blocks
   - Handles server failures and retries
   - Updates internal state for efficient processing

2. **_ServerInferenceSession.step()**
   - Sends inputs to a specific server
   - Manages server-side caching
   - Tracks position information

3. **RemoteGenerationMixin.generate()**
   - Integrates with HuggingFace's generation interface
   - Creates or reuses inference sessions
   - Handles state management across multiple generation calls

Sources:
- [src/petals/client/inference_session.py:284-363](src/petals/client/inference_session.py:284-363)
- [src/petals/client/inference_session.py:98-172](src/petals/client/inference_session.py:98-172)
- [src/petals/client/remote_generation.py:83-149](src/petals/client/remote_generation.py:83-149)

## Best Practices

1. **Use context managers**: Always use the context manager pattern to ensure proper cleanup of resources:
   ```python
   with model.inference_session(max_length=512) as session:
       outputs = session.step(inputs)
   ```

2. **Set appropriate max_length**: Set the `max_length` parameter based on your expected total sequence length to avoid out-of-bounds errors.

3. **Reuse sessions for generation**: For interactive generation, reuse the same session across multiple generate calls:
   ```python
   with model.inference_session(max_length=1024) as session:
       # Initial generation
       outputs = model.generate(inputs, max_new_tokens=20, session=session)
       # Continue generation
       continued = model.generate(None, max_new_tokens=10, session=session)
   ```

4. **Handle errors**: Implement proper error handling to recover from server failures:
   ```python
   try:
       session.step(inputs)
   except Exception as e:
       logger.error(f"Inference failed: {e}")
       # Implement recovery strategy
   ```

Sources:
- [tests/test_full_model.py:80-94](tests/test_full_model.py:80-94)
- [tests/test_full_model.py:153-175](tests/test_full_model.py:153-175)
- [src/petals/client/inference_session.py:284-363](src/petals/client/inference_session.py:284-363)

---

# Page: Routing and Sequence Management

# Routing and Sequence Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/client/routing/sequence_manager.py](src/petals/client/routing/sequence_manager.py)
- [tests/test_aux_functions.py](tests/test_aux_functions.py)
- [tests/test_sequence_manager.py](tests/test_sequence_manager.py)
- [tests/test_server_stats.py](tests/test_server_stats.py)
- [tests/test_tensor_parallel.py](tests/test_tensor_parallel.py)

</details>



This document explains how Petals routes client requests to appropriate servers in the distributed network. The routing system is responsible for determining which servers should process specific blocks of a large language model during inference and fine-tuning operations. For information about the actual execution of model blocks, see [Remote Sequential Execution](#4.1) and [Inference Sessions](#4.2).

## 1. Overview

In Petals, large language models are split into blocks (typically transformer layers) that are distributed across multiple servers. The client needs to determine which servers host the required blocks and how to route requests through them efficiently. This is handled by the `RemoteSequenceManager` which discovers servers, tracks their status, and creates optimized routing paths.

```mermaid
graph TD
    subgraph "Client Application"
        AutoDistModel["AutoDistributedModelForCausalLM"]
        RemoteSeq["RemoteSequential"]
        SeqManager["RemoteSequenceManager"]
        InfSession["InferenceSession"]
    end
    
    subgraph "Network"
        DHT["Distributed Hash Table"]
        Server1["Server (Blocks 0-2)"]
        Server2["Server (Blocks 3-5)"]
        Server3["Server (Blocks 6-8)"]
    end
    
    AutoDistModel --> RemoteSeq
    RemoteSeq --> SeqManager
    RemoteSeq --> InfSession
    
    SeqManager <--> DHT
    DHT <--> Server1
    DHT <--> Server2
    DHT <--> Server3
    
    InfSession --> Server1
    InfSession --> Server2
    InfSession --> Server3
    
    SeqManager -- "make_sequence()" --> InfSession
```

Sources: [src/petals/client/routing/sequence_manager.py:59-69](). [tests/test_sequence_manager.py:1-56]().

## 2. RemoteSequenceManager

The `RemoteSequenceManager` is the central component responsible for discovering servers, tracking their status, and creating efficient routing paths.

### 2.1 Key Responsibilities

- Track which remote servers host which model blocks
- Form sequences of servers that collectively serve all required layers
- Implement different routing strategies (min_latency, max_throughput)
- Handle server failures and blacklisting
- Maintain network performance metrics (ping times) to optimize routing

```mermaid
classDiagram
    class RemoteSequenceManager {
        +config: ClientConfig
        +dht: DHT
        +state: SequenceManagerState
        +ping_aggregator: PingAggregator
        +make_sequence()
        +update()
        +on_request_failure()
        +on_request_success()
    }
    
    class SequenceManagerState {
        +p2p: P2P
        +sequence_info: RemoteSequenceInfo
        +rpc_info: dict
        +banned_peers: Blacklist
    }
    
    class RemoteSequenceInfo {
        +block_uids: List[ModuleUID]
        +block_infos: List[RemoteModuleInfo]
        +spans_containing_block: List[List[RemoteSpanInfo]]
        +spans_by_priority: List[RemoteSpanInfo]
        +update_()
    }
    
    RemoteSequenceManager -- SequenceManagerState
    SequenceManagerState -- RemoteSequenceInfo
```

Sources: [src/petals/client/routing/sequence_manager.py:59-490]().

### 2.2 Initialization

When a `RemoteSequenceManager` is created, it:

1. Connects to the DHT (Distributed Hash Table) for server discovery
2. Initializes the sequence state with the requested model blocks
3. Starts a background thread that periodically updates server information
4. Sets up a ping aggregator to measure network latency to servers

```python
sequence_manager = RemoteSequenceManager(
    config=ClientConfig(...),
    block_uids=["model_prefix.block.0", "model_prefix.block.1", ...],
    dht=dht_instance  # Optional, will create a new one if not provided
)
```

Sources: [src/petals/client/routing/sequence_manager.py:71-116]().

## 3. Routing Strategies

Petals implements two main routing strategies that optimize for different performance characteristics:

### 3.1 Minimum Latency Routing

The minimum latency routing strategy (`mode="min_latency"`) optimizes for the lowest end-to-end processing time. This is typically used for inference where response time is critical.

```mermaid
graph TD
    Start[("start")]
    End[("end")]
    
    PeerA1[("Peer A, Block 0")]
    PeerA2[("Peer A, Block 1")]
    PeerB1[("Peer B, Block 1")]
    PeerB2[("Peer B, Block 2")]
    PeerC1[("Peer C, Block 2")]
    PeerC2[("Peer C, Block 3")]
    
    Start --> PeerA1
    Start --> PeerB1
    
    PeerA1 --> PeerA2
    PeerA2 --> PeerB2
    PeerA2 --> PeerC1
    
    PeerB1 --> PeerB2
    PeerB1 --> PeerC1
    
    PeerB2 --> PeerC2
    PeerC1 --> PeerC2
    
    PeerC2 --> End
    
    class Start,End highlight
```

The algorithm:

1. Builds a graph where nodes represent (server, block) pairs
2. Edge weights combine:
   - Network delay between servers
   - Inference speed of each server
   - Serialization overhead
   - Available cache capacity
3. Uses Dijkstra's algorithm to find the shortest path from start to end
4. Converts the path into a sequence of server spans

Sources: [src/petals/client/routing/sequence_manager.py:177-215](), [src/petals/client/routing/sequence_manager.py:217-279]().

### 3.2 Maximum Throughput Routing

The maximum throughput routing strategy (`mode="max_throughput"`) optimizes for the highest possible throughput, potentially at the cost of higher latency. This is useful for batch processing or fine-tuning.

```mermaid
flowchart TD
    A["Current Block Index = start_index"]
    B["Find All Servers Hosting Current Block"]
    C["Choose Server with Longest Span"]
    D["Add Server Span to Sequence"]
    E["Update Current Block Index to End of Span"]
    F["Current Block Index < end_index?"]
    G["Return Sequence"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -- "Yes" --> B
    F -- "No" --> G
```

The algorithm:

1. For each block index, identifies all available servers hosting that block
2. Prioritizes servers with longer spans (hosting multiple consecutive blocks)
3. Randomly selects among candidates (weighted by span length) to distribute load
4. Updates the current block index and repeats until all blocks are covered

Sources: [src/petals/client/routing/sequence_manager.py:302-324]().

## 4. Sequence Management Process

### 4.1 Server Discovery and Information Updates

The `RemoteSequenceManager` periodically updates its information about available servers by:

1. Querying the DHT for servers hosting the required blocks
2. Filtering servers based on allowed/blocked lists and temporary bans
3. Updating the sequence information with fresh server data
4. Pinging a subset of servers to measure network latency

This process runs in a background thread at intervals defined by `config.update_period`.

```mermaid
sequenceDiagram
    participant SM as RemoteSequenceManager
    participant DHT as Distributed Hash Table
    participant PA as PingAggregator
    
    SM->>DHT: get_remote_module_infos(block_uids)
    DHT-->>SM: List of RemoteModuleInfo
    
    Note over SM: Filter servers by allowed/blocked lists
    Note over SM: Remove temporarily banned peers
    
    SM->>SM: Update sequence_info with new data
    
    SM->>PA: ping(servers)
    PA-->>SM: Updated RTT measurements
    
    Note over SM: Mark update as complete
```

Sources: [src/petals/client/routing/sequence_manager.py:339-387]().

### 4.2 Handling Server Failures

When a server fails to respond to a request, the `RemoteSequenceManager`:

1. Temporarily bans the server (with exponential backoff)
2. Removes the server from the available servers list
3. If necessary, triggers an update to find alternative servers
4. On successful requests, it clears the failure streak for that server

```python
# When a request fails
sequence_manager.on_request_failure(peer_id)

# When a request succeeds
sequence_manager.on_request_success(peer_id)
```

Sources: [src/petals/client/routing/sequence_manager.py:388-405]().

## 5. Making a Sequence

The core functionality of `RemoteSequenceManager` is the `make_sequence` method, which creates an optimized routing path through the distributed network:

```python
span_sequence = sequence_manager.make_sequence(
    start_index=0,  # First block to include
    end_index=None,  # Last block (defaults to all blocks)
    mode="min_latency",  # or "max_throughput"
    cache_tokens_needed=512  # Optional, for attention cache management
)
```

This returns a list of `RemoteSpanInfo` objects, each representing a continuous span of blocks hosted by a single server.

```mermaid
sequenceDiagram
    participant Client
    participant RSM as RemoteSequenceManager
    participant DHT
    participant Server1 as "Server 1"
    participant Server2 as "Server 2"
    
    Client->>RSM: make_sequence(mode="min_latency")
    
    alt Not ready
        RSM->>RSM: update(wait=True)
        RSM->>DHT: Query for block locations
        DHT-->>RSM: Server information
    end
    
    alt mode = "min_latency"
        RSM->>RSM: _build_inference_graph()
        RSM->>RSM: Find shortest path with dijkstar
    else mode = "max_throughput"
        RSM->>RSM: Choose longest server spans
    end
    
    RSM-->>Client: List of RemoteSpanInfo
    
    Client->>Server1: Forward pass (blocks 0-2)
    Server1-->>Client: Intermediate output
    Client->>Server2: Forward pass (blocks 3-5)
    Server2-->>Client: Final output
```

Sources: [src/petals/client/routing/sequence_manager.py:138-175]().

## 6. Data Structures

### 6.1 RemoteSpanInfo

A `RemoteSpanInfo` represents a continuous span of blocks hosted by a single server.

| Field | Type | Description |
|-------|------|-------------|
| peer_id | PeerID | Identifier of the server hosting the blocks |
| start | int | Index of the first block in the span |
| end | int | Index after the last block in the span |
| server_info | ServerInfo | Additional information about the server |

The `server_info` contains details such as:
- Server state (ONLINE, OFFLINE, etc.)
- Network RTTs to other servers
- Inference speed (requests per second)
- Available cache capacity

Sources: [src/petals/client/routing/sequence_manager.py:45-57](), [src/petals/data_structures.py]() (referenced but not shown in the provided files).

### 6.2 Sequence Manager State

The `SequenceManagerState` maintains the current state of the sequence manager:

```python
@dataclasses.dataclass
class SequenceManagerState:
    p2p: P2P = None
    sequence_info: Optional[RemoteSequenceInfo] = None
    rpc_info: Optional[dict] = None
    banned_peers: Optional[Blacklist] = None
```

This state can be shared between different sequence managers or sliced to create sequence managers for a subset of blocks.

Sources: [src/petals/client/routing/sequence_manager.py:45-57]().

## 7. Integration with Client Components

The `RemoteSequenceManager` integrates with other client components:

```mermaid
graph TD
    Client["Client Application"] -->|Creates| AutoDistModel["AutoDistributedModelForCausalLM"]
    
    AutoDistModel -->|Uses| RemoteSeq["RemoteSequential"]
    RemoteSeq -->|Creates| SeqManager["RemoteSequenceManager"]
    RemoteSeq -->|Uses| InfSession["InferenceSession"]
    
    SeqManager -->|"make_sequence()"| RouteInfo[Route Information]
    InfSession -->|Uses| RouteInfo
    
    SeqManager -->|Queries| DHT["Distributed Hash Table"]
    
    subgraph "Remote Servers"
        Server1["Server 1 (Blocks 0-2)"]
        Server2["Server 2 (Blocks 3-5)"]
        Server3["Server 3 (Blocks 6-8)"]
    end
    
    InfSession -->|Forwards to| Server1
    InfSession -->|Forwards to| Server2
    InfSession -->|Forwards to| Server3
```

Key integration points:

1. `RemoteSequential` creates and manages a `RemoteSequenceManager` for its blocks
2. During inference sessions, it requests an optimal route with `make_sequence()`
3. The `InferenceSession` uses this route to forward inputs through the distributed network
4. On request failures, it notifies the sequence manager to update its routing information

Sources: [tests/test_sequence_manager.py:16-43]().

## 8. Practical Considerations

### 8.1 Caching Awareness

The routing system is aware of attention caching for efficient autoregressive generation:

- When determining routes for inference, it considers the `cache_tokens_needed` parameter
- Servers with insufficient cache capacity are penalized in the routing graph
- This ensures efficient token generation during text completion tasks

Sources: [src/petals/client/routing/sequence_manager.py:292-300]().

### 8.2 Error Handling

The system handles various failure scenarios:

- If servers hosting required blocks go offline, it raises a `MissingBlocksError`
- Temporary failures trigger retries with exponential backoff
- Persistent failures cause servers to be temporarily banned

Sources: [src/petals/client/routing/sequence_manager.py:536-543]().

---

# Page: Supported Models

# Supported Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/models/bloom/model.py](src/petals/models/bloom/model.py)
- [src/petals/models/llama/model.py](src/petals/models/llama/model.py)

</details>



This page provides a technical overview of the language models currently supported by the Petals distributed inference and fine-tuning system. For information about distributed model configurations, see [Distributed Model Configurations](#5.1). For details on model block optimization techniques, see [Model Block Optimization](#5.2).

## Overview of Supported Models

Petals currently supports distributed execution of several large language model architectures, primarily focusing on decoder-only transformer models. The system implements distributed versions of popular model architectures that maintain compatibility with the Hugging Face Transformers API while distributing computation across multiple servers.

```mermaid
graph TD
    subgraph "Supported Model Architectures"
        BLOOM["BLOOM Models"]
        LLaMA["LLaMA Models"]
        Mixtral["Mixtral Models"]
    end

    subgraph "Implementation Classes"
        DistBloom["DistributedBloomModel<br>DistributedBloomForCausalLM"]
        DistLLaMA["DistributedLlamaModel<br>DistributedLlamaForCausalLM"]
        DistMixtral["DistributedMixtralModel<br>DistributedMixtralForCausalLM"]
    end

    BLOOM --> DistBloom
    LLaMA --> DistLLaMA
    Mixtral --> DistMixtral

    subgraph "Base Infrastructure"
        RemoteSeq["RemoteSequential"]
        DHT["Distributed Hash Table"]
    end

    DistBloom --> RemoteSeq
    DistLLaMA --> RemoteSeq
    DistMixtral --> RemoteSeq
    RemoteSeq --> DHT
```

Sources: [src/petals/models/bloom/model.py:21-111](), [src/petals/models/llama/model.py:20-130]()

## Model Implementation Architecture

Each supported model in Petals follows a consistent implementation pattern that enables distributed execution while maintaining API compatibility with Hugging Face's Transformers library.

```mermaid
classDiagram
    class HFPreTrainedModel {
        Base Hugging Face model
    }
    
    class FromPretrainedMixin {
        Model loading capabilities
    }
    
    class PTuneMixin {
        Parameter-efficient tuning
    }
    
    class RemoteGenerationMixin {
        Distributed text generation
    }
    
    class DistributedModelConfig {
        Extended configuration
    }
    
    class DistributedBaseModel {
        RemoteSequential layers
        forward()
    }
    
    class DistributedCausalLM {
        Text generation
        prepare_inputs_for_generation()
    }
    
    class DistributedClassifier {
        Sequence classification
    }
    
    HFPreTrainedModel <|-- DistributedBaseModel
    FromPretrainedMixin <|-- DistributedBaseModel
    PTuneMixin <|-- DistributedBaseModel
    
    DistributedBaseModel <|-- DistributedCausalLM
    RemoteGenerationMixin <|-- DistributedCausalLM
    
    DistributedBaseModel <|-- DistributedClassifier
    
    DistributedModelConfig --> DistributedBaseModel
```

Sources: [src/petals/models/bloom/model.py:21-33](), [src/petals/models/llama/model.py:20-37]()

## BLOOM Models

Petals supports the BLOOM family of models, originally developed by BigScience. The distributed implementation handles the transformer layers remotely while maintaining the embedding and normalization layers on the client.

### Key Components

- **DistributedBloomModel**: Base model that replaces standard transformer layers with `RemoteSequential`
- **DistributedBloomForCausalLM**: Extension for causal language modeling with text generation capabilities
- **DistributedBloomForSequenceClassification**: Variant for sequence classification tasks

### Implementation Details

The distributed BLOOM implementation inherits from Hugging Face's BLOOM implementation but replaces the transformer layers (`self.h`) with a `RemoteSequential` instance that distributes computation across the swarm. The model keeps embedding layers and layer normalization on the client side.

```mermaid
graph TB
    subgraph "DistributedBloomModel"
        WordEmbed["word_embeddings"]
        WordEmbedLN["word_embeddings_layernorm"]
        RS["h (RemoteSequential)"]
        FinalLN["ln_f"]
    end
    
    subgraph "RemoteSequential"
        Block1["Remote Block 1"]
        Block2["Remote Block 2"]
        BlockN["Remote Block n"]
    end
    
    Input["input_ids"] --> WordEmbed
    WordEmbed --> WordEmbedLN
    WordEmbedLN --> RS
    RS --> Block1
    Block1 --> Block2
    Block2 --> |"..."|BlockN
    BlockN --> FinalLN
    FinalLN --> Output["last_hidden_state"]
```

Sources: [src/petals/models/bloom/model.py:21-111]()

## LLaMA Models

Petals supports the LLaMA family of models, originally developed by Meta AI. Similar to the BLOOM implementation, the distributed LLaMA implementation distributes transformer layers across the network.

### Key Components

- **DistributedLlamaModel**: Base model with distributed transformer layers
- **DistributedLlamaForCausalLM**: Extension for causal language modeling with text generation
- **DistributedLlamaForSequenceClassification**: Variant for classification tasks

### Implementation Details

The LLaMA implementation follows a similar pattern to BLOOM, replacing transformer layers with `RemoteSequential`. It includes compatibility methods to ensure integration with Petals' remote generation infrastructure.

```mermaid
graph TB
    subgraph "DistributedLlamaModel"
        Embed["embed_tokens"]
        RS["layers (RemoteSequential)"]
        Norm["norm"]
    end
    
    subgraph "RemoteSequential"
        Block1["Remote Block 1"]
        Block2["Remote Block 2"]
        BlockN["Remote Block n"]
    end
    
    Input["input_ids"] --> Embed
    Embed --> RS
    RS --> Block1
    Block1 --> Block2
    Block2 --> |"..."|BlockN
    BlockN --> Norm
    Norm --> Output["last_hidden_state"]
```

Sources: [src/petals/models/llama/model.py:20-174]()

## Common Implementation Patterns

All distributed model implementations in Petals share several key features that enable them to operate in a distributed environment while maintaining compatibility with the Hugging Face Transformers API.

### Key Shared Features

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| `RemoteSequential` | Distributes transformer layers across servers | Replaces standard sequential layers in model architecture |
| `FromPretrainedMixin` | Enables loading pre-trained models | Inherits Hugging Face's model loading capabilities |
| `PTuneMixin` | Supports parameter-efficient tuning | Adds prompts that can be tuned while keeping base model frozen |
| `RemoteGenerationMixin` | Enables distributed text generation | Overrides generation methods for distributed operation |
| Custom forward methods | Handles distributed processing | Adapts forward pass for remote execution |
| Attention caching | Improves efficiency | Manages key/value caches across servers |

### Distributed Model Configurations

Each supported model has a corresponding distributed configuration class (e.g., `DistributedBloomConfig`, `DistributedLlamaConfig`) that extends the base configuration with additional parameters relevant to distributed execution.

Sources: [src/petals/models/bloom/model.py:21-33](), [src/petals/models/llama/model.py:20-37]()

## Model Distribution Mechanism

The core mechanism enabling model distribution in Petals is the `RemoteSequential` class, which replaces the standard transformer layers in each model architecture.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant DistModel as "DistributedModel"
    participant RemoteSeq as "RemoteSequential"
    participant DHT as "Distributed Hash Table"
    participant Server1 as "Server (Blocks 1-3)"
    participant Server2 as "Server (Blocks 4-6)"
    
    Client->>DistModel: forward(input_ids)
    DistModel->>DistModel: embeddings = word_embeddings(input_ids)
    DistModel->>RemoteSeq: forward(embeddings)
    RemoteSeq->>DHT: Query for block locations
    DHT-->>RemoteSeq: Server information
    RemoteSeq->>Server1: forward(embeddings, blocks=1-3)
    Server1-->>RemoteSeq: intermediate_output
    RemoteSeq->>Server2: forward(intermediate_output, blocks=4-6)
    Server2-->>RemoteSeq: final_hidden_states
    RemoteSeq-->>DistModel: hidden_states
    DistModel->>DistModel: norm(hidden_states)
    DistModel-->>Client: BaseModelOutput
```

Sources: [src/petals/models/bloom/model.py:85-98](), [src/petals/models/llama/model.py:90-99]()

## Using Supported Models

### Loading Models

Distributed models in Petals use a similar API to Hugging Face Transformers, with extensions to handle distributed operation:

```python
from petals import DistributedBloomForCausalLM, DistributedLlamaForCausalLM

# Load a BLOOM model
bloom_model = DistributedBloomForCausalLM.from_pretrained("bigscience/bloom-petals")

# Load a LLaMA model
llama_model = DistributedLlamaForCausalLM.from_pretrained("meta-llama/Llama-2-70b-hf")
```

### Text Generation

Once loaded, distributed models support the standard Hugging Face generation API:

```python
inputs = tokenizer("Once upon a time", return_tensors="pt")
outputs = model.generate(**inputs, max_new_tokens=50)
```

### Fine-tuning Support

All supported models can be fine-tuned using Parameter-Efficient Fine-Tuning (PEFT) techniques:

```python
# Load with tuning_mode
model = DistributedLlamaForCausalLM.from_pretrained("meta-llama/Llama-2-70b-hf", tuning_mode="ptune")

# Fine-tune as normal with PEFT parameters only being updated
```

Sources: [src/petals/models/bloom/model.py:111-177](), [src/petals/models/llama/model.py:132-154]()

## Technical Implementation Details

### Model Initialization

When initializing a distributed model, Petals:

1. Prevents initialization of transformer layers by temporarily setting `num_hidden_layers=0`
2. Replaces transformer layers with a `RemoteSequential` instance
3. Sets local parameters (embeddings, layer norms) to non-trainable (`requires_grad_(False)`)
4. Initializes prompts if using parameter-efficient tuning

### Forward Pass Handling

The forward pass in distributed models:

1. Processes input embeddings locally
2. Passes embeddings through the `RemoteSequential` layer, which distributes computation
3. Handles prompt prefixes for parameter-efficient tuning if enabled
4. Processes the final layer normalization locally
5. Returns results in the standard Hugging Face output format

### Key Limitations

The distributed implementation has some limitations compared to standard Hugging Face models:

- No support for custom attention masks (all positions must be attended to)
- No output of attention weights or hidden states
- Must use caching during generation for efficiency

Sources: [src/petals/models/bloom/model.py:40-108](), [src/petals/models/llama/model.py:39-130]()

---

# Page: Distributed Model Configurations

# Distributed Model Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/models/bloom/config.py](src/petals/models/bloom/config.py)
- [src/petals/models/llama/config.py](src/petals/models/llama/config.py)

</details>



## Purpose and Scope

This page documents the configuration system for distributed language models in Petals. It explains how models are configured for execution across multiple machines in the Petals network. We cover the configuration classes for different model architectures, their key properties, and how they enable distributed inference and fine-tuning. For details on how model blocks are optimized for efficient execution, see [Model Block Optimization](#5.2).

## Configuration Class Hierarchy

Petals extends Hugging Face Transformers' configuration classes to add distributed execution capabilities. Each distributed model configuration inherits from both the original model's configuration class and several Petals-specific configuration mixins.

```mermaid
classDiagram
    class HuggingFaceConfig {
        <<Base Class>>
        +model_type: str
        +vocab_size: int
        +hidden_size: int
        +num_hidden_layers: int
        +num_attention_heads: int
        +from_pretrained()
    }
    
    class ClientConfig {
        <<Mixin>>
        +dht_prefix: str
        +initial_peers: List[str]
        +use_remote: bool
    }
    
    class PTuneConfig {
        <<Mixin>>
        +n_prompt_tokens: int
        +initialize_from_vocab: bool
    }
    
    class LMHeadConfig {
        <<Mixin>>
        +lm_head_location: str
    }
    
    class DistributedModelConfig {
        +block_class: Class
        +attn_class: Class
        +block_prefix: str
        +num_key_value_groups: int
        +from_pretrained()
    }
    
    class DistributedBloomConfig {
        +block_class = WrappedBloomBlock
        +attn_class = BloomAttention
        +block_prefix = "h"
        +num_key_value_groups = 1
    }
    
    class DistributedLlamaConfig {
        +block_class = WrappedLlamaBlock
        +attn_class = LlamaAttention
        +block_prefix = "model.layers"
        +num_key_value_groups: property
    }
    
    HuggingFaceConfig <|-- DistributedModelConfig
    ClientConfig <|-- DistributedModelConfig
    PTuneConfig <|-- DistributedModelConfig
    LMHeadConfig <|-- DistributedModelConfig
    
    DistributedModelConfig <|-- DistributedBloomConfig
    DistributedModelConfig <|-- DistributedLlamaConfig
```

Sources: [src/petals/models/llama/config.py:16-47](), [src/petals/models/bloom/config.py:16-35]()

## Core Configuration Components

Each distributed model configuration consists of several key components that enable distributed execution:

### 1. Model-Specific Properties

```mermaid
graph TD
    subgraph "Distributed Model Configuration"
        BlockClass["block_class: Transformer<br>block implementation"]
        AttnClass["attn_class: Attention<br>implementation"]
        BlockPrefix["block_prefix: Parameter<br>prefix for blocks"]
        KVGroups["num_key_value_groups:<br>GQA configuration"]
    end
    
    subgraph "Model Block"
        BlockClass --> BlkImpl["Implementation<br>(e.g., WrappedLlamaBlock)"]
        BlkImpl --> ForwardPass["Forward pass logic"]
        BlkImpl --> Checkpointing["Gradient checkpointing"]
    end
    
    subgraph "DHT Integration"
        Config["Configuration"] --> DHT["Distributed Hash Table"]
        DHT --> Prefix["dht_prefix: Unique<br>identifier in DHT"]
        DHT --> Peers["initial_peers: Bootstrap<br>nodes for connection"]
    end
```

Sources: [src/petals/models/llama/config.py:16-23](), [src/petals/models/bloom/config.py:16-22]()

### 2. DHT Configuration

Each model configuration includes parameters for DHT integration, which enables the distributed execution:

- `dht_prefix`: A unique identifier for the model in the DHT network
- `initial_peers`: A list of bootstrap peers to connect to the DHT
- Custom `from_pretrained` methods that handle DHT prefix generation when loading models

Sources: [src/petals/models/llama/config.py:25-47](), [src/petals/models/bloom/config.py:23-35]()

## Supported Models

Petals currently supports the following distributed model architectures:

| Model | Configuration Class | Block Class | Block Prefix | Key-Value Groups |
|-------|---------------------|-------------|--------------|------------------|
| BLOOM | DistributedBloomConfig | WrappedBloomBlock | "h" | 1 (fixed) |
| LLaMA | DistributedLlamaConfig | WrappedLlamaBlock | "model.layers" | Dynamic (based on num_attention_heads / num_key_value_heads) |

Sources: [src/petals/models/llama/config.py:16-23](), [src/petals/models/bloom/config.py:16-22]()

## Configuration Properties

### Common Properties

All distributed model configurations share these properties:

1. **block_class**: The transformer block implementation used for this model
2. **attn_class**: The attention implementation used by the model
3. **block_prefix**: The parameter name prefix for blocks in the model
4. **DHT integration**: Parameters for connecting to the distributed network

### Model-Specific Properties

#### LLaMA Configuration

The LLaMA configuration includes support for Grouped-Query Attention (GQA) through the dynamic `num_key_value_groups` property:

```python
@property
def num_key_value_groups(self):
    return self.num_attention_heads // self.num_key_value_heads
```

This property calculates the number of query groups that share the same key and value projections, which is important for efficient memory usage in models with many attention heads.

Sources: [src/petals/models/llama/config.py:21-23]()

#### BLOOM Configuration

BLOOM uses a simpler attention mechanism with `num_key_value_groups = 1`, meaning it doesn't implement grouped queries (each query has its own key and value).

Sources: [src/petals/models/bloom/config.py:21]()

## DHT Integration

Model configurations integrate with the Distributed Hash Table (DHT) by automatically generating a DHT prefix when loading pretrained models:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Config as "DistributedModelConfig"
    participant DHT as "Distributed Hash Table"
    participant Servers as "Petals Servers"
    
    Client->>Config: from_pretrained("model_name")
    activate Config
    
    alt No DHT prefix specified
        Config->>Config: Generate DHT prefix from model name
        Note over Config: For LLaMA: "model-name-hf"<br>For BLOOM: "model-name-petals"
    end
    
    Config->>DHT: Connect using DHT prefix
    activate DHT
    
    DHT->>Servers: Discover servers hosting model blocks
    DHT-->>Config: Return server information
    deactivate DHT
    
    Config-->>Client: Return configured model
    deactivate Config
    
    Note over Client, Servers: Client can now use the model for<br>distributed inference and fine-tuning
```

Sources: [src/petals/models/llama/config.py:25-47](), [src/petals/models/bloom/config.py:23-35]()

### DHT Prefix Generation

Both model configurations implement different strategies for generating DHT prefixes:

#### LLaMA

For LLaMA models, the DHT prefix is generated by:
1. Taking the repository name from the model path
2. Replacing dots with hyphens
3. Adding "-hf" suffix if not already present

```python
dht_prefix = str(model_name_or_path)
dht_prefix = dht_prefix.split("/")[-1]  # Use only repo name to merge blocks hosted by different accounts
dht_prefix = dht_prefix.replace(".", "-")
if not dht_prefix.endswith("-hf"):
    dht_prefix += "-hf"
```

Sources: [src/petals/models/llama/config.py:35-41]()

#### BLOOM

For BLOOM models, the DHT prefix is generated by:
1. Taking the full model path
2. Adding "-petals" suffix (for backward compatibility)
3. Replacing dots with hyphens

```python
dht_prefix = str(model_name_or_path) + "-petals"
dht_prefix = dht_prefix.replace(".", "-")
```

Sources: [src/petals/models/bloom/config.py:32-33]()

## Configuration and Client-Server Interaction

The distributed model configurations play a central role in connecting clients to the distributed network of model servers:

```mermaid
graph TD
    subgraph "Client"
        AutoDistModel["AutoDistributedModelForCausalLM"]
        Config["DistributedModelConfig<br>(LLaMA or BLOOM)"]
        RemoteSeq["RemoteSequential"]
    end
    
    subgraph "DHT Network"
        DHT["Distributed Hash Table"]
        Server1["Server 1<br>Blocks 0-3"]
        Server2["Server 2<br>Blocks 4-7"]
        Server3["Server 3<br>Blocks 8-11"]
    end
    
    Config -->|"1. dht_prefix"| DHT
    DHT -->|"2. Discover servers"| Server1
    DHT -->|"2. Discover servers"| Server2
    DHT -->|"2. Discover servers"| Server3
    DHT -->|"3. Return server info"| Config
    
    Config -->|"4. Configure model"| AutoDistModel
    AutoDistModel -->|"5. Create"| RemoteSeq
    RemoteSeq -->|"6. Forward/backward"| Server1
    RemoteSeq -->|"6. Forward/backward"| Server2
    RemoteSeq -->|"6. Forward/backward"| Server3
    
    Config -->|"Sets model params"| ModelParams["- hidden_size<br>- num_attention_heads<br>- vocab_size<br>- etc."]
    Config -->|"Sets distribution params"| DistParams["- block_class<br>- block_prefix<br>- dht_prefix<br>- initial_peers"]
```

Sources: [src/petals/models/llama/config.py:16-47](), [src/petals/models/bloom/config.py:16-35]()

## Configuration for Fine-Tuning

Distributed model configurations include support for Parameter-Efficient Fine-Tuning (PEFT) through the `PTuneConfig` mixin:

- **P-Tuning**: Adds trainable prompt tokens
  - `n_prompt_tokens`: Number of trainable prompt tokens to add
  - `initialize_from_vocab`: Whether to initialize prompt tokens from vocabulary embeddings

- **LM Head Configuration**: Controls where the language model head is located
  - `lm_head_location`: Can be specified as "client" or "server"

These configuration options allow efficient fine-tuning of large language models without modifying all parameters, which is crucial for distributed settings with limited resources.

Sources: [src/petals/models/llama/config.py:8-10](), [src/petals/models/bloom/config.py:8-10]()

## Using Distributed Model Configurations

To work with a distributed model, you typically don't need to interact with these configuration classes directly. Instead, you would use the model's `from_pretrained` method:

```python
from petals import AutoDistributedModelForCausalLM

# Load distributed LLaMA model
model = AutoDistributedModelForCausalLM.from_pretrained("meta-llama/Llama-2-7b-hf")

# Behind the scenes, this creates a DistributedLlamaConfig
# and connects to the Petals network to find servers hosting model blocks
```

The configuration system handles:
1. Loading the model architecture and parameters
2. Connecting to the DHT network
3. Discovering servers hosting model blocks
4. Setting up the distributed execution pipeline

This abstracts away the complexity of distributed execution while providing a familiar Hugging Face Transformers-compatible interface.

## Summary

Distributed model configurations in Petals extend Hugging Face Transformers' configuration classes to support distributed execution across multiple machines. They handle:

1. Model architecture parameters (e.g., hidden size, number of attention heads)
2. Block implementation and structure
3. DHT integration for peer discovery
4. Parameter-efficient fine-tuning options

Each supported model (currently LLaMA and BLOOM) has its own configuration class with model-specific optimizations and parameters. These configurations serve as the bridge between the client application and the distributed network of model servers.

---

# Page: Model Block Optimization

# Model Block Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/models/bloom/block.py](src/petals/models/bloom/block.py)
- [src/petals/models/llama/block.py](src/petals/models/llama/block.py)
- [tests/test_optimized_layers.py](tests/test_optimized_layers.py)

</details>



This page documents how model blocks are optimized for efficient inference in Petals. It covers performance optimizations applied to transformer blocks, focusing on CUDA graph optimizations, cache management, and architecture-specific optimizations for models like LLaMA and BLOOM. For information about distributing model configurations across servers, see [Distributed Model Configurations](#5.1).

## Overview of Block Optimization

In Petals' distributed inference setup, optimizing individual model blocks is crucial for overall system performance. These optimizations specifically target inference-time efficiency when executing single-token generation steps, which is the most common pattern during text generation.

```mermaid
flowchart TD
    subgraph "Model Block Optimization"
        direction TB
        OB["Optimized Block Classes"]
        CG["CUDA Graph Optimization"]
        CM["Cache Management"]
        KVR["KV Cache Reordering"]
        
        OB --> CG
        OB --> CM
        OB --> KVR
    end
    
    subgraph "Performance Benefits"
        LI["Lower Inference Latency"]
        HT["Higher Throughput"]
        ME["Memory Efficiency"]
    end
    
    CG --> LI
    CG --> HT
    CM --> ME
    CM --> HT
    KVR --> LI
```

Sources: [src/petals/models/llama/block.py:32-222](). [src/petals/models/bloom/block.py:15-45]().

## Optimization Techniques

### CUDA Graph Optimization

CUDA Graphs are a key optimization technique used in Petals to improve inference performance. They allow for capturing and replaying sequences of CUDA operations, reducing CPU overhead and improving GPU utilization.

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant CG as "CUDA Graph"
    participant GPU
    
    App->>CG: "Capture operations"
    Note over CG: "make_inference_graphed_callable"
    CG->>GPU: "Execute once and record"
    
    loop Token Generation
        App->>CG: "Replay graph"
        CG->>GPU: "Execute optimized operations"
        GPU-->>App: "Return results"
    end
```

The `make_inference_graphed_callable` utility is used to convert PyTorch operations into CUDA graphs:

Sources: [src/petals/models/llama/block.py:23-42](), [src/petals/models/llama/block.py:140-154]().

### Optimized Model Components

Petals implements optimized versions of key model components to improve inference efficiency:

| Component | Optimization |
|-----------|-------------|
| Rotary Position Embeddings | CUDA graph for single token processing |
| Layer Normalization | CUDA graph for normalization operations |
| Attention Mechanism | Optimized computation path for single-token inference |
| Key-Value Cache | Efficient cache management and reordering |

Sources: [src/petals/models/llama/block.py:32-127](), [src/petals/models/llama/block.py:130-222]().

## Model-Specific Optimizations

### LLaMA Model Optimizations

The LLaMA model in Petals has three key optimized components:

```mermaid
classDiagram
    class "OptimizedLlamaAttention" {
        +_rotary_graph
        +_optimized_apply_rotary()
        +forward()
    }
    
    class "OptimizedLlamaDecoderLayer" {
        +pre_attn_graph
        +post_attn_graph
        +_optimized_input_layernorm()
        +_optimized_output_layernorm()
        +forward()
    }
    
    class "WrappedLlamaBlock" {
        +_reorder_cache_from_bloom_to_llama()
        +_reorder_cache_from_llama_to_bloom()
        +forward()
    }
    
    "OptimizedLlamaDecoderLayer" <|-- "WrappedLlamaBlock"
    "OptimizedLlamaDecoderLayer" *-- "OptimizedLlamaAttention"
```

1. **OptimizedLlamaAttention**: Optimizes attention computation, particularly for rotary embeddings during single-token inference.

2. **OptimizedLlamaDecoderLayer**: Applies CUDA graph optimizations to layer normalization and incorporates the optimized attention mechanism.

3. **WrappedLlamaBlock**: Wraps the optimized decoder layer to handle KV cache conversions between different model formats, enabling compatibility with the Petals distributed architecture.

Sources: [src/petals/models/llama/block.py:32-300]().

### BLOOM Model Optimizations

The BLOOM model uses a simpler optimization approach:

```mermaid
classDiagram
    class "BloomBlock" {
        +forward()
    }
    
    class "WrappedBloomBlock" {
        +forward()
    }
    
    "BloomBlock" <|-- "WrappedBloomBlock"
```

**WrappedBloomBlock**: A wrapper around the standard BLOOM block that handles:
- Proper attention mask creation
- Alibi tensor generation
- Past key-value handling for cached inference

Sources: [src/petals/models/bloom/block.py:15-45]().

## Conditional Optimization Paths

A key aspect of the optimizations is the conditional application based on the inference context:

```mermaid
flowchart TD
    Start["Forward Pass"] --> Decision{"Single token?\nInference mode?\nCUDA device?"}
    
    Decision -->|"Yes to all"| Optimized["Use optimized path\n(CUDA graphs)"]
    Decision -->|"No to any"| Standard["Use standard path"]
    
    Optimized --> End["Return output"]
    Standard --> End
```

The code applies optimizations only when all these conditions are met:
- Processing a single token (batch size of 1, sequence length of 1)
- Running in inference mode
- Using a CUDA device

This ensures that optimizations are applied only when they can provide benefits, falling back to the standard path for other cases like training or multi-token processing.

Sources: [src/petals/models/llama/block.py:92-95](), [src/petals/models/llama/block.py:184-209]().

## KV Cache Reordering

A critical optimization for distributed inference is proper Key-Value cache management. Different model architectures (BLOOM, LLaMA) use different formats for their KV caches, requiring conversion when interfacing between models and the Petals distributed system:

```mermaid
flowchart LR
    subgraph "Cache Formats"
        LlamaCache["LLaMA Cache Format\n[batch, heads, seq_len, dim]"]
        BloomCache["BLOOM Cache Format\n[batch*heads, seq_len, dim]"]
    end
    
    LlamaCache <-->|"_reorder_cache_from_llama_to_bloom()\n_reorder_cache_from_bloom_to_llama()"| BloomCache
```

The cache reordering functions transform the KV cache between these formats, enabling efficient integration with the Petals distributed execution model.

Sources: [src/petals/models/llama/block.py:280-300]().

## Performance Validation

The optimizations are validated through comprehensive testing that compares the outputs of optimized and unoptimized implementations:

```mermaid
flowchart TD
    Input["Test Input"] --> OBlock["Optimized Block"]
    Input --> UBlock["Unoptimized Block"]
    
    OBlock --> OOutput["Optimized Output"]
    UBlock --> UOutput["Unoptimized Output"]
    
    OOutput --> Compare["Compare Outputs\n(should be identical)"]
    UOutput --> Compare
```

Tests verify that optimized implementations produce numerically equivalent results to their unoptimized counterparts, ensuring that optimizations improve performance without sacrificing accuracy.

Sources: [tests/test_optimized_layers.py:187-224]().

## Integration with Distributed Inference

The optimized blocks are integrated into the broader Petals distributed inference system:

```mermaid
flowchart TD
    Client["Client Application"] -->|"Request"| PSM["RemoteSequenceManager"]
    PSM -->|"Route Request"| Server["Petals Server"]
    Server -->|"Load & Execute"| MB["OptimizedModelBlock"]
    MB -->|"Forward Pass"| OA["OptimizedAttention"]
    MB -->|"Forward Pass"| OM["OptimizedMLP"]
    MB -->|"Cache"| KVC["KV Cache"]
    
    OA --> Response["Response"]
    OM --> Response
    Response -->|"Return"| Client
```

When a client sends an inference request, the optimization comes into play during the execution of model blocks on the server. The optimized blocks provide faster execution, particularly for the token-by-token autoregressive generation pattern typical in LLM applications.

Sources: [src/petals/models/llama/block.py:32-300](), [src/petals/models/bloom/block.py:15-45]().

## Implementation Details

### CUDA Graph Creation

The CUDA graph optimization is applied through the `make_inference_graphed_callable` utility:

```python
self._rotary_graph = make_inference_graphed_callable(
    apply_rotary_pos_emb, sample_args=(query_states, key_states, cos, sin)
)
```

This creates a CUDA graph for the specified function with the given sample arguments, which can then be replayed efficiently during inference.

Sources: [src/petals/models/llama/block.py:37-42]().

### Conditional Application of Optimizations

Optimizations are conditionally applied based on the inference context:

```python
if hidden_states.size(1) == 1 and torch.is_inference_mode_enabled() and hidden_states.device.type == "cuda":
    hidden_states = self._optimized_input_layernorm(hidden_states)
else:
    hidden_states = self.input_layernorm(hidden_states)
```

This ensures that optimizations are only used when they can provide benefits, falling back to standard implementations otherwise.

Sources: [src/petals/models/llama/block.py:184-209]().

Through these optimizations, Petals achieves significant performance improvements for distributed inference, particularly for autoregressive generation tasks.

---

# Page: Parameter-Efficient Fine-Tuning

# Parameter-Efficient Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/prompt-tuning-personachat.ipynb](examples/prompt-tuning-personachat.ipynb)
- [examples/prompt-tuning-sst2.ipynb](examples/prompt-tuning-sst2.ipynb)
- [src/petals/utils/convert_block.py](src/petals/utils/convert_block.py)
- [src/petals/utils/peft.py](src/petals/utils/peft.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_priority_pool.py](tests/test_priority_pool.py)

</details>



Parameter-Efficient Fine-Tuning (PEFT) in Petals allows users to adapt large language models for specific downstream tasks without the computational and memory expense of full fine-tuning. This is particularly valuable in a distributed system like Petals, where models are split across multiple machines. This page documents the PEFT techniques supported in Petals, their implementation details, and usage patterns.

## Overview

Parameter-Efficient Fine-Tuning enables adaptation of large language models by modifying only a small subset of parameters or by adding a small number of new parameters while keeping the original model weights frozen. In Petals, this allows:

1. Adaptation of distributed models that would be impractical to fully fine-tune
2. Client-side training with relatively modest computational resources
3. Server-side inference with minimal overhead from adapters

```mermaid
graph TD
    subgraph "PEFT in Petals System"
        Client["Client Application"] -->|"Uses"| PEFT["Parameter-Efficient Fine-Tuning"]
        PEFT -->|"Client-side"| PT["Prompt Tuning"]
        PEFT -->|"Server-side"| LA["LoRA Adapters"]
        PT -->|"Keeps base model frozen"| DistModel["DistributedModel"]
        LA -->|"Applied to"| Server["Petals Server"]
        DistModel -->|"Forwards to"| Server
    end
```

Sources: [examples/prompt-tuning-sst2.ipynb:14-17](), [examples/prompt-tuning-personachat.ipynb:14-17]()

## Supported PEFT Techniques

Petals currently supports two main approaches to parameter-efficient fine-tuning:

### Prompt Tuning

Prompt Tuning adds trainable "soft prompt" tokens to the input sequence. These tokens are learned during training while the rest of the model remains frozen on the servers. This approach offers several advantages:

- Simple implementation (training only embedding-like parameters)
- Very parameter-efficient (typically <0.1% of model parameters)
- Maintenance of privacy (base models remain unchanged on servers)

Petals supports two modes of prompt tuning:

1. **Basic Prompt Tuning (`ptune`)**: Adds trainable tokens only at the input
2. **Deep Prompt Tuning (`deep_ptune`)**: Adds separate trainable tokens at each transformer layer for better performance

```mermaid
graph LR
    subgraph "Prompt Tuning Modes"
        Input["Input Tokens"] --> Tokenizer["Tokenizer"]
        
        subgraph "Basic Prompt Tuning (ptune)"
            Tokenizer --> Concat1["Concatenate"]
            PrefixTokens1["Trainable Prefix Tokens"] --> Concat1
            Concat1 --> ModelLayers1["Frozen Model Layers"]
            ModelLayers1 --> Output1["Output"]
        end
        
        subgraph "Deep Prompt Tuning (deep_ptune)"
            Tokenizer --> Concat2["Concatenate"]
            InputPrefix["Input Prefix Tokens"] --> Concat2
            Concat2 --> Layer1["Layer 1"]
            Layer1Prefix["Layer 1 Prefix"] --> Layer1
            Layer1 --> Layer2["Layer 2"]
            Layer2Prefix["Layer 2 Prefix"] --> Layer2
            Layer2 --> Output2["Output"]
        end
    end
```

Sources: [examples/prompt-tuning-sst2.ipynb:95-101](), [examples/prompt-tuning-personachat.ipynb:84-88]()

### LoRA (Low-Rank Adaptation)

LoRA adapts the model by adding low-rank decomposition matrices to specific layers (typically attention layers). These low-rank matrices create an efficient adaptation pathway while the original weights stay frozen.

In Petals, LoRA adapters:
- Can be loaded on the server side
- Support multiple adapters for the same model
- Work with both full-precision and quantized models (INT8, NF4)

```mermaid
graph TD
    subgraph "LoRA in Petals"
        Input["Input"] --> ModelBlock["Model Block"]
        ModelBlock --> LinearLayer["Linear Layer (frozen)"]
        LinearLayer --> MainPath["Main Path (frozen weights W)"]
        LinearLayer --> LoRAPath["LoRA Path (BA weights)"]
        MainPath --> Add["Add"]
        LoRAPath --> Add
        Add --> Output["Output"]
        
        AdapterContext["AdapterContextMixin"] -->|"Controls active adapter"| LoRAPath
        UsingAdapter["using_adapter() Context"] -->|"Sets"| AdapterContext
    end
```

Sources: [src/petals/utils/peft.py:132-170](), [src/petals/utils/peft.py:173-189]()

## Implementation Architecture

The PEFT implementation in Petals is distributed between client and server components:

```mermaid
classDiagram
    class DistributedLlamaForSequenceClassification {
        +pre_seq_len: int
        +tuning_mode: str
        +prefix_encoder: nn.Embedding
        +forward()
    }
    
    class DistributedBloomForCausalLM {
        +pre_seq_len: int
        +tuning_mode: str
        +prefix_encoder: nn.Embedding
        +forward()
    }
    
    class AdapterContextMixin {
        +_context_active_adapter
        +using_adapter()
        +active_adapter
    }
    
    class LoraLinear {
        +lora_A: dict
        +lora_B: dict
        +forward()
    }
    
    class LoraLinear8bitLt {
        +lora_A: dict
        +lora_B: dict
        +forward()
    }
    
    class LoraLinear4bit {
        +lora_A: dict
        +lora_B: dict
        +forward()
    }
    
    DistributedLlamaForSequenceClassification --|> "Client-side"
    DistributedBloomForCausalLM --|> "Client-side"
    
    AdapterContextMixin --|> "Server-side"
    LoraLinear --|> AdapterContextMixin
    LoraLinear8bitLt --|> LoraLinear
    LoraLinear4bit --|> LoraLinear
```

Sources: [src/petals/utils/peft.py:133-167](), [src/petals/utils/peft.py:173-189]()

### Client-Side Implementation

On the client side, prompt tuning is implemented in distributed model classes that:

1. Initialize trainable prefix embeddings based on `pre_seq_len` and `tuning_mode` parameters
2. Modify the forward pass to prepend these trainable tokens to inputs or layer activations
3. Ensure backward passes update only these prefix parameters, not the base model

### Server-Side Implementation

On the server side, LoRA is implemented through:

1. Adapter-aware linear layer replacements (`LoraLinear`, `LoraLinear8bitLt`, `LoraLinear4bit`)
2. Context-based adapter selection via `AdapterContextMixin` and `using_adapter` context manager
3. Functions to load and apply adapters to specific model blocks

## Using PEFT in Petals

### Prompt Tuning Example

Here's how to use prompt tuning for a sentiment classification task with SST-2:

```python
from petals import DistributedLlamaForSequenceClassification
from transformers import LlamaTokenizer

# Initialize tokenizer
tokenizer = LlamaTokenizer.from_pretrained("enoch/llama-65b-hf")
tokenizer.pad_token = tokenizer.unk_token

# Create model with prompt tuning enabled
model = DistributedLlamaForSequenceClassification.from_pretrained(
    "enoch/llama-65b-hf",
    pre_seq_len=8,               # Number of trainable prefix tokens
    tuning_mode="ptune"          # Basic prompt tuning 
).to("cuda")

# Only prefix tokens will be trained, rest of model is frozen
for name, param in model.named_parameters():
    if param.requires_grad:
        print(name, param.requires_grad)
```

Sources: [examples/prompt-tuning-sst2.ipynb:132-141]()

### LoRA Adapter Management

The server-side code for managing LoRA adapters:

```python
from petals.utils.peft import add_adapter_to_block, create_lora_adapter, load_peft, using_adapter

# Prepare block for LoRA adapters
create_lora_adapter(block)

# Load adapter from Hugging Face Hub
adapter_config, adapter_state_dict = load_peft(
    "adapter_repo_id",
    block_idx=block_index,
    cache_dir="path/to/cache"
)

# Add adapter to block
add_adapter_to_block(
    block, 
    block_index, 
    "adapter_name", 
    adapter_config, 
    adapter_state_dict
)

# Use adapter in context
with using_adapter("adapter_name"):
    outputs = block(inputs)
```

Sources: [src/petals/utils/peft.py:192-213](), [src/petals/utils/peft.py:212-261](), [src/petals/utils/convert_block.py:62-72]()

## PEFT Workflows in Petals

The typical workflow for parameter-efficient fine-tuning in Petals involves:

```mermaid
sequenceDiagram
    participant Client
    participant DistModel as Distributed Model
    participant Server as Petals Servers
    
    Note over Client, Server: Prompt Tuning (Client-side)
    
    Client->>DistModel: Initialize with pre_seq_len and tuning_mode
    DistModel->>DistModel: Create trainable prefix parameters
    
    loop Training
        Client->>DistModel: Forward pass with input_ids
        DistModel->>DistModel: Prepend trainable prefix tokens
        DistModel->>Server: Forward through remote blocks
        Server->>DistModel: Return activations
        Client->>DistModel: Compute loss
        Client->>DistModel: Backward pass
        DistModel->>DistModel: Update only prefix parameters
    end
    
    Note over Client, Server: LoRA (Server-side)
    
    Client->>Server: Load LoRA adapter(s)
    Server->>Server: Create adapter-aware linear layers
    
    Client->>Server: Request with adapter context
    Server->>Server: Use specified adapter in forward pass
    Server->>Client: Return adapted outputs
```

Sources: [examples/prompt-tuning-sst2.ipynb:247-259](), [examples/prompt-tuning-personachat.ipynb:247-259]()

## Technical Details

### Memory Usage

PEFT significantly reduces memory requirements compared to full fine-tuning:

| Technique | Parameters for 7B Model | % of Full Model |
|-----------|-------------------------|-----------------|
| Full Fine-tuning | 7 billion | 100% |
| Prompt Tuning (8 tokens) | ~20,000 | ~0.0003% |
| Deep Prompt Tuning (8 tokens) | ~5 million | ~0.07% |
| LoRA (r=8, all attention layers) | ~10 million | ~0.14% |

The `estimate_adapter_memory_per_block` function in `petals.utils.peft` provides a way to calculate memory requirements for adapters.

Sources: [src/petals/utils/peft.py:263-283]()

### Implementation Notes

1. **Adapter Context**: The `AdapterContextMixin` implements thread-local storage for the active adapter, ensuring that the correct adapter is used during forward passes through a context manager.

2. **Loading Adapters**: Adapters are loaded from the Hugging Face Hub using safetensors for security and efficiency.

3. **Quantization Compatibility**: The implementation supports both full-precision and quantized models (8-bit and 4-bit) through specialized LoRA linear layers.

4. **Block Conversion**: When adapters are specified during block conversion, they are applied after any quantization or tensor parallelism.

Sources: [src/petals/utils/peft.py:31-130](), [src/petals/utils/convert_block.py:25-72]()

## Conclusion

Parameter-Efficient Fine-Tuning is a core capability of Petals that enables efficient adaptation of large language models in a distributed setting. By supporting both client-side prompt tuning and server-side LoRA adapters, Petals provides a flexible framework for customizing models for specific tasks while minimizing computational and memory requirements.

To see complete examples of PEFT in action, check the example notebooks for [text classification](examples/prompt-tuning-sst2.ipynb) and [dialogue generation](examples/prompt-tuning-personachat.ipynb) included in the repository.

---

# Page: Usage Examples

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

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-tests.yaml](.github/workflows/run-tests.yaml)
- [.gitignore](.gitignore)
- [tests/test_aux_functions.py](tests/test_aux_functions.py)
- [tests/test_sequence_manager.py](tests/test_sequence_manager.py)
- [tests/test_server_stats.py](tests/test_server_stats.py)
- [tests/test_tensor_parallel.py](tests/test_tensor_parallel.py)

</details>



This document provides a guide for developers contributing to the Petals project, focusing on development practices, testing infrastructure, and debugging techniques. It covers the essential information needed to effectively test and maintain the codebase.

## Development Environment Setup

### Installing Development Dependencies

To set up a development environment for Petals, install the package with development dependencies:

```bash
pip install .[dev]
```

This command installs both the standard dependencies and additional packages required for testing and development.

Sources: [.github/workflows/run-tests.yaml:44]()

### Recommended Environment

For development, it's recommended to use:
- Python 3.8 - 3.11 (these versions are tested in CI)
- A virtual environment to isolate dependencies
- Git for version control

## Testing Framework

Petals uses PyTest as its primary testing framework, with several custom fixtures and testing patterns.

### Test Organization

```mermaid
graph TD
    TestDir["tests/ directory"]
    AuxTests["test_aux_functions.py<br>Utility function tests"]
    SequenceTests["test_sequence_manager.py<br>Sequence routing tests"]
    ServerTests["test_server_stats.py<br>Server statistics tests"]
    TPTests["test_tensor_parallel.py<br>Tensor parallelism tests"]
    Utils["test_utils.py<br>Shared test utilities"]
    
    TestDir --> AuxTests
    TestDir --> SequenceTests
    TestDir --> ServerTests
    TestDir --> TPTests
    TestDir --> Utils
    
    AuxTests --> Functions["pack_args_kwargs<br>measure_compute_rps<br>etc."]
    SequenceTests --> SeqManager["RemoteSequenceManager<br>make_sequence()"]
    ServerTests --> ServerInfo["Server information<br>cache management"]
    TPTests --> TPBlocks["TensorParallel blocks<br>gradient validation"]
```

Sources: [tests/test_aux_functions.py](), [tests/test_sequence_manager.py](), [tests/test_server_stats.py](), [tests/test_tensor_parallel.py]()

### PyTest Markers

Petals tests use several PyTest markers:

- `@pytest.mark.forked`: Used for tests that must run in a separate process to avoid interference with other tests
- `@pytest.mark.parametrize`: Used to run the same test function with different parameters

Example from the codebase:

```python
@pytest.mark.forked
@pytest.mark.parametrize("inference", [False, True])
@pytest.mark.parametrize("n_tokens", [1, 16])
@pytest.mark.parametrize("tensor_parallel", [False, True])
def test_compute_throughput(inference: bool, n_tokens: int, tensor_parallel: bool):
    # Test implementation
```

Sources: [tests/test_aux_functions.py:29-49]()

## Test Environment Setup

### Test Swarm Architecture

Petals tests use a minimal but complete swarm with multiple components:

```mermaid
graph TD
    TestRunner["PyTest<br>Test Runner"]
    Bootstrap["DHT Bootstrap Node<br>run_dht.py"]
    Server1["Server 1<br>Blocks 0-5<br>Auto-rebalancing"]
    Server2["Server 2<br>Fixed blocks 0-5"]
    Server3["Server 3<br>Blocks 0-14<br>Attn cache & chunking"]
    Server4["Server 4<br>Blocks 0-2<br>Tensor parallelism"]
    Client["Test Client<br>RemoteSequential"]
    
    TestRunner --> Bootstrap
    TestRunner --> Server1
    TestRunner --> Server2
    TestRunner --> Server3
    TestRunner --> Server4
    TestRunner --> Client
    
    Bootstrap -- "peer discovery" --> Server1
    Bootstrap -- "peer discovery" --> Server2
    Bootstrap -- "peer discovery" --> Server3
    Bootstrap -- "peer discovery" --> Server4
    
    Client -- "inference requests" --> Server1
    Client -- "inference requests" --> Server2
    Client -- "inference requests" --> Server3
    Client -- "inference requests" --> Server4
```

Sources: [.github/workflows/run-tests.yaml:52-90]()

### Setting Up a Test Environment Locally

To set up a test environment similar to what's used in CI:

1. Start the DHT bootstrap node:
   ```bash
   python -m petals.cli.run_dht \
     --identity_path tests/bootstrap.id \
     --host_maddrs /ip4/127.0.0.1/tcp/31337
   ```

2. Set up server nodes:
   ```bash
   export INITIAL_PEERS=/ip4/127.0.0.1/tcp/31337/p2p/QmS9KwZptnVdB9FFV7uGgaTq4sEKBwcYeKZDfSpyKDUd1g
   export MODEL_NAME="bigscience/bloom-560m"  # or another supported model
   
   # Server with auto-rebalancing
   python -m petals.cli.run_server $MODEL_NAME \
     --device cpu --torch_dtype float32 --initial_peers $INITIAL_PEERS \
     --num_blocks 5 --throughput 1 --mean_balance_check_period 10
   
   # Server with fixed blocks
   python -m petals.cli.run_server $MODEL_NAME \
     --device cpu --torch_dtype float32 --initial_peers $INITIAL_PEERS \
     --block_indices 0:5 --throughput 1 --identity_path tests/server2.id
   
   # Server for attention cache & chunking tests
   python -m petals.cli.run_server $MODEL_NAME \
     --device cpu --torch_dtype float32 --initial_peers $INITIAL_PEERS \
     --num_blocks 14 --throughput auto \
     --attn_cache_tokens 2048 --max_chunk_size_bytes 1024
   
   # Server for tensor parallelism tests (BLOOM only)
   python -m petals.cli.run_server $MODEL_NAME \
     --device cpu --torch_dtype float32 --initial_peers $INITIAL_PEERS \
     --block_indices 0:2 --throughput auto --tensor_parallel_devices cpu cpu
   ```

Sources: [.github/workflows/run-tests.yaml:54-84]()

## Running Tests

### Running Tests Locally

To run the full test suite:

```bash
pytest tests --durations=0 --durations-min=1.0 -v
```

To run a specific test:

```bash
pytest tests/test_aux_functions.py::test_compute_throughput -v
```

Environment variables used during testing:

```bash
# Share disk cache between Petals servers, clients, and HF Transformers
export TRANSFORMERS_CACHE=~/.cache/petals

# Required for macOS to handle forking correctly
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES

# Limit retries to see tracebacks instead of retrying indefinitely
export PETALS_MAX_RETRIES=10
```

Sources: [.github/workflows/run-tests.yaml:96-105]()

### Key Test Cases

#### 1. Utility Functions

Tests in `test_aux_functions.py` validate core utilities:

- `test_bnb_not_imported_when_unnecessary`: Ensures bitsandbytes is not imported unless needed
- `test_compute_throughput`: Validates throughput measurement functionality
- `test_pack_inputs`: Tests input packing/unpacking with complex nested structures

Sources: [tests/test_aux_functions.py:16-75]()

#### 2. Sequence Manager

Tests in `test_sequence_manager.py` validate routing behavior:

- Tests the creation of sequences in different modes
- Verifies proper shutdown behavior using a custom sequence manager

Sources: [tests/test_sequence_manager.py:16-57]()

#### 3. Server Statistics

Tests in `test_server_stats.py` validate server information:

- Tests cache token management across multiple sessions
- Verifies cache accounting is accurate

Sources: [tests/test_server_stats.py:12-39]()

#### 4. Tensor Parallelism

Tests in `test_tensor_parallel.py` validate tensor-parallel execution:

- Tests different configurations and device counts
- Verifies outputs and gradients match between regular and tensor-parallel blocks

Sources: [tests/test_tensor_parallel.py:13-49]()

## CI/CD Pipeline

### GitHub Actions Workflow

Petals uses GitHub Actions for continuous integration, with a comprehensive test matrix.

```mermaid
flowchart TD
    Trigger["Trigger:<br>Push to main<br>or Pull Request"]
    Setup["Setup:<br>Checkout Code<br>Install Python<br>Install Dependencies"]
    TestSwarm["Set Up Test Swarm:<br>1. Bootstrap DHT<br>2. Start Server 1 (auto-balancing)<br>3. Start Server 2 (fixed blocks)<br>4. Start Server 3 (attn cache)<br>5. Start Server 4 (tensor parallel)"]
    RunTests["Run Tests:<br>pytest tests"]
    Benchmarks["Verify Benchmarks:<br>benchmark_inference.py<br>benchmark_forward.py<br>benchmark_training.py"]
    Cleanup["Cleanup:<br>Stop servers<br>Stop DHT"]
    
    Trigger --> Setup
    Setup --> TestSwarm
    TestSwarm --> RunTests
    RunTests --> Benchmarks
    Benchmarks --> Cleanup
```

Sources: [.github/workflows/run-tests.yaml:9-120]()

### Test Matrix

Tests run across multiple configurations:

| Model | OS | Python Versions |
|-------|----|----|
| bigscience/bloom-560m | Ubuntu | 3.8, 3.11 |
| Maykeye/TinyLLama-v0 | Ubuntu | 3.8, 3.11 |
| Maykeye/TinyLLama-v0 | macOS | 3.10, 3.11 |
| artek0chumak/TestMixtral | Ubuntu | 3.8, 3.11 |

Sources: [.github/workflows/run-tests.yaml:10-21]()

## Writing Tests for Petals

### Test Structure

Tests in Petals follow a consistent pattern:

1. Mark test with appropriate PyTest markers
2. Set up test environment and prerequisites
3. Create test instances of required components
4. Exercise functionality and validate results
5. Clean up resources

Example test structure:

```python
@pytest.mark.forked
def test_component_functionality():
    # 1. Setup
    config = AutoDistributedConfig.from_pretrained(MODEL_NAME)
    dht = DHT(initial_peers=INITIAL_PEERS, client_mode=True, start=True)
    
    # 2. Create test components
    component = ComponentUnderTest(config, dht=dht)
    
    # 3. Exercise functionality
    result = component.some_method(test_input)
    
    # 4. Validate
    assert expected_condition(result)
    
    # 5. Cleanup
    component.shutdown()
    dht.shutdown()
```

### Custom Test Utilities

For complex testing scenarios, Petals uses custom test utilities:

```python
class RemoteSequenceManagerWithChecks(RemoteSequenceManager):
    """A sequence manager that signals if it was shut down"""

    def __init__(self, *args, _was_shut_down: threading.Event, **kwargs):
        super().__init__(*args, **kwargs)
        self._was_shut_down = _was_shut_down

    def shutdown(self):
        super().shutdown()
        assert not self.is_alive()
        self._was_shut_down.set()
```

Sources: [tests/test_sequence_manager.py:46-57]()

## Debugging Tests

### Common Issues

1. **Process Isolation**: Some tests modify global state and require the `@pytest.mark.forked` marker to avoid interference

2. **Resource Cleanup**: Ensure threads and processes are terminated properly after tests

3. **macOS Forking**: On macOS, set `OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES` to handle forking correctly

4. **Memory Requirements**: Tests may need increased swap space:
   ```yaml
   - name: Increase swap space
     if: ${{ matrix.os == 'ubuntu' }}
     uses: pierotofy/set-swap-space@master
     with:
       swap-size-gb: 10
   ```

Sources: [.github/workflows/run-tests.yaml:25-29](), [.github/workflows/run-tests.yaml:99-100]()

### Advanced Debugging Techniques

1. **Examining Server Logs**: Server logs can be monitored during test execution
   ```bash
   tail -n 100 -f bootstrap.log server*.log
   ```

2. **Limiting Retries**: Set `PETALS_MAX_RETRIES` to a low value to see errors instead of endless retries

3. **Test in Isolation**: Run specific tests in isolation to identify interference between tests

Sources: [.github/workflows/run-tests.yaml:87-88](), [.github/workflows/run-tests.yaml:103]()

## Benchmarking

After tests complete successfully, benchmarks are run to verify core functionality:

1. **Inference Benchmark**:
   ```bash
   python benchmarks/benchmark_inference.py --model $MODEL_NAME --initial_peers $INITIAL_PEERS --torch_dtype float32 --seq_len 3
   ```

2. **Forward Pass Benchmark**:
   ```bash
   python benchmarks/benchmark_forward.py --model $MODEL_NAME --initial_peers $INITIAL_PEERS --torch_dtype float32 --seq_len 3 --batch_size 3 --n_steps 1
   ```

3. **Training Benchmarks**:
   ```bash
   python benchmarks/benchmark_training.py --model $MODEL_NAME --initial_peers $INITIAL_PEERS --torch_dtype float32 --seq_len 3 --batch_size 3 --pre_seq_len 1 --n_steps 1 --task cls
   
   python benchmarks/benchmark_training.py --model $MODEL_NAME --initial_peers $INITIAL_PEERS --torch_dtype float32 --seq_len 3 --batch_size 3 --pre_seq_len 1 --n_steps 1 --task causal_lm
   ```

Sources: [.github/workflows/run-tests.yaml:109-116]()