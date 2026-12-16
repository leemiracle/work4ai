<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2struct · page 2 Model Architecture · fetched 2026-11-24 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pix2struct/configs/models/pix2struct.gin](pix2struct/configs/models/pix2struct.gin)
- [pix2struct/configs/sizes/tiny.gin](pix2struct/configs/sizes/tiny.gin)
- [pix2struct/models.py](pix2struct/models.py)
- [pix2struct/models_test.py](pix2struct/models_test.py)

</details>



This page documents the architecture of the Pix2Struct model, focusing on its encoder-decoder structure and how it processes images to generate text. For information on data preprocessing before the model ingests it, see [Data Processing Pipeline](#3).

## Overview

Pix2Struct implements an image-to-text model architecture based on an encoder-decoder design. The model takes screenshot images as input and generates structured text outputs, enabling tasks like chart question answering, UI captioning, and visual language understanding.

```mermaid
graph TD
    subgraph "Pix2Struct Architecture"
        Input["Input Image"] --> PatchEmbed["PatchEmbed"]
        PatchEmbed --> ImageEncoder["ImageEncoder"]
        ImageEncoder --> Latent["Latent Representation"]
        Latent --> TextDecoder["Text Decoder"]
        TextDecoder --> Output["Text Output"]
    end
```

Sources: [pix2struct/models.py:49-52](), [pix2struct/models.py:55-82](), [pix2struct/models.py:85-107]()

## Core Components

The Pix2Struct model consists of three main components:

1. **Patch Embedding** - Converts image pixels into embedded representations
2. **Image Encoder** - Processes embedded patches to create a latent representation
3. **Text Decoder** - Converts the encoder's output into text

### Feature Conversion

Before processing, the model uses a specialized feature converter to handle the image-to-text pipeline:

```mermaid
graph LR
    subgraph "ImageToTextFeatureConverter"
        TaskFeatures["Task Features
        - inputs: float32 tensor
        - targets: int32 tensor"] --> ModelFeatures["Model Features
        - encoder_input_tokens: float32 tensor
        - decoder_target_tokens: int32 tensor
        - decoder_input_tokens: int32 tensor
        - decoder_loss_weights: int32 tensor"]
    end
```

Sources: [pix2struct/models.py:30-46]()

The `ImageToTextFeatureConverter` class handles the conversion between task features (model inputs/outputs) and the internal tensor representations required by the model components.

## Patch Embedding

The first step in processing an image is patch embedding, which occurs in the `PatchEmbed` class:

```mermaid
graph TD
    subgraph "PatchEmbed"
        Input["Image Input
        [batch, height*width, channels]"] --> Split["Split Input Channels"]
        Split --> |"First num_extra_embedders channels"| PositionalEmbeddings["Positional Embeddings
        (row/column information)"]
        Split --> |"Remaining channels"| PatchProjection["Patch Projection
        (Dense projection of pixels)"]
        PositionalEmbeddings --> Sum["Sum"]
        PatchProjection --> Sum
        Sum --> EmbeddedPatches["Embedded Patches
        [batch, height*width, embed_dim]"]
    end
```

Sources: [pix2struct/models.py:110-135]()

Key aspects of the patch embedding:

- Takes image pixels and extracts both the pixel information and positional information
- First `num_extra_embedders` (typically 2) channels contain metadata like row/column positions
- The remaining channels contain the actual pixel values
- The position information is embedded using `PositionEmbed`
- The pixel information is projected using a `DenseGeneral` layer
- The resulting embeddings are summed to form the final patch representation

## Image Encoder

The `ImageEncoder` processes the embedded patches:

```mermaid
graph TD
    subgraph "ImageEncoder"
        PatchEmbeddings["Patch Embeddings"] --> InputDropout["Input Dropout"]
        InputDropout --> EncoderLayers["Encoder Layers (Transformer)"]
        EncoderLayers --> OutputDropout["Output Dropout"]
        OutputDropout --> EncoderOutput["Encoder Output"]
    end
```

Sources: [pix2struct/models.py:55-82]()

The encoder uses a standard Transformer architecture with:
- Self-attention to capture relationships between patches
- Feed-forward networks to process features
- Dropout for regularization
- Layer normalization for stability

In the configuration, the number of encoder layers is controlled by `NUM_ENCODER_LAYERS`.

## Text Decoder

The text decoder portion of the model follows a standard Transformer decoder architecture:

```mermaid
graph TD
    subgraph "Text Decoder"
        DecoderInput["Decoder Input Tokens"] --> TokenEmbedder["Token Embedder"]
        TokenEmbedder --> DecoderLayers["Decoder Layers (Transformer)"]
        EncoderOutput["Encoder Output"] --> DecoderLayers
        DecoderLayers --> OutputProjection["Output Projection"]
        OutputProjection --> VocabularyLogits["Vocabulary Logits"]
    end
```

Sources: [pix2struct/models.py:85-107]()

The decoder:
- Takes tokenized text as input
- Uses cross-attention to attend to the encoder's representation
- Generates output tokens autoregressively
- Projects the final representation to vocabulary logits

## Full Architecture Pipeline

The complete image-to-text pipeline combines these components:

```mermaid
graph TD
    Input["Input Image"] --> |"Flattened to sequence of patches"| PatchEmbed["PatchEmbed"]
    PatchEmbed --> ImageEncoder["ImageEncoder"]
    
    subgraph "ImageEncoderTextDecoder"
        ImageEncoder --> EncoderOutput["Encoder Output"]
        EncoderOutput --> CrossAttention["Cross-Attention"]
        DecoderInput["Decoder Input Tokens"] --> TokenEmbeddings["Token Embeddings"]
        TokenEmbeddings --> SelfAttention["Self-Attention"]
        SelfAttention --> CrossAttention
        CrossAttention --> FFN["Feed-Forward Networks"]
        FFN --> DecoderOutput["Decoder Output"]
    end
    
    DecoderOutput --> LogitProjection["Logit Projection"]
    LogitProjection --> TextOutput["Text Output"]
```

Sources: [pix2struct/models.py:85-107](), [pix2struct/configs/models/pix2struct.gin:59-65]()

## Model Configuration

The model architecture is highly configurable through Gin configuration files:

```mermaid
graph LR
    subgraph "Configuration Files"
        ModelConfig["models/pix2struct.gin
        - Architecture definition
        - Component factories"]
        SizeConfig["sizes/*.gin
        - Model dimensions
        - Layer counts"]
    end
    
    ModelConfig --> ModelArchitecture["Model Architecture"]
    SizeConfig --> ModelArchitecture
```

Sources: [pix2struct/configs/models/pix2struct.gin:1-66](), [pix2struct/configs/sizes/tiny.gin:1-7]()

Key configuration parameters include:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `NUM_ENCODER_LAYERS` | Number of transformer layers in encoder | 2 (tiny) |
| `NUM_DECODER_LAYERS` | Number of transformer layers in decoder | 2 (tiny) |
| `NUM_HEADS` | Number of attention heads | 2 (tiny) |
| `HEAD_DIM` | Dimension of each attention head | 2 (tiny) |
| `MLP_DIM` | Dimension of feed-forward networks | 2 (tiny) |
| `EMBED_DIM` | Dimension of embeddings | 2 (tiny) |

These parameters define different model sizes (tiny, base, large, etc.) with varying computational requirements and capabilities.

## Code Structure Mapping

```mermaid
classDiagram
    class ImageToTextModel {
        +module: ImageEncoderTextDecoder
        +input_vocabulary: PassThroughVocabulary
        +output_vocabulary: SentencePieceVocabulary
        +predict_batch()
    }
    
    class ImageEncoderTextDecoder {
        +encoder: ImageEncoder
        +decoder: Decoder
        +setup()
        +_make_padding_attention_mask()
    }
    
    class ImageEncoder {
        +num_layers: int
        +embedder: PatchEmbed
        +__call__()
    }
    
    class PatchEmbed {
        +num_extra_embedders: int
        +patch_projection: DenseGeneral
        +embedders: List[PositionEmbed]
        +__call__()
    }
    
    ImageToTextModel --> ImageEncoderTextDecoder : contains
    ImageEncoderTextDecoder --> ImageEncoder : contains
    ImageEncoderTextDecoder --> "t5_architecture.Decoder" : contains
    ImageEncoder --> PatchEmbed : uses
```

Sources: [pix2struct/models.py:49-135](), [pix2struct/configs/models/pix2struct.gin:19-65]()

## Usage in Training and Inference

The model is initialized and used through the T5X framework:

```mermaid
graph TD
    subgraph "Training Flow"
        Config["Gin Configuration"] --> ModelInit["Model Initialization"]
        ModelInit --> TrainState["Train State Creation"]
        TrainState --> Trainer["T5X Trainer"]
        Trainer --> TrainStep["Training Step"]
    end
    
    subgraph "Inference Flow"
        ModelCheckpoint["Model Checkpoint"] --> LoadModel["Load Model"]
        InputImage["Input Image"] --> Preprocess["Preprocess"]
        Preprocess --> ModelPredict["model.predict_batch()"]
        ModelPredict --> PostProcess["Postprocess"]
        PostProcess --> TextOutput["Text Output"]
    end
```

Sources: [pix2struct/models_test.py:25-80]()

The model architecture is tested by creating an instance with a tiny configuration and verifying both training and inference paths.

---

