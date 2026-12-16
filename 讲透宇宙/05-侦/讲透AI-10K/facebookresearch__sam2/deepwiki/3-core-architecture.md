<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/sam2 · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sam2/modeling/sam2_base.py](sam2/modeling/sam2_base.py)

</details>



This document describes the core architecture of SAM2 (Segment Anything Model 2), focusing on the fundamental components and their relationships. It explains how these components interact to perform image and video segmentation tasks. For specific information about using SAM2 for image segmentation, see [Using SAM2 for Image Segmentation](#5), and for video segmentation, see [Using SAM2 for Video Segmentation](#6).

## Overview

SAM2 represents a significant advancement in visual segmentation by unifying image and video segmentation into a single architecture. The system treats images as single-frame videos, allowing for a cohesive design that handles both media types efficiently. The core architecture consists of a base model (`SAM2Base`) that supports both modalities, with predictor interfaces tailored for images (`SAM2ImagePredictor`) and videos (`SAM2VideoPredictor`).

### High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph "Core Model"
        SAM2Base["SAM2Base"]
        ImageEncoder["Image Encoder"]
        MemoryAttention["Memory Attention"]
        MemoryEncoder["Memory Encoder"]
        SAMPromptEncoder["SAM Prompt Encoder"]
        SAMMaskDecoder["SAM Mask Decoder"]
        
        SAM2Base --> ImageEncoder
        SAM2Base --> MemoryAttention
        SAM2Base --> MemoryEncoder
        SAM2Base --> SAMPromptEncoder
        SAM2Base --> SAMMaskDecoder
    end
    
    subgraph "Predictor Interfaces"
        ImagePredictor["SAM2ImagePredictor"]
        VideoPredictor["SAM2VideoPredictor"]
        VideoOptimized["SAM2VideoPredictorVOS"]
        
        SAM2Base <--> ImagePredictor
        SAM2Base <--> VideoPredictor
        VideoPredictor --> VideoOptimized
    end
    
    subgraph "User Interfaces"
        UserPrompts["User Prompts\n(Points/Boxes/Masks)"]
        InputMedia["Input Images/Videos"]
        OutputMasks["Output Segmentation Masks"]
        
        UserPrompts --> ImagePredictor
        UserPrompts --> VideoPredictor
        InputMedia --> ImagePredictor
        InputMedia --> VideoPredictor
        ImagePredictor --> OutputMasks
        VideoPredictor --> OutputMasks
    end
```

Sources: [README.md:1-225]()

## SAM2Base Model

The `SAM2Base` class is the foundational component of the SAM2 system. It implements the core model architecture that supports both image and video segmentation tasks.

### Model Components

```mermaid
classDiagram
    class SAM2Base {
        +image_encoder: Image backbone
        +memory_attention: Cross-attention mechanism
        +memory_encoder: Encodes masks to memory
        +sam_prompt_encoder: Processes user prompts
        +sam_mask_decoder: Generates segmentation masks
        +forward_image() : Process image batch
        +track_step() : Process video frame
        -_prepare_memory_conditioned_features()
        -_forward_sam_heads()
        -_encode_new_memory()
    }
    
    SAM2Base *-- "1" ImageEncoder : processes images
    SAM2Base *-- "1" MemoryAttention : conditions features
    SAM2Base *-- "1" MemoryEncoder : creates memory
    SAM2Base *-- "1" PromptEncoder : handles prompts
    SAM2Base *-- "1" MaskDecoder : generates masks
```

Sources: [sam2/modeling/sam2_base.py:22-196]()

The model consists of five primary components:

1. **Image Encoder**: Processes input images to extract visual features. For videos, this processes each frame.

2. **Memory Attention**: Conditions the current frame's visual features with memories from previous frames using a cross-attention mechanism. This critical component enables object tracking in videos.

3. **Memory Encoder**: Encodes predictions from previous frames into memory features for future use. This creates a memory bank that helps maintain temporal consistency.

4. **SAM Prompt Encoder**: Processes user prompts (points, boxes, or masks) for guided segmentation. These prompts provide the user interface for interactive segmentation.

5. **SAM Mask Decoder**: Generates the final mask outputs based on the conditioned features and prompt embeddings.

Sources: [sam2/modeling/sam2_base.py:97-196]()

## Data Flow

The data flow through SAM2 differs between image and video segmentation, though they share common components.

### Image Segmentation Data Flow

```mermaid
flowchart LR
    I_Image["Input Image"] --> I_ImageEncoder["Image Encoder"]
    I_Prompts["User Prompts"] --> I_PromptEncoder["SAM Prompt Encoder"]
    I_ImageEncoder --> I_Features["Image Features"]
    I_PromptEncoder --> I_PromptEmbeddings["Prompt Embeddings"]
    I_Features --> I_MaskDecoder["SAM Mask Decoder"]
    I_PromptEmbeddings --> I_MaskDecoder
    I_MaskDecoder --> I_Masks["Output Masks"]
```

For image segmentation:

1. The input image is processed by the Image Encoder to extract visual features
2. User prompts (points, boxes, or masks) are processed by the SAM Prompt Encoder
3. The SAM Mask Decoder combines the image features and prompt embeddings to generate masks
4. The system outputs the predicted masks (low-resolution and high-resolution)

Sources: [sam2/modeling/sam2_base.py:467-479](), [sam2/modeling/sam2_base.py:257-413]()

### Video Segmentation Data Flow

```mermaid
flowchart TB
    V_CondFrame["Conditioning Frame"] --> V_ImageEncoder1["Image Encoder"]
    V_Prompts["User Prompts"] --> V_PromptEncoder["SAM Prompt Encoder"]
    V_ImageEncoder1 --> V_Features1["Image Features"]
    V_PromptEncoder --> V_PromptEmbeddings["Prompt Embeddings"]
    V_Features1 --> V_MaskDecoder1["SAM Mask Decoder"]
    V_PromptEmbeddings --> V_MaskDecoder1
    V_MaskDecoder1 --> V_Masks1["First Frame Masks"]
    V_Masks1 --> V_MemoryEncoder["Memory Encoder"]
    V_Features1 --> V_MemoryEncoder
    V_MemoryEncoder --> V_Memory["Memory Store"]
    
    V_NextFrame["Subsequent Frame"] --> V_ImageEncoder2["Image Encoder"]
    V_ImageEncoder2 --> V_Features2["Image Features"]
    V_Memory --> V_MemAttention["Memory Attention"]
    V_Features2 --> V_MemAttention
    V_MemAttention --> V_CondFeatures["Conditioned Features"]
    V_CondFeatures --> V_MaskDecoder2["SAM Mask Decoder"]
    V_MaskDecoder2 --> V_Masks2["Next Frame Masks"]
    V_Masks2 --> V_MemoryEncoder2["Memory Encoder"]
    V_Features2 --> V_MemoryEncoder2
    V_MemoryEncoder2 --> V_Memory
```

For video segmentation:

1. For the first frame (conditioning frame):
   - The system processes it similarly to image segmentation
   - The predicted masks are encoded by the Memory Encoder into memory features

2. For subsequent frames:
   - The current frame's features are conditioned with memory from previous frames using Memory Attention
   - The conditioned features are processed by the SAM Mask Decoder to generate masks
   - The new predictions are encoded into memory for future frames

Sources: [sam2/modeling/sam2_base.py:814-879](), [sam2/modeling/sam2_base.py:497-676](), [sam2/modeling/sam2_base.py:678-726]()

## Memory and Attention Mechanisms

A key innovation in SAM2 is its memory-based approach for video segmentation. This allows it to track objects across frames by conditioning the current frame's features with memories from previous frames.

### Memory Encoding

The memory encoding process takes the current frame's features and predictions and encodes them into memory for future use:

```mermaid
flowchart LR
    ME_Features["Image Features"] --> ME_MemEncoder["Memory Encoder"]
    ME_Masks["Predicted Masks"] --> ME_MemEncoder
    ME_ObjScore["Object Score Logits"] --> ME_MemEncoder
    ME_MemEncoder --> ME_MemFeatures["Memory Features"]
    ME_MemEncoder --> ME_MemPosEnc["Memory Positional Encoding"]
    ME_MemFeatures --> ME_Store["Memory Store"]
    ME_MemPosEnc --> ME_Store
```

This process is implemented in the `_encode_new_memory` method [sam2/modeling/sam2_base.py:678-726]().

Key aspects of the memory encoding include:
- Applying sigmoid to mask logits to normalize them to the range (0, 1)
- Optionally binarizing masks from points for clearer memory representation
- Encoding object presence information to handle occlusions 
- Storing both spatial memory features and positional encodings

### Memory Attention

When processing a new frame, SAM2 uses Memory Attention to condition the current frame's features with memory from previous frames:

```mermaid
flowchart TD
    subgraph "Memory Bank"
        MB_CondFrames["Conditioning Frames"]
        MB_RecentFrames["Recent Frames"]
        MB_ObjPointers["Object Pointers"]
    end
    
    MA_CurrFeatures["Current Frame Features"] --> MA_MemAttention["Memory Attention"]
    MB_CondFrames --> MA_MemAttention
    MB_RecentFrames --> MA_MemAttention
    MB_ObjPointers --> MA_MemAttention
    MA_MemAttention --> MA_CondFeatures["Conditioned Features"]
    MA_CondFeatures --> MA_MaskDecoder["SAM Mask Decoder"]
```

This process is implemented in the `_prepare_memory_conditioned_features` method [sam2/modeling/sam2_base.py:497-676]().

Key aspects of the memory attention include:
- Retrieving memories from conditioning frames and recent frames
- Incorporating object pointers to maintain object identity
- Applying temporal positional encoding to represent frame relationships
- Supporting both forward and backward tracking

Sources: [sam2/modeling/sam2_base.py:132-142](), [sam2/modeling/sam2_base.py:145-152]()

## Key Processing Methods

The SAM2Base class implements several key methods for processing images and videos:

### forward_image

The `forward_image` method processes an input image batch and extracts features:

```python
def forward_image(self, img_batch: torch.Tensor):
    backbone_out = self.image_encoder(img_batch)
    if self.use_high_res_features_in_sam:
        # precompute projected level 0 and level 1 features
        backbone_out["backbone_fpn"][0] = self.sam_mask_decoder.conv_s0(
            backbone_out["backbone_fpn"][0]
        )
        backbone_out["backbone_fpn"][1] = self.sam_mask_decoder.conv_s1(
            backbone_out["backbone_fpn"][1]
        )
    return backbone_out
```

Source: [sam2/modeling/sam2_base.py:467-479]()

### track_step

The `track_step` method is the core processing function for video frames:

1. It conditions the current frame's features with memory from previous frames
2. Applies the SAM prompt encoder and mask decoder to generate masks
3. Encodes the predictions into memory for future frames

Source: [sam2/modeling/sam2_base.py:814-879]()

### _forward_sam_heads

The `_forward_sam_heads` method handles the actual segmentation prediction:

1. It processes point prompts, box prompts, and mask prompts
2. Combines them with image features through the SAM prompt encoder
3. Uses the SAM mask decoder to generate mask predictions
4. Extracts object pointers for cross-frame reference

Source: [sam2/modeling/sam2_base.py:257-413]()

## Interaction Sequence

The following sequence diagram illustrates how components interact during a tracking step:

```mermaid
sequenceDiagram
    participant User
    participant SAM2VideoPredictor
    participant SAM2Base
    participant ImageEncoder
    participant MemoryAttention
    participant SAMPromptEncoder
    participant SAMMaskDecoder
    participant MemoryEncoder
    
    User->>SAM2VideoPredictor: add_new_points_or_box(state, prompts)
    SAM2VideoPredictor->>SAM2Base: track_step(frame_idx, ...)
    SAM2Base->>ImageEncoder: forward_image(frame)
    ImageEncoder-->>SAM2Base: backbone_out
    
    SAM2Base->>MemoryAttention: _prepare_memory_conditioned_features()
    MemoryAttention-->>SAM2Base: conditioned_features
    
    SAM2Base->>SAMPromptEncoder: Process prompts
    SAMPromptEncoder-->>SAM2Base: prompt_embeddings
    
    SAM2Base->>SAMMaskDecoder: _forward_sam_heads()
    SAMMaskDecoder-->>SAM2Base: masks, ious, obj_ptr
    
    SAM2Base->>MemoryEncoder: _encode_new_memory()
    MemoryEncoder-->>SAM2Base: memory_features
    
    SAM2Base-->>SAM2VideoPredictor: current_out
    SAM2VideoPredictor-->>User: frame_idx, object_ids, masks
```

Source: [sam2/modeling/sam2_base.py:814-879]()

## Configuration Options

The SAM2Base model includes numerous configuration options to control its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_maskmem` | Number of memory frames to use | 7 (1 conditioning + 6 previous) |
| `sigmoid_scale_for_mem_enc` | Scale factor for mask sigmoid probability | 1.0 |
| `sigmoid_bias_for_mem_enc` | Bias factor for mask sigmoid probability | 0.0 |
| `max_cond_frames_in_attn` | Maximum number of conditioning frames in attention | -1 (no limit) |
| `use_high_res_features_in_sam` | Whether to use high-resolution feature maps | False |
| `multimask_output_in_sam` | Whether to output multiple masks for first click | False |
| `memory_temporal_stride_for_eval` | Memory bank's temporal stride during evaluation | 1 |
| `use_obj_ptrs_in_encoder` | Whether to use object pointers from other frames | False |

Source: [sam2/modeling/sam2_base.py:22-196]()

## Summary

The SAM2 core architecture provides a unified framework for both image and video segmentation with several key characteristics:

1. **Unified Design**: The SAM2Base model serves as the foundation for both image and video processing, with video functionality extending image capabilities.

2. **Memory Mechanism**: For video segmentation, a sophisticated memory system enables tracking objects across frames by:
   - Encoding predicted masks into memory features
   - Conditioning current frames with past information through attention
   - Using object pointers to maintain object identity

3. **Flexible Prompting**: Support for different types of user prompts (points, boxes, or masks) enables interactive segmentation.

4. **Adaptable Output**: Options for single or multiple mask outputs with IoU predictions provide flexibility for different use cases.

The architecture is highly configurable with numerous parameters to control aspects like memory usage, multi-mask output, and optimization techniques.

For more detailed information about the SAM2Base model and its specific components, see [SAM2Base Model](#3.1) and [Memory and Attention Mechanisms](#3.2).

Sources: [sam2/modeling/sam2_base.py:22-910](), [README.md:1-225]()

---

