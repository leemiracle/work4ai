<!-- source: DeepWiki mcp.deepwiki.com · repo BlinkDL/AI-Writer · page 2 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- README.md
- model/wangwen-2022-02-15.json
- run.py
- server.bat
- server.py
- src/model.py
- web-client/index.html
- web-client/index.js

</details>



## Purpose and Scope

This document provides a technical overview of the AI-Writer system architecture. It explains how the system components interact to provide AI-assisted novel writing using the RWKV (Receptance Weighted Key Value) language model. For detailed information on specific components, please refer to the dedicated wiki pages: [RWKV Model](#2.1) and [Text Generation Pipeline](#2.2). For interface descriptions, see [User Interfaces](#3).

## High-Level Architecture Overview

The AI-Writer system leverages the RWKV language model to generate coherent text continuations based on user input. The system is designed to support multiple hardware platforms with different performance characteristics.

```mermaid
graph TD
    User["User"] -->|"Interacts with"| CLI["Command Line Interface\nrun.py"]
    User -->|"Interacts with"| Web["Web Interface\nserver.py + web-client"]
    CLI -->|"Uses"| Core["RWKV Model\nsrc/model.py"]
    Web -->|"Uses"| Core
    Core -->|"Loads"| Weights["Model Weights\n.pth files"]
    Core -->|"Uses"| Vocabulary["Chinese Vocabulary\n.json files"]
    Core -->|"Uses"| Utils["Utility Functions\nsrc/utils.py"]
    
    subgraph "Running Modes"
        CLI
        Web
    end
    
    subgraph "Core Components"
        Core
        Utils
        Weights
        Vocabulary
    end
```

Sources: [README.md:11-19](), [run.py:11-28](), [server.py:1-36]()

The system consists of two primary components:
1. **User interfaces** (CLI and web-based) that collect input and display output
2. **RWKV Model** that performs text generation based on input context

## User Interfaces

AI-Writer provides two user interfaces:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface\nrun.py"]
        Web["Web Server Interface\nserver.py"]
        WebClient["Web Client\nweb-client/index.html"]
        
        Web <-->|"WebSocket"| WebClient
    end
    
    CLI -->|"Loads Model"| Model["RWKV Model"]
    Web -->|"Loads Model"| Model
    
    CLI -->|"Takes input"| User1["Command Line User"]
    WebClient -->|"Takes input"| User2["Browser User"]
```

Sources: [run.py:1-67](), [server.py:40-157](), [web-client/index.html:1-77]()

### Command Line Interface

The command line interface (`run.py`) allows users to generate text directly in the console. It takes an initial context as input and generates a specified number of characters.

Key configuration parameters include:
- `LENGTH_OF_EACH`: Controls how many characters to generate per run
- `NUM_OF_RUNS`: Defines how many times to run the generation process
- `top_p`: Controls the sampling diversity (higher values = more diverse output)

### Web Interface

The web interface consists of a WebSocket server (`server.py`) and a browser-based client (`web-client/index.html`). The server architecture uses multi-processing to separate socket handling from model inference:

```mermaid
graph TD
    Main["Main Process"] --> SocketWorker["SocketWorker Process"]
    Main --> NeuralWorker["NeuralWorker Process"]
    
    SocketWorker <-->|"Queues"| NeuralWorker
    
    SocketWorker <-->|"WebSocket"| Client["Web Client\nindex.html"]
    Client -->|"User Input"| User["User"]
    Client -->|"Generated Text"| User
    
    NeuralWorker -->|"Loads"| Model["RWKV Model"]
```

Sources: [server.py:40-67](), [server.py:69-157](), [server.py:159-294]()

The web interface allows users to:
- Input initial text
- Generate continuations
- Request alternative continuations for the same input
- Save and load writing sessions

## RWKV Model Architecture

The RWKV model forms the core of the AI-Writer system. It combines features of both RNNs and Transformers:

```mermaid
graph TD
    Input["Input Tokens"] --> Embedding["Embedding Layer\ntok_emb"]
    Embedding --> Block1["RWKV Block 1"]
    Block1 --> Block2["RWKV Block 2"]
    Block2 --> BlockN["..."]
    BlockN --> BlockFinal["RWKV Block N"]
    BlockFinal --> LayerNorm["Layer Normalization\nln_f"]
    LayerNorm --> Output["Output Layer\nhead"]
    
    subgraph "RWKV Block Structure"
        direction TB
        In["Input"] --> LN1["LayerNorm 1\nln1"]
        LN1 --> TimeMix["RWKV_TimeMix\nattn"]
        TimeMix --> Add1["Add"]
        In --> Add1
        Add1 --> LN2["LayerNorm 2\nln2"]
        LN2 --> ChannelMix["RWKV_ChannelMix\nmlp"]
        ChannelMix --> Add2["Add"]
        Add1 --> Add2
        Add2 --> Out["Output"]
    end
```

Sources: [src/model.py:13-167]()

The model architecture includes:

1. **Token Embedding Layer**: Converts input tokens into vector representations
2. **RWKV Blocks**: Each block contains:
   - **RWKV_TimeMix**: Handles temporal relationships (similar to attention in Transformers)
   - **RWKV_ChannelMix**: Processes feature interactions across channels
3. **Layer Normalization**: Normalizes the final output
4. **Output Layer**: Produces probability distributions for next token prediction

This architecture enables the model to process context efficiently while maintaining good quality text generation.

## Text Generation Pipeline

The text generation process in AI-Writer follows a sequential pipeline:

```mermaid
flowchart TB
    Input["Input Context"] --> Tokenize["Tokenize Input\ntrain_dataset.stoi"]
    Tokenize --> Process["Process through RWKV Model\nmodel"]
    Process --> Logits["Generate Logits\nout"]
    Logits --> Sample["Sample Next Token\nsample_logits"]
    Sample --> Append["Append to Generated Text\nnp.append"]
    Append --> Check{"Reached\ntarget length?"}
    Check -->|"No"| Process
    Check -->|"Yes"| Output["Final Generated Text"]
    
    Utils["src/utils.py"] -.->|"sampling functions"| Sample
```

Sources: [run.py:117-159](), [server.py:238-281]()

The pipeline steps are:

1. **Input Processing**: The user's input text is tokenized using the model's vocabulary
2. **Context Window Management**: The system maintains a sliding window of the most recent tokens (default: 512)
3. **Model Inference**: The tokens are processed through the RWKV model
4. **Token Sampling**: The next token is sampled from the probability distribution using top-p sampling
5. **Iteration**: The process repeats until the desired length is reached

## Hardware Support Architecture

AI-Writer is designed to run on multiple hardware platforms:

```mermaid
graph TD
    AIWriter["AI-Writer System"] --> GPU["NVIDIA GPU Mode\nCUDA"]
    AIWriter --> DML["AMD/Intel GPU Mode\nDirectML"]
    AIWriter --> CPU["CPU Mode\nPyTorch"]
    
    GPU --> |"Loads Model"| CudaModel["CUDA Model\n.pth"]
    DML --> |"Loads Model"| ONNXModel["ONNX Model\n.onnx"]
    CPU --> |"Loads Model"| CPUModel["CPU Model\n.pth"]
```

Sources: [README.md:40-49](), [run.py:21-28](), [server.py:13-20]()

The system supports three execution modes:
- **NVIDIA GPU Mode** (`gpu`): Uses CUDA for fastest performance
- **AMD/Intel GPU Mode** (`dml`): Uses DirectML through ONNX Runtime
- **CPU Mode** (`cpu`): Uses standard PyTorch CPU execution

Each mode uses a different model loading path in the codebase, but presents the same interface to the rest of the system.

## Model Loading Process

The model loading process varies depending on the selected hardware mode:

```mermaid
flowchart TB
    Start["Start Model Loading"] --> CheckDevice{"Check RUN_DEVICE"}
    CheckDevice -->|"dml"| LoadONNX["Load ONNX Model\nfor DirectML"]
    CheckDevice -->|"gpu/cpu"| LoadPTH["Load PyTorch Model"]
    
    LoadPTH --> ProcessWeights["Process Time Weights"]
    ProcessWeights --> MoveToDevice{"Move to Device"}
    MoveToDevice -->|"gpu"| MoveToGPU["Move to CUDA"]
    MoveToDevice -->|"cpu"| KeepOnCPU["Keep on CPU"]
    
    LoadONNX --> CreateSession["Create ONNX Runtime Session"]
    CreateSession --> SetProvider["Set DML Provider"]
    
    MoveToGPU --> End["End Model Loading"]
    KeepOnCPU --> End
    SetProvider --> End
```

Sources: [run.py:79-112](), [server.py:176-220]()

The model loading process handles:
1. Loading the appropriate model format (.pth or .onnx)
2. Processing time-mixing weights for efficiency
3. Moving the model to the appropriate device (GPU or CPU)

## Data Flow From Natural Language to Code Entities

This diagram illustrates how user text flows through the system's code entities:

```mermaid
graph LR
    subgraph "Natural Language Space"
        InputText["User Input Text"]
        GeneratedText["Generated Text"]
    end
    
    subgraph "Code Entity Space"
        Tokenizer["train_dataset.stoi/itos\nVocabulary Mapping"]
        Model["GPT Class\nRWKV Model"]
        Sampler["sample_logits Function\nToken Selection"]
    end
    
    InputText -->|"Tokenization"| Tokenizer
    Tokenizer -->|"Token IDs"| Model
    Model -->|"Logits"| Sampler
    Sampler -->|"Token ID"| Tokenizer
    Tokenizer -->|"Decoded Text"| GeneratedText
```

Sources: [run.py:69-77](), [run.py:119](), [run.py:146-157](), [server.py:238-255]()

## Configuration Parameters

The system's behavior is controlled by key configuration parameters:

| Parameter | Description | Default Value | Location |
|-----------|-------------|---------------|----------|
| `RUN_DEVICE` | Hardware mode (gpu/dml/cpu) | 'gpu' | run.py, server.py |
| `ctx_len` | Context length (token window) | 512 | run.py, server.py |
| `n_layer` | Number of model layers | 12 | run.py, server.py |
| `n_head` | Number of attention heads | 12 | run.py, server.py |
| `top_p` | Sampling diversity parameter | 0.75 | run.py, server.py |
| `LENGTH_OF_EACH` | Generation length | 512 (run.py), 20 (server.py) | run.py, server.py |

Sources: [run.py:28-36](), [server.py:20-28](), [run.py:56-59](), [server.py:30-35]()

## Execution Flow

The execution flow through the system follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "User Interface"
    participant Model as "RWKV Model"
    participant Utils as "Utility Functions"
    
    User->>Interface: Input context text
    Interface->>Model: Send tokenized input
    Model->>Model: Process tokens
    Model->>Utils: Send output logits
    Utils->>Utils: Sample next token
    Utils->>Interface: Return sampled token
    Interface->>Interface: Append token to text
    Interface->>User: Display updated text
    
    loop Until desired length
        Interface->>Model: Send updated context
        Model->>Model: Process tokens
        Model->>Utils: Send output logits
        Utils->>Utils: Sample next token
        Utils->>Interface: Return sampled token
        Interface->>Interface: Append token to text
        Interface->>User: Display updated text
    end
```

Sources: [run.py:117-159](), [server.py:238-281]()

## Summary

The AI-Writer system architecture consists of:

1. **Dual User Interfaces**: Command-line and web-based interfaces
2. **RWKV Model**: A hybrid RNN/Transformer architecture optimized for efficient text generation
3. **Text Generation Pipeline**: Converts user input into generated text through tokenization, model inference, and token sampling
4. **Hardware Abstraction Layer**: Enables execution on multiple hardware platforms

The architecture supports flexible deployment options while maintaining a consistent text generation experience. The modular design separates concerns between user interaction, model inference, and hardware acceleration.

For more detailed information about specific components:
- See [RWKV Model](#2.1) for details on the model architecture
- See [Text Generation Pipeline](#2.2) for details on the generation process
- See [User Interfaces](#3) for details on the CLI and web interfaces

---

