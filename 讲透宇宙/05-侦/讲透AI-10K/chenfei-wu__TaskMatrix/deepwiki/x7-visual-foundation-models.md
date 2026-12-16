<!-- source: DeepWiki mcp.deepwiki.com · repo chenfei-wu/TaskMatrix · extra page Visual Foundation Models · fetched 2026-11-19 -->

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

