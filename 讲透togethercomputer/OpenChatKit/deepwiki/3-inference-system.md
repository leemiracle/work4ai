<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/OpenChatKit · page 3 Inference System · fetched 2026-12-02 -->

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/README.md](inference/README.md)
- [inference/bot.py](inference/bot.py)

</details>



The Inference System in OpenChatKit provides the runtime environment for using trained language models in a conversational context. This system handles model loading, memory management across various hardware configurations, text generation, and optional retrieval-augmented generation capabilities.

For information about the Training System, see [Training System](#2).

## System Architecture

The OpenChatKit Inference System consists of three primary components that work together to enable conversational AI interactions:

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        shell["OpenChatKitShell"]
        commands["Shell Commands"]
    end
    
    subgraph "Model Execution Layer"
        chatModel["ChatModel"]
        stopCriteria["StopWordsCriteria"]
        tokenizer["Tokenizer"]
    end
    
    subgraph "Memory Management Layer"
        deviceMap["Device Mapping"]
        gpuAlloc["GPU Allocation"]
        cpuAlloc["CPU Offloading"]
        diskAlloc["Disk Offloading"]
    end
    
    subgraph "Optional Components"
        retrieval["Wikipedia Retrieval"]
    end
    
    user["User"] --> shell
    shell --> commands
    shell --> chatModel
    shell -.-> retrieval
    
    chatModel --> stopCriteria
    chatModel --> tokenizer
    chatModel --> deviceMap
    
    deviceMap --> gpuAlloc
    deviceMap --> cpuAlloc
    deviceMap --> diskAlloc
    
    chatModel --> shell
    shell --> user
```

Sources: [inference/bot.py:109-192](), [inference/bot.py:47-106]()

## Natural Language to Code Entity Mapping

This diagram illustrates how user interactions map to specific code entities:

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        userPrompt["User Message"]
        modelResponse["Generated Response"]
        conversationContext["Conversation History"]
    end
    
    subgraph "Code Entity Space"
        shellCmd["OpenChatKitShell.do_say()"]
        convoObj["convo.Conversation"]
        inferenceFunc["ChatModel.do_inference()"]
        stopFunc["StopWordsCriteria.__call__()"]
    end
    
    userPrompt --> shellCmd
    shellCmd --> convoObj
    convoObj --"get_raw_prompt()"--> inferenceFunc
    inferenceFunc --> stopFunc
    stopFunc --"stream_callback"--> modelResponse
    inferenceFunc --"return value"--> convoObj
    convoObj --"get_last_turn()"--> modelResponse
    convoObj --> conversationContext
```

Sources: [inference/bot.py:142-161](), [inference/bot.py:87-106]()

## Key Components

### ChatModel

The `ChatModel` class handles model loading and inference operations.

```mermaid
classDiagram
    class ChatModel {
        +human_id: str
        +bot_id: str
        -_model: AutoModelForCausalLM
        -_tokenizer: AutoTokenizer
        +__init__(model_name, gpu_id, max_memory)
        +do_inference(prompt, max_new_tokens, do_sample, temperature, top_k, stream_callback)
    }
```

The ChatModel:
- Loads models using Hugging Face's transformers library
- Handles device allocation based on available resources
- Performs text generation with configurable parameters
- Supports streaming generation through callbacks

Sources: [inference/bot.py:47-106]()

### StopWordsCriteria

The `StopWordsCriteria` class controls text generation flow and streaming.

```mermaid
classDiagram
    class StopWordsCriteria {
        -_tokenizer: AutoTokenizer
        -_stop_words: list
        -_partial_result: str
        -_stream_buffer: str
        -_stream_callback: function
        +__init__(tokenizer, stop_words, stream_callback)
        +__call__(input_ids, scores, **kwargs): bool
    }
```

This class:
- Monitors generated tokens for stop words (like the human tag)
- Buffers tokens to prevent premature stopping
- Streams tokens to the UI when appropriate
- Handles graceful termination of generation

Sources: [inference/bot.py:18-44]()

### OpenChatKitShell

The `OpenChatKitShell` class provides the command-line interface for user interaction.

```mermaid
classDiagram
    class OpenChatKitShell {
        -_model: ChatModel
        -_convo: Conversation
        -_index: WikipediaIndex
        +__init__(gpu_id, model_name_or_path, max_tokens, sample, temperature, top_k, retrieval, max_memory, do_stream)
        +preloop()
        +precmd(line): str
        +do_say(arg)
        +do_raw_say(arg)
        +do_raw_prompt(arg)
        +do_reset(arg)
        +do_hyperparameters(arg)
        +do_quit(arg): bool
    }
```

The shell:
- Processes user commands and inputs
- Manages conversation state
- Interfaces with the retrieval system (when enabled)
- Handles model response presentation

Sources: [inference/bot.py:109-192]()

## Memory Management System

The inference system implements sophisticated memory management to handle large language models across different hardware configurations:

```mermaid
flowchart TD
    subgraph "Configuration Parameters"
        gpuId["--gpu-id"]
        gpuVram["--gpu-vram"]
        cpuRam["--cpu-ram"]
    end
    
    subgraph "Memory Management"
        config["max_memory Dictionary"]
        deviceMap["infer_auto_device_map()"]
    end
    
    subgraph "Model Loading Strategy"
        singleGpu["Single GPU Loading"]
        multiGpu["Multi-GPU Distribution"]
        cpuOffload["CPU Offloading"]
        diskOffload["Disk Offloading"]
    end
    
    gpuId & gpuVram & cpuRam --> config
    config --> deviceMap
    
    deviceMap --> |"max_memory is None"| singleGpu
    deviceMap --> |"Multiple GPUs in max_memory"| multiGpu
    deviceMap --> |"CPU in max_memory"| cpuOffload
    deviceMap --> |"Insufficient GPU+CPU memory"| diskOffload
```

The system supports four loading strategies:

| Strategy | Conditions | Implementation | Performance |
|----------|------------|----------------|------------|
| Single GPU | Entire model fits on one GPU | Direct loading to specified GPU | Fastest inference |
| Multi-GPU | Model distributed across multiple GPUs | Device map with GPU allocations | Fast inference |
| CPU Offloading | Model partially stored in CPU RAM | CPU entries in device map | Moderate speed |
| Disk Offloading | Model partially stored on disk | offload_folder parameter | Slowest inference |

Sources: [inference/bot.py:51-83](), [inference/README.md:15-72]()

## Command Interface

The inference system provides a command-line interface with several commands:

| Command | Description | Implementation |
|---------|-------------|----------------|
| `/say <text>` | Send a message to the model (default) | [inference/bot.py:142-161]() |
| `/raw_say <text>` | Send raw text without conversation history | [inference/bot.py:163-172]() |
| `/raw_prompt` | Display current raw prompt | [inference/bot.py:174-175]() |
| `/reset` | Reset the conversation history | [inference/bot.py:177-179]() |
| `/hyperparameters` | Display generation parameters | [inference/bot.py:181-188]() |
| `/quit` | Exit the shell | [inference/bot.py:190-191]() |

Any input without a leading `/` is automatically processed as a `/say` command.

Sources: [inference/bot.py:136-191]()

## Retrieval-Augmented Generation

When enabled with the `--retrieval` flag, the system enhances generation with relevant information from Wikipedia:

```mermaid
flowchart LR
    userInput["User Input"] --> search["_index.search()"]
    search --> results["Search Results"]
    results --> contextTurn["_convo.push_context_turn()"]
    userInput --> humanTurn["_convo.push_human_turn()"]
    contextTurn & humanTurn --> rawPrompt["_convo.get_raw_prompt()"]
    rawPrompt --> inference["_model.do_inference()"]
    inference --> modelResponse["Model Response"]
```

The retrieval process:
1. Searches the Wikipedia index for relevant information
2. Adds the top result as context to the conversation
3. Includes this context in the prompt sent to the model
4. Results in a response that can incorporate factual information

Sources: [inference/bot.py:142-146]()

## Configuration Options

The inference system supports various command-line parameters:

| Parameter | Description | Default | Reference |
|-----------|-------------|---------|-----------|
| `--gpu-id` | Primary GPU device ID | 0 | [inference/bot.py:198-203]() |
| `--model` | Model path or name | Pythia-Chat-Base-7B | [inference/bot.py:204-208]() |
| `--max-tokens` | Maximum tokens to generate | 128 | [inference/bot.py:209-214]() |
| `--sample` | Enable sampling | True | [inference/bot.py:215-219]() |
| `--no-stream` | Disable token streaming | False | [inference/bot.py:220-224]() |
| `--temperature` | Temperature for sampling | 0.6 | [inference/bot.py:225-230]() |
| `--top-k` | Top-k for sampling | 40 | [inference/bot.py:231-236]() |
| `--retrieval` | Enable retrieval augmentation | False | [inference/bot.py:237-242]() |
| `--gpu-vram` | GPU VRAM allocation | None | [inference/bot.py:243-251]() |
| `--cpu-ram` | CPU RAM allocation | None | [inference/bot.py:252-259]() |

Sources: [inference/bot.py:194-260](), [inference/README.md:4-14]()

## Hardware Requirements

For optimal performance, the inference system has specific hardware requirements:

| Configuration | Requirements |
|---------------|--------------|
| Recommended | 80GB+ VRAM total |
| Minimum | 48GB+ VRAM for fast responses |
| Consumer hardware | Supports GPU + CPU + disk offloading |

For large models like GPT-NeoXT-Chat-Base-20B (41GB+ VRAM required), the system provides options to run on less powerful hardware with reduced performance.

Sources: [inference/README.md:15-72]()

---

