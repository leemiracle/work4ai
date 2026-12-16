<!-- source: DeepWiki mcp.deepwiki.com · repo google/gemma_pytorch · page 3 Multimodal Capabilities · fetched 2026-11-26 -->

# Multimodal Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/gemma3_model.py](gemma/gemma3_model.py)
- [scripts/run_multimodal.py](scripts/run_multimodal.py)

</details>



This document provides a technical overview of the multimodal capabilities in the Gemma PyTorch implementation. These capabilities allow Gemma models (specifically Gemma 3) to process both text and images as input and generate appropriate textual responses.

For detailed information about the underlying model architecture, see [Model Architecture](#2). For specifics about using multimodal capabilities for inference, see [Multimodal Inference](#4.3).

## Overview

Gemma 3 extends the base language model architecture to handle multimodal inputs through integration with a vision encoder model. The implementation allows for:

- Processing inputs containing a mix of text and images
- Understanding the visual content in images
- Generating text responses that reference or describe image content
- Handling multiple images in a single prompt

The multimodal capabilities are implemented in the `Gemma3ForMultimodalLM` class, which integrates a Siglip vision model with the core Gemma language model architecture.

Sources: [gemma/gemma3_model.py:30-56]()

## Multimodal Architecture

The multimodal architecture combines a vision encoder with the text encoder-decoder, connecting them through projection layers and specialized attention mechanisms.

```mermaid
graph TD
    subgraph "Multimodal Input Handling"
        Input["Multimodal Input\n(Text + Images)"]
        Tokenizer["Tokenizer"]
        ImagePreproc["gemma3_preprocessor"]
        
        Input --> Tokenizer
        Input --> ImagePreproc
    end
    
    subgraph "Gemma3ForMultimodalLM"
        TokenEmbed["text_token_embedder\n(Embedding)"]
        VisionModel["siglip_vision_model\n(SiglipVisionModel)"]
        EmbNorm["mm_soft_embedding_norm\n(RMSNorm)"]
        ImgProj["mm_input_projection\n(Linear)"]
        PopulateEmb["populate_image_embeddings()"]
        GemmaModel["model\n(GemmaModel)"]
        Sampler["sampler\n(Sampler)"]
        
        VisionModel --> EmbNorm
        EmbNorm --> ImgProj
        TokenEmbed --> PopulateEmb
        ImgProj --> PopulateEmb
        PopulateEmb --> GemmaModel
        GemmaModel --> Sampler
    end
    
    Tokenizer --> TokenEmbed
    ImagePreproc --> VisionModel
    
    Sampler --> Output["Generated Text Response"]
```

The main components involved in multimodal processing are:

- **Text Token Embedder**: Transforms text tokens into embeddings 
- **SiglipVisionModel**: Encodes images into embeddings
- **Embedding Norm and Projection**: Normalizes and projects image embeddings to match text embedding dimensions
- **Image Embedding Population**: Replaces image placeholder tokens with actual image embeddings
- **GemmaModel**: Processes the combined text and image embeddings
- **Sampler**: Generates output tokens based on the model's representations

Sources: [gemma/gemma3_model.py:30-56](), [gemma/gemma3_model.py:142-161]()

## Key Components

### Vision Encoder

The vision encoder is implemented using the SiglipVisionModel, which processes images into embeddings that can be integrated with text embeddings:

```mermaid
flowchart LR
    subgraph "Vision Processing"
        Image["Image Input\n(PIL.Image)"] --> Preproc["Image Preprocessing\n(pan_and_scan)"]
        Preproc --> Patches["Image Patches\n(BxNxCxHxW)"]
        Patches --> Flatten["Flatten\n(B*N)xCxHxW"]
        Flatten --> SiglipVision["SiglipVisionModel"]
        SiglipVision --> RawEmb["Image Embeddings"]
        RawEmb --> Norm["mm_soft_embedding_norm"]
        Norm --> Project["mm_input_projection"]
        Project --> ProcessedEmb["Processed Image Embeddings"]
    end
```

The SiglipVisionModel processes images through several steps:
1. Images are preprocessed and converted to tensors
2. The model extracts visual features from the images
3. The output embeddings are normalized and projected to the text dimension space

Sources: [gemma/gemma3_model.py:102-109]()

### Text-Image Integration

The integration of text and image embeddings happens through a specialized mechanism that replaces placeholder tokens with image embeddings:

```mermaid
flowchart LR
    subgraph "Text-Image Integration"
        TextEmb["Text Embeddings"] --> FindPlaceholders["Identify Image\nPlaceholder Tokens"]
        ImgEmb["Image Embeddings"] --> FilterValid["Filter Valid\nImage Embeddings"]
        
        FindPlaceholders --> Replace["Replace Placeholders\nwith Image Embeddings"]
        FilterValid --> Replace
        
        Replace --> CombinedEmb["Combined Text-Image\nEmbeddings"]
    end
```

The integration process:
1. Identifies valid image embeddings using the image presence mask
2. Locates image placeholder tokens in the text sequence
3. Replaces the embeddings at placeholder positions with the corresponding image embeddings

Sources: [gemma/gemma3_model.py:142-161]()

### Specialized Attention Masks

For multimodal inputs, the model creates specialized attention masks to support proper attention patterns between text and image tokens:

```mermaid
flowchart TD
    InputIds["Input Tokens"] --> ImageMask["Identify Image Tokens"]
    InputIds --> CausalMask["Create Causal Mask"]
    
    ImageMask --> Boundary["Detect Image\nBoundaries"]
    Boundary --> NumberBoundary["Number Image\nPatches"]
    
    NumberBoundary --> BiMask["Create Bidirectional\nAttention for Image Tokens"]
    CausalMask --> CombineMask["Combine with\nCausal Mask"]
    BiMask --> CombineMask
    
    CombineMask --> LocalMask["Apply Sliding\nWindow Constraints"]
    
    LocalMask --> FinalMask["Final Attention Mask"]
```

The attention mask creation:
1. Identifies image token positions in the input sequence
2. Creates boundaries for image token patches
3. Establishes bidirectional attention within image patches (allowing tokens within an image to attend to each other)
4. Combines this with the standard causal mask for text generation
5. Applies sliding window constraints for local attention

Sources: [gemma/gemma3_model.py:163-207]()

## Usage and Inference

### Input Format

Multimodal inputs are provided as sequences containing a mix of strings and PIL Image objects. The model processes these inputs through tokenization and image preprocessing:

```python
prompts = [
    [
        "<start_of_turn>user\n",
        image_object,  # A PIL.Image instance
        "Caption this image. <end_of_turn>\n<start_of_turn>model"
    ]
]
```

The input can contain:
- Text segments as strings
- Image objects (PIL.Image instances)
- Multiple images interleaved with text

Sources: [scripts/run_multimodal.py:143-156](), [scripts/run_multimodal.py:178-193]()

### Inference Process

The inference process for multimodal inputs follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Preprocessor as gemma3_preprocessor
    participant Model as Gemma3ForMultimodalLM
    participant VisionModel as SiglipVisionModel
    participant TextModel as GemmaModel
    
    User->>Preprocessor: Provide text+image prompt
    Preprocessor->>Preprocessor: tokenize_raw_input()
    Preprocessor->>Model: tokenized text, processed images
    
    loop Generation Loop
        Model->>VisionModel: Process image patches
        VisionModel-->>Model: Image embeddings
        Model->>Model: Normalize & project embeddings
        Model->>Model: populate_image_embeddings()
        Model->>TextModel: Forward pass with combined embeddings
        TextModel-->>Model: Next token prediction
        Model->>Model: Update token sequence
    end
    
    Model-->>User: Generated text response
```

During inference:
1. The tokenizer processes text and identifies image placeholder positions
2. Images are processed into patches suitable for the vision model
3. The SiglipVisionModel extracts features from images
4. Image embeddings are normalized and projected to match text dimensions
5. The model integrates image embeddings with text embeddings
6. Generation proceeds through the standard autoregressive process

Sources: [gemma/gemma3_model.py:209-313]()

## Example Use Cases

The `run_multimodal.py` script demonstrates several key use cases for the multimodal capabilities:

| Use Case | Example Input | Description |
|----------|---------------|-------------|
| Text-only generation | Regular text prompt | Standard text generation without images |
| Image captioning | Image + "Caption this image" | Generating descriptions for images |
| Visual question answering | Image + "The name of the animal in the image is" | Answering specific questions about image content |
| Multi-image reasoning | Multiple images + "are similar because?" | Reasoning about relationships between multiple images |

Sources: [scripts/run_multimodal.py:122-193]()

## Implementation Details

### Model Variants

The multimodal capabilities are available in specific Gemma model variants:

| Variant | Description |
|---------|-------------|
| 4b | 4 billion parameter multimodal model |
| 12b | 12 billion parameter multimodal model |
| 27b_v3 | 27 billion parameter Gemma 3 model |

Sources: [scripts/run_multimodal.py:43]()

### Performance Considerations

- Image processing adds computational overhead compared to text-only inference
- The SiglipVisionModel requires additional memory for processing images
- The multimodal model supports the same optimizations as the text-only model, including quantization (through the `quant` flag)

Sources: [scripts/run_multimodal.py:40](), [gemma/gemma3_model.py:44]()

### Code Structure

The multimodal implementation involves several key files:

| File | Purpose |
|------|---------|
| `gemma/gemma3_model.py` | Core implementation of the multimodal model |
| `gemma/siglip_vision_model.py` | Implementation of the vision encoder |
| `gemma/gemma3_preprocessor.py` | Preprocessing for multimodal inputs |
| `scripts/run_multimodal.py` | Script for running multimodal inference |

Sources: [gemma/gemma3_model.py](), [scripts/run_multimodal.py]()

## Limitations

- Multimodal capabilities are currently limited to the Gemma 3 architecture
- The model requires a sliding window size to be specified for proper attention handling
- When processing multiple images, the model has a fixed context length that limits the total number of images and text tokens

Sources: [gemma/gemma3_model.py:38](), [gemma/gemma3_model.py:234-235]()

---

