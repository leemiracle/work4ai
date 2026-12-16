<!-- source: DeepWiki mcp.deepwiki.com · repo chenfei-wu/TaskMatrix · page 1 Overview · fetched 2026-11-19 -->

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

