<!-- source: DeepWiki mcp.deepwiki.com · repo OthersideAI/self-operating-computer · page 3 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [operate/main.py](operate/main.py)
- [operate/models/__init__.py](operate/models/__init__.py)
- [operate/models/apis.py](operate/models/apis.py)
- [operate/models/prompts.py](operate/models/prompts.py)
- [operate/models/weights/best.pt](operate/models/weights/best.pt)
- [operate/operate.py](operate/operate.py)
- [operate/utils/operating_system.py](operate/utils/operating_system.py)

</details>



This document provides a technical overview of the main components that constitute the Self-Operating Computer system. It covers the fundamental building blocks responsible for command-line interaction, AI model integration, computer control, and execution flow. For information about visual processing specifically, see [Visual Processing Components](#4), and for details on the high-level system architecture, refer to [System Architecture](#2).

## Core Component Architecture

```mermaid
graph TD
    CLI["CLI Interface (main_entry)"] --> MainFunction["Main Function (main)"]
    MainFunction --> ModelIntegration["Model Integration (get_next_action)"]
    MainFunction --> OperateFunction["Operation Execution (operate)"]
    
    ModelIntegration --> ConfigSystem["Configuration System (Config)"]
    ModelIntegration --> PromptSystem["Prompt System"]
    ModelIntegration --> ModelHandlers["Model Handlers"]
    
    OperateFunction --> OSInterface["OS Interface (OperatingSystem)"]
    
    OSInterface --> MouseControl["Mouse Control"]
    OSInterface --> KeyboardControl["Keyboard Control"]
    
    PromptSystem --> StandardPrompt["Standard Prompt"]
    PromptSystem --> OCRPrompt["OCR-Enhanced Prompt"]
    PromptSystem --> SOMPrompt["Set-of-Mark Prompt"]
    
    ModelHandlers --> OpenAIHandlers["OpenAI Handlers"]
    ModelHandlers --> ThirdPartyHandlers["Third-Party Handlers"]
    ModelHandlers --> LocalHandlers["Local Handlers"]
```

Sources: [operate/main.py:1-56](), [operate/operate.py:33-187](), [operate/models/apis.py:34-102]()

## CLI Interface

The CLI interface serves as the entry point for users to interact with the Self-Operating Computer. It handles command-line arguments and initializes the main execution loop.

```mermaid
classDiagram
    class main_entry {
        +argparse.ArgumentParser() parser
        +parser.add_argument() model
        +parser.add_argument() voice
        +parser.add_argument() verbose
        +parser.add_argument() prompt
        +parser.parse_args()
        +main() calling
    }
```

The CLI is implemented in the `main_entry` function in `operate/main.py`. It processes the following arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `-m, --model` | Specifies which AI model to use | `gpt-4-with-ocr` |
| `--voice` | Enables voice input mode | `False` |
| `--verbose` | Enables verbose logging | `False` |
| `--prompt` | Allows direct input of the objective | `None` |

After parsing the arguments, `main_entry` calls the `main` function with the parsed parameters.

Sources: [operate/main.py:9-52]()

## Main Execution Flow

The main execution flow is controlled by the `main` function, which acts as the central coordinator of the Self-Operating Computer.

```mermaid
flowchart TD
    Start["main()"] --> ConfigValidate["config.validation()"]
    ConfigValidate --> GetObjective{"Get objective"}
    GetObjective -->|"Terminal prompt provided"| UseTerminalPrompt["Use terminal_prompt"]
    GetObjective -->|"Voice mode enabled"| CaptureVoice["Capture voice input"]
    GetObjective -->|"User input needed"| PromptUser["Prompt user for objective"]
    
    UseTerminalPrompt & CaptureVoice & PromptUser --> CreateSystemPrompt["Create system prompt from objective"]
    CreateSystemPrompt --> InitializeMessages["Initialize message history"]
    
    InitializeMessages --> MainLoop["Enter main loop"]
    
    subgraph "Main Loop"
        GetAction["get_next_action()"] --> ExecuteOperation["operate()"]
        ExecuteOperation --> CheckDone{"Operation complete?"}
        CheckDone -->|"No"| GetAction
        CheckDone -->|"Yes"| Exit["Exit loop"]
    end
    
    MainLoop --> End["End"]
```

The main execution flow involves:

1. Validating the model selection and API keys through the `config.validation()` method
2. Obtaining the user's objective (from terminal prompt, voice input, or direct user entry)
3. Creating a system prompt based on the objective and selected model
4. Initializing the message history with the system prompt
5. Entering the main loop that iteratively:
   - Gets the next action from the selected AI model
   - Executes the operation
   - Checks if the objective is complete

Sources: [operate/operate.py:33-131]()

## Model Integration System

The model integration system routes requests to different AI model providers based on the selected model. It's centered around the `get_next_action` function.

```mermaid
graph TD
    GetNextAction["get_next_action()"] --> ModelSelector{"Model selector"}
    
    ModelSelector -->|"gpt-4"| GPT4o["call_gpt_4o()"]
    ModelSelector -->|"gpt-4-with-ocr"| GPT4OCR["call_gpt_4o_with_ocr()"]
    ModelSelector -->|"o1-with-ocr"| O1OCR["call_o1_with_ocr()"]
    ModelSelector -->|"gpt-4-with-som"| GPT4SOM["call_gpt_4o_labeled()"]
    ModelSelector -->|"gemini-pro-vision"| Gemini["call_gemini_pro_vision()"]
    ModelSelector -->|"claude-3"| Claude3["call_claude_3_with_ocr()"]
    ModelSelector -->|"qwen-vl"| Qwen["call_qwen_vl_with_ocr()"]
    ModelSelector -->|"llava"| Llava["call_ollama_llava()"]
    
    GPT4o & GPT4OCR & O1OCR & GPT4SOM --> OpenAI["OpenAI API Client"]
    Gemini --> Google["Google AI Client"]
    Claude3 --> Anthropic["Anthropic Client"]
    Qwen --> QwenAPI["Qwen Client"]
    Llava --> Ollama["Ollama Local Client"]
```

Each model handler follows a similar pattern:

1. Capture a screenshot of the current screen state
2. Format the appropriate prompt for the model
3. Process the screenshot (with OCR or YOLO if needed)
4. Send the prompt and processed screenshot to the AI API
5. Parse and normalize the JSON response
6. Append the response to the message history
7. Return the operation instructions

The system also includes fallback mechanisms when a model fails to process the request correctly.

Sources: [operate/models/apis.py:34-102](), [operate/models/apis.py:311-422](), [operate/models/apis.py:759-953]()

## Prompt System

The prompt system provides structured templates that guide AI models in interpreting screenshots and deciding on appropriate actions.

```mermaid
graph TD
    GetSystemPrompt["get_system_prompt()"] --> ModelCheck{"Check model type"}
    
    ModelCheck -->|"gpt-4-with-som"| LabeledPrompt["SYSTEM_PROMPT_LABELED"]
    ModelCheck -->|"OCR models"| OCRPrompt["SYSTEM_PROMPT_OCR"]
    ModelCheck -->|"other models"| StandardPrompt["SYSTEM_PROMPT_STANDARD"]
    
    LabeledPrompt & OCRPrompt & StandardPrompt --> FormatPrompt["Format prompt with:
    - Operating system info
    - Command keys
    - User objective"]
    
    FormatPrompt --> ReturnPrompt["Return formatted prompt"]
```

The prompt system defines three main types of prompts:

1. **Standard Prompt** (`SYSTEM_PROMPT_STANDARD`): Basic instructions for models without special processing
2. **OCR-Enhanced Prompt** (`SYSTEM_PROMPT_OCR`): Instructions for models using OCR to identify text elements
3. **Set-of-Mark Prompt** (`SYSTEM_PROMPT_LABELED`): Instructions for models using YOLO object detection with labeled elements

Each prompt template includes:
- Instructions on how to operate a computer
- Available operations (click, write, press, done)
- JSON format requirements for responses
- Example operations for common tasks
- Platform-specific command keys

The prompt system is crucial as it defines the protocol by which AI models understand how to operate a computer through vision.

Sources: [operate/models/prompts.py:11-128](), [operate/models/prompts.py:210-257]()

## Operation Execution

The operation execution component interprets model outputs and executes the corresponding computer operations through the `operate` function.

```mermaid
flowchart TD
    OperateFunction["operate()"] --> ParseOperations["Parse operations array"]
    ParseOperations --> OperationLoop["For each operation"]
    
    OperationLoop --> OperationType{"Operation type?"}
    
    OperationType -->|"press"| PressKeys["operating_system.press(keys)"]
    OperationType -->|"write"| WriteContent["operating_system.write(content)"]
    OperationType -->|"click"| MouseClick["operating_system.mouse(click_detail)"]
    OperationType -->|"done"| CompletionMsg["Display completion message
    Return True"]
    
    PressKeys & WriteContent & MouseClick --> DisplayFeedback["Display operation feedback"]
    DisplayFeedback --> ReturnStatus["Return False to continue loop"]
```

The operation execution process:

1. Receives an array of operations from the AI model
2. For each operation, determines the type (click, write, press, or done)
3. Executes the operation using the OperatingSystem interface
4. Provides user feedback about the executed operation
5. Returns `True` when an operation is "done" to exit the main loop, otherwise `False` to continue

Sources: [operate/operate.py:134-187]()

## Operating System Interface

The OperatingSystem class provides cross-platform methods for controlling the computer through mouse and keyboard actions.

```mermaid
classDiagram
    class OperatingSystem {
        +write(content): void
        +press(keys): void
        +mouse(click_detail): void
        -click_at_percentage(x_percentage, y_percentage, duration, circle_radius, circle_duration): void
    }
```

The OperatingSystem class has three main public methods:

1. **write(content)**: Types text into the current focused element, handling special characters
2. **press(keys)**: Presses keyboard combinations for hotkeys and shortcuts
3. **mouse(click_detail)**: Moves the mouse and clicks at specified coordinates (as percentages of screen size)

The `click_at_percentage` private method converts percentage-based coordinates to pixel coordinates and creates a visual circular animation before clicking, making it easier to follow the system's actions.

Sources: [operate/utils/operating_system.py:9-63]()

## Configuration System

The Config class manages API keys, model settings, and runtime configuration.

```mermaid
classDiagram
    class Config {
        +verbose: bool
        +validation(model, voice_mode): void
        +initialize_openai(): client
        +initialize_anthropic(): client
        +initialize_google(): client
        +initialize_qwen(): client
        +initialize_ollama(): client
    }
```

The Config class is responsible for:

1. Loading and validating API keys for different model providers
2. Initializing API clients for each supported model
3. Managing runtime configuration (e.g., verbose mode)
4. Validating model selection and dependencies

The Config class is implemented as a singleton to ensure consistent configuration across the application.

Sources: References in [operate/models/apis.py:13-31](), [operate/models/prompts.py:1-5](), [operate/operate.py:28-29]()

## Complete Execution Flow

The following sequence diagram illustrates how all components interact during a typical Self-Operating Computer session:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "main_entry()"
    participant Main as "main()"
    participant ModelIntegration as "get_next_action()"
    participant ModelHandler as "Model Handler"
    participant OS as "OperatingSystem"
    
    User->>CLI: operate command with arguments
    CLI->>Main: Pass parsed arguments
    
    Main->>Main: Get objective (terminal/voice/input)
    Main->>Main: Set up system prompt
    
    loop Until objective complete
        Main->>ModelIntegration: get_next_action(model, messages, objective)
        ModelIntegration->>ModelHandler: Call appropriate handler
        ModelHandler->>ModelHandler: Capture screenshot
        ModelHandler->>ModelHandler: Process screenshot (OCR/YOLO if needed)
        ModelHandler->>ModelHandler: Send to API
        ModelHandler->>ModelIntegration: Return operation instructions
        ModelIntegration->>Main: Return operations
        
        Main->>OS: operate(operations)
        OS->>OS: Execute each operation
        OS->>Main: Return completion status
    end
    
    Main->>User: Display completion message
```

This flow shows the iterative process of:
1. Capturing the current screen state
2. Sending it to an AI model for analysis
3. Receiving operation instructions
4. Executing those operations
5. Repeating until the objective is complete

Sources: [operate/main.py:9-52](), [operate/operate.py:33-187](), [operate/models/apis.py:34-102]()

## Summary

The core components of the Self-Operating Computer form a modular system that enables AI models to perceive and operate a computer:

1. **CLI Interface** provides user interaction and command-line options
2. **Main Execution Flow** coordinates the overall process
3. **Model Integration System** handles communication with various AI models
4. **Prompt System** structures instructions for the AI models
5. **Operation Execution** translates AI decisions into actions
6. **Operating System Interface** provides abstracted computer control
7. **Configuration System** manages settings and API connections

These components are designed with modularity in mind, allowing different AI models to be used, different prompt strategies to be implemented, and cross-platform operation to be maintained.

---

