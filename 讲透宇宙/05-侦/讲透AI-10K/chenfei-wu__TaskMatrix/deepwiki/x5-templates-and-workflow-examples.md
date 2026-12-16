<!-- source: DeepWiki mcp.deepwiki.com · repo chenfei-wu/TaskMatrix · extra page Templates and Workflow Examples · fetched 2026-11-19 -->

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

