# Page: ControlNet Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the core architecture of ControlNet, explaining its fundamental design principles and key components. ControlNet is a neural network structure designed to add conditional control to text-to-image diffusion models like Stable Diffusion, without disrupting the existing capabilities of the base model. For information about specific control types and annotators, see [Annotators](#3). For details on memory optimization techniques, see [Memory Optimization](#2.2).

## System Overview

ControlNet's architecture is based on a simple yet powerful principle: creating parallel paths for both preserving the original model capabilities and learning new conditional controls.

```mermaid
flowchart TD
    subgraph "ControlNet Architecture"
        direction LR
        input["Input Condition"]
        zeroConv["Zero Convolutions"]
        trainable["Trainable Copy"]
        locked["Locked Copy"]
        output["Control Signal"]
        
        input --> zeroConv
        zeroConv --> trainable
        trainable --> locked
        locked --> output
    end

    subgraph "Integration with SD"
        direction LR
        sdEncoder["SD Encoder"]
        sdDecoder["SD Decoder"]
        prompt["Text Prompt"]
        
        prompt --> sdEncoder
        sdEncoder --> sdDecoder
        output --> sdDecoder
        sdDecoder --> finalImage["Generated Image"]
    end
```

**Key Architectural Principles:**

1. **Dual-Path Structure**: ControlNet creates both a "locked" copy that preserves the original model's weights and a "trainable" copy that learns conditional control.
2. **Zero Convolutions**: 1×1 convolution layers initialized with zero weights and biases, allowing gradual learning without initial interference.
3. **SD Encoder Reuse**: Leverages the robust Stable Diffusion encoder as a backbone, avoiding training from scratch.
4. **Layer Connectivity**: Efficient connections between layers minimize GPU memory requirements while adding substantial new capabilities.

Sources: [README.md:9-27](). 

## Detailed Architecture

The ControlNet architecture modifies the standard Stable Diffusion pipeline by adding parallel processing paths that incorporate conditioning signals.

```mermaid
graph TD
    subgraph "ControlNet Components"
        controlInput["Control Input\n(e.g., edge map, depth)"]
        annotator["Annotator\n(preprocessing)"]
        zeroConvs["Zero Convolutions\n(1×1 conv, initially zeros)"]
        trainableCopy["Trainable SD Copy\n(learns condition)"]
        lockedCopy["Locked SD Copy\n(preserves model)"]
        
        controlInput --> annotator
        annotator --> zeroConvs
        zeroConvs --> trainableCopy
        trainableCopy --> lockedCopy
    end
    
    subgraph "Stable Diffusion Pipeline"
        textPrompt["Text Prompt"]
        sdEncoder["SD Encoder"]
        sdUNet["SD UNet Middle Block"]
        sdDecoder["SD Decoder"]
        
        textPrompt --> sdEncoder
        sdEncoder --> sdUNet
        sdUNet --> sdDecoder
    end
    
    lockedCopy --"Conditioning Signal"--> sdDecoder
    sdDecoder --> output["Generated Image"]
```

The key innovation in ControlNet is how it connects to the Stable Diffusion model. By repeating the same pattern 14 times (matching the structure of the SD U-Net), ControlNet can precisely control the generation process.

Sources: [README.md:35-43]().

## Zero Convolution Mechanism

The zero convolution is a critical component in the ControlNet architecture that allows the model to learn conditioning gradually without disturbing the base model's capabilities.

```mermaid
graph LR
    input["Input Control Signal"] --> zeroCon["Zero Conv\n(weights=0, bias=0)"]
    zeroCon --> output["Output (initially zeros)"]
    output --> trainable["Trainable SD UNet Block"]
```

A common misconception is that zero-initialized convolutions would prevent gradient flow during training. However, during backpropagation, the gradient can still flow through the zero convolution layers even when weights are initialized to zero. The gradients for the weights depend on the input activations and the gradient of the loss with respect to the output, not on the weight values themselves.

Sources: [README.md:19-21](), [README.md:29-33]().

## Integration with Stable Diffusion

ControlNet is specifically designed to integrate seamlessly with Stable Diffusion while minimizing computational overhead.

```mermaid
graph TD
    subgraph "Stable Diffusion with ControlNet"
        textPrompt["Text Prompt"] --> txtEnc["CLIP Text Encoder"]
        txtEnc --> unet["SD UNet"]
        
        inputImage["Input Control Image"] --> annotator["Annotator Module"]
        annotator --> controlnet["ControlNet"]
        
        controlnet --"Conditioning Signals"--> unet
        unet --> decoder["VAE Decoder"]
        decoder --> generatedImage["Generated Image"]
    end
```

The integration leverages 14 connection points between ControlNet and the Stable Diffusion U-Net, corresponding to each block in the U-Net architecture. This allows fine-grained control over the generation process.

Sources: [README.md:35-43]().

## Data Flow in ControlNet

The complete data flow in the ControlNet architecture combines the text-to-image capabilities of Stable Diffusion with precise conditional control.

```mermaid
flowchart LR
    subgraph "ControlNet Pipeline"
        direction TB
        
        inputImage["Input Control Image"] --> annotator["Annotator\n(e.g., Canny, HED, Pose)"]
        annotator --> controlSignal["Control Signal"]
        
        controlSignal --> zeroConv["Zero Convolutions"]
        zeroConv --> trainableBlock["Trainable SD Blocks"]
        
        textPrompt["Text Prompt"] --> clipEncoder["CLIP Text Encoder"]
        clipEncoder --> embeddings["Text Embeddings"]
        
        embeddings --> sdUNet["SD UNet"]
        trainableBlock --"Conditioning"--> sdUNet
        sdUNet --> latents["Latent Representation"]
        latents --> vaeDecoder["VAE Decoder"]
        vaeDecoder --> output["Generated Image"]
        
        subgraph "Original SD Path"
            embeddings
            sdUNet
            latents
            vaeDecoder
        end
        
        subgraph "Control Path"
            inputImage
            annotator
            controlSignal
            zeroConv
            trainableBlock
        end
    end
```

The key insight is that the control path influences the original SD path at multiple points without replacing it, allowing both the conditioning information and the text prompt to guide the generation process.

Sources: [README.md:36-41]().

## Implementation Details

ControlNet achieves its architecture through a combination of weight copying, strategic layer connections, and controlled parameter updates during training.

1. **Weight Copying**: The SD UNet blocks are copied into both the locked and trainable versions.
2. **Zero-initialization**: The connecting convolutions are initialized with zeros.
3. **Gradient Management**: The locked copy does not store gradients, saving GPU memory.
4. **Progressive Learning**: During training, the zero convolutions gradually learn to output useful signals.

The locked copy ensures that the base Stable Diffusion capabilities are preserved, while the trainable copy adapts to learn the new conditioning. This dual-path approach is what allows ControlNet to be trained on relatively small datasets without degrading the base model's performance.

Sources: [README.md:13-27]().

## Supported Conditioning Types

ControlNet's architecture is flexible enough to work with various types of conditioning signals. Each type requires a specific annotator module for preprocessing but uses the same core architecture.

| Conditioning Type | Annotator | Description |
|-------------------|-----------|-------------|
| Canny Edge | Canny edge detector | Extracts binary edges using Canny algorithm |
| HED Boundary | HED edge detector | Extracts soft edges and boundaries |
| M-LSD Lines | Line detector | Detects straight lines in images |
| Scribbles | Manual or automated | Processes hand-drawn or synthesized sketches |
| Human Pose | OpenPose | Extracts human pose keypoints |
| Segmentation | Uniformer | Creates semantic segmentation maps |
| Depth | MiDaS | Estimates depth information |
| Normal Map | Derived from depth | Calculates surface normals |

All these different conditioning types use the same underlying ControlNet architecture, demonstrating its versatility and adaptability.

Sources: [README.md:66-215]().

## Multiple ControlNet Composition

The architecture also supports composing multiple ControlNets to provide multi-condition control to a single Stable Diffusion model.

```mermaid
graph TD
    subgraph "Multiple ControlNet Composition"
        input1["Input Image 1"] --> annotator1["Annotator 1\n(e.g., Canny)"]
        input2["Input Image 2"] --> annotator2["Annotator 2\n(e.g., Pose)"]
        
        annotator1 --> controlnet1["ControlNet 1"]
        annotator2 --> controlnet2["ControlNet 2"]
        
        textPrompt["Text Prompt"] --> sdModel["Stable Diffusion Model"]
        
        controlnet1 --"Conditioning 1"--> sdModel
        controlnet2 --"Conditioning 2"--> sdModel
        
        sdModel --> output["Generated Image"]
    end
```

This composition allows for complex control over the generation process, combining different types of guidance simultaneously.

Sources: [README.md:285-296]().

## Guess Mode / Non-Prompt Mode

ControlNet's architecture includes a special "guess mode" that allows the encoder to recognize the content of the input control map even without text prompts.

```mermaid
flowchart LR
    subgraph "Guess Mode Operation"
        inputControl["Control Signal\n(e.g., edges, depth)"] --> controlnet["ControlNet Encoder"]
        controlnet --"Content Recognition"--> sdUNet["SD UNet"]
        sdUNet --> image["Generated Image"]
    end
```

In this mode, the powerful encoder attempts to identify what content should be in the generated image based solely on the structural information in the control signal. This demonstrates the deep understanding of visual patterns that the ControlNet encoder has developed.

Sources: [README.md:225-281]().

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/cldm_v21.yaml](models/cldm_v21.yaml)
- [tool_add_control_sd21.py](tool_add_control_sd21.py)
- [tutorial_train_sd21.py](tutorial_train_sd21.py)

</details>



This document describes the fundamental building blocks that make up the ControlNet architecture. ControlNet adds conditional control to text-to-image diffusion models by introducing several key architectural components that work together to enable controlled image generation without degrading the original model's capabilities.

For information on memory optimization techniques used in ControlNet, see [Memory Optimization](#2.2).

## Overview of ControlNet's Core Architecture

ControlNet consists of four essential components that enable controlled image generation:

1. **Locked Copy**: A frozen copy of neural network blocks that preserves the original model's capabilities
2. **Trainable Copy**: A copy of neural network blocks that learns to adapt to conditioning signals
3. **Zero Convolution Layers**: Specialized layers that safely integrate control signals
4. **SD Integration Points**: Strategic connections to the original Stable Diffusion pipeline

Together, these components create a system that can interpret various conditioning signals (like edges, depth maps, poses) and influence the image generation process accordingly.

```mermaid
graph TD
    subgraph "ControlNet Core Architecture"
        ControlSignal["Control Signal Input"] --> ZeroConv["Zero Convolution Layers"]
        ZeroConv --> TrainableCopy["Trainable Copy"]
        TrainableCopy --> LockedCopy["Locked Copy"]
        SDEncoder["SD Encoder (preserved)"] --> LockedCopy
        LockedCopy --> SDDecoder["SD Decoder"]
    end
```

Sources: [README.md:7-27](https://github.com/lllyasviel/ControlNet/blob/main/README.md)

## Locked and Trainable Copies

The core innovation of ControlNet is its use of parallel neural network blocks:

```mermaid
flowchart TD
    subgraph "ControlNet Block Structure"
        Input["Input Tensor"] --> Split["Split Processing Path"]
        Split -->|"Original Path"| LockedCopy["Locked Copy\n(Weights frozen)"]
        Split -->|"Control Path"| TrainableCopy["Trainable Copy\n(Weights updated)"]
        LockedCopy --> Combine["Combine Results"]
        TrainableCopy --> Combine
        Combine --> Output["Output Tensor"]
    end
```

### Locked Copy

The locked copy contains weights that are identical to the original stable diffusion encoder but are never updated during training. This preserves the model's original capabilities, ensuring that the conditional control does not degrade the base model's performance.

Key characteristics:
- Identical architecture to SD encoder blocks
- Weights are never updated (gradient flow is blocked)
- Preserves the original model's knowledge and capabilities
- Acts as a safety mechanism to prevent catastrophic forgetting

### Trainable Copy

The trainable copy has the same architecture as the locked copy but allows weight updates during training. This part of the network learns how to interpret and apply the conditioning signal to guide image generation.

Key characteristics:
- Same architecture as the locked copy
- Weights are updated during training
- Learns to adapt the conditioning signal
- Can be trained on small datasets without corrupting the model

This dual-copy approach allows ControlNet to learn new control conditions without damaging the production-ready original diffusion model.

Sources: [README.md:13-17](https://github.com/lllyasviel/ControlNet/blob/main/README.md), [README.md:35-44](https://github.com/lllyasviel/ControlNet/blob/main/README.md)

## Zero Convolution Layers

Zero convolution is a key innovation in ControlNet that allows safe integration of control signals:

```mermaid
flowchart LR
    subgraph "Zero Convolution"
        Input["Control Signal"] --> ZeroConv["1×1 Convolution\n(Initial weights = 0)"]
        ZeroConv --> Output["Safe Control Signal"]
    end
```

A zero convolution is a 1×1 convolutional layer with both weights and biases initialized to zero. This means:

1. At the start of training, these layers output zero regardless of input
2. ControlNet initially has no effect on the diffusion process
3. During training, the weights gradually update to meaningful values
4. The model learns to use the control signal without initial disruption

This approach solves a critical problem: it allows ControlNet to start from a neutral state and gradually learn control without initially damaging the diffusion process.

Note: There is a common misconception that zero initialization would prevent learning due to zero gradients. However, this is incorrect because the gradients flow through the network, and while the initial forward pass outputs zero, the backward pass still computes meaningful gradients.

Sources: [README.md:19-21](https://github.com/lllyasviel/ControlNet/blob/main/README.md), [README.md:30-33](https://github.com/lllyasviel/ControlNet/blob/main/README.md)

## Integration with Stable Diffusion

ControlNet's components are strategically integrated with Stable Diffusion to enable controlled image generation:

```mermaid
flowchart TD
    subgraph "ControlNet Integration with Stable Diffusion"
        CondSignal["Conditioning Signal\n(e.g., edge, depth)"] --> Preprocessor["Annotator/Preprocessor"]
        Preprocessor --> ControlSignal["Control Signal"]
        
        ControlSignal --> ZeroConv["Zero Convolutions"]
        ZeroConv --> TrainableSD["Trainable SD Copies"]
        
        Prompt["Text Prompt"] --> TextEncoder["Text Encoder"]
        TextEncoder --> PromptEmbed["Prompt Embedding"]
        
        PromptEmbed --> OriginalSD["Original SD Blocks\n(Locked)"]
        TrainableSD -->|"Conditioning"| OriginalSD
        
        OriginalSD --> SDDecoder["SD Decoder"]
        SDDecoder --> GeneratedImage["Generated Image"]
    end
```

The integration involves:

1. The SD encoder is used as a backbone, with ControlNet replicating its structure
2. The core structure (locked copy, trainable copy, zero convolution) is repeated 14 times throughout the network
3. Control signals influence the diffusion process at multiple levels
4. The original SD encoder does not need to store gradients, which is memory-efficient

This architecture gives ControlNet the advantage of using SD's powerful encoder as a deep backbone while learning to adapt various control signals. The control signal and conditioning information become intertwined at multiple levels of processing.

Sources: [README.md:35-44](https://github.com/lllyasviel/ControlNet/blob/main/README.md)

## Code Implementation

The ControlNet module is defined as a neural network class in the codebase. Looking at the configuration file, we can see the key parameters:

```yaml
control_stage_config:
  target: cldm.cldm.ControlNet
  params:
    use_checkpoint: True
    image_size: 32 # unused
    in_channels: 4
    hint_channels: 3
    model_channels: 320
    attention_resolutions: [ 4, 2, 1 ]
    num_res_blocks: 2
    channel_mult: [ 1, 2, 4, 4 ]
    num_head_channels: 64
    use_spatial_transformer: True
    use_linear_in_transformer: True
    transformer_depth: 1
    context_dim: 1024
    legacy: False
```

The `only_mid_control` parameter (set by default to `False`) determines whether ControlNet influences only the middle block of Stable Diffusion or applies conditioning throughout all levels.

The implementation includes mechanisms to add ControlNet to existing Stable Diffusion models, as evidenced by the tool scripts. This is done by mapping weights from the original SD model to corresponding positions in ControlNet.

```mermaid
graph TD
    subgraph "ControlNet Code Structure"
        CN["ControlNet class"]
        CLM["ControlLDM class"]
        CUM["ControlledUnetModel"]
        
        CN -->|"Provides control\nfunctionality"| CLM
        CLM -->|"Controls"| CUM
        CUM -->|"Modified version of"| UNet["Stable Diffusion UNet"]
    end
```

The diagram above shows the relationship between key classes in the ControlNet implementation:
- `ControlNet`: Implements the control network architecture
- `ControlLDM`: A latent diffusion model that incorporates ControlNet
- `ControlledUnetModel`: A modified UNet model that accepts conditioning from ControlNet

Sources: [models/cldm_v21.yaml:20-37](https://github.com/lllyasviel/ControlNet/blob/main/models/cldm_v21.yaml), [tool_add_control_sd21.py:27-46](https://github.com/lllyasviel/ControlNet/blob/main/tool_add_control_sd21.py)

## Initialization and Weight Management

The architecture of ControlNet is designed to be both memory-efficient and easy to train on smaller datasets. Key aspects of the weight management include:

1. **Weight Initialization**:
   - Zero convolution layers start with weights and biases set to zero
   - Other ControlNet layers are initialized with weights from the corresponding SD model

2. **Training Configuration**:
   - The SD model can be locked during training (`sd_locked` parameter)
   - Control can be applied only to the middle block or to all levels (`only_mid_control` parameter)
   - Learning rate can be set specifically for ControlNet training

3. **Weight Transfer**:
   - Tools like `tool_add_control_sd21.py` allow adding ControlNet to existing SD models
   - The weight mapping follows a specific pattern, copying weights from SD to the corresponding ControlNet layers

```mermaid
flowchart TD
    subgraph "ControlNet Training Initialization"
        SDModel["Stable Diffusion Model"] -->|"Copy weights"| ControlNetInit["Initialize ControlNet"]
        ControlNetInit -->|"Zero init"| ZeroConvs["Zero Convolution Layers"]
        ControlNetInit -->|"Copy weights"| TrainableCopy["Trainable Copy"]
        ControlNetInit -->|"Copy weights\n(no gradient)"| LockedCopy["Locked Copy"]
        
        Dataset["Training Dataset"] --> TrainLoop["Training Loop"]
        TrainableCopy --> TrainLoop
        ZeroConvs --> TrainLoop
        
        TrainLoop -->|"Update weights"| UpdatedCN["Trained ControlNet"]
        LockedCopy --> UpdatedCN
    end
```

This approach allows ControlNet to:
- Start from a baseline of the high-quality SD model
- Safely learn new control capabilities without damaging existing ones
- Train efficiently even on consumer-grade hardware
- Create specialized control models for various conditioning signals

Sources: [tutorial_train_sd21.py:10-23](https://github.com/lllyasviel/ControlNet/blob/main/tutorial_train_sd21.py), [tool_add_control_sd21.py:18-46](https://github.com/lllyasviel/ControlNet/blob/main/tool_add_control_sd21.py)

---

# Page: Memory Optimization

# Memory Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/low_vram.md](docs/low_vram.md)
- [github_page/ram12.jpg](github_page/ram12.jpg)
- [gradio_scribble2image.py](gradio_scribble2image.py)

</details>



This page documents the memory optimization techniques implemented in ControlNet to reduce VRAM usage, making the model more accessible to users with limited GPU memory resources.

## Purpose and Scope

ControlNet includes a "Low VRAM Mode" that dynamically shifts model components between GPU and CPU memory during different phases of the inference process. This optimization is particularly valuable for:

- Users with GPUs that have limited VRAM (e.g., 8GB cards)
- Users who want to process larger batch sizes
- Running ControlNet on less powerful hardware

For information about the core architecture that this memory optimization applies to, see [Core Components](#2.1).

## Enabling Low VRAM Mode

The memory optimization feature can be enabled by modifying the `config.py` file:

```python
save_memory = True
```

By default, this setting is typically `False`. When enabled, ControlNet will use the memory optimization techniques described in this document.

Sources: [docs/low_vram.md:1-15]()

## Memory Management Mechanism

### Low VRAM Shift Function

The core of ControlNet's memory optimization is the `low_vram_shift()` method in the model implementation. This method strategically moves model components between GPU and CPU memory depending on which phase of the pipeline is currently active.

```mermaid
flowchart TD
    subgraph "Memory Optimization Process"
        Config["config.save_memory"]
        Check{"Is save_memory
        enabled?"}
        NoOpt["Run without
        optimization"]
        BeforeCond["Before conditioning:
        low_vram_shift(is_diffusing=False)"]
        BeforeDiff["Before diffusion:
        low_vram_shift(is_diffusing=True)"]
        AfterDiff["After diffusion:
        low_vram_shift(is_diffusing=False)"]
    end

    Config --> Check
    Check -->|"No"| NoOpt
    Check -->|"Yes"| BeforeCond
    BeforeCond --> BeforeDiff
    BeforeDiff --> AfterDiff
```

The optimization identifies which components are needed during different phases:

1. **Conditioning Phase**: When processing the input conditions (prompt, control signal)
2. **Diffusion Phase**: When running the actual diffusion sampling process
3. **Decoding Phase**: When converting the latent representation to the final image

By loading only the necessary components into GPU memory for each phase, the overall VRAM requirement is significantly reduced.

Sources: [gradio_scribble2image.py:39-41](), [gradio_scribble2image.py:46-47](), [gradio_scribble2image.py:55-56]()

### Component Shifting

The `low_vram_shift()` method manages memory by moving model components according to the current processing phase:

```mermaid
flowchart TB
    subgraph "Component Shifting Between Memory"
        subgraph "GPU Memory"
            ActiveComps["Active Components
            Required for Current Phase"]
        end
        
        subgraph "CPU Memory"
            InactiveComps["Inactive Components
            Not Required for Current Phase"]
        end
        
        IsD{"is_diffusing
        parameter"}
        
        IsD -->|"False (Conditioning/Decoding)"| CondState["Load conditioning components
        Move diffusion components to CPU"]
        IsD -->|"True (Diffusion)"| DiffState["Load diffusion components
        Move conditioning components to CPU"]
        
        CondState --> ActiveComps
        CondState --> InactiveComps
        DiffState --> ActiveComps
        DiffState --> InactiveComps
    end
```

When `low_vram_shift()` is called with:
- `is_diffusing=False`: Components needed for conditioning or decoding are loaded to GPU
- `is_diffusing=True`: Components needed for the diffusion process are loaded to GPU

This pattern ensures that only the currently needed model components consume GPU memory at any given time.

Sources: [gradio_scribble2image.py:39-41](), [gradio_scribble2image.py:46-47](), [gradio_scribble2image.py:55-56]()

## Implementation in the Pipeline

The memory optimization is integrated at strategic points in the inference pipeline, as shown in this typical processing flow:

```mermaid
sequenceDiagram
    participant User as "User Request"
    participant Proc as "ControlNet Pipeline"
    participant Model as "ControlNet Model"
    participant GPU as "GPU Memory"
    participant CPU as "CPU Memory"
    
    User->>Proc: Request image generation
    Proc->>Model: Check if save_memory is enabled
    
    alt save_memory = True
        Proc->>Model: Call low_vram_shift(is_diffusing=False)
        Model->>GPU: Load conditioning components
        Model->>CPU: Move diffusion components
        Proc->>Model: Process conditioning (prompt, control)
        
        Proc->>Model: Call low_vram_shift(is_diffusing=True)
        Model->>GPU: Load diffusion components
        Model->>CPU: Move conditioning components
        Proc->>Model: Run diffusion sampling
        
        Proc->>Model: Call low_vram_shift(is_diffusing=False)
        Model->>GPU: Load decoding components
        Model->>CPU: Move diffusion components
        Proc->>Model: Decode latent to image
    else save_memory = False
        Proc->>Model: Keep all components on GPU
        Proc->>Model: Complete full pipeline
    end
    
    Proc->>User: Return generated image
```

The key points where memory shifting occurs:

1. **Before conditioning:**
   ```python
   if config.save_memory:
       model.low_vram_shift(is_diffusing=False)
   ```

2. **Before diffusion sampling:**
   ```python
   if config.save_memory:
       model.low_vram_shift(is_diffusing=True)
   ```

3. **After diffusion (before decoding):**
   ```python
   if config.save_memory:
       model.low_vram_shift(is_diffusing=False)
   ```

This implementation pattern can be observed in the various Gradio applications throughout the codebase.

Sources: [gradio_scribble2image.py:39-41](), [gradio_scribble2image.py:46-47](), [gradio_scribble2image.py:55-56]()

## Performance Trade-offs

The Low VRAM Mode has both benefits and limitations:

| Aspect | Impact |
|--------|--------|
| VRAM Usage | Significantly reduced peak memory requirement |
| Processing Time | Slightly increased due to CPU-GPU transfers |
| Batch Size | Enables larger batch sizes on the same hardware |
| CPU Memory | Requires sufficient RAM to hold shifted components |
| Compatibility | May perform differently across GPU models |

## Use Cases and Results

According to the documentation, when Low VRAM Mode is enabled, users can achieve significantly larger batch sizes. For example, it's possible to diffuse at a batch size of 12 on an 8GB GPU card, which would not be possible without the optimization.

This capability is particularly valuable for:
- Running ControlNet on consumer-grade GPUs (e.g., GTX 1070, RTX 2060)
- Batch processing multiple images simultaneously
- Environments where GPU memory is shared with other applications

Sources: [docs/low_vram.md:11-15]()

## Status and Limitations

The Low VRAM Mode is noted as experimental in the documentation:
> "This feature is still being tested - not all graphics cards are guaranteed to succeed."

This means users should be aware that:
- Success may vary depending on specific GPU hardware
- Future updates might modify how the optimization works
- Some edge cases might not work as expected

Sources: [docs/low_vram.md:9-11]()

---

# Page: Annotators

# Annotators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Annotators in ControlNet are specialized preprocessors that extract control signals from input images. These control signals guide the image generation process by providing conditional information to the ControlNet architecture, which then influences Stable Diffusion's output. This page provides an overview of the annotator system and its role in the ControlNet pipeline. For details on specific annotator types, see the respective subpages ([Edge Detection](#3.1), [Line Detection](#3.2), etc.).

## Overview

Annotators serve as the first stage in the ControlNet image generation pipeline. They analyze input images and extract specific features as control signals, which are then used to condition the generation process. The choice of annotator determines the type of control applied to the generated image.

```mermaid
flowchart LR
    subgraph "ControlNet Pipeline"
        direction LR
        InputImage["Input Image"] --> Annotator["Annotator Module"]
        Annotator --> ControlSignal["Control Signal"]
        ControlSignal --> ControlNet["ControlNet Model"]
        Prompt["Text Prompt"] --> SD["Stable Diffusion"]
        ControlNet --> |"Conditioning"| SD
        SD --> |"Latent"| Decoder["Decoder"]
        Decoder --> OutputImage["Generated Image"]
    end
```

Sources: README.md:70-95, README.md:96-100, README.md:101-112, README.md:155-168, README.md:169-181, README.md:182-194, README.md:195-216

## Annotator Categories

ControlNet provides multiple annotator types, each extracting different forms of control signals:

| Category | Annotator Types | Control Signal | Use Case |
|----------|----------------|---------------|----------|
| Edge Detection | Canny, HED | Edge maps | Structural guidance |
| Line Detection | M-LSD | Straight lines | Architectural control |
| Pose Detection | OpenPose | Human skeleton | Human pose control |
| Depth Processing | MiDaS | Depth maps, Normal maps | 3D structure control |
| Segmentation | Uniformer | Semantic regions | Region-based control |
| Scribble | Manual, Fake | Sketch lines | Sketch-based control |

```mermaid
graph TD
    subgraph "Annotator Categories"
        direction TB
        
        subgraph "Edge Detection"
            Canny["Canny Edge Detection"]
            HED["HED Boundary Detection"]
        end
        
        subgraph "Line Detection"
            MLSD["M-LSD Line Detection"]
        end
        
        subgraph "Pose Detection"
            OpenPose["OpenPose Detector"]
        end
        
        subgraph "Depth Processing"
            MiDaS["MiDaS Depth Estimation"]
            MiDaS -->|"Conversion"| Normal["Normal Map Generation"]
        end
        
        subgraph "Segmentation"
            Uniformer["Uniformer Segmentation"]
        end
        
        subgraph "Scribble Processing"
            Manual["Manual Scribbles"]
            Fake["Fake Scribbles (Auto-generated)"]
        end
    end
```

Sources: README.md:72-81, README.md:86-98, README.md:101-112, README.md:116-153, README.md:155-167, README.md:169-181, README.md:182-194, README.md:195-216

## Annotator Workflow

All annotators follow a similar workflow:

1. **Input Processing**: Receive an input image
2. **Feature Extraction**: Apply specialized algorithms to extract desired features
3. **Control Signal Generation**: Convert extracted features into a control signal format compatible with ControlNet

```mermaid
flowchart LR
    Input["Input Image"] --> Preprocessor["Preprocessor"]
    Preprocessor --> FeatureExtractor["Feature Extractor"]
    FeatureExtractor --> PostProcessor["Post-processor"]
    PostProcessor --> ControlSignal["Control Signal"]
    
    subgraph "Annotator Module"
        Preprocessor
        FeatureExtractor
        PostProcessor
    end
```

Sources: README.md:72-81, README.md:86-98, README.md:101-112, README.md:116-153

## Implementation Architecture

The annotator system is organized as a collection of specialized modules, each implementing specific feature extraction algorithms. Model weights for various annotators are stored separately and loaded when needed.

```mermaid
classDiagram
    class Annotator {
        +process(image) ControlSignal
    }
    
    Annotator <|-- CannyDetector
    Annotator <|-- HEDDetector
    Annotator <|-- MLSDDetector
    Annotator <|-- OpenposeDetector
    Annotator <|-- MidasDepthProcessor
    Annotator <|-- UniformerSegmenter
    Annotator <|-- ScribbleProcessor
    
    class ControlNetApp {
        +Annotator annotator
        +process_image(image) ControlSignal
        +generate_image(prompt, control_signal) Image
    }
    
    ControlNetApp --* Annotator
```

Sources: README.md:66-67, README.md:305-309

## Integration with Gradio Applications

Each annotator is integrated into a specific Gradio application, enabling users to interact with different control types:

| Annotator | Gradio Application | Command |
|-----------|-------------------|---------|
| Canny Edge | `gradio_canny2image.py` | `python gradio_canny2image.py` |
| M-LSD Line | `gradio_hough2image.py` | `python gradio_hough2image.py` |
| HED Boundary | `gradio_hed2image.py` | `python gradio_hed2image.py` |
| Scribble | `gradio_scribble2image.py` | `python gradio_scribble2image.py` |
| Interactive Scribble | `gradio_scribble2image_interactive.py` | `python gradio_scribble2image_interactive.py` |
| Fake Scribble | `gradio_fake_scribble2image.py` | `python gradio_fake_scribble2image.py` |
| OpenPose | `gradio_pose2image.py` | `python gradio_pose2image.py` |
| Semantic Segmentation | `gradio_seg2image.py` | `python gradio_seg2image.py` |
| Depth | `gradio_depth2image.py` | `python gradio_depth2image.py` |
| Normal Map | `gradio_normal2image.py` | `python gradio_normal2image.py` |

Sources: README.md:76-77, README.md:90-91, README.md:104-105, README.md:118-119, README.md:132-133, README.md:145-146, README.md:159-160, README.md:173-174, README.md:187-188, README.md:202-203

## Data Flow

The following diagram illustrates the data flow from input image through the annotator system to the final generated image:

```mermaid
flowchart LR
    InputImage["Input Image"] --> Annotator
    
    subgraph "Annotator System"
        Annotator --> ProcessedControl["Processed Control Signal"]
    end
    
    ProcessedControl --> ControlNetZeroConv["ControlNet Zero Convolutions"]
    ControlNetZeroConv --> TrainableCopy["ControlNet Trainable Copy"]
    
    Prompt["Text Prompt"] --> TextEncoder["Text Encoder"]
    TextEncoder --> PromptEmbedding["Prompt Embedding"]
    
    PromptEmbedding --> SDUNet["SD U-Net"]
    TrainableCopy --> |"Conditioning"| SDUNet
    
    SDUNet --> Latent["Latent Representation"]
    Latent --> Decoder["Decoder"]
    Decoder --> GeneratedImage["Generated Image"]
```

Sources: README.md:35-40

## Configuration and Usage

Annotators require specific pre-trained model weights to function properly. These weights must be downloaded and placed in the appropriate directory structure:

- SD models must be placed in `ControlNet/models`
- Detector models must be placed in `ControlNet/annotator/ckpts`

All required model weights can be downloaded from the [ControlNet Hugging Face page](https://huggingface.co/lllyasviel/ControlNet).

Sources: README.md:65-67

## "Guess Mode" / Non-Prompt Mode

Annotators can also operate in a special "Guess Mode" where the ControlNet encoder attempts to recognize the content of the input control map without explicit text prompts. This mode can produce interesting results by letting the system interpret the control signal based on its training.

Sources: README.md:226-280

---

# Page: Edge Detection

# Edge Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [annotator/hed/__init__.py](annotator/hed/__init__.py)
- [gradio_canny2image.py](gradio_canny2image.py)
- [gradio_hed2image.py](gradio_hed2image.py)

</details>



## Introduction

Edge detection is a fundamental preprocessing technique in the ControlNet framework that generates structural information from input images to guide the image generation process. This page documents the edge detection annotators available in ControlNet: HED (Holistically-Nested Edge Detection) and Canny edge detection.

For information about line detection, which is a related but distinct technique focused on extracting straight lines, see [Line Detection](#3.2).

Sources: [annotator/hed/__init__.py:1-5]()

## Overview of Edge Detection in ControlNet

Edge detection annotators serve as conditional signal generators in the ControlNet pipeline. They process input images to extract edge information, which is then used to guide the Stable Diffusion model's generation process, allowing for structural control over the output images.

```mermaid
flowchart LR
    subgraph "Edge Detection Annotators"
        direction LR
        HED["HEDdetector"]
        Canny["CannyDetector"]
    end
    
    InputImage["Input Image"] --> EdgeDetection
    
    subgraph "EdgeDetection"
        direction TB
        HED
        Canny
    end
    
    EdgeDetection --> EdgeMap["Edge Map"]
    EdgeMap --> ControlNet["ControlNet Model"]
    Prompt["Text Prompt"] --> ControlNet
    ControlNet --> SD["Stable Diffusion"]
    SD --> OutputImage["Generated Image"]
```

**Role of Edge Detection in ControlNet Pipeline**

Sources: [gradio_hed2image.py:26-67](), [gradio_canny2image.py:26-65]()

## HED Edge Detection

HED (Holistically-Nested Edge Detection) is an advanced edge detection technique that uses deep learning to detect edges at multiple scales and produce smooth, continuous edge maps.

### HED Implementation

ControlNet employs an improved version of HED edge detection with an Apache 2.0 license. The implementation is designed to produce smoother edges that work better for image-to-image translation tasks than the original HED implementation.

```mermaid
classDiagram
    class HEDdetector {
        +netNetwork: ControlNetHED_Apache2
        +__init__()
        +__call__(input_image)
    }
    
    class ControlNetHED_Apache2 {
        +norm: Parameter
        +block1: DoubleConvBlock
        +block2: DoubleConvBlock
        +block3: DoubleConvBlock
        +block4: DoubleConvBlock
        +block5: DoubleConvBlock
        +__call__(x)
    }
    
    class DoubleConvBlock {
        +convs: Sequential
        +projection: Conv2d
        +__init__(input_channel, output_channel, layer_number)
        +__call__(x, down_sampling)
    }
    
    HEDdetector --> ControlNetHED_Apache2: uses
    ControlNetHED_Apache2 --> DoubleConvBlock: contains
```

The HED detector architecture consists of:

1. A neural network model (`ControlNetHED_Apache2`) with 5 blocks of convolutional layers
2. Each block contains multiple convolutional layers and a projection layer
3. The model processes the image at different scales to detect edges at various levels of detail
4. The outputs from all scales are combined to produce a final edge map

Sources: [annotator/hed/__init__.py:17-55]()

### HED Detection Process

The HED detection process involves the following steps:

1. The input image is converted to a PyTorch tensor
2. The tensor is passed through the neural network model
3. The model outputs 5 edge maps at different scales
4. These edge maps are resized to match the original image size
5. The edge maps are combined using a sigmoid function to produce the final edge map

```mermaid
sequenceDiagram
    participant Input as "Input Image"
    participant HED as "HEDdetector"
    participant Network as "ControlNetHED_Apache2"
    participant Output as "Edge Map"
    
    Input->>HED: input_image
    HED->>HED: Convert to tensor
    HED->>Network: Forward pass
    Network->>Network: Process through blocks
    Network->>HED: Return 5 projections
    HED->>HED: Resize projections
    HED->>HED: Stack projections
    HED->>HED: Apply sigmoid
    HED->>Output: Return edge map
```

Sources: [annotator/hed/__init__.py:56-78]()

## Canny Edge Detection

Canny edge detection is a classical computer vision algorithm that detects edges by finding the pixels where the gradient of the image intensity is highest. Unlike HED, which uses a neural network, Canny edge detection relies on a multi-stage algorithm.

### Canny vs. HED

| Feature | Canny Edge Detection | HED Edge Detection |
|---------|----------------------|-------------------|
| Implementation | Classical algorithm | Neural network |
| Parameters | Requires threshold tuning | No threshold parameters |
| Edge Quality | Sharp, binary edges | Smooth, continuous edges |
| Computational Cost | Lower | Higher |
| Adaptability | Less adaptive to context | More adaptive to semantic content |
| Control | Fine control via thresholds | Limited parameter control |

Sources: [gradio_canny2image.py:13](), [annotator/hed/__init__.py:56-78]()

## Edge Maps as Control Signals

Both edge detection methods generate edge maps that serve as control signals for the ControlNet model. The process works as follows:

1. An input image is processed by the selected edge detector (HED or Canny)
2. The resulting edge map is normalized and converted to a tensor
3. The tensor is fed into the ControlNet model as a conditioning signal
4. The ControlNet model uses this signal to guide the Stable Diffusion model's generation process

```mermaid
flowchart TD
    subgraph "Edge Detection Process"
        InputImage["Input Image"] --> Detector["Edge Detector (HED/Canny)"]
        Detector --> EdgeMap["Edge Map"]
    end
    
    subgraph "Conditioning Process"
        EdgeMap --> Normalize["Normalize (0-1)"]
        Normalize --> Tensor["Convert to Tensor"]
        Tensor --> Stack["Stack for batch processing"]
        Stack --> Rearrange["Rearrange dimensions"]
    end
    
    subgraph "Generation Process"
        Rearrange --> ControlNet["ControlNet"]
        TextPrompt["Text Prompt"] --> ControlNet
        ControlNet --> SD["Stable Diffusion"]
        SD --> Decode["Decoder"]
        Decode --> OutputImage["Generated Image"]
    end
```

Sources: [gradio_hed2image.py:26-67](), [gradio_canny2image.py:26-65]()

## Gradio Applications for Edge Detection

The ControlNet repository provides two Gradio web applications for edge detection-based image generation:

1. `gradio_hed2image.py` - Uses HED edge detection
2. `gradio_canny2image.py` - Uses Canny edge detection

Both applications follow a similar workflow:

1. The user uploads an input image
2. The user provides a text prompt
3. The application applies the respective edge detection method to the input image
4. The edge map and prompt are fed into the ControlNet model
5. The model generates new images based on the edge structure and prompt

The Canny application provides additional parameters for controlling the edge detection process:
- `low_threshold`: The lower threshold for the Canny edge detector (default: 100)
- `high_threshold`: The higher threshold for the Canny edge detector (default: 200)

Both applications also provide advanced options for controlling the generation process:
- Number of samples
- Image resolution
- Control strength
- Guidance scale
- Seed value
- DDIM steps and eta

```mermaid
graph TD
    subgraph "Gradio Applications"
        HEDApp["gradio_hed2image.py"]
        CannyApp["gradio_canny2image.py"]
    end
    
    subgraph "Edge Detectors"
        HEDDetector["HEDdetector"]
        CannyDetector["CannyDetector"]
    end
    
    subgraph "Models"
        ControlNet["ControlNet Model"]
        SD["Stable Diffusion"]
    end
    
    HEDApp --> HEDDetector
    CannyApp --> CannyDetector
    
    HEDDetector --> ControlNet
    CannyDetector --> ControlNet
    
    ControlNet --> SD
    SD --> Output["Generated Images"]
```

Sources: [gradio_hed2image.py:70-98](), [gradio_canny2image.py:68-97]()

## Processing Function Implementation

The core processing function in both Gradio applications follows these steps:

1. Preprocess the input image (resize, convert to HWC3 format)
2. Apply the edge detection method (HED or Canny)
3. Convert the edge map to a PyTorch tensor and normalize it
4. Prepare the conditioning and unconditional guidance
5. Run the DDIM sampler with the ControlNet model
6. Decode the generated latent representation into images
7. Return both the edge map and the generated images

Key differences between the HED and Canny implementations:
- HED directly applies the `HEDdetector` without additional parameters
- Canny applies the `CannyDetector` with user-specified low and high thresholds

Sources: [gradio_hed2image.py:26-67](), [gradio_canny2image.py:26-65]()

## Summary

Edge detection annotators are crucial components in the ControlNet framework, providing structural control signals for guided image generation. The repository implements two types of edge detection:

1. HED edge detection: A neural network-based approach that provides smoother, more continuous edges
2. Canny edge detection: A classical algorithm that provides sharper, more defined edges with threshold control

These edge detection methods, along with the corresponding Gradio applications, enable users to generate images that preserve the structural elements of an input image while adapting to a new style or content specified by a text prompt.

---

# Page: Line Detection

# Line Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [annotator/mlsd/__init__.py](annotator/mlsd/__init__.py)
- [gradio_hough2image.py](gradio_hough2image.py)

</details>



## Purpose and Scope

This document covers the Line Detection component of ControlNet, which uses the MLSD (Mobile Line Segment Detection) algorithm to extract straight line segments from input images. These line segments serve as conditioning signals for the Stable Diffusion model, enabling precise control over structural elements in generated images.

Unlike general edge detection (covered in [Edge Detection](#3.1)), line detection specifically identifies straight line segments, making it particularly effective for architectural imagery, technical drawings, and scenarios where structural lines are important.

## MLSD Detector Overview

The MLSD detector is implemented in the `MLSDdetector` class, which uses a MobileNetV2-based architecture specifically trained for line segment detection.

```mermaid
flowchart TD
    subgraph "MLSDdetector Class Flow"
        Input["Input Image"] --> Preprocessing["Preprocessing"]
        Preprocessing --> Model["MobileV2_MLSD_Large Model"]
        Model --> LineDetection["pred_lines() Function"]
        LineDetection --> Thresholding["Apply Thresholds (thr_v, thr_d)"]
        Thresholding --> Rendering["Line Rendering with CV2"]
        Rendering --> Output["Output Line Map"]
    end
```

The detector operates through the following process:
1. Loads a pre-trained `MobileV2_MLSD_Large` model
2. Processes the input image through the model to predict line segments
3. Applies two thresholds (`thr_v` and `thr_d`) to filter detected lines
4. Renders the detected lines as white lines on a black background using OpenCV

Key parameters:
- `thr_v`: Value threshold - Controls the confidence threshold for line detection
- `thr_d`: Distance threshold - Controls the minimum distance between detected lines

Sources: [annotator/mlsd/__init__.py:21-43]()

## Implementation Details

The `MLSDdetector` class is initialized by loading a pre-trained model from a checkpoint file. If the checkpoint doesn't exist locally, it's downloaded from a remote source.

```python
model_path = os.path.join(annotator_ckpts_path, "mlsd_large_512_fp32.pth")
if not os.path.exists(model_path):
    load_file_from_url(remote_model_path, model_dir=annotator_ckpts_path)
model = MobileV2_MLSD_Large()
model.load_state_dict(torch.load(model_path), strict=True)
self.model = model.cuda().eval()
```

The core line detection happens in the `__call__` method, which takes three parameters:
- `input_image`: The image to detect lines in
- `thr_v`: Value threshold for detection
- `thr_d`: Distance threshold for detection

The method:
1. Creates an empty output image
2. Uses the `pred_lines` function to detect lines
3. Draws each detected line on the output image using OpenCV's `cv2.line`
4. Returns the first channel of the output image (since all channels are identical)

Sources: [annotator/mlsd/__init__.py:21-43]()

## Integration with ControlNet Pipeline

The MLSD detector is integrated into the ControlNet system as a preprocessor that provides visual control signals.

```mermaid
flowchart LR
    subgraph "ControlNet Line Detection Pipeline"
        InputImage["User Input Image"] --> MLSDdetector["MLSDdetector Class"]
        MLSDdetector --> LineMap["Line Map"]
        LineMap --> NormalizeTensor["Normalize to Tensor"]
        NormalizeTensor --> ControlNet["ControlNet Model"]
        TextPrompt["Text Prompt"] --> ControlNet
        ControlNet --> StableDiffusion["Stable Diffusion"]
        StableDiffusion --> GeneratedImage["Generated Image"]
    end
```

The integration process is handled by the `process` function in the Gradio interface:

1. The input image is preprocessed and passed to the `MLSDdetector`
2. The resulting line map is resized to match the target resolution
3. The line map is converted to a PyTorch tensor and normalized
4. This tensor serves as the control signal for ControlNet
5. The ControlNet model conditions the Stable Diffusion process based on this control signal
6. The final image is generated, influenced by both the line structure and the text prompt

Sources: [gradio_hough2image.py:26-67]()

## Gradio Interface

The line detection functionality is exposed through a Gradio web interface defined in `gradio_hough2image.py`.

```mermaid
flowchart TD
    subgraph "Gradio Hough2Image Interface Components"
        UI["gradio_hough2image.py"] --> InputColumn["Left Column"]
        UI --> OutputColumn["Right Column (result_gallery)"]
        
        InputColumn --> ImageUpload["input_image"]
        InputColumn --> PromptInput["prompt"]
        InputColumn --> RunButton["run_button"]
        InputColumn --> AdvancedOptions["Advanced Options Accordion"]
        
        AdvancedOptions --> NumSamples["num_samples"]
        AdvancedOptions --> ImageRes["image_resolution"]
        AdvancedOptions --> ControlStrength["strength"]
        AdvancedOptions --> GuessMode["guess_mode"]
        AdvancedOptions --> HoughParams["Hough Parameters"]
        
        HoughParams --> HoughRes["detect_resolution"]
        HoughParams --> ValueThreshold["value_threshold"]
        HoughParams --> DistanceThreshold["distance_threshold"]
    end
```

The interface allows users to:
1. Upload an input image
2. Specify a text prompt
3. Configure parameters for both line detection and image generation
4. Generate images that maintain the line structure of the input while matching the text prompt

Key parameters specific to line detection:
- `detect_resolution`: Resolution at which line detection is performed (default: 512)
- `value_threshold`: Confidence threshold for line detection (default: 0.1)
- `distance_threshold`: Minimum distance threshold for line detection (default: 0.1)

Note: While the interface is labeled "Control Stable Diffusion with Hough Line Maps," it actually uses the MLSD method rather than the Hough transform.

Sources: [gradio_hough2image.py:70-97]()

## Process Function Details

The core functionality is implemented in the `process` function, which handles:

1. Image preprocessing: Converting the input image to the proper format
2. Line detection: Using the `MLSDdetector` to create a line map
3. Control signal generation: Preparing the line map as a conditioning tensor
4. Image generation: Using ControlNet and Stable Diffusion to create the output

The function's steps:
1. Convert the input image to the correct format using `HWC3`
2. Apply the MLSD detector with the specified thresholds
3. Resize images to the target resolution
4. Convert the detected map to a PyTorch tensor and normalize it
5. Set up conditioning and unconditional guidance
6. Apply memory optimization if needed
7. Run the DDIM sampler to generate images
8. Decode and format the results

The processed line map is returned alongside the generated images, allowing the user to see what conditioning signal was used.

Sources: [gradio_hough2image.py:26-67]()

## Usage Example

A typical usage flow:

1. User uploads an architectural image or sketch
2. Sets a prompt describing the desired output (e.g., "a modern house with large windows")
3. Adjusts line detection parameters if needed:
   - Increase `value_threshold` for fewer, more confident lines
   - Decrease `value_threshold` for more lines, including less confident ones
   - Adjust `distance_threshold` to control line spacing
4. Sets the desired control strength to determine how strictly the output follows the line structure
5. Clicks "Run" to generate the output

The system returns both the detected line map and the generated image(s), showing how the structural information guided the generation process.

Sources: [gradio_hough2image.py:26-67](), [gradio_hough2image.py:70-97]()

---

# Page: Pose Detection

# Pose Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [annotator/openpose/__init__.py](annotator/openpose/__init__.py)
- [gradio_pose2image.py](gradio_pose2image.py)

</details>



## Overview

The Pose Detection module in ControlNet provides human pose estimation capabilities through an implementation of OpenPose. This system detects human body poses (and optionally hand poses) from input images, producing visual representations of human skeletons that can be used as conditioning inputs for Stable Diffusion image generation.

Unlike other conditioning methods like edge detection ([Edge Detection](#3.1)) or line detection ([Line Detection](#3.2)), pose detection specifically focuses on human anatomy and posture, enabling precise control over the positioning and poses of human figures in generated images.

## OpenPose Architecture

The pose detection system is based on OpenPose, originally developed by CMU's Perceptual Computing Lab and adapted for use in ControlNet. The implementation includes separate models for body pose and hand pose detection.

```mermaid
flowchart TD
    subgraph "OpenPoseDetector"
        Input["Input Image"] --> BodyEstimation["Body Estimation"]
        BodyEstimation --> |"candidates, subset"| Canvas["Create Canvas"]
        Canvas --> DrawBodyPose["Draw Body Pose"]
        
        subgraph "Optional Hand Detection"
            DrawBodyPose --> |"if hand=True"| HandDetect["Hand Detection"]
            HandDetect --> |"hands_list"| HandEstimation["Hand Estimation"]
            HandEstimation --> DrawHandPose["Draw Hand Pose"]
        end
        
        DrawBodyPose --> |"if hand=False"| Output["Output Image"]
        DrawHandPose --> Output
    end

    Output --> |"Control Signal"| ControlNet["ControlNet"]
```

Sources: [annotator/openpose/__init__.py:21-49]()

## Implementation Details

The `OpenposeDetector` class serves as the main interface for pose detection. It initializes and manages the body and hand pose estimation models.

### Key Components

| Component | Description |
|-----------|-------------|
| Body Estimation | Detects body keypoints and connections |
| Hand Estimation | Detects hand keypoints (optional) |
| Canvas Generation | Creates a visual representation of the detected poses |

The detector loads pre-trained models from specified paths:

```mermaid
flowchart LR
    subgraph "Model Loading"
        CheckPaths["Check Model Paths"] --> |"Missing"| DownloadModels["Download Models"]
        CheckPaths --> |"Exists"| LoadModels["Load Models"]
        DownloadModels --> LoadModels
        LoadModels --> BodyModel["Body Pose Model"]
        LoadModels --> HandModel["Hand Pose Model"]
    end

    BodyModel --> OpenposeDetector["OpenposeDetector"]
    HandModel --> OpenposeDetector
```

Sources: [annotator/openpose/__init__.py:21-32]()

### Detection Process

The detection process involves:

1. Converting the input image format (BGR to RGB)
2. Running the body pose estimation model to detect body keypoints
3. Drawing the body pose skeleton on a blank canvas 
4. (Optional) Detecting and drawing hand poses
5. Returning both the visualization and the raw detection data

```mermaid
sequenceDiagram
    participant App as "Gradio App"
    participant Detector as "OpenposeDetector"
    participant Body as "Body Estimation"
    participant Hand as "Hand Estimation"
    participant Utils as "Utility Functions"
    
    App->>Detector: __call__(image, hand=False)
    Detector->>Detector: Convert image format
    Detector->>Body: Estimate body pose
    Body-->>Detector: Return candidate and subset
    Detector->>Utils: draw_bodypose(canvas, candidate, subset)
    
    alt hand=True
        Detector->>Utils: handDetect(candidate, subset, image)
        Utils-->>Detector: Return hands_list
        loop for each detected hand
            Detector->>Hand: Estimate hand pose
            Hand-->>Detector: Return hand peaks
        end
        Detector->>Utils: draw_handpose(canvas, all_hand_peaks)
    end
    
    Detector-->>App: Return canvas and detection data
```

Sources: [annotator/openpose/__init__.py:34-49]()

## Integration with ControlNet

The pose detection module integrates with the ControlNet pipeline as follows:

```mermaid
flowchart TD
    subgraph "Pose to Image Pipeline"
        InputImage["Input Image"] --> Preprocessing["Preprocessing (resize)"]
        Preprocessing --> OpenposeDetection["OpenPose Detection"]
        OpenposeDetection --> PoseMap["Pose Map"]
        PoseMap --> ResizeMap["Resize to Match Input"]
        ResizeMap --> ConvertToTensor["Convert to Tensor"]
        
        ConvertToTensor --> |"Control Signal"| ControlNetModel["ControlNet Model"]
        PromptText["Prompt Text"] --> |"Text Conditioning"| StableDiffusion["Stable Diffusion"]
        
        ControlNetModel --> |"Spatial Conditioning"| StableDiffusion
        StableDiffusion --> |"Latent Representation"| Decoder["Decoder"]
        Decoder --> OutputImage["Generated Image"]
    end
```

Sources: [gradio_pose2image.py:26-67]()

### Processing Flow

1. The input image is preprocessed and passed to the `OpenposeDetector`
2. The detector returns a pose map highlighting human skeleton structures
3. This pose map is resized to match the desired resolution
4. The pose map is converted to a tensor and used as conditioning for the ControlNet model
5. The ControlNet model guides the Stable Diffusion process using the pose information

## Gradio Interface

ControlNet provides a Gradio web application specifically for pose-controlled image generation:

```mermaid
flowchart TD
    subgraph "Gradio Pose2Image Interface"
        Upload["Upload Image"] --> InputImage["Input Image"]
        TextPrompt["Text Prompt"] --> ProcessButton["Run Button"]
        
        subgraph "Advanced Options"
            NumSamples["Number of Samples"]
            Resolution["Image Resolution"]
            ControlStrength["Control Strength"]
            GuessMode["Guess Mode"]
            OpenposeResolution["OpenPose Resolution"]
            Steps["DDIM Steps"]
            GuidanceScale["Guidance Scale"]
            Seed["Random Seed"]
            EtaValue["Eta (DDIM)"]
            AddedPrompt["Added Prompt"]
            NegativePrompt["Negative Prompt"]
        end
        
        InputImage --> ProcessButton
        ProcessButton --> |"process()"| ResultGallery["Result Gallery"]
    end
```

Sources: [gradio_pose2image.py:70-98]()

### Configuration Options

The Gradio interface offers several parameters to control the generation process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Images | Number of images to generate | 1 |
| Image Resolution | Resolution of the output images | 512 |
| Control Strength | Weight of the pose control signal | 1.0 |
| Guess Mode | Alternative conditioning mode | False |
| OpenPose Resolution | Resolution for pose detection | 512 |
| Steps | Number of denoising steps | 20 |
| Guidance Scale | Text guidance scale | 9.0 |
| Seed | Random seed (-1 for random) | Random |
| Eta | DDIM eta parameter | 0.0 |

Sources: [gradio_pose2image.py:70-95]()

## Data Flow in Pose Detection

The complete data flow from input image to generated output follows this path:

```mermaid
flowchart LR
    Input["Input Image"] --> Preprocess["HWC3 + Resize"]
    Preprocess --> OpenposeDetector["OpenposeDetector"]
    OpenposeDetector --> |"detected_map"| Resize["Resize to Target"]
    Resize --> |"control"| ConvertTensor["To CUDA Tensor"]
    
    ConvertTensor --> |"control"| Conditioning["Create Conditioning"]
    TextPrompt["Text Prompt"] --> |"prompt"| LearnedConditioning["Get Learned Conditioning"]
    LearnedConditioning --> |"c_crossattn"| Conditioning
    
    Conditioning --> |"cond"| DDIMSampler["DDIM Sampler"]
    DDIMSampler --> |"samples"| Decode["Decode First Stage"]
    Decode --> |"x_samples"| PostProcess["Post-processing"]
    PostProcess --> Results["Output Images"]
```

Sources: [gradio_pose2image.py:26-67]()

## Memory Optimization

The pose detection pipeline incorporates memory optimization techniques for systems with limited VRAM. When the `save_memory` configuration is enabled, the model shifts between low and high VRAM modes during different stages of processing.

```mermaid
flowchart TD
    Start["Start Process"] --> CheckMemory["Check save_memory config"]
    
    CheckMemory --> |"If True"| LowVRAMShiftOff["low_vram_shift(False)"]
    LowVRAMShiftOff --> CreateConditioning["Create Conditioning"]
    CreateConditioning --> |"If True"| LowVRAMShiftOn["low_vram_shift(True)"]
    
    LowVRAMShiftOn --> DDIM["Run DDIM Sampling"]
    DDIM --> |"If True"| LowVRAMShiftOffAgain["low_vram_shift(False)"]
    
    LowVRAMShiftOffAgain --> Decode["Decode Results"]
    Decode --> End["Return Results"]
    
    CheckMemory --> |"If False"| CreateConditioning
    CreateConditioning --> |"If False"| DDIM
    DDIM --> |"If False"| Decode
```

Sources: [gradio_pose2image.py:44-61]()

---

# Page: Depth and Normal Maps

# Depth and Normal Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [annotator/midas/__init__.py](annotator/midas/__init__.py)
- [gradio_depth2image.py](gradio_depth2image.py)
- [gradio_normal2image.py](gradio_normal2image.py)

</details>



## Purpose and Scope

This page documents the depth estimation and normal map generation capabilities in ControlNet. We'll cover the MiDaS depth detection system, how depth and normal maps are generated, and how these maps are used as conditioning signals for controlled image generation. For information on other conditioning methods like edge detection or pose estimation, see the respective pages [Edge Detection](#3.1) and [Pose Detection](#3.3).

## Overview of Depth and Normal Maps

Depth and normal maps provide 3D structural information about an image, which can be used to control the generation of new images while preserving spatial relationships.

```mermaid
flowchart TD
    subgraph "Depth and Normal Map Processing"
        A["Input Image"] --> B["MiDaSInference"]
        B --> C["Depth Map"]
        C --> D["Normal Map Calculation"]
        D --> E["Normal Map"]
    end
    
    subgraph "ControlNet Applications"
        C --> F["Depth-Conditioned Generation"]
        E --> G["Normal-Conditioned Generation"]
    end
```

**Diagram: Depth and Normal Map Pipeline in ControlNet**

Sources: [annotator/midas/__init__.py:13-42]()

## MiDaS Detection System

ControlNet uses the MiDaS (Mixed Data Supervision) model for monocular depth estimation. This system converts a standard 2D image into a depth map that represents the relative distance of objects from the camera.

```mermaid
classDiagram
    class MidasDetector {
        +model: MiDaSInference
        +__init__()
        +__call__(input_image, a, bg_th)
    }
    
    class MiDaSInference {
        +model_type: String
        +process(image)
    }
    
    MidasDetector --> MiDaSInference: uses
```

**Diagram: MiDaS Detection Classes**

The `MidasDetector` class initializes a `MiDaSInference` object with the "dpt_hybrid" model type and processes input images in two steps:
1. Generates a depth map that represents the estimated depth at each pixel
2. Computes a normal map that represents surface orientations

Sources: [annotator/midas/__init__.py:13-42]()

### Depth Map Generation

Depth maps represent the distance from the camera to objects in the scene. In the MiDaS detector:

1. The input image is normalized and passed through the MiDaS model
2. The resulting depth map is normalized to the range [0, 1]
3. The normalized values are scaled to [0, 255] for visualization

```python
depth_pt = depth.clone()
depth_pt -= torch.min(depth_pt)
depth_pt /= torch.max(depth_pt)
depth_pt = depth_pt.cpu().numpy()
depth_image = (depth_pt * 255.0).clip(0, 255).astype(np.uint8)
```

Sources: [annotator/midas/__init__.py:26-30]()

### Normal Map Generation

Normal maps represent the surface orientation at each point. They're derived from the depth map using the following steps:

1. Compute gradients in x and y directions using Sobel operators
2. Set a constant value for the z component
3. Filter out background pixels using a threshold
4. Normalize the vectors to unit length
5. Convert to RGB representation

```mermaid
flowchart LR
    A["Depth Map"] --> B["Compute X Gradient\n(Sobel)"]
    A --> C["Compute Y Gradient\n(Sobel)"]
    B --> D["X Component"]
    C --> E["Y Component"]
    F["Constant (a=2π)"] --> G["Z Component"]
    D --> H["Filter Background\n(depth_pt < bg_th)"]
    E --> H
    G --> H
    H --> I["Normalize Vectors"]
    I --> J["Normal Map\n(RGB Representation)"]
```

**Diagram: Normal Map Calculation Process**

Sources: [annotator/midas/__init__.py:32-40]()

## Depth-to-Image Generation

The depth-to-image application uses depth maps as conditioning signals for the ControlNet model.

```mermaid
flowchart TD
    A["Input Image"] --> B["MidasDetector"]
    B --> |"depth_image"| C["Resize to Match\nTarget Resolution"]
    C --> D["Normalize and Convert\nto Tensor"]
    D --> E["ControlNet"]
    F["Text Prompt"] --> G["Get Learned\nConditioning"]
    G --> E
    E --> H["Stable Diffusion"]
    H --> I["Generated Image"]
```

**Diagram: Depth-to-Image Generation Pipeline**

The process involves:
1. Extracting a depth map from the input image
2. Resizing the depth map to match the target resolution
3. Converting the depth map to a tensor and normalizing it
4. Using the depth map as conditioning input for ControlNet
5. Generating an image guided by both the text prompt and depth conditioning

Sources: [gradio_depth2image.py:26-67]()

## Normal-to-Image Generation

The normal-to-image application follows a similar process, but uses normal maps as conditioning signals.

```mermaid
flowchart TD
    A["Input Image"] --> B["MidasDetector"]
    B --> |"normal_image"| C["Resize to Match\nTarget Resolution"]
    C --> D["Normalize and Convert\nto Tensor"]
    D --> E["ControlNet"]
    F["Text Prompt"] --> G["Get Learned\nConditioning"]
    G --> E
    E --> H["Stable Diffusion"]
    H --> I["Generated Image"]
```

**Diagram: Normal-to-Image Generation Pipeline**

The process is similar to depth-to-image, but with an important difference in how the conditioning signal is extracted - the normal map is used instead of the depth map.

Sources: [gradio_normal2image.py:26-67]()

## Gradio Web Interfaces

ControlNet provides Gradio web interfaces for both depth-to-image and normal-to-image generation.

### Depth-to-Image Interface

```mermaid
flowchart TD
    subgraph "User Interface Components"
        A["input_image\n(Upload)"] 
        B["prompt\n(Text Input)"]
        C["Advanced Options\n(Accordion)"]
        D["Run Button"]
        E["result_gallery\n(Output Display)"]
    end
    
    subgraph "Advanced Options"
        F["num_samples"]
        G["image_resolution"]
        H["strength"]
        I["guess_mode"]
        J["detect_resolution"]
        K["ddim_steps"]
        L["scale"]
        M["seed"]
        N["eta"]
        O["a_prompt"]
        P["n_prompt"]
    end
    
    D --> |"process()"| Q["MidasDetector"]
    Q --> |"depth_map"| E
    Q --> |"generated_images"| E
```

**Diagram: Depth-to-Image Gradio Interface Structure**

The interface includes parameters such as:
- Image and depth map resolution controls
- Control strength adjustment
- Sampling parameters (steps, guidance scale, seed)
- Prompt enhancement options

Sources: [gradio_depth2image.py:70-98]()

### Normal-to-Image Interface

The normal-to-image interface is similar to the depth-to-image interface but includes an additional parameter:

- `bg_threshold`: Controls the threshold for filtering background pixels when generating normal maps

```mermaid
flowchart TD
    subgraph "Normal-to-Image Interface"
        A["Standard Parameters"] --> B["process()"]
        C["bg_threshold"] --> B
        B --> D["Results"]
    end
```

**Diagram: Normal-to-Image Additional Parameter**

Sources: [gradio_normal2image.py:70-98]()

## Key Parameters and Their Effects

| Parameter | Description | Effect on Generation |
|-----------|-------------|---------------------|
| `detect_resolution` | Resolution for depth/normal detection | Higher values capture more detail but require more memory |
| `control_strength` | Influence of the depth/normal map | Higher values make the output adhere more closely to the spatial structure of input |
| `guess_mode` | Alternative conditioning method | Uses a decreasing strength pattern across diffusion steps |
| `bg_threshold` | Background filtering threshold (normals only) | Controls which areas are treated as background in normal map |

Sources: [gradio_depth2image.py:79-91](), [gradio_normal2image.py:79-92]()

## Implementation Details

### Model Loading

Both depth and normal map applications load specific ControlNet models:
- Depth-to-image: `control_sd15_depth.pth`
- Normal-to-image: `control_sd15_normal.pth`

These models have been trained to interpret depth and normal map signals respectively.

Sources: [gradio_depth2image.py:20-21](), [gradio_normal2image.py:20-21]()

### Memory Optimization

Both applications include memory optimization controls through the `config.save_memory` flag, which triggers the `model.low_vram_shift()` method to reduce VRAM usage during different stages of the pipeline.

Sources: [gradio_depth2image.py:44-61](), [gradio_normal2image.py:44-61]()

## Use Cases

Depth and normal maps are particularly useful for:

1. Preserving spatial arrangement when generating new content
2. Transferring 3D structure between images
3. Maintaining consistent lighting and shading in generated images
4. Converting simple 3D models or scenes into photorealistic images

The normal map conditioning tends to preserve more fine detail about surface characteristics, while depth maps are better for maintaining overall spatial relationships.

---

# Page: Segmentation

# Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [annotator/uniformer/__init__.py](annotator/uniformer/__init__.py)
- [gradio_seg2image.py](gradio_seg2image.py)

</details>



This page documents the segmentation module within ControlNet, which provides semantic segmentation capabilities as one of the available conditioning methods. Segmentation maps divide an image into regions based on semantic meanings (such as sky, person, building, etc.) and serve as a powerful control signal for guided image generation.

For information about other conditioning methods such as edge detection or pose estimation, see [Annotators](#3).

## Overview

The segmentation module in ControlNet uses the UniFormer architecture to generate semantic segmentation maps from input images. These maps are then used as conditioning signals for the Stable Diffusion model to generate new images that respect the semantic layout of the original image.

```mermaid
flowchart LR
    subgraph "Segmentation Pipeline"
        A["Input Image"] --> B["UniformerDetector"]
        B --> C["Segmentation Map"]
        C --> D["ControlNet Model"]
        E["Text Prompt"] --> D
        D --> F["Generated Image"]
    end
```

Sources: [annotator/uniformer/__init__.py:15-27](), [gradio_seg2image.py:26-66]()

## Uniformer Segmentation Module

The segmentation module is implemented by the `UniformerDetector` class, which wraps the UniFormer segmentation model from the Sense-X project.

```mermaid
classDiagram
    class UniformerDetector {
        +__init__()
        +__call__(img)
        -model
    }
    
    note for UniformerDetector "Uses upernet_global_small.pth\nReturns segmentation map with ADE palette"
```

The `UniformerDetector` loads a pre-trained model called "upernet_global_small.pth" from a remote source if it's not available locally. The model is initialized using a configuration file and the checkpoint, and is moved to the CUDA device for GPU acceleration.

When the detector is called with an input image, it:
1. Runs inference on the image using the loaded segmentation model
2. Renders the segmentation result using the ADE color palette with full opacity
3. Returns the colored segmentation map

Sources: [annotator/uniformer/__init__.py:15-27]()

## Integration with ControlNet

The segmentation map serves as a control signal for the ControlNet model, guiding the generation process to respect the semantic layout of the original image.

```mermaid
flowchart TD
    subgraph "Segmentation Control Flow"
        A["Input Image"] --> B["HWC3 Conversion"]
        B --> C["UniformerDetector"]
        C --> D["Resize to Target Resolution"]
        D --> E["Normalize to 0-1 Range"]
        E --> F["Stack for Batch Processing"]
        F --> G["Format for ControlNet Input"]
        H["Text Prompt"] --> I["Generate Conditioning"]
        G --> J["ControlNet Model"]
        I --> J
        J --> K["DDIM Sampler"]
        K --> L["Decode Generated Image"]
    end
```

The processing pipeline for segmentation-based control in ControlNet involves:

1. Pre-processing the input image (converting format, applying the segmentation model)
2. Preparing the segmentation map for use as a control signal (resizing, normalizing)
3. Combining the control signal with text prompts to guide the diffusion process
4. Generating the output image through the diffusion model

Sources: [gradio_seg2image.py:26-66]()

## Gradio Interface

ControlNet provides a dedicated Gradio interface for segmentation-based image generation in `gradio_seg2image.py`.

```mermaid
graph TD
    subgraph "Gradio Interface Components"
        A["Input Image Upload"] --> P["Process Button"]
        B["Prompt Textbox"] --> P
        C["Advanced Options"] --> P
        P --> O["Result Gallery"]
        
        subgraph "Advanced Options"
            D["Images Count"]
            E["Image Resolution"]
            F["Control Strength"]
            G["Guess Mode"]
            H["Segmentation Resolution"]
            I["Steps"]
            J["Guidance Scale"]
            K["Seed"]
            L["eta (DDIM)"]
            M["Added Prompt"]
            N["Negative Prompt"]
        end
    end
```

The interface provides various parameters to control the generation process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Images | Number of images to generate | 1 |
| Image Resolution | Output image resolution | 512 |
| Control Strength | Influence of segmentation map | 1.0 |
| Guess Mode | Alternative control mode | False |
| Segmentation Resolution | Resolution for segmentation processing | 512 |
| Steps | Number of denoising steps | 20 |
| Guidance Scale | Text prompt influence | 9.0 |
| Seed | Random seed for reproducibility | Random |
| eta | Parameter for DDIM sampler | 0.0 |

The "Segmentation Resolution" parameter is particularly important as it determines the resolution at which the segmentation model processes the input image, which affects the level of detail in the semantic map.

Sources: [gradio_seg2image.py:69-97]()

## Technical Implementation

The segmentation processing is implemented in the `process` function in `gradio_seg2image.py`, which:

1. Converts the input image to the correct format
2. Applies the `UniformerDetector` to generate a segmentation map
3. Resizes the segmentation map to match the target image resolution
4. Prepares the control tensor for the ControlNet model
5. Configures the guidance parameters based on user settings
6. Runs the diffusion sampling process to generate the output image(s)

The `UniformerDetector` itself uses the MMSegmentation framework for semantic segmentation, with the following components:
- `init_segmentor`: Initializes the segmentation model
- `inference_segmentor`: Performs inference on input images
- `show_result_pyplot`: Visualizes the segmentation result with the ADE color palette

Sources: [gradio_seg2image.py:26-66](), [annotator/uniformer/__init__.py:7-8](), [annotator/uniformer/__init__.py:24-27]()

## Model Details

The segmentation model used in ControlNet is a pre-trained UniFormer model with the following characteristics:

- Model name: upernet_global_small
- Checkpoint file: upernet_global_small.pth
- Source: Hugging Face repository (lllyasviel/ControlNet)
- Color palette: ADE dataset palette
- Architecture: UPerNet with UniFormer backbone

The model provides pixel-wise semantic segmentation, classifying each pixel in the input image into one of the semantic categories from the ADE dataset (which includes common objects and scene elements).

Sources: [annotator/uniformer/__init__.py:12-22]()

## Conclusion

The segmentation module in ControlNet provides a powerful way to control image generation based on semantic layouts. By leveraging the UniFormer segmentation model, ControlNet can generate images that respect the semantic structure of an input image while adhering to the style and content described in the text prompt.

This capability is particularly useful for scenarios where maintaining the spatial arrangement of semantic elements is important, such as scene composition, layout transfer, or style transfer while preserving content structure.

---

# Page: Gradio Applications

# Gradio Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gradio_hed2image.py](gradio_hed2image.py)

</details>



This document describes the Gradio web interfaces provided in the ControlNet repository. These applications allow users to interact with ControlNet models through browser-based UIs, each specialized for a different type of conditioning input. For information about the underlying ControlNet architecture, see [Architecture](#2), and for details about the conditioning preprocessors (annotators), see [Annotators](#3).

## Overview

ControlNet provides a series of Gradio applications that allow users to generate images using different types of conditioning. Each application follows a similar structure but is specialized for a specific type of control signal (edge maps, depth maps, pose, etc.).

```mermaid
flowchart TD
    subgraph "ControlNet Gradio Applications"
        direction LR
        
        subgraph "Edge-based"
            Canny["gradio_canny2image.py"]
            HED["gradio_hed2image.py"]
            MLSD["gradio_hough2image.py"]
        end
        
        subgraph "Depth-based"
            Depth["gradio_depth2image.py"]
            Normal["gradio_normal2image.py"]
        end
        
        subgraph "Pose-based"
            Pose["gradio_pose2image.py"]
        end
        
        subgraph "Scribble-based"
            Scribble["gradio_scribble2image.py"]
            Interactive["gradio_scribble2image_interactive.py"]
            FakeScribble["gradio_fake_scribble2image.py"]
        end
        
        subgraph "Segmentation-based"
            Seg["gradio_seg2image.py"]
        end
    end
    
    User["User"] --> "ControlNet Gradio Applications"
    "ControlNet Gradio Applications" --> Results["Generated Images"]
```

Sources: [README.md:68-181]()

## Common Application Structure

All Gradio applications in ControlNet follow a similar pattern in terms of code structure and functionality.

```mermaid
flowchart TD
    subgraph "Gradio Application Structure"
        Import["Import modules"]
        InitAnnotator["Initialize annotator"]
        LoadModel["Load ControlNet model"]
        ProcessFunction["Define process function"]
        SetupUI["Set up Gradio UI"]
        LaunchServer["Launch Gradio server"]
    end
    
    Import --> InitAnnotator
    InitAnnotator --> LoadModel
    LoadModel --> ProcessFunction
    ProcessFunction --> SetupUI
    SetupUI --> LaunchServer
    
    subgraph "Process Function Workflow"
        Input["Process input image"]
        Detect["Apply annotator"]
        PrepareControl["Prepare control tensor"]
        Conditioning["Set up conditioning"]
        Sample["Sample with DDIM"]
        Decode["Decode samples"]
        Return["Return results"]
    end
    
    Input --> Detect
    Detect --> PrepareControl
    PrepareControl --> Conditioning
    Conditioning --> Sample
    Sample --> Decode
    Decode --> Return
```

Sources: [gradio_hed2image.py:1-98]()

### Key Components

1. **Annotators**: Each application uses a specific annotator to preprocess the input image and extract the control signal (edges, depth, pose, etc.)

2. **Model Loading**: Each application loads a specialized ControlNet model trained for a specific conditioning type

3. **Processing Function**: The core function that:
   - Takes user inputs (image, prompt, parameters)
   - Applies the annotator
   - Runs the diffusion process
   - Returns the results

4. **Gradio UI**: A user interface with inputs for:
   - Image upload/creation
   - Text prompt
   - Various parameters (steps, guidance scale, etc.)
   - Display of results

### Example Process Function (HED-based Application)

The processing function is the core of each Gradio application, handling the transformation from input to output:

```
process(input_image, prompt, a_prompt, n_prompt, num_samples, image_resolution, detect_resolution, ddim_steps, guess_mode, strength, scale, seed, eta)
```

This function:
1. Preprocesses the input image
2. Applies the specific annotator (HED in this example)
3. Prepares control tensors
4. Sets up conditioning
5. Runs the sampling process
6. Decodes the results
7. Returns the detected map and generated images

Sources: [gradio_hed2image.py:26-67]()

## Edge-based Applications

ControlNet provides three applications for edge-based conditioning:

### Canny Edge Application

- **File**: `gradio_canny2image.py`
- **Annotator**: Canny edge detector
- **Model**: `control_sd15_canny.pth`
- **Features**: Allows adjustment of Canny edge thresholds

### HED Boundary Application

- **File**: `gradio_hed2image.py`
- **Annotator**: HED boundary detector
- **Model**: `control_sd15_hed.pth`
- **Features**: Preserves more details from input images, suitable for recoloring and stylizing

### M-LSD Line Application

- **File**: `gradio_hough2image.py`
- **Annotator**: M-LSD straight line detector
- **Model**: `control_sd15_mlsd.pth`
- **Features**: Specialized for architectural and structural lines, allows adjustment of M-LSD thresholds

```mermaid
flowchart LR
    subgraph "Edge Detection Process"
        InputImage["Input Image"]
        
        subgraph "Annotators"
            CannyDetector["CannyDetector"]
            HEDdetector["HEDdetector"]
            MLSDdetector["MLSDdetector"]
        end
        
        EdgeMap["Edge/Line Map"]
        ControlNetModel["ControlNet Model"]
        StableDiffusion["Stable Diffusion"]
        GeneratedImage["Generated Image"]
        
        InputImage --> CannyDetector & HEDdetector & MLSDdetector
        CannyDetector & HEDdetector & MLSDdetector --> EdgeMap
        EdgeMap --> ControlNetModel
        ControlNetModel --> StableDiffusion
        StableDiffusion --> GeneratedImage
    end
```

Sources: [README.md:72-114](), [gradio_hed2image.py:1-98]()

## Depth-based Applications

ControlNet provides two applications for depth-based conditioning:

### Depth Map Application

- **File**: `gradio_depth2image.py`
- **Annotator**: MiDaS depth estimator
- **Model**: `control_sd15_depth.pth`
- **Features**: Preserves geometric structure from the input image

### Normal Map Application

- **File**: `gradio_normal2image.py`
- **Annotator**: MiDaS depth estimator with normal map conversion
- **Model**: `control_sd15_normal.pth`
- **Features**: Better at preserving fine geometric details compared to depth maps

```mermaid
flowchart LR
    subgraph "Depth-based Process"
        InputImage["Input Image"]
        
        subgraph "Annotators"
            MidasDepth["MidasDetector"]
            MidasDepth --> NormalConversion["Normal Map Conversion"]
        end
        
        DepthMap["Depth Map"]
        NormalMap["Normal Map"]
        
        ControlNetDepth["ControlNet Depth Model"]
        ControlNetNormal["ControlNet Normal Model"]
        
        StableDiffusion["Stable Diffusion"]
        GeneratedImage["Generated Image"]
        
        InputImage --> MidasDepth
        MidasDepth --> DepthMap
        NormalConversion --> NormalMap
        
        DepthMap --> ControlNetDepth
        NormalMap --> ControlNetNormal
        
        ControlNetDepth & ControlNetNormal --> StableDiffusion
        StableDiffusion --> GeneratedImage
    end
```

Sources: [README.md:183-216]()

## Pose-based Application

ControlNet provides an application for pose-based conditioning:

- **File**: `gradio_pose2image.py`
- **Annotator**: OpenPose human pose detector
- **Model**: `control_sd15_openpose.pth`
- **Features**: Controls image generation based on human pose skeleton

```mermaid
flowchart LR
    subgraph "Pose Detection Process"
        InputImage["Input Image"]
        OpenPoseDetector["OpenPoseDetector"]
        PoseSkeleton["Pose Skeleton"]
        ControlNetPose["ControlNet Pose Model"]
        StableDiffusion["Stable Diffusion"]
        GeneratedImage["Generated Image"]
        
        InputImage --> OpenPoseDetector
        OpenPoseDetector --> PoseSkeleton
        PoseSkeleton --> ControlNetPose
        ControlNetPose --> StableDiffusion
        StableDiffusion --> GeneratedImage
    end
```

Sources: [README.md:155-168]()

## Scribble-based Applications

ControlNet provides three applications for scribble-based conditioning:

### Standard Scribble Application

- **File**: `gradio_scribble2image.py`
- **Model**: `control_sd15_scribble.pth`
- **Features**: Allows uploading scribble images drawn externally

### Interactive Scribble Application

- **File**: `gradio_scribble2image_interactive.py`
- **Model**: `control_sd15_scribble.pth`
- **Features**: Provides an interactive canvas for drawing scribbles directly in the UI

### Fake Scribble Application

- **File**: `gradio_fake_scribble2image.py`
- **Annotator**: Automatic scribble generator
- **Model**: `control_sd15_scribble.pth`
- **Features**: Automatically generates scribbles from input images

```mermaid
flowchart LR
    subgraph "Scribble-based Process"
        StandardScribble["User-Created Scribble"]
        InteractiveCanvas["Interactive Canvas"]
        InputImage["Input Image"]
        FakeScribbleGenerator["Fake Scribble Generator"]
        
        ScribbleMap["Scribble Map"]
        ControlNetScribble["ControlNet Scribble Model"]
        StableDiffusion["Stable Diffusion"]
        GeneratedImage["Generated Image"]
        
        StandardScribble --> ScribbleMap
        InteractiveCanvas --> ScribbleMap
        
        InputImage --> FakeScribbleGenerator
        FakeScribbleGenerator --> ScribbleMap
        
        ScribbleMap --> ControlNetScribble
        ControlNetScribble --> StableDiffusion
        StableDiffusion --> GeneratedImage
    end
```

Sources: [README.md:115-154]()

## Segmentation-based Application

ControlNet provides an application for segmentation-based conditioning:

- **File**: `gradio_seg2image.py`
- **Annotator**: Uniformer semantic segmentation
- **Model**: `control_sd15_seg.pth`
- **Features**: Controls image generation based on semantic regions

```mermaid
flowchart LR
    subgraph "Segmentation Process"
        InputImage["Input Image"]
        UniformerSegmentation["UniformerSegmentation"]
        SegmentationMap["Segmentation Map"]
        ControlNetSeg["ControlNet Segmentation Model"]
        StableDiffusion["Stable Diffusion"]
        GeneratedImage["Generated Image"]
        
        InputImage --> UniformerSegmentation
        UniformerSegmentation --> SegmentationMap
        SegmentationMap --> ControlNetSeg
        ControlNetSeg --> StableDiffusion
        StableDiffusion --> GeneratedImage
    end
```

Sources: [README.md:169-182]()

## Running the Applications

All Gradio applications can be run directly from the command line:

```
python gradio_<type>2image.py
```

Where `<type>` is the specific control type (canny, hed, hough/mlsd, pose, scribble, depth, normal, seg).

This will start a Gradio server that can be accessed through a web browser.

### Common UI Components

Each application provides a similar user interface with these components:

| Component | Description |
|-----------|-------------|
| Input Image | Area to upload or display the input image |
| Prompt | Text field for the generation prompt |
| Run Button | Button to start the generation process |
| Advanced Options | Accordion with additional parameters |
| Output Gallery | Display area for generated images |

Advanced options typically include:

| Parameter | Description |
|-----------|-------------|
| Images | Number of images to generate |
| Image Resolution | Resolution of output images |
| Control Strength | Strength of the conditioning |
| Guess Mode | Enable/disable the "guess mode" feature |
| Detector Resolution | Resolution for the annotator |
| Steps | Number of diffusion steps |
| Guidance Scale | Scale for classifier-free guidance |
| Seed | Random seed for generation |
| eta | Parameter for DDIM sampler |
| Added Prompt | Additional positive prompt text |
| Negative Prompt | Negative prompt text |

Sources: [gradio_hed2image.py:70-97]()

## Advanced Features

### Guess Mode / Non-Prompt Mode

ControlNet provides a "guess mode" feature (also called non-prompt mode) that attempts to recognize and interpret the content of the input control map even without explicit prompts.

When enabled:
- The ControlNet encoder tries to recognize what's in the control signal
- Works even with minimal or no prompt text
- Requires more sampling steps (recommended: 50)
- Lower guidance scale recommended (3-5)

This feature is available in all Gradio applications through the "Guess Mode" checkbox in the advanced options.

Sources: [README.md:225-281]()

### Control Strength Adjustment

All applications provide a "Control Strength" slider that adjusts how strongly the condition influences the generation process:

- Higher values (>1.0) increase the influence of the condition
- Lower values (<1.0) decrease the influence
- In guess mode, strength affects the decay pattern of the control influence

Sources: [gradio_hed2image.py:54-54](), [gradio_hed2image.py:82-82]()

### Parameter Tuning

Each application offers various parameters that can be adjusted to fine-tune the generation process:

- Resolution settings for both input processing and output generation
- Sampling parameters (steps, guidance scale, eta)
- Prompt enhancement with added positive and negative prompts
- Annotator-specific parameters (thresholds, detection settings)

Sources: [gradio_hed2image.py:79-91]()

## Code Architecture

The Gradio applications share a common code architecture that connects the user interface to the ControlNet and Stable Diffusion backends:

```mermaid
flowchart TD
    subgraph "Gradio Application Code Architecture"
        direction TB
        
        UI["gr.Blocks()"]
        ProcessFunc["process() function"]
        Annotator["Annotator Class Instance"]
        ControlNetModel["ControlNet Model"]
        DDIMSampler["DDIMSampler"]
        
        UI --> |"click(process, inputs, outputs)"| ProcessFunc
        ProcessFunc --> |"apply_annotator()"| Annotator
        ProcessFunc --> |"model.get_learned_conditioning()"| ControlNetModel
        ProcessFunc --> |"ddim_sampler.sample()"| DDIMSampler
        DDIMSampler --> |"samples"| ProcessFunc
        ProcessFunc --> |"model.decode_first_stage()"| ControlNetModel
        ProcessFunc --> |"Return results"| UI
    end
```

Sources: [gradio_hed2image.py:1-98]()

This architecture ensures a consistent user experience across all the different conditioning types while allowing each application to use its specialized annotator and model.

---

# Page: Edge-based Applications

# Edge-based Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_canny2image.py](gradio_canny2image.py)
- [gradio_hed2image.py](gradio_hed2image.py)
- [gradio_hough2image.py](gradio_hough2image.py)

</details>



## Purpose and Overview

This document describes the edge-based Gradio applications in ControlNet that allow users to control image generation through different types of edge detection techniques. ControlNet includes three edge-based applications:

1. Canny Edge Detection
2. Holistically-nested Edge Detection (HED)
3. M-LSD (Mobile Line Segment Detection)

These applications enable precise control over image generation by using edge maps as conditioning inputs to guide the Stable Diffusion model. Each application follows the same general workflow but uses different edge detection algorithms, providing various aesthetic effects and levels of control.

Sources: [gradio_canny2image.py](), [gradio_hed2image.py](), [gradio_hough2image.py]()

## Common Architecture and Workflow

All edge-based applications share a similar architecture and workflow:

```mermaid
flowchart TD
    subgraph "User Interface"
        InputImage["Input Image"]
        Prompt["Text Prompt"]
        Parameters["Control Parameters"]
        RunButton["Run Button"]
        ResultGallery["Result Gallery"]
    end
    
    subgraph "Edge Detection"
        CannyDetector["CannyDetector"]
        HEDdetector["HEDdetector"]
        MLSDdetector["MLSDdetector"]
    end
    
    subgraph "ControlNet Pipeline"
        PrepareControl["Prepare Control Signal"]
        SD["Stable Diffusion Model"]
        ControlNet["ControlNet Conditioning"]
        Sampling["DDIM Sampling"]
        Decoding["Decode Samples"]
    end
    
    InputImage --> |"HWC3 & resize"| EdgeDetection
    
    EdgeDetection --> |"detected_map"| PrepareControl
    EdgeDetection -.-> CannyDetector
    EdgeDetection -.-> HEDdetector
    EdgeDetection -.-> MLSDdetector
    
    PrepareControl --> ControlNet
    Prompt --> |"conditioning"| SD
    ControlNet --> |"control conditioning"| SD
    Parameters --> ControlNet
    
    SD --> Sampling
    Sampling --> Decoding
    Decoding --> |"x_samples"| ResultGallery
    
    RunButton --> |"trigger process()"| EdgeDetection
```

**Title: General Edge-based Application Architecture**

Sources: [gradio_canny2image.py:26-65](), [gradio_hed2image.py:26-67](), [gradio_hough2image.py:26-67]()

The typical processing flow includes:

1. User provides an input image and a text prompt
2. Edge detection algorithm processes the input image to create an edge map
3. Edge map is converted to a control signal for ControlNet
4. ControlNet conditions the Stable Diffusion model with both the edge map and text prompt
5. Stable Diffusion generates images guided by these conditions
6. Results are displayed as a gallery including the detected edge map and generated images

## Canny Edge Detection Application

The Canny edge detection application uses the Canny algorithm to extract edges from input images. This algorithm is known for its good edge detection with configurable sensitivity through threshold parameters.

```mermaid
flowchart LR
    subgraph "Canny2Image Application"
        InputImage["Input Image"] --> CannyDetector["apply_canny()"]
        CannyDetector --> EdgeMap["Canny Edge Map"]
        
        EdgeMap --> ControlNet["ControlNet Model\ncontrol_sd15_canny.pth"]
        TextPrompt["Text Prompt"] --> ControlNet
        
        LowThreshold["low_threshold\n(default: 100)"] --> CannyDetector
        HighThreshold["high_threshold\n(default: 200)"] --> CannyDetector
        
        ControlNet --> GeneratedImages["Generated Images"]
    end
```

**Title: Canny Edge Detection Application Process Flow**

Sources: [gradio_canny2image.py:18-23](), [gradio_canny2image.py:26-65]()

### Implementation Details

The Canny application:
- Uses `CannyDetector` from the annotator module
- Loads the specific `control_sd15_canny.pth` model weights
- Takes low and high threshold parameters to fine-tune edge detection sensitivity
- Provides the same advanced options as other ControlNet applications (guidance scale, steps, etc.)

Key components:
- Initialization: [gradio_canny2image.py:18-23]()
- Processing function: [gradio_canny2image.py:26-65]()
- Gradio interface: [gradio_canny2image.py:68-97]()

### UI Components

The Canny application interface includes:
- Image upload area
- Text prompt input
- Run button
- Advanced options including:
  - Number of output images (1-12)
  - Image resolution (256-768)
  - Control strength (0.0-2.0)
  - Guess mode toggle
  - **Canny-specific parameters**:
    - Low threshold (1-255, default 100)
    - High threshold (1-255, default 200)
  - Standard sampling parameters (steps, guidance scale, seed, etc.)
  - Positive and negative prompt additions

Sources: [gradio_canny2image.py:68-94]()

## HED Edge Detection Application

The HED (Holistically-nested Edge Detection) application uses a deep learning-based approach to edge detection that often produces softer, more natural edge maps compared to Canny.

```mermaid
flowchart LR
    subgraph "HED2Image Application"
        InputImage["Input Image"] --> HEDDetector["apply_hed()"]
        HEDDetector --> EdgeMap["HED Edge Map"]
        
        EdgeMap --> ControlNet["ControlNet Model\ncontrol_sd15_hed.pth"]
        TextPrompt["Text Prompt"] --> ControlNet
        
        DetectResolution["detect_resolution\n(default: 512)"] --> HEDDetector
        
        ControlNet --> GeneratedImages["Generated Images"]
    end
```

**Title: HED Edge Detection Application Process Flow**

Sources: [gradio_hed2image.py:18-23](), [gradio_hed2image.py:26-67]()

### Implementation Details

The HED application:
- Uses `HEDdetector` from the annotator module
- Loads the specific `control_sd15_hed.pth` model weights
- Does not require threshold parameters (unlike Canny)
- Uses a deep neural network for edge detection

Key components:
- Initialization: [gradio_hed2image.py:18-23]()
- Processing function: [gradio_hed2image.py:26-67]()
- Gradio interface: [gradio_hed2image.py:70-95]()

### UI Components

The HED application interface includes:
- Image upload area
- Text prompt input
- Run button
- Advanced options including:
  - Number of output images (1-12)
  - Image resolution (256-768)
  - Control strength (0.0-2.0)
  - Guess mode toggle
  - **HED-specific parameter**:
    - HED Resolution (128-1024, default 512)
  - Standard sampling parameters (steps, guidance scale, seed, etc.)
  - Positive and negative prompt additions

Sources: [gradio_hed2image.py:70-95]()

## MLSD (Hough) Line Detection Application

The MLSD (Mobile Line Segment Detection) application specializes in detecting straight lines rather than all edges, making it particularly useful for architectural images, technical drawings, or any scenario where straight lines are important.

```mermaid
flowchart LR
    subgraph "Hough2Image Application"
        InputImage["Input Image"] --> MLSDDetector["apply_mlsd()"]
        MLSDDetector --> LineMap["MLSD Line Map"]
        
        LineMap --> |"After dilation"| ControlNet["ControlNet Model\ncontrol_sd15_mlsd.pth"]
        TextPrompt["Text Prompt"] --> ControlNet
        
        ValueThreshold["value_threshold\n(default: 0.1)"] --> MLSDDetector
        DistanceThreshold["distance_threshold\n(default: 0.1)"] --> MLSDDetector
        DetectResolution["detect_resolution\n(default: 512)"] --> MLSDDetector
        
        ControlNet --> GeneratedImages["Generated Images"]
    end
```

**Title: MLSD Line Detection Application Process Flow**

Sources: [gradio_hough2image.py:18-23](), [gradio_hough2image.py:26-67]()

### Implementation Details

The MLSD application:
- Uses `MLSDdetector` from the annotator module
- Loads the specific `control_sd15_mlsd.pth` model weights
- Takes value and distance threshold parameters to fine-tune line detection
- Includes a dilation step to enhance the detected lines

Key components:
- Initialization: [gradio_hough2image.py:18-23]()
- Processing function: [gradio_hough2image.py:26-67]()
- Gradio interface: [gradio_hough2image.py:70-97]()

### UI Components

The MLSD application interface includes:
- Image upload area
- Text prompt input
- Run button
- Advanced options including:
  - Number of output images (1-12)
  - Image resolution (256-768)
  - Control strength (0.0-2.0)
  - Guess mode toggle
  - **MLSD-specific parameters**:
    - Hough Resolution (128-1024, default 512)
    - Hough value threshold (0.01-2.0, default 0.1)
    - Hough distance threshold (0.01-20.0, default 0.1)
  - Standard sampling parameters (steps, guidance scale, seed, etc.)
  - Positive and negative prompt additions

Sources: [gradio_hough2image.py:70-97]()

## Common Processing Pipeline

The processing pipeline in all edge-based applications follows these common steps:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI"
    participant EdgeDetector as "Edge Detector (Canny/HED/MLSD)"
    participant ControlNet
    participant StableDiffusion as "Stable Diffusion"
    
    User->>GradioUI: Upload image & enter prompt
    User->>GradioUI: Configure parameters
    User->>GradioUI: Click "Run"
    
    GradioUI->>EdgeDetector: process() with input image
    EdgeDetector->>EdgeDetector: Apply edge detection
    EdgeDetector->>ControlNet: Create control signal
    
    ControlNet->>StableDiffusion: Provide conditioning
    GradioUI->>StableDiffusion: Send text prompt
    
    StableDiffusion->>StableDiffusion: DDIM sampling
    StableDiffusion->>StableDiffusion: Decode samples
    
    StableDiffusion->>GradioUI: Return generated images
    GradioUI->>User: Display edge map and results
```

**Title: Common Edge-based Application Processing Sequence**

Sources: [gradio_canny2image.py:26-65](), [gradio_hed2image.py:26-67](), [gradio_hough2image.py:26-67]()

## Parameters and Options

All edge-based applications share a set of common parameters, with some specialized parameters unique to each edge detection method:

| Parameter | Description | Default | Application |
|-----------|-------------|---------|------------|
| Image Resolution | Output image size | 512 | All |
| Control Strength | Influence of the edge map on generation | 1.0 | All |
| Guess Mode | Applies varying control strengths | False | All |
| Steps | Number of diffusion steps | 20 | All |
| Guidance Scale | Text prompt influence | 9.0 | All |
| Low Threshold | Minimum edge intensity | 100 | Canny only |
| High Threshold | Maximum edge intensity | 200 | Canny only |
| HED Resolution | Resolution for HED processing | 512 | HED only |
| Hough Resolution | Resolution for MLSD processing | 512 | MLSD only |
| Value Threshold | MLSD line detection threshold | 0.1 | MLSD only |
| Distance Threshold | MLSD line distance threshold | 0.1 | MLSD only |

Sources: [gradio_canny2image.py:77-93](), [gradio_hed2image.py:77-91](), [gradio_hough2image.py:77-93]()

## Memory Optimization

All edge-based applications support memory optimization through the `low_vram_shift` function, which:
- Shifts model weights between CPU and GPU to reduce VRAM usage
- Is enabled by the `save_memory` configuration option
- Is applied before and after the diffusion process

```python
if config.save_memory:
    model.low_vram_shift(is_diffusing=False)
# ... diffusion process ...
if config.save_memory:
    model.low_vram_shift(is_diffusing=True)
```

Sources: [gradio_canny2image.py:42-52](), [gradio_hed2image.py:44-52](), [gradio_hough2image.py:44-52]()

## When to Use Each Edge-based Application

- **Canny**: Best for precise, thin edges with controllable sensitivity. Good for technical illustrations, line art, or when you need explicit control over edge detection thresholds.

- **HED**: Produces softer, more natural-looking edges. Better for photographic inputs or when you want smoother, more aesthetically pleasing edge maps.

- **MLSD**: Specializes in straight lines, perfect for architectural images, interior design, urban scenes, or any image where straight line structures are important.

---

# Page: Depth-based Applications

# Depth-based Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_depth2image.py](gradio_depth2image.py)
- [gradio_normal2image.py](gradio_normal2image.py)

</details>



This document covers the technical implementation and usage of ControlNet's depth-based conditioning modules. These applications leverage depth information extracted from input images to guide the image generation process of Stable Diffusion. This page specifically covers the depth map and normal map control mechanisms. For information about edge-based controls, see [Edge-based Applications](#4.1), and for pose-based controls, see [Pose-based Applications](#4.3).

## 1. Overview of Depth-based Control

ControlNet's depth-based applications utilize depth information from input images to guide the generation process. The system provides two distinct depth-based control mechanisms:

1. **Depth Map Control**: Uses grayscale depth maps where pixel intensity represents distance
2. **Normal Map Control**: Uses RGB normal maps where color channels represent surface orientation

Both control mechanisms rely on the MiDaS depth estimation model to extract structural information from input images.

```mermaid
flowchart LR
    subgraph "Input Processing"
        Input["Input Image"] --> MiDaS["MidasDetector"]
        MiDaS --> |"Depth Map"| DepthMap["Depth Map Control"]
        MiDaS --> |"Normal Map"| NormalMap["Normal Map Control"]
    end
    
    subgraph "Applications"
        DepthMap --> depth2image["gradio_depth2image"]
        NormalMap --> normal2image["gradio_normal2image"]
    end
    
    subgraph "ControlNet Models"
        DepthMap -.-> |"Uses"| depth_model["control_sd15_depth.pth"]
        NormalMap -.-> |"Uses"| normal_model["control_sd15_normal.pth"]
    end

    depth2image --> Results["Generated Images"]
    normal2image --> Results
```

Sources: [gradio_depth2image.py:1-25]()(gradio_depth2image.py:1-25)(), [gradio_normal2image.py:1-25]()

## 2. MiDaS Depth Extraction

Both depth-based applications use the MiDaS detector for extracting depth information. MiDaS (Mixed Data Depth Estimation) is a neural network that estimates depth from a single RGB image.

```mermaid
flowchart TD
    InputImg["Input Image"] --> Resize["resize_image()"]
    Resize --> MiDaS["MidasDetector.apply_midas()"]
    
    MiDaS --> |"For depth2image"| DepthMap["Depth Map (detected_map)"]
    MiDaS --> |"For normal2image"| NormalMap["Normal Map (detected_map)"]
    
    DepthMap --> DepthResize["Resize to match input dimensions"]
    NormalMap --> NormalResize["Resize to match input dimensions"]
    
    DepthResize --> DepthTensor["Convert to Tensor"]
    NormalResize --> NormalTensor["Convert to Tensor"]
    
    subgraph "Implementation Details"
        DepthExtraction["depth_map, _ = apply_midas(...)"]
        NormalExtraction["_, normal_map = apply_midas(..., bg_th=bg_threshold)"]
    end
```

Sources: [gradio_depth2image.py:26-35]()(gradio_depth2image.py:26-35)(), [gradio_normal2image.py:26-35]()

## 3. Depth2Image Application

The Depth2Image application uses depth maps to control image generation. It extracts depth information from input images and uses it to guide the generation process while maintaining the spatial structure.

### 3.1 Implementation and Processing Pipeline

The core processing pipeline is implemented in the `process` function in [gradio_depth2image.py:26-67]():

1. Depth map extraction using MiDaS
2. Preprocessing and resizing the depth map
3. Converting the depth map to a PyTorch tensor
4. Setting up conditional and unconditional inputs for the sampler
5. Running DDIM sampling to generate the final images

```mermaid
flowchart TD
    subgraph "Depth2Image Processing Pipeline"
        Image["Input Image"] --> Preprocess["HWC3 & Resize"]
        Preprocess --> ExtractDepth["Extract Depth Map\nvia MiDaS"]
        ExtractDepth --> Resize["Resize to match target dimensions"]
        Resize --> ConvertTensor["Convert to Tensor\ncontrol = torch.from_numpy(detected_map)"]
        
        Prompt["Text Prompt"] --> LearnedCond["Get Learned Conditioning"]
        
        ConvertTensor --> PrepareCond["Prepare Conditioning\ncond = {'c_concat': [control], 'c_crossattn': [...]"]
        LearnedCond --> PrepareCond
        
        PrepareCond --> DDIMSample["DDIM Sampling\nddim_sampler.sample()"]
        DDIMSample --> Decode["Decode Latents\nmodel.decode_first_stage()"]
        Decode --> PostProcess["Postprocess Results"]
        PostProcess --> Results["Return Depth Map + Generated Images"]
    end
```

Sources: [gradio_depth2image.py:26-67]()

### 3.2 Gradio Interface Components

The Depth2Image application provides a Gradio web interface with the following components:

| Component | Type | Description |
|-----------|------|-------------|
| `input_image` | Image Upload | The source image for depth extraction |
| `prompt` | Text | The text prompt for image generation |
| `num_samples` | Slider | Number of images to generate (1-12) |
| `image_resolution` | Slider | Output image resolution (256-768) |
| `strength` | Slider | Control strength of the depth map (0.0-2.0) |
| `guess_mode` | Checkbox | Enables progressive strength scaling |
| `detect_resolution` | Slider | Resolution for depth estimation (128-1024) |
| `ddim_steps` | Slider | Number of steps in DDIM sampling (1-100) |
| `scale` | Slider | Guidance scale for the text prompt (0.1-30.0) |
| `seed` | Slider | Random seed for reproducibility |

Sources: [gradio_depth2image.py:70-95]()

## 4. Normal2Image Application

The Normal2Image application uses normal maps derived from depth information to control image generation. Normal maps encode surface orientation using RGB color channels, providing more detailed surface information than depth maps alone.

### 4.1 Implementation and Processing Pipeline

The Normal2Image process is similar to Depth2Image but extracts normal maps instead of depth maps:

```mermaid
flowchart TD
    subgraph "Normal2Image Processing"
        Image["Input Image"] --> Preprocess["HWC3 & Resize"]
        Preprocess --> ExtractNormal["Extract Normal Map\n_, detected_map = apply_midas(..., bg_th=bg_threshold)"]
        ExtractNormal --> Resize["Resize to match target dimensions"]
        Resize --> ColorChannelFlip["Flip color channels\ndetected_map[:, :, ::-1]"]
        ColorChannelFlip --> ConvertTensor["Convert to Tensor\ncontrol = torch.from_numpy(...)"]
        
        ConvertTensor --> ControlNetProcess["ControlNet Processing"]
        ControlNetProcess --> Results["Generated Images"]
    end
```

The main differences between Normal2Image and Depth2Image are:
1. Normal2Image extracts normal maps (surface orientation) rather than depth maps
2. Normal2Image includes a background threshold parameter (`bg_threshold`)
3. Normal2Image flips the color channels of the detected map before processing

Sources: [gradio_normal2image.py:26-67]()

### 4.2 Additional Parameters

Normal2Image includes all the parameters from Depth2Image plus one additional parameter:

| Parameter | Description |
|-----------|-------------|
| `bg_threshold` | Threshold for determining which areas of the image are considered background when generating the normal map (0.0-1.0, default: 0.4) |

This parameter affects how MiDaS processes the background regions when creating the normal map.

Sources: [gradio_normal2image.py:70-96]()

## 5. Control Mechanisms and Model Integration

Both depth-based applications use specialized ControlNet models trained specifically for their respective control signals:

1. Depth2Image: `control_sd15_depth.pth`
2. Normal2Image: `control_sd15_normal.pth`

These models integrate with Stable Diffusion through the ControlNet architecture, which provides the conditioning mechanism.

```mermaid
flowchart TD
    subgraph "ControlNet Integration"
        DepthMap["Depth/Normal Map"] --> ZeroConv["Zero Convolutions"]
        ZeroConv --> ControlFeatures["Control Features"]
        
        Prompt["Text Prompt"] --> TextEncoder["Text Encoder"]
        TextEncoder --> TextFeatures["Text Features"]
        
        ControlFeatures --> Conditioning["Conditioning Block"]
        TextFeatures --> Conditioning
        
        Conditioning --> UNet["U-Net Denoiser"]
        UNet --> Latents["Latent Representation"]
        Latents --> Decoder["Decoder"]
        Decoder --> Image["Generated Image"]
    end
```

The key strength of these depth-based applications is their ability to maintain the spatial structure and perspective of the input image while allowing creative freedom in generating entirely new content.

Sources: [gradio_depth2image.py:16-24](), [gradio_normal2image.py:16-24]()

## 6. Memory Optimization

Both depth-based applications include memory optimization features through the `config.save_memory` setting, which enables low VRAM usage modes:

```python
if config.save_memory:
    model.low_vram_shift(is_diffusing=False)
    # ... sampling process ...
    model.low_vram_shift(is_diffusing=True)
    # ... after sampling ...
    model.low_vram_shift(is_diffusing=False)
```

This optimization moves model components between CPU and GPU memory as needed during different phases of the generation process.

Sources: [gradio_depth2image.py:44-61](), [gradio_normal2image.py:44-61]()

## 7. Usage Considerations

When using depth-based applications, consider the following:

1. **Depth Maps** are particularly useful for:
   - Maintaining perspective and spatial relationships
   - Preserving the overall scene structure
   - Architectural and landscape transformations

2. **Normal Maps** excel at:
   - Preserving surface details and textures
   - Maintaining fine-grained object shapes
   - Transforming materials while keeping structure

3. **Detect Resolution** affects the quality of depth/normal estimation - higher values provide more detailed maps at the cost of increased processing time and memory usage.

4. **Control Strength** determines how strictly the generation adheres to the spatial information from the depth/normal map.

5. **Guess Mode** implements a progressive strength scaling that can improve results with ambiguous prompts by gradually decreasing influence across diffusion steps.

Sources: [gradio_depth2image.py:26-67](), [gradio_normal2image.py:26-67]()

---

# Page: Pose-based Applications

# Pose-based Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_pose2image.py](gradio_pose2image.py)

</details>



## Purpose and Scope

This document details the pose-based control application in ControlNet, which uses human pose estimation to guide image generation. The system leverages OpenPose detection to extract skeletal information from input images, then uses this structural data to control Stable Diffusion models. For information about other forms of conditional control in ControlNet, see [Edge-based Applications](#4.1), [Depth-based Applications](#4.2), or [Segmentation-based Applications](#4.5).

## OpenPose Detection in ControlNet

The pose-based application relies on OpenPose detection to extract human pose data from input images. This detection generates a standardized visual representation of human body keypoints and their connections.

```mermaid
flowchart LR
    subgraph "Pose Detection Pipeline"
        Input["Input Image"] --> OpenposeDetector["OpenposeDetector"]
        OpenposeDetector --> PoseMap["Pose Map"]
        PoseMap --> ControlNet["ControlNet"]
    end
    
    subgraph "Keypoint Types"
        Body["Body Keypoints"]
        Face["Face Keypoints"]
        Hand["Hand Keypoints"]
    end
    
    Body --> OpenposeDetector
    Face --> OpenposeDetector
    Hand --> OpenposeDetector
```

The OpenPose detector identifies three types of keypoints:
- Body keypoints (shoulders, elbows, hips, knees, etc.)
- Face keypoints (eyes, nose, ears, etc.)
- Hand keypoints (fingers, palm, etc.)

These keypoints are visualized as colored dots connected by lines, creating a skeletal representation that serves as the control signal.

Sources: [gradio_pose2image.py:13-18](), [gradio_pose2image.py:29-30]()

## Pose2Image Generation Architecture

The pose-based application follows a specific pipeline for generating images controlled by pose information.

```mermaid
flowchart TB
    Input["Input Image"] --> Resize["Resize Image"]
    Resize --> OpenposeDetector["OpenposeDetector.apply_openpose()"]
    OpenposeDetector --> PoseMap["Pose Map (detected_map)"]
    
    PoseMap --> Normalize["Normalize (0-1)"]
    Normalize --> Control["Control Signal"]
    
    Prompt["Text Prompt"] --> LearnedCond["get_learned_conditioning()"]
    LearnedCond --> CondCrossAttn["c_crossattn"]
    
    Control --> CondConcat["c_concat"]
    CondConcat --> ControlNetModel["ControlNet Model"]
    CondCrossAttn --> ControlNetModel
    
    ControlNetModel --> DDIMSampler["DDIM Sampler"]
    DDIMSampler --> Samples["Latent Samples"]
    Samples --> Decoder["decode_first_stage()"]
    Decoder --> Results["Generated Images"]
```

The process implementation in `gradio_pose2image.py` handles:
1. Image preprocessing (resizing and format conversion)
2. OpenPose detection to extract the pose map
3. Converting the pose map into a control signal for ControlNet
4. Generating images using the DDIM sampler
5. Decoding the generated samples into the final images

Sources: [gradio_pose2image.py:26-67]()

## Model Loading and Configuration

The pose-based application loads a specific ControlNet model trained for OpenPose control.

```mermaid
flowchart LR
    Config["./models/cldm_v15.yaml"] --> CreateModel["create_model()"]
    Weights["control_sd15_openpose.pth"] --> LoadStateDict["load_state_dict()"]
    CreateModel --> Model["ControlNet Model"]
    LoadStateDict --> Model
    Model --> DDIMSampler["DDIMSampler"]
```

The model initialization occurs at application startup, making the following key components available:
- The ControlNet model configured for pose control
- The OpenPose detector for extracting pose information
- The DDIM sampler for the diffusion process

Sources: [gradio_pose2image.py:18-23]()

## Gradio Web Interface

The pose-based application provides a user-friendly web interface built with Gradio, allowing users to upload images, set prompts, and configure generation parameters.

```mermaid
flowchart TB
    subgraph "Gradio Interface Structure"
        Title["Control Stable Diffusion with Human Pose"]
        
        subgraph "Input Column"
            InputImage["Input Image Upload"]
            Prompt["Text Prompt"]
            RunButton["Run Button"]
            
            subgraph "Advanced Options"
                NumSamples["Number of Images"]
                Resolution["Image Resolution"]
                ControlStrength["Control Strength"]
                GuessMode["Guess Mode"]
                DetectResolution["OpenPose Resolution"]
                Steps["DDIM Steps"]
                GuidanceScale["Guidance Scale"]
                Seed["Random Seed"]
                Eta["DDIM eta"]
                AddedPrompt["Added Prompt"]
                NegativePrompt["Negative Prompt"]
            end
        end
        
        subgraph "Output Column"
            ResultGallery["Output Image Gallery"]
        end
        
        RunButton --> ProcessFunction["process()"]
        InputImage --> ProcessFunction
        Prompt --> ProcessFunction
        AdvancedOptions --> ProcessFunction
        ProcessFunction --> ResultGallery
    end
```

The interface includes:
- Input section for uploading images and entering text prompts
- Advanced options accordion for fine-tuning generation parameters
- Output gallery displaying the pose map and generated images

Sources: [gradio_pose2image.py:70-95]()

## Key Parameters and Their Functions

The pose-based application offers several parameters to control the generation process:

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| Images | Number of images to generate | 1 | 1-12 |
| Image Resolution | Resolution of output images | 512 | 256-768 |
| Control Strength | Influence of pose control | 1.0 | 0.0-2.0 |
| Guess Mode | Alternative sampling strategy | False | Boolean |
| OpenPose Resolution | Resolution for pose detection | 512 | 128-1024 |
| Steps | DDIM sampling steps | 20 | 1-100 |
| Guidance Scale | Text prompt influence | 9.0 | 0.1-30.0 |
| Seed | Random seed (-1 for random) | Random | -1 to 2147483647 |
| eta | DDIM eta parameter | 0.0 | Float |
| Added Prompt | Text appended to user prompt | "best quality, extremely detailed" | Text |
| Negative Prompt | Text to avoid in generation | "longbody, lowres, bad anatomy..." | Text |

Sources: [gradio_pose2image.py:80-91]()

## Control Flow in the Process Function

The `process` function handles the entire image generation pipeline, from input processing to result rendering.

```mermaid
sequenceDiagram
    participant User
    participant Process as "process() function"
    participant OpenPose as "OpenposeDetector"
    participant ControlNet as "ControlNet Model"
    participant DDIM as "DDIM Sampler"
    
    User->>Process: Input image, prompt, parameters
    Process->>Process: Convert input to HWC3 format
    Process->>OpenPose: apply_openpose(resized_input)
    OpenPose->>Process: return pose map
    Process->>Process: Resize pose map to match input
    Process->>Process: Convert to torch tensor, normalize
    
    alt seed == -1
        Process->>Process: Generate random seed
    end
    
    alt config.save_memory
        Process->>ControlNet: low_vram_shift(is_diffusing=False)
    end
    
    Process->>ControlNet: Get conditioning from prompt
    Process->>ControlNet: Set control scales based on strength
    
    alt config.save_memory
        Process->>ControlNet: low_vram_shift(is_diffusing=True)
    end
    
    Process->>DDIM: sample(ddim_steps, cond, etc.)
    DDIM->>Process: Return samples
    
    alt config.save_memory
        Process->>ControlNet: low_vram_shift(is_diffusing=False)
    end
    
    Process->>ControlNet: decode_first_stage(samples)
    ControlNet->>Process: Return decoded images
    Process->>Process: Format images for display
    Process->>User: Return pose map and generated images
```

The process function manages several key operations:
1. Image format conversion and resizing
2. Pose detection via OpenPose
3. Memory optimization for low VRAM scenarios
4. Conditioning setup with prompt and control signal
5. Image generation via the DDIM sampler
6. Decoding and post-processing of generated images

Sources: [gradio_pose2image.py:26-67]()

## Memory Optimization

The pose-based application includes memory optimization features for systems with limited VRAM, controlled by the `config.save_memory` setting. When enabled, the application uses the `low_vram_shift` function to optimize memory usage at different stages of the generation process.

Sources: [gradio_pose2image.py:44-46](), [gradio_pose2image.py:51-52](), [gradio_pose2image.py:60-61]()

## Usage Examples

The pose-based ControlNet application is particularly useful for:

1. Character pose transfer - applying the pose from one image to a different character
2. Animation pre-visualization - generating reference images for specific poses
3. Fashion design - visualizing clothing designs on posed figures
4. Creative photography concepts - generating images with specific human postures
5. Film/video storyboarding - creating scenes with characters in particular poses

To use the application effectively:
1. Upload an image containing clearly visible human figures
2. Enter a descriptive prompt for the desired output
3. Adjust parameters like control strength to balance pose adherence with prompt influence
4. Use the "Guess Mode" for more creative interpretations of the pose structure

Sources: [gradio_pose2image.py:72-94]()

---

# Page: Scribble-based Applications

# Scribble-based Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_fake_scribble2image.py](gradio_fake_scribble2image.py)
- [gradio_scribble2image.py](gradio_scribble2image.py)
- [gradio_scribble2image_interactive.py](gradio_scribble2image_interactive.py)

</details>



## Purpose and Scope

This document details the Gradio applications in ControlNet that use scribble-based control signals for image generation. These applications allow users to guide the image generation process using simple hand-drawn (or automatically extracted) line drawings, providing intuitive control over the structure of generated images.

The repository provides three distinct scribble-based applications:
1. Basic scribble-to-image generation
2. Automatic ("fake") scribble generation from input images
3. Interactive scribble drawing interface

For other control mechanisms like edge detection or pose detection, see [Edge-based Applications](#4.1) and [Pose-based Applications](#4.3) respectively.

## Overview of Scribble-based Control

Scribble-based control allows users to influence image generation by providing simple line drawings that define the structural elements of the desired output. The ControlNet model trained on scribbles interprets these drawings as guidance for where to place objects and features in the generated image.

### Scribble Control Architecture

```mermaid
flowchart LR
    subgraph "Input"
        I1["Scribble Image"] 
        I2["Text Prompt"]
    end
    
    subgraph "Processing"
        P1["Binarize Scribble"]
        P2["Create Control Signal"]
        P3["Generate Conditioning"]
    end
    
    subgraph "ControlNet"
        C1["Zero Convolutions"]
        C2["Trainable Copy"]
        C3["Locked SD Copy"]
    end
    
    subgraph "Output"
        O1["Generated Image"]
    end
    
    I1 --> P1
    P1 --> P2
    P2 --> C1
    C1 --> C2
    C2 --> C3
    I2 --> C3
    C3 --> O1
```

Sources: [gradio_scribble2image.py:23-62]()

## Basic Scribble-to-Image Application

The basic scribble application (`gradio_scribble2image.py`) provides a straightforward interface for uploading scribble images and generating corresponding outputs based on text prompts.

### Application Flow

```mermaid
flowchart TD
    Upload["Upload Scribble"] --> Process["process()"]
    Prompt["Text Prompt"] --> Process
    Process --> Control["Generate Control Signal"]
    Control --> Model["ControlNet Model"]
    Parameters["Generation Parameters"] --> Model
    Model --> Samples["DDIM Sampling"]
    Samples --> Decode["Decode Image"]
    Decode --> Display["Display Results"]
```

Sources: [gradio_scribble2image.py:23-62](), [gradio_scribble2image.py:65-92]()

### Implementation Details

The application loads the ControlNet model with scribble control weights and creates a Gradio interface. Key technical details:

1. **Scribble Processing**: The application converts the input image to a binary mask where dark pixels (< 127) are considered part of the scribble:

```python
detected_map = np.zeros_like(img, dtype=np.uint8)
detected_map[np.min(img, axis=2) < 127] = 255
```

2. **Control Signal Generation**: The binary mask is converted to a control signal tensor:

```python
control = torch.from_numpy(detected_map.copy()).float().cuda() / 255.0
control = torch.stack([control for _ in range(num_samples)], dim=0)
control = einops.rearrange(control, 'b h w c -> b c h w').clone()
```

3. **Interface**: The Gradio interface provides controls for:
   - Image upload
   - Text prompt entry
   - Advanced parameters (number of samples, resolution, control strength, etc.)

Sources: [gradio_scribble2image.py:23-62](), [gradio_scribble2image.py:65-92]()

## Fake Scribble Application

The fake scribble application (`gradio_fake_scribble2image.py`) automatically generates scribble-like edge maps from regular photographs using HED edge detection, allowing users to use ControlNet's scribble capabilities without having to draw.

### Processing Pipeline

```mermaid
flowchart TD
    Upload["Upload Image"] --> HED["HEDdetector"]
    HED --> NMS["Non-Maximum Suppression"]
    NMS --> Blur["Gaussian Blur"]
    Blur --> Threshold["Thresholding"]
    Threshold --> Control["Control Signal"]
    Control --> Model["ControlNet Model"]
    Prompt["Text Prompt"] --> Model
    Parameters["Generation Parameters"] --> Model
    Model --> Output["Generated Image"]
```

Sources: [gradio_fake_scribble2image.py:26-71]()

### Key Components

1. **HED Edge Detection**: The application uses a pre-trained HED (Holistically-Nested Edge Detection) model to extract edge maps from input images.

2. **Edge Processing**: Several processing steps enhance the extracted edges:
   - Resizing to match the desired resolution
   - Non-maximum suppression to thin edges
   - Gaussian blur to smooth edges
   - Thresholding to create binary scribble-like maps:
   ```python
   detected_map = nms(detected_map, 127, 3.0)
   detected_map = cv2.GaussianBlur(detected_map, (0, 0), 3.0)
   detected_map[detected_map > 4] = 255
   detected_map[detected_map < 255] = 0
   ```

3. **Interface**: Similar to the basic scribble application but with an additional parameter for HED resolution control.

Sources: [gradio_fake_scribble2image.py:26-71](), [gradio_fake_scribble2image.py:74-102]()

## Interactive Scribble Application

The interactive scribble application (`gradio_scribble2image_interactive.py`) provides a canvas where users can draw scribbles directly in the browser before generating images.

### Application Components

```mermaid
flowchart TD
    Create["create_canvas()"] --> Canvas["Canvas Setup"]
    Canvas --> Draw["User Drawing"]
    Draw --> Process["process()"]
    Process --> PrepareMask["Prepare Binary Mask"]
    PrepareMask --> Control["Create Control Signal"]
    Control --> Model["ControlNet Model"]
    Prompt["Text Prompt"] --> Model
    Parameters["Advanced Parameters"] --> Model
    Model --> Sample["DDIM Sampling"]
    Sample --> Decode["Decode Results"]
    Decode --> Display["Display Output"]
```

Sources: [gradio_scribble2image_interactive.py:23-62](), [gradio_scribble2image_interactive.py:65-102]()

### Unique Features

1. **Canvas Creation**: The application allows users to specify canvas dimensions and create a blank drawing canvas:
   ```python
   def create_canvas(w, h):
       return np.zeros(shape=(h, w, 3), dtype=np.uint8) + 255
   ```

2. **Interactive Drawing**: Users can draw directly in the browser using Gradio's sketch tool.

3. **Scribble Processing**: Unlike the basic application, the interactive version inverts the binary mask logic to treat white pixels as the scribble:
   ```python
   detected_map = np.zeros_like(img, dtype=np.uint8)
   detected_map[np.min(img, axis=2) > 127] = 255
   ```

4. **Canvas Size Control**: Users can set the canvas width and height before drawing.

Sources: [gradio_scribble2image_interactive.py:65-67](), [gradio_scribble2image_interactive.py:69-99]()

## Common Parameters and Features

All three scribble-based applications share common parameters that control the image generation process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `prompt` | Text description of the desired image | User-defined |
| `a_prompt` | Additional text appended to the prompt | "best quality, extremely detailed" |
| `n_prompt` | Negative prompt to avoid certain features | "longbody, lowres, bad anatomy, bad hands..." |
| `num_samples` | Number of images to generate | 1 |
| `image_resolution` | Resolution of the output image | 512 |
| `ddim_steps` | Number of sampling steps | 20 |
| `guess_mode` | Uses decreasing control strength through layers | False |
| `strength` | Control signal strength | 1.0 |
| `scale` | Guidance scale for text prompt | 9.0 |
| `seed` | Random seed for reproducibility | Random |
| `eta` | DDIM eta parameter | 0.0 |

### Memory Optimization

All applications include memory optimization code that utilizes the `low_vram_shift` method to reduce VRAM usage:

```python
if config.save_memory:
    model.low_vram_shift(is_diffusing=False)
# ... generation process ...
if config.save_memory:
    model.low_vram_shift(is_diffusing=True)
```

This allows the applications to run on hardware with limited VRAM by moving parts of the model between CPU and GPU as needed.

Sources: [gradio_scribble2image.py:39-56](), [gradio_fake_scribble2image.py:48-56](), [gradio_scribble2image_interactive.py:39-56]()

## User Interface Layout

All three applications follow a similar Gradio interface structure, with input controls on the left and output gallery on the right:

```mermaid
flowchart TD
    subgraph "Gradio Interface"
        subgraph "Left Column"
            Upload["Upload/Canvas Area"]
            Prompt["Prompt Input"]
            Run["Run Button"]
            Accordion["Advanced Options Accordion"]
        end
        
        subgraph "Right Column"
            Gallery["Output Gallery"]
        end
    end
    
    Upload --> Run
    Prompt --> Run
    Accordion --> Run
    Run --> Gallery
```

Sources: [gradio_scribble2image.py:65-92](), [gradio_fake_scribble2image.py:74-102](), [gradio_scribble2image_interactive.py:69-102]()

---

# Page: Segmentation-based Applications

# Segmentation-based Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_seg2image.py](gradio_seg2image.py)

</details>



This document details the segmentation-based control application in ControlNet, which uses semantic segmentation maps to guide the image generation process. While edge-based applications ([Edge-based Applications](#4.1)) focus on structural information and depth-based controls ([Depth-based Applications](#4.2)) work with spatial information, segmentation provides semantic understanding of image regions.

## Overview of Segmentation Control

Segmentation control leverages semantic understanding of images by identifying different regions based on their content (e.g., sky, buildings, people, vegetation). These segmented regions are used as control signals to maintain the semantic layout when generating new images.

```mermaid
flowchart LR
    Input["Input Image"] --> Uniformer["UniformerDetector"]
    Uniformer --> SegMap["Segmentation Map"]
    SegMap --> ControlNet["ControlNet"]
    ControlNet --> SD["Stable Diffusion"]
    SD --> Output["Generated Image"]
```

Sources: [gradio_seg2image.py:18-18](), [gradio_seg2image.py:29-29]()

## Uniformer Segmentation Detector

The segmentation application uses the `UniformerDetector` class to create semantic segmentation maps. The detector identifies different objects and regions in the input image and creates a color-coded map where each color represents a specific semantic category.

```mermaid
graph TD
    subgraph "UniformerDetector Pipeline"
        InputImg["Input Image"] --> Resize["Resize Image"]
        Resize --> Detect["Apply Uniformer Model"]
        Detect --> ColorMap["Color-Coded Segmentation Map"]
    end
```

Sources: [gradio_seg2image.py:18](), [gradio_seg2image.py:29]()

## Gradio Web Interface

The segmentation-based application provides a user interface implemented with Gradio, enabling users to upload images and generate new images controlled by segmentation maps.

```mermaid
graph TD
    subgraph "Gradio Interface Components"
        InputArea["Image Upload"]
        PromptField["Text Prompt"]
        RunButton["Run Button"]
        AdvancedOpts["Advanced Options Accordion"]
        OutputGallery["Result Gallery"]
    end
    
    InputArea --> Processing["Processing Pipeline"]
    PromptField --> Processing
    RunButton --> Processing
    AdvancedOpts --> Processing
    Processing --> OutputGallery
```

Sources: [gradio_seg2image.py:69-94]()

### Interface Layout

The interface is structured with:
- A header section with a markdown description
- An input column containing image upload, prompt field, and advanced options
- An output column displaying the segmentation map and generated images
- A run button to trigger the generation process

Sources: [gradio_seg2image.py:71-92]()

### Advanced Parameters

The interface provides several configuration options for fine-tuning the generation process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Images | Number of images to generate | 1 |
| Image Resolution | Resolution of output images | 512 |
| Control Strength | Influence of the segmentation control | 1.0 |
| Guess Mode | Alternative sampling approach | False |
| Segmentation Resolution | Resolution for segmentation detection | 512 |
| Steps | Number of DDIM sampling steps | 20 |
| Guidance Scale | Adherence to text prompt | 9.0 |
| Seed | Random seed (-1 for random) | Random |
| eta (DDIM) | DDIM sampling parameter | 0.0 |
| Added Prompt | Text appended to the main prompt | "best quality, extremely detailed" |
| Negative Prompt | Elements to avoid in generation | Multiple quality-related terms |

Sources: [gradio_seg2image.py:78-90]()

## Processing Pipeline

The image generation process follows a defined pipeline from input to output:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Gradio Interface"
    participant Uniformer as "UniformerDetector"
    participant ControlNet
    participant SD as "Stable Diffusion"
    
    User->>Interface: Upload image & enter prompt
    Interface->>Uniformer: Process image
    Note over Uniformer: resize_image(input_image, detect_resolution)
    Uniformer->>Interface: Return segmentation map
    Interface->>ControlNet: Prepare control signal
    Note over Interface: Convert segmentation to tensor
    Interface->>ControlNet: Set control strength
    Interface->>SD: Provide conditioning (prompt + control)
    SD->>Interface: Generate latent samples via DDIM
    Interface->>User: Display segmentation map & results
```

Sources: [gradio_seg2image.py:26-66]()

## Implementation Details

### Model Loading

The application loads a specialized ControlNet model trained specifically for segmentation-based control:

```python
model = create_model('./models/cldm_v15.yaml').cpu()
model.load_state_dict(load_state_dict('./models/control_sd15_seg.pth', location='cuda'))
model = model.cuda()
ddim_sampler = DDIMSampler(model)
```

Sources: [gradio_seg2image.py:20-23]()

### Key Processing Steps

1. **Image Preprocessing**:
   - Convert input to HWC3 format
   - Resize image for segmentation detection
   - Apply the Uniformer detector to create a segmentation map

2. **Control Signal Preparation**:
   - Resize segmentation map to match image dimensions
   - Convert segmentation map to tensor control signal
   - Adjust tensor dimensions for batch processing

3. **Conditioning**:
   - Create conditional and unconditional prompts
   - Set control scales based on strength parameter and guess mode

4. **Image Generation**:
   - Apply memory optimization if enabled
   - Run DDIM sampling with the prepared conditioning
   - Decode latent samples to images
   - Convert and format images for display

Sources: [gradio_seg2image.py:26-66]()

### Memory Optimization

The application includes memory optimization techniques to reduce VRAM usage during processing:

```python
if config.save_memory:
    model.low_vram_shift(is_diffusing=False)
# ... processing ...
if config.save_memory:
    model.low_vram_shift(is_diffusing=True)
# ... sampling ...
if config.save_memory:
    model.low_vram_shift(is_diffusing=False)
```

Sources: [gradio_seg2image.py:43-60]()

## Practical Usage

The typical workflow for using segmentation-based control is:

1. Upload an input image
2. Enter a text prompt describing the desired output
3. Adjust advanced parameters if needed (strength, resolution, etc.)
4. Click "Run" to start the generation process
5. Review the segmentation map and generated images in the output gallery

The segmentation control is particularly useful for:
- Maintaining the overall composition and layout of a scene
- Changing styles while preserving semantic structure
- Generating variations that respect the original content segmentation
- Creating images based on simplified semantic maps

```mermaid
graph TD
    subgraph "User Workflow"
        Upload["Upload Image"]
        Prompt["Enter Prompt"]
        Adjust["Adjust Parameters (Optional)"]
        Run["Click Run Button"]
        Review["Review Results"]
    end
    
    Upload --> Prompt
    Prompt --> Adjust
    Adjust --> Run
    Run --> Processing["Processing (Server-side)"]
    Processing --> Review
```

Sources: [gradio_seg2image.py:69-94]()

## Comparison with Other Control Methods

Segmentation control offers distinct advantages compared to other control methods:

| Control Method | Primary Focus | Best Used For |
|----------------|---------------|--------------|
| Segmentation | Semantic regions | Scene composition, content-aware generation |
| Edge/Line | Structural boundaries | Shape accuracy, architectural details |
| Depth | Spatial information | 3D consistency, perspective |
| Pose | Human figures | Character posing, action scenes |
| Scribble | User-guided lines | Freeform design, artistic guidance |

The segmentation-based approach is ideal when you need to maintain the semantic layout of a scene while modifying its visual appearance or style.

Sources: Based on analysis of the ControlNet architecture

---

# Page: Training ControlNet Models

# Training ControlNet Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/train.md](docs/train.md)
- [github_page/ex1.jpg](github_page/ex1.jpg)
- [tutorial_dataset.py](tutorial_dataset.py)

</details>



This document provides a comprehensive guide on how to train your own ControlNet models. ControlNet enables conditional control of Stable Diffusion using various signals such as edges, poses, depth maps, and more. This page focuses specifically on the training process; for information about the core architecture, see [Architecture](#2), and for details about different types of control signals, see [Annotators](#3).

## Overview of the Training Process

The training process for ControlNet models follows these main steps:

1. **Design your control** - Decide what type of control signal you want to use
2. **Prepare a dataset** - Create or obtain a dataset with control signals, target images, and prompts
3. **Load the dataset** - Implement a PyTorch dataset class to load and process your data
4. **Initialize the model** - Add a ControlNet to a Stable Diffusion model
5. **Train the model** - Use PyTorch Lightning to train the model efficiently

```mermaid
flowchart TD
    A["1. Design Control Signal"] --> B["2. Prepare Dataset"]
    B --> C["3. Load Dataset"]
    C --> D["4. Initialize Model"]
    D --> E["5. Train Model"]
    E --> F["Save Checkpoints"]
    
    subgraph "Model Configuration"
        G["Base SD Model"]
        H["ControlNet Architecture"]
        I["Training Parameters"]
    end
    
    G --> D
    H --> D
    I --> E
```

Sources: [docs/train.md:9-21](), [docs/train.md:144-184]()

## Dataset Preparation

A typical ControlNet training dataset consists of three components:

1. **Control signal images** - Images that will be used as the control input (e.g., edge maps, pose skeletons)
2. **Target images** - The corresponding images you want the model to generate
3. **Prompts** - Text descriptions for the target images

The repository provides a sample dataset called "Fill50K" which is recommended as a starting point to understand the training process. This dataset contains circle outlines (control signals) and filled circles (target images) with corresponding prompts.

The dataset should be structured as follows:

```
training/your_dataset/prompt.json
training/your_dataset/source/    # Control signal images
training/your_dataset/target/    # Target images
```

The `prompt.json` file contains entries like:
```json
{"source": "source/00000.png", "target": "target/00000.png", "prompt": "description of the image"}
```

```mermaid
graph TD
    subgraph "Dataset Structure"
        A["prompt.json"] --> B["JSON Entry"]
        B --> C["source: path to control image"]
        B --> D["target: path to target image"]
        B --> E["prompt: text description"]
        
        F["source/ directory"] --> G["Control Signal Images"]
        H["target/ directory"] --> I["Target Images"]
    end
```

Sources: [docs/train.md:21-40](), [tutorial_dataset.py:1-39]()

## Dataset Loading

To use your dataset for training, you need to implement a PyTorch `Dataset` class. The following example from `tutorial_dataset.py` demonstrates how to load the Fill50K dataset:

```mermaid
classDiagram
    class MyDataset {
        +data: List
        +__init__()
        +__len__()
        +__getitem__(idx)
    }
    
    class DataItem {
        +source: String
        +target: String
        +prompt: String
    }
    
    class ProcessedItem {
        +jpg: numpy.ndarray[-1,1]
        +txt: String
        +hint: numpy.ndarray[0,1]
    }
    
    MyDataset --> DataItem: Loads from JSON
    DataItem --> ProcessedItem: Processes images
```

Key points in the dataset implementation:
- Control images ("hint") are normalized to [0, 1]
- Target images ("jpg") are normalized to [-1, 1]
- Each item returns a dictionary with keys: "jpg", "txt", and "hint"

Sources: [docs/train.md:41-116](), [tutorial_dataset.py:1-39]()

## Model Initialization

Before training, you need to initialize the model by attaching a ControlNet to a base Stable Diffusion model. The repository provides tools for this purpose:

1. Choose a base Stable Diffusion model (SD1.5 or SD2.1)
2. Use the provided tool to add ControlNet architecture to the base model:
   - For SD1.5: `python tool_add_control.py ./models/v1-5-pruned.ckpt ./models/control_sd15_ini.ckpt`
   - For SD2.1: `python tool_add_control_sd21.py ./models/v2-1_512-ema-pruned.ckpt ./models/control_sd21_ini.ckpt`

```mermaid
flowchart LR
    A["Base SD Model"] --> B["tool_add_control.py"]
    B --> C["SD Model with ControlNet"]
    
    subgraph "ControlNet Architecture"
        D["Zero Convolutions"] --> E["Trainable Copy"]
        E --> F["Locked Copy (SD Weights)"]
    end
    
    B --> D
```

Sources: [docs/train.md:117-143]()

## Training Configuration

ControlNet training uses PyTorch Lightning, which provides an efficient framework for training deep learning models. The key configuration options include:

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `resume_path` | Path to the initialized model | - | Required |
| `batch_size` | Batch size for training | 4 | Adjust based on VRAM |
| `learning_rate` | Learning rate | 1e-5 | Lower (2e-6) if `sd_locked=False` |
| `sd_locked` | Whether to lock SD model weights | True | See below |
| `only_mid_control` | Whether to only condition middle blocks | False | See below |
| `logger_freq` | Frequency of logging images | 300 | In steps |

Two important training parameters deserve special attention:

1. **sd_locked** - Controls whether the Stable Diffusion model weights are locked during training:
   - `True` (default): Only the ControlNet is trained
   - `False`: Some layers in SD are also trained (use with caution, may degrade SD capabilities)

2. **only_mid_control** - Controls which parts of the U-Net are conditioned:
   - `False` (default): All blocks are conditioned
   - `True`: Only middle blocks are conditioned (faster training, less precise control)

```mermaid
graph TD
    subgraph "Training Configuration Options"
        A["sd_locked=True (Default)"] --> B["Only train ControlNet<br>Preserve SD capabilities"]
        C["sd_locked=False"] --> D["Train ControlNet + some SD layers<br>May improve style adaptation"]
        
        E["only_mid_control=False (Default)"] --> F["Condition all U-Net blocks<br>Better control precision"]
        G["only_mid_control=True"] --> H["Condition only middle blocks<br>Faster training"]
    end
```

Sources: [docs/train.md:157-172](), [docs/train.md:232-261]()

## Training Process

The actual training is executed using PyTorch Lightning's `Trainer` class. A basic training script follows this pattern:

```mermaid
flowchart TD
    A["Create Dataset"] --> B["Create DataLoader"]
    B --> C["Create Model"]
    C --> D["Configure Trainer"]
    D --> E["Start Training"]
    
    subgraph "Model Setup"
        F["Load YAML Config"]
        G["Load Initial Weights"]
        H["Set Learning Parameters"]
    end
    
    F --> C
    G --> C
    H --> C
```

For machines with limited VRAM, you can enable options like gradient accumulation:

```python
trainer = pl.Trainer(gpus=1, precision=32, callbacks=[logger], accumulate_grad_batches=4)
```

Sources: [docs/train.md:144-184](), [docs/train.md:188-201]()

## Training Dynamics and Optimization

### Sudden Converge Phenomenon

A notable characteristic of ControlNet training is the "sudden converge phenomenon." Around 3,000-7,000 steps, the model often suddenly becomes able to fit the training conditions. This creates an inflection point in the training process.

```mermaid
flowchart LR
    A["Start Training"] --> B["Early Training<br>(0-3k steps)"]
    B --> C["Sudden Converge<br>(3k-7k steps)"]
    C --> D["Refinement<br>(additional steps)"]
    
    style C fill:#f9f9f9,stroke:#333
```

### Gradient Accumulation Strategy

Because of this sudden converge phenomenon, it's often more effective to use gradient accumulation to increase the effective batch size for those critical early steps, rather than training for many more steps after convergence.

For example, if you have resources for 90,000 computation steps:
- Option 1: Train 3,000 steps, reach sudden convergence, then train 87,000 more steps
- Option 2: Use 30x gradient accumulation, train 3,000 steps (equivalent to 90,000 computation steps), reach better convergence

In practice, a balanced approach often works best, with higher effective batch sizes during early training (through gradient accumulation) followed by additional refinement steps after convergence.

Sources: [docs/train.md:262-277]()

## Practical Tips

1. **Start with Fill50K**: Begin with the provided toy dataset as a sanity check to understand the training process
2. **Memory Optimization**: If facing OOM issues, reduce batch size, enable gradient accumulation, or explore options like sliced attention
3. **Learning Rate**: Use a lower learning rate (~2e-6) if training with `sd_locked=False`
4. **Batch Size**: A logical batch size of 64-128 (using gradient accumulation) works well for many control tasks
5. **Training Duration**: Most models become usable after the sudden convergence (3k-7k steps), but additional training improves results

Sources: [docs/train.md:5-8](), [docs/train.md:191-201](), [docs/train.md:262-277]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/train.md](docs/train.md)
- [github_page/ex1.jpg](github_page/ex1.jpg)
- [tutorial_dataset.py](tutorial_dataset.py)

</details>



## Purpose and Scope

This document explains how to prepare datasets for training ControlNet models. It covers dataset structure, file organization, and data processing requirements. For information about the actual training process and parameters, see [Training Process](#5.2), and for configuration options, see [Configuration Options](#5.3).

## Dataset Structure Overview

A ControlNet training dataset consists of three essential components:

1. **Control/Source Images**: Images containing the control signal (e.g., edges, pose keypoints, depth maps)
2. **Target Images**: The desired output images that correspond to control images
3. **Prompts**: Text descriptions for each image pair

```mermaid
flowchart LR
    subgraph "Dataset Structure"
        A["prompt.json"] --- B["source/ directory"]
        A --- C["target/ directory"]
        B --- D["control images (X.png)"]
        C --- E["target images (X.png)"]
    end
```

Sources: [docs/train.md:23-37]()

## Dataset Organization

The dataset should follow this directory structure:

```mermaid
graph TD
    subgraph "Dataset Directory"
        A["dataset_name/"]
        A --> B["prompt.json"]
        A --> C["source/"]
        A --> D["target/"]
        C --> E["image_0001.png, image_0002.png, ..."]
        D --> F["image_0001.png, image_0002.png, ..."]
    end
```

The `prompt.json` file contains one JSON object per line, with each line describing a training example:

```
{"source": "source/image_0001.png", "target": "target/image_0001.png", "prompt": "description of the image"}
```

Sources: [docs/train.md:24-38]()

## Example Dataset: Fill50K

ControlNet provides a sample dataset called Fill50K for training and testing. This dataset consists of:

- 50,000 pairs of images
- Circle outlines (source/control) and filled circles (target)
- Corresponding text prompts describing the color of the circle and background

```mermaid
flowchart LR
    subgraph "Fill50K Example"
        A["Circle Outline\n(source)"] --> |"ControlNet\nTraining"| B["Filled Circle\n(target)"]
        C["Prompt: 'a cyan circle with pink background'"] --> |"Guides\nGeneration"| B
    end
```

### Downloading Fill50K

The Fill50K dataset can be downloaded from the [official ControlNet Hugging Face repository](https://huggingface.co/lllyasviel/ControlNet) as `training/fill50k.zip` (approximately 200MB).

After downloading, extract it to maintain this structure:
```
ControlNet/training/fill50k/prompt.json
ControlNet/training/fill50k/source/X.png
ControlNet/training/fill50k/target/X.png
```

Sources: [docs/train.md:21-37]()

## Creating a Dataset Class

To use your dataset with PyTorch's training pipeline, you need to create a custom Dataset class that inherits from `torch.utils.data.Dataset`. This class should:

1. Load the prompt.json file
2. Provide a way to access individual items by index
3. Process and normalize images properly

Below is the structure of the Dataset class implementation:

```mermaid
classDiagram
    class "torch.utils.data.Dataset" {
        <<abstract>>
        +__len__()
        +__getitem__(idx)
    }
    
    class "MyDataset" {
        -data: list
        +__init__()
        +__len__()
        +__getitem__(idx)
    }
    
    "torch.utils.data.Dataset" <|-- "MyDataset"
```

The reference implementation in `tutorial_dataset.py` demonstrates:

1. Loading the JSON data from `prompt.json`
2. Reading source and target images using OpenCV
3. Converting from BGR to RGB (OpenCV default is BGR)
4. Normalizing source images to the range [0, 1]
5. Normalizing target images to the range [-1, 1]
6. Returning a dictionary with keys `jpg` (target), `txt` (prompt), and `hint` (source)

Sources: [tutorial_dataset.py:1-39](), [docs/train.md:41-117]()

## Data Processing Requirements

When implementing a dataset class, pay attention to these important requirements:

1. **Color Order**: Convert OpenCV images from BGR to RGB
2. **Source Image Normalization**: Scale to range [0, 1]
3. **Target Image Normalization**: Scale to range [-1, 1]
4. **Return Format**: Dictionary with specific keys (`jpg`, `txt`, `hint`)

```mermaid
flowchart TD
    A["Load JSON Data"] --> B["Read Images\n(OpenCV)"]
    B --> C["Convert BGR → RGB"]
    C --> D["Normalize Source\nto [0, 1]"]
    C --> E["Normalize Target\nto [-1, 1]"]
    D --> F["Return Dictionary\n{jpg, txt, hint}"]
    E --> F
```

Sources: [tutorial_dataset.py:29-38]()

## Data Flow in Training Pipeline

The following diagram illustrates how the dataset integrates with the ControlNet training pipeline:

```mermaid
flowchart LR
    subgraph "Dataset Preparation"
        A["MyDataset Class"] --> B["DataLoader"]
    end
    
    subgraph "Training Loop"
        B --> C["Batch Processing"]
        C --> D["Model Training"]
        D --> E["Checkpoint Saving"]
    end
    
    F["Configuration"] --> B
```

The Dataset class is used to create a PyTorch DataLoader, which handles batch creation, shuffling, and multi-process data loading during training.

Sources: [docs/train.md:158-177]()

## Creating Custom Datasets

When creating your own dataset for ControlNet training, follow these guidelines:

### 1. Control Signal Design

Determine what type of control signal you want to use. Examples include:
- Edge maps (Canny, HED)
- Pose keypoints (OpenPose)
- Depth maps (MiDaS)
- Segmentation maps
- Line drawings

### 2. Data Collection

Gather or create pairs of:
- Control images (processed with your chosen annotator)
- Target images (the desired outputs)
- Descriptive prompts for each pair

### 3. File Organization

Organize your files following the structure:
```
dataset_name/prompt.json
dataset_name/source/image_0001.png
dataset_name/target/image_0001.png
```

### 4. Dataset Implementation

Implement a custom Dataset class similar to the example provided in `tutorial_dataset.py`, ensuring proper image loading, color conversion, and normalization.

Sources: [docs/train.md:9-38]()

## Testing Your Dataset

Before training, verify your dataset works correctly:

```python
from your_dataset import YourDataset

dataset = YourDataset()
print(len(dataset))

item = dataset[0]  # Get first item
print(item['txt'])  # Print prompt
print(item['hint'].shape)  # Control image shape
print(item['jpg'].shape)  # Target image shape
```

This helps confirm that:
1. The dataset loads successfully
2. The prompts are accessible
3. Images have the correct shape and format

Sources: [docs/train.md:89-111]()

## Additional Considerations

### Dataset Size
- Fill50K (50,000 images) is sufficient for a simple control task
- More complex control mechanisms may require larger datasets
- Consider using gradient accumulation for effective larger batch sizes

### Image Resolution
- Standard resolution is 512×512 pixels
- Ensure consistent resolution across your dataset

### Balanced Data
- Include diverse examples covering the range of scenarios your model should handle
- Consider the distribution of different visual elements in your dataset

Sources: [docs/train.md:261-276]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/train.md](docs/train.md)
- [github_page/ex1.jpg](github_page/ex1.jpg)
- [tool_add_control.py](tool_add_control.py)
- [tutorial_dataset.py](tutorial_dataset.py)

</details>



This document details the step-by-step process of training a ControlNet model. For information about preparing datasets, see [Dataset Preparation](#5.1), and for configuration options, see [Configuration Options](#5.3).

## Overview

Training a ControlNet model involves attaching a trainable neural network to a pre-trained Stable Diffusion model. This trainable network learns to guide the diffusion process using control signals like edges, depth maps, or poses. The training process is designed to be relatively straightforward, using PyTorch Lightning for the training loop and various optimization techniques to manage GPU memory.

Sources: [docs/train.md:1-8]()

## High-Level Training Pipeline

```mermaid
flowchart TD
    subgraph "Preparation"
        SD["Load Stable Diffusion Model"]
        AddControl["Add Control Network Layers"]
        SD --> AddControl
    end
    
    subgraph "Dataset Setup"
        DataLoad["Load Dataset 
        (Source Images, Targets, Prompts)"]
        Normalize["Normalize Images"]
        DataLoad --> Normalize
    end
    
    subgraph "Training Loop"
        Config["Configure Training Parameters"]
        Train["Train Model with PyTorch Lightning"]
        Logger["Log Images for Monitoring"]
        Config --> Train
        Train <--> Logger
    end
    
    Preparation --> DatasetSetup
    DatasetSetup --> TrainingLoop
    TrainingLoop --> FinalModel["Trained ControlNet Model"]
```

Sources: [docs/train.md:118-153](), [tool_add_control.py:13-49]()

## Preparing the Base Model

Before training can begin, you need to add the ControlNet architecture to a base Stable Diffusion model. This is accomplished with the `tool_add_control.py` script:

```mermaid
graph TD
    SDModel["Stable Diffusion Model Checkpoint"]
    --> ToolAddControl["tool_add_control.py"]
    --> Copy["Copy SD Weights & Add Control Layers"]
    --> Initialize["Initialize Zero Convolutions"]
    --> SDWithControl["SD Model with ControlNet Layers"]
```

The process involves:

1. Loading the base SD model checkpoint
2. Creating a new model with the ControlNet architecture
3. Copying weights from the SD model to the corresponding layers in ControlNet
4. Initializing the zero convolutions
5. Saving the model with the ControlNet structure

To initialize the model, run:

```
python tool_add_control.py ./models/v1-5-pruned.ckpt ./models/control_sd15_ini.ckpt
```

For SD2.1, use the dedicated tool:

```
python tool_add_control_sd21.py ./models/v2-1_512-ema-pruned.ckpt ./models/control_sd21_ini.ckpt
```

Sources: [docs/train.md:118-144](), [tool_add_control.py:1-50]()

## Dataset Preparation for Training

ControlNet training requires a dataset with three components:

1. **Source Images**: Control signals (e.g., edge maps, poses, depth maps)
2. **Target Images**: Ground truth images that the model should generate
3. **Prompts**: Text descriptions of the target images

The dataset is loaded through a custom PyTorch `Dataset` class:

```mermaid
classDiagram
    class MyDataset {
        +data: List
        +__init__()
        +__len__()
        +__getitem__(idx)
    }
    
    MyDataset --|> Dataset
    
    class DataReturnDict {
        +jpg: normalized_target_image[-1,1]
        +txt: prompt_text
        +hint: normalized_source_image[0,1]
    }
    
    MyDataset --> DataReturnDict: returns
```

The dataset implementation normalizes source images to [0, 1] range and target images to [-1, 1] range, as required by the diffusion model.

Sources: [docs/train.md:21-116](), [tutorial_dataset.py:1-39]()

## Training Configuration

Key training parameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `resume_path` | Path to the ControlNet model to start training from | `'./models/control_sd15_ini.ckpt'` |
| `batch_size` | Number of samples per batch | `4` |
| `logger_freq` | How often to log sample images | `300` steps |
| `learning_rate` | Learning rate for training | `1e-5` |
| `sd_locked` | Whether to freeze the SD model weights | `True` |
| `only_mid_control` | Whether to train only the middle blocks | `False` |

Sources: [docs/train.md:158-166]()

## Model Architecture During Training

```mermaid
graph TB
    Input["Input Control Signal (hint)"]
    PromptEmb["Text Prompt Embedding (txt)"]
    Target["Target Image (jpg)"]
    
    subgraph "ControlNet Model"
        ZeroConv["Zero Convolutions"]
        ControlModule["Control Modules"]
        
        Input --> ZeroConv
        ZeroConv --> ControlModule
    end
    
    subgraph "Stable Diffusion"
        SD["SD Model (Locked or Unlocked)"]
        
        PromptEmb --> SD
        ControlModule --> SD
    end
    
    SD --> Output["Generated Image"]
    Output --> Loss["Loss Calculation"]
    Target --> Loss
```

During training, two important options affect the model architecture:

1. **sd_locked** (default: True): When True, the Stable Diffusion weights remain frozen, and only the ControlNet layers are updated. When False, both SD and ControlNet weights are trained.

2. **only_mid_control** (default: False): When True, only the middle control blocks are trained, which can speed up training with limited compute resources.

Sources: [docs/train.md:232-261]()

## Training Loop Implementation

The training process uses PyTorch Lightning, which simplifies the training loop:

```mermaid
flowchart TD
    Model["create_model('./models/cldm_v15.yaml')"]
    --> LoadWeights["Load Pretrained Weights"]
    --> SetParams["Set Learning Parameters"]
    
    Dataset["MyDataset()"]
    --> DataLoader["DataLoader with batch_size"]
    
    SetParams --> Trainer["PyTorch Lightning Trainer"]
    DataLoader --> Trainer
    
    Logger["ImageLogger"] --> Trainer
    
    Trainer --> Train["trainer.fit(model, dataloader)"]
    --> Checkpoints["Save Checkpoints"]
```

The core training code is concise thanks to PyTorch Lightning:

```python
model = create_model('./models/cldm_v15.yaml').cpu()
model.load_state_dict(load_state_dict(resume_path, location='cpu'))
model.learning_rate = learning_rate
model.sd_locked = sd_locked
model.only_mid_control = only_mid_control

dataset = MyDataset()
dataloader = DataLoader(dataset, num_workers=0, batch_size=batch_size, shuffle=True)
logger = ImageLogger(batch_frequency=logger_freq)
trainer = pl.Trainer(gpus=1, precision=32, callbacks=[logger])

trainer.fit(model, dataloader)
```

Sources: [docs/train.md:150-184]()

## Memory Optimization During Training

Training ControlNet models can be memory-intensive. Here are techniques to optimize memory usage:

1. **Reduce batch size**: Use a smaller batch size (even 1) if facing memory issues
2. **Gradient accumulation**: Use PyTorch Lightning's `accumulate_grad_batches` to simulate larger batch sizes
3. **Precision**: Consider using lower precision (16-bit) if supported by your hardware

```python
# Example with memory optimization
trainer = pl.Trainer(
    gpus=1,
    precision=16,  # Use 16-bit precision
    callbacks=[logger],
    accumulate_grad_batches=4  # Accumulate gradients over 4 batches
)
```

For systems with very limited VRAM, see [Low VRAM mode](#2.2) for additional optimization techniques.

Sources: [docs/train.md:186-202]()

## The "Sudden Converge Phenomenon"

ControlNet training exhibits what the authors call a "sudden converge phenomenon" - at around 3,000 to 7,000 steps, the model will suddenly start producing good results:

```mermaid
graph LR
    Start["Start Training"] --> Training["Training Progress"]
    Training --> SuddenConverge["Sudden Convergence (3-7k steps)"]
    SuddenConverge --> Refinement["Further Refinement"]
    Refinement --> FinalModel["Final Model"]
    
    style SuddenConverge fill:#ffffff,stroke:#333,stroke-width:2
```

Due to this phenomenon, it's often better to:
1. Use larger batch sizes (through gradient accumulation if needed)
2. Focus on getting a good model after the "sudden converge" point
3. Balance between steps before and after convergence based on your compute resources

For complex control conditions, a logical batch size of 64-128 (achieved through gradient accumulation) is typically sufficient.

Sources: [docs/train.md:262-276]()

## Monitoring Training Progress

During training, the `ImageLogger` callback generates sample images at the frequency specified by `logger_freq`. These outputs include:

1. **Control**: The input control signal
2. **Prompt**: The text prompt
3. **Prediction**: The current model's output
4. **Ground Truth**: The target image

These logs help you monitor the training process and identify when convergence occurs.

```mermaid
graph LR
    subgraph "Image Logger Output"
        Control["Control Signal"] --> Prediction["Model Prediction"]
        Prompt["Text Prompt"] --> Prediction
        Prediction -.- GroundTruth["Ground Truth Image"]
    end
```

Sources: [docs/train.md:204-230]()

## Finalizing the Training

After the model has converged, consider:

1. Training for additional steps to refine the results
2. Potentially unlocking SD layers (`sd_locked=False`) for a few thousand steps at a lower learning rate (e.g., 2e-6) to further improve results for specific domains
3. Validating the model on test samples

The final trained model will be saved as checkpoints during training and can be used with the various inference tools provided in the ControlNet repository.

Sources: [docs/train.md:246-261]()

## Recommended Training Strategy

Based on the sudden convergence behavior, here's a recommended training strategy:

1. **Initial Training**: Train with a reasonable batch size until sudden convergence (3k-7k steps)
2. **Gradient Accumulation**: If you have limited VRAM, use gradient accumulation to effectively increase batch size
3. **Post-Convergence Training**: Continue training for additional steps after convergence to refine results
4. **Final Tuning Phase**: Optionally, train with `sd_locked=False` and a lower learning rate for a few thousand steps to adapt the model to specific domains

This approach balances computational efficiency with model quality.

Sources: [docs/train.md:262-276]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/train.md](docs/train.md)
- [github_page/ex1.jpg](github_page/ex1.jpg)
- [models/cldm_v21.yaml](models/cldm_v21.yaml)
- [tool_add_control_sd21.py](tool_add_control_sd21.py)
- [tutorial_dataset.py](tutorial_dataset.py)
- [tutorial_train_sd21.py](tutorial_train_sd21.py)

</details>



This document provides a comprehensive guide to the configuration options available when training ControlNet models. It covers both basic training hyperparameters and advanced model architecture settings that can be adjusted to optimize your training process and results. For information about the overall training process, see [Training Process](#5.2).

## 1. Basic Training Configuration

The most frequently adjusted configuration options are defined at the beginning of your training script. These settings control fundamental aspects of the training process:

```mermaid
flowchart TD
    subgraph "Basic Training Configuration"
        A["resume_path"] --> |"Initial model checkpoint"| B["Model Loading"]
        C["batch_size"] --> |"Number of samples per batch"| D["Data Processing"]
        E["learning_rate"] --> |"Controls weight update magnitude"| F["Optimizer"]
        G["logger_freq"] --> |"Visualization frequency"| H["Logging"]
        I["sd_locked"] --> |"Lock SD model weights"| J["Weight Locking"]
        K["only_mid_control"] --> |"Use only middle control points"| L["Control Strategy"]
    end
```

### 1.1 Training Hyperparameters

These are the core parameters that affect the training process:

| Parameter | Description | Default | Recommendation |
|-----------|-------------|---------|---------------|
| `resume_path` | Path to the initial model checkpoint | `./models/control_sd15_ini.ckpt` | Use output from `tool_add_control.py` |
| `batch_size` | Number of samples per batch | `4` | Adjust based on GPU memory |
| `learning_rate` | Controls magnitude of weight updates | `1e-5` | Use `2e-6` if `sd_locked=False` |
| `logger_freq` | How often to log sample images | `300` | Higher values save disk space |

Example setup from the tutorial training script:

[tutorial_train.py:10-16]()

Sources: [tutorial_train.py](tutorial_train.py), [tutorial_train_sd21.py](tutorial_train_sd21.py), [docs/train.md](docs/train.md)

### 1.2 ControlNet Architecture Options

These options determine how ControlNet interacts with the base Stable Diffusion model:

| Option | Description | Default | Effect |
|--------|-------------|---------|--------|
| `sd_locked` | Whether to freeze the original SD model weights | `True` | When `False`, allows fine-tuning both ControlNet and parts of SD |
| `only_mid_control` | Whether to use only middle control points | `False` | When `True`, reduces computation by controlling only mid-layers |

Sources: [tutorial_train.py](tutorial_train.py), [docs/train.md](docs/train.md)

## 2. Architecture Control Options

Two key configuration options have a significant impact on the training architecture and performance: `sd_locked` and `only_mid_control`.

### 2.1 SD Locked Option

The `sd_locked` parameter controls whether the original Stable Diffusion model weights are frozen during training.

```mermaid
flowchart LR
    subgraph "sd_locked = True (Default)"
        A1["Input"] --> B1["ControlNet\n(Trainable)"]
        B1 --> C1["SD Model\n(Frozen)"]
        C1 --> D1["Output"]
    end
    
    subgraph "sd_locked = False"
        A2["Input"] --> B2["ControlNet\n(Trainable)"]
        B2 --> C2["SD Model\n(Partially Trainable)"]
        C2 --> D2["Output"]
    end
```

**When to use `sd_locked=False`:**
- For training on specialized domains (medical imaging, satellite imagery)
- For style-specific training
- When your dataset is large and high-quality
- In the final stages of training (with lower learning rate ~2e-6)

**Warning:** Setting `sd_locked=False` with limited or poor quality data may degrade the base SD model capabilities.

Sources: [docs/train.md:246-260](docs/train.md)

### 2.2 Only Mid Control Option

The `only_mid_control` parameter limits control to just the middle layers of the model, reducing computation needs.

```mermaid
flowchart LR
    subgraph "only_mid_control = False (Default)"
        A1["Input"] --> B1["Control Signal"]
        B1 --> C1["All SD Layers\nReceive Control"]
        C1 --> D1["Output"]
    end
    
    subgraph "only_mid_control = True"
        A2["Input"] --> B2["Control Signal"]
        B2 --> C2["Only Middle SD Layers\nReceive Control"]
        C2 --> D2["Output"]
    end
```

**When to use `only_mid_control=True`:**
- On hardware with limited computational resources
- To speed up training
- To focus on global context rather than local details
- For iterative training (can be toggled during training sessions)

Sources: [docs/train.md:236-244](docs/train.md)

## 3. Hardware Optimization Options

Training ControlNet models can be resource-intensive. Several configuration options exist to optimize performance based on your hardware capabilities.

### 3.1 Memory Optimization

For training on GPUs with limited VRAM, various memory optimization techniques can be applied:

```mermaid
flowchart TD
    A["Hardware Limitations"] --> B["Memory Optimization Strategies"]
    B --> C["Batch Size Reduction"]
    B --> D["Gradient Accumulation"]
    B --> E["Precision Settings"]
    B --> F["only_mid_control = True"]
    
    C --> G["Slower Training"]
    D --> H["Virtual Batch Size Increase"]
    E --> I["FP16 or Mixed Precision"]
    F --> J["Reduced Memory Footprint"]
```

Example configuration with gradient accumulation:

```python
# For low VRAM setups
batch_size = 1
trainer = pl.Trainer(gpus=1, precision=32, callbacks=[logger], accumulate_grad_batches=4)
```

The `accumulate_grad_batches` parameter effectively allows you to use larger logic batch sizes while keeping memory usage low. Note that this makes training slower, as the effective batch size becomes `batch_size * accumulate_grad_batches`.

Sources: [docs/train.md:189-200](docs/train.md)

### 3.2 Precision Settings

PyTorch Lightning allows you to configure numerical precision:

| Setting | Description | Memory Impact | Performance Impact |
|---------|-------------|---------------|-------------------|
| `precision=32` | Full precision (FP32) | Higher memory usage | Most accurate |
| `precision=16` | Half precision (FP16) | Lower memory usage | May introduce instability |
| `precision='bf16'` | BFloat16 precision | Lower memory usage | Good balance for newer GPUs |

Sources: [tutorial_train.py:31](tutorial_train.py), [docs/train.md:189-200](docs/train.md)

## 4. Model Architecture Configuration

The ControlNet model architecture is defined in YAML configuration files. Understanding these settings allows for more advanced customization.

### 4.1 Configuration Hierarchy

```mermaid
flowchart TD
    A["ControlLDM (Main Model)"] --> B["control_stage_config (ControlNet)"]
    A --> C["unet_config (UNet)"]
    A --> D["first_stage_config (VAE)"]
    A --> E["cond_stage_config (Text Encoder)"]
    
    B --> F["ControlNet Parameters"]
    C --> G["UNet Parameters"]
    D --> H["Autoencoder Parameters"]
    E --> I["Text Encoder Parameters"]
```

The main configuration file defines multiple component configurations:

[models/cldm_v21.yaml:1-86]()

Sources: [models/cldm_v21.yaml](models/cldm_v21.yaml)

### 4.2 ControlNet Module Configuration

The ControlNet specific parameters are defined in the `control_stage_config` section:

| Parameter | Description | 
|-----------|-------------|
| `use_checkpoint` | Enables gradient checkpointing for memory efficiency |
| `in_channels` | Number of input channels for the latent space |
| `hint_channels` | Number of channels in the control signal (typically 3 for RGB) |
| `model_channels` | Base channel count for the network |
| `attention_resolutions` | At which resolutions to apply attention mechanisms |
| `num_res_blocks` | Number of residual blocks at each resolution |
| `channel_mult` | Channel multipliers for each resolution level |
| `num_head_channels` | Number of channels in attention heads |
| `use_spatial_transformer` | Whether to use transformer for spatial attention |
| `transformer_depth` | Depth of transformer networks |
| `context_dim` | Dimension of context (text) embeddings |

Sources: [models/cldm_v21.yaml:21-37](models/cldm_v21.yaml)

## 5. Dataset Configuration

The dataset configuration affects how input data is processed before being fed to the model during training.

### 5.1 Dataset Structure

ControlNet expects datasets to provide three key elements:

```mermaid
flowchart LR
    A["Dataset"] --> B["Control Signal\n(hint)"]
    A --> C["Target Image\n(jpg)"]
    A --> D["Text Prompt\n(txt)"]
    
    B --> E["ControlNet Input"]
    C --> F["Training Target"]
    D --> G["Text Conditioning"]
```

The sample dataset class demonstrates how to structure and normalize data:

[tutorial_dataset.py:8-38]()

Sources: [tutorial_dataset.py](tutorial_dataset.py), [docs/train.md:43-115](docs/train.md)

### 5.2 Data Normalization

Proper normalization is critical for training stability:

| Input Type | Normalization | Code Reference |
|------------|---------------|----------------|
| Control Signal | `[0, 1]` range | `source = source.astype(np.float32) / 255.0` |
| Target Images | `[-1, 1]` range | `target = (target.astype(np.float32) / 127.5) - 1.0` |
| Text Prompts | No normalization | N/A |

Sources: [tutorial_dataset.py:32-36](tutorial_dataset.py)

## 6. Training Dynamics and Advanced Options

Beyond basic configuration, understanding training dynamics helps optimize the process.

### 6.1 Sudden Convergence Phenomenon

ControlNet training typically exhibits a "sudden convergence" pattern where the model rapidly improves after a certain number of steps:

```mermaid
flowchart LR
    A["Training Start"] --> B["Pre-Convergence\n(3-7K steps)"]
    B --> C["Sudden Convergence\nPoint"]
    C --> D["Post-Convergence\nRefinement"]
    
    style C fill:#f9f,stroke:#333,stroke-width:2px
```

The training strategy can be optimized around this phenomenon:

| Approach | Description | Recommendation |
|----------|-------------|----------------|
| Standard | Train through convergence point and continue | Good for limited compute |
| Batch Size Focused | Use larger batch size to reach better convergence | Better if sufficient compute available |
| Hybrid | Large batch size until convergence, then normal refinement | Optimal approach if possible |

For efficient training, consider using gradient accumulation to achieve larger effective batch sizes:

```python
# Effective batch size of 128
trainer = pl.Trainer(gpus=1, precision=32, callbacks=[logger], accumulate_grad_batches=32)
batch_size = 4  # Physical batch size
```

Sources: [docs/train.md:262-276](docs/train.md)

## 7. Initialization and Model Management

Before training, you need to properly initialize your ControlNet model by adding control layers to a base Stable Diffusion checkpoint.

### 7.1 Model Initialization

The process for setting up a model for training involves:

```mermaid
flowchart TD
    A["Base SD Checkpoint"] --> B["tool_add_control.py\nor\ntool_add_control_sd21.py"]
    B --> C["Initialized ControlNet Model"]
    C --> D["Training Script"]
    
    E["YAML Config File"] --> D
    F["Dataset"] --> D
    
    D --> G["Trained ControlNet"]
```

For Stable Diffusion 2.1 models, use the SD21 version of the tool:

[tool_add_control_sd21.py:1-50]()

Sources: [tool_add_control_sd21.py](tool_add_control_sd21.py), [docs/train.md:122-144](docs/train.md)

### 7.2 Selecting the Appropriate Configuration File

Different base models require different configuration files:

| Base Model | Configuration File | Notes |
|------------|-------------------|-------|
| Stable Diffusion 1.5 | `models/cldm_v15.yaml` | Used in most examples |
| Stable Diffusion 2.1 | `models/cldm_v21.yaml` | Higher context dimension (1024) |

Ensure you use the configuration file that matches your base model architecture.

Sources: [tutorial_train.py:20](tutorial_train.py), [tutorial_train_sd21.py:20](tutorial_train_sd21.py)

## Summary

Effective configuration of ControlNet training involves balancing several factors:

1. **Basic hyperparameters** like learning rate and batch size
2. **Architectural choices** via `sd_locked` and `only_mid_control` options
3. **Hardware optimization** through precision settings and gradient accumulation
4. **Model architecture settings** in the YAML configuration files
5. **Dataset preparation** with proper normalization
6. **Training strategy** accounting for the sudden convergence phenomenon

By carefully tuning these configuration options, you can optimize training efficiency and model quality based on your specific control task and available hardware resources.

---

# Page: Model Manipulation Tools

# Model Manipulation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cldm/model.py](cldm/model.py)
- [tool_transfer_control.py](tool_transfer_control.py)

</details>



This page documents the utilities for manipulating and transferring ControlNet models in the ControlNet repository. These tools allow developers to adapt pre-trained ControlNet models to different base models and add control capabilities to existing Stable Diffusion checkpoints.

For information about training new ControlNet models from scratch, see [Training ControlNet Models](#5).

## Overview of Model Manipulation Tools

ControlNet provides specialized tools that allow you to:

1. Transfer control capabilities from one base model to another
2. Add control capabilities to existing Stable Diffusion models

These utilities are implemented as standalone Python scripts that operate directly on model checkpoints.

```mermaid
flowchart LR
    subgraph "Model Manipulation Tools"
        direction TB
        Transfer["tool_transfer_control.py
        Transfer control between models"]
        AddControl["tool_add_control.py
        Add control to SD models"]
    end

    BaseModel[("Base SD Model
    (e.g., SD 1.5)")] --> Transfer
    ControlModel[("SD with Control
    (e.g., control_sd15_openpose)")] --> Transfer
    TargetModel[("Target SD Model
    (e.g., Anything-v3)")] --> Transfer
    
    Transfer --> NewControlModel[("New ControlNet Model
    (e.g., control_any3_openpose)")]
    
    BaseModel --> AddControl
    AddControl --> NewControl[("New SD Model
    with Control")]
```

Sources: [tool_transfer_control.py:1-60]()

## Transfer Control Tool

The Transfer Control Tool allows you to port control capabilities from one base model to another. For example, you can transfer control from a Stable Diffusion 1.5-based ControlNet to Stable Diffusion 2.1 or to custom models like Anything-v3.

### How It Works

The transfer process uses a clever offset-based approach to adapt the control parameters:

1. It loads three model state dictionaries:
   - The original base model (e.g., SD 1.5)
   - A ControlNet model based on the original base model
   - The target model you want to adapt the control to

2. For each parameter in the ControlNet model:
   - First stage and conditioning stage parameters are directly copied from the target model
   - For control-specific parameters, the tool calculates the difference between the target model and original base model parameters, then applies this offset to the ControlNet parameters
   - Other parameters are directly copied from the ControlNet model

```mermaid
flowchart TD
    subgraph "Transfer Control Process"
        direction TB
        Load["Load State Dictionaries"]
        Process["Process Parameters"]
        Save["Save New Model"]
        
        Load --> |"Get parameters"| Process
        Process --> Save
    end
    
    subgraph "Input Models"
        SD15["SD 1.5 Base Model"]
        SD15Control["SD 1.5 with Control"]
        TargetModel["Target Base Model"]
    end
    
    subgraph "Parameter Processing"
        First["First Stage & Cond Stage
        Direct copy from Target"]
        Control["Control Parameters
        Apply offset: Control + (Target - SD1.5)"]
        Other["Other Parameters
        Direct copy from Control model"]
    end
    
    SD15 --> Load
    SD15Control --> Load
    TargetModel --> Load
    
    Process --> First
    Process --> Control
    Process --> Other
    
    SD15 --> Control
    TargetModel --> Control
    SD15Control --> Control
    
    First --> Save
    Control --> Save
    Other --> Save
    
    Save --> OutputModel["New ControlNet Model"]
```

### Implementation Details

The core logic of the transfer control tool is in the parameter processing stage:

1. For first_stage_model and cond_stage_model parameters:
   ```python
   if is_first_stage or is_cond_stage:
       final_state_dict[key] = input_state_dict[key]
   ```

2. For control parameters:
   ```python
   if is_control:
       sd15_key_name = 'model.diffusion_' + node_name
   else:
       sd15_key_name = key
       
   if sd15_key_name in input_state_dict:
       p_new = p + input_state_dict[sd15_key_name] - sd15_state_dict[sd15_key_name]
   ```

This approach ensures that the control capabilities are properly adapted to the target model's parameter space.

Sources: [tool_transfer_control.py:35-56](), [cldm/model.py:8-21]()

### Usage Example

The tool is configured through file paths at the beginning of the script:

```python
path_sd15 = './models/v1-5-pruned.ckpt'                 # Original base model
path_sd15_with_control = './models/control_sd15_openpose.pth'  # Control model
path_input = './models/anything-v3-full.safetensors'    # Target model
path_output = './models/control_any3_openpose.pth'      # Output path
```

To use the tool:

1. Set the paths to your model files
2. Run the script: `python tool_transfer_control.py`
3. The script will save the new model to the specified output path

Sources: [tool_transfer_control.py:1-4](), [tool_transfer_control.py:58-59]()

## Add Control Tool

While the exact implementation of the Add Control Tool wasn't provided in the code files, based on the repository's structure and naming conventions, this tool likely adds control capabilities to Stable Diffusion models that don't already have ControlNet integration.

### Presumed Functionality

The Add Control Tool likely performs the following operations:

1. Loads a Stable Diffusion model checkpoint
2. Initializes a new ControlNet structure
3. Integrates the ControlNet architecture with the base model
4. Saves the combined model with control capabilities

```mermaid
flowchart TD
    subgraph "Add Control Process"
        direction TB
        Load["Load SD Model"]
        Init["Initialize ControlNet Structure"]
        Integrate["Integrate Control with SD"]
        Save["Save New Model"]
        
        Load --> Init
        Init --> Integrate
        Integrate --> Save
    end
    
    BaseSD["Stable Diffusion Model"] --> Load
    Config["ControlNet Configuration"] --> Init
    
    Save --> OutputModel["SD Model with Control"]
```

### Variants

Based on the repository structure, there appears to be multiple versions of the Add Control Tool, likely for different Stable Diffusion versions:

1. `tool_add_control.py` - Probably for Stable Diffusion 1.x
2. `tool_add_control_sd21.py` - Specifically for Stable Diffusion 2.1

This suggests that the process of adding control capabilities may vary depending on the architecture differences between Stable Diffusion versions.

Sources: (Inferred from repository structure mentioned in the table of contents)

## Best Practices

When using these model manipulation tools, consider the following best practices:

1. **Backup Your Models**: Always keep a backup of your original model files before manipulation.

2. **Model Compatibility**: The transfer control tool works best when the target model is architecturally similar to the source model.

3. **Memory Requirements**: Model manipulation operations can be memory-intensive. Ensure your system has sufficient RAM (16GB+ recommended).

4. **File Formats**: The tools support both `.ckpt` and `.safetensors` formats, with automatic detection based on file extension.

5. **Validation**: After generating a new model, validate its performance with test inferences before using it in production workflows.

## Relationship to Other Components

The model manipulation tools interact with several other components in the ControlNet system:

```mermaid
flowchart LR
    subgraph "ControlNet System"
        ModelTools["Model Manipulation Tools"]
        CoreArch["ControlNet Architecture"]
        Training["Training System"]
        Interfaces["User Interfaces"]
    end
    
    ModelTools -->|"Creates new"| CoreArch
    Training -->|"Produces models for"| ModelTools
    CoreArch -->|"Used by"| Interfaces
    ModelTools -->|"Prepares models for"| Interfaces
```

The tools act as a bridge between the different models and the rest of the ControlNet system, enabling users to adapt and extend control capabilities across different model variants.

Sources: [tool_transfer_control.py:1-60]()

---

# Page: Transfer Control Tool

# Transfer Control Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cldm/model.py](cldm/model.py)
- [tool_transfer_control.py](tool_transfer_control.py)

</details>



The Transfer Control Tool is a utility for transferring a trained ControlNet model from one base Stable Diffusion checkpoint to another. This eliminates the need to retrain ControlNet from scratch for different base models, allowing users to easily adapt their existing ControlNet models (such as those trained for edge detection, pose estimation, etc.) to work with custom Stable Diffusion models.

For adding control to a Stable Diffusion model that doesn't already have ControlNet, see [Add Control Tool](#6.2).

## Purpose and Overview

The Transfer Control Tool addresses a common problem: a ControlNet model trained on the standard Stable Diffusion 1.5 may not perform well when used with other Stable Diffusion variants like Anything V3, Deliberate, or other custom models. This tool calculates and applies weight offsets to adapt the ControlNet to the new base model while preserving its learned control capabilities.

```mermaid
flowchart LR
    subgraph "Input Models"
        SD15["Original SD 1.5"]
        SD15CN["ControlNet on SD 1.5"]
        CustomSD["Custom SD Model"]
    end

    subgraph "Transfer Tool"
        Process["Weight Transfer Algorithm"]
    end

    subgraph "Output"
        NewCN["ControlNet for Custom SD"]
    end

    SD15 --> Process
    SD15CN --> Process
    CustomSD --> Process
    Process --> NewCN
```

Sources: [tool_transfer_control.py:1-59]()

## How It Works

The tool works by calculating the difference (offset) between the original SD 1.5 weights and your target model weights, then applying this offset to the ControlNet weights.

### Weight Transfer Algorithm

The algorithm handles different components of the model differently:

```mermaid
flowchart TD
    Start["Load Model State Dictionaries"] --> Process["Process Each Key in SD 1.5 ControlNet"]
    
    Process --> Check1{"Is First Stage or\nCond Stage?"}
    Check1 -->|"Yes"| Copy1["Copy Directly from\nTarget Model"]
    Check1 -->|"No"| Check2{"Is Control\nComponent?"}
    
    Check2 -->|"Yes"| Extract["Extract Base Name\nwithout 'control_' prefix"]
    Extract --> Offset["Calculate Offset:\nOrigControlNet + (TargetSD - SD15)"]
    
    Check2 -->|"No"| DirectCopy["Use Original\nControlNet Weights"]
    
    Copy1 --> Save["Save to Final State Dict"]
    Offset --> Save
    DirectCopy --> Save
    
    Save --> End["Save Model to Disk"]
```

Sources: [tool_transfer_control.py:35-58]()

## Key Components

The transfer process involves several key functions and components:

1. **State Dictionary Loading**: Uses `load_state_dict` from the `cldm.model` module to load model weights from different checkpoint formats (PyTorch or SafeTensors).

2. **Node Name Extraction**: The `get_node_name` function extracts component names from the model's state dictionary keys.

3. **Weight Transformation**: The core algorithm that processes each component based on its type:
   - First stage and conditioning models: Direct copy from target model
   - Control components: Apply weight offsets
   - Other components: Appropriate handling based on presence in target model

### Weight Offset Formula

For control components, the transformation applies this formula:

```
new_weight = control_weight + (target_model_weight - sd15_weight)
```

This effectively shifts the control weights by the same offset that exists between the target model and SD 1.5.

Sources: [tool_transfer_control.py:25-56](), [cldm/model.py:8-21]()

## Usage Example

The tool is configured through path variables at the top of the script:

```python
path_sd15 = './models/v1-5-pruned.ckpt'                   # Original SD 1.5 model
path_sd15_with_control = './models/control_sd15_openpose.pth'  # ControlNet trained on SD 1.5
path_input = './models/anything-v3-full.safetensors'      # Target model to transfer to
path_output = './models/control_any3_openpose.pth'        # Output path
```

The tool supports both standard PyTorch checkpoints (.pth, .pt, .ckpt) and SafeTensors format (.safetensors).

Sources: [tool_transfer_control.py:1-4](), [cldm/model.py:12-21]()

## Detailed Process Flow

The following diagram shows the detailed flow of the transfer process, illustrating how each component is handled:

```mermaid
flowchart TD
    LoadModels["Load Models:
    - SD 1.5 Base
    - SD 1.5 with ControlNet
    - Target SD Model"] --> CreateDict["Create Empty
    final_state_dict"]
    
    CreateDict --> IterateKeys["Iterate through Keys in
    SD 1.5 with ControlNet"]
    
    IterateKeys --> CheckFirstCond{"is_first_stage or
    is_cond_stage?"}
    
    CheckFirstCond -->|"Yes"| CopyEncoder["Copy from Target Model:
    final_state_dict[key] = input_state_dict[key]"]
    
    CheckFirstCond -->|"No"| IsControl{"is_control?"}
    
    IsControl -->|"Yes"| MapName["Map control key to SD key:
    'control_' + suffix → 'model.diffusion_' + suffix"]
    
    MapName --> CheckExists{"Key exists in
    Target Model?"}
    
    CheckExists -->|"Yes"| ApplyOffset["Apply Offset:
    p_new = p + input_state_dict[sd15_key_name] - sd15_state_dict[sd15_key_name]"]
    
    CheckExists -->|"No"| KeepOriginal["Keep Original:
    p_new = p"]
    
    IsControl -->|"No"| DirectCheck{"Key exists in
    Target Model?"}
    
    DirectCheck -->|"Yes"| DirectOffset["Apply Offset:
    p_new = p + input_state_dict[key] - sd15_state_dict[key]"]
    
    DirectCheck -->|"No"| DirectKeep["Keep Original:
    p_new = p"]
    
    CopyEncoder --> SaveDict["Add to final_state_dict"]
    ApplyOffset --> SaveDict
    KeepOriginal --> SaveDict
    DirectOffset --> SaveDict
    DirectKeep --> SaveDict
    
    SaveDict --> MoveToNext["Process Next Key"]
    MoveToNext -->|"More Keys"| IterateKeys
    MoveToNext -->|"All Keys Processed"| SaveModel["Save Final Model:
    torch.save(final_state_dict, path_output)"]
```

Sources: [tool_transfer_control.py:35-58]()

## Parameter Descriptions

| Parameter | Description | Example |
|-----------|-------------|---------|
| `path_sd15` | Path to the original SD 1.5 checkpoint that the ControlNet was trained on | `./models/v1-5-pruned.ckpt` |
| `path_sd15_with_control` | Path to the ControlNet model trained on SD 1.5 | `./models/control_sd15_openpose.pth` |
| `path_input` | Path to the target Stable Diffusion model you want to adapt the ControlNet for | `./models/anything-v3-full.safetensors` |
| `path_output` | Path where the transferred ControlNet will be saved | `./models/control_any3_openpose.pth` |

Sources: [tool_transfer_control.py:1-4]()

## Model Component Categories

The tool categorizes model components and handles them differently:

| Component Type | Identification | Handling Strategy |
|----------------|---------------|-------------------|
| First Stage Model | Key starts with `first_stage_model` | Direct copy from target model |
| Conditioning Model | Key starts with `cond_stage_model` | Direct copy from target model |
| Control Component | Key starts with `control_` | Apply offset formula if base component exists in target model |
| Other Components | All other keys | Apply offset if key exists in target model, otherwise keep original |

Sources: [tool_transfer_control.py:38-56]()

## Limitations and Considerations

1. The tool assumes that the ControlNet model was trained on Stable Diffusion 1.5. Using a different base model might lead to unpredictable results.

2. The success of the transfer depends on the compatibility between the original SD 1.5 and the target model. Models with significant architectural differences might not transfer well.

3. The resulting model might require fine-tuning or additional adjustments for optimal performance with the new base model.

4. The tool does not modify the underlying ControlNet architecture, only its weights.

Sources: [tool_transfer_control.py:38-56]()

---

# Page: Add Control Tool

# Add Control Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/cldm_v21.yaml](models/cldm_v21.yaml)
- [tool_add_control.py](tool_add_control.py)
- [tool_add_control_sd21.py](tool_add_control_sd21.py)
- [tutorial_train_sd21.py](tutorial_train_sd21.py)

</details>



The Add Control Tool is a utility that converts standard Stable Diffusion models into ControlNet-compatible models. This tool enables users to add conditional control capabilities to existing Stable Diffusion weights without retraining the entire model from scratch. The repository provides two variants of this tool: one for Stable Diffusion 1.5 models and another for Stable Diffusion 2.1 models.

For information about transferring control between models, see [Transfer Control Tool](#6.1).

## Purpose and Overview

The Add Control Tool serves a critical role in the ControlNet ecosystem by:

1. Taking a standard Stable Diffusion checkpoint as input
2. Creating the necessary ControlNet architecture
3. Mapping the original SD weights to the appropriate locations in the ControlNet structure
4. Initializing new control-specific parameters
5. Saving the resulting model as a ControlNet checkpoint that's ready for fine-tuning

This process creates the starting point for training specialized ControlNet models without having to train a diffusion model from scratch.

```mermaid
flowchart LR
    A["Standard SD Model\n(.ckpt or .safetensors)"] --> B["Add Control Tool"]
    B --> C["ControlNet Base Model"]
    C --> D["Training Process"]
    D --> E["Specialized ControlNet\n(Canny, Depth, etc.)"]
    
    subgraph "Tool Variants"
        F["tool_add_control.py\n(For SD 1.5)"]
        G["tool_add_control_sd21.py\n(For SD 2.1)"]
    end
    
    B --- F
    B --- G
```

Sources: [tool_add_control.py](), [tool_add_control_sd21.py]()

## Technical Implementation

The Add Control Tool works by mapping the weights from a standard Stable Diffusion model to the ControlNet architecture. The core of this process is identifying which parameters should be copied directly and which need to be modified for the control mechanisms.

### Weight Mapping Process

```mermaid
flowchart TD
    A["Load Input SD Model"] --> B["Create Empty ControlNet Model"]
    B --> C{"For each parameter\nin ControlNet model"}
    C --> D{"Is it a control\nparameter?"}
    
    D -->|"Yes"| E["Find corresponding SD parameter\nby replacing 'control_' with 'model.diffusion_'"]
    D -->|"No"| F["Use parameter name directly"]
    
    E --> G{"Parameter exists\nin SD model?"}
    F --> G
    
    G -->|"Yes"| H["Copy weight from SD model"]
    G -->|"No"| I["Keep initialized weight\nand log as newly added"]
    
    H --> J["Store in target dictionary"]
    I --> J
    
    J --> K["Load weights into ControlNet model"]
    K --> L["Save to output path"]
```

The key function that enables this mapping is `get_node_name()`, which identifies whether a parameter belongs to the control components by checking if its name starts with the prefix 'control_':

Sources: [tool_add_control.py:18-24](), [tool_add_control_sd21.py:18-24]()

### Weight Classification and Handling

The tool categorizes parameters into two types:

1. **Control parameters**: Parameters with names starting with 'control_'. These correspond to the trainable copy components of ControlNet. 
   - For these parameters, the tool looks for weights in the original SD model by replacing 'control_' with 'model.diffusion_'

2. **Standard parameters**: Parameters that don't start with 'control_'. 
   - These are copied directly from the same-named parameters in the original SD model

When no matching parameter exists in the original SD model (which happens for newly added control-specific components), the tool keeps the initialized values and logs these parameters.

Sources: [tool_add_control.py:35-46](), [tool_add_control_sd21.py:35-46]()

## Usage Instructions

### For Stable Diffusion 1.5

```bash
python tool_add_control.py path/to/sd_v1-5.ckpt path/to/output_model.ckpt
```

### For Stable Diffusion 2.1

```bash
python tool_add_control_sd21.py path/to/sd_v2-1.ckpt path/to/output_model.ckpt
```

The tool validates input arguments and performs checks to ensure:
- The input model exists
- The output filename doesn't already exist
- The output path is valid

Sources: [tool_add_control.py:1-11](), [tool_add_control_sd21.py:1-11]()

## Model Architecture

The Add Control Tool uses YAML configuration files to define the ControlNet architecture. Different configurations are used for different Stable Diffusion versions:

- SD 1.5: Uses `models/cldm_v15.yaml` (not shown in the provided files)
- SD 2.1: Uses `models/cldm_v21.yaml`

The configuration defines the structure of the ControlNet model, including:
- The main ControlLDM model parameters
- The control stage configuration (ControlNet)
- The UNet configuration (ControlledUnetModel)
- First stage config (AutoencoderKL)
- Conditioning stage config (FrozenOpenCLIPEmbedder for SD 2.1)

```mermaid
classDiagram
    class ControlLDM {
        +first_stage_key: "jpg"
        +cond_stage_key: "txt"
        +control_key: "hint"
        +only_mid_control: Boolean
    }
    
    class ControlNet {
        +hint_channels: Integer
        +in_channels: Integer
        +model_channels: Integer
    }
    
    class ControlledUnetModel {
        +in_channels: Integer
        +out_channels: Integer
        +model_channels: Integer
    }
    
    class AutoencoderKL {
        +embed_dim: Integer
    }
    
    class FrozenOpenCLIPEmbedder {
        +freeze: Boolean
        +layer: String
    }
    
    ControlLDM --> ControlNet: control_stage_config
    ControlLDM --> ControlledUnetModel: unet_config
    ControlLDM --> AutoencoderKL: first_stage_config
    ControlLDM --> FrozenOpenCLIPEmbedder: cond_stage_config
```

Sources: [models/cldm_v21.yaml]()

## Integration with Training Workflow

The model produced by the Add Control Tool is typically used as the starting point for training specialized ControlNet models. The `tutorial_train_sd21.py` file demonstrates how to use the output of the Add Control Tool as the basis for training:

```python
resume_path = './models/control_sd21_ini.ckpt'  # Output from Add Control Tool
model = create_model('./models/cldm_v21.yaml').cpu()
model.load_state_dict(load_state_dict(resume_path, location='cpu'))
```

Key training parameters include:
- `sd_locked`: Whether the original SD weights should be locked during training
- `only_mid_control`: Whether to apply control only to the middle UNet blocks
- `learning_rate`: The training learning rate

Sources: [tutorial_train_sd21.py:11-16](), [tutorial_train_sd21.py:19-24]()

## Internal Weight Mapping Details

The weight mapping process is the core functionality of the Add Control Tool. Here's a detailed breakdown of how it works:

1. Create an empty ControlNet model using the appropriate configuration
2. Load the pretrained Stable Diffusion weights
3. Extract the state dictionary if the loaded weights contain a 'state_dict' key
4. Create an empty target dictionary for the new weights
5. For each parameter in the ControlNet model:
   - Check if it's a control parameter (starts with 'control_')
   - For control parameters, convert the name by replacing 'control_' with 'model.diffusion_'
   - For non-control parameters, use the name directly
   - If the corresponding parameter exists in the SD model, copy its weights
   - Otherwise, keep the initialized values and log it as newly added
6. Load the target dictionary into the ControlNet model
7. Save the model to the output path

This technique ensures that the original SD capabilities are preserved while adding the control mechanisms needed for ControlNet functionality.

Sources: [tool_add_control.py:27-50](), [tool_add_control_sd21.py:27-50]()

## Summary

The Add Control Tool provides an essential bridge between standard Stable Diffusion models and ControlNet. By initializing ControlNet models from existing SD checkpoints, it enables:

1. Preservation of the original image generation capabilities
2. Addition of control-specific parameters for conditional generation
3. Creation of base models that can be fine-tuned for specific control signals
4. Support for both SD 1.5 and SD 2.1 model architectures

This tool is typically the first step in the ControlNet model creation process, followed by specialized training for specific control signals like edges, depth, pose, etc.