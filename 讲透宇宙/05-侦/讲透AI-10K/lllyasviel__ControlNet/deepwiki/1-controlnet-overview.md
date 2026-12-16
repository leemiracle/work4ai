<!-- source: DeepWiki mcp.deepwiki.com · repo lllyasviel/ControlNet · page 1 ControlNet Overview · fetched 2026-11-19 -->

# ControlNet Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document introduces ControlNet, a neural network architecture that adds conditional control to text-to-image diffusion models. ControlNet enables precise control over image generation by using various conditioning signals such as edges, depth maps, segmentation masks, and human poses. For specific implementation details of the core architecture components, see [Core Components](#2.1). For information about training your own ControlNet models, see [Training ControlNet Models](#5).

## What is ControlNet?

ControlNet is a neural network structure introduced in the paper "Adding Conditional Control to Text-to-Image Diffusion Models." It extends Stable Diffusion models by enabling them to accept additional conditional inputs beyond text prompts. This allows for precise control over the generated images while preserving the original model's capabilities.

```mermaid
graph TD
    subgraph "ControlNet Framework"
        Input["Input Image"] --> Preprocessor["Preprocessor/Annotator"]
        Preprocessor --> ControlSignal["Control Signal"]
        ControlSignal --> ControlNet["ControlNet"]
        Prompt["Text Prompt"] --> SD["Stable Diffusion"]
        ControlNet --> |"Conditioning"| SD
        SD --> Output["Generated Image"]
    end
```

Sources: [README.md:7-11]()

## Key Concepts

### Locked and Trainable Copies

One of the foundational principles of ControlNet is the use of two copies of neural network blocks:

1. **Locked Copy**: Preserves the original capabilities of the diffusion model
2. **Trainable Copy**: Learns to adapt to the conditional control signal

This approach allows for training on small datasets without degrading the performance of the original model.

```mermaid
graph TD
    subgraph "ControlNet Architecture"
        Original["Original Model Weights"] --> LockedCopy["Locked Copy"]
        Original --> TrainableCopy["Trainable Copy"]
        
        Input["Control Signal"] --> TrainableCopy
        TrainableCopy --> ControlFeatures["Control Features"]
        ControlFeatures --> |"Influences"| GenerationProcess["Generation Process"]
        LockedCopy --> |"Maintains Original Capabilities"| GenerationProcess
    end
```

Sources: [README.md:13-17]()

### Zero Convolution

ControlNet uses "zero convolution" layers - 1×1 convolutions with both weights and biases initialized to zero. This initialization ensures that before training, the ControlNet doesn't cause any distortion to the original model's output. As training progresses, these layers gradually learn to provide the appropriate conditioning.

Sources: [README.md:19-21]()

## Integration with Stable Diffusion

ControlNet integrates with Stable Diffusion by attaching to multiple points in the SD encoder. The architecture repeats the core structure (locked copy, trainable copy, zero convolutions) 14 times to control different levels of the SD model.

```mermaid
flowchart TD
    subgraph "ControlNet + Stable Diffusion Integration"
        Input["Input Image"] --> Annotator["Annotator Module"]
        Annotator --> ControlSignal["Control Signal"]
        
        ControlSignal --> ZeroConv["Zero Convolutions"]
        ZeroConv --> TrainableSD["Trainable SD Copies"]
        
        TextPrompt["Text Prompt"] --> SD["Original SD Pipeline"]
        
        TrainableSD --> |"Conditioning"| SD
        SD --> Output["Generated Image"]
    end
```

Sources: [README.md:37-41]()

The key advantage of this design is that the original SD encoder does not need to store gradients (the locked copy), which makes the approach computationally efficient despite adding many layers.

## Architecture Details

The complete ControlNet architecture can be visualized as follows:

```mermaid
graph TD
    Input["Input Image"] --> Annotator["Annotator/Preprocessor"]
    Annotator --> ControlSignal["Control Signal"]
    
    subgraph "For each layer in SD Encoder"
        ControlSignal --> ZeroConv["Zero Convolutions"]
        ZeroConv --> TrainableCopy["Trainable Copy of SD Layer"]
        
        OriginalInput["Original SD Input"] --> LockedCopy["Locked Copy of SD Layer"]
        TrainableCopy --> |"Adds conditioning"| LockedCopy
        LockedCopy --> NextSDLayer["To Next SD Layer"]
    end
    
    TextPrompt["Text Prompt"] --> TokenEncoder["Token Encoder"]
    TokenEncoder --> EmbeddedPrompt["Embedded Prompt"]
    EmbeddedPrompt --> LockedCopy
    
    NextSDLayer --> |"Eventually"| Decoder["SD Decoder"]
    Decoder --> Output["Generated Image"]
```

Sources: [README.md:37-41]()

## Control Signal Processors (Annotators)

ControlNet uses various preprocessors (also called annotators) to generate control signals from input images:

| Annotator Type | Description | Application |
|----------------|-------------|-------------|
| Canny Edge | Basic edge detection | Structure control |
| HED Boundary | Soft edge detection | Detail-preserving stylization |
| M-LSD Lines | Straight line detection | Architectural control |
| Openpose | Human pose estimation | Character posing |
| MiDaS | Depth map estimation | 3D structure control |
| Normal Map | Surface normal estimation | Geometry control |
| Uniformer | Semantic segmentation | Content organization |
| Scribble | User drawings | Freeform control |

For more details on specific annotators, see [Annotators](#3).

Sources: [README.md:72-216]()

## Features and Capabilities

### Guess Mode / Non-Prompt Mode

ControlNet includes a "guess mode" where the model attempts to recognize the content of the input control map even without text prompts. This mode enables the model to generate images based solely on the control signal.

Sources: [README.md:225-283]()

### Multi-Condition Control

Multiple ControlNets can be composed together to provide multi-condition control. This allows for simultaneous control using different types of signals (e.g., pose + depth + edges).

```mermaid
flowchart LR
    subgraph "Multi-ControlNet Setup"
        Input1["Input 1"] --> Annotator1["Annotator 1"]
        Input2["Input 2"] --> Annotator2["Annotator 2"]
        
        Annotator1 --> ControlNet1["ControlNet 1"]
        Annotator2 --> ControlNet2["ControlNet 2"]
        
        ControlNet1 --> |"Conditioning 1"| SD["Stable Diffusion"]
        ControlNet2 --> |"Conditioning 2"| SD
        
        TextPrompt["Text Prompt"] --> SD
        
        SD --> Output["Generated Image"]
    end
```

Sources: [README.md:286-296]()

### Model Adaptation

ControlNet can be adapted to work with any Stable Diffusion 1.x community model, making it highly versatile for different artistic styles and domains.

Sources: [README.md:298-304]()

## Usage Applications

ControlNet enables several key applications for controlled image generation:

1. **Structure-guided generation**: Using edge or line detection to control image layout
2. **Pose-guided generation**: Creating figures in specific poses
3. **Depth-guided generation**: Controlling the 3D structure of scenes
4. **Scribble-guided generation**: Turning simple sketches into detailed images
5. **Segmentation-guided generation**: Controlling the semantic layout of scenes

For details on using the Gradio applications for these tasks, see [Gradio Applications](#4).

## Technical Requirements

ControlNet can be used with varying GPU memory requirements. For users with limited VRAM (8GB), a low VRAM mode is available that allows for operation on consumer-grade hardware.

Sources: [README.md:57]()

## Next Steps

- To learn more about the core architectural components, see [Core Components](#2.1)
- To explore different annotator modules, see [Annotators](#3)
- To understand how to use the Gradio applications, see [Gradio Applications](#4)
- To train your own ControlNet models, see [Training ControlNet Models](#5)

---

