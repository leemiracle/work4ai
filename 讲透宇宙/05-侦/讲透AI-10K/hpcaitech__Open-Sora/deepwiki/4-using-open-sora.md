<!-- source: DeepWiki mcp.deepwiki.com · repo hpcaitech/Open-Sora · page 4 Using Open-Sora · fetched 2026-11-19 -->

# Using Open-Sora

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/report_03.md](docs/report_03.md)
- [gradio/app.py](gradio/app.py)
- [opensora/datasets/aspect.py](opensora/datasets/aspect.py)

</details>



This guide provides a comprehensive overview of how to use Open-Sora for video generation. Open-Sora is an open-source project designed to efficiently produce high-quality videos from text prompts, reference images, or a combination of both. This document focuses on practical usage, covering different generation modes, configuration options, and typical workflows.

For installation and setup instructions, see [Installation and Setup](#3). For details about the architecture and individual components, see [Architecture](#2).

## Generation Modes Overview

Open-Sora supports several generation modes to accommodate different creative needs:

```mermaid
flowchart LR
    subgraph "Input Methods"
        TextPrompt["Text Prompt"]
        ImageRef["Reference Image"]
    end
    
    subgraph "Generation Modes"
        T2V["Text-to-Video"]
        I2V["Image-to-Video"]
        T2I["Text-to-Image"]
    end
    
    subgraph "Output"
        VideoOut["Generated Video"]
        ImageOut["Generated Image"]
    end
    
    TextPrompt --> T2V
    TextPrompt --> T2I
    ImageRef --> I2V
    TextPrompt & ImageRef --> I2V
    
    T2V --> VideoOut
    I2V --> VideoOut
    T2I --> ImageOut
```

Sources: [README.md:95-243](), [gradio/app.py:218-247]()

### Text-to-Video Generation

Text-to-video is the core mode that transforms text descriptions into video sequences. The model interprets your prompt and generates corresponding visual content with temporal coherence.

### Image-to-Video Generation

Image-to-video animates a still image based on your text prompt, creating motion while preserving the key visual elements of the reference image.

### Text-to-Image Generation

While primarily a video generation model, Open-Sora can also create static images from text prompts, functioning similarly to text-to-image models.

## User Interface Options

Open-Sora provides two main interfaces for generating videos:

1. **Gradio Web Interface**: A user-friendly graphical interface for configuring and generating videos. For detailed usage, see [Gradio Web Interface](#4.1).

2. **Command-Line Interface**: For programmatic or batch generation of videos. For detailed usage, see [Command-Line Inference](#4.2).

## Basic Generation Workflow

The typical workflow for generating videos with Open-Sora follows these steps:

```mermaid
flowchart TD
    Start["Start"] --> InputType{"Choose Input Type"}
    
    InputType -->|"Text Only"| TextPrompt["Enter Text Prompt"]
    InputType -->|"Image + Text"| ImgPrompt["Provide Image & Text"]
    
    TextPrompt --> Config["Configure Generation Parameters"]
    ImgPrompt --> Config
    
    Config --> GenType{"Choose Generation Type"}
    
    GenType -->|"Text-to-Video"| T2V["Run T2V Pipeline"]
    GenType -->|"Image-to-Video"| I2V["Run I2V Pipeline"]
    GenType -->|"Text-to-Image"| T2I["Run T2I Pipeline"]
    
    T2V --> Process["Processing:
    1. Text Encoding
    2. Diffusion Sampling
    3. Latent Decoding"]
    I2V --> Process
    T2I --> Process
    
    Process --> Result["Generated Video/Image"]
    Result --> Save["Save Output"]
    Save --> End["End"]
```

Sources: [gradio/app.py:220-496]()

## Core Generation Parameters

When using Open-Sora, several key parameters control the generation process:

| Parameter Category | Description | Options |
|-------------------|-------------|---------|
| Resolution | Video pixel dimensions | 360p, 720p |
| Aspect Ratio | Video width-to-height ratio | 9:16, 16:9, 3:4, 4:3, 1:1 |
| Length | Video duration in frames | 1 (image), 49, 65, 81, 97, 113 |
| Sampling Steps | Diffusion sampling iterations | 1-200 (default: 30) |
| CFG Scale | Classifier-free guidance strength | 0.0-10.0 (default: 7.0) |
| Motion Strength | Control of movement intensity | very low, low, fair, high, very high, extremely high |
| Aesthetic Score | Visual quality emphasis | terrible, very poor, poor, fair, good, very good, excellent |
| Camera Motion | Specific camera movement | none, pan right, pan left, tilt up, tilt down, zoom in, zoom out, static |
| FPS | Frames per second | 1-60 (default: 24) |
| Seed | Random seed for reproducibility | 1-2048 |

Sources: [gradio/app.py:621-693](), [opensora/datasets/aspect.py:4-14]()

### Resolution and Aspect Ratio

Open-Sora supports various resolutions and aspect ratios. The resolution parameter determines the overall quality, while the aspect ratio controls the shape of the output.

```mermaid
flowchart LR
    subgraph "Resolution Options"
        R360["360p"]
        R720["720p"]
    end
    
    subgraph "Aspect Ratio Options"
        AR1["9:16 - Portrait"]
        AR2["16:9 - Landscape"]
        AR3["3:4 - Portrait"]
        AR4["4:3 - Landscape"]
        AR5["1:1 - Square"]
    end
    
    subgraph "Resulting Dimensions"
        D1["(h×w) Pixel Dimensions
        Calculated Based on 
        Resolution & Aspect Ratio"]
    end
    
    R360 & AR1 --> D1
    R720 & AR2 --> D1
```

Sources: [opensora/datasets/aspect.py:1-151]()

The actual height and width in pixels are determined by combining the resolution setting with the aspect ratio. For example, 720p with a 16:9 aspect ratio results in a video of approximately 720×1280 pixels.

## Advanced Configuration Options

### Motion and Aesthetic Control

Open-Sora provides fine-grained control over the motion dynamics and aesthetic quality:

```mermaid
flowchart TD
    subgraph "Input Parameters"
        P1["Motion Strength Setting"]
        P2["Aesthetic Score Setting"]
        P3["Camera Motion Selection"]
    end
    
    subgraph "Prompt Processing"
        PP["Append to Original Prompt:
        'motion score: X, 
        aesthetic score: Y,
        camera motion: Z'"]
    end
    
    subgraph "Generation Impact"
        G1["Video Movement Intensity"]
        G2["Visual Quality Priority"]
        G3["Camera Behavior Pattern"]
    end
    
    P1 --> PP
    P2 --> PP
    P3 --> PP
    
    PP --> G1
    PP --> G2
    PP --> G3
```

Sources: [gradio/app.py:359-379](), [README.md:238-266]()

The motion score, aesthetic score, and camera motion are appended to the text prompt, effectively conditioning the model to generate videos with specific characteristics.

### Prompt Refinement

Open-Sora can leverage OpenAI's GPT models to refine your input prompts, enhancing the generation results:

```mermaid
flowchart LR
    subgraph "Prompt Enhancement"
        OP["Original 
        User Prompt"]
        GPT["OpenAI GPT
        Processing"]
        EP["Enhanced
        Detailed Prompt"]
    end
    
    subgraph "Generation Pipeline"
        EP --> TextEnc["Text
        Encoder"]
        TextEnc --> STDiT["ST-DiT
        Model"]
        STDiT --> VAEDec["VAE
        Decoder"]
        VAEDec --> Out["Output
        Video"]
    end
    
    OP --> GPT
    GPT --> EP
```

Sources: [README.md:256-263](), [gradio/app.py:359-367]()

When prompt refinement is enabled and an OpenAI API key is available, the system will expand your brief prompt into a more detailed description that generally yields better generation results.

## Command-Line Generation Examples

Here are some basic examples of using Open-Sora from the command line:

### Text-to-Video Generation

To generate a video from a text prompt:

```bash
torchrun --nproc_per_node 1 --standalone scripts/diffusion/inference.py configs/diffusion/inference/t2i2v_256px.py --save-dir samples --prompt "raining, sea"
```

### Image-to-Video Generation

To generate a video based on a reference image and a text prompt:

```bash
torchrun --nproc_per_node 1 --standalone scripts/diffusion/inference.py configs/diffusion/inference/256px.py --cond_type i2v_head --prompt "A plump pig wallows in a muddy pond on a rustic farm" --ref assets/texts/i2v.png
```

Sources: [README.md:186-234]()

## Memory Management for Large Generations

When generating high-resolution or long videos, memory management becomes important:

```mermaid
flowchart TD
    subgraph "Memory Optimization Strategies"
        S1["GPU Offloading"]
        S2["Multi-GPU Tensor Parallelism"]
        S3["Multi-GPU Sequence Parallelism"]
    end
    
    subgraph "Use Cases"
        UC1["256px: Single GPU with Offloading"]
        UC2["768px: Multi-GPU with Sequence Parallelism"]
        UC3["Long Videos: Multi-GPU Distribution"]
    end
    
    S1 --> UC1
    S2 & S3 --> UC2
    S3 --> UC3
```

Sources: [README.md:276-282](), [docs/report_03.md:149-161]()

For high-resolution generation (768px and above), using multiple GPUs with sequence parallelism can significantly reduce memory requirements and improve generation speed.

## Tips for Optimal Results

1. **Detailed Prompts**: More detailed and descriptive prompts generally yield better results. Use specific adjectives and describe the scene, lighting, and camera movements.

2. **Motion Control**: Adjust the motion strength based on the desired video - use lower settings for subtle movements and higher settings for dynamic scenes.

3. **Seed Consistency**: Set a specific seed value to make results reproducible or to iterate on specific generation aspects while keeping others constant.

4. **Resolution Selection**: Higher resolutions produce better quality but require more GPU memory. Select based on your hardware capabilities.

5. **Aspect Ratio Choice**: Select an aspect ratio that best suits your content type (landscape for scenery, portrait for character focus, etc.).

Sources: [README.md:235-274]()

## Generation Process Visualization

The following diagram shows the detailed generation process flow with Open-Sora:

```mermaid
flowchart TD
    subgraph "User Inputs"
        TP["Text Prompt"]
        RI["Reference Image (optional)"]
        PM["Generation Parameters"]
    end
    
    subgraph "Preprocessing"
        RF["Refine Prompt (optional)"]
        TS["Text Splitting & Processing"]
        AS["Append Scores & Conditions"]
        IP["Image Processing (if provided)"]
    end
    
    subgraph "Core Generation"
        T5["T5 Text Encoder"]
        LI["Latent Initialization"]
        MS["Apply Mask Strategy"]
        DS["Diffusion Sampling"]
        LD["Latent Decoding"]
    end
    
    subgraph "Post-processing"
        WM["Add Watermark"]
        SV["Save Video"]
    end
    
    TP --> RF
    RF --> TS
    TS --> AS
    RI --> IP
    IP & AS --> T5
    T5 & PM --> LI
    LI --> MS
    MS --> DS
    DS --> LD
    LD --> WM
    WM --> SV
```

Sources: [gradio/app.py:244-496]()

This diagram illustrates the complete flow from user inputs through preprocessing, core generation, and post-processing steps in the Open-Sora generation pipeline.

## Conclusion

Open-Sora provides a flexible and powerful system for generating videos from text and images. By understanding the different generation modes and configuration parameters, users can create a wide variety of high-quality video content for various applications.

For more advanced usage, including custom training and model fine-tuning, refer to the [Training Pipeline](#5) documentation.

---

