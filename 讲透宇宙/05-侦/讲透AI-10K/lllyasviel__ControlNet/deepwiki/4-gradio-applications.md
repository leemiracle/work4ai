<!-- source: DeepWiki mcp.deepwiki.com · repo lllyasviel/ControlNet · page 4 Gradio Applications · fetched 2026-11-19 -->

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

