<!-- source: DeepWiki mcp.deepwiki.com · repo hpcaitech/Open-Sora · page 7 Advanced Conditioning Techniques · fetched 2026-11-19 -->

# Advanced Conditioning Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/report_01.md](docs/report_01.md)
- [docs/report_02.md](docs/report_02.md)
- [docs/report_03.md](docs/report_03.md)
- [docs/zh_CN/report_v1.md](docs/zh_CN/report_v1.md)
- [gradio/app.py](gradio/app.py)
- [opensora/datasets/video_transforms.py](opensora/datasets/video_transforms.py)

</details>



This page documents the various conditioning methods supported by Open-Sora for controlling video generation. These techniques allow users to guide the model's output beyond basic text prompts, including image-to-video generation, video-to-video editing, and utilizing aesthetic and motion scores. For information about the model architecture itself, see [Architecture](#2), and for training processes, see [Training Pipeline](#5).

## Conditioning Overview

Open-Sora supports multiple conditioning approaches that can dramatically influence the generated content. The system is designed to handle several conditioning signals that guide the diffusion process during sampling.

```mermaid
flowchart TD
    subgraph "Conditioning Signals"
        TextPrompt["Text Prompt"]
        ReferenceImage["Reference Image"]
        ReferenceVideo["Reference Video"]
        AestheticScore["Aesthetic Score"]
        MotionScore["Motion Score"]
        CameraMotion["Camera Motion"]
        Resolution["Resolution & Aspect Ratio"]
    end

    subgraph "Conditioning Processing"
        TextEncoder["T5 Text Encoder"]
        ImageEncoder["Image Processor"]
        VideoEncoder["Video Processor"]
        MaskStrategy["Masking Strategy"]
        ScoreProcessor["Score Processor"]
    end

    subgraph "Generation System"
        STDiT["ST-DiT Model"]
        Scheduler["Diffusion Scheduler"]
        VAE["Video Decoder (VAE)"]
    end

    TextPrompt --> TextEncoder
    ReferenceImage --> ImageEncoder
    ReferenceVideo --> VideoEncoder
    AestheticScore --> ScoreProcessor
    MotionScore --> ScoreProcessor
    CameraMotion --> ScoreProcessor
    Resolution --> STDiT

    TextEncoder --> STDiT
    ImageEncoder --> MaskStrategy
    VideoEncoder --> MaskStrategy
    ScoreProcessor --> TextEncoder
    MaskStrategy --> STDiT

    STDiT --> Scheduler
    Scheduler --> VAE
    VAE --> Output["Generated Video"]
```

Sources: [gradio/app.py:237-461](), [docs/report_02.md:57-71](), [docs/report_03.md:117-129]()

## Text Conditioning

Text conditioning is the most basic form of guidance, where a natural language description is used to specify the desired video content. Open-Sora uses a T5 text encoder to convert text prompts into embedding vectors that guide the diffusion process.

### Text Preprocessing and Enhancement

Text prompts can be processed in multiple ways:

1. **Basic preprocessing**: Cleans and tokenizes text using the T5 tokenizer
2. **Prompt refinement**: Uses OpenAI's API to enhance prompts for better quality outputs
3. **Score embedding**: Automatically appends aesthetic and motion scores to the prompt

```mermaid
flowchart LR
    subgraph "Text Processing Pipeline"
        direction TB
        RawPrompt["Raw Text Prompt"]
        
        subgraph "Prompt Processing"
            Split["Split Prompt"]
            Refine["Refine with GPT (Optional)"]
            AppendScore["Append Scores"]
            T5Process["T5 Preprocessing"]
            Merge["Merge Prompt"]
        end
        
        Embedding["Text Embeddings"]
        Conditioning["Diffusion Conditioning"]
        
        RawPrompt --> Split
        Split --> Refine
        Refine --> AppendScore
        AppendScore --> T5Process
        T5Process --> Merge
        Merge --> Embedding
        Embedding --> Conditioning
    end
```

The text conditioning supports advanced features such as:

- Extending T5 token length from 120 to 200 tokens
- Appending scores and camera motion descriptions
- Dynamic prompt refinement through OpenAI's API

Sources: [gradio/app.py:350-388](), [README.md:256-262](), [docs/report_02.md:25-26]()

## Image Conditioning

Image-to-video generation allows users to animate a still image by providing it as a reference. The system treats the image as the first frame and generates subsequent frames that extend the image into a coherent video.

### Image Conditioning Pipeline

```mermaid
flowchart TD
    subgraph "Image-to-Video Pipeline"
        UploadImage["Upload Reference Image"]
        PrepImage["Prepare Image"]
        MaskSetup["Setup Mask Strategy '0'"]
        EncodedLatent["Encoded Latent"]
        MaskedLatent["Masked Latent"]
        Diffusion["Diffusion Process"]
        DecodedVideo["Decoded Video"]
        
        UploadImage --> PrepImage
        PrepImage --> EncodedLatent
        EncodedLatent --> MaskedLatent
        MaskSetup --> MaskedLatent
        MaskedLatent --> Diffusion
        Diffusion --> DecodedVideo
    end
```

When an image is provided as conditioning, a special masking strategy is applied where the first frame (index 0) is unmasked and preserved during the diffusion process. This ensures the generated video starts from the provided image.

Sources: [gradio/app.py:296-298](), [docs/report_02.md:57-67]()

## Video Conditioning

Video conditioning supports tasks like video extension and video-to-video editing. Similar to image conditioning, it uses masking strategies to preserve portions of the input video.

### Video Conditioning Methods

- **Video extension**: Generates additional frames that continue from an existing video
- **Video-to-video editing**: Modifies an existing video while preserving certain aspects
- **Connecting videos**: Creates transitions between different video clips

The implementation involves more complex masking strategies where multiple frames can be preserved at different positions.

Sources: [docs/report_02.md:58-71](), [README.md:94-95](), [README.md:220-236]()

## Masking Strategies

Masking is a key technique that enables Open-Sora to support various conditioning types. By selectively masking portions of the latent space, the model can preserve certain parts of the input while generating new content for the masked regions.

### Mask Strategies for Different Conditioning Types

```mermaid
flowchart TD
    subgraph "Mask Strategy Implementation"
        CondType["Conditioning Type"]
        TextOnly["Text-to-Video"]
        ImageCond["Image-to-Video"]
        VideoCond["Video-to-Video"]
        
        MaskNone["No Mask (None)"]
        MaskFirst["Mask '0' (First Frame)"]
        MaskComplex["Complex Mask Strategy"]
        
        ApplyMask["Apply Mask to Latents"]
        Diffusion["Diffusion Process"]
        
        CondType -->|"Text only"| TextOnly
        CondType -->|"With reference image"| ImageCond
        CondType -->|"With reference video"| VideoCond
        
        TextOnly --> MaskNone
        ImageCond --> MaskFirst
        VideoCond --> MaskComplex
        
        MaskNone --> ApplyMask
        MaskFirst --> ApplyMask
        MaskComplex --> ApplyMask
        
        ApplyMask --> Diffusion
    end
```

The masking strategy is represented as a string format that indicates which frames should be unmasked (preserved) during diffusion. For example, a mask strategy of "0" means the first frame is preserved.

### Mask Configuration Format

Masking strategies in Open-Sora follow a flexible configuration format that allows for precise control over which frames are preserved:

```
[start1:end1:stride1],[start2:end2:stride2],...
```

Where:
- `start`: Starting frame index
- `end`: Ending frame index (exclusive)
- `stride`: Step size between frames

For example:
- `0` preserves only the first frame (image-to-video)
- `0:5` preserves the first 5 frames
- `0:10:2` preserves frames 0, 2, 4, 6, 8
- `0,20:25` preserves frame 0 and frames 20 through 24

This flexible mechanism allows for advanced techniques like keyframe-based generation and video editing.

Sources: [gradio/app.py:286-301](), [docs/report_02.md:57-71](), [docs/report_02.md:57-71]()

## Score-Based Conditioning

Open-Sora incorporates score-based conditioning to provide additional control over the generated content. These scores are appended to the text prompt during processing.

### Aesthetic Score Conditioning

Aesthetic scores indicate the desired visual quality of the generated video. The system supports several aesthetic levels:

| Aesthetic Level | Description |
| --------------- | ----------- |
| Terrible | Lowest quality setting |
| Very Poor | Below average quality |
| Poor | Below average quality |
| Fair | Average quality |
| Good | Above average quality |
| Very Good | High quality |
| Excellent | Highest quality setting |

### Motion Score Conditioning

Motion scores control the level of movement in the generated video:

| Motion Level | Description |
| ------------ | ----------- |
| Very Low | Minimal movement |
| Low | Subtle movement |
| Fair | Average movement |
| High | Significant movement |
| Very High | Extensive movement |
| Extremely High | Maximum movement |

These scores are incorporated into the prompt as follows:

```
[Original Caption] aesthetic score: 5.5, motion score: 10, camera motion: pan left.
```

Sources: [gradio/app.py:651-667](), [docs/report_03.md:117-127](), [README.md:241-245]()

## Camera Motion Conditioning

Open-Sora supports specific camera motion styles that can be requested through conditioning:

| Camera Motion | Description |
| ------------- | ----------- |
| Pan Right | Camera moves horizontally to the right |
| Pan Left | Camera moves horizontally to the left |
| Tilt Up | Camera angles upward |
| Tilt Down | Camera angles downward |
| Zoom In | Camera moves closer to the subject |
| Zoom Out | Camera moves away from the subject |
| Static | No camera movement |

Camera motion is detected from video clips during training and can be explicitly requested during inference.

Sources: [gradio/app.py:669-674](), [docs/report_03.md:127-128]()

## Technical Implementation

The implementation of these conditioning techniques involves several key components in the codebase:

### Conditioning Data Flow

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        PrepInputs["Prepare Inputs"]
        LoadModels["Load Models (VAE, T5, STDiT)"]
        ConditionProcess["Process Conditions"]
        MaskGeneration["Generate Masks"]
        Sampling["Diffusion Sampling"]
        Decoding["VAE Decoding"]
        SaveOutput["Save Output"]
        
        PrepInputs --> LoadModels
        LoadModels --> ConditionProcess
        ConditionProcess --> MaskGeneration
        MaskGeneration --> Sampling
        Sampling --> Decoding
        Decoding --> SaveOutput
    end
    
    subgraph "Condition Processing Functions"
        TextPrep["text_preprocessing()"]
        ExtractJSON["extract_json_from_prompts()"]
        CollectRefs["collect_references_batch()"]
        PrepRefMask["prep_ref_and_mask()"]
        SplitPrompt["split_prompt()"]
        RefinePrompt["refine_prompts_by_openai()"]
        AppendScore["append_score_to_prompts()"]
        MergePrompt["merge_prompt()"]
    end
    
    ConditionProcess --> TextPrep
    ConditionProcess --> ExtractJSON
    ConditionProcess --> CollectRefs
    ConditionProcess --> PrepRefMask
    ConditionProcess --> SplitPrompt
    ConditionProcess --> RefinePrompt
    ConditionProcess --> AppendScore
    ConditionProcess --> MergePrompt
```

The key components for implementing conditioning include:

1. **Text Encoder**: Processes text prompts using the T5 model
2. **Reference Processing**: Handles reference images or videos
3. **Mask Application**: Applies masking strategies to the latent representation
4. **Scheduler**: Controls the diffusion process using the conditioning signals

Sources: [gradio/app.py:220-497]()

## Extending Conditioning Capabilities

Implementing custom conditioning approaches in Open-Sora involves:

1. Defining the conditioning type in the configuration
2. Implementing the appropriate masking strategy
3. Processing the conditioning signal (e.g., reference image)
4. Applying the conditioning during the diffusion process

This extensible framework allows researchers to experiment with new conditioning approaches.

In practice, users can combine multiple conditioning techniques (text, image, scores) to achieve fine-grained control over the generated content.

Sources: [README.md:236-274](), [docs/report_02.md:57-71](), [docs/report_03.md:117-129]()