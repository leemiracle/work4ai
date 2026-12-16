<!-- source: DeepWiki mcp.deepwiki.com · repo OthersideAI/self-operating-computer · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [readme/key.png](readme/key.png)
- [requirements.txt](requirements.txt)

</details>



The Self-Operating Computer Framework is a system designed to enable multimodal AI models to autonomously operate a computer through visual perception and control of input devices. By using the same inputs (screen view) and outputs (mouse and keyboard actions) as a human operator, the framework allows AI models to perform arbitrary tasks on a computer based on natural language objectives.

For specific topics related to installation, see [Installation and Setup](#1.1), and for usage instructions, refer to [Basic Usage](#1.3).

## Purpose and Capabilities

The Self-Operating Computer Framework serves as a bridge between multimodal AI models and computer operating systems. It enables models to:

1. View the computer screen through screenshot capture
2. Interpret on-screen elements and content
3. Make decisions about required actions 
4. Execute mouse and keyboard operations to achieve objectives

This framework was one of the first examples of using a multimodal model to view the screen and operate a computer when released in November 2023.

Sources: [README.md:4-9]()

## Key Features

- **Multimodal Model Support**: Compatible with various multimodal models including GPT-4o, O1, Gemini Pro Vision, Claude 3, Qwen-VL, and LLaVa
- **Cross-Platform Compatibility**: Works on macOS, Windows, and Linux (with X server)
- **Visual Enhancement Technologies**: Integrates OCR (Optical Character Recognition) and YOLO-based Set-of-Mark (SoM) prompting
- **Voice Mode**: Supports voice input for specifying objectives
- **Modular Architecture**: Clear separation of concerns for easy extension and modification

Sources: [README.md:21-24](), [README.md:182-183]()

## High-Level Architecture

The Self-Operating Computer Framework follows a modular architecture with clear separation between user interaction, AI model integration, and computer control components.

```mermaid
graph TD
    User["User"] -->|"provides objective"| CLI["operate CLI\n(main.py)"]
    CLI -->|"invokes"| MainFunction["main function\n(operate.py)"]
    MainFunction -->|"configures"| Config["Config\n(config.py)"]
    Config -->|"manages"| APIKeys["API Keys"]
    MainFunction -->|"loads"| SystemPrompts["System Prompts\n(models/prompts.py)"]
    
    subgraph "Main Execution Loop"
        MainFunction -->|"captures"| Screenshot["Screenshot\n(utils/screenshot.py)"]
        Screenshot -->|"sent to"| GetNextAction["get_next_action\n(operate.py)"]
        GetNextAction -->|"selects"| ModelAPI["Model API\n(models/apis.py)"]
        ModelAPI -->|"returns"| Operation["Next Operation"]
        Operation -->|"executed by"| OperatingSystem["OperatingSystem\n(utils/operating_system.py)"]
        OperatingSystem -->|"updates"| Screenshot
    end
    
    OperatingSystem -->|"controls"| ComputerIO["Mouse & Keyboard"]
```

Sources: [operate/main.py](), [operate/operate.py](), [operate/config.py](), [operate/models/prompts.py](), [operate/utils/screenshot.py](), [operate/models/apis.py](), [operate/utils/operating_system.py]()

## Core Components and Data Flow

The Self-Operating Computer Framework consists of the following core components, which work together to process user objectives and control the computer:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "operate CLI (main.py)"
    participant Main as "main function (operate.py)"
    participant Config as "Config (config.py)"
    participant Screenshot as "Screenshot (utils/screenshot.py)"
    participant GetNextAction as "get_next_action (operate.py)"
    participant ModelAPI as "Model API (models/apis.py)"
    participant OS as "OperatingSystem (utils/operating_system.py)"
    
    User->>CLI: Provide objective
    CLI->>Main: Call main()
    Main->>Config: Validate API keys
    
    loop Until objective completed
        Main->>Screenshot: Capture screenshot
        Main->>GetNextAction: Send screenshot + prompt
        GetNextAction->>ModelAPI: Select appropriate model
        ModelAPI->>GetNextAction: Return next operation
        GetNextAction->>Main: Return operation
        Main->>OS: Execute operation (click/type/press)
        OS->>Main: Operation result
        
        alt Operation is "done"
            Main->>CLI: Complete objective
        end
    end
    
    Main->>User: Task complete
```

Sources: [operate/main.py](), [operate/operate.py](), [operate/utils/screenshot.py](), [operate/models/apis.py](), [operate/utils/operating_system.py]()

## Supported Models

The framework integrates with multiple multimodal AI models through dedicated handler functions in the `models/apis.py` file:

| Model | Handler Function | OCR Integration | YOLO Integration |
|-------|-----------------|----------------|-----------------|
| GPT-4o | `call_gpt_4o` | No | No |
| GPT-4o with OCR | `call_gpt_4o_with_ocr` | Yes | No |
| GPT-4o with SoM | `call_gpt_4o_labeled` | No | Yes |
| O1 with OCR | `call_o1_with_ocr` | Yes | No |
| Gemini Pro Vision | `call_gemini_pro_vision` | No | No |
| Claude 3 | `call_claude_3_with_ocr` | Yes | No |
| Qwen-VL | `call_qwen_vl_with_ocr` | Yes | No |
| LLaVa (via Ollama) | `call_ollama_llava` | No | No |

For more detailed information about each model and their specific capabilities, see [Supported Models](#1.2).

Sources: [operate/models/apis.py](), [README.md:56-107]()

## Visual Enhancement Technologies

The framework incorporates two primary technologies to enhance visual understanding:

1. **OCR (Optical Character Recognition)**: Provides models with a hash map of clickable elements by text and coordinates, allowing the model to specify clicks by referencing text elements.

2. **YOLO and Set-of-Mark (SoM) Prompting**: Uses trained object detection to identify UI elements like buttons and provides models with labeled reference points for improved visual grounding.

```mermaid
graph TD
    Screenshot["Screenshot\n(utils/screenshot.py)"] --> OCRProcessing["OCR Processing\n(utils/ocr.py)"]
    Screenshot --> YOLOProcessing["YOLO Processing\n(utils/label.py)"]
    
    OCRProcessing -->|"creates"| TextElementMap["Text Element Map\n{text: coordinates}"]
    YOLOProcessing -->|"creates"| LabeledScreenshot["Labeled Screenshot\nwith Reference Points"]
    
    TextElementMap -->|"used by"| ModelWithOCR["Model APIs with OCR\n(models/apis.py)"]
    LabeledScreenshot -->|"used by"| ModelWithSOM["Model APIs with SoM\n(models/apis.py)"]
    
    ModelWithOCR -->|"returns"| TextBasedClick["Text-Based Click\n(e.g., 'click: Save Button')"]
    ModelWithSOM -->|"returns"| CoordinateClick["Coordinate Click\n(e.g., 'click: 450,280')"]
    
    TextBasedClick --> OperatingSystem["OperatingSystem\n(utils/operating_system.py)"]
    CoordinateClick --> OperatingSystem
```

Sources: [operate/utils/ocr.py](), [operate/utils/label.py](), [operate/models/apis.py](), [README.md:139-157]()

## Core Execution Flow

The basic workflow of the Self-Operating Computer Framework follows this pattern:

```mermaid
flowchart TD
    Start["User starts 'operate'"] --> InputObjective["User inputs objective"]
    InputObjective --> MainFunction["main function\n(operate.py)"]
    MainFunction --> LoadPrompt["Load system prompt\n(models/prompts.py)"]
    
    subgraph "Main Loop"
        LoadPrompt --> CaptureScreenshot["Capture screenshot\n(utils/screenshot.py)"]
        CaptureScreenshot --> GetAction["get_next_action\n(operate.py)"]
        GetAction --> DetermineOperation["Determine operation\n(click/write/press/done)"]
        DetermineOperation --> ExecuteOperation["Execute operation\n(utils/operating_system.py)"]
        ExecuteOperation --> CheckDone{"Operation = 'done'?"}
        CheckDone -->|"No"| CaptureScreenshot
        CheckDone -->|"Yes"| ExitLoop["Exit loop"]
    end
    
    ExitLoop --> Complete["Task complete"]
```

Sources: [operate/operate.py](), [operate/models/prompts.py](), [operate/utils/screenshot.py](), [operate/utils/operating_system.py]()

## Module Organization

The codebase is organized into the following key modules:

- **main.py**: Entry point for the CLI command, handles user input
- **operate.py**: Core execution logic, including the main loop and operation handling
- **config.py**: Manages API keys and configuration settings
- **models/apis.py**: Contains all model-specific API calls and integration
- **models/prompts.py**: Stores system prompts for guiding AI models
- **utils/operating_system.py**: Handles mouse and keyboard interactions
- **utils/screenshot.py**: Manages screenshot capture and processing
- **utils/ocr.py**: Implements OCR functionality
- **utils/label.py**: Implements YOLO-based object detection and labeling

For more detailed information about the system architecture, see [System Architecture](#2).

Sources: [operate/main.py](), [operate/operate.py](), [operate/config.py](), [operate/models/apis.py](), [operate/models/prompts.py](), [operate/utils/operating_system.py](), [operate/utils/screenshot.py](), [operate/utils/ocr.py](), [operate/utils/label.py]()

---

