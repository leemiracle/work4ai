<!-- source: DeepWiki mcp.deepwiki.com · repo lllyasviel/ControlNet · page 3 Annotators · fetched 2026-11-19 -->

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

