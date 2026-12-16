# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/README.md](LowCodeLLM/README.md)
- [LowCodeLLM/config.template](LowCodeLLM/config.template)
- [README.md](README.md)
- [visual_chatgpt.py](visual_chatgpt.py)

</details>



TaskMatrix is a repository containing two distinct AI systems: Visual ChatGPT and LowCodeLLM. Both systems explore different approaches to enhancing human-AI interaction, with Visual ChatGPT focusing on multimodal conversations with images and text, while LowCodeLLM implements a visual programming approach for more controlled LLM interactions.

For specific installation and setup instructions, see [Installation and Setup](#2).

Sources: [README.md:1-40]()

## Repository Structure

```mermaid
graph TD
    TaskMatrix["TaskMatrix Repository"]
    VCG["Visual ChatGPT"]
    LCLLM["LowCodeLLM"]
    
    TaskMatrix --> VCG
    TaskMatrix --> LCLLM
    
    VCG --> VCGMain["visual_chatgpt.py - Core implementation"]
    VCG --> VCGREADME["README.md - Documentation and examples"]
    
    LCLLM --> LCLLMComponents["Components"]
    LCLLM --> LCLLMREADME["README.md - Documentation"]
    LCLLM --> LCLLMConfig["config.template - API configuration"]
    
    subgraph "LowCodeLLM Components"
        APIServer["API Server - Flask backend"]
        PlanningLLM["Planning LLM - Workflow generator"]
        ExecutingLLM["Executing LLM - Response generator"]
        WebUI["Web UI - User interface"]
    end
```

Sources: [README.md:1-5](), [LowCodeLLM/README.md:1-5]()

## Core Systems

### Visual ChatGPT

Visual ChatGPT connects ChatGPT (or other LLMs) with visual foundation models to enable conversations that include both text and images. It serves as an interface between general-purpose language understanding (provided by LLMs) and domain-specific visual processing capabilities.

```mermaid
graph TD
    User["User"] <--> UI["Gradio UI"]
    UI <--> ConvBot["ConversationBot"]
    ConvBot <--> LLM["OpenAI API/ChatGPT"]
    ConvBot <--> ToolManager["Visual Tools Manager"]
    
    subgraph "Visual Foundation Models"
        ToolManager --> T2I["Text2Image"]
        ToolManager --> I2C["ImageCaptioning"]
        ToolManager --> IP2P["InstructPix2Pix"]
        ToolManager --> Seg["Segmenting/Text2Box"]
        ToolManager --> VQA["VisualQuestionAnswering"]
        ToolManager --> Templates["Template Models"]
        
        Templates --> IOP["InfinityOutPainting"]
    end
```

Sources: [README.md:35-38](), [visual_chatgpt.py:48-60](), [visual_chatgpt.py:247-298]()

#### Visual Foundation Models

Visual ChatGPT integrates multiple visual foundation models, each specialized for different tasks:

| Model Class | Purpose | Memory Usage (MB) |
|------------|---------|-------------------|
| `Text2Image` | Generates images from text descriptions | 3385 |
| `ImageCaptioning` | Creates text descriptions of images | 1209 |
| `InstructPix2Pix` | Modifies images based on text instructions | 2827 |
| `VisualQuestionAnswering` | Answers questions about image content | 1495 |
| `Image2Canny/Line/Depth` | Converts images to different representations | Varies |
| `CannyText2Image` and others | Generates images based on edge maps and other inputs | ~3530 |
| `Segmenting` | Segments objects in images | 919 |
| `Text2Box` | Detects objects described by text | Varies |

Sources: [README.md:102-127](), [visual_chatgpt.py:275-777]()

#### Request Flow and Tool Management

```mermaid
sequenceDiagram
    participant User
    participant Gradio as "Gradio UI"
    participant ConvBot as "ConversationBot"
    participant LLM as "LLM (OpenAI API)"
    participant Tools as "Visual Tools"
    
    User->>Gradio: Input Text/Image
    
    alt Image Input
        Gradio->>ConvBot: run_image(image)
        ConvBot->>Tools: ImageCaptioning.inference(image)
        Tools-->>ConvBot: Image Caption
        ConvBot->>ConvBot: Add to conversation history
    else Text Input
        Gradio->>ConvBot: run_text(text)
        ConvBot->>LLM: Process with tools list
        LLM->>LLM: Decide which tool to use
        
        alt Use Visual Tool
            LLM->>Tools: Call appropriate tool
            Tools-->>LLM: Tool result
        end
        
        LLM-->>ConvBot: Response
    end
    
    ConvBot-->>Gradio: Return result
    Gradio->>User: Display result
```

Sources: [visual_chatgpt.py:48-136]()

#### Template System

Visual ChatGPT implements a template system for complex tasks requiring multiple foundation models. Templates define pre-structured execution flows that orchestrate multiple models.

```mermaid
graph TD
    TemplateClass["Template Class (template_model = True)"]
    TemplateClass --> PreDefinedFlow["Pre-defined Execution Flow"]
    TemplateClass --> MultiModelOrchestration["Multi-Model Orchestration"]
    
    subgraph "Example: InfinityOutPainting Template"
        InfinityOutPainting["InfinityOutPainting Class"]
        InfinityOutPainting --> ImageCaption["ImageCaptioning"]
        InfinityOutPainting --> InpaintModel["Inpainting"]
        InfinityOutPainting --> VQAModel["VisualQuestionAnswering"]
    end
```

Sources: [README.md:21-31](), [visual_chatgpt.py:1184-1214]()

### LowCodeLLM

LowCodeLLM introduces a visual programming approach to LLM interactions, allowing users to control and customize the LLM's execution flow through a graphical interface.

```mermaid
graph TD
    User["User"] <--> WebUI["Web UI"]
    WebUI <--> APIServer["Flask API Server"]
    APIServer <--> Orchestrator["LowCodeLLM Orchestrator"]
    
    Orchestrator --> PlanningLLM["PlanningLLM - Workflow generator"]
    Orchestrator --> ExecutingLLM["ExecutingLLM - Response generator"]
    
    PlanningLLM --> OpenAIWrapper1["OpenAI/Azure OpenAI Wrapper"]
    ExecutingLLM --> OpenAIWrapper2["OpenAI/Azure OpenAI Wrapper"]
    
    OpenAIWrapper1 --> APIOAS["OpenAI API or Azure OpenAI Service"]
    OpenAIWrapper2 --> APIOAS
```

Sources: [LowCodeLLM/README.md:38-47](), [LowCodeLLM/config.template:1-5]()

#### Workflow Process

LowCodeLLM implements a human-in-the-loop workflow that consists of planning, editing, and execution phases:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant API as "Flask API Server"
    participant LCLLM as "LowCodeLLM Orchestrator"
    participant Planning as "PlanningLLM"
    participant Executing as "ExecutingLLM"
    
    User->>WebUI: Enter task prompt
    WebUI->>API: /api/get_workflow
    API->>LCLLM: get_workflow(task_prompt)
    LCLLM->>Planning: Generate workflow JSON
    Planning-->>LCLLM: Return workflow JSON
    LCLLM-->>API: Return workflow
    API-->>WebUI: Display workflow as graph
    
    User->>WebUI: Edit workflow (low-code operations)
    
    User->>WebUI: Enter dialogue message
    WebUI->>API: /api/execute
    API->>LCLLM: execute(task_prompt, workflow, history, input)
    LCLLM->>Executing: Execute with formatted input
    Executing-->>LCLLM: Return response
    LCLLM-->>API: Return response
    API-->>WebUI: Display response to user
```

Sources: [LowCodeLLM/README.md:38-47]()

#### Low-code Operations

LowCodeLLM supports six pre-defined operations for workflow customization:

| Operation | Description |
|-----------|-------------|
| Add Node | Add a new processing step to the workflow |
| Delete Node | Remove a processing step from the workflow |
| Edit Parameters | Modify parameters for a specific node |
| Connect Nodes | Create connections between existing nodes |
| Disconnect Nodes | Remove connections between nodes |
| Reorder Sequence | Change the execution order of nodes |

Sources: [LowCodeLLM/README.md:48-49]()

## Technology Stack & Requirements

The two systems share some common technologies but have different requirements:

```mermaid
graph LR
    subgraph "Core Systems"
        VCG["Visual ChatGPT"]
        LCLLM["LowCodeLLM"]
    end
    
    subgraph "Shared Technologies"
        OpenAIAPI["OpenAI/Azure OpenAI API"]
        LLMs["Large Language Models"]
        Python["Python Libraries"]
    end
    
    VCG --> OpenAIAPI
    VCG --> LLMs
    VCG --> Python
    VCG --> GradioUI["Gradio UI Framework"]
    VCG --> VisualModels["Visual Foundation Models"]
    VCG --> Transformers["Hugging Face Transformers"]
    VCG --> Diffusers["Diffusers Library"]
    
    LCLLM --> OpenAIAPI
    LCLLM --> LLMs
    LCLLM --> Python
    LCLLM --> Docker["Docker Container"]
    LCLLM --> FlaskAPI["Flask API Server"]
    LCLLM --> WebFrontend["Web-based Frontend"]
```

Sources: [README.md:129-138](), [LowCodeLLM/README.md:18-34](), [visual_chatgpt.py:5-42]()

### API Integration

Both systems support integration with OpenAI's services:

| System | OpenAI API | Azure OpenAI Service |
|--------|------------|----------------------|
| Visual ChatGPT | Environment variable: `OPENAI_API_KEY` | Not directly supported |
| LowCodeLLM | Environment variable: `OPENAIKEY` | Supported via `config.ini` (based on `config.template`) |

Sources: [README.md:70-74](), [LowCodeLLM/README.md:27-33](), [LowCodeLLM/config.template:1-5]()

## Key Advantages and Use Cases

TaskMatrix's two systems offer complementary approaches to AI interaction:

| System | Key Advantages | Primary Use Cases |
|--------|---------------|-------------------|
| Visual ChatGPT | Multimodal interaction, extensible visual tool system, template-based customization | Image generation, editing, analysis; visual question answering |
| LowCodeLLM | Controllable generation, user-friendly workflow editing, transparency in LLM decisions | Complex task automation, customized content generation, domain-specific applications |

Sources: [README.md:35-38](), [LowCodeLLM/README.md:51-56]()

The two systems in TaskMatrix represent different research directions in making AI more accessible and controllable, with Visual ChatGPT focusing on multimodal capabilities and LowCodeLLM focusing on human-in-the-loop control over LLM execution.

---

# Page: Visual ChatGPT

# Visual ChatGPT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [visual_chatgpt.py](visual_chatgpt.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Visual ChatGPT, a system that connects ChatGPT with a series of Visual Foundation Models to enable sending and receiving images during chatting. Visual ChatGPT is one of the main components in the TaskMatrix repository. It allows users to have multimodal conversations with ChatGPT by incorporating visual elements, providing a way to understand, generate, and edit images through natural language prompts.

For information on the LowCodeLLM system, the other main component in the TaskMatrix repository, see [LowCodeLLM System](#1.2).

Sources: [README.md:3-5]()

## Overview

Visual ChatGPT bridges the gap between large language models and visual AI capabilities. It leverages ChatGPT as a general interface providing broad understanding across diverse topics, while using Visual Foundation Models as domain experts providing deep knowledge in specific visual domains.

The system follows the philosophy that an AI assistant capable of handling visual tasks needs both general knowledge (from LLMs) and specialized visual understanding (from foundation models). This combination creates a powerful conversational agent that can process, understand, and generate visual content.

```mermaid
graph TD
    subgraph "Visual ChatGPT Architecture"
        User["User"] <--> UI["Gradio UI"]
        UI <--> CB["ConversationBot"]
        CB <--> OpenAI["OpenAI API/ChatGPT"]
        CB <--> Tools["Visual Foundation Models"]
        
        subgraph "Visual Tools"
            Tools --> Captioning["ImageCaptioning"]
            Tools --> VQA["VisualQuestionAnswering"]
            Tools --> Generation["Text2Image"]
            Tools --> Editing["InstructPix2Pix"]
            Tools --> Manipulation["Control/Processing Tools"]
            Tools --> Templates["Template Models"]
        end
    end

    style CB fill:#f9f,stroke:#000
    style Tools fill:#f9f,stroke:#000
```

Sources: [README.md:35-38](), [visual_chatgpt.py:1465-1486]()

## Core Components

The central component of Visual ChatGPT is the `ConversationBot` class, which acts as the orchestrator for the entire system. It manages the interactions between the user, the language model, and the various visual tools.

### ConversationBot

The `ConversationBot` class loads and initializes all the required foundation models and manages the conversation flow. It creates a LangChain agent that can use the visual tools based on user inputs.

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
    
    ConversationBot --> "1..*" Tool: has
    ConversationBot --> "1" OpenAI: uses
    ConversationBot --> "1" ConversationBufferMemory: uses
    
    class Tool {
        +name: string
        +description: string
        +func: function
    }
```

Sources: [visual_chatgpt.py:1465-1552]()

### Visual Tools Management

The system loads visual foundation models as specified by the user. Each tool is implemented as a class with designated inference methods. Tools are decorated with the `@prompts` decorator to provide names and descriptions that help the LLM understand when to use them.

```python
@prompts(name="Get Photo Description",
         description="useful when you want to know what is inside the photo. receives image_path as input.")
def inference(self, image_path):
    # Tool implementation
```

To enable efficient resource usage, users can specify which models to load and on which devices (CPU or specific GPU).

Sources: [visual_chatgpt.py:149-155](), [visual_chatgpt.py:310-318]()

## Conversation Flow

Visual ChatGPT processes both text and image inputs and maintains a conversation memory. The system follows a well-defined flow to handle user interactions:

```mermaid
sequenceDiagram
    participant User
    participant Gradio as "Gradio UI"
    participant Bot as "ConversationBot"
    participant LLM as "OpenAI LLM"
    participant Tools as "Visual Tools"
    
    User->>Gradio: Input text or upload image
    
    alt Image Input
        Gradio->>Bot: run_image(image, state, txt, lang)
        Bot->>Tools: ImageCaptioning.inference(image_filename)
        Tools-->>Bot: Image description
        Bot->>Bot: Update memory with image info
        Bot-->>Gradio: Return state with image reference
        Gradio-->>User: Display image acknowledgment
    else Text Input
        Gradio->>Bot: run_text(text, state)
        Bot->>Bot: Cut dialogue history if needed
        Bot->>LLM: Process input with available tools
        
        loop Tool Selection
            LLM->>LLM: Decide if tool needed
            opt Tool Needed
                LLM->>Tools: Call appropriate tool
                Tools-->>LLM: Return tool result
            end
        end
        
        LLM-->>Bot: Final response
        Bot->>Bot: Process response (replace image paths)
        Bot-->>Gradio: Return updated state
        Gradio-->>User: Display response
    end
```

Sources: [visual_chatgpt.py:1518-1552]()

## Visual Foundation Models

Visual ChatGPT integrates multiple visual foundation models, each specializing in different tasks. These models are grouped into several categories based on their functionality.

### Image Understanding

| Model | Purpose | GPU Memory |
|-------|---------|------------|
| ImageCaptioning | Generates text descriptions of images | 1209 MB |
| VisualQuestionAnswering | Answers questions about image content | 1495 MB |

### Image Generation

| Model | Purpose | GPU Memory |
|-------|---------|------------|
| Text2Image | Generates images from text descriptions | 3385 MB |
| CannyText2Image | Generates images from text + edge maps | 3531 MB |
| LineText2Image | Generates images from text + line drawings | 3529 MB |
| SegText2Image | Generates images from text + segmentation maps | 3529 MB |

### Image Editing and Manipulation

| Model | Purpose | GPU Memory |
|-------|---------|------------|
| InstructPix2Pix | Modifies images based on text instructions | 2827 MB |
| ImageEditing | Template for object removal/replacement | - |
| Inpainting | Fills in parts of images | 3981 MB |
| Image2Canny | Converts images to edge maps | 0 MB |
| Image2Line | Detects straight lines in images | 0 MB |
| Text2Box | Detects objects in images based on text | - |
| Segmenting | Segments objects in images | 919 MB |

Sources: [README.md:102-127](), [visual_chatgpt.py:246-1024]()

## Templates: Advanced Composition

Visual ChatGPT introduces the concept of templates to handle complex tasks that require coordinating multiple foundation models. Templates are defined as classes with the attribute `template_model = True` and can invoke multiple foundation models or establish new workflows.

```mermaid
graph TD
    subgraph "Template System"
        CB["ConversationBot"]
        CB -->|loads| BasicModels["Basic Foundation Models"]
        CB -->|loads| TemplateModels["Template Models"]
        
        BasicModels -->|required by| TemplateModels
        
        subgraph "Example: InfinityOutPainting"
            IOP["InfinityOutPainting"]
            IOP -->|uses| IC["ImageCaptioning"]
            IOP -->|uses| IP["Inpainting"]
            IOP -->|uses| VQA["VisualQuestionAnswering"]
            IOP -->|uses| LLM["OpenAI LLM"]
        end
    end
```

### Template Examples

1. **InfinityOutPainting**: Extends images to any size by:
   - Analyzing the current image with ImageCaptioning
   - Using VQA to understand image style and background
   - Leveraging LLM to imagine the extended parts
   - Applying Inpainting to create the extended image

2. **ObjectSegmenting**: Segments specific objects by:
   - Using Text2Box to locate objects based on text
   - Applying Segmenting to generate masks for the objects

3. **ImageEditing**: Edits images by:
   - Using Text2Box to identify objects to edit
   - Creating masks with Segmenting
   - Applying Inpainting to replace/remove objects

4. **BackgroundRemoving**: Removes image backgrounds by:
   - Using VQA to identify the main object
   - Segmenting the main object
   - Creating a transparent background

Sources: [README.md:16-32](), [visual_chatgpt.py:1184-1462]()

## User Interface and Interaction

Visual ChatGPT uses Gradio to provide a web-based user interface. The interface allows users to:

1. Select language (English or Chinese)
2. Input text prompts
3. Upload images
4. View conversation history

### System Prompts

The system uses carefully crafted prompts to guide the LLM's behavior:

```
Visual ChatGPT is designed to assist with text and visual related tasks...
Visual ChatGPT can not directly read images, but has tools to finish 
different visual tasks... When using tools to generate new image files,
Visual ChatGPT will use other visual question answering tools or
description tools to observe the real image...
```

These prompts ensure the LLM properly understands its capabilities and limitations when dealing with visual content.

Sources: [visual_chatgpt.py:48-90](), [visual_chatgpt.py:1553-1583]()

## Usage Example

A typical interaction with Visual ChatGPT might involve:

1. User uploads an image of a landscape
2. System uses ImageCaptioning to understand the image
3. User asks to "make this landscape look like a painting"
4. System uses InstructPix2Pix to transform the image
5. User asks to "extend this painting to be twice as wide"
6. System uses InfinityOutPainting template to extend the image
7. User asks "what's in the extended part of the image?"
8. System uses VisualQuestionAnswering to analyze the new image

This demonstrates how Visual ChatGPT combines different visual tools to create a seamless multimodal conversation experience.

Sources: [README.md:41-42](), [visual_chatgpt.py:1518-1552]()

## Technical Implementation

### Tool Registration Process

Each visual foundation model is registered as a tool with a name and description using the `@prompts` decorator. This information helps the LLM understand when and how to use each tool.

When the `ConversationBot` initializes, it:
1. Loads basic models specified in the `load_dict`
2. Discovers and instantiates template models whose dependencies are satisfied
3. Collects all inference methods from loaded models and registers them as tools
4. Creates a LangChain agent with these tools and the conversation memory

Sources: [visual_chatgpt.py:1473-1516]()

### File and Image Management

Visual ChatGPT maintains a systematic approach to file management:
- Images are stored in the "image" directory
- Each generated image receives a unique filename
- Filenames contain information about the operations performed
- The system carefully tracks image transformations through filename prefixes

The `get_new_image_name` function ensures proper naming and traceability of image modifications:

```python
def get_new_image_name(org_img_name, func_name="update"):
    # Creates a new filename encoding the transformation history
```

Sources: [visual_chatgpt.py:231-244](), [visual_chatgpt.py:138]()

## Conclusion

Visual ChatGPT represents a significant advancement in multimodal AI systems by connecting language models with visual foundation models. It enables users to have natural conversations that incorporate visual elements, breaking down the barriers between text and image modalities.

The system's modular architecture allows for easy extension with new visual foundation models, while the template system provides a powerful way to combine models for complex tasks. This combination of flexibility and power makes Visual ChatGPT a versatile tool for a wide range of visual-language applications.

---

# Page: Visual ChatGPT Architecture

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

# Page: Visual Foundation Models

# Visual Foundation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [visual_chatgpt.py](visual_chatgpt.py)

</details>



## Purpose and Scope

This page documents the visual foundation models integrated within the TaskMatrix repository, specifically within the Visual ChatGPT system. These models serve as domain experts in visual processing tasks, enabling the Visual ChatGPT system to process, understand, generate, and manipulate images through natural language interaction. For information about the overall Visual ChatGPT architecture, see [Visual ChatGPT Architecture](#1.1.1).

## Visual Foundation Model Overview

Visual foundation models in TaskMatrix are specialized AI models that perform specific vision-related tasks. They extend the capabilities of large language models (LLMs) by providing image processing expertise that LLMs inherently lack.

```mermaid
graph TD
    subgraph "Visual Foundation Models"
        direction TB
        
        subgraph "Image Generation"
            Text2Image["Text2Image"]
            ControlNet["ControlNet-based Models"]
        end
        
        subgraph "Image Understanding"
            ImageCaptioning["ImageCaptioning"]
            VisualQA["VisualQuestionAnswering"]
            Text2Box["Text2Box (Object Detection)"]
            Segmenting["Segmenting"]
        end
        
        subgraph "Image Manipulation"
            InstructPix2Pix["InstructPix2Pix"]
            Inpainting["Inpainting"]
        end
        
        subgraph "Image Transformation"
            Image2X["Image2X Models"]
            X2Image["X2Image Models"]
        end
        
        subgraph "Template Models"
            InfinityOutPainting["InfinityOutPainting"]
            ObjectSegmenting["ObjectSegmenting"]
            ImageEditing["ImageEditing"]
            BackgroundRemoving["BackgroundRemoving"]
        end
        
        ControlNet --> |includes| Image2X
        ControlNet --> |includes| X2Image
    end
```

Sources: [visual_chatgpt.py:246-776](visual_chatgpt.py:246-776), [README.md:105-127](README.md:105-127)

## Core Visual Foundation Models

Visual ChatGPT incorporates a diverse set of visual foundation models, each specialized for different visual processing tasks:

### Image Generation Models

These models generate images from textual descriptions:

1. **Text2Image** - Generates images from text prompts using Stable Diffusion
   - Implementation: Uses StableDiffusionPipeline from diffusers library
   - Memory usage: 3385 MB

### Image Understanding Models

These models extract information from images:

1. **ImageCaptioning** - Generates text descriptions of images
   - Implementation: Uses BLIP (Bootstrapping Language-Image Pre-training) model
   - Memory usage: 1209 MB

2. **VisualQuestionAnswering** - Answers questions about image content
   - Implementation: Uses BLIP-VQA (Visual Question Answering) model
   - Memory usage: 1495 MB

3. **Text2Box** - Detects objects in images based on textual descriptions
   - Implementation: Uses GroundingDINO model
   - Added in recent updates to support object detection

4. **Segmenting** - Segments objects in images
   - Implementation: Uses Segment Anything Model (SAM)
   - Added in recent updates to support image segmentation

### Image Manipulation Models

These models modify existing images:

1. **InstructPix2Pix** - Edits images based on textual instructions
   - Implementation: Uses instruct-pix2pix model
   - Memory usage: 2827 MB

2. **Inpainting** - Fills in parts of an image based on text prompts
   - Implementation: Uses StableDiffusionInpaintPipeline
   - Memory usage: 3981 MB (as ImageEditing)

### Image Transformation Models

These models convert images to specialized representations and back:

1. **ControlNet-based Models** - Set of paired models that:
   - Convert images to specialized representations (edges, depth maps, poses, etc.)
   - Generate new images guided by these representations and text prompts

   | Transformation Type | Image2X Model | X2Image Model | Memory (X2Image) |
   |---------------------|---------------|---------------|------------------|
   | Canny Edge          | Image2Canny   | CannyText2Image | 3531 MB        |
   | Line Detection      | Image2Line    | LineText2Image  | 3529 MB        |
   | Hed Boundary        | Image2Hed     | HedText2Image   | 3529 MB        |
   | Scribble            | Image2Scribble| ScribbleText2Image | 3531 MB     |
   | Pose                | Image2Pose    | PoseText2Image  | 3529 MB        |
   | Segmentation        | Image2Seg     | SegText2Image   | 3529 MB        |
   | Depth               | Image2Depth   | DepthText2Image | 3531 MB        |
   | Normal Map          | Image2Normal  | NormalText2Image| 3529 MB        |

Sources: [visual_chatgpt.py:246-776](visual_chatgpt.py:246-776), [README.md:105-127](README.md:105-127)

## Template Models

TaskMatrix introduced the concept of "templates" to combine multiple foundation models into more complex workflows:

```mermaid
graph TD
    subgraph "Template Model Architecture"
        direction TB
        
        User(["User"])
        ChatGPT["ChatGPT"]
        Template["Template Model"]
        FM1["Foundation Model 1"]
        FM2["Foundation Model 2"]
        FM3["Foundation Model 3"]
        
        User --> |"Request"| ChatGPT
        ChatGPT --> |"Invoke"| Template
        Template --> |"Call"| FM1
        Template --> |"Call"| FM2
        Template --> |"Call"| FM3
        FM1 --> |"Result"| Template
        FM2 --> |"Result"| Template
        FM3 --> |"Result"| Template
        Template --> |"Integrated Result"| ChatGPT
        ChatGPT --> |"Response"| User
    end
```

A template is a pre-defined execution flow that:
1. Contains experiential solutions to complex tasks as determined by humans
2. Can invoke multiple foundation models
3. Can even establish a new ChatGPT session

TaskMatrix includes four template models:

1. **InfinityOutPainting** - Extends images to larger resolutions
   - Uses: ImageCaptioning, Inpainting, VisualQuestionAnswering
   - Example usage: "extend the image to 2048x1024"

2. **ObjectSegmenting** - Segments specific objects based on text descriptions
   - Uses: Text2Box, Segmenting
   - Example usage: "segment the cat in the image"

3. **ImageEditing** - Replaces or removes objects in images
   - Uses: Text2Box, Segmenting, Inpainting
   - Example usage: "remove the car from the image" or "replace the dog with a cat"

4. **BackgroundRemoving** - Removes backgrounds from images
   - Uses: VisualQuestionAnswering, Text2Box, Segmenting
   - Example usage: "remove the background from this image"

Sources: [visual_chatgpt.py:1184-1462](visual_chatgpt.py:1184-1462), [README.md:21-32](README.md:21-32)

## Integration with Visual ChatGPT

The foundation models are integrated into Visual ChatGPT through a tool-based architecture:

```mermaid
graph TD
    subgraph "Visual Foundation Models Integration"
        User(["User"]) --> |"Text/Image Input"| Gradio["Gradio UI"]
        
        Gradio --> |"Image Input"| ConversationBot["ConversationBot"]
        Gradio --> |"Text Input"| ConversationBot
        
        ConversationBot --> |"Initialize"| VFM["Visual Foundation Models"]
        ConversationBot --> |"Create"| Tools["Tools List"]
        ConversationBot --> |"Initialize"| Agent["LangChain Agent"]
        
        subgraph "Visual Foundation Models Loading"
            LoadDict["load_dict Parameter"]
            ModelClass["Model Class (e.g., Text2Image)"]
            Device["Device (e.g., cuda:0)"]
            ModelInstance["Model Instance"]
            
            LoadDict --> |"Parse"| ModelClass
            LoadDict --> |"Parse"| Device
            ModelClass --> |"Initialize with"| ModelInstance
            Device --> |"Initialize on"| ModelInstance
        end
        
        subgraph "Tool Creation"
            ModelInstance --> |"Extract Methods with @prompts"| Tool["Tool"]
            Tool --> |"Add to"| Tools
        end
        
        Agent --> |"Use"| Tools
        Agent --> |"Generate Response"| ConversationBot
        ConversationBot --> |"Return Result"| Gradio
        Gradio --> |"Display"| User
    end
```

The integration process works as follows:

1. **Model Initialization**:
   - Models are initialized based on a `load_dict` parameter that specifies which models to load and on which devices
   - Each model is instantiated with its corresponding device

2. **Tool Registration**:
   - Each model's `inference` methods are decorated with `@prompts` to provide name and description
   - These methods are registered as tools in the LangChain agent

3. **Template Model Loading**:
   - After basic models are loaded, template models that depend on them are automatically detected and initialized
   - They receive instances of their required foundation models as dependencies

4. **Execution Flow**:
   - When a user inputs text, the LangChain agent decides which tool to use
   - The appropriate model's inference method is called with the necessary parameters
   - Results are returned to the agent and then to the user

The example below shows how to load models to specific devices:

```
python visual_chatgpt.py --load "ImageCaptioning_cuda:0,Text2Image_cuda:0"
```

Sources: [visual_chatgpt.py:1466-1552](visual_chatgpt.py:1466-1552), [README.md:76-98](README.md:76-98)

## Memory Usage and Performance Considerations

The memory requirements of visual foundation models vary significantly:

| Model Type | Memory Usage (MB) |
|------------|-------------------|
| Image Understanding | 1209-1495 |
| Image Generation | 3385-3981 |
| Image Transformation | 0-3531 |

When deploying Visual ChatGPT, you should consider:

1. **Device Allocation**: Assign models to appropriate devices based on your hardware
   - Low-memory models can run on CPU
   - High-memory models should be placed on GPUs with sufficient VRAM

2. **Selective Loading**: Only load the models you need for your use case
   - For basic functionality: `ImageCaptioning_cuda:0,Text2Image_cuda:0`
   - For full functionality on high-end hardware, load all models

3. **Image Size Considerations**: Larger images require more memory
   - The system automatically resizes images to manageable dimensions

Sources: [README.md:105-127](README.md:105-127), [visual_chatgpt.py:1558-1584](visual_chatgpt.py:1558-1584)

## Implementation Details

Each visual foundation model is implemented as a Python class with:

1. **Initialization Method**: Loads the necessary models and configurations
2. **Inference Method**: Processes inputs and produces outputs
3. **Prompts Decoration**: Provides metadata for the LangChain agent

Example class structure:

```
class ModelName:
    def __init__(self, device):
        # Load the model on the specified device
        
    @prompts(name="User-Friendly Tool Name",
             description="Detailed description of what the tool does and how to use it")
    def inference(self, inputs):
        # Process inputs
        # Return outputs
```

For template models, the structure includes dependencies:

```
class TemplateModelName:
    template_model = True  # Indicates this is a template model
    
    def __init__(self, DependencyModel1, DependencyModel2):
        # Store references to dependency models
        
    @prompts(name="User-Friendly Tool Name",
             description="Detailed description of what the tool does and how to use it")
    def inference(self, inputs):
        # Use dependency models to implement complex workflow
        # Return results
```

Sources: [visual_chatgpt.py:246-1462](visual_chatgpt.py:246-1462)

---

# Page: Templates and Workflow Examples

# Templates and Workflow Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [visual_chatgpt.py](visual_chatgpt.py)

</details>



This page explains the template system in Visual ChatGPT and provides examples of template-based workflows. Templates allow the system to compose multiple foundation models into complex, multi-step processes without requiring additional training. For information about the core Visual ChatGPT architecture, see [Visual ChatGPT Architecture](#1.1.1), and for details on the foundation models used, see [Visual Foundation Models](#1.1.2).

## What are Templates in Visual ChatGPT?

Templates in Visual ChatGPT are pre-defined execution flows that assist ChatGPT in assembling complex tasks involving multiple foundation models. They contain experiential solutions to complex tasks as determined by humans, and can invoke multiple foundation models or even establish new ChatGPT sessions.

```mermaid
graph TD
    subgraph "Template System"
        U["User Request"] --> CB["ConversationBot"]
        CB --> TM["Template Manager"]
        TM --> T1["Template 1"]
        TM --> T2["Template 2"]
        TM --> T3["Template 3"]
        
        T1 --> FM1["Foundation Model 1"]
        T1 --> FM2["Foundation Model 2"]
        T2 --> FM2
        T2 --> FM3["Foundation Model 3"]
        T3 --> FM1
        T3 --> FM3
    end
    
    style CB stroke-width:2px
    style TM stroke-width:2px
```

Sources: [README.md:22-27](), [visual_chatgpt.py:1184-1462]()

## Template Definition and Structure

Templates are defined as Python classes with the attribute `template_model = True`. This attribute signals to the system that the class represents a template workflow rather than a basic foundation model.

Templates are initialized differently from regular foundation models. In the initialization process, the system:

1. First loads all basic foundation models
2. Then automatically loads template models if their required foundation models are available

```mermaid
sequenceDiagram
    participant User
    participant ConversationBot
    participant FoundationModels
    participant TemplateModels
    
    User->>ConversationBot: Initialize with models
    ConversationBot->>FoundationModels: Load basic models
    FoundationModels-->>ConversationBot: Return loaded models
    ConversationBot->>TemplateModels: Check for template_model=True
    ConversationBot->>TemplateModels: Check required models
    TemplateModels-->>ConversationBot: Initialize valid templates
    ConversationBot-->>User: System ready
```

Sources: [visual_chatgpt.py:1465-1486](), [README.md:22-27]()

### Template Loading Process

The template loading system in Visual ChatGPT is defined in the `ConversationBot.__init__` method:

```mermaid
graph TD
    subgraph "Template Loading"
        A["Load foundation models from load_dict"]
        B["Scan globals() for template_model=True"]
        C["Check if required models are loaded"]
        D["Initialize templates with required models"]
        E["Register template methods as tools"]
        
        A --> B --> C
        C -->|"All required models available"| D
        C -->|"Missing required models"| F["Skip template"]
        D --> E
    end
```

Sources: [visual_chatgpt.py:1474-1493]()

## Existing Template Examples

Visual ChatGPT includes several built-in templates for common complex visual tasks. Here are the main templates:

### InfinityOutPainting

`InfinityOutPainting` is a template that extends an image to any size. It demonstrates the power of templates by seamlessly combining existing foundation models:

```mermaid
graph TD
    subgraph "InfinityOutPainting Workflow"
        A["Input: image + target resolution"] --> B["Create larger canvas"]
        B --> C["Place original image in center"]
        C --> D["Create mask around original"]
        D --> E1["ImageCaption: understand content"]
        E1 --> E2["VQA: analyze style/background"]
        E2 --> E3["Generate expanded content prompt"]
        E3 --> F["Inpaint expanded regions"]
        F --> G{"Size matches\ntarget?"}
        G -->|"No"| B
        G -->|"Yes"| H["Return expanded image"]
    end
```

This template requires three foundation models:
- `ImageCaptioning` to describe the image content
- `VisualQuestionAnswering` to analyze image style and background
- `Inpainting` to fill in the expanded areas

Sources: [visual_chatgpt.py:1184-1279](), [README.md:27-32]()

### ObjectSegmenting

The `ObjectSegmenting` template combines object detection and segmentation to create precise masks of specific objects:

```mermaid
graph TD
    subgraph "ObjectSegmenting Workflow"
        A["Input: image + object description"] --> B["Text2Box: detect object boundaries"]
        B --> C["Get bounding boxes for objects"]
        C --> D["Segmenting: create precise masks"]
        D --> E["Apply masks to original image"]
        E --> F["Return segmented image"]
    end
```

This template requires:
- `Text2Box` for object detection
- `Segmenting` for creating precise masks

Sources: [visual_chatgpt.py:1282-1356](), [README.md:16-19]()

### ImageEditing

The `ImageEditing` template provides functionality to replace or remove objects in images:

```mermaid
graph TD
    subgraph "ImageEditing Workflow"
        A["Input: image + object to replace/remove + replacement"] --> B["Text2Box: locate object"]
        B --> C["Segmenting: create mask"]
        C --> D["Pad mask edges"]
        D --> E["Inpainting: fill with replacement/background"]
        E --> F["Return edited image"]
    end
```

This template combines:
- `Text2Box` for locating objects
- `Segmenting` for creating masks
- `Inpainting` for replacing content

Sources: [visual_chatgpt.py:1357-1416]()

### BackgroundRemoving

The `BackgroundRemoving` template extracts the main object from an image:

```mermaid
graph TD
    subgraph "BackgroundRemoving Workflow"
        A["Input: image"] --> B["VQA: identify main object"]
        B --> C["ObjectSegmenting: create mask"]
        C --> D["Apply mask to create transparency"]
        D --> E["Return object with transparent background"]
    end
```

This template uses:
- `VisualQuestionAnswering` to identify the main object
- `ObjectSegmenting` to create a precise mask
- Applies the mask to create transparency

Sources: [visual_chatgpt.py:1418-1462]()

## Template Integration with ConversationBot

Templates are seamlessly integrated with the ConversationBot system:

```mermaid
graph TD
    subgraph "Template Integration"
        A["User Input"] --> B["ConversationBot"]
        B --> C["Agent.run()"]
        
        C --> D["Foundation Model Tools"]
        C --> E["Template Model Tools"]
        
        E -->|"InfinityOutPainting"| F1["extend image to 2048x1024"]
        E -->|"ObjectSegmenting"| F2["segment cat in image"]
        E -->|"ImageEditing"| F3["replace car with boat"]
        E -->|"BackgroundRemoving"| F4["remove background"]
        
        F1 --> G["Process Result"]
        F2 --> G
        F3 --> G
        F4 --> G
        
        G --> H["User Response"]
    end
```

Sources: [visual_chatgpt.py:1465-1516](), [visual_chatgpt.py:1518-1552]()

## Creating Custom Templates

To create a custom template:

1. Define a class with `template_model = True`
2. Define the `__init__` method with parameters for required foundation models
3. Implement methods with the `@prompts` decorator for user-facing tools
4. Register informative names and descriptions for your template tools

Example template class structure:

```
class MyCustomTemplate:
    template_model = True
    
    def __init__(self, RequiredModel1, RequiredModel2):
        self.model1 = RequiredModel1
        self.model2 = RequiredModel2
        
    @prompts(name="My Custom Tool", 
             description="useful when you want to...")
    def inference(self, inputs):
        # Process inputs
        # Call required models in sequence
        # Return results
```

Sources: [visual_chatgpt.py:1184-1186](), [visual_chatgpt.py:1282-1286](), [visual_chatgpt.py:1357-1359](), [visual_chatgpt.py:1418-1423]()

## Template Loading Process Details

The template loading process in Visual ChatGPT involves these key steps:

1. Scan all classes in the global namespace for the `template_model = True` attribute
2. For each template class, inspect its `__init__` parameters to determine required models
3. Check if all required models are already loaded
4. If requirements are met, initialize the template with references to loaded models
5. Register all methods with the `@prompts` decorator as tools

This approach allows templates to be loaded automatically when their dependencies are available.

| Template | Required Foundation Models |
|----------|----------------------------|
| InfinityOutPainting | ImageCaptioning, Inpainting, VisualQuestionAnswering |
| ObjectSegmenting | Text2Box, Segmenting |
| ImageEditing | Text2Box, Segmenting, Inpainting |
| BackgroundRemoving | VisualQuestionAnswering, Text2Box, Segmenting |

Sources: [visual_chatgpt.py:1474-1493]()

## Example Usage Scenarios

Templates provide pre-defined solutions for common complex tasks:

1. **Image Extension**:
   - User provides an image and desired dimensions
   - System uses `InfinityOutPainting` template to seamlessly expand the image

2. **Object Removal**:
   - User provides an image and object to remove
   - System uses `ImageEditing` template to detect, mask, and inpaint over the object

3. **Background Removal**:
   - User provides an image
   - System uses `BackgroundRemoving` template to identify the main object and create transparency

4. **Object Segmentation**:
   - User provides an image and object description
   - System uses `ObjectSegmenting` template to detect and segment the specified object

Each template encapsulates expert knowledge about how to combine multiple foundation models for optimal results.

Sources: [README.md:27-32](), [visual_chatgpt.py:1264-1279](), [visual_chatgpt.py:1377-1384](), [visual_chatgpt.py:1427-1434](), [visual_chatgpt.py:1291-1308]()

---

# Page: LowCodeLLM System

# LowCodeLLM System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/README.md](LowCodeLLM/README.md)
- [LowCodeLLM/config.template](LowCodeLLM/config.template)
- [assets/low-code-demovideo.mp4](assets/low-code-demovideo.mp4)
- [assets/low-code-llm.png](assets/low-code-llm.png)
- [assets/low-code-operation.png](assets/low-code-operation.png)

</details>



## Purpose and Scope

This document provides a technical overview of the LowCodeLLM system - a novel human-LLM interaction pattern that enables visual programming over Large Language Models (LLMs). LowCodeLLM introduces a low-code interface for creating and executing workflows with LLMs, involving humans in the loop to achieve more controllable and stable responses.

For information about the overall TaskMatrix repository, see [Overview](#1). For details about Visual ChatGPT, the other main component in TaskMatrix, see [Visual ChatGPT](#1.1).

Sources: [LowCodeLLM/README.md:1-7]()

## System Architecture

### High-Level Architecture Diagram

```mermaid
graph TD
    User["User"] <--> WebUI["Web UI (Browser Interface)"]
    WebUI <--> APIServer["Flask API Server"]
    APIServer <--> LCLLM["lowCodeLLM Orchestrator"]
    
    LCLLM --> PlanningLLM["planningLLM"]
    LCLLM --> ExecutingLLM["executingLLM"]
    
    PlanningLLM --> OW1["OpenAIWrapper"]
    ExecutingLLM --> OW2["OpenAIWrapper"]
    
    OW1 --> OpenAI["OpenAI/Azure OpenAI API"]
    OW2 --> OpenAI
```

The LowCodeLLM system consists of the following key components:

| Component | Description |
|-----------|-------------|
| **Web UI** | Browser-based interface for entering prompts, viewing/editing workflows, and seeing results |
| **Flask API Server** | Provides API endpoints for the Web UI to interact with the backend |
| **lowCodeLLM Orchestrator** | Core component that coordinates the planning and execution phases |
| **planningLLM** | LLM instance that generates structured workflows for complex tasks |
| **executingLLM** | LLM instance that executes workflows and generates responses |
| **OpenAIWrapper** | Wrapper around OpenAI/Azure OpenAI API that handles authentication and communication |

Sources: 
- [LowCodeLLM/README.md:38-47]()

## Workflow Process

LowCodeLLM implements a human-in-the-loop process with the following stages:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant API as "Flask API Server"
    participant LCLLM as "lowCodeLLM Orchestrator"
    participant Planning as "planningLLM"
    participant Executing as "executingLLM"
    
    User->>WebUI: Enter task prompt
    WebUI->>API: /api/get_workflow
    API->>LCLLM: get_workflow(task_prompt)
    LCLLM->>Planning: get_workflow(task_prompt)
    Planning-->>LCLLM: JSON workflow
    LCLLM-->>API: workflow
    API-->>WebUI: Display workflow as graph
    
    User->>WebUI: Edit workflow (add/delete/modify nodes or edges)
    
    User->>WebUI: Enter dialogue message
    WebUI->>API: /api/execute
    API->>LCLLM: execute(task_prompt, workflow, history, input)
    LCLLM->>Executing: execute(formatted input)
    Executing-->>LCLLM: response
    LCLLM-->>API: response
    API-->>WebUI: Display response
    WebUI->>User: Show result
```

### Workflow Stages

1. **Workflow Generation**: 
   - User enters a task prompt
   - The planningLLM generates a structured workflow in JSON format
   - The workflow is visualized as a graph in the Web UI

2. **Workflow Editing**:
   - User modifies the generated workflow using predefined low-code operations
   - All edits are accomplished through clicking, dragging, or text editing

3. **Workflow Execution**:
   - User enters a dialogue message to execute the workflow
   - The executingLLM processes the workflow and generates a response
   - The response is displayed to the user

4. **Iterative Refinement**:
   - User can continue to refine the workflow and re-execute until satisfied

Sources:
- [LowCodeLLM/README.md:42-46]()

## API Endpoints

The Flask API Server exposes the following endpoints:

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/get_workflow` | POST | Generate workflow from task prompt | `task_prompt` |
| `/api/execute` | POST | Execute workflow with user input | `task_prompt`, `workflow`, `history`, `input` |

Sources:
- Inferred from workflow process description

## Low-Code Operations

LowCodeLLM supports six predefined low-code operations that allow users to modify workflows:

```mermaid
graph TD
    subgraph "Six Pre-defined Low-code Operations"
        AddNode["Add Node"] --> AddNodeDesc["Create new workflow step"]
        DeleteNode["Delete Node"] --> DeleteNodeDesc["Remove existing step"]
        EditNode["Edit Node"] --> EditNodeDesc["Modify step content/parameters"]
        AddEdge["Add Edge"] --> AddEdgeDesc["Create new connection between steps"]
        DeleteEdge["Delete Edge"] --> DeleteEdgeDesc["Remove connection"]
        EditEdge["Edit Edge"] --> EditEdgeDesc["Modify connection properties"]
    end
```

These operations enable users to have granular control over the workflow structure. All operations are supported through clicking, dragging, or text editing in the Web UI, making the system accessible without requiring programming expertise.

Sources:
- [LowCodeLLM/README.md:48-49]()

## Configuration and Deployment

LowCodeLLM is packaged as a Docker container and supports both OpenAI API and Azure OpenAI Service.

### Configuration

The system uses environment variables or a configuration file for setup:

```
# Sample configuration (based on config.template)
USE_AZURE=True
OPENAIKEY=your-azure-openai-service-key
API_BASE=your-base-url-for-azure
API_VERSION=2023-03-15-preview
MODEL=your-gpt-deployment-name
```

### Docker Setup

```bash
# Clone the repository
git clone https://github.com/microsoft/TaskMatrix.git

# Navigate to LowCodeLLM directory
cd LowCodeLLM

# Build Docker image
docker build -t lowcode:latest .

# Run with OpenAI API key
docker run -p 8888:8888 --env OPENAIKEY={Your_Private_Openai_Key} lowcode:latest

# OR run with Azure OpenAI configuration
docker run -p 8888:8888 --env-file config.ini lowcode:latest
```

After running the container, access the LowCodeLLM demo at http://localhost:8888/

Sources:
- [LowCodeLLM/README.md:14-35]()
- [LowCodeLLM/config.template:1-5]()

## System Advantages

```mermaid
graph TD
    subgraph "Key Advantages"
        ControlGen["Controllable Generation"] --> ControlGenDesc["Tasks decomposed into structured workflows users can modify"]
        FriendlyInt["Friendly Interaction"] --> FriendlyIntDesc["Intuitive workflow visualization reduces prompt engineering"]
        WideApp["Wide Applicability"] --> WideAppDesc["Applicable across domains where human input is valuable"]
    end
```

1. **Controllable Generation**: 
   - Complex tasks are broken down into structured workflows
   - Users control LLM execution through low-code operations
   - Generated responses align better with user requirements

2. **Friendly Interaction**: 
   - Intuitive workflow visualization helps users understand LLM execution logic
   - Low-code operations through GUI enable convenient modification
   - Reduces time spent on prompt engineering

3. **Wide Applicability**: 
   - Applies to complex tasks across various domains
   - Especially useful where human intelligence or preference is necessary
   - Bridges human expertise with LLM capabilities

Sources:
- [LowCodeLLM/README.md:51-56]()

## Complete System Interaction Flow

```mermaid
graph TD
    User["User"] <--> |"1. Enter task prompt"|WebUI["Web UI"]
    User <--> |"3. Edit workflow"|WebUI
    User <--> |"5. Enter dialogue message"|WebUI
    User <--> |"8. View result"|WebUI
    
    WebUI <--> |"2. /api/get_workflow"|APIServer["Flask API Server"]
    WebUI <--> |"6. /api/execute"|APIServer
    
    APIServer --> |"get_workflow()"|LCLLM["lowCodeLLM Orchestrator"]
    APIServer --> |"execute()"|LCLLM
    
    LCLLM --> |"Generate workflow"|PlanningLLM["planningLLM"]
    LCLLM --> |"Execute workflow"|ExecutingLLM["executingLLM"]
    
    PlanningLLM --> OpenAIWrapper1["OpenAIWrapper"]
    ExecutingLLM --> OpenAIWrapper2["OpenAIWrapper"]
    
    OpenAIWrapper1 --> OpenAI["OpenAI/Azure OpenAI API"]
    OpenAIWrapper2 --> OpenAI
    
    subgraph "Low-Code Operations (Step 4)"
        OP1["Add Node"]
        OP2["Delete Node"]
        OP3["Edit Node"]
        OP4["Add Edge"]
        OP5["Delete Edge"]
        OP6["Edit Edge"]
    end
    
    WebUI --> OP1
    WebUI --> OP2
    WebUI --> OP3
    WebUI --> OP4
    WebUI --> OP5
    WebUI --> OP6
    
    subgraph "7. Response Generation"
        ExecutingLLM --> |"Process workflow"|Response["Generated Response"]
        Response --> LCLLM
    end
```

This comprehensive diagram illustrates the complete interaction flow in the LowCodeLLM system, from initial task prompt to final response generation, highlighting the human-in-the-loop editing process.

Sources:
- [LowCodeLLM/README.md:38-47]()

## Related Components

For more detailed information about specific components of the LowCodeLLM system:

- [LowCodeLLM Architecture](#1.2.1) - Detailed architecture explanation
- [LowCodeLLM API Server](#1.2.2) - Documentation of the API server and endpoints
- [LowCodeLLM Web Interface](#1.2.3) - Information about the web interface
- [OpenAI Integration](#1.2.4) - Details about OpenAI and Azure OpenAI integration

Sources:
- TOC information provided in the context

---

# Page: LowCodeLLM Architecture

# LowCodeLLM Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/README.md](LowCodeLLM/README.md)
- [LowCodeLLM/config.template](LowCodeLLM/config.template)
- [LowCodeLLM/src/executingLLM.py](LowCodeLLM/src/executingLLM.py)
- [LowCodeLLM/src/lowCodeLLM.py](LowCodeLLM/src/lowCodeLLM.py)
- [LowCodeLLM/src/planningLLM.py](LowCodeLLM/src/planningLLM.py)

</details>



## Purpose and Scope

This document details the architectural design of the LowCodeLLM system, a novel human-LLM interaction pattern that involves humans in the loop to achieve more controllable and stable responses. The architecture presented here focuses on the core components, their relationships, and the data flow between them. For information about the API server specifically, see [LowCodeLLM API Server](#1.2.2), and for details on the web interface, see [LowCodeLLM Web Interface](#1.2.3).

## Architectural Overview

LowCodeLLM implements a human-in-the-loop workflow system where large language models (LLMs) collaborate with humans to create and execute structured workflows for complex tasks.

```mermaid
graph TD
    User["User"] <--> WebUI["Web UI"]
    WebUI <--> APIServer["Flask API Server"]
    APIServer <--> LCLLM["lowCodeLLM Orchestrator"]
    
    LCLLM --> PLLM["planningLLM"]
    LCLLM --> ELLM["executingLLM"]
    
    PLLM --> OW1["OpenAIWrapper"]
    ELLM --> OW2["OpenAIWrapper"]
    
    OW1 --> OpenAI["OpenAI/Azure OpenAI API"]
    OW2 --> OpenAI
    
    User --> |"1. Enter task prompt"| WebUI
    WebUI --> |"2. Request workflow"| APIServer
    APIServer --> |"3. Get workflow"| LCLLM
    LCLLM --> |"4. Generate workflow"| PLLM
    PLLM --> |"5. Return JSON workflow"| LCLLM
    LCLLM --> |"6. Return workflow"| APIServer
    APIServer --> |"7. Display workflow"| WebUI
    User --> |"8. Edit workflow"| WebUI
    User --> |"9. Enter message"| WebUI
    WebUI --> |"10. Execute workflow"| APIServer
    APIServer --> |"11. Execute with workflow"| LCLLM
    LCLLM --> |"12. Follow workflow steps"| ELLM
    ELLM --> |"13. Return response"| LCLLM
    LCLLM --> |"14. Return response"| APIServer
    APIServer --> |"15. Display response"| WebUI
```

Sources: [LowCodeLLM/README.md:38-47](), [LowCodeLLM/src/lowCodeLLM.py:1-30]()

## Core Components

### lowCodeLLM Orchestrator

The `lowCodeLLM` class serves as the main orchestrator that coordinates between the planning and executing LLMs. It provides the central interface for generating, extending, and executing workflows.

```mermaid
classDiagram
    class "lowCodeLLM" {
        -planningLLM PLLM
        -executingLLM ELLM
        +get_workflow(task_prompt)
        +extend_workflow(task_prompt, current_workflow, step)
        +execute(task_prompt, confirmed_workflow, history, curr_input)
        -_json2txt(workflow_json)
    }
```

Key methods:
- `get_workflow`: Generates a structured workflow based on the task prompt
- `extend_workflow`: Creates a more detailed sub-workflow for a specific step
- `execute`: Processes user input according to the confirmed workflow
- `_json2txt`: Internal utility method for converting JSON workflow to text format

Sources: [LowCodeLLM/src/lowCodeLLM.py:8-47]()

### planningLLM Component

The `planningLLM` class is responsible for generating structured workflows in the form of Standard Operating Procedures (SOPs). It uses a specialized prompt structure to guide the LLM in creating well-formed workflows.

```mermaid
classDiagram
    class "planningLLM" {
        -String prefix
        -String suffix
        -OpenAIWrapper LLM
        -Array messages
        +get_workflow(task_prompt)
        +extend_workflow(task_prompt, current_workflow, step)
        -_txt2json(workflow_txt)
    }
```

Key methods:
- `get_workflow`: Generates a complete workflow for a given task
- `extend_workflow`: Creates a detailed sub-workflow for a specific step
- `_txt2json`: Converts the workflow from text format to JSON

Sources: [LowCodeLLM/src/planningLLM.py:1-105]()

### executingLLM Component

The `executingLLM` class follows the structured workflow to generate responses. It uses the workflow as a guide while interacting with the user, hiding the internal workflow structure from the user's view.

```mermaid
classDiagram
    class "executingLLM" {
        -String prefix
        -String suffix
        -OpenAIWrapper LLM
        -Array messages
        +execute(current_prompt, history)
    }
```

Key method:
- `execute`: Processes the current user input along with the dialogue history and workflow to generate a response

Sources: [LowCodeLLM/src/executingLLM.py:1-42]()

## Workflow Structure and Process

### Workflow Format

Workflows in LowCodeLLM are structured as Standard Operating Procedures (SOPs) with clear steps, descriptions, and conditional jumps.

```mermaid
graph TD
    subgraph "Workflow Structure"
        Step["Step"]
        StepID["StepID (e.g., STEP 1)"]
        StepName["StepName"]
        StepDescription["StepDescription"]
        JumpLogic["JumpLogic (Conditional branches)"]
        Extension["Extension (Sub-steps)"]
        
        Step --> StepID
        Step --> StepName
        Step --> StepDescription
        Step --> JumpLogic
        Step --> Extension
        
        JumpLogic --> Condition["Condition"]
        JumpLogic --> Target["Target Step"]
    end
```

Example workflow step format:
```
STEP 1: [StepName][StepDescription][[[if 'condition1'][Jump to STEP 2]], ...]
```

Sources: [LowCodeLLM/src/planningLLM.py:8-24](), [LowCodeLLM/src/lowCodeLLM.py:31-47]()

### Workflow Generation Process

The process of generating and using a workflow follows these steps:

1. The user provides a task prompt through the web interface
2. The system passes the prompt to the planningLLM to generate a workflow
3. The generated workflow is returned as JSON and displayed to the user
4. The user can edit the workflow using predefined low-code operations
5. The user provides input for the task execution
6. The system passes the workflow and input to the executingLLM
7. The executingLLM follows the workflow to generate a response
8. The response is displayed to the user
9. The user can continue refining the workflow and providing inputs until satisfied

Sources: [LowCodeLLM/README.md:38-47]()

## Implementation Details

### Text-to-JSON Conversion

The workflow is initially generated as text by the planningLLM and then converted to JSON format using regex pattern matching to extract the step ID, name, description, and jump logic.

Key conversion logic:
- The `_txt2json` method in planningLLM parses the text output
- It extracts step components using regex pattern matching
- The JSON structure includes stepId, stepName, stepDescription, jumpLogic, and extension arrays

Sources: [LowCodeLLM/src/planningLLM.py:77-105]()

### JSON-to-Text Conversion

When executing a workflow, the JSON format is converted back to text to be included in the prompt for the executingLLM.

Key conversion logic:
- The `_json2txt` method in lowCodeLLM converts the JSON workflow to text
- It rebuilds the step format with proper brackets and formatting
- It handles both main steps and sub-steps in the extension array

Sources: [LowCodeLLM/src/lowCodeLLM.py:31-47]()

## OpenAI Integration

LowCodeLLM supports both the OpenAI API and Azure OpenAI Service for its LLM capabilities.

```mermaid
graph TD
    subgraph "OpenAI Integration"
        OAW["OpenAIWrapper"]
        OA["OpenAI API"]
        AzOA["Azure OpenAI"]
        Config["Configuration"]
        
        OAW --> |"Uses"| OA
        OAW --> |"Uses"| AzOA
        Config --> |"Configures"| OAW
    end
```

Configuration options:
- Direct OpenAI API key
- Azure OpenAI Service with key, API base URL, API version, and model deployment name

Sources: [LowCodeLLM/README.md:14-35](), [LowCodeLLM/config.template:1-5]()

## Low-Code Operations

LowCodeLLM supports six types of predefined low-code operations that allow users to modify workflows through a graphical interface:

1. Add a step
2. Delete a step
3. Reorder steps
4. Modify step content
5. Add a branch
6. Extend a step

These operations enable users to control LLM execution logic without requiring programming skills.

Sources: [LowCodeLLM/README.md:48-49]()

## Data Flow

The following diagram illustrates the data flow through the LowCodeLLM system:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant API as "API Server"
    participant LCLLM as "lowCodeLLM"
    participant PLLM as "planningLLM"
    participant ELLM as "executingLLM"
    participant OpenAI as "OpenAI/Azure"
    
    User->>WebUI: Enter task prompt
    WebUI->>API: /api/get_workflow
    API->>LCLLM: get_workflow(task_prompt)
    LCLLM->>PLLM: get_workflow(task_prompt)
    PLLM->>OpenAI: Send planning prompt
    OpenAI-->>PLLM: Return text workflow
    PLLM->>PLLM: Convert text to JSON
    PLLM-->>LCLLM: Return JSON workflow
    LCLLM-->>API: Return workflow
    API-->>WebUI: Display workflow as graph
    
    User->>WebUI: Edit workflow
    
    User->>WebUI: Enter dialogue message
    WebUI->>API: /api/execute
    API->>LCLLM: execute(task_prompt, workflow, history, input)
    LCLLM->>LCLLM: Convert JSON to text
    LCLLM->>ELLM: execute(input, history+workflow)
    ELLM->>OpenAI: Send executing prompt
    OpenAI-->>ELLM: Return response
    ELLM-->>LCLLM: Return response
    LCLLM-->>API: Return response
    API-->>WebUI: Display response
    WebUI-->>User: Show result
```

Sources: [LowCodeLLM/src/lowCodeLLM.py:13-29](), [LowCodeLLM/src/planningLLM.py:53-74](), [LowCodeLLM/src/executingLLM.py:34-41]()

## System Requirements and Deployment

LowCodeLLM is designed to be deployed as a Docker container:

```mermaid
graph TD
    subgraph "Deployment"
        Docker["Docker Container"]
        API["Flask API Server"]
        WebUI["Web UI"]
        Config["Configuration (API Keys)"]
        
        Docker --> API
        Docker --> WebUI
        Config --> Docker
    end
```

Deployment options:
- Docker with OpenAI API key provided as environment variable
- Docker with Azure OpenAI configuration provided via config.ini file

Sources: [LowCodeLLM/README.md:14-35](), [LowCodeLLM/config.template:1-5]()

## Summary

The LowCodeLLM architecture provides a novel way for humans and LLMs to collaborate through structured workflows. The system's planning component generates workflows, the user refines them through low-code operations, and the executing component follows these workflows to provide controlled, predictable responses. This architecture addresses key challenges in LLM interaction by making the process more transparent, controllable, and aligned with user requirements.

Sources: [LowCodeLLM/README.md:3-7](), [LowCodeLLM/README.md:51-56]()

---

# Page: LowCodeLLM API Server

# LowCodeLLM API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/Dockerfile](LowCodeLLM/Dockerfile)
- [LowCodeLLM/src/app.py](LowCodeLLM/src/app.py)
- [LowCodeLLM/src/requirements.txt](LowCodeLLM/src/requirements.txt)
- [LowCodeLLM/src/supervisord.conf](LowCodeLLM/src/supervisord.conf)

</details>



## Purpose and Overview

The LowCodeLLM API Server provides the HTTP interface for interacting with the LowCodeLLM system. It exposes endpoints for generating workflows from natural language prompts, extending existing workflows, and executing workflows. This server acts as the middleware between user interfaces (like the web UI described in [LowCodeLLM Web Interface](#1.2.3)) and the core LowCodeLLM functionality.

For details about the overall LowCodeLLM architecture and internal components, see [LowCodeLLM Architecture](#1.2.1).

## Architecture Overview

The API server is built using Flask and follows a straightforward RESTful design. It initializes the core `lowCodeLLM` engine and exposes its functionality through HTTP endpoints.

```mermaid
graph TD
    subgraph "Client Applications"
        WebUI["Web Interface"]
        OtherClients["Other Clients"]
    end
    
    subgraph "LowCodeLLM API Server"
        FlaskApp["app.py Flask Application"]
        CORS["CORS Middleware"]
        Logging["Logging System"]
        APIEndpoints["API Endpoints"]
    end
    
    subgraph "Core Engine"
        LowCodeLLMEngine["lowCodeLLM Class"]
        PlanningLLM["Planning LLM"]
        ExecutingLLM["Executing LLM"]
    end
    
    WebUI --> |"HTTP Requests"| FlaskApp
    OtherClients --> |"HTTP Requests"| FlaskApp
    FlaskApp --> CORS
    FlaskApp --> Logging
    FlaskApp --> APIEndpoints
    APIEndpoints --> |"Function Calls"| LowCodeLLMEngine
    LowCodeLLMEngine --> PlanningLLM
    LowCodeLLMEngine --> ExecutingLLM
```

Sources: [LowCodeLLM/src/app.py:1-66]()

## API Endpoints

The server exposes four main endpoints:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Serves the main application HTML page |
| `/api/get_workflow` | POST | Generates a new workflow from a task prompt |
| `/api/extend_workflow` | POST | Extends an existing workflow with additional steps |
| `/api/execute` | POST | Executes a confirmed workflow with provided input and history |

### Detailed Endpoint Specifications

#### 1. Root Endpoint (`/`)

Returns the main HTML page for the web interface.

```mermaid
sequenceDiagram
    participant Client
    participant FlaskApp as "Flask Application"
    
    Client->>FlaskApp: GET /
    FlaskApp->>Client: Return index.html
```

Sources: [LowCodeLLM/src/app.py:20-22]()

#### 2. Get Workflow Endpoint (`/api/get_workflow`)

```mermaid
sequenceDiagram
    participant Client
    participant APIServer as "API Server"
    participant LLMEngine as "lowCodeLLM Engine"
    participant PlanningLLM
    
    Client->>APIServer: POST /api/get_workflow<br>{task_prompt: "..."}
    APIServer->>LLMEngine: get_workflow(task_prompt)
    LLMEngine->>PlanningLLM: Generate workflow based on prompt
    PlanningLLM-->>LLMEngine: Return structured workflow JSON
    LLMEngine-->>APIServer: Return workflow
    APIServer-->>Client: 200 OK + workflow JSON
    
    alt Error occurs
        APIServer-->>Client: 500 + {errmsg: "internal errors"}
    end
```

**Request Format:**
```json
{
  "task_prompt": "Create a text summarization application"
}
```

**Response Format:**
A JSON structure representing the workflow.

Sources: [LowCodeLLM/src/app.py:24-35]()

#### 3. Extend Workflow Endpoint (`/api/extend_workflow`)

```mermaid
sequenceDiagram
    participant Client
    participant APIServer as "API Server"
    participant LLMEngine as "lowCodeLLM Engine"
    participant PlanningLLM
    
    Client->>APIServer: POST /api/extend_workflow<br>{task_prompt, current_workflow, step}
    APIServer->>LLMEngine: extend_workflow(task_prompt, current_workflow, step)
    LLMEngine->>PlanningLLM: Generate sub-workflow
    PlanningLLM-->>LLMEngine: Return sub-workflow JSON
    LLMEngine-->>APIServer: Return sub-workflow
    APIServer-->>Client: 200 OK + sub-workflow JSON
    
    alt Error occurs
        APIServer-->>Client: 500 + {errmsg: "internal errors"}
    end
```

**Request Format:**
```json
{
  "task_prompt": "Create a text summarization application",
  "current_workflow": { /* existing workflow structure */ },
  "step": "specific step to expand"
}
```

**Response Format:**
A JSON structure representing the sub-workflow to be integrated.

Sources: [LowCodeLLM/src/app.py:37-50]()

#### 4. Execute Endpoint (`/api/execute`)

```mermaid
sequenceDiagram
    participant Client
    participant APIServer as "API Server"
    participant LLMEngine as "lowCodeLLM Engine"
    participant ExecutingLLM
    
    Client->>APIServer: POST /api/execute<br>{task_prompt, confirmed_workflow, curr_input, history}
    APIServer->>LLMEngine: execute(task_prompt, confirmed_workflow, history, curr_input)
    LLMEngine->>ExecutingLLM: Execute workflow with inputs
    ExecutingLLM-->>LLMEngine: Return execution results
    LLMEngine-->>APIServer: Return response
    APIServer-->>Client: 200 OK + response JSON
    
    alt Error occurs
        APIServer-->>Client: 500 + {errmsg: "internal errors"}
    end
```

**Request Format:**
```json
{
  "task_prompt": "Create a text summarization application",
  "confirmed_workflow": { /* final workflow structure */ },
  "curr_input": "Text to be processed by the workflow",
  "history": [ /* previous interactions */ ]
}
```

**Response Format:**
A JSON structure with the execution results.

Sources: [LowCodeLLM/src/app.py:52-66]()

## Error Handling

The API server implements consistent error handling across all endpoints:

1. Each endpoint is wrapped in a try-except block
2. Exceptions are logged with detailed information
3. A generic error message is returned to avoid leaking implementation details
4. Standard HTTP 500 status code is used for all errors

```mermaid
flowchart TD
    A["API Endpoint Handler"] --> B{"Try execution"}
    B -->|"Success"| C["Return result with 200 OK"]
    B -->|"Exception"| D["Log detailed error"]
    D --> E["Return generic error with 500 status"]
```

Sources: [LowCodeLLM/src/app.py:27-35](), [LowCodeLLM/src/app.py:41-50](), [LowCodeLLM/src/app.py:55-66]()

## Deployment Configuration

The LowCodeLLM API Server is designed to be deployed using Docker with Gunicorn as the WSGI server and Supervisord for process management.

### Docker Deployment

```mermaid
flowchart TD
    A["Docker Container"] --> B["Ubuntu 22.04 Base Image"]
    B --> C["Python 3.11"]
    C --> D["Pip Dependencies"]
    D --> E["Flask Application"]
    E --> F["Supervisord"]
    F --> G["Gunicorn WSGI Server"]
    G --> H["Flask App Workers"]
```

The Docker configuration:
- Uses Ubuntu 22.04 as the base image
- Installs Python 3.11 and required dependencies
- Copies application code to /app/src
- Uses Supervisord to manage the Gunicorn process

Sources: [LowCodeLLM/Dockerfile:1-16]()

### Server Configuration

The Gunicorn WSGI server is configured with:
- Binding to 0.0.0.0:8888
- Timeout of 300 seconds for long-running operations
- Gevent worker class for improved concurrency
- Debug-level logging with output capture

Sources: [LowCodeLLM/src/supervisord.conf:1-12]()

## Dependencies

The API server relies on the following key dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Flask | 2.2.5 | Web framework for the API server |
| Flask_Cors | 3.0.10 | Cross-Origin Resource Sharing support |
| openai | 0.27.2 | OpenAI API client for LLM interactions |
| gunicorn | 20.1.0 | WSGI HTTP server |
| gevent | 21.8.0 | Asynchronous networking library |

Sources: [LowCodeLLM/src/requirements.txt:1-6]()

## Integration with Core LowCodeLLM

The API server integrates with the core LowCodeLLM engine through a simple initialization and method calling pattern:

```mermaid
sequenceDiagram
    participant app as "Flask app.py"
    participant lowCodeLLM as "lowCodeLLM Class"
    
    Note over app,lowCodeLLM: Initialization
    app->>lowCodeLLM: Initialize: llm = lowCodeLLM()
    
    Note over app,lowCodeLLM: API Request Handling
    app->>app: Receive HTTP request
    app->>app: Parse request JSON
    app->>lowCodeLLM: Call appropriate method
    lowCodeLLM-->>app: Return result
    app->>app: Format and return HTTP response
```

The core integration points are:
1. Initialization of the lowCodeLLM instance at server startup
2. Calling appropriate methods based on the API endpoint requested
3. Error handling for any exceptions that occur during processing

Sources: [LowCodeLLM/src/app.py:13](), [LowCodeLLM/src/app.py:30](), [LowCodeLLM/src/app.py:45](), [LowCodeLLM/src/app.py:61]()

---

# Page: LowCodeLLM Web Interface

# LowCodeLLM Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/src/index.html](LowCodeLLM/src/index.html)
- [assets/low-code-demovideo.mp4](assets/low-code-demovideo.mp4)
- [assets/low-code-llm.png](assets/low-code-llm.png)
- [assets/low-code-operation.png](assets/low-code-operation.png)

</details>



## Overview

The LowCodeLLM Web Interface provides a graphical user interface for designing, visualizing, and executing AI-powered workflows without requiring extensive programming knowledge. This document describes the interface components, their functionality, and how users can interact with the system through the web UI.

For information about the overall LowCodeLLM system architecture, see [LowCodeLLM Architecture](#1.2.1). For details about the backend API that powers this interface, see [LowCodeLLM API Server](#1.2.2).

Sources: [LowCodeLLM/src/index.html:1-691]()

## Interface Layout

The LowCodeLLM Web Interface is divided into two main sections:

1. **Left Panel**: Contains the task input field and workflow visualization area
2. **Right Panel**: Houses the dialogue interface for interacting with the workflow

The layout is designed to facilitate a human-in-the-loop approach where users can define tasks, visualize and modify the resulting workflows, and then execute them through natural language conversation.

### Interface Structure Diagram

```mermaid
graph TD
    subgraph "LowCodeLLM Web Interface"
        subgraph "Left Panel"
            TaskInput["Task Input Field"]
            WorkflowVisualizer["Workflow Visualizer (G6)"]
            RegenerateButton["Regenerate Button"]
        end
        
        subgraph "Right Panel"
            DialogueHistory["Dialogue History"]
            MessageInput["Message Input"]
            SendButton["Send Button"]
        end
    end
    
    TaskInput --> |"promptConfirm()"|WorkflowVisualizer
    RegenerateButton --> |"promptConfirm()"|WorkflowVisualizer
    MessageInput --> |"diaConfirm()"|DialogueHistory
    SendButton --> |"diaConfirm()"|DialogueHistory
```

Sources: [LowCodeLLM/src/index.html:93-117]()

## Workflow Visualization

The workflow visualization area uses the G6 graph visualization library to display and allow manipulation of workflow steps. Each node in the graph represents a step in the workflow with its description, and edges represent the flow between steps.

### Workflow Visualization Components

```mermaid
graph TD
    subgraph "Workflow Visualizer Components"
        G6Graph["G6 Graph Canvas"]
        ContextMenu["Context Menu Options"]
        EdgeMenu["Edge Menu Options"]
    end
    
    subgraph "Context Menu Actions"
        AddNode["Add Node"]
        DeleteNode["Delete Node"]
        EditNode["Edit Node"]
        MoveForward["Move Forward"]
        ExtendNode["Extend Node"]
        AddCondition["Add Condition"]
    end
    
    subgraph "Edge Menu Actions"
        DeleteEdge["Delete Edge"]
        EditEdge["Edit Edge"]
    end
    
    G6Graph --> ContextMenu
    G6Graph --> EdgeMenu
    ContextMenu --> AddNode
    ContextMenu --> DeleteNode
    ContextMenu --> EditNode
    ContextMenu --> MoveForward
    ContextMenu --> ExtendNode
    ContextMenu --> AddCondition
    EdgeMenu --> DeleteEdge
    EdgeMenu --> EditEdge
```

Sources: [LowCodeLLM/src/index.html:261-520]()

## Interaction Flow

The LowCodeLLM Web Interface enables a specific workflow for users to follow. This section outlines the typical user journey and data flow through the interface.

### User Interaction Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant WebInterface as "Web Interface"
    participant APIServer as "API Server"
    participant LowCodeLLM as "LowCodeLLM System"
    
    User->>WebInterface: Enter task prompt
    WebInterface->>APIServer: POST /api/get_workflow
    Note over WebInterface,APIServer: task_prompt as JSON
    APIServer->>LowCodeLLM: Process task
    LowCodeLLM-->>APIServer: Return workflow
    APIServer-->>WebInterface: Return JSON workflow
    WebInterface-->>User: Display workflow graph
    
    User->>WebInterface: Modify workflow (optional)
    Note over WebInterface: Using context menu options
    
    User->>WebInterface: Enter message
    WebInterface->>APIServer: POST /api/execute
    Note over WebInterface,APIServer: task_prompt, confirmed_workflow, message, history
    APIServer->>LowCodeLLM: Execute workflow
    LowCodeLLM-->>APIServer: Return response
    APIServer-->>WebInterface: Return text response
    WebInterface-->>User: Display response in dialogue
```

Sources: [LowCodeLLM/src/index.html:589-662]()

## Core Functions

The web interface implements several core JavaScript functions to handle interaction with the LowCodeLLM API and manage the workflow visualization.

### Data Conversion Functions

Two key functions handle the conversion between the API's data format and the visualization library's format:

1. `dataToG6()`: Converts the workflow data from the API to a format that the G6 visualization library can render.
2. `G6ToData()`: Converts the modified G6 graph back to a format that can be sent to the API.

### Workflow Generation and Execution

1. `promptConfirm()`: Sends the task prompt to the API to generate a workflow.
2. `diaConfirm()`: Sends the user message along with the current workflow to the API for execution.

### Workflow Manipulation

The interface provides several functions through context menus to manipulate the workflow:
- Add new steps
- Delete steps
- Edit steps
- Move steps
- Extend steps with more detailed sub-steps
- Add conditional branching

Sources: [LowCodeLLM/src/index.html:124-255](), [LowCodeLLM/src/index.html:589-662]()

## API Integration

The web interface interacts with three primary API endpoints:

| Endpoint | Purpose | Request Data | Response |
|----------|---------|--------------|----------|
| `/api/get_workflow` | Generate a workflow based on a task prompt | `task_prompt` | JSON workflow data structure |
| `/api/execute` | Execute the workflow with user input | `task_prompt`, `confirmed_workflow`, `curr_input`, `history` | Text response from LLM |
| `/api/extend_workflow` | Extend a specific step with more detailed sub-steps | `task_prompt`, `current_workflow`, `step` | JSON workflow data for the extension |

### API Communication Diagram

```mermaid
graph TD
    subgraph "Web Interface Components"
        TaskInput["Task Input"]
        WorkflowGraph["Workflow Graph"]
        MessageInput["Message Input"]
        DialogueHistory["Dialogue History"]
    end
    
    subgraph "API Endpoints"
        GetWorkflow["/api/get_workflow"]
        Execute["/api/execute"]
        ExtendWorkflow["/api/extend_workflow"]
    end
    
    TaskInput -->|"promptConfirm()"|GetWorkflow
    GetWorkflow -->|"response.data"|WorkflowGraph
    
    MessageInput -->|"diaConfirm()"|Execute
    WorkflowGraph -->|"G6ToData()"|Execute
    DialogueHistory -->|"history array"|Execute
    Execute -->|"response.data"|DialogueHistory
    
    WorkflowGraph -->|"extend context menu"|ExtendWorkflow
    ExtendWorkflow -->|"response.data"|WorkflowGraph
```

Sources: [LowCodeLLM/src/index.html:589-662](), [LowCodeLLM/src/index.html:405-446]()

## Workflow Data Structure

The workflow is represented as a JSON data structure with the following format:

```
[
  {
    "stepId": "STEP 1",
    "stepName": "Task Name",
    "stepDescription": "Detailed description of this step",
    "jumpLogic": [
      {
        "Condition": "Condition for jumping",
        "Target": "STEP X"
      }
    ],
    "extension": []
  },
  ...
]
```

Each step in the workflow contains:
- `stepId`: Unique identifier for the step
- `stepName`: Short name of the step
- `stepDescription`: Detailed description of what the step does
- `jumpLogic`: Array of conditional jumps to other steps
- `extension`: Array of sub-steps that can further break down this step

Sources: [LowCodeLLM/src/index.html:187-254]()

## User Interface Elements

### Task Definition Area

The task definition area consists of:
- Text input field for entering the task prompt
- Confirm button to generate the workflow
- Regenerate button to create a new workflow for the same task

### Workflow Visualization Area

The workflow visualization area uses G6 to render the workflow as a directed graph:
- Nodes represent steps in the workflow
- Straight edges represent normal flow between steps
- Polyline edges (with red color) represent conditional jumps
- Context menus provide options to modify the workflow

### Dialogue Interface

The dialogue interface consists of:
- Dialogue history display showing the conversation
- Text input field for entering messages
- Send button to submit messages for processing

Sources: [LowCodeLLM/src/index.html:93-117](), [LowCodeLLM/src/index.html:9-91]()

## Styling and Visual Design

The interface uses a simple, functional design with:
- Flexbox layout for the main containers
- Fixed dimensions for the workflow visualization area (800x750px)
- Scrollable dialogue history
- Distinct styling for user messages (blue border, right-aligned) and AI responses (red border, left-aligned)
- Loading indicator for the workflow visualization area

Sources: [LowCodeLLM/src/index.html:9-91]()

## Technical Implementation

The web interface is implemented using:
- HTML for structure
- CSS for styling
- G6 library for graph visualization
- Axios for API communication
- Native JavaScript for event handling and DOM manipulation

The G6 graph is configured with:
- Rectangular nodes for workflow steps
- Custom styling for nodes and edges
- Context menus for node and edge manipulation
- Event listeners for node and edge clicks

Sources: [LowCodeLLM/src/index.html:523-587]()

## Conclusion

The LowCodeLLM Web Interface provides an intuitive, visual way to define, customize, and execute AI workflows without requiring programming expertise. It bridges the gap between natural language task descriptions and structured workflow execution through a human-in-the-loop approach.

The interface allows users to:
1. Define tasks in natural language
2. Visualize the generated workflow
3. Modify the workflow using graphical tools
4. Execute the workflow through conversational interaction
5. Extend and refine specific steps as needed

This makes complex AI capabilities accessible to users with varying levels of technical expertise.

---

# Page: OpenAI Integration

# OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/src/openAIWrapper.py](LowCodeLLM/src/openAIWrapper.py)

</details>



This document covers the integration of OpenAI's language models into the LowCodeLLM system. It details how the system interfaces with both the standard OpenAI API and Azure OpenAI Service, configuration options, and the implementation of the wrapper that manages these interactions. For information about the broader LowCodeLLM architecture, see [LowCodeLLM Architecture](#1.2.1).

## Overview

The LowCodeLLM system leverages OpenAI's language models to power both its planning and execution components. This integration is facilitated through a dedicated wrapper class that abstracts the complexities of API interactions and provides a consistent interface regardless of whether the standard OpenAI API or Azure OpenAI Service is used.

Sources: [LowCodeLLM/src/openAIWrapper.py:1-64]()

## Architecture

The OpenAI integration sits at a critical junction in the LowCodeLLM system, providing the language model capabilities that drive both the planning and execution phases.

### Integration Position in LowCodeLLM

```mermaid
flowchart TD
    subgraph "LowCodeLLM System"
        API["API Server"]
        LCLLM["lowCodeLLM Orchestrator"]
        
        API --> LCLLM
        
        subgraph "LLM Components"
            PLLM["planningLLM"]
            ELLM["executingLLM"]
            LCLLM --> PLLM
            LCLLM --> ELLM
        end
        
        subgraph "OpenAI Integration"
            OW["OpenAIWrapper"]
            PLLM --> OW
            ELLM --> OW
        end
        
        OW --> |"Standard"| OpenAI["OpenAI API"]
        OW --> |"Azure"| AzureOpenAI["Azure OpenAI Service"]
    end
```

Sources: [LowCodeLLM/src/openAIWrapper.py:7-36]()

### Request Flow Through OpenAIWrapper

```mermaid
sequenceDiagram
    participant LLM as "planningLLM/executingLLM"
    participant OW as "OpenAIWrapper"
    participant API as "OpenAI/Azure API"
    
    LLM->>OW: run(prompt)
    OW->>OW: _post_request_chat(messages)
    
    alt use_azure == true
        OW->>API: openai.ChatCompletion.create(engine=engine, ...)
    else use_azure == false
        OW->>API: openai.ChatCompletion.create(model=chat_model_id, ...)
    end
    
    API-->>OW: response
    OW->>OW: Extract content from response
    OW-->>LLM: content, success_flag
```

Sources: [LowCodeLLM/src/openAIWrapper.py:37-63]()

## Implementation Details

The OpenAI integration is implemented through the `OpenAIWrapper` class, which provides a simplified interface to interact with OpenAI's APIs.

### OpenAIWrapper Class

The `OpenAIWrapper` class handles:
1. Configuration for API interactions
2. Selection between standard OpenAI and Azure OpenAI
3. Request formatting and submission
4. Response processing and error handling

```mermaid
classDiagram
    class OpenAIWrapper {
        -key: string
        -use_azure: boolean
        -api_base: string
        -api_version: string
        -engine: string
        -chat_model_id: string
        -temperature: float
        -max_tokens: int
        -top_p: float
        -time_out: int
        +__init__(temperature)
        +run(prompt): tuple
        -_post_request_chat(messages): tuple
    }
```

Sources: [LowCodeLLM/src/openAIWrapper.py:7-36]()

## Configuration

The `OpenAIWrapper` supports two configuration modes:

### Standard OpenAI API Configuration

When using the standard OpenAI API, the wrapper is configured with:
- API key from environment variable `OPENAIKEY`
- Default model: `gpt-3.5-turbo`
- Configurable temperature (set during initialization)
- Fixed parameters:
  - max_tokens: 2048
  - top_p: 1
  - time_out: 7

### Azure OpenAI Service Configuration

When using Azure OpenAI Service, additional environment variables are required:
- `USE_AZURE`: Set to 'true' to use Azure OpenAI
- `API_BASE`: The base URL for Azure OpenAI API
- `API_VERSION`: Azure OpenAI API version
- `MODEL`: The deployment name of your model in Azure

The configuration is determined at initialization time based on environment variables:

| Environment Variable | Purpose | Required For |
|---------------------|---------|-------------|
| `OPENAIKEY` | OpenAI API key | Both standard and Azure |
| `USE_AZURE` | Flag to use Azure ('true' or 'false') | Required to enable Azure |
| `API_BASE` | Azure OpenAI endpoint URL | Azure only |
| `API_VERSION` | Azure OpenAI API version | Azure only |
| `MODEL` | Deployment name in Azure | Azure only |

Sources: [LowCodeLLM/src/openAIWrapper.py:8-36]()

## API Usage

The OpenAIWrapper provides a simple interface to interact with the OpenAI APIs:

### Making Requests

To use the wrapper, initialize it with a temperature value and call the `run` method with a prompt:

```python
wrapper = OpenAIWrapper(temperature=0.7)
response, success = wrapper.run(prompt)
```

Where `prompt` is formatted according to the OpenAI Chat API requirements (an array of message objects).

### Response Handling

The `run` method returns a tuple containing:
1. The response content (string) or an empty string if the request failed
2. A boolean indicating success or failure

Sources: [LowCodeLLM/src/openAIWrapper.py:37-63]()

## Error Handling

The `OpenAIWrapper` implements basic error handling:

- All exceptions during API calls are caught
- In case of an error, the wrapper returns an empty string and a failure flag
- No detailed error information is returned to the caller
- API timeouts are not explicitly handled beyond the default OpenAI library behavior

Sources: [LowCodeLLM/src/openAIWrapper.py:61-63]()

## Integration with LowCodeLLM Components

The `OpenAIWrapper` is used by both the planning and executing LLM components:

```mermaid
flowchart TD
    subgraph "LowCodeLLM Components Using OpenAI"
        PLLM["planningLLM"]
        ELLM["executingLLM"]
        
        subgraph "Shared OpenAI Interface"
            OW["OpenAIWrapper"]
            PLLM --> |"Create workflow"| OW
            ELLM --> |"Execute tasks"| OW
        end
        
        OW --> |"API Requests"| OpenAI["OpenAI APIs"]
    end
    
    subgraph "Configuration Sources"
        ENV["Environment Variables"]
        ENV --> OW
    end
```

Sources: [LowCodeLLM/src/openAIWrapper.py:7-63]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/README.md](LowCodeLLM/README.md)
- [LowCodeLLM/config.template](LowCodeLLM/config.template)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [visual_chatgpt.py](visual_chatgpt.py)

</details>



This document provides a comprehensive guide for installing and configuring the TaskMatrix repository components. It covers both primary systems in the repository: Visual ChatGPT and LowCodeLLM. For conceptual understanding of these systems, see [Overview](#1).

## System Overview

TaskMatrix consists of two main components with different installation procedures:

```mermaid
graph TB
    subgraph "TaskMatrix Installation"
        VC["Visual ChatGPT"]
        LC["LowCodeLLM"]
        
        VC -->|"Python environment<br>foundation models"| VCSetup["Visual ChatGPT Setup"]
        LC -->|"Docker-based<br>container"| LCSetup["LowCodeLLM Setup"]
    end
    
    VCSetup --> VCAPI["OpenAI API Key"]
    LCSetup --> LCAPI["OpenAI/Azure OpenAI"]
    
    VCAPI --> VCRun["Run Visual ChatGPT"]
    LCAPI --> LCRun["Run LowCodeLLM"]
```

Sources: [README.md:50-100](), [LowCodeLLM/README.md:14-36]()

## Prerequisites

Before installing TaskMatrix components, ensure you have the following prerequisites:

| Requirement | Visual ChatGPT | LowCodeLLM |
|-------------|----------------|------------|
| Python      | 3.8 | 3.8+ (via Docker) |
| GPU Support | Optional, recommended for performance | Not required |
| API Keys    | OpenAI API Key | OpenAI API Key or Azure OpenAI Service credentials |
| Docker      | Not required | Required |
| Disk Space  | ~10GB (with models) | ~2GB |

Sources: [README.md:59-65](), [LowCodeLLM/README.md:25-27]()

## Installation Process

### 1. Clone the Repository

Start by cloning the TaskMatrix repository:

```bash
git clone https://github.com/microsoft/TaskMatrix.git
```

Sources: [README.md:53-54]()

### 2. Visual ChatGPT Setup

Visual ChatGPT requires a Python environment with specific dependencies and foundation models.

#### 2.1 Environment Setup

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Navigate to visual-chatgpt directory"]
    B --> C["Create conda environment"]
    C --> D["Activate environment"]
    D --> E["Install requirements"]
    E --> F["Configure OpenAI API Key"]
    F --> G["Launch Visual ChatGPT"]
```

Follow these steps to set up the Visual ChatGPT environment:

1. Navigate to the visual-chatgpt directory:
   ```bash
   cd visual-chatgpt
   ```

2. Create a new Python environment:
   ```bash
   conda create -n visgpt python=3.8
   ```

3. Activate the environment:
   ```bash
   conda activate visgpt
   ```

4. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   pip install git+https://github.com/IDEA-Research/GroundingDINO.git
   pip install git+https://github.com/facebookresearch/segment-anything.git
   ```

5. Configure your OpenAI API key:
   - For Linux/macOS:
     ```bash
     export OPENAI_API_KEY=your_openai_api_key
     ```
   - For Windows:
     ```bash
     set OPENAI_API_KEY=your_openai_api_key
     ```

Sources: [README.md:57-74]()

#### 2.2 Launch Options

You can launch Visual ChatGPT with different configurations depending on your hardware capabilities. The `--load` parameter specifies which foundation models to load and where (CPU or GPU).

```bash
# For CPU users
python visual_chatgpt.py --load ImageCaptioning_cpu,Text2Image_cpu

# For GPU users (e.g., Google Colab with Tesla T4)
python visual_chatgpt.py --load "ImageCaptioning_cuda:0,Text2Image_cuda:0"
```

The model loading format follows this pattern:
```
ModelName_device
```
Where:
- `ModelName` is one of the available foundation models
- `device` is either `cpu` or `cuda:N` (where N is the GPU device number)

Multiple models are separated by commas.

Sources: [README.md:76-98](), [visual_chatgpt.py:245-299]()

#### 2.3 GPU Memory Requirements

Visual foundation models have different GPU memory requirements. Plan your model loading based on your available GPU memory:

| Foundation Model        | GPU Memory (MB) |
|------------------------|-----------------|
| ImageEditing           | 3981            |
| InstructPix2Pix        | 2827            |
| Text2Image             | 3385            |
| ImageCaptioning        | 1209            |
| Image2Canny            | 0               |
| CannyText2Image        | 3531            |
| Image2Line             | 0               |
| LineText2Image         | 3529            |
| VisualQuestionAnswering| 1495            |
| *And others...*        | *Varies*        |

For the full list, refer to the README.md file.

Sources: [README.md:102-127]()

### 3. LowCodeLLM Setup

LowCodeLLM is deployed using Docker, which simplifies the setup process by encapsulating all dependencies.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Navigate to LowCodeLLM directory"]
    B --> C["Build Docker image"]
    C --> D["Configure API access"]
    D --> E["Run Docker container"]
    E --> F["Access web interface"]
```

Follow these steps to set up LowCodeLLM:

1. Navigate to the LowCodeLLM directory:
   ```bash
   cd LowCodeLLM
   ```

2. Build the Docker image:
   ```bash
   docker build -t lowcode:latest .
   ```

3. Run the Docker container with API configuration:
   
   - **Option 1**: Using OpenAI API directly:
     ```bash
     docker run -p 8888:8888 --env OPENAIKEY=your_openai_api_key lowcode:latest
     ```
   
   - **Option 2**: Using Azure OpenAI Service:
     - Create a configuration file by copying the template:
       ```bash
       cp config.template config.ini
       ```
     - Edit config.ini with your Azure OpenAI Service details
     - Run the container with the configuration:
       ```bash
       docker run -p 8888:8888 --env-file config.ini lowcode:latest
       ```

4. Access the web interface by navigating to:
   ```
   http://localhost:8888/
   ```

Sources: [LowCodeLLM/README.md:18-35](), [LowCodeLLM/config.template:1-5]()

## System Architecture

### Visual ChatGPT Architecture

The Visual ChatGPT system connects language models with visual foundation models through a central ConversationBot that manages tools:

```mermaid
graph TD
    subgraph "visual_chatgpt.py"
        CB["ConversationBot"]
        LLM["OpenAI LLM<br>Interface"]
        TM["Tool Manager"]
    end
    
    subgraph "Visual Foundation Models"
        IC["ImageCaptioning"]
        T2I["Text2Image"]
        IP2P["InstructPix2Pix"]
        VQA["VisualQuestionAnswering"]
        Seg["Segmenting"]
        Other["Other Models..."]
    end
    
    CB --> LLM
    CB --> TM
    TM --> IC
    TM --> T2I
    TM --> IP2P
    TM --> VQA
    TM --> Seg
    TM --> Other
    
    User["User"] <--> |"Gradio UI"| CB
```

This architecture allows Visual ChatGPT to process both text and image inputs, using the appropriate foundation models as needed.

Sources: [visual_chatgpt.py:138-320](), [README.md:44-47]()

### LowCodeLLM Architecture

LowCodeLLM provides a Docker-containerized system with planning and executing components:

```mermaid
graph TD
    subgraph "Docker Container"
        API["Flask API<br>Server"]
        Planning["planningLLM"]
        Executing["executingLLM"]
        WebUI["Web Interface"]
    end
    
    subgraph "External Services"
        OAI["OpenAI API / Azure OpenAI"]
    end
    
    User["User"] <--> |"Browser"| WebUI
    WebUI <--> API
    API <--> Planning
    API <--> Executing
    Planning <--> OAI
    Executing <--> OAI
```

This architecture enables a human-in-the-loop approach to working with LLMs through a visual workflow interface.

Sources: [LowCodeLLM/README.md:38-47]()

## Verification and Troubleshooting

After installation, verify that the systems are working correctly:

### Visual ChatGPT Verification

1. Check that Visual ChatGPT launches without errors
2. Verify that the specified models are loaded correctly
3. Test a simple prompt, such as generating an image or captioning an uploaded image

Common issues:
- Missing dependencies: Ensure all requirements are installed
- OpenAI API key not recognized: Verify the environment variable is set correctly
- GPU memory issues: Try loading fewer models or use CPU mode

### LowCodeLLM Verification

1. Ensure the Docker container is running (`docker ps`)
2. Access the web interface at http://localhost:8888/
3. Try creating a simple workflow to verify communication with the API

Common issues:
- Docker container fails to start: Check logs with `docker logs`
- API connection issues: Verify your API key and/or Azure configuration
- Web interface not loading: Check if port 8888 is available

## Conclusion

You have now successfully set up the TaskMatrix repository components. For information on using these systems, refer to the relevant documentation sections:

- For Visual ChatGPT usage, see [Visual ChatGPT Architecture](#1.1.1)
- For LowCodeLLM usage, see [LowCodeLLM System](#1.2)

Sources: [README.md:1-47](), [LowCodeLLM/README.md:1-16]()

---

# Page: Visual ChatGPT Setup

# Visual ChatGPT Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [visual_chatgpt.py](visual_chatgpt.py)

</details>



This document provides technical instructions for setting up and configuring Visual ChatGPT from the TaskMatrix repository. Visual ChatGPT connects ChatGPT with various visual foundation models to enable sending and receiving images during conversation. For information about the system architecture and usage, see [Visual ChatGPT Architecture](#1.1.1).

## 1. System Requirements

### 1.1 Hardware Requirements

- **CPU**: x86-64 compatible processor
- **RAM**: 8GB minimum (16GB+ recommended)
- **GPU**: Optional but recommended for performance
  - CUDA-compatible NVIDIA GPU
  - Memory requirements vary by model (see Section 4.3)

### 1.2 Software Dependencies

- **Python**: Version 3.8
- **CUDA**: For GPU acceleration (if available)
- **OpenAI API Key**: Required for ChatGPT functionality
- **Python Packages**: Listed in `requirements.txt`

Sources: [README.md:50-69](), [requirements.txt:1-30]()

## 2. Installation Process

The following diagram illustrates the Visual ChatGPT setup process:

```mermaid
flowchart TD
    A["git clone TaskMatrix"] --> B["cd visual-chatgpt"]
    B --> C["conda create -n visgpt python=3.8"]
    C --> D["conda activate visgpt"]
    D --> E["pip install -r requirements.txt"]
    E --> F["Install GroundingDINO & segment-anything"]
    F --> G["Set OPENAI_API_KEY"]
    G --> H["python visual_chatgpt.py --load 'Models_devices'"]
```

### 2.1 Repository Setup

Clone the TaskMatrix repository and navigate to the project directory:

```bash
git clone https://github.com/microsoft/TaskMatrix.git
cd TaskMatrix
```

Sources: [README.md:53-57]()

### 2.2 Environment Configuration

Create and activate a dedicated conda environment:

```bash
conda create -n visgpt python=3.8
conda activate visgpt
```

Sources: [README.md:59-63]()

### 2.3 Dependency Installation

Install the required Python packages:

```bash
pip install -r requirements.txt
pip install git+https://github.com/IDEA-Research/GroundingDINO.git
pip install git+https://github.com/facebookresearch/segment-anything.git
```

Key dependencies include:
- `langchain`: For agent functionality
- `torch` and `torchvision`: For model operations
- `diffusers`: For Stable Diffusion models
- `transformers`: For language and vision models
- `gradio`: For the web interface

Sources: [README.md:65-68](), [requirements.txt:1-30]()

## 3. API Configuration

Set your OpenAI API key as an environment variable:

For Linux/Mac:
```bash
export OPENAI_API_KEY={Your_Private_Openai_Key}
```

For Windows:
```bash
set OPENAI_API_KEY={Your_Private_Openai_Key}
```

This API key is used by the `OpenAI` LLM instance in the `ConversationBot` class.

Sources: [README.md:70-74](), [visual_chatgpt.py:1494]()

## 4. Visual ChatGPT Components

The following diagram shows the relationship between components during initialization:

```mermaid
classDiagram
    class ConversationBot {
        +dict models
        +list tools
        +OpenAI llm
        +ConversationBufferMemory memory
        +__init__(load_dict)
        +init_agent(lang)
        +run_text(text, state)
        +run_image(image, state, txt, lang)
    }
    
    class FoundationModels {
        +ImageCaptioning
        +Text2Image
        +InstructPix2Pix
        +VisualQuestionAnswering
        +Segmenting
        +Text2Box
        +Inpainting
        +etc...
    }
    
    class TemplateModels {
        +InfinityOutPainting
        +ObjectSegmenting
        +ImageEditing
        +BackgroundRemoving
    }
    
    class Tool {
        +name
        +description
        +func
    }
    
    ConversationBot *-- FoundationModels : loads based on load_dict
    ConversationBot *-- TemplateModels : loads if dependencies met
    ConversationBot *-- Tool : creates from inference methods
```

### 4.1 Foundation Models

Visual ChatGPT uses various foundation models implemented as classes:

| Model Class | Description | Memory Usage (MB) |
|-------------|-------------|------------------|
| `ImageCaptioning` | Generate descriptions of images | 1209 |
| `Text2Image` | Generate images from text | 3385 |
| `InstructPix2Pix` | Edit images based on instructions | 2827 |
| `VisualQuestionAnswering` | Answer questions about images | 1495 |
| `Segmenting` | Segment objects in images | 919 |
| `Text2Box` | Detect objects in images | - |
| `Inpainting` | Fill in parts of images | - |
| `Image2Canny`/`CannyText2Image` | Edge detection and generation | 0/3531 |
| `Image2Line`/`LineText2Image` | Line detection and generation | 0/3529 |
| `Image2Depth`/`DepthText2Image` | Depth estimation and generation | 0/3531 |
| `Image2Scribble`/`ScribbleText2Image` | Sketch generation and use | 0/3531 |

Each model class has an `inference` method decorated with `@prompts` that defines its name and description for the agent.

Sources: [README.md:102-127](), [visual_chatgpt.py:246-799]()

### 4.2 Template Models

Template models combine foundation models for complex tasks:

| Template Model | Description | Dependencies |
|----------------|-------------|--------------|
| `InfinityOutPainting` | Extend images to larger size | `ImageCaptioning`, `Inpainting`, `VisualQuestionAnswering` |
| `ObjectSegmenting` | Segment specific objects | `Text2Box`, `Segmenting` |
| `ImageEditing` | Edit objects in images | `Text2Box`, `Segmenting`, `Inpainting` |
| `BackgroundRemoving` | Remove image backgrounds | `VisualQuestionAnswering`, `Text2Box`, `Segmenting` |

Template models are identified by the class attribute `template_model = True` and are automatically loaded if their dependencies are available.

Sources: [README.md:15-31](), [visual_chatgpt.py:1184-1462]()

### 4.3 Memory Requirements

The following table shows GPU memory usage for each foundation model:

| Foundation Model | GPU Memory (MB) |
|------------------|------------------|
| `ImageEditing` | 3981 |
| `InstructPix2Pix` | 2827 |
| `Text2Image` | 3385 |
| `ImageCaptioning` | 1209 |
| `Image2Canny` | 0 |
| `CannyText2Image` | 3531 |
| `Image2Line` | 0 |
| `LineText2Image` | 3529 |
| `Image2Hed` | 0 |
| `HedText2Image` | 3529 |
| `Image2Scribble` | 0 |
| `ScribbleText2Image` | 3531 |
| `Image2Pose` | 0 |
| `PoseText2Image` | 3529 |
| `Image2Seg` | 919 |
| `SegText2Image` | 3529 |
| `Image2Depth` | 0 |
| `DepthText2Image` | 3531 |
| `Image2Normal` | 0 |
| `NormalText2Image` | 3529 |
| `VisualQuestionAnswering` | 1495 |

Consider these requirements when choosing which models to load on which devices.

Sources: [README.md:102-127]()

## 5. Launching Visual ChatGPT

The following diagram shows the initialization process when launching Visual ChatGPT:

```mermaid
sequenceDiagram
    participant User
    participant CMD as Command Line
    participant VCG as visual_chatgpt.py
    participant CB as ConversationBot
    participant Models as Foundation Models
    participant Gradio as Web Interface
    
    User->>CMD: python visual_chatgpt.py --load "Model1_device,Model2_device"
    CMD->>VCG: parse_args()
    VCG->>VCG: load_dict = {Model1: device, Model2: device}
    VCG->>CB: ConversationBot(load_dict)
    CB->>Models: Load specified models on devices
    CB->>CB: Load template models if dependencies available
    CB->>CB: Create tools from inference methods
    CB->>CB: Initialize OpenAI LLM and memory
    VCG->>Gradio: Initialize interface
    Gradio->>User: Launch web server on port 7861
```

### 5.1 Command Line Interface

Launch Visual ChatGPT using the `visual_chatgpt.py` script with the `--load` parameter:

```bash
python visual_chatgpt.py --load "ModelName_device,AnotherModel_device"
```

The command-line arguments are parsed to create a dictionary mapping model names to devices.

Sources: [README.md:76-82](), [visual_chatgpt.py:1558-1561]()

### 5.2 Model Loading Syntax

The `--load` parameter format:
```
ModelName_device,AnotherModel_device,...
```

Where:
- `ModelName`: One of the foundation model classes
- `device`: Either `cpu` or `cuda:n` (n = GPU index)

Examples:
- `ImageCaptioning_cpu`: Load ImageCaptioning on CPU
- `Text2Image_cuda:0`: Load Text2Image on GPU 0
- `ImageCaptioning_cpu,Text2Image_cuda:0`: Load both models on different devices

Sources: [README.md:76-82](), [visual_chatgpt.py:1561]()

### 5.3 Recommended Configurations

#### 5.3.1 CPU-Only Systems

```bash
python visual_chatgpt.py --load "ImageCaptioning_cpu,Text2Image_cpu"
```

#### 5.3.2 Single GPU Systems (e.g., Tesla T4 15GB)

```bash
python visual_chatgpt.py --load "ImageCaptioning_cuda:0,Text2Image_cuda:0"
```

#### 5.3.3 Multi-GPU Systems (e.g., 4x Tesla V100 32GB)

```bash
python visual_chatgpt.py --load "Text2Box_cuda:0,Segmenting_cuda:0,Inpainting_cuda:0,ImageCaptioning_cuda:0,Text2Image_cuda:1,Image2Canny_cpu,CannyText2Image_cuda:1,Image2Depth_cpu,DepthText2Image_cuda:1,VisualQuestionAnswering_cuda:2,InstructPix2Pix_cuda:2,Image2Scribble_cpu,ScribbleText2Image_cuda:2,SegText2Image_cuda:2,Image2Pose_cpu,PoseText2Image_cuda:2,Image2Hed_cpu,HedText2Image_cuda:3,Image2Normal_cpu,NormalText2Image_cuda:3,Image2Line_cpu,LineText2Image_cuda:3"
```

These configurations are recommended based on available hardware.

Sources: [README.md:84-98]()

### 5.4 Web Interface

After launching, the Gradio web interface is available at:
```
http://localhost:7861
```

The server is configured to listen on all interfaces (0.0.0.0) on port 7861.

Sources: [visual_chatgpt.py:1563-1583]()

## 6. Runtime Flow

The following diagram illustrates how Visual ChatGPT processes user inputs:

```mermaid
flowchart TD
    A["User Input"] --> B{"Text or Image?"}
    B -->|"Text"| C["run_text()"]
    B -->|"Image"| D["run_image()"]
    
    C -->|"agent(input)"| E["OpenAI LLM processes input"]
    E -->|"Decides which tool to use"| F["tool.func(args)"]
    F --> G["Update state and return"]
    
    D --> H["Save image with UUID"]
    H --> I["ImageCaptioning.inference()"]
    I --> J["Add to memory buffer"]
    J --> K["Update state and return"]
    
    F -->|"Model inference methods"| L["Foundation Model Processing"]
    L --> M["Save result as new image"]
    M --> G
```

### 6.1 Initialization Process

When Visual ChatGPT starts, the `ConversationBot.__init__` method performs:

1. Load foundation models specified in `load_dict`
2. Load template models if dependencies are available
3. Create tools from model inference methods
4. Initialize the OpenAI LLM and conversation memory

Sources: [visual_chatgpt.py:1465-1496]()

### 6.2 User Interaction Flow

1. User interacts via the Gradio interface
2. For text inputs: `run_text()` processes the input using the LangChain agent
3. For image inputs: `run_image()` saves the image and gets a caption
4. The agent decides which tools to use based on the input
5. Tools call model inference methods to process data
6. Results are returned to the user via the Gradio interface

Sources: [visual_chatgpt.py:1518-1552]()

## 7. Troubleshooting

### 7.1 Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| CUDA out of memory | Reduce loaded models or move some to CPU |
| Module not found | Verify all dependencies are installed |
| OpenAI API errors | Check your API key is correctly set |
| Image directory issues | Ensure `image` directory exists |

Sources: [visual_chatgpt.py:138](), [README.md:102-127]()

### 7.2 Debugging Tips

1. Check console output for error messages
2. Review model loading status in initialization logs
3. Monitor conversation buffer usage with `print(self.agent.memory.buffer)`
4. Verify GPU memory usage with `nvidia-smi`

Sources: [visual_chatgpt.py:1486](), [visual_chatgpt.py:1524-1525]()

### 7.3 Special Features Setup

To use object detection and segmentation features:
```bash
python visual_chatgpt.py --load "Text2Box_cuda:0,Segmenting_cuda:0,Inpainting_cuda:0,ImageCaptioning_cuda:0"
```

Then use prompts like:
- "find xxx in the image"
- "segment xxx in the image"

For infinite outpainting:
```bash
python visual_chatgpt.py --load "Inpainting_cuda:0,ImageCaptioning_cuda:0,VisualQuestionAnswering_cuda:0"
```

Then use prompts like:
- "extend the image to 2048x1024"

Sources: [README.md:15-31]()

---

# Page: LowCodeLLM Setup

# LowCodeLLM Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/Dockerfile](LowCodeLLM/Dockerfile)
- [LowCodeLLM/README.md](LowCodeLLM/README.md)
- [LowCodeLLM/config.template](LowCodeLLM/config.template)
- [LowCodeLLM/src/requirements.txt](LowCodeLLM/src/requirements.txt)
- [LowCodeLLM/src/supervisord.conf](LowCodeLLM/src/supervisord.conf)

</details>



This document provides comprehensive instructions for setting up and configuring the LowCodeLLM system, which implements a human-in-the-loop approach to interacting with language models through a visual programming interface. 

For a general overview of the LowCodeLLM system and its capabilities, see [LowCodeLLM System](#1.2).

## System Requirements

LowCodeLLM is designed to run in a Docker container, which simplifies the setup process by handling dependencies automatically. Before beginning, you'll need:

- Docker installed on your system
- An OpenAI API key or Azure OpenAI Service credentials
- Git (for cloning the repository)

Sources: [LowCodeLLM/README.md:14-16]()

## Setup Process Overview

The following diagram illustrates the overall setup process for LowCodeLLM:

```mermaid
flowchart TD
    start["Start Setup"] --> clone["1. Clone Repository"]
    clone --> build["2. Build Docker Image"]
    build --> config{"3. Choose API Configuration"}
    config -->|"OpenAI API"| openai["Configure with OpenAI Key"]
    config -->|"Azure OpenAI"| azure["Configure with config.ini"]
    openai --> run["4. Run Docker Container"]
    azure --> run
    run --> access["5. Access Web Interface"]
```

Sources: [LowCodeLLM/README.md:18-35]()

## Detailed Setup Instructions

### 1. Clone the Repository

First, clone the TaskMatrix repository and navigate to the LowCodeLLM directory:

```bash
git clone https://github.com/microsoft/TaskMatrix.git
cd TaskMatrix/LowCodeLLM
```

Sources: [LowCodeLLM/README.md:18-23]()

### 2. Build the Docker Image

Build the Docker image using the provided Dockerfile:

```bash
docker build -t lowcode:latest .
```

This command creates a Docker image named "lowcode" with the "latest" tag.

Sources: [LowCodeLLM/README.md:25-26](), [LowCodeLLM/Dockerfile:1-15]()

### 3. Configure API Access

LowCodeLLM supports two API options for accessing large language models:

#### Option A: Using OpenAI API

If you're using the standard OpenAI API, you only need to provide your API key when running the container:

```bash
docker run -p 8888:8888 --env OPENAIKEY=your_openai_api_key lowcode:latest
```

Replace `your_openai_api_key` with your actual OpenAI API key.

Sources: [LowCodeLLM/README.md:28-29]()

#### Option B: Using Azure OpenAI Service

If you're using Azure OpenAI Service, follow these steps:

1. Create a configuration file by copying the template:

```bash
cp config.template config.ini
```

2. Edit `config.ini` with your Azure OpenAI Service details:

```ini
USE_AZURE=True
OPENAIKEY=your-azure-openai-service-key
API_BASE=your-base-url-for-azure
API_VERSION=2023-03-15-preview
MODEL=your-gpt-deployment-name
```

3. Run the container with the configuration file:

```bash
docker run -p 8888:8888 --env-file config.ini lowcode:latest
```

Sources: [LowCodeLLM/README.md:31-34](), [LowCodeLLM/config.template:1-5]()

## Docker Container Architecture

The following diagram illustrates the architecture of the LowCodeLLM Docker container and how its components interact:

```mermaid
graph TD
    subgraph "Docker Container"
        supervisor["supervisord.conf"]
        gunicorn["gunicorn"]
        flask["Flask App (app.py)"]
        dependencies["Dependencies:
        - Flask 2.2.5
        - Flask_Cors 3.0.10
        - openai 0.27.2
        - gunicorn 20.1.0
        - gevent 21.8.0"]
    end
    
    subgraph "External Components"
        openai_api["OpenAI/Azure OpenAI API"]
        browser["Web Browser"]
    end
    
    supervisor -->|"manages process"| gunicorn
    gunicorn -->|"serves on port 8888"| flask
    flask -->|"requires"| dependencies
    flask -->|"makes API calls"| openai_api
    browser -->|"accesses http://localhost:8888"| flask
```

Sources: [LowCodeLLM/Dockerfile:1-15](), [LowCodeLLM/src/requirements.txt:1-5](), [LowCodeLLM/src/supervisord.conf:1-12]()

## System Components and Data Flow

This diagram shows the core components of the LowCodeLLM system and how data flows between them:

```mermaid
graph TD
    subgraph "User Interface"
        browser["Web Browser"]
    end
    
    subgraph "LowCodeLLM Container"
        api["Flask API Server"]
        planning["planningLLM"]
        executing["executingLLM"]
        openai_wrapper["OpenAI Wrapper"]
    end
    
    subgraph "External Services"
        openai_service["OpenAI/Azure API"]
    end
    
    browser -->|"1. Task prompt"| api
    api -->|"2. Request workflow"| planning
    planning -->|"3. LLM request"| openai_wrapper
    openai_wrapper -->|"4. API call"| openai_service
    openai_service -->|"5. Response"| openai_wrapper
    openai_wrapper -->|"6. Workflow JSON"| planning
    planning -->|"7. Structured workflow"| api
    api -->|"8. Display workflow"| browser
    
    browser -->|"9. Edit workflow"| browser
    browser -->|"10. Execute task"| api
    api -->|"11. Execute with workflow"| executing
    executing -->|"12. LLM request"| openai_wrapper
    openai_wrapper -->|"13. API call"| openai_service
    openai_service -->|"14. Response"| openai_wrapper
    openai_wrapper -->|"15. Result"| executing
    executing -->|"16. Final response"| api
    api -->|"17. Display result"| browser
```

Sources: [LowCodeLLM/README.md:38-47]()

## Accessing the Web Interface

After successfully running the Docker container, you can access the LowCodeLLM web interface:

1. Open a web browser
2. Navigate to `http://localhost:8888`
3. You should now see the LowCodeLLM interface where you can start entering task prompts

Sources: [LowCodeLLM/README.md:35]()

## Troubleshooting

If you encounter issues during setup, consider these common troubleshooting steps:

### Docker-related Issues
- Verify Docker is properly installed with `docker --version`
- Ensure you have permissions to build and run Docker containers
- Check if port 8888 is already in use (if so, map to a different port)

### API Connection Issues
- Verify your API key is correct and active
- For Azure OpenAI, ensure all configuration parameters in `config.ini` are correctly set
- Check your network connectivity to the OpenAI or Azure services

### Container Runtime Issues
- Inspect container logs: `docker logs <container_id>`
- Verify the container is running: `docker ps`
- Try rebuilding the image if modules are missing

## System Capabilities

LowCodeLLM implements a novel human-LLM interaction pattern with these key components:

- **Planning LLM**: Generates structured workflows for complex tasks
- **User Editing Interface**: Allows users to modify workflows with pre-defined low-code operations
- **Executing LLM**: Generates responses based on the reviewed workflow

The system supports six kinds of pre-defined low-code operations that allow users to control and customize the LLM's behavior.

Sources: [LowCodeLLM/README.md:3-7](), [LowCodeLLM/README.md:42-46](), [LowCodeLLM/README.md:48-49]()

## Next Steps

After successfully setting up LowCodeLLM, you may want to:

- Learn more about the LowCodeLLM architecture (see [LowCodeLLM Architecture](#1.2.1))
- Explore the API server (see [LowCodeLLM API Server](#1.2.2))
- Understand how to use the web interface (see [LowCodeLLM Web Interface](#1.2.3))
- Learn about the OpenAI integration (see [OpenAI Integration](#1.2.4))

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/src/test/test_execute.py](LowCodeLLM/src/test/test_execute.py)
- [LowCodeLLM/src/test/test_extend_workflow.py](LowCodeLLM/src/test/test_extend_workflow.py)
- [LowCodeLLM/src/test/test_get_workflow.py](LowCodeLLM/src/test/test_get_workflow.py)

</details>



This document provides a comprehensive overview of the testing infrastructure and methodologies used in the TaskMatrix repository. It focuses on the automated tests for verifying the functionality of the LowCodeLLM system. For information about setting up the components for testing, see [Installation and Setup](#2).

## 1. Testing Overview

TaskMatrix employs a straightforward testing approach for validating the core functionality of the LowCodeLLM system. The testing infrastructure uses Python's standard testing practices with JSON-based test cases and direct assertion validation.

```mermaid
flowchart TD
    A["Test Files"] --> B["JSON Test Cases"]
    B --> C["lowCodeLLM Instance"]
    C --> D["Function Under Test"]
    D --> E["Result Validation"]
    E --> F["Assertions"]
```

Sources: [LowCodeLLM/src/test/test_get_workflow.py:1-16](), [LowCodeLLM/src/test/test_execute.py:1-22](), [LowCodeLLM/src/test/test_extend_workflow.py:1-20]()

## 2. Test Structure and Organization

The tests in TaskMatrix are organized in a modular structure, with separate test files for each core functionality of the LowCodeLLM system.

```mermaid
graph TD
    subgraph "LowCodeLLM/src/test"
        A["test_get_workflow.py"] --> D["get_workflow_test_cases.json"]
        B["test_extend_workflow.py"] --> E["extend_workflow_test_cases.json"]
        C["test_execute.py"] --> F["execute_test_cases.json"]
    end

    subgraph "LowCodeLLM Core Functions"
        G["get_workflow()"]
        H["extend_workflow()"]
        I["execute()"]
    end

    A --> G
    B --> H
    C --> I
```

Sources: [LowCodeLLM/src/test/test_get_workflow.py:9-16](), [LowCodeLLM/src/test/test_extend_workflow.py:10-20](), [LowCodeLLM/src/test/test_execute.py:10-22]()

## 3. Test Case Format

Test cases are stored in JSON files and follow a consistent structure based on the function being tested. Each test case contains the necessary input parameters for the corresponding function.

### 3.1 Workflow Generation Test Cases

```json
[
  {
    "task_prompt": "Description of the task to generate a workflow for"
  }
]
```

Sources: [LowCodeLLM/src/test/test_get_workflow.py:11-15]()

### 3.2 Workflow Extension Test Cases

```json
[
  {
    "task_prompt": "Description of the task",
    "current_workflow": "JSON representation of the current workflow",
    "step": "The step to extend"
  }
]
```

Sources: [LowCodeLLM/src/test/test_extend_workflow.py:12-18]()

### 3.3 Workflow Execution Test Cases

```json
[
  {
    "task_prompt": "Description of the task",
    "confirmed_workflow": "JSON representation of the confirmed workflow",
    "history": "Conversation history",
    "curr_input": "Current user input"
  }
]
```

Sources: [LowCodeLLM/src/test/test_execute.py:12-19]()

## 4. Test Execution Flow

The following sequence diagram illustrates the execution flow of tests in the TaskMatrix LowCodeLLM system:

```mermaid
sequenceDiagram
    participant TF as "Test Function"
    participant TC as "Test Cases (JSON)"
    participant LCLLM as "lowCodeLLM Instance"
    participant API as "LLM API (OpenAI)"
    
    TF->>TC: Load test cases
    loop For each test case
        TF->>LCLLM: Initialize with parameters (0.5, 0)
        TF->>LCLLM: Call function under test with case data
        LCLLM->>API: Make API request
        API-->>LCLLM: Return response
        LCLLM-->>TF: Return processed result
        TF->>TF: Validate result with assertions
    end
```

Sources: [LowCodeLLM/src/test/test_get_workflow.py:9-16](), [LowCodeLLM/src/test/test_extend_workflow.py:10-20](), [LowCodeLLM/src/test/test_execute.py:10-22]()

## 5. Core Test Functions

TaskMatrix includes three primary test functions that validate the core functionality of the LowCodeLLM system.

### 5.1 Testing Workflow Generation

The `test_get_workflow` function verifies that the system can generate valid workflows from task descriptions.

```mermaid
flowchart LR
    A["test_get_workflow()"] --> B["lowCodeLLM(0.5, 0)"]
    B --> C["get_workflow(task_prompt)"]
    C --> D["JSON Workflow"]
    D --> E["Validate: len(json.loads(result)) >= 1"]
```

Sources: [LowCodeLLM/src/test/test_get_workflow.py:9-16]()

### 5.2 Testing Workflow Extension

The `test_extend_workflow` function verifies that the system can extend existing workflows with new steps.

```mermaid
flowchart LR
    A["test_extend_workflow()"] --> B["lowCodeLLM(0.5, 0)"]
    B --> C["extend_workflow(task_prompt, current_workflow, step)"]
    C --> D["Extended JSON Workflow"]
    D --> E["Validate: len(json.loads(result)) >= 1"]
```

Sources: [LowCodeLLM/src/test/test_extend_workflow.py:10-20]()

### 5.3 Testing Workflow Execution

The `test_extend_workflow` function in `test_execute.py` (despite its name) verifies that the system can execute workflows.

```mermaid
flowchart LR
    A["test_extend_workflow() in test_execute.py"] --> B["lowCodeLLM(0.5, 0)"]
    B --> C["execute(task_prompt, confirmed_workflow, history, curr_input)"]
    C --> D["Execution Result (string)"]
    D --> E["Validate: type(result) == str && len(result) > 0"]
```

Sources: [LowCodeLLM/src/test/test_execute.py:10-22]()

## 6. Test Assertions

Each test function includes specific assertions to validate the output:

| Test Function | Assertions | Purpose |
|---------------|------------|---------|
| `test_get_workflow` | `assert len(json.loads(result)) >= 1` | Verifies that the generated workflow contains at least one step |
| `test_extend_workflow` | `assert len(json.loads(result)) >= 1` | Verifies that the extended workflow contains at least one step |
| `test_execute` | `assert type(result) == str` <br> `assert len(result) > 0` | Verifies that the execution result is a non-empty string |

Sources: [LowCodeLLM/src/test/test_get_workflow.py:16](), [LowCodeLLM/src/test/test_extend_workflow.py:20](), [LowCodeLLM/src/test/test_execute.py:21-22]()

## 7. Running Tests

To run the tests for TaskMatrix's LowCodeLLM component, you need to:

1. Navigate to the LowCodeLLM directory
2. Ensure Python dependencies are installed
3. Run the individual test files using Python

```
# From the LowCodeLLM directory
python src/test/test_get_workflow.py
python src/test/test_extend_workflow.py
python src/test/test_execute.py
```

Note that these tests make actual API calls to OpenAI services and include a 5-second delay between test cases to avoid rate limiting issues.

Sources: [LowCodeLLM/src/test/test_execute.py:20](), [LowCodeLLM/src/test/test_extend_workflow.py:19]()

## 8. LowCodeLLM Test Parameters

When initializing the `lowCodeLLM` instance for testing, two parameters are consistently used:

```python
llm = lowCodeLLM(0.5, 0)
```

The first parameter (`0.5`) likely represents the temperature setting for the LLM, controlling the randomness of outputs. The second parameter (`0`) may represent a specific model version or configuration setting.

Sources: [LowCodeLLM/src/test/test_get_workflow.py:13](), [LowCodeLLM/src/test/test_extend_workflow.py:13](), [LowCodeLLM/src/test/test_execute.py:13]()

## 9. Test Dependencies

The TaskMatrix testing framework has the following dependencies:

```mermaid
graph TD
    A["Python Test Files"] --> B["JSON Module"]
    A --> C["System Module"]
    A --> D["OS Module"]
    A --> E["Time Module"]
    A --> F["lowCodeLLM Module"]
    F --> G["OpenAI API"]
```

Sources: [LowCodeLLM/src/test/test_get_workflow.py:4-10](), [LowCodeLLM/src/test/test_extend_workflow.py:4-11](), [LowCodeLLM/src/test/test_execute.py:4-11]()

## 10. Conclusion

The testing framework for TaskMatrix's LowCodeLLM component provides a straightforward approach to validating core functionality. The tests focus on ensuring that the system can correctly generate, extend, and execute workflows based on user inputs. While the testing approach is minimalistic, it effectively verifies the critical functionality of the LowCodeLLM system.

For information on setting up and running the components, see [Installation and Setup](#2).

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.txt](LICENSE.txt)

</details>



This document provides guidelines and instructions for contributing to the TaskMatrix repository. It outlines the contribution process, code of conduct, and licensing considerations. For information about setting up the repository components, please refer to [Installation and Setup](#2).

## Code of Conduct

TaskMatrix has adopted the Microsoft Open Source Code of Conduct. All contributors are expected to adhere to this when participating in the project community.

```mermaid
graph TD
    subgraph "Code of Conduct Framework"
        Conduct["Microsoft Open Source Code of Conduct"]
        FAQ["Code of Conduct FAQ"]
        Contact["Contact: opencode@microsoft.com"]
        
        Conduct --> FAQ
        Conduct --> Contact
    end
```

Sources: [CODE_OF_CONDUCT.md]()

## Contribution Workflow

The following diagram illustrates the standard workflow for contributing to the TaskMatrix repository:

```mermaid
sequenceDiagram
    participant Contributor
    participant Fork as "Your Fork"
    participant Origin as "Original Repository"
    participant Maintainer
    
    Contributor->>Origin: 1. Fork repository
    Origin-->>Fork: Creates fork
    Contributor->>Fork: 2. Clone forked repository
    Note over Contributor,Fork: git clone https://github.com/YOUR-USERNAME/TaskMatrix.git
    Contributor->>Fork: 3. Create branch
    Note over Contributor,Fork: git checkout -b "feature-branch"
    Contributor->>Fork: 4. Make changes
    Contributor->>Fork: 5. Stage changes
    Note over Contributor,Fork: git add .
    Contributor->>Fork: 6. Commit changes
    Note over Contributor,Fork: git commit -m "description"
    Contributor->>Fork: 7. Push changes
    Note over Contributor,Fork: git push origin feature-branch
    Contributor->>Origin: 8. Create pull request
    Origin-->>Maintainer: Notifies of PR
    Maintainer->>Origin: 9. Review changes
    alt Changes approved
        Maintainer->>Origin: 10a. Merge PR
        Origin-->>Fork: Update with merged changes
    else Changes need work
        Maintainer->>Contributor: 10b. Request changes
        Contributor->>Fork: 11. Make requested changes
        Contributor->>Origin: 12. Update PR
        Maintainer->>Origin: 13. Review again
    end
```

Sources: [CONTRIBUTING.md:1-54]()

### Step-by-Step Contribution Process

1. **Fork the repository**: Click the "Fork" button on the TaskMatrix GitHub page to create your own copy of the repository.

2. **Clone your fork**: Clone your forked repository to your local machine.
   ```
   git clone https://github.com/YOUR-GITHUB-USERNAME/TaskMatrix.git
   cd TaskMatrix
   ```

3. **Create a branch**: Create a new branch for your changes.
   ```
   git checkout -b "branch-name"
   ```

4. **Make changes**: Make your changes to the code or documentation.

5. **Stage changes**: Add your changes to the staging area.
   ```
   git add .
   ```

6. **Commit changes**: Commit your changes with a descriptive message.
   ```
   git commit -m "your commit message"
   ```

7. **Push changes**: Push your changes to your forked repository.
   ```
   git push origin branch-name
   ```

8. **Create a pull request**: Go to the GitHub website and navigate to your forked repository. Click "New pull request" and select your branch.

9. **Await review**: Project maintainers will review your changes and provide feedback.

10. **Address feedback**: Make any necessary changes based on feedback received.

11. **PR acceptance**: Once approved, maintainers will merge your changes into the main project.

12. **Update your fork**: After your PR is merged, update your fork and local repository.
    ```
    git fetch upstream
    git checkout main
    git merge upstream/main
    ```

13. **Clean up**: Delete the branch you created.
    ```
    git branch -d branch-name
    ```

Sources: [CONTRIBUTING.md:1-54]()

## Repository Structure and Contribution Areas

Understanding the repository structure helps you target your contributions effectively. TaskMatrix consists of two primary systems, each with different components.

```mermaid
graph TD
    subgraph "TaskMatrix Repository Code Structure"
        VC["Visual ChatGPT System"]
        LC["LowCodeLLM System"]
        
        VC --> VCMain["visual_chatgpt.py"]
        VC --> VCTools["Visual Foundation Model Tools"]
        
        LC --> LCComponents["LowCodeLLM_Components/"]
        LCComponents --> LCAPI["api_server.py"]
        LCComponents --> LCPlanning["planning_llm.py"]
        LCComponents --> LCExecuting["executing_llm.py"]
        LCComponents --> LCWebUI["web_ui/"]
    end
```

Sources: Based on repository overview

### Code Entity to System Component Mapping

This diagram maps specific code files and classes to the system components they implement, helping contributors understand which files to modify for specific features:

```mermaid
graph TD
    subgraph "Code Entity to System Mapping"
        VCGPy["visual_chatgpt.py"]
        CBClass["ConversationBot class"]
        ToolClass["BaseModel class"]
        
        APISrv["api_server.py"]
        PlanLLM["planning_llm.py"]
        ExecLLM["executing_llm.py"]
        
        VCGPy --> CBClass
        VCGPy --> ToolClass
        
        CBClass --> ConvSystem["run_text() & run_image() methods"]
        ToolClass --> ToolSystem["load(), inference() methods"]
        
        APISrv --> APIEndpoints["/api/get_workflow & /api/execute endpoints"]
        PlanLLM --> PlanSystem["get_workflow() method"]
        ExecLLM --> ExecSystem["execute() method"]
    end
```

Sources: Based on repository overview and code structure

### Contribution Areas by Component

The following table outlines the main areas where contributions are welcome:

| Component | Description | Contribution Areas |
|-----------|-------------|-------------------|
| Visual ChatGPT | Multimodal conversation system | - Model integration<br>- Conversation handling<br>- Tool management<br>- Documentation |
| LowCodeLLM API Server | Flask server for LowCodeLLM | - API endpoints<br>- Request/response handling<br>- Error handling |
| Planning LLM | Workflow generation component | - Prompt engineering<br>- LLM integration<br>- Workflow parsing |
| Executing LLM | Workflow execution component | - Execution logic<br>- LLM integration<br>- Output formatting |
| Web UI | User interface for LowCodeLLM | - UI components<br>- User experience<br>- Workflow visualization |

## Testing Contributions

Before submitting a pull request, ensure your changes are properly tested. For detailed information about testing the components of TaskMatrix, see [Testing](#3).

## Licensing Information

TaskMatrix is released under the MIT License, which allows for free use, modification, and distribution, with the requirement to include the original copyright notice.

```mermaid
graph TD
    subgraph "Licensing Framework"
        MIT["MIT License"]
        Rights["Rights Granted"]
        Conditions["Conditions"]
        Models["Model Usage Note"]
        
        MIT --> Rights
        MIT --> Conditions
        MIT --> Models
        
        Rights --> Use["Use"]
        Rights --> Modify["Modify"]
        Rights --> Distribute["Distribute"]
        
        Conditions --> Copyright["Include Copyright Notice"]
        
        Models --> Compliance["Comply with Model Licenses"]
        Models --> Liability["Microsoft Not Liable"]
        Models --> Contact["Contact: chewu@microsoft.com"]
    end
```

Sources: [LICENSE.txt:1-24]()

### Important Licensing Notes

The repository includes visual foundation models provided as examples for scientific research purposes. When using these recommended models, you must comply with their respective licenses. Microsoft is not liable for any infringement of third-party rights resulting from your usage of these models.

If you believe that any part of the repository infringes on your rights, please contact the project owner at chewu@microsoft.com.

Sources: [LICENSE.txt:22-24]()