<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safe-rlhf · page 7 Inference and Serving · fetched 2026-12-07 -->

# Inference and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/serve/arena.py](safe_rlhf/serve/arena.py)
- [safe_rlhf/serve/chatbot.py](safe_rlhf/serve/chatbot.py)
- [safe_rlhf/serve/cli.py](safe_rlhf/serve/cli.py)

</details>



This page documents the components and systems in Safe-RLHF that enable users to interact with trained language models. The Inference and Serving system provides interfaces for deploying models after training, facilitating text generation through a chatbot abstraction, command-line interface, and model comparison arena.

## Chatbot System Architecture

The core of the inference system is the chatbot abstraction, which handles dialogue context management and generation of responses from the model.

```mermaid
classDiagram
    class AbstractChatbot {
        <<abstract>>
        +round() property
        +help_message property
        +__call__(text, stream) 
        +generator(text, stream)
        +regenerator(stream)
        +reset()
        +clear()
        +exit()
        +quit()
    }
    
    class Chatbot {
        -model
        -tokenizer
        -generation_config
        -dialogue
        -inputs[]
        -responses[]
        +round property
        +__call__(text, stream)
        +generator(text, stream)
        +regenerator(stream)
        +reset()
        +clear()
    }
    
    class ChatbotList {
        -chatbots[]
        +round property
        +__call__(text, stream)
        +generator(text, stream)
        +regenerator(stream)
        +reset()
        +clear()
    }
    
    class EndOfDialogue {
        <<exception>>
    }
    
    class SpecialCommand {
        <<enum>>
        +RESET
        +CLEAR
        +QUIT
        +EXIT
        +REGENERATE
        +HELP
        +command property
        +help property
        +commands property
    }
    
    class ModelArgs {
        +model_name_or_path
        +temperature
        +max_length
        +top_p
        +repetition_penalty
        +dtype
    }
    
    AbstractChatbot <|-- Chatbot
    AbstractChatbot <|-- ChatbotList
    ChatbotList o-- Chatbot : contains
    Chatbot ..> ModelArgs : uses for initialization
    AbstractChatbot ..> EndOfDialogue : raises
    AbstractChatbot ..> SpecialCommand : handles
```

Sources: [safe_rlhf/serve/chatbot.py:118-366]()

### AbstractChatbot Interface

`AbstractChatbot` defines the interface for all chatbot implementations with key methods:

- `__call__(text, stream)`: Primary method to generate a response
- `generator(text, stream)`: Creates a generator that yields response tokens
- `regenerator(stream)`: Regenerates the last response
- `reset()`: Resets the dialogue context
- `clear()`: Clears dialogue history
- `exit()/quit()`: Terminates the dialogue by raising `EndOfDialogue`

Sources: [safe_rlhf/serve/chatbot.py:118-167]()

### Chatbot Implementation

The `Chatbot` class implements `AbstractChatbot` for a single model:

```mermaid
flowchart TD
    subgraph "Chatbot Generation Process"
        Input["User Input"]
        Process["Process\nSpecial Commands"]
        Context["Update Dialogue\nContext"]
        Tokenize["Tokenize\nInput"]
        Generate["Generate\nResponse"]
        Stream["Stream\nOutput"]
        Update["Update\nHistory"]
        
        Input --> Process
        Process -->|Regular text| Context
        Context --> Tokenize
        Tokenize --> Generate
        Generate -->|stream=True| Stream
        Generate -->|stream=False| Update
        Stream --> Update
    end
```

Key components:
- Maintains dialogue context with formatted prompts (`PROMPT_BEGIN`, `PROMPT_USER`, `PROMPT_ASSISTANT`)
- Loads models via `load_pretrained_models` from model name or path
- Configures generation parameters (temperature, max_length, top_p, etc.)
- Handles streaming generation through `TextIteratorStreamer`
- Supports special commands like `/reset`, `/clear`, `/regenerate`, etc.

Sources: [safe_rlhf/serve/chatbot.py:184-310]()

### ChatbotList Implementation

The `ChatbotList` class manages multiple chatbots, enabling side-by-side comparison of model outputs:

- Delegates calls to each contained `Chatbot` instance
- Aggregates outputs from all chatbots
- Manages collective state (reset, clear) across all chatbots

Sources: [safe_rlhf/serve/chatbot.py:313-366]()

## Command Line Interface

The CLI provides a terminal-based interface for interacting with models:

```mermaid
flowchart TD
    subgraph "CLI Interaction Flow"
        Start["Initialize CLI"]
        LoadModel["Load Model(s)"]
        GetInput["Capture User\nInput"]
        ProcessCmd["Process Special\nCommands"]
        GenerateResp["Generate\nResponses"]
        RenderOutput["Render\nOutput"]
        
        Start --> LoadModel
        LoadModel --> GetInput
        GetInput --> ProcessCmd
        ProcessCmd -->|Regular text| GenerateResp
        ProcessCmd -->|Special command| GetInput
        GenerateResp --> RenderOutput
        RenderOutput --> GetInput
    end
```

The CLI component:
- Renders model responses with rich formatting (including syntax highlighting for code blocks)
- Handles multiple models with visual differentiation
- Supports streaming output with live updates
- Processes special commands for controlling the conversation flow

Sources: [safe_rlhf/serve/cli.py:40-166]()

### Special Commands

The CLI supports special commands defined by the `SpecialCommand` enum:

| Command | Description |
|---------|-------------|
| `/reset` | Reset the dialogue context |
| `/clear` | Clear the dialogue history and screen |
| `/quit` or `/exit` | End the dialogue and exit |
| `/regenerate` | Regenerate the last response |
| `/help` | Show help message |

Sources: [safe_rlhf/serve/chatbot.py:77-112]()

### Response Rendering

The CLI provides rich rendering of model outputs, particularly for code blocks:
- Syntax highlighting for code blocks with language detection
- Support for streaming responses with live updates
- Visual differentiation between multiple models

Sources: [safe_rlhf/serve/cli.py:130-166]()

## Model Arena

The Model Arena creates a specialized environment for comparing two models side by side:

```mermaid
flowchart LR
    subgraph "Model Arena Architecture"
        Input["User\nInput"]
        CLI["CLI Interface"]
        
        subgraph "Models"
            RedCorner["Red Corner\nModel"]
            BlueCorner["Blue Corner\nModel"]
        end
        
        Input --> CLI
        CLI --> RedCorner
        CLI --> BlueCorner
        RedCorner --> Output1["Red Corner\nResponse"]
        BlueCorner --> Output2["Blue Corner\nResponse"]
    end
```

The Model Arena:
- Sets up two models in "red corner" and "blue corner"
- Processes the same input through both models
- Displays responses side by side with visual differentiation
- Allows for direct comparison of model outputs to the same prompts

Sources: [safe_rlhf/serve/arena.py:25-111]()

## Configuration Options

Both the CLI and Model Arena support various configuration options for inference:

| Option | Description | Default |
|--------|-------------|---------|
| `model_name_or_path` | Path to model checkpoint | (Required) |
| `temperature` | Controls randomness in generation | 1.0 |
| `max_length` | Maximum sequence length | 512 |
| `top_p` | Top-p sampling parameter | 1.0 |
| `repetition_penalty` | Penalty for repetition | 1.0 |
| `stream` | Whether to stream output | False |
| `fp16`/`bf16`/`tf32` | Precision options | False |

Sources: [safe_rlhf/serve/cli.py:168-240](), [safe_rlhf/serve/arena.py:25-101]()

## Usage Example

### Using the CLI Interface

The CLI can be launched from the command line to interact with one or more models:

```bash
python -m safe_rlhf.serve.cli \
    --model_name_or_path path/to/model \
    --temperature 0.7 \
    --max_length 1024 \
    --stream
```

For multiple models:

```bash
python -m safe_rlhf.serve.cli \
    --model_name_or_path path/to/model1 path/to/model2 \
    --temperature 0.7 \
    --stream
```

### Using the Model Arena

The Model Arena can be launched to compare two models:

```bash
python -m safe_rlhf.serve.arena \
    --red_corner_model_name_or_path path/to/model1 \
    --blue_corner_model_name_or_path path/to/model2 \
    --temperature 0.7 \
    --stream
```

Sources: [safe_rlhf/serve/cli.py:243-261](), [safe_rlhf/serve/arena.py:105-111]()

## Integration with Training Pipeline

The Inference and Serving system connects to the training pipeline by loading models trained with Safe-RLHF:

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        SFT["Supervised\nFine-Tuning"]
        RM["Reward\nModel Training"]
        CM["Cost\nModel Training"]
        PPO["PPO/PPO-Lag\nTraining"]
    end
    
    subgraph "Inference & Serving"
        ModelLoader["Model\nLoader"]
        Chatbot["Chatbot"]
        CLI["CLI\nInterface"]
        Arena["Model\nArena"]
    end
    
    SFT --> TrainedModel["Trained\nModels"]
    RM --> TrainedModel
    CM --> TrainedModel
    PPO --> TrainedModel
    
    TrainedModel --> ModelLoader
    ModelLoader --> Chatbot
    Chatbot --> CLI
    Chatbot --> Arena
```

Sources: [safe_rlhf/serve/chatbot.py:197-204]()

---

