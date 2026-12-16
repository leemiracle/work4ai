<!-- source: DeepWiki mcp.deepwiki.com · repo OthersideAI/self-operating-computer · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [operate/main.py](operate/main.py)
- [operate/models/__init__.py](operate/models/__init__.py)
- [operate/models/apis.py](operate/models/apis.py)
- [operate/models/weights/best.pt](operate/models/weights/best.pt)
- [operate/operate.py](operate/operate.py)
- [operate/utils/operating_system.py](operate/utils/operating_system.py)

</details>



This document outlines the high-level architecture of the Self-Operating Computer system, explaining how various components interact to enable AI models to perceive the screen and control the computer. For information about the execution flow in detail, see [Core Execution Flow](#2.1).

The Self-Operating Computer follows a modular design with clear separation of concerns, allowing it to support multiple AI models while providing a consistent interface for computer operation.

## Overview of System Components

The system is composed of several key components that work together to create a loop of perception, reasoning, and action.

```mermaid
graph TD
    User([User]) -->|uses| CLI["operate CLI"]
    CLI -->|invokes| MainEntry["main_entry()"]
    MainEntry -->|calls| Main["main()"]
    Main -->|configures| Config["Config"]
    Config -->|manages| APIKeys["API Keys"]
    Main -->|gets prompt from| Prompts["System Prompts"]
    Main -->|calls| GetNextAction["get_next_action()"]
    GetNextAction -->|selects| ModelAPI{"Model API"}
    ModelAPI -->|OpenAI| GPT4o["call_gpt_4o()"]
    ModelAPI -->|Google| Gemini["call_gemini_pro_vision()"]
    ModelAPI -->|Anthropic| Claude["call_claude_3_with_ocr()"]
    ModelAPI -->|Qwen| QwenVL["call_qwen_vl_with_ocr()"]
    ModelAPI -->|Local| Llava["call_ollama_llava()"]
    Main -->|executes actions using| OperatingSystem["OperatingSystem"]
    OperatingSystem -->|takes| Screenshots["Screenshots"]
    OperatingSystem -->|controls| Mouse["Mouse"]
    OperatingSystem -->|controls| Keyboard["Keyboard"]
    Screenshots -->|processed with| OCR["OCR"]
    Screenshots -->|processed with| YOLO["YOLO Object Detection"]
```

Sources: [operate/main.py:9-56]()``, [operate/operate.py:33-131]()``, [operate/models/apis.py:34-62]()``

## Data Flow and Process

The system operates as a continuous feedback loop, processing visual information and executing actions based on AI interpretations.

```mermaid
sequenceDiagram
    participant User
    participant CLI as operate CLI
    participant Main as main() function
    participant Config as Config class
    participant AIModel as AI Model Interface
    participant OS as OperatingSystem class
    
    User->>CLI: Invoke with objective
    CLI->>Main: main_entry() calls main()
    Main->>Config: Validate API keys
    
    alt Voice mode enabled
        Main->>Main: Capture voice input
    else Terminal mode
        User->>Main: Type objective
    end
    
    Main->>Main: Get system prompt
    
    loop Until completion
        Main->>OS: Capture screenshot
        OS->>Main: Return screenshot
        
        alt OCR-enabled model
            Main->>Main: Process with OCR
        else SOM-enabled model
            Main->>Main: Process with YOLO
        end
        
        Main->>AIModel: Send screenshot + prompt
        AIModel->>Main: Return next operations
        
        Main->>OS: Execute operation (click/type/press)
        OS->>Main: Operation result
        
        alt Operation is "done"
            Main->>User: Complete objective
        end
    end
```

Sources: [operate/operate.py:33-131]()``, [operate/models/apis.py:34-62]()``

## Model Integration Architecture

The system's architecture is designed to support multiple AI models, with each model having a specific handler function.

```mermaid
graph TD
    GetNextAction["get_next_action()"] -->|model selection| Models{Models}
    
    Models -->|"gpt-4o"| GPT4o["call_gpt_4o()"]
    Models -->|"o1-with-ocr"| O1OCR["call_o1_with_ocr()"]
    Models -->|"gpt-4-with-ocr"| GPT4OCR["call_gpt_4o_with_ocr()"]
    Models -->|"gpt-4-with-som"| GPT4SOM["call_gpt_4o_labeled()"]
    Models -->|"gemini-pro-vision"| Gemini["call_gemini_pro_vision()"]
    Models -->|"claude-3"| Claude3["call_claude_3_with_ocr()"]
    Models -->|"qwen-vl"| Qwen["call_qwen_vl_with_ocr()"]
    Models -->|"llava"| Llava["call_ollama_llava()"]
    
    GPT4o & O1OCR & GPT4OCR & GPT4SOM -->|initializes| OpenAI["OpenAI Client"]
    Gemini -->|initializes| GoogleAI["Google AI Client"]
    Claude3 -->|initializes| Anthropic["Anthropic Client"]
    Qwen -->|initializes| QwenClient["Qwen Client"]
    Llava -->|initializes| OllamaClient["Ollama Client"]
    
    OpenAI & GoogleAI & Anthropic & QwenClient & OllamaClient -->|access| Config["Config"]
    
    GPT4OCR & O1OCR & Claude3 & Qwen -->|uses| OCR["OCR Module"]
    GPT4SOM -->|uses| YOLO["YOLO Object Detection"]
```

Sources: [operate/models/apis.py:34-680]()``

## Visual Enhancement Technologies

Different model handlers use various methods of visual processing:

| Technology | Purpose | Model Handlers | Implementation |
|------------|---------|----------------|----------------|
| OCR (Optical Character Recognition) | Detects text in screenshots and determines click coordinates based on text content | `call_gpt_4o_with_ocr()`, `call_o1_with_ocr()`, `call_claude_3_with_ocr()`, `call_qwen_vl_with_ocr()` | Uses EasyOCR library |
| SoM (Set-of-Mark) Prompting | Labels UI elements in screenshots for more precise clicking | `call_gpt_4o_labeled()` | Uses YOLO object detection |

```mermaid
graph TD
    ModelHandler["Model Handler"] -->|captures| Screenshot["Screenshot"]
    
    Screenshot -->|processing| Method{Processing Method}
    
    Method -->|OCR| OCRProcessor["EasyOCR"]
    Method -->|SoM| YOLOProcessor["YOLO model"]
    
    OCRProcessor -->|detects| TextElements["Text Elements"]
    TextElements -->|gets coordinates| TextCoordinates["get_text_coordinates()"]
    
    YOLOProcessor -->|detects| UIElements["UI Elements"]
    UIElements -->|labels| LabeledImage["add_labels()"]
    UIElements -->|gets coordinates| LabelCoordinates["get_label_coordinates()"]
    
    TextCoordinates & LabelCoordinates -->|formatted for| ClickOperation["Click Operation"]
```

Sources: [operate/models/apis.py:312-403]()``, [operate/models/apis.py:537-678]()``

## Operating System Interaction

The system controls the computer through the `OperatingSystem` class, which abstracts hardware interaction.

```mermaid
graph TD
    Main["main() in operate.py"] -->|creates| OS["OperatingSystem"]
    Main -->|calls| OperateFunc["operate() function"]
    
    OperateFunc -->|processes| Operations["JSON Operations"]
    Operations -->|type| OperationType{Operation Type}
    
    OperationType -->|"click"| MouseMethod["OS.mouse()"]
    OperationType -->|"write"| WriteMethod["OS.write()"]
    OperationType -->|"press"| PressMethod["OS.press()"]
    OperationType -->|"done"| CompleteTask["Return completion"]
    
    MouseMethod -->|calls| ClickPercentage["click_at_percentage()"]
    
    MouseMethod & WriteMethod & PressMethod -->|use| PyAutoGUI["PyAutoGUI"]
    PyAutoGUI -->|controls| HardwareInterface["Hardware Interface"]
```

Sources: [operate/operate.py:134-187]()``, [operate/utils/operating_system.py:9-63]()``

## Main Execution Loop

The main execution loop is the core of the system, orchestrating the flow of data and control.

```mermaid
flowchart TD
    Start([Start]) --> GetObjective["Get objective from user"]
    GetObjective --> CreateMessages["Create system message"]
    CreateMessages --> MainLoop{Main Loop}
    
    MainLoop --> GetAction["get_next_action()"]
    GetAction --> Screenshot["Capture screenshot"]
    Screenshot --> ProcessImage["Process image"]
    ProcessImage --> CallModel["Call selected AI model"]
    CallModel --> ReturnOperations["Return operations"]
    
    ReturnOperations --> OperateFunction["operate() function"]
    OperateFunction --> ParseOperation["Parse operation type"]
    
    ParseOperation --> OperationType{Operation Type}
    OperationType -->|"click"| MouseAction["Mouse action"]
    OperationType -->|"write"| KeyboardAction["Keyboard typing"]
    OperationType -->|"press"| KeyCombo["Key combination"]
    OperationType -->|"done"| Exit["Exit loop"]
    
    MouseAction & KeyboardAction & KeyCombo --> MainLoop
    Exit --> Complete([Complete])
```

Sources: [operate/operate.py:33-131]()``, [operate/operate.py:134-187]()``

## Key Components in Code Architecture

The system is divided into several logical components:

1. **Entry Point**: `main_entry()` in [operate/main.py:9-52]()`` provides the CLI interface
2. **Core Operation**: `main()` in [operate/operate.py:33-131]()`` manages the main execution loop
3. **Model Integration**: `get_next_action()` in [operate/models/apis.py:34-62]()`` selects the appropriate model handler
4. **Computer Control**: `OperatingSystem` class in [operate/utils/operating_system.py:9-63]()`` controls the computer

## Operation Execution

The system parses operations returned by AI models and executes them through the operating system interface:

```mermaid
graph TD
    OperateFunction["operate() function"] -->|receives| Operations["JSON Operations"]
    Operations -->|parsed as| OperationObject["Operation JSON Object"]
    
    OperationObject -->|contains| OperationType["operation type"]
    OperationObject -->|contains| OperationThought["thought"]
    OperationObject -->|contains| OperationDetail["operation-specific details"]
    
    OperationType -->|determines| ActionType{Action Type}
    
    ActionType -->|"press"| PressAction["OS.press(keys)"]
    ActionType -->|"write"| WriteAction["OS.write(content)"]
    ActionType -->|"click"| ClickAction["OS.mouse({x, y})"]
    ActionType -->|"done"| DoneAction["Show summary & exit"]
    
    PressAction & WriteAction & ClickAction -->|uses| PyAutoGUI["PyAutoGUI"]
    PyAutoGUI -->|controls| Computer["Computer Interface"]
```

Sources: [operate/operate.py:134-187]()``, [operate/utils/operating_system.py:9-63]()``

## Error Handling and Fallbacks

The system includes multiple fallback mechanisms to handle errors and ensure robustness:

1. **Model Fallbacks**: If a specialized model handler fails, the system falls back to `call_gpt_4o()`
2. **OCR Retries**: When OCR fails to find text, the system can retry with different matching strategies
3. **Exception Handling**: All model calls are wrapped in try-except blocks to prevent crashes

The evaluation system in [evaluate.py]()`` provides a framework for testing the system's effectiveness at completing specific tasks.

## System Communication Interface

All model handlers follow a consistent interface for communicating with the main system:

```mermaid
sequenceDiagram
    participant Main as main() function
    participant GetAction as get_next_action()
    participant ModelHandler as Model Handler
    participant OS as OperatingSystem
    
    Main->>GetAction: Call with model, messages, objective
    GetAction->>ModelHandler: Select and call appropriate handler
    
    ModelHandler->>ModelHandler: Capture screenshot
    ModelHandler->>ModelHandler: Process screenshot (OCR/YOLO)
    ModelHandler->>ModelHandler: Call AI API
    ModelHandler->>ModelHandler: Parse JSON response
    ModelHandler->>ModelHandler: Process coordinates if click operation
    
    ModelHandler->>GetAction: Return processed operations
    GetAction->>Main: Return operations
    
    Main->>OS: Execute operations one by one
    OS->>Main: Return after execution
```

Sources: [operate/operate.py:33-131]()``, [operate/models/apis.py:34-62]()``

## Conclusion

The Self-Operating Computer system architecture is designed for flexibility and extensibility, with clear separation between:

1. User interaction (CLI interface)
2. Core execution logic (main loop)
3. Vision model integration (model handlers)
4. Computer control (operating system interface)

This modular approach allows for new models to be added easily while maintaining a consistent interface for computer operation. For more detailed information about specific components, see [Core Components](#3).

---

