<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/Open-Sora-Plan · page 6 Inference System · fetched 2026-11-19 -->

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/serve/gradio_utils.py](opensora/serve/gradio_utils.py)
- [opensora/serve/gradio_web_server.py](opensora/serve/gradio_web_server.py)

</details>



The Inference System in Open-Sora-Plan is responsible for generating high-quality videos from text prompts or images using the trained diffusion models. This document details the architecture, components, and usage of the inference pipeline that enables video generation. For information about the training process, see [Training System](#5).

## 1. Overview

The Inference System provides a complete pipeline for converting text prompts or input images into coherent, high-quality videos. It orchestrates multiple components including text encoding, prompt refinement, diffusion sampling, and video decoding to produce the final output.

```mermaid
flowchart TD
    subgraph "Inference System"
        direction LR
        TP["Text Prompt"] --> PR["Prompt Refiner"]
        PR --> TE["Text Encoder"]
        TE --> TE_E["Text Embeddings"]
        TE_E --> DM["Diffusion Model"]
        
        II["Input Image"] --> IP["Image Preprocessing"]
        IP --> VAE_E["VAE Encoder"]
        VAE_E --> LR1["Latent Representation"]
        LR1 --> DM
        
        DM --> LR2["Latent Representation"]
        LR2 --> VAE_D["VAE Decoder"]
        VAE_D --> GV["Generated Video"]
        
        GV --> VE["Video Enhancement"]
        VE --> FV["Final Video"]
    end
```

Sources: [opensora/serve/gradio_web_server.py:21-152]()

## 2. Key Components

### 2.1 Pipeline Initialization

The inference pipeline is initialized using the `prepare_pipeline` function which sets up all necessary components for video generation:

```mermaid
classDiagram
    class inference_pipeline {
        +load_models()
        +setup_scheduler()
        +configure_parameters()
        +prepare_prompt_processing()
    }
    
    class Pipeline {
        +__call__(prompt, negative_prompt, num_frames, etc)
        +encode_prompt()
        +sample_latents()
        +decode_latents()
    }
    
    class OpenSoraCaptionRefiner {
        +get_refiner_output(prompt)
        +process_prompt()
    }
    
    class VEnhancer {
        +enhance_a_video(videos, prompt, scale, fps, steps)
    }
    
    inference_pipeline -- Pipeline : initializes
    Pipeline -- OpenSoraCaptionRefiner : may use
    Pipeline -- VEnhancer : may use for post-processing
```

Sources: [opensora/serve/gradio_web_server.py:196-200]()

### 2.2 Generation Function

The main `generate` function encapsulates the video generation process:

1. Seeds the random number generator for reproducibility
2. Applies prompt refinement if enabled
3. Calls the pipeline with appropriate parameters
4. Applies optional video enhancement
5. Saves the output and returns the file path

Sources: [opensora/serve/gradio_web_server.py:22-152]()

## 3. Generation Process

### 3.1 Prompt Processing Flow

```mermaid
flowchart LR
    subgraph "Prompt Processing"
        P["Raw Prompt"] --> |Optional| CR["Caption Refiner"]
        CR --> FP["Formatted Prompt"]
        FP --> PP["Positive Prompt Template"]
        NP["Negative Prompt Template"] --> PL["Pipeline"]
        PP --> PL
    end
```

Sources: [opensora/serve/gradio_web_server.py:45-50](), [opensora/serve/gradio_utils.py:10-17]()

### 3.2 Generation Parameters

The inference system accepts several key parameters that control the generation process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| prompt | Text description of the desired video | (Required) |
| seed | Random seed for reproducibility | 0 |
| num_frames | Number of frames to generate | 29 |
| num_samples | Number of videos to generate in one batch | 1 |
| guidance_scale | Controls adherence to the prompt (higher = more faithful) | 4.5 |
| num_inference_steps | Controls generation quality (higher = better quality) | 25 |
| randomize_seed | Whether to randomize the seed | False |

Sources: [opensora/serve/gradio_web_server.py:24-32]()

## 4. Diffusion Sampling

The core of the inference system is the diffusion sampling process, which iteratively refines latent representations to transform random noise into coherent video content based on the provided prompts.

```mermaid
flowchart TD
    subgraph "Diffusion Sampling Process"
        direction LR
        RNG["Random Number Generator"] --> Noise["Initial Noise"]
        Noise --> |"Iteration 1"| DM1["Diffusion Model Step"]
        TE["Text Embeddings"] --> DM1
        DM1 --> |"Iteration 2"| DM2["Diffusion Model Step"]
        DM2 --> |"..."| DM3["Diffusion Model Step"]
        DM3 --> |"Iteration N"| DMN["Diffusion Model Step"]
        DMN --> LR["Latent Representation"]
        LR --> VAE["VAE Decoder"]
        VAE --> V["Video"]
    end
```

Sources: [opensora/serve/gradio_web_server.py:51-62]()

## 5. Video Enhancement

For generated videos (when `num_frames > 1`), the system can optionally apply video enhancement techniques to improve quality:

```mermaid
flowchart LR
    subgraph "Video Enhancement"
        direction TB
        RV["Raw Video"] --> VE["Video Enhancer"]
        P["Prompt"] --> VE
        GS["Guidance Scale"] --> VE
        FPS["FPS Setting"] --> VE
        S["Steps"] --> VE
        VE --> EV["Enhanced Video"]
    end
```

Sources: [opensora/serve/gradio_web_server.py:63-66](), [opensora/serve/gradio_web_server.py:190-194]()

## 6. Output Handling

Generated outputs are processed differently based on whether they are single images (`num_frames=1`) or videos:

### 6.1 Image Output Processing

For single images, the system:
- Rearranges tensor dimensions to match image format
- Saves images with appropriate naming
- Creates image grids for multiple samples

Sources: [opensora/serve/gradio_web_server.py:66-89]()

### 6.2 Video Output Processing

For videos, the system:
- Saves individual video files for each sample
- Creates video grids for multiple samples
- Sets appropriate quality and FPS parameters

Sources: [opensora/serve/gradio_web_server.py:90-123]()

## 7. Web Interface

The inference system provides a Gradio web interface for easy interaction:

```mermaid
classDiagram
    class GradioBlocks {
        +Markdown components
        +Sliders for parameters
        +Text input for prompt
        +Video output
        +Examples section
    }
    
    class Parameters {
        +seed
        +randomize_seed
        +num_frames
        +num_samples
        +guidance_scale
        +inference_steps
    }
    
    class OutputHandler {
        +Process result
        +Display video
        +Return seed
    }
    
    GradioBlocks -- Parameters : contains
    GradioBlocks -- OutputHandler : uses
    Parameters -- "generate()" : inputs to
    "generate()" -- OutputHandler : outputs to
```

Sources: [opensora/serve/gradio_web_server.py:202-306]()

### 7.1 Interface Components

The web interface consists of:
- Parameter controls (sliders, checkboxes)
- Prompt input field
- Video output display
- Example prompts for demonstration

Sources: [opensora/serve/gradio_web_server.py:208-279]()

### 7.2 Example Prompts

The system includes a variety of example prompts in both English and Chinese to demonstrate the capabilities of the generation system. These examples cover a range of scenarios including animals, landscapes, fantasy scenes, and more.

Sources: [opensora/serve/gradio_utils.py:45-80]()

## 8. Command-Line Arguments

The inference system supports various command-line arguments for customization:

| Argument | Description | Default |
|----------|-------------|---------|
| --model_path | Path to the model | LanguageBind/Open-Sora-Plan-v1.0.0 |
| --version | Model version | v1_3 |
| --caption_refiner | Path to caption refiner model | None |
| --ae | Autoencoder type | CausalVAEModel_4x8x8 |
| --ae_path | Autoencoder path | CausalVAEModel_4x8x8 |
| --text_encoder_name_1 | Primary text encoder | DeepFloyd/t5-v1_1-xxl |
| --text_encoder_name_2 | Secondary text encoder | None |
| --save_img_path | Output directory | ./test_gradio |
| --fps | Output video FPS | 18 |
| --enable_tiling | Enable tiling for large resolutions | False |
| --enhance_video | Path to video enhancement model | None |

Sources: [opensora/serve/gradio_web_server.py:156-180]()

## 9. Usage Examples

### 9.1 Basic Usage

To generate a video from a text prompt:

1. Provide a text prompt describing the desired video
2. Set parameters such as number of frames, guidance scale, etc.
3. Run the generation process
4. View and save the output video

### 9.2 Advanced Usage

For advanced usage scenarios:

1. Enable prompt refinement for improved text interpretation
2. Apply video enhancement for higher quality outputs
3. Use specific random seeds for reproducible results
4. Generate multiple samples to select the best result

Sources: [opensora/serve/gradio_web_server.py:22-152]()

---

