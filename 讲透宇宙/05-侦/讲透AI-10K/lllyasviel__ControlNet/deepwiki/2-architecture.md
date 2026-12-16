<!-- source: DeepWiki mcp.deepwiki.com · repo lllyasviel/ControlNet · page 2 Architecture · fetched 2026-11-19 -->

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

