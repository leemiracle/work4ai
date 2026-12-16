<!-- source: DeepWiki mcp.deepwiki.com · repo e2b-dev/open-computer-use · page 1 Overview · fetched 2026-11-13 -->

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

