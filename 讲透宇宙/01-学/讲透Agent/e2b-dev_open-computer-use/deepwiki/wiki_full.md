# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/architecture-light.png](assets/architecture-light.png)
- [assets/architecture.png](assets/architecture.png)
- [main.py](main.py)

</details>



This document provides a comprehensive introduction to the Open Computer Use system, an open-source project that enables a secure cloud Linux computer controlled by large language models (LLMs). This overview explains the fundamental architecture, components, and operational flow of the system. For installation instructions, please see [Installation and Setup](#1.2).

## Purpose and Scope

Open Computer Use creates a bridge between natural language instructions and computer operation by allowing LLMs to interact with a full Linux environment through standard human interfaces. The system enables AI models to:

1. Observe and interpret the computer screen through screenshots
2. Control the computer using keyboard, mouse, and shell commands
3. Perform complex tasks based on natural language instructions

The system is built on the E2B Desktop Sandbox to ensure secure execution, with multiple LLM providers integrated to handle different aspects of computer operation.

Sources: [README.md:1-14]()

## System Architecture Overview

The Open Computer Use system consists of several interconnected components that work together to enable AI operation of a Linux computer.

```mermaid
graph TD
    User["User"] <--> Main["main.py"]
    Main --> SandboxAgent["SandboxAgent"]
    Main --> Sandbox["E2B Sandbox"]
    Main --> Browser["Browser/VNC Client"]
    
    SandboxAgent --> Sandbox
    Sandbox --> Stream["VNC Streaming"]
    Stream --> Browser
    
    SandboxAgent --> VisionModel["Vision Model"]
    SandboxAgent --> ActionModel["Action Model"]
    SandboxAgent --> GroundingModel["Grounding Model"]
    
    VisionModel --> LLMProviders["LLM Providers"]
    ActionModel --> LLMProviders
    GroundingModel --> LLMProviders
    
    Config["config.py"] --> VisionModel
    Config --> ActionModel
    Config --> GroundingModel
```

Sources: [README.md:16-21](), [main.py:1-13]()

## Core Components

### Main Controller

The main controller (`main.py`) serves as the entry point for the system and orchestrates all other components:

1. Initializes the E2B sandbox environment
2. Configures and starts the VNC streaming service
3. Launches the browser interface for viewing the sandbox
4. Creates and manages the SandboxAgent
5. Handles user input and agent execution cycles

The controller also ensures proper shutdown of all components when the system is terminated.

Sources: [main.py:20-90]()

### Sandbox Environment

The E2B Desktop Sandbox provides a secure, isolated Linux environment:

1. Creates a virtualized Ubuntu Linux instance
2. Exposes interfaces for keyboard and mouse control
3. Enables command execution in the shell
4. Provides screen access via VNC streaming

The sandbox remains isolated from the host system for security while being fully controllable by the SandboxAgent.

Sources: [README.md:9-14]()

### Sandbox Agent

The SandboxAgent is the core intelligent component responsible for:

1. Interpreting user instructions
2. Analyzing the screen state through the vision model
3. Planning actions based on current state and user goals
4. Executing actions in the sandbox using specialized tools

```mermaid
graph TD
    SandboxAgent["SandboxAgent"] --> Tools["Tools"]
    SandboxAgent --> Models["Models"]
    SandboxAgent --> MemorySystem["Message History"]
    
    Tools --> Click["click()"]
    Tools --> DoubleClick["double_click()"]
    Tools --> RightClick["right_click()"]
    Tools --> TypeText["type_text()"]
    Tools --> RunCommand["run_command()"]
    Tools --> SendKey["send_key()"]
    Tools --> Screenshot["screenshot()"]
    Tools --> Stop["stop()"]
    
    Models --> GroundingModel["grounding_model"]
    Models --> VisionModel["vision_model"]
    Models --> ActionModel["action_model"]
    
    GroundingModel --> LocateUI["Locate UI Elements"]
    VisionModel --> AnalyzeScreen["Analyze Screen"]
    ActionModel --> DetermineActions["Determine Actions"]
```

For more detailed information about the SandboxAgent's capabilities and workflow, see [Sandbox Agent](#2).

Sources: [README.md:10-11]()

### LLM Provider System

The system integrates with multiple LLM providers through a flexible abstraction layer. Each functional aspect of the agent can use a different model optimized for that specific task:

```mermaid
graph TD
    subgraph "Provider Base Classes"
        LLMProvider["LLMProvider"]
        OpenAIBase["OpenAIBaseProvider"]
        AnthropicBase["AnthropicBaseProvider"]
        MistralBase["MistralBaseProvider"]
    end
    
    subgraph "Provider Implementations"
        OpenAI["OpenAIProvider"]
        Anthropic["AnthropicProvider"]
        Mistral["MistralProvider"]
        Groq["GroqProvider"]
        Llama["LlamaProvider"]
        OpenRouter["OpenRouterProvider"]
        Fireworks["FireworksProvider"]
        Moonshot["MoonshotProvider"]
        GoogleGemini["GeminiProvider"]
        DeepSeek["DeepSeekProvider"]
        OSAtlas["OSAtlasProvider"]
        ShowUI["ShowUIProvider"]
    end
    
    Config["config.py"] --> |"configures"| Providers["providers.py"]
    Providers --> LLMProvider
    
    LLMProvider --> OpenAIBase
    LLMProvider --> AnthropicBase
    LLMProvider --> MistralBase
    
    OpenAIBase --> OpenAI
    OpenAIBase --> Groq
    OpenAIBase --> Llama
    OpenAIBase --> OpenRouter
    OpenAIBase --> Fireworks
    OpenAIBase --> Moonshot
    OpenAIBase --> GoogleGemini
    OpenAIBase --> DeepSeek
    
    AnthropicBase --> Anthropic
    MistralBase --> Mistral
    
    LLMProvider --> OSAtlas
    LLMProvider --> ShowUI
```

The system currently supports 10+ LLM providers including OpenAI, Anthropic, Mistral, Groq, and specialized models like OS-Atlas and ShowUI. For detailed information on LLM integration, see [LLM Integration](#4).

Sources: [README.md:23-53]()

## System Execution Flow

The following sequence diagram illustrates the typical execution flow of the Open Computer Use system:

```mermaid
sequenceDiagram
    participant User
    participant Main as "main.py"
    participant Sandbox as "Sandbox"
    participant Browser as "VNC Client"
    participant Agent as "SandboxAgent"
    participant Vision as "vision_model"
    participant Action as "action_model"
    participant Grounding as "grounding_model"
    
    User->>Main: Run with instruction
    Main->>Sandbox: Initialize
    Main->>Sandbox: Start VNC server
    Main->>Browser: Connect to VNC
    Main->>Agent: Initialize with sandbox
    
    loop Until completion or interruption
        Main->>Agent: run(instruction)
        Agent->>Sandbox: screenshot()
        Sandbox-->>Agent: Current screen
        Agent->>Vision: Analyze screenshot
        Vision-->>Agent: Screen analysis
        Agent->>Action: Plan next action
        Action-->>Agent: Tool call
        
        alt Tool needs UI element
            Agent->>Grounding: Locate element
            Grounding-->>Agent: Element position
            Agent->>Sandbox: Execute action
        else Command execution
            Agent->>Sandbox: run_command
            Sandbox-->>Agent: Command output
        end
        
        Agent->>Agent: Update message history
    end
    
    Main->>Browser: Close
    Main->>Sandbox: Kill
```

The workflow begins when a user provides an instruction. The main controller initializes all components and starts the agent's execution cycle. The agent then operates in a loop, capturing screenshots, analyzing them with the vision model, planning actions with the action model, and executing those actions in the sandbox. This cycle continues until the task is complete or the user interrupts the process.

Sources: [main.py:45-62]()

## Component Interaction Table

The following table summarizes the key interactions between major components:

| Component | Interacts With | Purpose |
|-----------|----------------|---------|
| main.py | SandboxAgent | Sends user instructions and manages execution |
| main.py | Sandbox | Initializes and terminates the sandbox environment |
| main.py | Browser | Creates VNC client for viewing sandbox |
| SandboxAgent | Sandbox | Captures screenshots and executes actions |
| SandboxAgent | Vision Model | Analyzes screenshots to understand screen state |
| SandboxAgent | Action Model | Determines which actions to take based on current state and goals |
| SandboxAgent | Grounding Model | Locates UI elements on the screen for precise interaction |
| Sandbox | VNC Stream | Streams sandbox display to the client |
| Browser | VNC Stream | Receives and displays the sandbox stream to the user |

Sources: [main.py:20-90]()

## System Features

The Open Computer Use system provides several key features:

1. **Secure Sandbox**: Uses E2B Desktop Sandbox for isolated execution
2. **Multiple Input Methods**: Operates via keyboard, mouse, and shell commands
3. **Flexible LLM Support**: Works with 10+ LLM providers that can be easily swapped
4. **Live Streaming**: Displays the sandbox environment in real-time
5. **Interactive Control**: Allows users to pause and provide additional instructions
6. **OS Flexibility**: Currently uses Ubuntu but designed to work with other operating systems

For information on extending the system with new capabilities or integrating additional LLM providers, see [Extending the System](#5.2).

Sources: [README.md:7-14]()

## Environment Setup

To use the Open Computer Use system, you'll need:

1. Python 3.10 or later
2. An E2B API key
3. API key(s) for your chosen LLM provider(s)
4. Dependencies: poetry, ffmpeg

The system is configured through environment variables and the `config.py` file, which specifies which LLM providers to use for different functions. See [Configuration](#1.3) for detailed configuration options.

Sources: [README.md:57-109]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/architecture-light.png](assets/architecture-light.png)
- [assets/architecture.png](assets/architecture.png)
- [main.py](main.py)
- [os_computer_use/sandbox_agent.py](os_computer_use/sandbox_agent.py)

</details>



This document provides a comprehensive overview of the Open Computer Use system architecture, detailing the key components, their interactions, and how they work together to create a secure cloud Linux computer controlled by open-source LLMs. For installation and setup information, see [Installation and Setup](#1.2), and for configuration details, see [Configuration](#1.3).

## System Overview

Open Computer Use is designed with a modular architecture that connects large language models (LLMs) to a secure sandbox environment. This architecture enables an AI agent to perceive, understand, and interact with a Linux computer through visual analysis and tool-based actions.

```mermaid
graph TD
    User(["User"]) --> Main["main.py"]
    Main --> SandboxAgent["SandboxAgent"]
    Main --> Sandbox["E2B Sandbox"]
    Main --> Browser["Browser/VNC Client"]
    
    SandboxAgent --> Sandbox
    Sandbox --> Stream["Streaming Service"]
    Stream --> Browser
    
    SandboxAgent --> VisionModel["vision_model"]
    SandboxAgent --> ActionModel["action_model"]
    SandboxAgent --> GroundingModel["grounding_model"]
    
    VisionModel --> LLMProviders["LLM Providers"]
    ActionModel --> LLMProviders
    GroundingModel --> LLMProviders
    
    Config["config.py"] --> VisionModel
    Config --> ActionModel
    Config --> GroundingModel
```

**Diagram: High-level System Architecture**

Sources: [README.md:17-21](), [main.py:1-5](), [os_computer_use/sandbox_agent.py:1-4]()

## Core Components

### Main Script (main.py)

The `main.py` script serves as the entry point and orchestrator of the system. It:
1. Initializes the E2B sandbox environment
2. Starts the VNC server for visual interaction
3. Creates the browser-based client for viewing the sandbox
4. Initializes the SandboxAgent with the sandbox instance
5. Manages the command loop for user instructions

Sources: [main.py:20-90]()

### SandboxAgent

The `SandboxAgent` class is the central component that implements the AI's ability to:
- Maintain message history (agent memory)
- Take and analyze screenshots
- Execute tools like clicking, typing, and running commands
- Coordinate between different LLM models
- Process user instructions and execute them in the sandbox

```mermaid
graph TD
    SandboxAgent["SandboxAgent"] --> Tools["Tools"]
    SandboxAgent --> Models["Models"]
    SandboxAgent --> Memory["messages (Agent Memory)"]
    
    Tools --> Click["click()"]
    Tools --> DoubleClick["double_click()"]
    Tools --> RightClick["right_click()"]
    Tools --> TypeText["type_text()"]
    Tools --> RunCommand["run_command()"]
    Tools --> SendKey["send_key()"]
    Tools --> Screenshot["screenshot()"]
    Tools --> Stop["stop()"]
    
    Models --> GroundingModel["grounding_model"]
    Models --> VisionModel["vision_model"]
    Models --> ActionModel["action_model"]
    
    GroundingModel --> LocateUI["Locate UI Elements"]
    VisionModel --> AnalyzeScreen["Analyze Screen"]
    ActionModel --> DetermineActions["Determine Actions"]
```

**Diagram: SandboxAgent Components and Tools**

Sources: [os_computer_use/sandbox_agent.py:15-20](), [os_computer_use/sandbox_agent.py:23-215]()

### E2B Sandbox

The E2B Sandbox provides a secure, isolated Linux environment where the agent can execute actions. It provides:
- Screenshot capturing
- Mouse movement and clicking
- Keyboard input
- Command execution
- VNC streaming

Sources: [README.md:9](), [os_computer_use/sandbox_agent.py:28]()

### Models

The system uses three specialized LLM models:

1. **Vision Model** (`vision_model`): Analyzes screenshots to understand what's on the screen
2. **Action Model** (`action_model`): Determines what actions to take based on the vision model's analysis and user instruction
3. **Grounding Model** (`grounding_model`): Locates UI elements on the screen for actions like clicking

These models are configured in `config.py` and can be swapped with different providers.

Sources: [os_computer_use/sandbox_agent.py:1](), [os_computer_use/sandbox_agent.py:153-169](), [os_computer_use/sandbox_agent.py:181-196](), [os_computer_use/sandbox_agent.py:121-122]()

## Execution Flow

The following sequence diagram illustrates how the components interact during execution:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "main.py"
    participant Sandbox as "Sandbox"
    participant Browser as "VNC Client"
    participant Agent as "SandboxAgent"
    participant Vision as "vision_model"
    participant Action as "action_model"
    participant Grounding as "grounding_model"
    
    User->>Main: Run with instruction
    Main->>Sandbox: Initialize
    Main->>Sandbox: Start VNC server
    Main->>Browser: Connect to VNC
    Main->>Agent: Initialize with sandbox
    
    loop Until completion
        Main->>Agent: run(instruction)
        Agent->>Sandbox: screenshot()
        Sandbox-->>Agent: Current screen
        Agent->>Vision: Analyze screenshot
        Vision-->>Agent: Screen analysis
        Agent->>Action: Plan next action
        Action-->>Agent: Tool call
        
        alt Tool needs UI element
            Agent->>Grounding: Locate element
            Grounding-->>Agent: Element position
            Agent->>Sandbox: Execute action
        else Command execution
            Agent->>Sandbox: run_command
            Sandbox-->>Agent: Command output
        end
        
        Agent->>Agent: Update message history
    end
    
    Main->>Browser: Close
    Main->>Sandbox: Kill
```

**Diagram: System Execution Flow**

Sources: [main.py:20-90](), [os_computer_use/sandbox_agent.py:171-215]()

### Detailed Flow Process

1. User provides an instruction through `main.py`
2. The SandboxAgent adds the instruction to its message history
3. The agent takes a screenshot of the current sandbox state
4. The vision_model analyzes the screenshot and provides an understanding of what's on screen
5. The action_model determines what action to take next
6. If the action requires UI interaction, the grounding_model locates the UI element
7. The agent executes the action in the sandbox
8. The process repeats until the task is complete or the user interrupts

The code implementation path for this flow is:

```mermaid
graph TD
    Start["main.py::start()"] --> AgentRun["agent.run(instruction)"]
    AgentRun --> AddMessage["messages.append(instruction)"]
    AgentRun --> While["while should_continue"]
    
    While --> Screenshot["screenshot()"]
    Screenshot --> VisionCall["vision_model.call()"]
    VisionCall --> ActionCall["action_model.call()"]
    ActionCall --> ToolCalls["tool_calls"]
    
    ToolCalls --> ProcessTool["process each tool_call"]
    ProcessTool --> FunctionCall["call_function(name, parameters)"]
    
    FunctionCall --> ClickTool["click(query)"]
    FunctionCall --> TypeTool["type_text(text)"]
    FunctionCall --> CommandTool["run_command(command)"]
    FunctionCall --> StopTool["stop()"]
    
    ClickTool --> Grounding["grounding_model.call()"]
    ClickTool --> MouseAction["sandbox.move_mouse + left_click"]
    
    TypeTool --> KeyboardAction["sandbox.write(text)"]
    CommandTool --> SandboxCommand["sandbox.commands.run(command)"]
    
    StopTool --> EndLoop["should_continue = False"]
```

**Diagram: Code Execution Flow**

Sources: [os_computer_use/sandbox_agent.py:171-215](), [main.py:45-61]()

## LLM Provider Architecture

The system is designed to be modular in its use of LLM providers, allowing different models to be used for different functions.

```mermaid
graph TD
    LLMProvider["LLMProvider (Base Class)"] --> OpenAIBase["OpenAIBaseProvider"]
    LLMProvider --> AnthropicBase["AnthropicBaseProvider"]
    LLMProvider --> MistralBase["MistralBaseProvider"]
    
    OpenAIBase --> OpenAI["OpenAIProvider"]
    OpenAIBase --> Groq["GroqProvider"]
    OpenAIBase --> Llama["LlamaProvider"]
    OpenAIBase --> OpenRouter["OpenRouterProvider"]
    OpenAIBase --> Fireworks["FireworksProvider"]
    OpenAIBase --> Moonshot["MoonshotProvider"]
    OpenAIBase --> Gemini["GeminiProvider"]
    OpenAIBase --> DeepSeek["DeepSeekProvider"]
    
    AnthropicBase --> Anthropic["AnthropicProvider"]
    MistralBase --> Mistral["MistralProvider"]
    
    LLMProvider --> OSAtlas["OSAtlasProvider"]
    LLMProvider --> ShowUI["ShowUIProvider"]
    
    ConfigFile["config.py"] --> VisionProvider["vision_model = providers.GroqProvider('llama3.2')"]
    ConfigFile --> ActionProvider["action_model = providers.GroqProvider('llama3.3')"]
    ConfigFile --> GroundingProvider["grounding_model = providers.OSAtlasProvider()"]
```

**Diagram: LLM Provider Architecture**

Sources: [README.md:25-52]()

### Provider Configuration

The LLM providers are configured in `config.py`, which sets the specific model to use for each function:

```
grounding_model = providers.OSAtlasProvider()
vision_model = providers.GroqProvider("llama3.2")
action_model = providers.GroqProvider("llama3.3")
```

This design allows for easy swapping of models as needed, enabling flexibility in choosing the best model for each specific task.

Sources: [README.md:25-31]()

## File Organization and Dependencies

The codebase is organized into several key files, each with specific responsibilities:

```mermaid
graph TD
    Main["main.py"] --> SandboxAgentFile["sandbox_agent.py"]
    Main --> StreamingFile["streaming.py"]
    Main --> BrowserFile["browser.py"]
    
    SandboxAgentFile --> ConfigFile["config.py"]
    SandboxAgentFile --> LLMProviderFile["llm_provider.py"]
    SandboxAgentFile --> GroundingFile["grounding.py"]
    
    ConfigFile --> ProvidersFile["providers.py"]
    ProvidersFile --> LLMProviderFile
    ProvidersFile --> OSAtlasProviderFile["osatlas_provider.py"]
    
    SandboxAgentFile --> E2B["e2b-desktop (External)"]
    LLMProviderFile --> OpenAIAPI["openai API (External)"]
    LLMProviderFile --> AnthropicAPI["anthropic API (External)"]
    LLMProviderFile --> OtherLLMs["Other LLM APIs (External)"]
```

**Diagram: File Organization and Dependencies**

Sources: [main.py:1-5](), [os_computer_use/sandbox_agent.py:1-4](), [README.md:25-31]()

### Key External Dependencies

| Dependency | Purpose |
|------------|---------|
| e2b-desktop | Provides the secure sandbox environment |
| openai | API client for OpenAI models |
| anthropic | API client for Anthropic models |
| gradio-client | Client for HuggingFace Spaces (OS-Atlas, ShowUI) |
| pywebview | Browser-based interface for viewing the sandbox |
| pillow | Image processing for screenshots |
| ffmpeg | Used for streaming the sandbox display |

Sources: [README.md:9-10](), [README.md:47-51]()

## Summary

The Open Computer Use system uses a modular architecture that connects LLMs to a secure sandbox environment. The main components—`main.py`, `SandboxAgent`, E2B Sandbox, and the Browser/VNC Client—work together to enable an AI agent to perceive, understand, and interact with a Linux computer. The system's execution flow involves taking screenshots, analyzing them with the vision model, planning actions with the action model, and executing those actions in the sandbox, with the grounding model helping locate UI elements when needed.

The system's modular LLM provider architecture allows for easy swapping of models, enabling flexibility in choosing the best model for each specific task. This architecture makes the system adaptable to new LLMs as they become available.

For more detailed information about specific components, see the related wiki pages:
- [Sandbox Agent](#2) for details on the agent implementation
- [Streaming and Display](#3) for information on how the system displays the sandbox
- [LLM Integration](#4) for details on how different LLMs are integrated

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/architecture-light.png](assets/architecture-light.png)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides technical instructions for installing and configuring the Open Computer Use system. It covers prerequisites, installation steps, environment configuration, and system startup procedures.

For information about configuring LLM providers and model selection after installation, see [Configuration](#1.3).

## Prerequisites

Before installing the Open Computer Use system, ensure you have the following components:

| Requirement | Description |
|-------------|-------------|
| Python 3.10+ | The minimum Python version required |
| git | For cloning the repository |
| E2B API key | Get from [E2B dashboard](https://e2b.dev/dashboard?tab=keys) |
| LLM Provider API key | At least one provider API key |

The installation process will also require:
- Poetry (package manager)
- ffmpeg (for streaming the sandbox display)

```mermaid
graph TD
    A["Prerequisites"] --> B["Python 3.10+"]
    A --> C["git"]
    A --> D["E2B API key"]
    A --> E["LLM Provider API key(s)"]
    A --> F["Poetry"]
    A --> G["ffmpeg"]
```

Sources: [README.md:57-62]()

## Installation Steps

### 1. Install Core Dependencies

Install Poetry and ffmpeg, which are required for package management and display streaming:

```bash
brew install poetry ffmpeg
```

For non-macOS systems, install these tools through your system's package manager.

Sources: [README.md:64-69]()

### 2. Clone the Repository

Clone the Open Computer Use repository and navigate to the project directory:

```bash
git clone https://github.com/e2b-dev/open-computer-use/
cd open-computer-use
```

Sources: [README.md:71-77]()

### 3. Install Python Dependencies

Use Poetry to install all required Python dependencies:

```bash
poetry install
```

This command creates a virtual environment and installs all dependencies defined in `pyproject.toml`.

```mermaid
flowchart TD
    A["poetry install"] --> B["Creates Virtual Environment"]
    A --> C["Installs Dependencies"]
    
    C --> D["e2b-desktop"]
    C --> E["openai"]
    C --> F["anthropic"]
    C --> G["pywebview"]
    C --> H["gradio-client"]
    
    subgraph "Key Dependencies"
    D -- "provides" --> D1["Desktop Sandbox"]
    E -- "connects to" --> E1["OpenAI API"]
    F -- "connects to" --> F1["Anthropic API"]
    G -- "implements" --> G1["Browser Interface"]
    H -- "accesses" --> H1["HuggingFace Spaces"]
    end
```

Sources: [README.md:113-117](), [pyproject.toml:8-19]()

## Environment Configuration

The system requires various API keys to function properly. Create a `.env` file in the project root directory with your API keys.

### Required Environment Variables

| Variable | Purpose |
|----------|---------|
| `E2B_API_KEY` | Required for accessing the E2B Desktop Sandbox |

### Provider-specific Environment Variables

You only need to add API keys for the LLM providers you plan to use. The providers are configured in [os_computer_use/config.py]():

| Variable | Provider |
|----------|----------|
| `FIREWORKS_API_KEY` | Fireworks |
| `OPENROUTER_API_KEY` | OpenRouter |
| `LLAMA_API_KEY` | Llama API |
| `GROQ_API_KEY` | Groq |
| `GEMINI_API_KEY` | Google Gemini |
| `OPENAI_API_KEY` | OpenAI |
| `ANTHROPIC_API_KEY` | Anthropic |
| `MOONSHOT_API_KEY` | Moonshot |
| `HF_TOKEN` | Hugging Face (for OS-Atlas/ShowUI) |

Example `.env` file:

```
E2B_API_KEY=your-e2b-api-key
OPENAI_API_KEY=your-openai-api-key
HF_TOKEN=your-huggingface-token
```

```mermaid
graph TD
    A[".env File"] --> B["E2B_API_KEY"]
    A --> C["LLM Provider Keys"]
    
    C --> D["OPENAI_API_KEY"]
    C --> E["ANTHROPIC_API_KEY"]
    C --> F["GROQ_API_KEY"]
    C --> G["HF_TOKEN"]
    C --> H["Other Provider Keys"]
    
    I["main.py"] -- "loads" --> A
    
    J["config.py"] -- "defines models" --> K["Model Selection"]
    K --> L["grounding_model = providers.OSAtlasProvider()"]
    K --> M["vision_model = providers.GroqProvider()"]
    K --> N["action_model = providers.GroqProvider()"]
    
    O["providers.py"] -- "implements" --> P["LLM Provider Classes"]
    P --> Q["OpenAIProvider"]
    P --> R["AnthropicProvider"]
    P --> S["GroqProvider"]
    P --> T["OSAtlasProvider"]
```

Sources: [README.md:80-109](), [.gitignore:8-9](), [README.md:25-31]()

## Starting the System

After completing the installation and configuration steps, you can start the Open Computer Use system using Poetry.

### Basic Usage

To start the system and be prompted for instructions:

```bash
poetry run start
```

### Starting with a Specific Prompt

To start the system with a predefined prompt:

```bash
poetry run start --prompt "use the web browser to get the current weather in sf"
```

After starting, a display stream should be visible within a few seconds, showing the sandbox environment.

```mermaid
sequenceDiagram
    participant User
    participant MainPy as "main.py"
    participant SandboxAgent as "SandboxAgent"
    participant E2BSandbox as "E2B Desktop Sandbox"
    participant VNCClient as "Browser/VNC Client"
    
    User->>MainPy: "poetry run start"
    MainPy->>MainPy: "Load environment variables"
    MainPy->>E2BSandbox: "Initialize sandbox"
    MainPy->>E2BSandbox: "Start VNC server"
    MainPy->>VNCClient: "Connect to VNC"
    VNCClient-->>User: "Display sandbox stream"
    MainPy->>SandboxAgent: "Initialize with sandbox"
    
    alt Starting with prompt
        MainPy->>SandboxAgent: "run(instruction)"
    else Starting without prompt
        MainPy->>User: "Prompt for instruction"
        User->>MainPy: "Enter instruction"
        MainPy->>SandboxAgent: "run(instruction)"
    end
    
    SandboxAgent->>E2BSandbox: "Execute actions"
    E2BSandbox-->>VNCClient: "Update display"
    VNCClient-->>User: "Show results"
```

Sources: [README.md:111-123](), [pyproject.toml:21-22]()

## System Architecture Relationship

The installation process establishes the components needed for the Open Computer Use system to function. The diagram below illustrates how the installed components relate to the overall system architecture:

```mermaid
graph TD
    User["User"] --> MainPy["main.py"]
    MainPy --> SandboxAgent["SandboxAgent"]
    MainPy --> E2BSandbox["E2B Sandbox"]
    MainPy --> Browser["Browser/VNC Client"]
    
    SandboxAgent --> VisionModel["vision_model"]
    SandboxAgent --> ActionModel["action_model"]
    SandboxAgent --> GroundingModel["grounding_model"]
    
    VisionModel --> LLMProviders["LLM Providers"]
    ActionModel --> LLMProviders
    GroundingModel --> LLMProviders
    
    E2BSandbox --> Stream["Streaming Service"]
    Stream --> Browser
    
    EnvFile[".env file"] --> MainPy
    EnvFile --> LLMProviders
    EnvFile --> E2BSandbox
    
    subgraph "Installation Components"
        EnvFile
        Poetry["poetry install"]
        FFMPEG["ffmpeg"]
    end
    
    Poetry --> SandboxAgent
    Poetry --> LLMProviders
    FFMPEG --> Stream
```

Sources: [README.md:16-21](), [pyproject.toml:8-19]()

## Troubleshooting

### Missing Dependencies

If you encounter errors related to missing dependencies:

1. Verify Poetry is installed correctly
2. Run `poetry update` to update all dependencies
3. Check if your Python version meets the requirements (3.10+)

### API Key Issues

If the system fails to connect to E2B or LLM providers:

1. Verify your `.env` file is in the project root directory
2. Ensure all required API keys are correct and not expired
3. Check that you've added the API key for the LLM provider configured in `config.py`

### Display Stream Issues

If the display stream doesn't appear:

1. Ensure ffmpeg is installed correctly
2. Check that the E2B API key is valid
3. Verify your internet connection is stable

Sources: [README.md:124-132]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/architecture-light.png](assets/architecture-light.png)
- [os_computer_use/config.py](os_computer_use/config.py)
- [os_computer_use/providers.py](os_computer_use/providers.py)

</details>



## Purpose and Scope

This document explains how to configure the Open Computer Use system, which involves setting up API keys for external services and selecting which LLM providers and models to use for different agent functions. This configuration determines how the SandboxAgent interacts with the E2B Sandbox environment through various specialized models.

For information about installing the system and its dependencies, see [Installation and Setup](#1.2).

## Environment Variable Configuration

API keys are loaded from a `.env` file that you must create in the project root directory. These keys authorize access to the E2B sandbox and various LLM providers.

### Required Environment Variables

| Variable | Purpose | Required |
|----------|---------|----------|
| E2B_API_KEY | API key for the E2B sandbox | Always required |
| HF_TOKEN | Hugging Face token | Required for OSAtlasProvider and ShowUIProvider |
| FIREWORKS_API_KEY | For FireworksProvider | Only if used in config.py |
| OPENROUTER_API_KEY | For OpenRouterProvider | Only if used in config.py |
| LLAMA_API_KEY | For LlamaProvider | Only if used in config.py |
| GROQ_API_KEY | For GroqProvider | Only if used in config.py |
| GEMINI_API_KEY | For GeminiProvider | Only if used in config.py |
| OPENAI_API_KEY | For OpenAIProvider | Only if used in config.py |
| ANTHROPIC_API_KEY | For AnthropicProvider | Only if used in config.py |
| MOONSHOT_API_KEY | For MoonshotProvider | Only if used in config.py |
| MISTRAL_API_KEY | For MistralProvider | Only if used in config.py |
| DEEPSEEK_API_KEY | For DeepSeekProvider | Only if used in config.py |

Example `.env` file:

```
# Required for the sandbox environment
E2B_API_KEY=your-e2b-api-key

# Only add API keys for providers you're using in config.py
GROQ_API_KEY=your-groq-key
OPENROUTER_API_KEY=your-openrouter-key

# Required for Hugging Face Spaces (OSAtlas/ShowUI)
HF_TOKEN=your-huggingface-token
```

Sources: [README.md:80-109]()

## LLM Model Configuration

The core of the configuration system is the `config.py` file, which defines three key model instances:

1. **grounding_model**: Used to locate UI elements on the screen
2. **vision_model**: Used to analyze screenshots and understand visual content
3. **action_model**: Used to determine what actions to take

### Configuration File Structure

The `config.py` file allows you to select different providers for each model type:

```python
grounding_model = providers.OSAtlasProvider()
vision_model = providers.OpenRouterProvider("qwen-2.5-vl")
action_model = providers.GroqProvider("llama-3.3")
```

To modify the configuration, simply edit this file to use different providers or models. The file contains commented examples of alternative configurations to help you get started.

Sources: [os_computer_use/config.py:1-21](), [README.md:23-31]()

## Environment Variables and Configuration Flow

The following diagram illustrates how environment variables and configuration settings flow through the system:

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvFile[".env File"] -->|provides API keys to| ProviderClasses["Provider Classes"]
        ConfigFile["config.py"] -->|instantiates| GroundingModel["grounding_model"]
        ConfigFile -->|instantiates| VisionModel["vision_model"]
        ConfigFile -->|instantiates| ActionModel["action_model"]
    end
    
    subgraph "System Components"
        SandboxAgent["SandboxAgent"] -->|uses| GroundingModel
        SandboxAgent -->|uses| VisionModel
        SandboxAgent -->|uses| ActionModel
    end
    
    GroundingModel -->|instance of| ProviderClass1["Provider Class"]
    VisionModel -->|instance of| ProviderClass2["Provider Class"]
    ActionModel -->|instance of| ProviderClass3["Provider Class"]
    
    ProviderClass1 -->|calls| ExternalAPI1["External LLM API"]
    ProviderClass2 -->|calls| ExternalAPI2["External LLM API"]
    ProviderClass3 -->|calls| ExternalAPI3["External LLM API"]
```

Sources: [os_computer_use/config.py:1-21](), [README.md:16-20]()

## Provider System

The system supports multiple LLM providers defined in `providers.py`. These providers inherit from base classes that handle the specific API formats required by different LLM services.

### Provider Class Hierarchy

```mermaid
graph TD
    subgraph "Provider Base Classes"
        LLMProvider["LLMProvider"] -->|extends| OpenAIBase["OpenAIBaseProvider"]
        LLMProvider -->|extends| AnthropicBase["AnthropicBaseProvider"]
        LLMProvider -->|extends| MistralBase["MistralBaseProvider"]
    end
    
    subgraph "Provider Implementations"
        OpenAIBase -->|extends| Llama["LlamaProvider"]
        OpenAIBase -->|extends| OpenRouter["OpenRouterProvider"]
        OpenAIBase -->|extends| Fireworks["FireworksProvider"]
        OpenAIBase -->|extends| DeepSeek["DeepSeekProvider"]
        OpenAIBase -->|extends| OpenAI["OpenAIProvider"]
        OpenAIBase -->|extends| Gemini["GeminiProvider"]
        OpenAIBase -->|extends| Groq["GroqProvider"]
        OpenAIBase -->|extends| Moonshot["MoonshotProvider"]
        
        AnthropicBase -->|extends| Anthropic["AnthropicProvider"]
        MistralBase -->|extends| Mistral["MistralProvider"]
        
        LLMProvider -->|extends| OSAtlas["OSAtlasProvider"]
        LLMProvider -->|extends| ShowUI["ShowUIProvider"]
    end
    
    ConfigFile["config.py"] -->|selects| Provider["Provider Classes"]
```

Sources: [os_computer_use/providers.py:1-89]()

### Available Providers

The system supports the following LLM providers:

| Provider Class | Base API Type | Models Support | Environment Variable |
|----------------|---------------|----------------|---------------------|
| `LlamaProvider` | OpenAI-compatible | Vision + Action | `LLAMA_API_KEY` |
| `OpenRouterProvider` | OpenAI-compatible | Vision + Action | `OPENROUTER_API_KEY` |
| `FireworksProvider` | OpenAI-compatible | Vision + Action | `FIREWORKS_API_KEY` |
| `DeepSeekProvider` | OpenAI-compatible | Action only | `DEEPSEEK_API_KEY` |
| `OpenAIProvider` | OpenAI-compatible | Vision + Action | `OPENAI_API_KEY` |
| `GeminiProvider` | OpenAI-compatible | Vision + Action | `GEMINI_API_KEY` |
| `AnthropicProvider` | Anthropic API | Vision + Action | `ANTHROPIC_API_KEY` |
| `GroqProvider` | OpenAI-compatible | Vision + Action | `GROQ_API_KEY` |
| `MistralProvider` | Mistral API | Vision (Pixtral) + Action (Mistral) | `MISTRAL_API_KEY` |
| `MoonshotProvider` | OpenAI-compatible | Vision + Action | `MOONSHOT_API_KEY` |
| `OSAtlasProvider` | HuggingFace Spaces | Grounding | `HF_TOKEN` |
| `ShowUIProvider` | HuggingFace Spaces | Grounding | `HF_TOKEN` |

Sources: [os_computer_use/providers.py:1-89](), [README.md:33-53]()

### Model Aliases

Many providers define aliases to simplify model selection:

| Provider | Alias | Full Model Name |
|----------|-------|----------------|
| `LlamaProvider` | `"llama-3.2"` | `"llama-3.2-90b-vision"` |
| `LlamaProvider` | `"llama-3.3"` | `"llama-3.3-70b"` |
| `OpenRouterProvider` | `"llama-3.2"` | `"meta-llama/llama-3.2-90b-vision-instruct"` |
| `OpenRouterProvider` | `"qwen-2.5-vl"` | `"qwen/qwen2.5-vl-72b-instruct:free"` |
| `FireworksProvider` | `"llama-3.2"` | `"accounts/fireworks/models/llama-v3p2-90b-vision-instruct"` |
| `FireworksProvider` | `"llama-3.3"` | `"accounts/fireworks/models/llama-v3p3-70b-instruct"` |
| `GroqProvider` | `"llama-3.2"` | `"llama-3.2-90b-vision-preview"` |
| `GroqProvider` | `"llama-3.3"` | `"llama-3.3-70b-versatile"` |
| `AnthropicProvider` | `"claude-3.5-sonnet"` | `"claude-3-5-sonnet-20241022"` |
| `MistralProvider` | `"mistral"` | `"mistral-large-latest"` |
| `MistralProvider` | `"pixtral"` | `"pixtral-large-latest"` |
| `MoonshotProvider` | `"moonshot-v1-vision"` | `"moonshot-v1-128k-vision-preview"` |

These aliases make it easier to specify models without remembering the exact model identifier.

Sources: [os_computer_use/providers.py:20-89]()

## Configuration Flow Sequence

The following sequence diagram illustrates how configuration settings flow through the system during execution:

```mermaid
sequenceDiagram
    participant User
    participant EnvFile as ".env File"
    participant ConfigFile as "config.py"
    participant ProviderSystem as "Provider Classes"
    participant SandboxAgent as "SandboxAgent"
    participant ExternalAPIs as "LLM APIs"
    
    User->>EnvFile: Set API keys
    User->>ConfigFile: Select providers/models
    SandboxAgent->>ConfigFile: Import configuration
    ConfigFile->>ProviderSystem: Create provider instances
    ProviderSystem->>EnvFile: Load API keys via dotenv
    SandboxAgent->>ProviderSystem: Use provider instances
    ProviderSystem->>ExternalAPIs: Make API calls
    ExternalAPIs->>ProviderSystem: Return LLM responses
    ProviderSystem->>SandboxAgent: Provide LLM results
```

Sources: [os_computer_use/config.py:1-21](), [os_computer_use/providers.py:1-12]()

## Configuration Examples

Here are some example configurations you can use by modifying `config.py`:

### Example 1: Using OpenAI for Vision and Action

```python
grounding_model = providers.OSAtlasProvider()  # Specialized grounding model
vision_model = providers.OpenAIProvider("gpt-4o")
action_model = providers.OpenAIProvider("gpt-4o")
```

### Example 2: Using Different Providers for Vision and Action

```python
grounding_model = providers.OSAtlasProvider()
vision_model = providers.MistralProvider("pixtral")
action_model = providers.AnthropicProvider("claude-3.5-sonnet")
```

### Example 3: Using Llama 3 via Different Providers

```python
grounding_model = providers.ShowUIProvider()
vision_model = providers.FireworksProvider("llama-3.2")
action_model = providers.GroqProvider("llama-3.3")
```

These examples demonstrate how to mix and match different providers and models based on your requirements or preferences.

Sources: [os_computer_use/config.py:5-21](), [README.md:25-31]()

---

# Page: Sandbox Agent

# Sandbox Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os_computer_use/grounding.py](os_computer_use/grounding.py)
- [os_computer_use/sandbox_agent.py](os_computer_use/sandbox_agent.py)

</details>



The Sandbox Agent is the core component of the open-computer-use system responsible for interacting with the sandbox environment. It provides a structured interface for Large Language Models (LLMs) to control a Linux virtual machine by issuing commands, interacting with UI elements, and analyzing screen content. This page details the architecture, tools, and workflow of the SandboxAgent.

For information about the specific tools available to the agent, see [Agent Tools](#2.1). For details on how the agent makes decisions, see [Agent Workflow](#2.2).

## Overview

The SandboxAgent serves as the bridge between LLM-based decision making and the actual execution of actions within the sandbox environment. It orchestrates:

1. Screenshot capture and analysis
2. UI element location and interaction
3. Command execution
4. Action selection and planning
5. Memory management through message history

```mermaid
graph TD
    subgraph "SandboxAgent Components"
        SA["SandboxAgent"]
        MH["Message History"]
        TS["Tool System"]
        SS["Screenshot Function"]
    end
    
    subgraph "Models"
        VM["vision_model"]
        AM["action_model"] 
        GM["grounding_model"]
    end
    
    subgraph "Sandbox Environment"
        SB["E2B Sandbox"]
        UI["UI Elements"]
        Shell["Command Shell"]
    end
    
    SA --> MH
    SA --> TS
    SA --> SS
    
    SS --> SB
    
    SA --> VM
    SA --> AM
    SA --> GM
    
    VM --> |"Analyzes Screenshots"| SS
    AM --> |"Plans Actions"| TS
    GM --> |"Locates UI Elements"| UI
    
    TS --> |"Executes Actions"| SB
    SB --> |"Produces Output"| SS
```

Sources: [os_computer_use/sandbox_agent.py:23-216]()

## Core Architecture

The SandboxAgent's architecture consists of several key components that work together to enable interaction with the sandbox environment:

```mermaid
classDiagram
    class SandboxAgent {
        -messages: list
        -sandbox: Sandbox
        -latest_screenshot: str
        -image_counter: int
        -tmp_dir: str
        +__init__(sandbox, output_dir, save_logs)
        +call_function(name, arguments)
        +save_image(image, prefix)
        +screenshot()
        +run_command(command)
        +run_background_command(command)
        +send_key(name)
        +type_text(text)
        +click_element(query, click_command, action_name)
        +click(query)
        +double_click(query)
        +right_click(query)
        +append_screenshot()
        +run(instruction)
    }
```

The SandboxAgent maintains:
- A message history array that serves as the agent's memory
- References to the sandbox instance for executing actions
- A screenshot management system for visual understanding

Sources: [os_computer_use/sandbox_agent.py:23-36]()

## Tool System

The SandboxAgent provides a set of tools for interacting with the sandbox environment. These tools are defined using a decorator pattern and include detailed descriptions and parameter specifications.

### Available Tools

| Tool | Description | Parameters |
|------|-------------|------------|
| `click` | Click on a specified UI element | `query`: Item or UI element to click |
| `double_click` | Double click on a specified UI element | `query`: Item or UI element to double click |
| `right_click` | Right click on a specified UI element | `query`: Item or UI element to right click |
| `type_text` | Type specified text | `text`: Text to type |
| `run_command` | Run a shell command synchronously | `command`: Shell command to run |
| `run_background_command` | Run a shell command asynchronously | `command`: Shell command to run |
| `send_key` | Send keyboard keys | `name`: Key or combination (e.g., 'Return', 'Ctrl-C') |
| `stop` | Indicate task completion | None |

```mermaid
graph LR
    subgraph "Tool System"
        TS["tool decorator"]
        TDB["Tools Dictionary"]
    end
    
    subgraph "UI Interaction Tools"
        CL["click()"]
        DC["double_click()"]
        RC["right_click()"]
        TT["type_text()"]
        SK["send_key()"]
    end
    
    subgraph "Command Tools"
        RC2["run_command()"]
        RBC["run_background_command()"]
    end
    
    subgraph "Control Tools"
        STP["stop()"]
    end
    
    TS --> |"Registers"| TDB
    TDB --> CL
    TDB --> DC
    TDB --> RC
    TDB --> TT
    TDB --> SK
    TDB --> RC2
    TDB --> RBC
    TDB --> STP
    
    CL --> |"Uses"| CE["click_element()"]
    DC --> |"Uses"| CE
    RC --> |"Uses"| CE
    
    CE --> |"Uses"| GM["grounding_model"]
```

Sources: [os_computer_use/sandbox_agent.py:15-20](), [os_computer_use/sandbox_agent.py:80-150]()

## Agent Workflow

The SandboxAgent follows a structured workflow when executing instructions:

```mermaid
sequenceDiagram
    participant U as User
    participant SA as SandboxAgent
    participant VM as vision_model
    participant AM as action_model
    participant GM as grounding_model
    participant SB as Sandbox
    
    U->>SA: run(instruction)
    SA->>SA: Add instruction to messages
    
    loop Until completion
        SA->>SB: Set timeout(60)
        SA->>SB: screenshot()
        SA->>VM: Analyze screenshot
        SA->>SA: Add analysis to messages
        SA->>AM: Determine next action
        
        alt Tool requires UI interaction
            SA->>GM: Locate UI element
            SA->>SA: Save element location image
            SA->>SB: Execute interaction
        else Command execution
            SA->>SB: Execute command
        else Task complete
            SA->>SA: Stop loop
        end
        
        SA->>SA: Add result to messages
    end
```

The workflow consists of:

1. Adding the user instruction to the message history
2. Taking a screenshot of the current state
3. Analyzing the screenshot using the vision model
4. Determining the next action using the action model
5. Executing the action (which may involve the grounding model for UI interaction)
6. Adding the result to the message history
7. Repeating until the task is complete (when the "stop" tool is called)

Sources: [os_computer_use/sandbox_agent.py:171-215]()

## Model Integration

The SandboxAgent integrates with three specialized models:

1. **Vision Model**: Analyzes screenshots to understand the current state of the screen and determine progress toward the objective.

2. **Action Model**: Determines what actions to take next based on the current state and objective. It produces tool calls that the agent executes.

3. **Grounding Model**: Locates UI elements on the screen for click operations, providing precise coordinates for mouse interactions.

```mermaid
graph TD
    subgraph "SandboxAgent"
        AP["append_screenshot()"]
        RUN["run()"]
        CE["click_element()"]
    end
    
    subgraph "Models"
        VM["vision_model"]
        AM["action_model"]
        GM["grounding_model"]
    end
    
    subgraph "Image Processing"
        DBD["draw_big_dot()"]
    end
    
    AP --> |"Calls"| VM
    VM --> |"Returns analysis"| AP
    
    RUN --> |"Calls"| AM
    AM --> |"Returns tool calls"| RUN
    
    CE --> |"Calls"| GM
    GM --> |"Returns coordinates"| CE
    
    CE --> |"Uses"| DBD
    DBD --> |"Highlights element"| CE
```

Sources: [os_computer_use/sandbox_agent.py:152-169](), [os_computer_use/sandbox_agent.py:171-215](), [os_computer_use/sandbox_agent.py:118-129](), [os_computer_use/grounding.py:5-10]()

## Key Methods

### Screenshot Management

The SandboxAgent maintains a system for capturing, storing, and processing screenshots:

```python
def screenshot(self):
    file = self.sandbox.screenshot()
    filename = self.save_image(file, "screenshot")
    logger.log(f"screenshot {filename}", "gray")
    self.latest_screenshot = filename
    with open(filename, "rb") as image_file:
        return image_file.read()
```

This method:
1. Captures a screenshot from the sandbox
2. Saves it to a temporary file
3. Updates the latest_screenshot reference
4. Returns the raw image data

Sources: [os_computer_use/sandbox_agent.py:72-78]()

### UI Interaction

When interacting with UI elements, the SandboxAgent uses a common pattern:

```python
def click_element(self, query, click_command, action_name="click"):
    """Base method for all click operations"""
    self.screenshot()
    position = grounding_model.call(query, self.latest_screenshot)
    dot_image = draw_big_dot(Image.open(self.latest_screenshot), position)
    filepath = self.save_image(dot_image, "location")
    logger.log(f"{action_name} {filepath})", "gray")

    x, y = position
    self.sandbox.move_mouse(x, y)
    click_command()
    return f"The mouse has {action_name}ed."
```

This method:
1. Takes a screenshot
2. Uses the grounding model to locate the UI element based on a text query
3. Creates a visual marker showing where the click will occur
4. Moves the mouse to the specified coordinates
5. Executes the appropriate click command (left click, right click, double click)

Sources: [os_computer_use/sandbox_agent.py:118-129]()

### Execution Loop

The main execution loop in the `run` method orchestrates the entire agent workflow:

```python
def run(self, instruction):
    self.messages.append(Message(f"OBJECTIVE: {instruction}"))
    logger.log(f"USER: {instruction}", print=False)

    should_continue = True
    while should_continue:
        # Stop the sandbox from timing out
        self.sandbox.set_timeout(60)

        content, tool_calls = action_model.call([...])

        if content:
            self.messages.append(Message(logger.log(f"THOUGHT: {content}", "blue")))

        should_continue = False
        for tool_call in tool_calls:
            name, parameters = tool_call.get("name"), tool_call.get("parameters")
            should_continue = name != "stop"
            if not should_continue:
                break
            # Print the tool-call in an easily readable format
            logger.log(f"ACTION: {name} {str(parameters)}", "red")
            # Write the tool-call to the message history
            self.messages.append(Message(json.dumps(tool_call)))
            result = self.call_function(name, parameters)

            self.messages.append(
                Message(logger.log(f"OBSERVATION: {result}", "yellow"))
            )
```

This loop:
1. Adds the user instruction to the message history
2. Continuously determines and executes actions until the task is complete
3. Updates the message history with actions and observations
4. Handles tool calls from the action model

Sources: [os_computer_use/sandbox_agent.py:171-215]()

## Integration with the System

The SandboxAgent is initialized by `main.py` with a sandbox instance and is the primary interface for executing user instructions within the sandbox environment.

```mermaid
graph TD
    subgraph "Main System"
        MP["main.py"]
        CFG["config.py"]
    end
    
    subgraph "SandboxAgent"
        SA["SandboxAgent"]
        TOOLS["Tool System"]
    end
    
    subgraph "Models"
        VM["vision_model"]
        AM["action_model"]
        GM["grounding_model"]
    end
    
    subgraph "Sandbox"
        SB["E2B Sandbox"]
        SCR["Screenshot"]
        CMD["Commands"]
        MOUSE["Mouse Actions"]
        KBD["Keyboard Actions"]
    end
    
    MP --> |"Initializes"| SA
    MP --> |"Initializes"| SB
    SA --> |"References"| SB
    
    CFG --> |"Configures"| VM
    CFG --> |"Configures"| AM
    CFG --> |"Configures"| GM
    
    SA --> |"Uses"| VM
    SA --> |"Uses"| AM
    SA --> |"Uses"| GM
    
    TOOLS --> |"Executes"| SCR
    TOOLS --> |"Executes"| CMD
    TOOLS --> |"Executes"| MOUSE
    TOOLS --> |"Executes"| KBD
    
    SA --> |"Contains"| TOOLS
```

Sources: [os_computer_use/sandbox_agent.py:25-41]()

## Summary

The SandboxAgent is the central orchestrator that enables LLMs to interact with a Linux sandbox environment. It provides a structured interface for:

1. Visual perception of the screen through screenshots
2. UI element interaction through the grounding model
3. Command execution in the terminal
4. Decision making using vision and action models
5. Task execution through a tool-based architecture

The agent follows a consistent workflow of analyzing the current state, determining actions, executing them, and observing the results until the task is complete.

---

# Page: Agent Tools

# Agent Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os_computer_use/grounding.py](os_computer_use/grounding.py)
- [os_computer_use/sandbox_agent.py](os_computer_use/sandbox_agent.py)

</details>



This page documents the tools available to the SandboxAgent for interacting with the sandbox environment. These tools enable the agent to click on UI elements, type text, execute commands, capture screenshots, and indicate task completion.

For information about how the agent uses these tools in its decision-making process, see [Agent Workflow](#2.2).

## Tool Architecture

In the open-computer-use system, tools are defined as methods on the `SandboxAgent` class and registered in a central `tools` dictionary. Each tool includes metadata such as a description and parameters.

### Tool Registration and Execution Architecture

```mermaid
graph TD
    ToolDecorator["@tool decorator"]
    ToolsDict["tools dictionary"]
    MethodImpl["Method implementation"]
    CallFunction["call_function method"]
    
    ToolDecorator --> |"Registers"| ToolsDict
    MethodImpl --> |"Decorated by"| ToolDecorator
    SandboxAgent["SandboxAgent class"] --> |"Contains"| MethodImpl
    ActionModel["action_model"] --> |"Determines"| ToolsDict
    SandboxAgent --> |"Contains"| CallFunction
    CallFunction --> |"Executes"| MethodImpl
```

Sources: [os_computer_use/sandbox_agent.py:15-20](), [os_computer_use/sandbox_agent.py:54-59](), [os_computer_use/sandbox_agent.py:42-52]()

## Available Tools

The SandboxAgent provides the following tools for interacting with the sandbox:

### UI Interaction Tools

Tools for interacting with visual elements on the screen:

| Tool | Description | Parameters | Implementation |
|------|-------------|------------|---------------|
| `click` | Click on a UI element | `query`: Element to click | [os_computer_use/sandbox_agent.py:131-136]() |
| `double_click` | Double-click on a UI element | `query`: Element to double click | [os_computer_use/sandbox_agent.py:138-143]() |
| `right_click` | Right-click on a UI element | `query`: Element to right click | [os_computer_use/sandbox_agent.py:145-150]() |

Sources: [os_computer_use/sandbox_agent.py:131-150]()

### Input Tools

Tools for typing and keyboard interaction:

| Tool | Description | Parameters | Implementation |
|------|-------------|------------|---------------|
| `type_text` | Type specified text | `text`: Text to type | [os_computer_use/sandbox_agent.py:110-116]() |
| `send_key` | Send key or key combination | `name`: Key name (e.g., 'Return', 'Ctl-C') | [os_computer_use/sandbox_agent.py:102-108]() |

Sources: [os_computer_use/sandbox_agent.py:102-116]()

### Command Execution Tools

Tools for running shell commands:

| Tool | Description | Parameters | Implementation |
|------|-------------|------------|---------------|
| `run_command` | Execute a command synchronously | `command`: Shell command | [os_computer_use/sandbox_agent.py:80-92]() |
| `run_background_command` | Execute a command asynchronously | `command`: Shell command | [os_computer_use/sandbox_agent.py:94-100]() |

Sources: [os_computer_use/sandbox_agent.py:80-100]()

### Task Management

Tool for indicating task completion:

| Tool | Description | Parameters | Implementation |
|------|-------------|------------|---------------|
| `stop` | Signal task completion | None | [os_computer_use/sandbox_agent.py:15-20]() |

Sources: [os_computer_use/sandbox_agent.py:15-20]()

## Tool Implementation Details

### Tool Decorator Pattern

The following diagram shows how tools are registered using the decorator pattern:

```mermaid
graph TD
    ToolFunction["Tool function (e.g. click)"]
    ToolDecorator["@tool decorator"]
    ToolsDict["tools dictionary"]
    
    ToolDecorator --> |"Adds metadata"| ToolsDict
    ToolFunction --> |"Decorated by"| ToolDecorator
```

Sources: [os_computer_use/sandbox_agent.py:54-59]()

### UI Interaction Flow

This sequence diagram illustrates how UI interaction tools work:

```mermaid
sequenceDiagram
    participant Agent as SandboxAgent
    participant Sandbox as Sandbox
    participant Grounding as grounding_model
    participant Image as PIL.Image

    Agent->>Sandbox: screenshot()
    Sandbox->>Agent: Return screenshot
    Agent->>Grounding: call(query, screenshot)
    Grounding->>Agent: Return position (x,y)
    Agent->>Image: draw_big_dot(screenshot, position)
    Image->>Agent: Return marked image
    Agent->>Sandbox: move_mouse(x, y)
    Agent->>Sandbox: left_click()/right_click()/double_click()
```

Sources: [os_computer_use/sandbox_agent.py:118-129](), [os_computer_use/grounding.py:5-10]()

### Command Execution Flow

This sequence diagram shows how command execution tools work:

```mermaid
sequenceDiagram
    participant Agent as SandboxAgent
    participant Sandbox as Sandbox.commands
    
    Agent->>Sandbox: run(command, timeout=5) or run(command, background=True)
    alt Synchronous command
        Sandbox->>Agent: Return stdout/stderr
    else Background command
        Sandbox->>Agent: Command started confirmation
    end
```

Sources: [os_computer_use/sandbox_agent.py:80-100]()

## Agent Execution Cycle

This diagram shows the complete execution cycle when the agent runs a task:

```mermaid
sequenceDiagram
    participant User as User
    participant Agent as SandboxAgent
    participant ActionModel as action_model
    participant VisionModel as vision_model
    participant GroundingModel as grounding_model
    participant Sandbox as Sandbox
    
    User->>Agent: run(instruction)
    loop Until stop tool called
        Agent->>Sandbox: screenshot()
        Sandbox->>Agent: Return screenshot
        Agent->>VisionModel: append_screenshot()
        VisionModel->>Agent: Screen analysis
        Agent->>ActionModel: Determine next action
        ActionModel->>Agent: Tool call (name, parameters)
        
        alt Tool != stop
            Agent->>Agent: call_function(name, parameters)
            
            alt UI Interaction
                Agent->>GroundingModel: Locate element
                GroundingModel->>Agent: Element position
                Agent->>Sandbox: Execute interaction
            else Command or Input
                Agent->>Sandbox: Execute command/input
                Sandbox->>Agent: Return result
            end
            
            Agent->>Agent: Update message history
        else Tool == stop
            Agent->>User: Return control
        end
    end
```

Sources: [os_computer_use/sandbox_agent.py:171-215]()

## Integration with Models

This diagram illustrates how tools integrate with specialized models:

```mermaid
graph TD
    SandboxAgent["SandboxAgent"]
    VisionModel["vision_model"]
    ActionModel["action_model"]
    GroundingModel["grounding_model"]
    Tools["Tools"]
    
    SandboxAgent --> |"Uses"| Tools
    SandboxAgent --> |"Gets analysis from"| VisionModel
    SandboxAgent --> |"Gets tool calls from"| ActionModel
    Tools --> |"UI elements located by"| GroundingModel
    
    VisionModel --> |"Analyzes"| Screenshot["screenshot()"]
    ActionModel --> |"Determines"| ToolCall["Tool call (name, parameters)"]
    GroundingModel --> |"Locates"| UIElement["UI element position"]
```

Sources: [os_computer_use/sandbox_agent.py:1](), [os_computer_use/sandbox_agent.py:152-169](), [os_computer_use/sandbox_agent.py:118-129]()

### Implementation Notes

- The `click_element` method serves as a base method for all click operations [os_computer_use/sandbox_agent.py:118-129]()
- Text typing is configurable with `TYPING_DELAY_MS` (12ms) and `TYPING_GROUP_SIZE` (50 characters) constants [os_computer_use/sandbox_agent.py:12-13]()
- Command execution tools support timeouts (5 seconds default) for synchronous commands [os_computer_use/sandbox_agent.py:85]()
- The `draw_big_dot` function from the grounding module visually marks click locations on screenshots [os_computer_use/grounding.py:5-10]()

---

# Page: Agent Workflow

# Agent Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [os_computer_use/sandbox_agent.py](os_computer_use/sandbox_agent.py)

</details>



This document explains the decision-making process and execution flow of the SandboxAgent, which is the core component responsible for interacting with the sandbox environment in the Open Computer Use system. It covers how the agent observes the environment, makes decisions, executes actions, and maintains context throughout its operation.

For information about the specific tools available to the agent, see [Agent Tools](#2.1). For details on the overall SandboxAgent component, see [Sandbox Agent](#2).

## Agent Architecture

The SandboxAgent serves as the intelligent controller that bridges LLM-based decision making with sandbox environment interaction. It coordinates between three specialized models:

1. **Vision Model** - Analyzes screenshots to understand what's on screen
2. **Action Model** - Determines which actions to take based on the current state
3. **Grounding Model** - Locates UI elements for interaction

```mermaid
flowchart TD
    subgraph "SandboxAgent"
        Messages["Message History"]
        ToolImplementations["Tool Implementations"]
        ScreenshotManagement["Screenshot Management"]
    end

    subgraph "External Models"
        VM["vision_model"]
        AM["action_model"] 
        GM["grounding_model"]
    end

    subgraph "Interaction Environment"
        SB["Sandbox"]
        UI["UI Elements"]
        Screen["Screen Display"]
    end

    SandboxAgent -->|"uses"| VM
    SandboxAgent -->|"uses"| AM
    SandboxAgent -->|"uses"| GM
    
    SandboxAgent -->|"interacts with"| SB
    SB -->|"displays"| Screen
    Screen -->|"captured via screenshot()"| SandboxAgent
    GM -->|"locates"| UI
    SandboxAgent -->|"operates on"| UI
```

Sources: [os_computer_use/sandbox_agent.py:23-41](). [main.py:35]()

## Initialization Process

When a SandboxAgent is created, it:

1. Initializes an empty message history to maintain context
2. Stores a reference to the E2B sandbox environment
3. Sets up temporary storage for screenshots
4. Configures logging if enabled

```python
def __init__(self, sandbox, output_dir=".", save_logs=True):
    # Initialize message history, sandbox reference, and screenshot handling
    self.messages = []
    self.sandbox = sandbox
    self.latest_screenshot = None
    self.image_counter = 0
    self.tmp_dir = tempfile.mkdtemp()
    
    # Configure logging
    if save_logs:
        logger.log_file = f"{output_dir}/log.html"
```

Sources: [os_computer_use/sandbox_agent.py:25-41]()

## Core Execution Loop

The agent's core workflow is implemented in the `run()` method, which follows this process:

1. Start with a user instruction
2. Enter a loop until the task is complete:
   - Take a screenshot of the current sandbox state
   - Analyze the screenshot using the vision model
   - Determine the next action using the action model
   - Execute the chosen action through tool calls
   - Update the message history
   - Continue or stop based on completion status

```mermaid
sequenceDiagram
    participant User
    participant Agent as "SandboxAgent"
    participant VM as "vision_model"
    participant AM as "action_model"
    participant GM as "grounding_model"
    participant Sandbox
    
    User->>Agent: run(instruction)
    
    Note over Agent: Store instruction in message history
    
    loop Until completion
        Agent->>Sandbox: screenshot()
        Sandbox-->>Agent: Current screen image
        
        Agent->>VM: call(messages + screenshot)
        VM-->>Agent: Screen analysis & next steps
        
        Agent->>AM: call(messages + analysis)
        AM-->>Agent: Tool calls to execute
        
        alt Tool involves UI element
            Agent->>GM: call(query, screenshot)
            GM-->>Agent: Element coordinates
            Agent->>Sandbox: Execute UI interaction
        else Direct tool execution
            Agent->>Sandbox: Execute command/action
        end
        
        Sandbox-->>Agent: Action result
        Note over Agent: Update message history
        
        alt "stop" tool called
            Note over Agent: Exit loop
        end
    end
    
    Agent-->>User: Task completed
```

Sources: [os_computer_use/sandbox_agent.py:171-215](), [main.py:45-61]()

## Observation Process

The agent's primary observation mechanism is capturing and analyzing screenshots from the sandbox environment.

### Screenshot Capture

The agent takes screenshots of the sandbox display using:

```python
def screenshot(self):
    file = self.sandbox.screenshot()
    filename = self.save_image(file, "screenshot")
    logger.log(f"screenshot {filename}", "gray")
    self.latest_screenshot = filename
    with open(filename, "rb") as image_file:
        return image_file.read()
```

Sources: [os_computer_use/sandbox_agent.py:72-78]()

### Screen Analysis

The `append_screenshot()` method captures a screenshot and sends it to the vision model for analysis:

```python
def append_screenshot(self):
    return vision_model.call(
        [
            *self.messages,
            Message(
                [
                    self.screenshot(),
                    "This image shows the current display... [prompt instructions]"
                ],
                role="user",
            ),
        ]
    )
```

The vision model is prompted to:
1. Identify the objective
2. Describe everything visible on screen
3. Determine if the objective is complete
4. Suggest the next step if not complete

Sources: [os_computer_use/sandbox_agent.py:152-169]()

## Decision Making

The agent uses the action model to decide what actions to take based on:
1. System context (role description)
2. Message history (previous actions and observations)
3. Vision model's analysis of the current screen
4. Available tools

```python
content, tool_calls = action_model.call(
    [
        Message("You are an AI assistant with computer use abilities.", role="system"),
        *self.messages,
        Message(logger.log(f"THOUGHT: {self.append_screenshot()}", "green")),
        Message("I will now use tool calls to take these actions, or use the stop command if the objective is complete."),
    ],
    tools,
)
```

The action model returns:
- Potentially some explanatory content (the "thought process")
- A list of tool calls to execute

Sources: [os_computer_use/sandbox_agent.py:181-196]()

## Tool Execution

The agent executes tools through a standardized process:

1. The action model returns tool calls (name and parameters)
2. The agent checks if the tool is the "stop" command
3. If not, it logs the action and adds it to the message history
4. It calls the corresponding tool implementation with the provided parameters
5. The result is logged and added to the message history

```mermaid
flowchart TD
    AM["action_model"] -->|"returns"| TC["Tool Calls"]
    
    subgraph "For each tool call"
        Check{"Is tool 'stop'?"}
        Execute["Execute tool function"]
        Log["Log action & result"]
        Update["Update message history"]
    end
    
    TC --> Check
    Check -->|"Yes"| Exit["Exit workflow loop"]
    Check -->|"No"| Execute
    Execute --> Log
    Log --> Update
    Update --> NextTool["Process next tool call"]
```

Sources: [os_computer_use/sandbox_agent.py:197-215]()

### Tool Implementation System

Tools are implemented as class methods decorated with the `@tool` decorator, which registers them with a description and parameter specifications:

```python
@tool(
    description="Click on a specified UI element.",
    params={"query": "Item or UI element on the screen to click"},
)
def click(self, query):
    return self.click_element(query, self.sandbox.left_click)
```

The tools dictionary is populated with these registered tools, and the action model uses this information to generate appropriate tool calls.

Sources: [os_computer_use/sandbox_agent.py:15-59](), [os_computer_use/sandbox_agent.py:80-150]()

## Memory Management

The agent maintains context through a message history system:

1. Initial user instruction is added to the message history
2. Vision model's screen analysis is added
3. Action model's thought process is added
4. Each tool call is added in a format recognized by the model
5. Each tool execution result is added

This continuous accumulation of messages allows the agent to maintain context and make informed decisions based on the entire interaction history.

```python
# Add user instruction to history
self.messages.append(Message(f"OBJECTIVE: {instruction}"))

# Later in the execution loop:
# Add vision model analysis
self.messages.append(Message(logger.log(f"THOUGHT: {content}", "blue")))

# Add tool calls
self.messages.append(Message(json.dumps(tool_call)))

# Add tool execution results
self.messages.append(Message(logger.log(f"OBSERVATION: {result}", "yellow")))
```

Sources: [os_computer_use/sandbox_agent.py:173-215]()

## Complete Agent Workflow Integration

The complete agent workflow integrates with the main system through these steps:

1. The main application initializes a sandbox environment
2. A SandboxAgent is created with this sandbox
3. The agent's `run()` method is called with a user instruction
4. The agent processes the instruction through its workflow
5. Results are surfaced back to the user via the sandbox display

```mermaid
flowchart TD
    Main["main.py"] -->|"1. Initialize"| Sandbox["Sandbox"]
    Main -->|"2. Create"| Agent["SandboxAgent"]
    Main -->|"3. Call run()"| Agent
    
    subgraph "Agent Workflow"
        InstAdd["Add instruction to message history"]
        ObsLoop["Observation Loop"]
        ScreenCap["Capture screenshot"]
        VisionAnalysis["Analyze with vision_model"]
        DecisionMake["Make decisions with action_model"]
        ToolExec["Execute tools"]
        MemUpdate["Update message history"]
        CompCheck{"Task complete?"}
    end
    
    Agent -->|"Start workflow"| InstAdd
    InstAdd --> ObsLoop
    ObsLoop --> ScreenCap
    ScreenCap --> VisionAnalysis
    VisionAnalysis --> DecisionMake
    DecisionMake --> ToolExec
    ToolExec --> MemUpdate
    MemUpdate --> CompCheck
    CompCheck -->|"No"| ObsLoop
    CompCheck -->|"Yes"| Exit["Return to Main"]
    
    ToolExec -->|"Interact with"| Sandbox
    ScreenCap -->|"Get display from"| Sandbox
```

Sources: [main.py:20-61](), [os_computer_use/sandbox_agent.py:171-215]()

## Logging and Debugging

Throughout the agent workflow, comprehensive logging is performed:
- User instructions are logged
- Screenshot captures are logged
- Vision model analyses are logged as "THOUGHT"
- Tool calls are logged as "ACTION"
- Tool execution results are logged as "OBSERVATION"

This logging creates a detailed trail of the agent's decision-making process, which is useful for debugging and understanding the agent's behavior.

Sources: [os_computer_use/sandbox_agent.py:172-215]()

## Error Handling

The agent implements several error handling mechanisms:
1. Tool execution errors are caught and reported as results
2. The main application catches and handles KeyboardInterrupt to gracefully exit
3. Any exceptions during execution are caught, logged, and allow the system to continue

Sources: [os_computer_use/sandbox_agent.py:42-52](), [main.py:53-61]()

---

# Page: Streaming and Display

# Streaming and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os_computer_use/browser.py](os_computer_use/browser.py)
- [os_computer_use/streaming.py](os_computer_use/streaming.py)

</details>



## Purpose and Scope

This document describes the streaming and display components of the open-computer-use system. These components are responsible for capturing the visual output from the sandbox environment and displaying it to the user in real-time. This page focuses specifically on how the system streams the graphical interface of the Linux environment and renders it in a browser window. For information about agent interactions with the displayed content, see [Sandbox Agent](#2).

## System Overview

The streaming and display system consists of two main components:

1. **Streaming Service**: Captures the sandbox display and streams it using ffmpeg
2. **Browser Interface**: Renders the streamed content in a window

These components work together to provide a real-time view of the sandbox environment, enabling users to observe and monitor the agent's interactions with the system.

```mermaid
flowchart TB
    subgraph "Streaming Components"
        Sandbox["Sandbox
        (streaming.py)"]
        DisplayClient["DisplayClient
        (streaming.py)"]
    end
    
    subgraph "Display Components"
        Browser["Browser
        (browser.py)"]
    end
    
    subgraph "External Dependencies"
        FFMPEG["ffmpeg"]
        Webview["pywebview"]
    end
    
    Sandbox -->|"starts X11 stream"| FFMPEG
    FFMPEG -->|"HTTP stream URL"| Browser
    DisplayClient -->|"view/save stream"| FFMPEG
    Browser -->|"renders UI"| Webview
```

Sources: [os_computer_use/streaming.py:8-25](), [os_computer_use/streaming.py:29-65](), [os_computer_use/browser.py:7-77]()

## Streaming Implementation

The system extends the base E2B Sandbox to add streaming capabilities. The streaming functionality is implemented in the `Sandbox` class, which inherits from `SandboxBase`.

### Sandbox Streaming

The `Sandbox` class captures the X11 display and streams it using ffmpeg. The stream is published over HTTP and can be accessed by browsers and other clients.

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Sandbox as "Sandbox"
    participant FFmpeg as "ffmpeg process"
    participant Browser as "Browser"
    
    Main->>Sandbox: initialize()
    Main->>Sandbox: start_stream()
    Sandbox->>FFmpeg: run ffmpeg command
    FFmpeg-->>Sandbox: return background process
    Sandbox-->>Main: return stream URL
    Main->>Browser: open(url)
    Browser->>FFmpeg: connect to stream
    FFmpeg-->>Browser: stream video data
    
    Note over FFmpeg,Browser: Continuous streaming
    
    Main->>Sandbox: kill()
    Sandbox->>FFmpeg: kill process
    Sandbox->>Sandbox: kill sandbox
```

Sources: [os_computer_use/streaming.py:8-25]()

### Key Methods

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `start_stream()` | Initiates the streaming process | Uses ffmpeg to capture X11 display and creates an HTTP stream |
| `kill()` | Terminates the streaming process | Kills the ffmpeg process and the underlying sandbox |

The streaming configuration uses:
- X11 capture at 1024x768 resolution
- 30 FPS framerate
- H.264 video encoding (libx264)
- Ultrafast preset for low latency
- HTTP stream on port 8080

Sources: [os_computer_use/streaming.py:10-19](), [os_computer_use/streaming.py:21-25]()

## Display Client

The `DisplayClient` class provides functionality to both view and save the stream. This component is particularly useful for:
- Displaying the stream in a window
- Recording sessions for later analysis
- Creating demonstrations or documentation

### Display Client Architecture

```mermaid
classDiagram
    class DisplayClient {
        +output_stream: string
        +output_file: string
        +process: subprocess
        +__init__(output_dir)
        +start(stream_url, title, delay)
        +stop()
        +save_stream()
    }
    
    DisplayClient --> "ffmpeg/ffplay": uses
```

Sources: [os_computer_use/streaming.py:29-65]()

### Key Methods

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `start()` | Starts viewing and saving the stream | Uses ffmpeg to process the stream and ffplay to display it |
| `stop()` | Stops the streaming process | Terminates the ffmpeg/ffplay processes |
| `save_stream()` | Converts and saves the stream to an MP4 file | Processes the recorded stream using ffmpeg |

The client uses a pipeline approach:
1. Receives the HTTP stream from the sandbox
2. Saves the stream as a transport stream (.ts) file
3. Simultaneously displays the stream in an ffplay window
4. Can convert the .ts file to MP4 format after recording

Sources: [os_computer_use/streaming.py:36-65]()

## Browser Interface

The `Browser` class provides a window-based interface for viewing the streamed content. It uses the pywebview library to create a browser window that displays web content.

### Browser Architecture

```mermaid
classDiagram
    class Browser {
        +width: int
        +height: int
        +window_frame_height: int
        +command_queue: Queue
        +webview_process: Process
        +is_running: boolean
        +__init__()
        +open(url, width, height)
        +close()
        +_create_window(url, width, height, command_queue)
    }
    
    Browser --> "webview": uses
    Browser --> "Process": manages
    Browser --> "Queue": communicates through
```

Sources: [os_computer_use/browser.py:7-77]()

### Browser Implementation Details

The browser component uses a multiprocessing approach to create and manage the display window:

1. The main process instantiates a `Browser` object
2. When `open()` is called, it creates a new process to run the webview
3. Communication between processes is handled through a queue
4. The webview process periodically checks the queue for commands
5. A "close" command triggers window destruction

```mermaid
flowchart LR
    subgraph "Main Process"
        BrowserInstance["Browser instance"]
        CommandQueue["Command Queue"]
    end
    
    subgraph "Webview Process"
        WebviewWindow["Webview Window"]
        QueueChecker["Queue Checker Thread"]
    end
    
    BrowserInstance -->|"creates"| WebviewWindow
    BrowserInstance -->|"sends commands to"| CommandQueue
    QueueChecker -->|"monitors"| CommandQueue
    QueueChecker -->|"controls"| WebviewWindow
```

Sources: [os_computer_use/browser.py:15-77]()

### Key Methods

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `open(url, width, height)` | Opens a browser window with the specified URL | Creates a new process running webview |
| `close()` | Closes the browser window | Sends a "close" command to the webview process |
| `_create_window()` | Static method that creates the actual webview window | Runs in a separate process |

The browser's default configuration uses a 1024x768 window size with additional height (29px) to account for the window frame.

Sources: [os_computer_use/browser.py:16-52](), [os_computer_use/browser.py:55-77]()

## Integration with Overall System

Within the larger system architecture, the streaming and display components serve as the visual interface between the user and the sandbox environment. They work in conjunction with the Sandbox Agent to provide a complete solution for interacting with and observing the Linux environment.

```mermaid
flowchart TD
    User([User]) -->|"views"| Browser["Browser
    (browser.py)"]
    
    SandboxAgent["SandboxAgent"] -->|"controls"| Sandbox["Sandbox
    (streaming.py)"]
    
    Sandbox -->|"streams display"| HTTPStream["HTTP Stream
    (port 8080)"]
    
    HTTPStream -->|"renders in"| Browser
    
    SandboxAgent -->|"takes screenshots"| Sandbox
    SandboxAgent -->|"executes commands"| Sandbox
```

Sources: [os_computer_use/streaming.py:8-25](), [os_computer_use/browser.py:7-77]()

## Implementation Considerations

### Performance

The streaming system prioritizes low latency to provide responsive visual feedback:
- Uses the "ultrafast" preset for H.264 encoding
- Optimized for "zerolatency" to minimize buffering
- Maintains a standard 30 FPS framerate

### Resource Usage

Streaming video can be resource-intensive, so the implementation makes several optimizations:
- Uses HTTP streaming instead of more complex protocols
- Leverages hardware acceleration when available through ffmpeg
- Keeps resolution fixed at 1024x768 to balance quality and performance

### Cleanup and Resource Management

Both components implement proper cleanup procedures:
- The `Sandbox.kill()` method ensures the streaming process is terminated
- The `DisplayClient.stop()` method properly kills process groups
- The `Browser.close()` method ensures the webview process is terminated

Sources: [os_computer_use/streaming.py:21-25](), [os_computer_use/streaming.py:47-53](), [os_computer_use/browser.py:42-52]()

## Summary

The streaming and display system provides a crucial visual interface to the sandbox environment. Through the combination of the extended `Sandbox` class, `DisplayClient`, and `Browser` components, users can observe the agent's interactions with the system in real-time. The implementation leverages ffmpeg for efficient video streaming and pywebview for display, creating a seamless visual experience.

---

# Page: VNC Streaming

# VNC Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [os_computer_use/streaming.py](os_computer_use/streaming.py)

</details>



This document details the VNC (Virtual Network Computing) streaming mechanism used in the open-computer-use system. It explains how the sandbox display is streamed to the user's browser, enabling visual interaction with the remotely controlled Linux environment. For information about the browser interface itself, see [Browser Interface](#3.2).

## 1. Overview

The open-computer-use system uses VNC technology to stream the graphical display from a remote sandbox environment to the user's local browser. This allows users to visually monitor and interact with the AI-controlled Linux environment in real-time.

```mermaid
graph TD
    subgraph "Sandbox Environment"
        VNCServer["VNC Server"]
        LinuxDisplay["Linux X11 Display"]
    end
    
    subgraph "Client Side"
        Browser["Browser"]
        VNCClient["VNC Client (Web-based)"]
    end
    
    LinuxDisplay --> VNCServer
    VNCServer --> |"Stream over network"| VNCClient
    VNCClient --> Browser
    
    style VNCServer stroke-dasharray: 5 5
    style VNCClient stroke-dasharray: 5 5
```

Sources: [main.py:37-43](), [os_computer_use/streaming.py:8-26]()

## 2. VNC Streaming Architecture

In the open-computer-use system, VNC streaming is integrated as part of the E2B Sandbox environment. The system implements a streaming architecture that allows the sandbox's display to be securely accessed through a web browser.

```mermaid
graph TD
    subgraph "E2B Sandbox"
        SandboxClass["Sandbox class"]
        SandboxStream["sandbox.stream"]
        VNCServer["VNC Server Process"]
        XDisplay["X11 Display"]
    end
    
    subgraph "Client Components"
        BrowserClass["Browser class"]
        WebView["PyWebView Window"]
        VNCViewer["Web-based VNC Viewer"]
    end
    
    SandboxClass --> SandboxStream
    SandboxStream -->|"start()"| VNCServer
    XDisplay --> VNCServer
    
    SandboxStream -->|"get_url()"| URL["VNC URL"]
    URL --> BrowserClass
    BrowserClass -->|"open(vnc_url)"| WebView
    WebView --> VNCViewer
    
    VNCServer -->|"Stream display"| VNCViewer
```

Sources: [main.py:37-43]()

## 3. Core Components

### 3.1 Sandbox Class

The `Sandbox` class extends the base `SandboxBase` class from the e2b_desktop library. It provides methods to manage the streaming functionality:

- Initializes the remote sandbox environment
- Provides access to the streaming functionality
- Handles proper cleanup when the sandbox is terminated

Sources: [os_computer_use/streaming.py:8-26]()

### 3.2 Stream Object

Within the `Sandbox` class, a stream object is responsible for:

- Starting the VNC server in the sandbox environment
- Providing the URL for the VNC client to connect to
- Managing the lifecycle of the streaming process

The stream object is accessed through the `sandbox.stream` property and provides `start()` and `get_url()` methods.

Sources: [main.py:38-39]()

### 3.3 Browser Class

The `Browser` class is responsible for launching a local web browser window that connects to the VNC stream:

- Takes the URL provided by the sandbox's stream object
- Opens a web-based VNC client in a local browser window
- Handles closing the browser window when the session ends

Sources: [main.py:41-43](), [main.py:85-89]()

## 4. VNC Streaming Flow

The following sequence diagram illustrates the complete flow of VNC streaming in the system, from initialization to termination:

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Sandbox as "Sandbox"
    participant Stream as "sandbox.stream"
    participant Browser as "Browser"
    participant VNCServer as "VNC Server"
    participant VNCClient as "Web VNC Client"
    
    Main->>Sandbox: Create sandbox
    Note over Sandbox: Initialize sandbox environment
    
    Main->>Stream: start()
    Stream->>VNCServer: Start VNC server
    Note over VNCServer: Begin capturing X11 display
    
    Main->>Stream: get_url()
    Stream-->>Main: Return VNC URL
    
    Main->>Browser: open(vnc_url)
    Browser->>VNCClient: Launch web-based VNC client
    VNCClient->>VNCServer: Connect to server
    
    VNCServer-->>VNCClient: Stream desktop display
    
    Note over Main: User interaction period
    
    Main->>Browser: close()
    Browser->>VNCClient: Close VNC client
    
    Main->>Sandbox: kill()
    Sandbox->>VNCServer: Terminate VNC server
    Sandbox->>Stream: Clean up resources
```

Sources: [main.py:20-91]()

## 5. Implementation Details

### 5.1 Starting the VNC Server

The VNC server is started from the main execution flow:

```python
print("Starting the VNC server...")
sandbox.stream.start()
vnc_url = sandbox.stream.get_url()
```

The server is initialized inside the sandbox environment and begins streaming the display.

Sources: [main.py:37-39]()

### 5.2 Connecting the VNC Client

After the VNC server is started, the system launches a browser window that connects to the VNC stream:

```python
print("Starting the VNC client...")
browser = Browser()
browser.open(vnc_url)
```

This opens a local browser window with a web-based VNC client that connects to the URL provided by the sandbox.

Sources: [main.py:41-43]()

### 5.3 Cleanup and Termination

When the system is shutting down, it properly closes the VNC client and terminates the sandbox:

```python
print("Stopping the VNC client...")
try:
    browser.close()
except Exception as e:
    print(f"Error stopping VNC client: {str(e)}")
```

The sandbox termination includes stopping the VNC server:

```python
if sandbox:
    print("Stopping the sandbox...")
    try:
        sandbox.kill()
    except Exception as e:
        print(f"Error stopping sandbox: {str(e)}")
```

Sources: [main.py:71-76](), [main.py:85-89]()

## 6. Alternative Streaming Methods

While VNC is the primary method for streaming the sandbox display, the codebase includes a commented-out implementation of an alternative streaming method using ffmpeg. This alternative approach uses the `DisplayClient` class to stream and record the display.

The ffmpeg-based streaming method would:
1. Start a stream using X11 capture with ffmpeg
2. Allow viewing the stream through ffplay
3. Simultaneously record the stream to a file

This implementation is currently disabled in the main execution flow, as evident by the commented-out sections in the code.

Sources: [main.py:27-33](), [main.py:64-83](), [os_computer_use/streaming.py:29-65]()

## 7. Integration with the Overall System

The VNC streaming functionality integrates with other components of the open-computer-use system:

1. The `SandboxAgent` interacts with the sandbox environment to perform actions
2. The user observes these actions through the VNC stream displayed in their browser
3. The user can provide input through the command-line interface, which directs the agent's behavior

This creates a complete feedback loop where:
- The agent performs actions in the sandbox
- These actions are visible to the user via VNC streaming
- The user can guide the agent based on what they observe

Sources: [main.py:35-61]()

## 8. Technical Considerations

### 8.1 Network Requirements

VNC streaming requires:
- An established network connection between the sandbox and the client
- Sufficient bandwidth for real-time display streaming
- Proper port accessibility for the VNC protocol

### 8.2 Resource Usage

VNC streaming is more resource-efficient than video-based streaming methods, as it:
- Only transmits screen changes rather than full frames
- Adapts to available bandwidth
- Can adjust quality settings based on network conditions

## Summary

The VNC streaming mechanism in the open-computer-use system provides a visual interface to the sandbox environment. By leveraging VNC technology, users can observe the AI agent's interactions with the Linux environment in real-time through their web browser. The implementation handles starting the VNC server in the sandbox, connecting a client through the browser, and properly managing the lifecycle of these components.

---

# Page: Browser Interface

# Browser Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [os_computer_use/browser.py](os_computer_use/browser.py)

</details>



## Purpose and Scope

This document details the Browser Interface component of the open-computer-use system, which provides a window for users to view and interact with the remote sandbox environment. The Browser Interface creates a dedicated window displaying the VNC stream from the sandbox, enabling users to observe the agent's actions in real-time. For information about how the VNC streaming is implemented, see [VNC Streaming](#3.1).

## Overview

The Browser Interface is a lightweight wrapper around the pywebview library that creates and manages a browser window displaying the sandbox environment. It provides a clean, cross-platform solution for showing the VNC client interface without requiring users to manually open a browser or connect to the VNC server.

```mermaid
graph TD
    subgraph "Browser Interface Components"
        BrowserClass["Browser Class"]
        WebViewWindow["WebView Window"]
        CommandQueue["Command Queue"]
        ProcessThread["Process Thread"]
    end

    User["User"] --> Main["main.py"]
    Main --> BrowserClass
    BrowserClass --> WebViewWindow
    BrowserClass --> CommandQueue
    BrowserClass --> ProcessThread
    
    ProcessThread --> WebViewWindow
    CommandQueue --> ProcessThread

    Sandbox["Sandbox VNC Server"] --> WebViewWindow
```

Sources: [main.py:41-43](), [os_computer_use/browser.py:7-14]()

## Architecture

The Browser Interface operates within the broader system architecture as a viewer for the sandbox environment. It receives a VNC URL from the sandbox component and displays it in a dedicated window.

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Sandbox as "Sandbox"
    participant Stream as "VNC Stream"
    participant Browser as "Browser Interface"
    participant WebView as "WebView Window"
    
    Main->>Sandbox: initialize
    Main->>Sandbox: stream.start()
    Sandbox->>Stream: start VNC server
    Sandbox-->>Main: return VNC URL
    Main->>Browser: open(vnc_url)
    Browser->>Browser: create process
    Browser->>WebView: create_window(url)
    
    Note over WebView: User views sandbox through this window
    
    Main->>Browser: close()
    Browser->>WebView: destroy()
```

Sources: [main.py:37-43](), [main.py:85-89](), [os_computer_use/browser.py:16-53]()

## Implementation Details

### Browser Class

The `Browser` class is implemented in `browser.py` and serves as the main interface for creating and managing the browser window. It handles the complexity of running the window in a separate process and provides a simple API for the rest of the system.

#### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `width` | int | Window width (default: 1024px) |
| `height` | int | Window height (default: 768px) |
| `window_frame_height` | int | Additional pixels for window border (29px) |
| `command_queue` | Queue | Multiprocessing queue for commands |
| `webview_process` | Process | Reference to the window process |
| `is_running` | bool | Flag indicating if window is active |

Sources: [os_computer_use/browser.py:7-14]()

#### Core Methods

##### `open(url, width=None, height=None)`

Opens a browser window with the specified URL and dimensions.

1. Checks if a window is already running
2. Sets window dimensions (using defaults if not specified)
3. Creates a new process to run the webview window
4. Starts the process

##### `close()`

Closes the browser window gracefully.

1. Checks if a window is running
2. Sends "close" command to the command queue
3. Waits for the process to finish
4. Updates the state flag

Sources: [os_computer_use/browser.py:16-53]()

### Window Creation Process

The browser window is created in a separate process using the `_create_window` static method:

```mermaid
graph TD
    subgraph "_create_window method"
        CreateWindow["create_window()"]
        CheckQueue["check_queue() thread"]
        WebViewStart["webview.start()"]
    end
    
    CreateWindow --> |"creates"| Window["WebView Window"]
    CreateWindow --> |"starts"| CheckQueue
    CheckQueue --> |"monitors"| CommandQueue["Command Queue"]
    CommandQueue --> |"close command"| Window
    CreateWindow --> WebViewStart
    WebViewStart --> |"runs event loop"| Window
```

The method:
1. Creates a webview window with the specified URL and dimensions
2. Starts a thread to check for commands in the queue
3. When a "close" command is received, destroys the window
4. Calls `webview.start()` to begin the webview event loop

Sources: [os_computer_use/browser.py:54-77]()

## Integration with the System

The Browser Interface is integrated with the rest of the system through the `main.py` file, which:

1. Initializes the sandbox
2. Starts the VNC server in the sandbox
3. Gets the VNC URL from the sandbox
4. Creates a Browser instance and opens it with the VNC URL
5. Runs the agent loop to process user instructions
6. Closes the browser when finished

```mermaid
graph TD
    subgraph "System Integration"
        Main["main.py"]
        SandboxInit["Initialize Sandbox"]
        VNCServer["Start VNC Server"]
        BrowserInit["Initialize Browser"]
        AgentLoop["Run Agent Loop"]
        Cleanup["Cleanup"]
    end
    
    Main --> SandboxInit
    SandboxInit --> VNCServer
    VNCServer --> BrowserInit
    BrowserInit --> AgentLoop
    AgentLoop --> Cleanup
    
    SandboxInit --> |"sandbox = Sandbox()"| Sandbox["Sandbox Instance"]
    VNCServer --> |"sandbox.stream.start()"| VNCStream["VNC Stream"]
    VNCServer --> |"vnc_url = sandbox.stream.get_url()"| VNCUrl["VNC URL"]
    BrowserInit --> |"browser = Browser()"| BrowserInstance["Browser Instance"]
    BrowserInit --> |"browser.open(vnc_url)"| BrowserWindow["Browser Window"]
    Cleanup --> |"browser.close()"| BrowserClose["Close Browser"]
```

Sources: [main.py:25-46](), [main.py:63-89]()

## Error Handling

The Browser Interface includes basic error handling in the main execution flow:

1. The browser close operation is wrapped in try-except blocks
2. Errors during browser closure are logged but don't prevent the program from continuing cleanup

This ensures that even if there are issues with the browser window, the system can still shut down gracefully.

Sources: [main.py:85-89]()

## Limitations and Considerations

- The Browser Interface is designed to be simple and focused solely on displaying the VNC client
- It does not handle user input directly - all interaction is managed through the agent
- The window dimensions are fixed at creation time and cannot be changed without recreating the window
- The implementation uses multiprocessing and threading, which adds some complexity but enables clean separation of the UI from the main program

## Summary

The Browser Interface provides a critical visual component of the open-computer-use system, allowing users to observe the sandbox environment in real-time. By wrapping the pywebview library and managing the process lifecycle, it creates a seamless experience for users while maintaining a clean separation between the UI and the agent logic.

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os_computer_use/config.py](os_computer_use/config.py)
- [os_computer_use/llm_provider.py](os_computer_use/llm_provider.py)
- [os_computer_use/providers.py](os_computer_use/providers.py)

</details>



This document explains how the Open Computer Use system integrates with various Large Language Models (LLMs) through a flexible provider system. It covers the architecture of the LLM provider abstraction layer, how different models are configured, and the mechanisms for communicating with external LLM APIs.

For detailed information about specific provider implementations, see [Provider Implementations](#4.2). For guidance on selecting and configuring models, see [Model Selection and Configuration](#4.3).

## LLM Provider Architecture

The system implements a provider abstraction layer that enables seamless integration with multiple LLM services while maintaining a consistent interface. This architecture allows the system to work with various LLM providers without modifying the core application logic.

```mermaid
classDiagram
    class LLMProvider {
        +base_url
        +api_key
        +aliases
        +__init__(model)
        +create_client()
        +create_function_schema()
        +create_function_def()
        +create_tool_call()
        +wrap_block()
        +transform_message()
        +completion()
        +create_image_block()
        +call()
    }
    
    class OpenAIBaseProvider {
        +create_client()
        +create_function_def()
        +create_image_block()
        +call()
    }
    
    class AnthropicBaseProvider {
        +create_client()
        +create_function_def()
        +create_image_block()
        +call()
    }
    
    class MistralBaseProvider {
        +create_function_def()
        +call()
    }
    
    LLMProvider <|-- OpenAIBaseProvider
    LLMProvider <|-- AnthropicBaseProvider
    OpenAIBaseProvider <|-- MistralBaseProvider
```

The provider hierarchy consists of a base `LLMProvider` class that defines the common interface for all providers. Specialized base classes (`OpenAIBaseProvider`, `AnthropicBaseProvider`, and `MistralBaseProvider`) handle the specifics of different API formats.

The `LLMProvider` class in [os_computer_use/llm_provider.py:27-102]() serves as the foundation for all LLM interactions. It includes:

- Methods for creating function schemas compatible with the provider's API
- Tools for transforming messages between formats
- Support for image inputs (vision models)
- Utility functions for tool calls (function calling)

Each base provider class customizes these methods to match the specific API requirements of their corresponding services.

Sources: [os_computer_use/llm_provider.py:27-102](), [os_computer_use/llm_provider.py:103-173](), [os_computer_use/llm_provider.py:175-227](), [os_computer_use/llm_provider.py:230-246]()

## System Model Architecture

The system uses three specialized models for different aspects of its operation:

```mermaid
graph TD
    subgraph "Models"
        VisionModel["vision_model"]
        ActionModel["action_model"] 
        GroundingModel["grounding_model"]
    end
    
    subgraph "Provider Implementations"
        OpenAI["OpenAIProvider"]
        Anthropic["AnthropicProvider"]
        Mistral["MistralProvider"]
        Groq["GroqProvider"]
        Llama["LlamaProvider"]
        OpenRouter["OpenRouterProvider"]
        Fireworks["FireworksProvider"]
        Moonshot["MoonshotProvider"]
        Gemini["GeminiProvider"]
        DeepSeek["DeepSeekProvider"]
        OSAtlas["OSAtlasProvider"]
        ShowUI["ShowUIProvider"]
    end
    
    subgraph "External APIs"
        OpenAIAPI["OpenAI API"]
        AnthropicAPI["Anthropic API"]
        MistralAPI["Mistral API"]
        GroqAPI["Groq API"]
        LlamaAPI["Llama API"]
        OpenRouterAPI["OpenRouter API"]
        FireworksAPI["Fireworks API"]
        MoonshotAPI["Moonshot API"]
        GeminiAPI["Google Gemini API"]
        DeepSeekAPI["DeepSeek API"]
        OSAtlasAPI["OS Atlas API"]
        ShowUIAPI["ShowUI API"]
    end
    
    VisionModel --> OpenRouter
    ActionModel --> Groq
    GroundingModel --> OSAtlas
    
    OpenAI --> OpenAIAPI
    Anthropic --> AnthropicAPI
    Mistral --> MistralAPI
    Groq --> GroqAPI
    Llama --> LlamaAPI
    OpenRouter --> OpenRouterAPI
    Fireworks --> FireworksAPI
    Moonshot --> MoonshotAPI
    Gemini --> GeminiAPI
    DeepSeek --> DeepSeekAPI
    OSAtlas --> OSAtlasAPI
    ShowUI --> ShowUIAPI
```

Each model in the system has a specific role:

1. **Vision Model**: Analyzes screenshots to understand the visual state of the sandbox
2. **Action Model**: Determines what actions to take based on the current state and goal
3. **Grounding Model**: Locates UI elements for precise interaction

These models are configured in [os_computer_use/config.py](), where each is assigned a specific provider and model. The default configuration (at the time of writing) uses:

- `grounding_model`: OSAtlasProvider
- `vision_model`: OpenRouterProvider with "qwen-2.5-vl"
- `action_model`: GroqProvider with "llama-3.3"

Sources: [os_computer_use/config.py:1-21](), [os_computer_use/providers.py:1-90]()

## Provider Implementation Pattern

The system includes implementations for multiple LLM providers, each following a common pattern:

```mermaid
classDiagram
    class OpenAIBaseProvider {
        +create_client()
        +create_function_def()
        +create_image_block()
        +call()
    }
    
    class OpenAIProvider {
        +base_url
        +api_key
    }
    
    class GroqProvider {
        +base_url
        +api_key
        +aliases
    }
    
    class FireworksProvider {
        +base_url
        +api_key
        +aliases
    }
    
    OpenAIBaseProvider <|-- OpenAIProvider
    OpenAIBaseProvider <|-- GroqProvider
    OpenAIBaseProvider <|-- FireworksProvider
```

Each provider implementation includes:

1. **Base URL**: The endpoint for the LLM API
2. **API Key**: Authentication credential (loaded from environment variables)
3. **Aliases**: Optional mapping of friendly model names to provider-specific model identifiers

For example, the `GroqProvider` in [os_computer_use/providers.py:65-71]() extends `OpenAIBaseProvider` and defines:
- `base_url = "https://api.groq.com/openai/v1"`
- `api_key = os.getenv("GROQ_API_KEY")`
- Aliases for "llama-3.2" and "llama-3.3"

This pattern makes it easy to add new providers that use compatible APIs, particularly those that follow the OpenAI API specification.

Sources: [os_computer_use/providers.py:16-90]()

## Message Handling and Tool Calls

The LLM provider system includes sophisticated handling for different types of messages and tool calls:

```mermaid
sequenceDiagram
    participant SandboxAgent
    participant LLMProvider
    participant ExternalAPI
    
    SandboxAgent->>LLMProvider: call(messages, functions)
    LLMProvider->>LLMProvider: transform_message(messages)
    LLMProvider->>LLMProvider: create_function_schema(functions)
    LLMProvider->>ExternalAPI: completion(messages, tools)
    ExternalAPI-->>LLMProvider: completion response
    LLMProvider->>LLMProvider: extract text and tool calls
    LLMProvider-->>SandboxAgent: content, tool_calls
```

Key aspects of message handling include:

1. **Message Transformation**: The `transform_message` method in [os_computer_use/llm_provider.py:79-85]() converts messages to the format expected by the provider, with special handling for image data.

2. **Function Schema Creation**: The `create_function_schema` method in [os_computer_use/llm_provider.py:46-60]() converts the system's function definitions to the format required by the provider's API.

3. **Tool Call Extraction**: The `call` method (implemented by each provider base class) extracts tool calls from the LLM response, handling variations in how different providers represent function calls.

The system also includes recovery logic to handle cases where tool calls are returned in unexpected formats, such as when a model embeds a function call within the text response instead of using the proper API structure.

Sources: [os_computer_use/llm_provider.py:46-100](), [os_computer_use/llm_provider.py:138-172](), [os_computer_use/llm_provider.py:201-227]()

## Available Providers

The system supports a wide range of LLM providers through the implementations in [os_computer_use/providers.py]:

| Provider Class | Base Class | Notable Models | API Key Variable |
|----------------|------------|----------------|------------------|
| OpenAIProvider | OpenAIBaseProvider | gpt-4o | OPENAI_API_KEY |
| AnthropicProvider | AnthropicBaseProvider | claude-3.5-sonnet, claude-3.5-haiku | ANTHROPIC_API_KEY |
| MistralProvider | MistralBaseProvider | mistral-large, pixtral | MISTRAL_API_KEY |
| GroqProvider | OpenAIBaseProvider | llama-3.2, llama-3.3 | GROQ_API_KEY |
| FireworksProvider | OpenAIBaseProvider | llama-3.2, llama-3.3 | FIREWORKS_API_KEY |
| LlamaProvider | OpenAIBaseProvider | llama-3.2, llama-3.3 | LLAMA_API_KEY |
| OpenRouterProvider | OpenAIBaseProvider | llama-3.2, qwen-2.5-vl | OPENROUTER_API_KEY |
| MoonshotProvider | OpenAIBaseProvider | moonshot-v1, moonshot-v1-vision | MOONSHOT_API_KEY |
| GeminiProvider | OpenAIBaseProvider | - | GEMINI_API_KEY |
| DeepSeekProvider | OpenAIBaseProvider | - | DEEPSEEK_API_KEY |
| OSAtlasProvider | LLMProvider | - | - |
| ShowUIProvider | LLMProvider | - | - |

Each provider requires its corresponding API key to be set as an environment variable, which is loaded using the `dotenv` package in [os_computer_use/providers.py:11-12]().

Sources: [os_computer_use/providers.py:1-90]()

## Configuration System

The model configuration in [os_computer_use/config.py]() sets up which providers and models are used for each of the system's three specialized tasks:

1. **vision_model**: For analyzing screenshots and visual elements
2. **action_model**: For determining actions to take
3. **grounding_model**: For locating UI elements

Configuration is straightforward - each model is assigned a provider instance with an optional model name. For example:

```python
vision_model = providers.OpenRouterProvider("qwen-2.5-vl")
action_model = providers.GroqProvider("llama-3.3")
grounding_model = providers.OSAtlasProvider()
```

The configuration file includes multiple commented-out options, making it easy to switch between different providers for testing or comparison purposes.

Sources: [os_computer_use/config.py:1-21]()

## Provider Model Aliases

Many providers implement an `aliases` dictionary that maps friendly model names to the provider-specific identifiers. For example, the `GroqProvider` in [os_computer_use/providers.py:65-71]() defines:

```python
aliases = {
    "llama-3.2": "llama-3.2-90b-vision-preview",
    "llama-3.3": "llama-3.3-70b-versatile",
}
```

This allows users to reference models with consistent names across different providers, even when the actual model identifiers vary between services.

Sources: [os_computer_use/providers.py:65-71](), [os_computer_use/llm_provider.py:37-41]()

---

# Page: LLM Provider Abstraction

# LLM Provider Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os_computer_use/llm_provider.py](os_computer_use/llm_provider.py)
- [tests/llm_provider.py](tests/llm_provider.py)

</details>



## Purpose and Scope

The LLM Provider Abstraction layer in the Open Computer Use system creates a unified interface for interacting with various Large Language Model (LLM) providers. This abstraction allows the system to seamlessly switch between different LLM services (like OpenAI, Anthropic, Mistral, etc.) without changing the core application logic.

This document focuses on the design and implementation of the abstraction layer itself. For details about specific provider implementations that build on this abstraction, see [Provider Implementations](#4.2).

The LLM Provider Abstraction serves as a bridge between the system's specialized models (Vision, Action, and Grounding) and the external LLM APIs, providing a consistent interface regardless of the underlying provider.

Sources: [os_computer_use/llm_provider.py:27-102]()

## Core Architecture

```mermaid
classDiagram
    class LLMProvider {
        +String model
        +Object client
        +Dict aliases
        +String base_url
        +String api_key
        +__init__(model)
        +create_client()
        +create_function_schema(definitions)
        +create_function_def(name, details, properties, required)
        +create_tool_call(name, parameters)
        +wrap_block(block)
        +transform_message(message)
        +completion(messages, **kwargs)
        +create_image_block(image_data)
        +call(messages, functions)
    }
    
    class OpenAIBaseProvider {
        +create_client()
        +create_function_def(name, details, properties, required)
        +create_image_block(image_data)
        +call(messages, functions)
    }
    
    class AnthropicBaseProvider {
        +create_client()
        +create_function_def(name, details, properties, required)
        +create_image_block(base64_image)
        +call(messages, functions)
    }
    
    class MistralBaseProvider {
        +create_function_def(name, details, properties, required)
        +call(messages, functions)
    }
    
    LLMProvider <|-- OpenAIBaseProvider
    LLMProvider <|-- AnthropicBaseProvider
    OpenAIBaseProvider <|-- MistralBaseProvider
```

The diagram above shows the inheritance hierarchy of the LLM Provider abstraction. The `LLMProvider` base class defines the common interface, while provider-specific base classes adapt this interface to different API formats.

Sources: [os_computer_use/llm_provider.py:27-246]()

## Base Provider Class

The `LLMProvider` abstract base class serves as the foundation for all provider implementations. It defines:

1. Common attributes:
   - `model`: The model name or identifier
   - `aliases`: A mapping of model aliases to their actual names
   - `base_url` and `api_key`: Connection parameters

2. Core methods:
   - Initialization and client creation
   - Function schema handling
   - Message transformation
   - Content type handling (text/images)
   - Completion generation

```mermaid
flowchart TD
    A["LLMProvider.call()"] --> B["Create function schema"]
    B --> C["Transform messages"]
    C --> D["Call completion()"]
    D --> E["Extract content & tool calls"]
    E --> F["Return response"]
```

The `LLMProvider` class provides these essential features:

1. **Model aliases**: Allows referring to models by common names rather than provider-specific identifiers
2. **Content transformation**: Handles different content types, including text and images
3. **Function/tool schema conversion**: Adapts tool definitions to provider-specific formats
4. **Response parsing**: Standardizes provider responses into a consistent format

Sources: [os_computer_use/llm_provider.py:27-102]()

## API-Specific Base Providers

To accommodate the differences between various LLM APIs, the system includes several API-specific base providers:

### OpenAI-compatible Base Provider

The `OpenAIBaseProvider` adapts the common interface for OpenAI and OpenAI-compatible APIs, handling:

- Client creation using the OpenAI Python SDK
- Function definition in OpenAI's format
- Image encoding in base64 format
- Tool call extraction from responses

### Anthropic Base Provider

The `AnthropicBaseProvider` provides similar adaptations for Anthropic's Claude models:

- Client creation using Anthropic's SDK
- Function definition in Anthropic's format 
- Separate handling of system messages
- Tool call extraction from Anthropic's structured response format

### Mistral Base Provider

The `MistralBaseProvider` extends the OpenAI base provider with adjustments for Mistral's API:

- Custom function definition handling
- Special message handling, including assistant message prefixing

Sources: [os_computer_use/llm_provider.py:103-246]()

## Content and Message Handling

A key feature of the LLM Provider abstraction is its unified handling of different content types:

```mermaid
flowchart TD
    A["Input Message"] --> B["transform_message()"]
    B --> C{"Is content a list?"}
    C -->|Yes| D["Process each block"]
    C -->|No| E["Use as-is"]
    D --> F{"Is block bytes?"}
    F -->|Yes| G["create_image_block()"]
    F -->|No| H["Text()"]
    G --> I["Provider-specific image format"]
    H --> J["Provider-specific text format"]
    I --> K["Transformed Message"]
    J --> K
    E --> K
```

The content handling system:

1. Converts raw image data (bytes) to provider-specific image formats
2. Structures text content appropriately for each provider
3. Handles multimodal messages with mixed text and image content

Each provider base class implements its own `create_image_block()` method to handle the provider-specific requirements for image formatting.

Sources: [os_computer_use/llm_provider.py:70-86](), [os_computer_use/llm_provider.py:122-136](), [os_computer_use/llm_provider.py:191-199]()

## Tool and Function Calling

The abstraction provides a unified interface for tool/function calling across different LLM providers:

```mermaid
flowchart TD
    A["Tool Definitions"] --> B["create_function_schema()"]
    B --> C["Provider-specific format"]
    C --> D["LLM API Call"]
    D --> E["Response with tool calls"]
    E --> F["Extract tool calls"]
    F --> G["Standardized tool call format"]
```

Key components of the tool calling system:

1. **Function Schema Creation**: Converts generic tool definitions into provider-specific schemas
   ```python
   # Tools are defined as dictionaries
   tools = {
       "click_item": {
           "description": "Click on an item on the screen",
           "params": {"description": "Description of the item to click on"},
       }
   }
   ```

2. **Tool Call Representation**: Standardizes how tool calls are represented internally
   ```python
   # Standard tool call format
   {
       "type": "function",
       "name": "tool_name",
       "parameters": {"param1": "value1"}
   }
   ```

3. **Response Parsing**: Extracts tool calls from provider-specific response formats

Each provider base class implements custom methods to handle the specific requirements of each API format.

Sources: [os_computer_use/llm_provider.py:46-68](), [tests/llm_provider.py:11-16]()

## Usage Pattern

The LLM Provider abstraction is used throughout the system with a consistent pattern:

1. **Provider instantiation**: Create an instance of a specific provider with a model name
   ```python
   provider = OpenAIProvider("gpt-4o")
   ```

2. **Message preparation**: Structure messages with appropriate roles and content
   ```python
   messages = [
       Message("You can use tools to operate the computer.", role="user"),
       Message([
           "Look at this screenshot.",
           screenshot_data  # Raw bytes of an image
       ], role="user")
   ]
   ```

3. **Provider call**: Call the provider with messages and optional tools
   ```python
   # For text-only responses
   response = provider.call(messages)
   
   # For tool calls
   response_text, tool_calls = provider.call(messages, tools)
   ```

This consistent pattern allows the system to work with different LLM providers interchangeably.

Sources: [tests/llm_provider.py:38-83]()

## Provider Selection Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Config as "config.py"
    participant SandboxAgent as "SandboxAgent"
    participant Provider as "LLM Provider"
    participant LLM as "External LLM API"
    
    User->>Config: Configure preferred providers
    SandboxAgent->>Config: Request provider for task
    Config->>Provider: Instantiate appropriate provider
    SandboxAgent->>Provider: Call with messages & tools
    Provider->>Provider: Transform content & tools
    Provider->>LLM: Make API call
    LLM->>Provider: Return response
    Provider->>Provider: Parse response
    Provider->>SandboxAgent: Return standardized result
```

The diagram shows how providers are selected and used within the system. Configuration determines which provider to use for each task, and the provider handles all the details of API communication.

Sources: [os_computer_use/llm_provider.py:27-102](), [tests/llm_provider.py:1-8]()

## Error Handling

The LLM Provider abstraction includes error handling for common issues:

1. **JSON Parsing Errors**: The `parse_json` function gracefully handles JSON decoding errors
   ```python
   def parse_json(s):
       try:
           return json.loads(s)
       except json.JSONDecodeError:
           print(f"Error decoding JSON for tool call arguments: {s}")
           return None
   ```

2. **API Errors**: The completion method checks for errors in the API response
   ```python
   if hasattr(completion, "error"):
       raise Exception("Error calling model: {}".format(completion.error))
   ```

3. **Function Call Extraction**: The system includes fallback mechanisms for when LLMs return function calls in non-standard formats

Sources: [os_computer_use/llm_provider.py:19-24](), [os_computer_use/llm_provider.py:98-100](), [os_computer_use/llm_provider.py:155-166]()

## Conclusion

The LLM Provider Abstraction layer is a critical component of the Open Computer Use system, enabling flexible integration with multiple LLM services. Its design allows:

1. **Interchangeability**: Easily switch between different LLM providers
2. **Consistency**: Maintain a uniform interface regardless of the underlying API
3. **Extensibility**: Add support for new providers with minimal code changes

This abstraction helps the system remain adaptable as the LLM landscape evolves, ensuring it can always leverage the best models for each task.

---

# Page: Provider Implementations

# Provider Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os_computer_use/osatlas_provider.py](os_computer_use/osatlas_provider.py)
- [os_computer_use/providers.py](os_computer_use/providers.py)

</details>



This page details the various LLM provider implementations in the open-computer-use system. It covers the concrete provider classes that connect to different LLM services, their configuration, and how they are organized. For information about the abstract provider classes and the overall provider architecture, see [LLM Provider Abstraction](#4.1). For details on selecting and configuring models for specific tasks, see [Model Selection and Configuration](#4.3).

## Provider Architecture Overview

The open-computer-use system implements a flexible architecture for interacting with various LLM providers. This architecture consists of base provider classes that define the interface and common functionality for each API type, and concrete provider implementations that connect to specific LLM services.

```mermaid
classDiagram
    class "LLMProvider" {
        <<abstract>>
        +call()
    }
    
    class "OpenAIBaseProvider" {
        <<abstract>>
        +base_url
        +api_key
        +aliases
        +call()
    }
    
    class "AnthropicBaseProvider" {
        <<abstract>>
        +api_key
        +aliases
        +call()
    }
    
    class "MistralBaseProvider" {
        <<abstract>>
        +base_url
        +api_key
        +aliases
        +call()
    }
    
    LLMProvider <|-- OpenAIBaseProvider
    LLMProvider <|-- AnthropicBaseProvider
    LLMProvider <|-- MistralBaseProvider
    
    OpenAIBaseProvider <|-- "OpenAIProvider"
    OpenAIBaseProvider <|-- "GroqProvider"
    OpenAIBaseProvider <|-- "LlamaProvider"
    OpenAIBaseProvider <|-- "OpenRouterProvider"
    OpenAIBaseProvider <|-- "FireworksProvider"
    OpenAIBaseProvider <|-- "DeepSeekProvider"
    OpenAIBaseProvider <|-- "GeminiProvider"
    OpenAIBaseProvider <|-- "MoonshotProvider"
    
    AnthropicBaseProvider <|-- "AnthropicProvider"
    MistralBaseProvider <|-- "MistralProvider"
    
    LLMProvider <|-- "OSAtlasProvider"
    LLMProvider <|-- "ShowUIProvider"
```

*Provider Class Hierarchy*

Sources: [os_computer_use/providers.py:3-7](), [os_computer_use/providers.py:17-89](), [os_computer_use/osatlas_provider.py:15-33]()

## OpenAI-Compatible Providers

Most LLM providers in the system follow the OpenAI API specification, which has become a de facto standard in the industry. These providers inherit from the `OpenAIBaseProvider` class and implement specific configurations for their respective services.

### Common Properties

Each OpenAI-compatible provider typically defines:

1. A `base_url` for API requests
2. An `api_key` loaded from environment variables
3. Optional `aliases` dictionary for mapping shorthand model names to their full service-specific names

Here's an overview of the OpenAI-compatible providers:

| Provider | Base URL | API Key Env Variable | Notable Aliases |
|----------|----------|---------------------|-----------------|
| OpenAIProvider | https://api.openai.com/v1 | OPENAI_API_KEY | - |
| GroqProvider | https://api.groq.com/openai/v1 | GROQ_API_KEY | llama-3.2, llama-3.3 |
| LlamaProvider | https://api.llama-api.com | LLAMA_API_KEY | llama-3.2, llama-3.3 |
| OpenRouterProvider | https://openrouter.ai/api/v1 | OPENROUTER_API_KEY | llama-3.2, qwen-2.5-vl |
| FireworksProvider | https://api.fireworks.ai/inference/v1 | FIREWORKS_API_KEY | llama-3.2, llama-3.3 |
| DeepSeekProvider | https://api.deepseek.com | DEEPSEEK_API_KEY | - |
| GeminiProvider | https://generativelanguage.googleapis.com/v1beta/openai | GEMINI_API_KEY | - |
| MoonshotProvider | https://api.moonshot.cn/v1 | MOONSHOT_API_KEY | moonshot-v1, moonshot-v1-vision |

Sources: [os_computer_use/providers.py:17-44](), [os_computer_use/providers.py:46-54](), [os_computer_use/providers.py:65-89]()

### Alias Mechanism

Many providers use an `aliases` dictionary to map shorthand model names to their full service-specific names. This allows users to refer to models using consistent, simplified names across different providers. For example, "llama-3.2" may be referenced consistently across multiple providers, even though the actual model identifier differs on each platform:

```mermaid
flowchart LR
    subgraph "Model Aliases"
        A["llama-3.2"] --> B["Llama Provider: llama-3.2-90b-vision"]
        A --> C["OpenRouter: meta-llama/llama-3.2-90b-vision-instruct"]
        A --> D["Fireworks: accounts/fireworks/models/llama-v3p2-90b-vision-instruct"]
        A --> E["Groq: llama-3.2-90b-vision-preview"]
        
        F["llama-3.3"] --> G["Llama Provider: llama-3.3-70b"]
        F --> H["Fireworks: accounts/fireworks/models/llama-v3p3-70b-instruct"]
        F --> I["Groq: llama-3.3-70b-versatile"]
    end
```

*Model Alias Mapping Across Providers*

Sources: [os_computer_use/providers.py:20](), [os_computer_use/providers.py:26-28](), [os_computer_use/providers.py:35-38](), [os_computer_use/providers.py:69-71]()

## Anthropic Provider

The system includes an implementation for Anthropic's Claude models:

```python
class AnthropicProvider(AnthropicBaseProvider):
    api_key = os.getenv("ANTHROPIC_API_KEY")
    aliases = {
        "claude-3.5-sonnet": "claude-3-5-sonnet-20241022",
        "claude-3.5-haiku": "claude-3-5-haiku-20241022",
        "claude-3-opus": "claude-3-opus-20240229",
    }
```

The `AnthropicProvider` inherits from `AnthropicBaseProvider` and uses the Anthropic API directly (not following the OpenAI specification). It defines aliases for the various Claude models, allowing users to reference them using shorter names.

Sources: [os_computer_use/providers.py:56-62]()

## Mistral Provider

Similarly, there's a Mistral provider implementation for accessing Mistral AI's models:

```python
class MistralProvider(MistralBaseProvider):
    base_url = "https://api.mistral.ai/v1"
    api_key = os.getenv("MISTRAL_API_KEY")
    aliases = {
        "mistral": "mistral-large-latest",
        "pixtral": "pixtral-large-latest",
    }
```

The `MistralProvider` inherits from `MistralBaseProvider` and connects to Mistral's API. It provides aliases for Mistral's large model and Pixtral (their vision-capable model).

Sources: [os_computer_use/providers.py:74-80]()

## Specialized Providers

In addition to the standard LLM providers, the system also includes specialized providers for specific purposes:

### OSAtlasProvider

The `OSAtlasProvider` integrates with OS-Atlas, which is a model specifically designed for operating system interaction tasks. Unlike the other providers that connect to REST APIs, this provider uses Hugging Face's Gradio client to interact with a hosted model.

```python
class OSAtlasProvider:
    """
    The OS-Atlas provider is used to make calls to OS-Atlas.
    """

    def __init__(self):
        self.client = Client(OSATLAS_HUGGINGFACE_SOURCE, hf_token=HF_TOKEN)

    def call(self, prompt, image_data):
        result = self.client.predict(
            image=handle_file(image_data),
            text_input=prompt + "\nReturn the response in the form of a bbox",
            model_id=OSATLAS_HUGGINGFACE_MODEL,
            api_name=OSATLAS_HUGGINGFACE_API,
        )
        position = extract_bbox_midpoint(result[1])
        image_url = result[2]
        logger.log(f"bbox {image_url}", "gray")
        return position
```

The OSAtlasProvider is particularly useful for grounding tasks, where it helps locate UI elements in screenshots by returning bounding box coordinates.

Sources: [os_computer_use/osatlas_provider.py:15-33]()

### ShowUIProvider

The `ShowUIProvider` is another specialized provider mentioned in the imports, though its implementation details aren't shown in the provided files. It's designed to integrate with a service or model that can help with UI-related tasks.

## Provider Integration in System

The following diagram illustrates how these providers integrate with the broader system:

```mermaid
flowchart TD
    subgraph "Agent Components"
        VM["vision_model"]
        AM["action_model"]
        GM["grounding_model"]
    end
    
    subgraph "Provider Selection"
        Config["config.py"]
    end
    
    subgraph "Provider Classes"
        OpenAI["OpenAIProvider"]
        Anthropic["AnthropicProvider"]
        Mistral["MistralProvider"]
        Groq["GroqProvider"]
        Llama["LlamaProvider"]
        OpenRouter["OpenRouterProvider"]
        Fireworks["FireworksProvider"]
        Moonshot["MoonshotProvider"]
        Gemini["GeminiProvider"]
        DeepSeek["DeepSeekProvider"]
        OSAtlas["OSAtlasProvider"]
        ShowUI["ShowUIProvider"]
    end
    
    Config --> VM
    Config --> AM
    Config --> GM
    
    VM --> OpenAI
    VM --> Anthropic
    VM --> Mistral
    VM --> Groq
    VM --> Llama
    VM --> OpenRouter
    VM --> Fireworks
    VM --> Moonshot
    VM --> Gemini
    VM --> DeepSeek
    
    AM --> OpenAI
    AM --> Anthropic
    AM --> Mistral
    AM --> Groq
    AM --> Llama
    AM --> OpenRouter
    AM --> Fireworks
    AM --> Moonshot
    AM --> Gemini
    AM --> DeepSeek
    
    GM --> OpenAI
    GM --> Anthropic
    GM --> Mistral
    GM --> Groq
    GM --> Llama
    GM --> OpenRouter
    GM --> Fireworks
    GM --> Moonshot
    GM --> Gemini
    GM --> DeepSeek
    GM --> OSAtlas
    GM --> ShowUI
```

*Provider Integration in System Architecture*

Sources: [os_computer_use/providers.py:3-9]()

## Environment Configuration

All provider implementations rely on environment variables for API keys. These are typically loaded from a `.env` file using the `python-dotenv` package:

```python
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Example of how API keys are loaded
api_key = os.getenv("PROVIDER_API_KEY")
```

To use a specific provider, you must set the corresponding environment variable in your `.env` file. For example:

```
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-...
MISTRAL_API_KEY=...
```

For more details on configuring providers and selecting models for specific tasks, see [Model Selection and Configuration](#4.3).

Sources: [os_computer_use/providers.py:1-12]()

## Provider Selection Process

At runtime, the system uses the configuration to determine which provider to use for different tasks (vision, action, grounding). The configuration specifies which model to use for each task, and the system maps this to the appropriate provider.

This flexible architecture allows the system to:
1. Use different models for different tasks (e.g., a vision-capable model for screenshot analysis and a text-only model for action planning)
2. Switch between providers based on availability, performance, or cost considerations
3. Take advantage of specialized models like OS-Atlas for specific tasks like UI element location

Sources: [os_computer_use/providers.py:1-90](), [os_computer_use/osatlas_provider.py:15-33]()

---

# Page: Model Selection and Configuration

# Model Selection and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/architecture-light.png](assets/architecture-light.png)
- [os_computer_use/config.py](os_computer_use/config.py)

</details>



This document provides guidance on selecting and configuring different Large Language Models (LLMs) for the various specialized roles within the Open Computer Use system. For information about the underlying LLM provider abstraction layer, see [LLM Provider Abstraction](#4.1), and for details on specific provider implementations, see [Provider Implementations](#4.2).

## Overview of Model Roles

The Open Computer Use system employs three specialized model roles, each responsible for a different aspect of computer operation:

```mermaid
flowchart TD
    User["User Instruction"] --> Agent["SandboxAgent"]
    Agent --> VM["vision_model"]
    Agent --> AM["action_model"]
    Agent --> GM["grounding_model"]
    
    VM --> |"Analyzes screenshots"| Screen["Screen Understanding"]
    AM --> |"Plans interactions"| Actions["Action Decisions"]
    GM --> |"Locates UI elements"| UI["UI Element Location"]
```

- **Vision Model**: Interprets screenshots of the sandbox environment, understanding visual context
- **Action Model**: Determines appropriate tools to use and plans the sequence of actions
- **Grounding Model**: Precisely locates UI elements within screenshots for accurate interactions

Sources: [os_computer_use/config.py:5-21](), [README.md:25-31]()

## Configuration System

Models are configured in the `config.py` file, which allows you to easily swap different LLM providers for each specialized role:

```mermaid
flowchart LR
    Config["config.py"] --> |"imports"| Providers["providers.py"]
    Config --> |"instantiates"| GM["grounding_model\n(OSAtlasProvider)"]
    Config --> |"instantiates"| VM["vision_model\n(OpenRouterProvider)"]
    Config --> |"instantiates"| AM["action_model\n(GroqProvider)"]
    
    GM --> SandboxAgent["SandboxAgent"]
    VM --> SandboxAgent
    AM --> SandboxAgent
    
    SandboxAgent --> |"uses for\nUI location"| GM
    SandboxAgent --> |"uses for\nscreen analysis"| VM
    SandboxAgent --> |"uses for\naction planning"| AM
```

To configure the models, edit the `config.py` file to specify which provider and model to use for each role. The system comes with several options pre-configured but commented out:

```python
# Example configuration from config.py
grounding_model = providers.OSAtlasProvider()
# grounding_model = providers.ShowUIProvider()

vision_model = providers.OpenRouterProvider("qwen-2.5-vl")
# vision_model = providers.FireworksProvider("llama-3.2")
# vision_model = providers.OpenAIProvider("gpt-4o")
# vision_model = providers.AnthropicProvider("claude-3.5-sonnet")

action_model = providers.GroqProvider("llama-3.3")
# action_model = providers.FireworksProvider("llama-3.3")
# action_model = providers.OpenAIProvider("gpt-4o")
```

Sources: [os_computer_use/config.py:1-21](), [README.md:25-31]()

## Supported Providers and Models

The following table outlines the available providers and which capabilities (vision, action, or grounding) they support:

| Provider | Models | Vision | Action | Grounding |
|----------|--------|--------|--------|-----------|
| Fireworks | Llama 3.2 | ✓ | - | - |
| | Llama 3.3 | - | ✓ | - |
| OpenRouter | Llama 3.2, Qwen-2.5-vl, others | ✓ | - | - |
| Llama API | Llama 3.2 | ✓ | - | - |
| | Llama 3.3 | - | ✓ | - |
| Groq | Llama 3.2 | ✓ | ✓ | - |
| | Llama 3.3 | - | ✓ | - |
| DeepSeek | DeepSeek | - | ✓ | - |
| Google | Gemini 2.0 Flash | ✓ | ✓ | - |
| OpenAI | GPT-4o | ✓ | ✓ | - |
| | GPT-4o mini | ✓ | ✓ | - |
| Anthropic | Claude | ✓ | ✓ | - |
| HuggingFace Spaces | OS-Atlas | - | - | ✓ |
| | ShowUI | - | - | ✓ |
| Moonshot | Moonshot models | ✓ | ✓ | - |
| Mistral AI | Pixtral | ✓ | - | - |
| | Mistral Large | - | ✓ | - |

Sources: [README.md:33-51]()

## Provider Initialization

Providers are initialized in `config.py` by importing them from `providers.py` and creating instances with appropriate model names when required:

```mermaid
classDiagram
    class "config.py" {
        +grounding_model
        +vision_model
        +action_model
    }
    
    class "LLMProvider" {
        <<abstract>>
        +generate()
        +generate_with_image()
    }
    
    class "OpenAIBaseProvider" {
        +client
        +generate()
        +generate_with_image()
    }
    
    class "AnthropicBaseProvider" {
        +client
        +generate()
        +generate_with_image()
    }
    
    class "MistralBaseProvider" {
        +client
        +generate()
        +generate_with_image()
    }
    
    class "OSAtlasProvider" {
        +client
        +generate_with_image()
    }
    
    class "ShowUIProvider" {
        +client
        +generate_with_image()
    }
    
    class "GroqProvider" {
        +model_name
        +generate()
    }
    
    class "OpenRouterProvider" {
        +model_name
        +generate()
        +generate_with_image()
    }
    
    "config.py" --> "OSAtlasProvider" : instantiates
    "config.py" --> "OpenRouterProvider" : instantiates
    "config.py" --> "GroqProvider" : instantiates
    
    LLMProvider <|-- OpenAIBaseProvider
    LLMProvider <|-- AnthropicBaseProvider
    LLMProvider <|-- MistralBaseProvider
    LLMProvider <|-- OSAtlasProvider
    LLMProvider <|-- ShowUIProvider
    
    OpenAIBaseProvider <|-- GroqProvider
    OpenAIBaseProvider <|-- OpenRouterProvider
```

Sources: [README.md:25-31](), [os_computer_use/config.py:1-21]()

## Configuration Best Practices

When selecting models for each role, consider these guidelines:

1. **Grounding Model**: The grounding model requires specific training for UI element detection.
   - OS-Atlas and ShowUI are specialized for this purpose
   - These models are optimized for precise coordinate prediction

2. **Vision Model**: Select models with strong visual understanding capabilities.
   - Multimodal models (GPT-4o, Claude, Llama 3.2, Qwen-2.5-vl) work best
   - Consider the balance between speed and accuracy

3. **Action Model**: Choose models with strong reasoning and planning capabilities.
   - Llama 3.3, GPT-4o, Claude, and Mistral Large are good choices
   - These models need to understand tool usage and generate valid JSON

4. **Provider-Specific Considerations**:
   - Cost: OpenAI and Anthropic models typically cost more but may offer better performance
   - Latency: Groq offers lower latency but may have capacity limitations
   - Open-source: Llama and other open models provide more flexibility

Sources: [README.md:33-51](), [os_computer_use/config.py:5-21]()

## API Key Configuration

Each provider requires specific API keys to be set as environment variables:

1. Create or edit the `.env` file in the project root directory
2. Add API keys for the providers you plan to use

```
# E2B API key (required)
E2B_API_KEY="your-e2b-api-key"

# Provider API keys (add only those you need)
FIREWORKS_API_KEY=...
OPENROUTER_API_KEY=...
LLAMA_API_KEY=...
GROQ_API_KEY=...
GEMINI_API_KEY=...
OPENAI_API_KEY=...
ANTHROPIC_API_KEY=...
MOONSHOT_API_KEY=...

# Required for HuggingFace Spaces (OS-Atlas, ShowUI)
HF_TOKEN=...
```

**Note**: For Hugging Face-based providers (OS-Atlas, ShowUI), the `HF_TOKEN` is required to bypass Gradio rate limits.

Sources: [README.md:87-109]()

## Configuring Custom Providers

To add a new model or provider:

1. Extend the appropriate base provider class in `providers.py`
2. Implement the required methods:
   - `generate()` for text-only processing
   - `generate_with_image()` for vision capabilities
3. Add your API key to the `.env` file
4. Configure the model in `config.py`

Consider contributing your new provider implementation back to the project via a pull request.

Sources: [README.md:53-53]()

## Model Selection Flow

The following diagram illustrates how model selection affects the system's operation:

```mermaid
flowchart TD
    Config["config.py\nModel Selection"] --> SandboxAgent["SandboxAgent"]
    
    SandboxAgent --> Task["User Task"]
    
    Task --> Screenshot["Take Screenshot"]
    Screenshot --> VisionModel["Vision Model\nAnalyze Screen Content"]
    VisionModel --> Decision["Decision Making"]
    
    Decision --> ActionModel["Action Model\nDetermine Next Action"]
    ActionModel --> ToolSelection["Select Appropriate Tool"]
    
    ToolSelection --> UIElement{"Needs UI\nElement?"}
    
    UIElement -->|"Yes"| GroundingModel["Grounding Model\nLocate UI Element"]
    UIElement -->|"No"| ExecuteAction["Execute Action\n(e.g., run_command)"]
    
    GroundingModel --> Coordinates["Get Coordinates"]
    Coordinates --> ExecuteUIAction["Execute UI Action\n(e.g., click)"]
    
    ExecuteUIAction --> Next["Continue Task"]
    ExecuteAction --> Next
```

Sources: [README.md:25-31](), [os_computer_use/config.py:5-21]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os_computer_use/logging.py](os_computer_use/logging.py)
- [os_computer_use/templates/log.html](os_computer_use/templates/log.html)
- [tests/llm_provider.py](tests/llm_provider.py)
- [tests/sandbox_agent.py](tests/sandbox_agent.py)
- [tests/test_screenshot.png](tests/test_screenshot.png)

</details>



This guide provides comprehensive documentation for developers who want to work with, extend, or contribute to the Open Computer Use system. It covers the development environment, architecture, testing methodologies, extension points, and utilities available within the codebase.

For general information about the system's purpose and functionality, see [Overview](#1). For installation instructions, see [Installation and Setup](#1.2).

## Development Environment

### Local Setup

To set up the development environment:

1. Clone the repository: `git clone https://github.com/e2b-dev/open-computer-use`
2. Install dependencies: `pip install -e .` (or relevant package installation)
3. Configure environment variables (see [Configuration](#1.3))

### Key Dependencies

The system has several key dependencies:

| Dependency      | Purpose |
|-----------------|---------|
| e2b-desktop     | Provides the sandbox environment |
| openai, anthropic, etc. | LLM provider APIs |
| pywebview      | Browser/VNC client interface |
| pillow         | Image processing |
| ffmpeg         | Streaming service |

## System Architecture

The Open Computer Use system follows a modular architecture with several key components that interact to provide a secure cloud Linux computer controlled by LLMs.

### Core Architecture

```mermaid
graph TD
    subgraph "Main Application Flow"
        Main["main.py"] --> SandboxAgent["SandboxAgent"]
        Main --> Sandbox["E2B Sandbox"]
        Main --> Browser["Browser/VNC Client"]
        
        SandboxAgent --> Sandbox
        Sandbox --> Stream["Streaming Service"]
        Stream --> Browser
    end
    
    subgraph "AI Components"
        SandboxAgent --> VisionModel["vision_model"]
        SandboxAgent --> ActionModel["action_model"]
        SandboxAgent --> GroundingModel["grounding_model"]
        
        VisionModel --> LLMProviders["LLM Providers"]
        ActionModel --> LLMProviders
        GroundingModel --> LLMProviders
    end
    
    subgraph "Configuration"
        Config["config.py"] --> VisionModel
        Config --> ActionModel
        Config --> GroundingModel
    end
```

Sources: 
- System Architecture Overview diagrams
- `tests/sandbox_agent.py`
- `tests/llm_provider.py`

### Agent and Tools

```mermaid
graph TD
    subgraph "SandboxAgent Components"
        SandboxAgent["SandboxAgent"] --> Tools["Tools"]
        SandboxAgent --> Models["Models"]
        SandboxAgent --> History["Message History"]
        
        Tools --> Click["click"]
        Tools --> DoubleClick["double_click"]
        Tools --> TypeText["type_text"]
        Tools --> RunCommand["run_command"]
        Tools --> Screenshot["screenshot"]
        
        Models --> GroundingModel["grounding_model"]
        Models --> VisionModel["vision_model"]
        Models --> ActionModel["action_model"]
    end
    
    subgraph "Sandbox Interaction"
        SandboxAgent --> Sandbox["Sandbox"]
        Sandbox --> ScreenOutput["Screen Output"]
        Sandbox --> CommandExecution["Command Execution"]
    end
```

Sources:
- System Architecture Overview diagrams
- `tests/sandbox_agent.py`

### LLM Provider System

```mermaid
graph TD
    subgraph "Provider Hierarchy"
        LLMProvider["LLMProvider"] --> OpenAIBase["OpenAIBaseProvider"]
        LLMProvider --> AnthropicBase["AnthropicBaseProvider"]
        LLMProvider --> MistralBase["MistralBaseProvider"]
        
        OpenAIBase --> OpenAI["OpenAIProvider"]
        OpenAIBase --> Groq["GroqProvider"]
        OpenAIBase --> Fireworks["FireworksProvider"]
        
        AnthropicBase --> Anthropic["AnthropicProvider"]
        MistralBase --> Mistral["MistralProvider"]
        
        LLMProvider --> OSAtlas["OSAtlasProvider"]
    end
    
    subgraph "Configuration"
        Config["config.py"] --> LLMProvider
    end
```

Sources:
- System Architecture Overview diagrams
- `tests/llm_provider.py`

## Testing

The system provides test utilities to validate functionality of individual components and their integration.

### Testing LLM Providers

The `tests/llm_provider.py` file demonstrates how to test different LLM providers:

```python
# Example of testing an LLM provider
from os_computer_use.providers import AnthropicProvider
from os_computer_use.llm_provider import Message

# Define test message
message = Message("What is the capital of France?", role="user")

# Initialize provider and call
provider = AnthropicProvider("claude-3-opus")
response = provider.call([message])
```

The test file shows how to:
1. Test basic text completion
2. Test vision capabilities with images
3. Test tool calling functionality

Sources:
- `tests/llm_provider.py`

### Testing SandboxAgent

The `tests/sandbox_agent.py` file shows how to test the SandboxAgent using a mock sandbox:

```mermaid
graph TD
    Test["test script"] --> MockSandbox["MockSandbox"]
    Test --> SandboxAgent["SandboxAgent"]
    SandboxAgent --> MockSandbox
    MockSandbox --> Screenshot["Static Screenshot"]
    MockSandbox --> CommandOutput["Mock Command Output"]
```

The mock sandbox provides:
- Static screenshots for visual analysis
- Simulated command execution
- Configurable timeout settings

Sources:
- `tests/sandbox_agent.py`

## Extending the System

The system is designed to be extensible in several ways:

### Adding New LLM Providers

To add a new LLM provider:

1. Identify the appropriate base class to extend:
   - `OpenAIBaseProvider` for OpenAI-compatible APIs
   - `AnthropicBaseProvider` for Anthropic-compatible APIs
   - `MistralBaseProvider` for Mistral-compatible APIs
   - `LLMProvider` for custom implementations

2. Implement the required methods:
   - `_call`: Core method for calling the model
   - `_format_messages`: Format messages for the provider
   - `_parse_response`: Parse the provider's response

3. Register the provider in the configuration

Example structure for a new provider:

```python
from os_computer_use.llm_provider import LLMProvider

class NewProvider(LLMProvider):
    def __init__(self, model_name, **kwargs):
        super().__init__(model_name, **kwargs)
        # Provider-specific initialization
        
    def _call(self, messages, tools=None):
        # Implement the API call
        
    def _format_messages(self, messages):
        # Format messages for this provider
        
    def _parse_response(self, response, tools=None):
        # Parse response from this provider
```

Sources:
- System Architecture Overview diagrams
- `tests/llm_provider.py`

### Adding New Agent Tools

To add a new tool to the SandboxAgent:

1. Define the tool interface:
   ```python
   tool = {
       "name": "new_tool",
       "description": "Description of the new tool",
       "params": {
           "param1": "Description of parameter 1",
           "param2": "Description of parameter 2"
       }
   }
   ```

2. Implement the tool function in the SandboxAgent class
3. Register the tool with the ActionModel

Sources:
- `tests/llm_provider.py`
- System Architecture Overview diagrams

## Utilities and Helpers

### Logging System

The system includes a custom logging utility (`os_computer_use/logging.py`) that provides:

- Color-coded console output
- HTML log file generation
- Clean formatting for readability

Example usage:

```python
from os_computer_use.logging import logger

# Log a message with default color (black)
logger.log("This is a regular message")

# Log a message with a specific color
logger.log("This is an error message", color="red")

# Log a message to the file only (no console output)
logger.log("Background information", color="gray", print=False)
```

The logger supports the following colors:
- black
- red
- green
- yellow
- blue
- magenta
- cyan
- white
- gray

Log files are generated using an HTML template (`os_computer_use/templates/log.html`) for improved readability.

Sources:
- `os_computer_use/logging.py`
- `os_computer_use/templates/log.html`

## Best Practices

### Development Workflow

1. **Branch Management**:
   - Create feature branches for new development
   - Use pull requests for code review
   - Merge to main only after tests pass

2. **Testing**:
   - Write unit tests for new components
   - Use mock objects for external dependencies
   - Validate both success and failure cases

3. **Documentation**:
   - Document public API methods
   - Update relevant wiki pages
   - Include examples for complex functionality

### Code Style

Follow these guidelines for code style:

- Use PEP 8 conventions for Python code
- Use meaningful variable and function names
- Keep functions focused on a single responsibility
- Add type hints where appropriate

## Troubleshooting

### Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| Sandbox connection failures | Check network configuration and firewall settings |
| LLM API errors | Verify API keys and rate limits |
| Display streaming issues | Check FFMPEG installation and configuration |
| Slow performance | Optimize image resolution and LLM prompt size |

### Debug Mode

Enable debug mode for more verbose logging:

```python
# Enable debug mode
import os
os.environ["DEBUG"] = "1"

# Then start the application
```

For specific subsystem debugging, refer to the relevant configuration options in [Configuration](#1.3).

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/llm_provider.py](tests/llm_provider.py)
- [tests/sandbox_agent.py](tests/sandbox_agent.py)
- [tests/test_screenshot.png](tests/test_screenshot.png)

</details>



This document outlines the testing framework and methodologies used in the Open Computer Use project. It covers testing for various components including LLM providers and the SandboxAgent, with instruction on how to run existing tests and implement new ones. For information about extending the system with new functionality, see [Extending the System](#5.2).

## Testing Overview

The Open Computer Use project employs a combination of unit testing and component testing to ensure functionality of its core components. Testing primarily focuses on:

1. Verifying LLM provider integrations
2. Testing SandboxAgent functionality
3. Validating the tools and interactions with the sandbox environment

```mermaid
graph TD
    subgraph "Testing Architecture"
        TestRunner["Test Runner"]
        TestFixtures["Test Fixtures"]
        MockSandbox["MockSandbox"]
        TestScreenshots["Test Screenshots"]
        
        TestRunner --> LLMProviderTests["LLM Provider Tests"]
        TestRunner --> SandboxAgentTests["SandboxAgent Tests"]
        
        TestFixtures --> TestScreenshots
        MockSandbox --> TestScreenshots
        
        LLMProviderTests --> ProviderImplementations["Provider Implementations"]
        SandboxAgentTests --> MockSandbox
    end
    
    subgraph "System Components"
        ProviderImplementations --> RealProviders["Real LLM Providers"]
        SandboxAgent["SandboxAgent"] --> RealSandbox["Real E2B Sandbox"]
    end
```

Sources: [tests/llm_provider.py](), [tests/sandbox_agent.py]()

## Test Components

### LLM Provider Testing

The system tests multiple LLM providers to ensure they function correctly with both text-only and vision-based prompts. Tests verify:

1. Basic text completion functionality
2. Tool call handling
3. Image/screenshot analysis

```mermaid
sequenceDiagram
    participant Test as "LLM Provider Test"
    participant Provider as "LLM Provider"
    participant APIService as "External LLM API"
    
    Test->>Test: Load test screenshot
    Test->>Test: Create test messages
    
    Note over Test,Provider: Test Vision Capabilities
    Test->>Provider: call(vision_messages)
    Provider->>APIService: Send vision prompt with image
    APIService-->>Provider: Vision analysis response
    Provider-->>Test: Return analysis results
    
    Note over Test,Provider: Test Tool Calls
    Test->>Provider: call(toolcall_messages, tools)
    Provider->>APIService: Send tool+vision prompt
    APIService-->>Provider: Tool call response
    Provider-->>Test: Return [response, tool_calls]
    
    Note over Test,Provider: Test Text-Only (for non-vision models)
    Test->>Provider: call(text_messages)
    Provider->>APIService: Send text prompt
    APIService-->>Provider: Text response
    Provider-->>Test: Return text results
```

The LLM provider tests [tests/llm_provider.py]() verify functionality across different provider implementations including:

- OpenAI (GPT-4o)
- Anthropic (Claude 3 Opus)
- Groq (Llama 3.2)
- Fireworks (Llama 3.2)
- Mistral (Pixtral and Mistral Large)

Each provider is tested with standardized messages to ensure consistent behavior across implementations.

Sources: [tests/llm_provider.py:1-7](), [tests/llm_provider.py:48-83]()

#### Test Messages and Tools

The provider tests use two primary test cases:

1. **Vision analysis**: Simple prompts asking the model to describe what it sees in a test image
2. **Tool call execution**: Prompts instructing the model to use tools to interact with what it sees

```
Test Messages Structure:
- Vision messages: Prompt + test screenshot binary data
- Tool call messages: Instruction with screenshot
- Text-only messages: Plain text prompts
```

A simple `tools` dictionary is defined with a `click_item` tool to test tool call functionality:

| Tool Name | Description | Parameters |
|-----------|-------------|------------|
| click_item | Click on an item on the screen | description: Description of the item to click on |

Sources: [tests/llm_provider.py:11-16](), [tests/llm_provider.py:27-46](), [tests/llm_provider.py:20-23]()

### SandboxAgent Testing

The SandboxAgent is tested using a mock sandbox implementation that simulates the real E2B sandbox environment. This allows testing the agent's decision-making process without requiring a real sandbox instance.

```mermaid
classDiagram
    class MockSandbox {
        +timeout: int
        +commands: self
        +screenshot()
        +run(command, timeout, background)
        +set_timeout(timeout)
    }
    
    class MockResult {
        +stdout: string
        +stderr: string
    }
    
    class SandboxAgent {
        +run(instruction)
    }
    
    MockSandbox --> MockResult : creates
    SandboxAgent --> MockSandbox : uses
```

The `MockSandbox` class provides simplified implementations of key sandbox methods:

- `screenshot()`: Returns a test image to simulate taking a screenshot of the sandbox environment
- `run()`: Simulates running a command in the sandbox and returns a `MockResult` object
- `set_timeout()`: Sets a mock timeout value

Testing the SandboxAgent verifies that it can properly interact with the sandbox environment and process instructions using the configured LLM models.

Sources: [tests/sandbox_agent.py:4-23](), [tests/sandbox_agent.py:26-34]()

## Running Tests

To run the tests, execute the test files directly:

```
# Test LLM providers
python tests/llm_provider.py

# Test SandboxAgent
python tests/sandbox_agent.py
```

The LLM provider tests will output the results from each provider for both vision and tool call scenarios, allowing you to compare the responses across different models.

The SandboxAgent test runs a simple instruction ("Open the Firefox browser") to verify that the agent can process instructions and interact with the mock sandbox.

Sources: [tests/llm_provider.py:49-83](), [tests/sandbox_agent.py:26-34]()

## Test Data

### Test Screenshots

The tests use a static test screenshot stored in the repository at `./tests/test_screenshot.png`. This screenshot is used for:

1. Testing vision capabilities of LLM providers
2. Testing the SandboxAgent's ability to analyze the screen and determine actions

Both test files load this screenshot in a similar way:

```python
# In llm_provider.py
def screenshot():
    with open("./tests/test_screenshot.png", "rb") as f:
        return f.read()

# In sandbox_agent.py (MockSandbox implementation)
def screenshot(self):
    with open("./tests/test_screenshot.png", "rb") as f:
        return f.read()
```

Sources: [tests/llm_provider.py:20-23](), [tests/sandbox_agent.py:10-12]()

## Writing New Tests

When extending the system with new functionality, you should add appropriate tests. Here are some guidelines:

### Testing New LLM Providers

1. Add the new provider to the imports in `tests/llm_provider.py`
2. Create an instance of the provider with an appropriate model
3. Test the provider with both vision messages and tool call messages
4. Compare the results with other providers to ensure consistency

### Testing SandboxAgent Enhancements

1. Extend the `MockSandbox` class as needed to support new functionality
2. Create test cases that exercise the new capabilities
3. Verify that the agent correctly uses the enhanced sandbox functionality

### Testing New Tools

1. Add the new tool to the `tools` dictionary in `tests/llm_provider.py`
2. Create test messages that would trigger the use of the new tool
3. Verify that LLM providers correctly generate tool calls for the new tool

## Testing Best Practices

- **Isolated tests**: Each test should run independently without relying on state from other tests
- **Comprehensive mocking**: Mock external dependencies to ensure tests run consistently
- **Test both success and failure paths**: Verify that error handling works correctly
- **Keep test data in the repository**: Ensure test fixtures are available to all developers
- **Document test scenarios**: Make it clear what each test is verifying

By following these practices, you can ensure that the Open Computer Use system remains robust as new features are added.

---

# Page: Extending the System

# Extending the System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os_computer_use/config.py](os_computer_use/config.py)
- [os_computer_use/llm_provider.py](os_computer_use/llm_provider.py)
- [os_computer_use/providers.py](os_computer_use/providers.py)

</details>



This document provides a technical guide for developers who wish to extend the Open Computer Use system with new functionality. It focuses specifically on adding new LLM providers, configuring model selection, and extending the agent's capabilities. For information about testing your extensions, see [Testing](#5.1).

## Provider Architecture

The Open Computer Use system employs a pluggable provider architecture that allows for easy integration of different LLM services. This architecture is built around a base `LLMProvider` class that defines the common interface, with specialized base classes for different API types.

```mermaid
classDiagram
    class LLMProvider {
        +model
        +aliases
        +base_url
        +api_key
        +client
        +__init__(model)
        +create_client()
        +create_function_schema(definitions)
        +create_function_def(name, details, properties, required)
        +create_tool_call(name, parameters)
        +wrap_block(block)
        +transform_message(message)
        +create_image_block(image_data)
        +completion(messages, **kwargs)
        +call(messages, functions)
    }
    
    class OpenAIBaseProvider {
        +create_client()
        +create_function_def(name, details, properties, required)
        +create_image_block(image_data)
        +call(messages, functions)
    }
    
    class AnthropicBaseProvider {
        +create_client()
        +create_function_def(name, details, properties, required)
        +create_image_block(base64_image)
        +call(messages, functions)
    }
    
    class MistralBaseProvider {
        +create_function_def(name, details, properties, required)
        +call(messages, functions)
    }
    
    LLMProvider <|-- OpenAIBaseProvider
    LLMProvider <|-- AnthropicBaseProvider
    OpenAIBaseProvider <|-- MistralBaseProvider
    
    OpenAIBaseProvider <|-- "OpenAIProvider"
    OpenAIBaseProvider <|-- "GroqProvider"
    OpenAIBaseProvider <|-- "FireworksProvider"
    OpenAIBaseProvider <|-- "OpenRouterProvider"
    OpenAIBaseProvider <|-- "LlamaProvider"
    OpenAIBaseProvider <|-- "MoonshotProvider"
    OpenAIBaseProvider <|-- "GeminiProvider"
    OpenAIBaseProvider <|-- "DeepSeekProvider"
    
    AnthropicBaseProvider <|-- "AnthropicProvider"
    MistralBaseProvider <|-- "MistralProvider"
    
    LLMProvider <|-- "OSAtlasProvider"
    LLMProvider <|-- "ShowUIProvider"
```

Sources: [os_computer_use/llm_provider.py:27-247](). [os_computer_use/providers.py:1-90]()

This architecture consists of:

1. **Base Provider Class (`LLMProvider`)**: Defines the common interface and functionality for all providers, including handling messages, tool calls, and image processing.

2. **API-Specific Base Classes**:
   - `OpenAIBaseProvider`: For OpenAI-compatible APIs (most providers)
   - `AnthropicBaseProvider`: For Anthropic's Claude models
   - `MistralBaseProvider`: Extends OpenAI base with Mistral-specific adjustments

3. **Provider Implementations**: Concrete classes implementing specific vendor APIs, setting appropriate base URLs and handling authentication.

## Adding a New LLM Provider

### Implementation Process

To add a new LLM provider to the system, you'll need to:

1. Determine which base class to extend based on the API format
2. Create a new provider class in `providers.py`
3. Configure the environment variable for the API key
4. Update model aliases if needed
5. Configure the provider in `config.py`

### Provider Implementation Example

Here's the typical structure for implementing a new provider:

```mermaid
flowchart TD
    A["Identify API Format"] --> B["Select Base Provider Class"]
    B --> C["Create Provider Class in providers.py"]
    C --> D["Define base_url and api_key"]
    D --> E["Add model aliases (optional)"]
    E --> F["Test Provider"]
    F --> G["Add to config.py"]
```

Sources: [os_computer_use/providers.py:17-89]()

Let's examine the implementation of a typical provider:

1. **Determine API Format**: Most modern LLM APIs use the OpenAI-compatible format, so typically you'll extend `OpenAIBaseProvider`.

2. **Create Provider Class**: Add a new class to `providers.py` that inherits from the appropriate base provider.

3. **Configure Base URL and API Key**: Set the API endpoint and retrieve the API key from environment variables.

4. **Define Model Aliases**: Map user-friendly model names to the provider's actual model identifiers.

5. **Test and Configure**: Add the provider to `config.py` for use in the system.

### Template for New Provider

When implementing a new provider that uses the OpenAI-compatible API format:

```python
class NewProvider(OpenAIBaseProvider):
    base_url = "https://api.newprovider.ai/v1"
    api_key = os.getenv("NEWPROVIDER_API_KEY")
    aliases = {
        "model-alias": "provider-specific-model-id",
    }
```

For providers with different API formats, you might need to override additional methods from the base class.

## Provider Configuration

The system uses three specialized models for different functions, configured in `config.py`:

1. **Vision Model**: Analyzes screenshots of the sandbox environment
2. **Action Model**: Determines which actions to take based on the analysis
3. **Grounding Model**: Locates UI elements in screenshots

```mermaid
graph TD
    subgraph "config.py"
        vision["vision_model = providers.OpenRouterProvider('qwen-2.5-vl')"]
        action["action_model = providers.GroqProvider('llama-3.3')"]
        grounding["grounding_model = providers.OSAtlasProvider()"]
    end
    
    subgraph "SandboxAgent"
        agent["SandboxAgent"]
    end
    
    vision --> agent
    action --> agent
    grounding --> agent
    
    subgraph "Model Providers"
        OpenRouter["OpenRouterProvider"]
        Groq["GroqProvider"]
        OSAtlas["OSAtlasProvider"]
    end
    
    vision --> OpenRouter
    action --> Groq
    grounding --> OSAtlas
```

Sources: [os_computer_use/config.py:1-21]()

To configure your new provider in the system:

1. Uncomment or add a new line in `config.py` to use your provider:
   ```python
   vision_model = providers.NewProvider("model-name")
   ```

2. Ensure the corresponding environment variable for the API key is set.

3. If using a model alias, make sure it's defined in your provider's `aliases` dictionary.

## Extending Provider Capabilities

### Customizing Function and Tool Calling

LLM providers often have different ways of implementing function/tool calling. When extending a provider, you may need to customize the following methods:

1. **`create_function_def`**: Transforms function definitions into the format expected by the LLM API.
2. **`create_image_block`**: Handles image data transformation for vision models.
3. **`call`**: Processes the completion responses and extracts tool calls.

For example, the `AnthropicBaseProvider` implements these methods differently from the `OpenAIBaseProvider` to accommodate Claude's API format:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Agent as "SandboxAgent"
    participant Provider as "LLM Provider"
    participant API as "LLM API"
    
    App->>Agent: run(instruction)
    Agent->>Provider: call(messages, functions)
    Provider->>Provider: create_function_schema(functions)
    Provider->>Provider: transform_message(message)
    Provider->>API: completion(messages, tools)
    API-->>Provider: response
    Provider->>Provider: parse tool_calls
    Provider-->>Agent: content, tool_calls
```

Sources: [os_computer_use/llm_provider.py:138-227]()

### Adding Support for New Media Types

If your provider needs to handle additional media types (beyond images), you may need to:

1. Extend the `wrap_block` method to handle the new media type
2. Implement a type-specific method (similar to `create_image_block`)
3. Modify the `transform_message` method if necessary

## Environment Configuration

LLM providers require API keys, which should be managed securely using environment variables. The system uses the `dotenv` package to load these from a `.env` file.

To add a new provider's API key:

1. Add a line to your `.env` file:
   ```
   NEWPROVIDER_API_KEY=your_api_key_here
   ```

2. Reference it in your provider implementation:
   ```python
   api_key = os.getenv("NEWPROVIDER_API_KEY")
   ```

This keeps sensitive credentials out of source code.

## Advanced Extension: Creating a Custom Provider Base Class

If you need to integrate with an LLM service that uses a completely different API format, you might need to create a new base provider class:

```mermaid
flowchart TD
    A["Implement LLMProvider Interface"] --> B["Create Custom Base Provider"]
    B --> C["Implement create_client()"]
    C --> D["Implement function/tool handling"]
    D --> E["Implement response parsing"]
    E --> F["Create Concrete Provider Classes"]
```

Sources: [os_computer_use/llm_provider.py:27-101]()

When implementing a custom base provider:

1. Inherit directly from `LLMProvider`
2. Implement all required methods, focusing on:
   - `create_client()`: Initialize the API client
   - `create_function_def()`: Format function definitions
   - `create_image_block()`: Handle image data
   - `call()`: Process messages and parse responses

The base provider should handle the API-specific details while maintaining the common interface expected by the system.

## Best Practices for Extension

1. **Maintain Interface Compatibility**: Ensure your provider implements all required methods with the same signatures.

2. **Handle Errors Gracefully**: Account for API-specific errors and translate them to a common format.

3. **Test Thoroughly**: Verify your provider works with different types of inputs, including text, images, and function calls.

4. **Document Model Capabilities**: Clearly document which features each model supports (vision, function calling, etc.).

5. **Consider Performance**: If the provider has unique performance characteristics, document them and consider implementing optimizations.

## Summary

The Open Computer Use system's provider architecture is designed for extensibility, allowing you to integrate new LLM providers with minimal code changes. By following the patterns established in the existing providers, you can add support for new LLM services and models, enhancing the system's capabilities while maintaining a consistent interface.

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os_computer_use/logging.py](os_computer_use/logging.py)
- [os_computer_use/templates/log.html](os_computer_use/templates/log.html)

</details>



This page documents the utility functions and helper classes that support the Open Computer Use system. These components provide common functionality used across multiple parts of the codebase, enhancing code reusability and maintainability. Utilities are generally not part of the core business logic but provide essential supporting services.

## Logging System

The system includes a custom logging utility that provides colored output for both terminal display and HTML log file generation. This provides better visibility and organization of system events during development and debugging.

### Logger Class

The `Logger` class in `logging.py` implements a dual-output logging system that:

1. Prints colored messages to the terminal using ANSI color codes
2. Stores log entries for export to HTML files with styled formatting
3. Maintains a complete log history throughout a session

```mermaid
classDiagram
    class Logger {
        +List logs
        +String log_file
        +String log_file_template
        +Dictionary color_map
        +Dictionary css_color_map
        +print_colored(message, color)
        +write_log_file(logs, filepath)
        +log(text, color, print)
    }
    
    class "Global logger instance" {
    }
    
    Logger -- "Global logger instance" : creates
```

Sources: [os_computer_use/logging.py:4-86]()

### Key Methods

The `Logger` class provides several methods for managing logs:

- **print_colored**: Outputs colored text to the terminal using ANSI escape codes
- **write_log_file**: Generates an HTML log file from stored log entries
- **log**: The main interface that both displays and stores log messages

The class automatically loads an HTML template from the templates directory when initialized.

Sources: [os_computer_use/logging.py:48-82]()

### Color Coding System

The logging system supports multiple colors to visually categorize different types of messages:

```mermaid
graph TD
    Logger["Logger"] --> ColorMaps["Color Mapping Systems"]
    ColorMaps --> TerminalColors["Terminal Colors (ANSI)"]
    ColorMaps --> HTMLColors["HTML Colors (CSS)"]
    
    TerminalColors --> A["black (30)"]
    TerminalColors --> B["red (31)"]
    TerminalColors --> C["green (32)"]
    TerminalColors --> D["yellow (33)"]
    TerminalColors --> E["blue (34)"]
    TerminalColors --> F["magenta (35)"]
    TerminalColors --> G["cyan (36)"]
    TerminalColors --> H["white (37)"]
    TerminalColors --> I["gray (37;2)"]
    
    HTMLColors --> HTML_A["black (#000000)"]
    HTMLColors --> HTML_B["red (#8B0000)"]
    HTMLColors --> HTML_C["green (#006400)"]
    HTMLColors --> HTML_D["yellow (#8B8B00)"]
    HTMLColors --> HTML_E["blue (#00008B)"]
    HTMLColors --> HTML_F["magenta (#8B008B)"]
    HTMLColors --> HTML_G["cyan (#008B8B)"]
    HTMLColors --> HTML_H["white (#CCCCCC)"]
    HTMLColors --> HTML_I["gray (#666666)"]
```

Sources: [os_computer_use/logging.py:7-31]()

### HTML Log Generation

The Logger converts stored log entries into styled HTML documents using a template located at `templates/log.html`. This provides a persistent, visually organized record of system events that can be viewed in any web browser.

Key features of the HTML logs include:
- Responsive design with maximum width constraints
- Consistent styling for different message types
- Color-coded entries matching terminal output

Sources: [os_computer_use/templates/log.html:1-27]()

## System Integration

The logging system integrates with other components through a global `logger` instance that's created at module import time.

```mermaid
graph TD
    Main["main.py"] --> Logger["logger instance"]
    SandboxAgent["SandboxAgent"] --> Logger
    VisionModel["Vision Model"] --> Logger
    ActionModel["Action Model"] --> Logger
    GroundingModel["Grounding Model"] --> Logger
    
    Logger --> Terminal["Terminal Output"]
    Logger --> HTMLLog["HTML Log File"]
    
    HTMLLog --> LogTemplate["log.html template"]
```

Sources: [os_computer_use/logging.py:85-86]()

## Usage Examples

The Logger can be used throughout the codebase to provide informative, color-coded output:

| Method | Description | Example Usage |
|--------|-------------|---------------|
| `logger.log(text, color, print)` | Main logging method | `logger.log("Starting sandbox", "green")` |
| `logger.print_colored(message, color)` | Terminal-only logging | `logger.print_colored("Error detected", "red")` |
| `logger.write_log_file(logs, filepath)` | Manual log file generation | `logger.write_log_file(logger.logs, "session_log.html")` |

When using the log method:
- `text`: The message to log
- `color`: Optional color name from the color map (default: "black")
- `print`: Boolean to control terminal output (default: True)

Sources: [os_computer_use/logging.py:74-82]()

## Log File Format

The HTML log file uses a simple template with CSS styling to display log messages in a readable format. Each log entry is rendered as a paragraph tag with custom styling based on its associated color.

The template provides:
- A consistent header ("Computer Use Log")
- Styled paragraphs for each log entry
- Responsive layout for various screen sizes
- Custom font styling for readability

Sources: [os_computer_use/templates/log.html:1-27]()

## Future Extensibility

The utility system is designed to be extensible. New utilities and helpers can be added to support additional functionality as the system grows. The logging system itself could be extended to support:

- Log levels (DEBUG, INFO, WARNING, ERROR)
- Log filtering
- Additional output formats
- Integration with standard Python logging

Sources: [os_computer_use/logging.py:4-86]()

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/architecture-light.png](assets/architecture-light.png)

</details>



This document provides essential information about the licensing terms, legal considerations, and compliance requirements for the Open Computer Use project. It covers the project's license, third-party dependencies, API usage considerations, and important disclaimers.

## Project License

The Open Computer Use project is licensed under the Apache License, Version 2.0 (Apache 2.0). This is a permissive open-source license that allows for free use, modification, and distribution of the software, subject to certain conditions.

```mermaid
flowchart TD
    subgraph "Apache License 2.0 - Key Components"
        A["License Grant"] --> B["Copyright License"]
        A --> C["Patent License"]
        D["Conditions"] --> E["Attribution"]
        D --> F["Modification Notice"]
        D --> G["License Copy"]
        H["Limitations"] --> I["Trademark Use"]
        H --> J["Liability"]
        H --> K["Warranty"]
    end
```

Sources: [LICENSE:1-201]()

### License Terms Summary

The Apache License 2.0 grants the following permissions:

- **Use**: You can freely use the software for any purpose
- **Modification**: You can modify the software
- **Distribution**: You can distribute the original or modified versions
- **Patent Rights**: Contributors grant patent rights for their contributions

The license requires that you:

- Include a copy of the license when redistributing the software
- Clearly mark any changes you make to the files
- Preserve copyright notices and attributions

The license explicitly does not grant:

- Trademark rights to use the names of contributors
- Any warranty or guarantee for the software

The full text of the license can be found in the [LICENSE]() file in the project repository.

Sources: [LICENSE:1-201]()

## Copyright Information

The Open Computer Use project is copyrighted by FoundryLabs, Inc. as stated in the license file:

```
Copyright 2024 FoundryLabs, Inc.
```

Sources: [LICENSE:189-189]()

## Third-Party Dependencies and Services

The Open Computer Use project relies on several third-party components and services, each with its own licensing terms. When using this project, you must comply with both the Open Computer Use license and the licenses of all dependencies.

### Key External Services

```mermaid
graph TD
    subgraph "External Services"
        E2B["E2B Desktop Sandbox"] 
        LLM["LLM Providers"]
    end
    
    subgraph "LLM Providers"
        OpenAI["OpenAI"]
        Anthropic["Anthropic"]
        Google["Google Gemini"]
        Fireworks["Fireworks"]
        Groq["Groq"]
        Mistral["Mistral AI"]
        OR["OpenRouter"]
        HF["HuggingFace Spaces"]
        MS["Moonshot"]
        DS["DeepSeek"]
        Llama["Llama API"]
    end
    
    User --> E2B
    User --> LLM
```

Sources: [README.md:9-11](), [README.md:35-51]()

### Software Dependencies

The project depends on several software libraries and tools, including:

- Python 3.10 or later
- Poetry (package management)
- FFmpeg (media processing)
- Various Python packages specified in the project configuration

Each of these dependencies is subject to its own license terms, which must be respected when using, modifying, or distributing the Open Computer Use project.

Sources: [README.md:59-60](), [README.md:68-69]()

## API Usage Considerations

The Open Computer Use project integrates with multiple external APIs, and proper legal use of these APIs requires adherence to their respective terms of service.

```mermaid
flowchart TD
    subgraph "API Key Usage Flow"
        Config["Configuration (.env file)"] --> KeyStorage["API Key Storage"]
        KeyStorage --> APIClient["API Client"]
        APIClient --> Provider["LLM Provider"]
        Provider --> Service["External Service"]
    end
```

Sources: [README.md:88-108]()

### API Key Requirements

The following API keys may be required depending on your configuration:

| API Provider | Environment Variable | Required For |
|--------------|----------------------|-------------|
| E2B | E2B_API_KEY | Core sandbox functionality |
| Fireworks | FIREWORKS_API_KEY | Llama models |
| OpenRouter | OPENROUTER_API_KEY | Various LLM models |
| Llama API | LLAMA_API_KEY | Llama models |
| Groq | GROQ_API_KEY | Llama models |
| Google | GEMINI_API_KEY | Gemini models |
| OpenAI | OPENAI_API_KEY | GPT models |
| Anthropic | ANTHROPIC_API_KEY | Claude models |
| Moonshot | MOONSHOT_API_KEY | Moonshot models |
| Hugging Face | HF_TOKEN | Gradio rate limit bypass |

Sources: [README.md:88-108]()

### Terms of Service Compliance

When using these APIs, you must comply with each provider's terms of service, which typically include:

1. Usage limitations and rate limits
2. Content policies regarding generated outputs
3. Data handling and privacy requirements
4. Billing and payment terms
5. Intellectual property considerations for model outputs

It is your responsibility to review and comply with the current terms of service for each API provider you use with the Open Computer Use project.

## Contributions and Licensing

When contributing to the Open Computer Use project, your contributions are subject to the same Apache License 2.0 terms as the original code. As specified in the license:

> Unless You explicitly state otherwise, any Contribution intentionally submitted for inclusion in the Work by You to the Licensor shall be under the terms and conditions of this License, without any additional terms or conditions.

This means that by submitting contributions (such as pull requests), you agree to license your contributions under the Apache License 2.0.

Sources: [LICENSE:130-135]()

```mermaid
sequenceDiagram
    participant Contributor
    participant Project as "Open Computer Use Project"
    participant License as "Apache License 2.0"
    
    Contributor->>Project: Submit contribution
    Note over Contributor,Project: Implicit license grant
    Project->>License: Contribution falls under license
    License-->>Contributor: Grants rights to others
    License-->>Project: Maintains consistent licensing
```

Sources: [LICENSE:130-135](), [README.md:53-53]()

## Disclaimer and Limitations of Liability

As stated in the Apache License 2.0, the Open Computer Use project is provided "AS IS" without warranties of any kind. Key disclaimers include:

### No Warranty

The software is provided without warranties or conditions of:
- Title
- Non-infringement
- Merchantability
- Fitness for a particular purpose

### Limitation of Liability

Contributors are not liable for damages arising from the use of the software, including:
- Direct, indirect, special, incidental, or consequential damages
- Loss of goodwill
- Work stoppage
- Computer failure or malfunction
- Any other commercial damages or losses

Users of the Open Computer Use project assume all risks associated with its use.

Sources: [LICENSE:143-163]()

## Legal Considerations for Automated Computer Use

When using the Open Computer Use system to automate computer interactions, be aware of potential legal considerations:

1. **Website Terms of Service**: Automated access to websites may violate terms of service
2. **Data Privacy**: Processing of data through LLMs may be subject to data protection regulations
3. **Content Generation**: Generated content may have intellectual property implications
4. **Security and Access**: Automated systems should not circumvent security measures

## Additional Resources

For information about system configuration, refer to [Configuration](#1.3).

For details about LLM integration, see [LLM Integration](#4).

For developer guidelines on extending the system, refer to [Developer Guide](#5).