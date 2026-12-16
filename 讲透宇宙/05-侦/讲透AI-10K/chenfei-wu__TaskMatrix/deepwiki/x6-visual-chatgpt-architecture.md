<!-- source: DeepWiki mcp.deepwiki.com · repo chenfei-wu/TaskMatrix · extra page Visual ChatGPT Architecture · fetched 2026-11-19 -->

# Visual ChatGPT Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [visual_chatgpt.py](visual_chatgpt.py)

</details>



This document provides a technical overview of the Visual ChatGPT architecture, which forms the core system of the TaskMatrix repository. Visual ChatGPT connects large language models (LLMs) like ChatGPT with visual foundation models to enable multimodal conversations that include both text and images.

For information about the specific visual foundation models used in Visual ChatGPT, see [Visual Foundation Models](#1.1.2).

## System Overview

Visual ChatGPT enables users to have conversations that include sending and receiving images. The system acts as a bridge between natural language processing capabilities (via LLMs) and visual understanding/generation capabilities (via foundation models).

**Visual ChatGPT System Architecture Diagram**

```mermaid
graph TD
    subgraph "User Interface"
        UI["Gradio UI"]
    end
    
    subgraph "Visual ChatGPT Core"
        CB["ConversationBot"]
        LLM["OpenAI LLM"]
        TMgr["Tool Manager"]
        Mem["ConversationBufferMemory"]
        Agent["LangChain Agent"]
    end
    
    subgraph "Visual Foundation Models"
        VFM1["Text2Image"]
        VFM2["ImageCaptioning"]
        VFM3["InstructPix2Pix"]
        VFM4["Image2Canny/Depth/etc."]
        VFM5["VisualQuestionAnswering"]
    end

    subgraph "Template Models"
        TM1["InfinityOutPainting"]
        TM2["ImageEditing"]
        TM3["ObjectSegmenting"]
        TM4["BackgroundRemoving"]
    end
    
    UI <--> CB
    CB -- "Initializes" --> TMgr
    CB -- "Creates" --> Agent
    CB -- "Manages" --> Mem
    
    TMgr -- "Wraps" --> VFM1
    TMgr -- "Wraps" --> VFM2
    TMgr -- "Wraps" --> VFM3
    TMgr -- "Wraps" --> VFM4
    TMgr -- "Wraps" --> VFM5
    
    TMgr -- "Combines" --> TM1
    TMgr -- "Combines" --> TM2
    TMgr -- "Combines" --> TM3
    TMgr -- "Combines" --> TM4
    
    Agent -- "Uses" --> TMgr
    Agent -- "Uses" --> LLM
    Agent -- "Uses" --> Mem
```

Sources: [visual_chatgpt.py:1465-1567](), [README.md:44-47]()

## Core Components

### ConversationBot

The `ConversationBot` class serves as the central orchestrator of Visual ChatGPT. It initializes models, manages tools, and processes user interactions.

**ConversationBot Class Structure**

```mermaid
classDiagram
    class ConversationBot {
        +models: dict
        +tools: list
        +llm: OpenAI
        +memory: ConversationBufferMemory
        +agent: Agent
        +__init__(load_dict)
        +init_agent(lang)
        +run_text(text, state)
        +run_image(image, state, txt, lang)
    }
    
    ConversationBot -- "Creates Tools From" Model
    ConversationBot -- "Initializes" Agent
    
    class Model {
        +device: string
        +inference()
    }
    
    class Agent {
        +tools: list
        +memory: ConversationBufferMemory
        +llm: OpenAI
    }
    
    class Tool {
        +name: string
        +description: string
        +func: function
    }
    
    Model -- "Provides" Tool
    Agent -- "Uses" Tool
```

Sources: [visual_chatgpt.py:1465-1526]()

### Tool System

Visual ChatGPT's tool system provides a structured way for the LLM to interact with visual foundation models. Each tool has a name, description, and function that performs a specific task.

**Tool System Architecture**

```mermaid
graph TD
    subgraph "Tool Creation and Management"
        FN["Foundation Model\nClasses"]
        INF["@prompts Decorator\n(Adds name and description)"]
        TMgr["ConversationBot\nTool Manager"]
        Tool["LangChain Tool\nObject"]
    end
    
    subgraph "Tool Usage Flow"
        Agent["LangChain Agent"]
        LLM["OpenAI LLM"]
        TR["Tool Registry"]
        PR["Prompt\nReactor"]
        TF["Tool\nFunction"]
    end
    
    FN --> INF
    INF --> TMgr
    TMgr --> Tool
    
    Agent --> LLM
    LLM --> PR
    PR --> TR
    TR --> TF
```

Sources: [visual_chatgpt.py:149-155](), [visual_chatgpt.py:1488-1493]()

### Request Flow

Visual ChatGPT handles two types of inputs: text and images. Each follows a different processing path.

**Text Request Flow**

```mermaid
sequenceDiagram
    participant User
    participant UI as Gradio UI
    participant Bot as ConversationBot
    participant Agent as LangChain Agent
    participant LLM as OpenAI LLM
    participant Tool as Visual Foundation Model Tool
    
    User->>UI: Enter text
    UI->>Bot: run_text(text, state)
    Bot->>Bot: Cut dialogue history
    Bot->>Agent: agent({"input": text})
    Agent->>LLM: Generate next action
    
    loop Until task completed
        LLM-->>Agent: Tool selection
        Agent->>Tool: Execute tool function
        Tool-->>Agent: Tool result
        Agent->>LLM: Process next step
    end
    
    LLM-->>Agent: Final response
    Agent-->>Bot: Return response
    Bot->>Bot: Format response (replace image paths)
    Bot-->>UI: Updated state
    UI-->>User: Display response
```

**Image Request Flow**

```mermaid
sequenceDiagram
    participant User
    participant UI as Gradio UI
    participant Bot as ConversationBot
    participant IC as ImageCaptioning
    participant Memory as ConversationBufferMemory
    
    User->>UI: Upload image
    UI->>Bot: run_image(image, state, txt, lang)
    Bot->>Bot: Resize image
    Bot->>Bot: Save to file
    Bot->>IC: inference(image_filename)
    IC-->>Bot: Image description
    Bot->>Bot: Create prompt with image path and description
    Bot->>Memory: Add to conversation buffer
    Bot->>Bot: Update state
    Bot-->>UI: Updated state and input
    UI-->>User: Display image in conversation
```

Sources: [visual_chatgpt.py:1518-1526](), [visual_chatgpt.py:1528-1552]()

## Implementation Details

### Model Loading and Management

The `ConversationBot` manages model loading based on a dictionary that maps model names to devices. It loads two types of models:

1. **Basic Foundation Models**: Directly initialized with a device parameter
2. **Template Models**: Automatically loaded if their dependencies are available

**Model Loading Process**

```mermaid
flowchart TD
    Start["Start ConversationBot.__init__()"]
    LoadBasic["Load Basic Foundation Models"]
    CheckTemplates["Find Template Models"]
    CheckDeps["Check Dependencies"]
    LoadTemplate["Load Template Model"]
    CreateTools["Create Tools from Models"]
    SetupAgent["Setup LangChain Agent"]
    End["End Initialization"]
    
    Start --> LoadBasic
    LoadBasic --> CheckTemplates
    CheckTemplates --> CheckDeps
    CheckDeps -->|Dependencies Available| LoadTemplate
    CheckDeps -->|Dependencies Missing| CreateTools
    LoadTemplate --> CreateTools
    CreateTools --> SetupAgent
    SetupAgent --> End
```

Sources: [visual_chatgpt.py:1468-1493]()

### Foundation Model Interface

Each visual foundation model follows a common interface pattern, with device-specific initialization and inference methods decorated with `@prompts`.

**Foundation Model Class Template**

```mermaid
classDiagram
    class VisualFoundationModel {
        +device: string
        +torch_dtype: torch.dtype
        +model: PrettyModel
        +processor: PrettyProcessor
        +__init__(device)
        +inference(inputs)
    }
    
    class Decorator {
        +name: string
        +description: string
    }
    
    Decorator -- VisualFoundationModel : decorates inference() with @prompts
```

Sources: [visual_chatgpt.py:275-298](), [visual_chatgpt.py:301-318]()

### Template Models

Template models combine multiple foundation models to perform complex tasks. They are marked with `template_model = True` and automatically loaded if their dependencies are available.

**Template Model Architecture**

```mermaid
graph TD
    subgraph "Template Model Example: ImageEditing"
        IE["ImageEditing"]
        IE_remove["inference_remove()"]
        IE_replace["inference_replace_sam()"]
    end
    
    subgraph "Dependencies"
        T2B["Text2Box"]
        SEG["Segmenting"]
        INP["Inpainting"]
    end
    
    IE --> T2B
    IE --> SEG
    IE --> INP
    
    IE_remove --> IE_replace
    IE_replace --> T2B
    IE_replace --> SEG
    IE_replace --> INP
```

Sources: [visual_chatgpt.py:1357-1416]()

## Communication Protocol

Visual ChatGPT uses a specific protocol for the LangChain agent to communicate with the tools. The protocol is defined in the prefix, format instructions, and suffix provided to the agent.

**Agent-Tool Communication Protocol**

```mermaid
sequenceDiagram
    participant Agent as LangChain Agent
    participant Thought as Thought Process
    participant Action as Action Selection
    participant Tool as Visual Tool
    participant Response as Final Response
    
    Agent->>Thought: "Do I need to use a tool?"
    Thought->>Action: Yes
    Action->>Tool: Call tool with appropriate input
    Tool-->>Agent: Return observation
    
    loop Until task completed
        Agent->>Thought: "Do I need to use a tool?"
        Thought->>Action: Yes
        Action->>Tool: Call another tool
        Tool-->>Agent: Return observation
    end
    
    Agent->>Thought: "Do I need to use a tool?"
    Thought->>Response: No
    Response-->>Agent: Generate final response
```

Sources: [visual_chatgpt.py:48-91]()

## Initialization and Runtime Flow

The initialization and runtime flow of Visual ChatGPT involves setting up the models, tools, and UI, and then processing user inputs.

**Initialization and Runtime Flow**

```mermaid
flowchart TD
    Start["Start visual_chatgpt.py"]
    ParseArgs["Parse Arguments\n--load parameter"]
    CreateBot["Create ConversationBot\nwith load_dict"]
    SetupUI["Setup Gradio UI"]
    WaitInput["Wait for User Input"]
    
    ProcessText["Process Text Input\nrun_text()"]
    ProcessImage["Process Image Input\nrun_image()"]
    
    Start --> ParseArgs
    ParseArgs --> CreateBot
    CreateBot --> SetupUI
    SetupUI --> WaitInput
    
    WaitInput -->|Text Input| ProcessText
    WaitInput -->|Image Upload| ProcessImage
    
    ProcessText --> WaitInput
    ProcessImage --> WaitInput
```

Sources: [visual_chatgpt.py:1555-1583]()

## Code Structure

The Visual ChatGPT implementation is primarily contained in a single file, `visual_chatgpt.py`, which includes:

1. Constants and utility functions
2. Visual foundation model classes
3. Template model classes
4. The `ConversationBot` class
5. The main entry point

```mermaid
graph TD
    subgraph "visual_chatgpt.py"
        Constants["Constants and Prompts\n(Lines 48-136)"]
        Utils["Utility Functions\n(Lines 141-244)"]
        Models["Visual Foundation Models\n(Lines 246-799)"]
        Templates["Template Models\n(Lines 1184-1463)"]
        CB["ConversationBot\n(Lines 1465-1552)"]
        Main["Main Entry Point\n(Lines 1555-1583)"]
    end
    
    Constants --> CB
    Utils --> Models
    Utils --> Templates
    Models --> Templates
    Models --> CB
    Templates --> CB
    CB --> Main
```

Sources: [visual_chatgpt.py:1-1584]()

## Conclusion

Visual ChatGPT's architecture demonstrates a modular approach to combining language and visual capabilities. The key architectural features include:

1. A central orchestrator (`ConversationBot`) that manages models and tools
2. A tool-based interface that allows the LLM to interact with visual models
3. A template system that enables complex tasks by combining multiple models
4. A request processing flow that handles both text and image inputs
5. A communication protocol that structures the interaction between the LLM and tools

This design enables a conversational interface that can understand and generate both text and images, creating a multimodal AI system.

---

