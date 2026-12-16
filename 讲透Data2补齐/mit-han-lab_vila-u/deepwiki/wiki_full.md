# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

VILA-U is a **U**nified foundation model integrating **V**ideo, **I**mage, and **La**nguage understanding and generation capabilities within a single framework. This document provides a high-level overview of the VILA-U system, its architecture, capabilities, and core components. For detailed information about specific components, please refer to their respective documentation pages.

- For detailed model architecture information, see [Model Architecture](#2)
- For data processing and training details, see [Data Processing and Training](#3)
- For specific task capabilities, see [Image Tasks](#4) and [Video Tasks](#5)
- For usage and deployment instructions, see [Usage and Deployment](#6)

Sources: [README.md:1-32]()

## Core Capabilities

VILA-U provides four core capabilities within a unified framework:

1. **Image Understanding**: Processing and reasoning about image content
2. **Video Understanding**: Analyzing and interpreting video content
3. **Image Generation**: Creating images from text prompts
4. **Video Generation**: Generating videos from text prompts

Unlike traditional approaches that use separate modules for understanding and generation tasks, VILA-U uses a single autoregressive next-token prediction framework for all capabilities, eliminating the need for additional components like diffusion models.

```mermaid
graph TD
    subgraph "VILA-U Core Capabilities"
        VU["Visual Understanding"] 
        VG["Visual Generation"]
        
        VU --> IU["Image Understanding"]
        VU --> VidU["Video Understanding"]
        
        VG --> IG["Image Generation"]
        VG --> VidG["Video Generation"]
    end
```

Sources: [README.md:29-31]()

## System Architecture

VILA-U employs a unified architecture that handles both understanding and generation tasks through a single autoregressive framework. The model consists of three main components:

1. **Vision Tower**: Encodes images and videos into embeddings
2. **Multimodal Projector**: Aligns visual embeddings with the language model space
3. **Language Model**: Processes the combined text and visual embeddings

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "VILA-U Architecture"
        Input["Input (Text/Image/Video)"] --> Processor["Input Processor"]
        
        Processor -->|"Images/Videos"| VT["Vision Tower"]
        Processor -->|"Text"| LM["Language Model"]
        
        VT --> MP["Multimodal Projector"]
        MP --> LM
        
        LM --> Output["Output (Text/Image/Video)"]
    end
```

In this unified architecture:
- The **Vision Tower** processes visual inputs (images or videos)
- The **Multimodal Projector** aligns the visual features with the language model's embedding space
- The **Language Model** handles both understanding (generating text responses) and generation (producing image/video tokens)

Sources: [README.md:6-20]()

## Multi-Token Framework

VILA-U employs a "Multi-token in, Multi-token out" approach for both training and inference. This framework enables the model to process and generate both textual and visual content within the same autoregressive system.

```mermaid
flowchart LR
    subgraph "Multi-token Framework"
        direction LR
        Input["Input Tokens\n(Text/Visual)"] --> VILA["VILA-U Model"] --> Output["Output Tokens\n(Text/Visual)"]
    end
```

Sources: [README.md:6-12]()

## Data Flow and Processing

The following diagram illustrates how data flows through the VILA-U system for both understanding and generation tasks:

```mermaid
flowchart TB
    subgraph "VILA-U Data Flow"
        Input["User Input"] --> InputType{"Input Type"}
        
        InputType -->|"Text Prompt"| GenMode["Generation Mode"]
        InputType -->|"Image + Query"| ImgUnd["Image Understanding"]
        InputType -->|"Video + Query"| VidUnd["Video Understanding"]
        
        ImgUnd --> ProcessImg["ProcessImage()"]
        VidUnd --> ProcessVid["ProcessVideo()"]
        
        ProcessImg & ProcessVid & GenMode --> Tokenize["Tokenizer"]
        
        Tokenize --> Model["VILA-U Model\n(vila_u.model.VILAUForCausalLM)"]
        
        Model --> OutputType{"Output Type"}
        
        OutputType -->|"Text"| TextGen["TextGenerator"]
        OutputType -->|"Image"| ImgGen["ImageGenerator"]
        OutputType -->|"Video"| VidGen["VideoGenerator"]
        
        TextGen & ImgGen & VidGen --> Response["Response to User"]
    end
```

Sources: [README.md:64-81]()

## Component Interactions

The following diagram shows how the different components interact during the inference process:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "User Interface (CLI/Gradio)"
    participant Model as "VILA-U Model"
    participant VisionTower as "Vision Tower"
    participant Projector as "Multimodal Projector"
    participant LLM as "Language Model"
    
    User->>Interface: Submit query/prompt
    Interface->>Model: Call generate_content()
    
    alt Visual Understanding
        Model->>VisionTower: Process visual input
        VisionTower->>Projector: Visual embeddings
        Projector->>LLM: Aligned visual features
        LLM->>Model: Generate text response
    else Visual Generation
        Model->>LLM: Generate visual tokens
        LLM->>VisionTower: Decode to visual content
        VisionTower->>Model: Generated visual content
    end
    
    Model->>Interface: Return response
    Interface->>User: Display result
```

Sources: [README.md:53-81]()

## Code Structure Overview

The VILA-U codebase is organized into several key components that implement the unified foundation model:

```mermaid
graph TD
    subgraph "VILA-U Codebase Structure"
        Root["vila-u Repository"] --> Models["vila_u/model/"]
        Root --> Data["vila_u/data/"]
        Root --> CLI["vila_u/cli/"]
        Root --> Training["scripts/train/"]
        Root --> Interface["app.py & inference.py"]
        
        Models --> VT["vision_tower.py"]
        Models --> LM["language_model.py"]
        Models --> MP["projector.py"]
        
        Data --> DM["datasets_mixture.py"]
        Data --> Tokenization["tokenizer.py"]
        
        CLI --> Eval["eval.py"]
        
        Training --> PT["pretrain.sh"]
        Training --> SFT["sft.sh"]
    end
```

Sources: [README.md](), [pyproject.toml:1-44]()

## Usage Modes

VILA-U can be used in various ways:

1. **Command Line Interface**: For direct inference on images, videos, or text prompts
   ```bash
   python inference.py --model_path path/to/model [options]
   ```

2. **Gradio Web Interface**: For interactive usage through a visual interface
   ```bash
   python app.py --model_path path/to/model
   ```

3. **Evaluation**: For benchmarking on visual language tasks
   ```bash
   vila_u-eval -m path/to/model -c vicuna_v1 -ti local
   ```

4. **Training**: For pretraining or fine-tuning the model (requires appropriate data setup)

Sources: [README.md:52-103]()

## Summary

VILA-U represents a novel approach to multimodal AI by unifying visual understanding and generation within a single autoregressive framework. Its key innovation lies in using the same next-token prediction mechanism for both understanding and generating content, simplifying the model architecture while achieving competitive performance across multiple tasks.

For detailed information about specific components or functionalities, please refer to the dedicated documentation pages linked at the beginning of this overview.

Sources: [README.md:29-31]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vila_u/model/vila_u_arch.py](vila_u/model/vila_u_arch.py)

</details>



## Purpose and Scope

This document describes the overall architecture of VILA-U (Video, Image, Language Understanding-Unified), a foundation model that integrates visual understanding and generation within a single unified framework. The architecture enables both understanding and generation tasks for images and videos using the same underlying components. For details on specific components like the Vision Tower or Multimodal Projector, see the corresponding dedicated pages ([Vision Tower](#2.1) and [Multimodal Projector](#2.2)).

## High-Level Architecture

VILA-U employs a unified architecture that handles both visual understanding and generation tasks through a single autoregressive next-token prediction framework. This approach differs from traditional visual language models that use separate modules for understanding and generating visual content.

```mermaid
graph TD
    subgraph "VILA-U Model Architecture"
        A["Input (Text/Image/Video)"] --> B["Tokenization"]
        B --> C{"Input Type"}
        
        C -->|"Text"| D["Language Model"]
        C -->|"Visual"| E["Vision Tower"]
        
        E --> F["RQVAESIGLIPTransformer"]
        F --> G["Multimodal Projector"]
        G --> H["Aligned Visual Features"]
        
        H --> D
        D --> I["Autoregressive Next-Token Prediction"]
        I --> J["Output Generation<br>(Text/Image/Video)"]
    end
```

Sources: [vila_u/model/vila_u_arch.py:33-68](). [README.md:1-31]()

## Core Components

The VILA-U architecture consists of three primary components that work together to process multimodal inputs and generate multimodal outputs:

```mermaid
flowchart LR
    subgraph "VILA-U Components"
        LM["Language Model<br>(LLM)"] --- VT["Vision Tower<br>(RQVAESIGLIPTransformer)"]
        VT --- MP["Multimodal Projector"]
        MP --- LM
    end
    
    I["Input"] --> VT
    I --> LM
    LM --> O["Output"]
```

Sources: [vila_u/model/vila_u_arch.py:33-68](). [villa_u/model/vila_u_arch.py:148-168]()

### Component Initialization

The components are initialized in the `init_vlm` method of the `VILAUMetaModel` class. The initialization process involves:

1. Reading configuration parameters for each component
2. Building the language model and tokenizer
3. Building the vision tower
4. Building the multimodal projector

```mermaid
sequenceDiagram
    participant Config as "VILAUConfig"
    participant Model as "VILAUMetaModel"
    participant LLM as "Language Model"
    participant VT as "Vision Tower"
    participant MP as "Multimodal Projector"
    
    Config->>Model: Configuration parameters
    Model->>Model: get_model_config()
    Model->>LLM: build_llm_and_tokenizer()
    Model->>VT: build_vision_tower()
    Model->>MP: build_mm_projector()
    Model->>Model: post_config()
```

Sources: [vila_u/model/vila_u_arch.py:33-96](). [villa_u/model/vila_u_arch.py:169-178]()

## Data Flow

The data flow through the VILA-U architecture depends on whether the model is performing understanding or generation tasks:

### Understanding Flow (Image/Video → Text)

```mermaid
flowchart LR
    subgraph "Image/Video Understanding"
        I["Image/Video Input"] --> VT["Vision Tower"]
        VT --> VF["Visual Features"]
        VF --> MP["Multimodal Projector"]
        MP --> AF["Aligned Features"]
        
        Q["Text Query"] --> TOK["Tokenization"]
        TOK --> TE["Text Embeddings"]
        
        AF --> LM["Language Model"]
        TE --> LM
        
        LM --> R["Text Response"]
    end
```

Sources: [vila_u/model/vila_u_arch.py:192-204](). [villa_u/model/vila_u_arch.py:567-577]()

### Generation Flow (Text → Image/Video)

```mermaid
flowchart LR
    subgraph "Image/Video Generation"
        P["Text Prompt"] --> TOK["Tokenization"]
        TOK --> LM["Language Model"]
        
        LM --> VT["Vision Tower (Decoder Mode)"]
        VT --> O["Generated Image/Video"]
    end
```

Sources: [vila_u/model/vila_u_arch.py:614-641](). [villa_u/model/vila_u_arch.py:642-671]()

## Implementation Classes

The VILA-U architecture is implemented through two main classes:

1. `VILAUMetaModel`: Provides the base functionality for initializing and managing model components.
2. `VILAUMetaForCausalLM`: Extends the base model and implements the causal language modeling capabilities.

### VILAUMetaModel

This abstract base class handles:
- Component initialization and loading
- Model saving
- Component access and configuration
- Image encoding
- Token processing

Key methods include:
- `init_vlm()`: Initialize the model components
- `load_pretrained()`: Load a pretrained model
- `save_pretrained()`: Save the model
- `encode_images()`: Process images through the vision tower and projector

Sources: [vila_u/model/vila_u_arch.py:33-217]()

### VILAUMetaForCausalLM

This abstract base class implements:
- Multimodal input processing
- Generation functionality
- Image and video content generation

Key methods include:
- `prepare_inputs_labels_for_multimodal()`: Process mixed text and visual inputs
- `generate()`: Generate content based on inputs
- `generate_content()`: Generate text responses
- `generate_image_content()`: Generate images from text prompts
- `generate_video_content()`: Generate videos from text prompts

Sources: [vila_u/model/vila_u_arch.py:219-686]()

## Multi-token Processing

A key innovation in VILA-U is the "Multi-token in, Multi-token out" approach, which allows the model to process and generate both textual and visual tokens through the same framework.

```mermaid
flowchart TD
    subgraph "Multi-token Processing"
        I["Input"] --> T["Tokenization"]
        
        T --> TT["Text Tokens"]
        T --> VT["Visual Tokens"]
        
        TT --> EM["Embedding Layer"]
        VT --> VE["Vision Encoder"]
        
        VE --> MP["Multimodal Projector"]
        MP --> AV["Aligned Visual Embeddings"]
        
        EM --> LM["Language Model"]
        AV --> LM
        
        LM --> O["Output Tokens"]
        O --> D["Decoding"]
        D --> R["Response (Text/Image/Video)"]
    end
```

The model handles both input modalities (text and images/videos) by converting them into a common token space. For visual inputs, this involves:

1. Encoding the visual input through the Vision Tower
2. Projecting the visual features to align with the language model's embedding space
3. Processing the combined text and visual tokens through the language model

For generation, the model produces tokens that can be decoded either as text or as visual content, depending on the task.

Sources: [vila_u/model/vila_u_arch.py:220-445](). [README.md:6-20]()

## Input Processing

VILA-U processes inputs using specialized handling for different types of content:

```mermaid
flowchart LR
    subgraph "Input Processing"
        I["Input"] --> IT{"Input Type"}
        
        IT -->|"Text Only"| TP["Text Processing"]
        IT -->|"Image + Text"| IP["Image Processing"]
        IT -->|"Video + Text"| VP["Video Processing"]
        
        TP --> TE["Text Embeddings"]
        
        IP --> IE["Image Encoding"]
        IE --> VA["Visual Alignment"]
        
        VP --> VE["Video Encoding"]
        VE --> VA
        
        VA --> MP["Multimodal Projection"]
        MP --> AE["Aligned Embeddings"]
        
        TE --> C["Combined Input"]
        AE --> C
        
        C --> LM["Language Model"]
    end
```

Sources: [vila_u/model/vila_u_arch.py:220-445]()

## Generation Methods

VILA-U implements several generation methods to handle different task types:

### Text Generation

For text outputs in response to multimodal inputs, the model processes visual content through the Vision Tower and Multimodal Projector, then uses the language model to generate text responses.

### Image Generation

For image generation, the model:
1. Processes the text prompt
2. Uses the language model to generate image tokens
3. Decodes the image tokens through the Vision Tower to produce the final image

Key implementation details:
- Uses classifier-free guidance (CFG) for better quality
- Generates multiple images in a single batch
- Converts token embeddings to pixel values for the final output

Sources: [vila_u/model/vila_u_arch.py:614-641]()

### Video Generation

Video generation follows a similar process to image generation, but:
1. Generates multiple frames sequentially
2. Produces a sequence of image frames that form a video
3. Uses a larger number of tokens to represent the temporal dimension

Sources: [vila_u/model/vila_u_arch.py:642-671]()

## Integration with Tokenization

The model integrates with specialized tokenization for handling multimodal content:

```mermaid
flowchart TD
    subgraph "Tokenization Integration"
        I["Input"] --> TT{"Token Type"}
        
        TT -->|"Text"| STT["Standard Text Tokenization"]
        TT -->|"Image"| VTT["Visual Token Markers"]
        TT -->|"Video"| VIT["Video Token Markers"]
        
        STT --> CT["Combined Tokens"]
        VTT --> CT
        VIT --> CT
        
        CT --> LM["Language Model Processing"]
    end
```

Special tokens include:
- `DEFAULT_IMAGE_PATCH_TOKEN`: Represents image patches
- `DEFAULT_IM_START_TOKEN` and `DEFAULT_IM_END_TOKEN`: Mark the beginning and end of image content
- `DEFAULT_VI_START_TOKEN` and `DEFAULT_VI_END_TOKEN`: Mark the beginning and end of video content

Sources: [vila_u/model/vila_u_arch.py:535-556](). [vila_u/constants.py cited in imports]()

## Summary

The VILA-U model architecture represents a unified approach to multimodal understanding and generation. By using a single autoregressive framework, it:

1. Processes both text and visual inputs through a common token-based interface
2. Aligns visual and textual representations using a specialized vision tower and projector
3. Generates multimodal outputs (text, images, videos) using the same underlying components
4. Eliminates the need for separate understanding and generation modules, reducing complexity

This architecture allows VILA-U to perform comparably to more complex models while maintaining a simpler, more unified design.

Sources: [README.md:29-31](). [vila_u/model/vila_u_arch.py]()

---

# Page: Vision Tower

# Vision Tower

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vila_u/model/vila_u_arch.py](vila_u/model/vila_u_arch.py)

</details>



## Purpose and Scope

The Vision Tower is a critical component of the VILA-U (Video, Image, Language Understanding) architecture that encodes visual inputs (images and videos) into embeddings that can be processed by the language model. It serves as the visual perception module for the unified foundation model, enabling both visual understanding and generation tasks within a single framework. This document details the structure, functionality, and integration of the Vision Tower component.

For information about how the Vision Tower connects with the language model, see [Language Model Integration](#2.3). For details on how visual embeddings are aligned with the language model space, see [Multimodal Projector](#2.2).

## Overview

The Vision Tower functions as a unified visual encoder that processes both images and videos into token representations that can be integrated with text tokens. This design allows VILA-U to perform both understanding tasks (analyzing visual content) and generation tasks (creating images and videos) using the same underlying architecture.

```mermaid
graph TD
    A["Input Visual Media"] --> B["Vision Tower"]
    B --> C["Visual Embeddings"]
    C --> D["Multimodal Projector"]
    D --> E["Aligned Embeddings"]
    E --> F["Language Model"]
    
    subgraph "Vision Tower Internal Flow"
        B1["RQVAESIGLIPTransformerVisionTower"] --> B2["Process Visual Input"]
        B2 --> B3["Extract Visual Features"]
        B3 --> B4["Generate Visual Tokens"]
    end
```

Sources: [README.md:15-20](), [vila_u/model/vila_u_arch.py:193-204]()

## Architecture

The Vision Tower in VILA-U is implemented as an `RQVAESIGLIPTransformerVisionTower`, which combines multiple components for effective visual encoding:

```mermaid
flowchart TD
    A["RQVAESIGLIPTransformerVisionTower"] --> B["RQVAE Component"]
    A --> C["SIGLIP Component"]
    A --> D["Transformer Component"]
    
    B --> B1["Quantization of Visual Data"]
    C --> C1["Vision-Language Alignment"]
    D --> D1["Sequence Modeling"]
    
    B1 --> E["Discrete Visual Tokens"]
    C1 --> F["Aligned Visual Features"]
    D1 --> G["Contextual Representation"]
    
    E & F & G --> H["Complete Visual Representation"]
```

Sources: [vila_u/model/vila_u_arch.py:196-199](), [vila_u/model/multimodal_encoder/rqvaesigliptransformer_encoder.py]()

### Key Components

1. **RQVAE (Residual Quantized Variational Autoencoder)**: Handles the quantization of visual data into discrete tokens, enabling the model to process images and videos in a token-based framework similar to text.

2. **SIGLIP (SIGmoid Loss-based Language-Image Pre-training)**: Aligns visual features with language representations during pretraining, facilitating better multimodal understanding.

3. **Transformer**: Processes the tokenized visual representations to capture contextual information and generate sequence-aware embeddings.

Sources: [vila_u/model/vila_u_arch.py:196-199]()

## Image Processing

The Vision Tower processes images through a series of steps to encode them into a format compatible with the language model:

```mermaid
sequenceDiagram
    participant IMG as Image Input
    participant VT as Vision Tower
    participant RQVAE as RQVAE Component
    participant SIGLIP as SIGLIP Component
    participant TRANS as Transformer
    participant MP as Multimodal Projector
    
    IMG->>VT: Raw image data
    VT->>RQVAE: Process image
    RQVAE->>SIGLIP: Quantized image representation
    SIGLIP->>TRANS: Aligned features
    TRANS->>VT: Image tokens & features
    VT->>MP: Visual features
    MP->>LLM: Aligned embeddings for LLM
```

During image encoding, the Vision Tower:
1. Receives image data through the `encode_images` method
2. Processes the images using the RQVAE component to generate discrete tokens
3. Runs the tokens through the SIGLIP component for language-vision alignment
4. Uses the Transformer component to generate contextual representations
5. Returns both image features and tokens for further processing

Sources: [vila_u/model/vila_u_arch.py:192-204]()

## Image Generation

For image generation, the Vision Tower works in reverse:

```mermaid
flowchart LR
    A["Language Model"] -->|"Generate Image Tokens"| B["Vision Tower"]
    B -->|"Decode Tokens"| C["RQVAESIGLIPTransformer"]
    C --> D["Image Embeddings"]
    D -->|"Reshape to Image Dimensions"| E["RQVAE Decoder"]
    E -->|"Generate Pixel Values"| F["Final Image"]
```

The image generation process:
1. The language model generates image token IDs
2. The Vision Tower receives these tokens through its `rqtransformer` component
3. Tokens are embedded and cumulative sums are calculated to represent the image
4. The embedded tokens are reshaped into the proper image dimensions
5. The RQVAE decoder converts these embeddings into actual pixel values
6. The final image is normalized and clamped to the appropriate range

Sources: [vila_u/model/vila_u_arch.py:615-640]()

## Video Processing

Video processing follows a similar flow to image processing, but with an additional temporal dimension:

```mermaid
flowchart TD
    A["Video Input"] --> B["Extract Video Frames"]
    B --> C["Process Each Frame"]
    C --> D["Vision Tower"]
    D --> E["Temporal Integration"]
    E --> F["Video Embeddings"]
    
    subgraph "Per-Frame Processing"
        C1["Frame 1"] --> D
        C2["Frame 2"] --> D
        CX["..."] --> D
        CN["Frame N"] --> D
    end
```

Similarly, for video generation:

```mermaid
flowchart LR
    A["Text Prompt"] --> B["Language Model"]
    B -->|"Generate Video Tokens"| C["Vision Tower"]
    C -->|"Token Embedding"| D["RQTransformer"]
    D -->|"Reshape to Video Format"| E["B × Frames × H × W × C"]
    E -->|"RQVAE Decoding"| F["Generated Video Frames"]
```

The video generation process:
1. The language model generates tokens for multiple frames
2. The Vision Tower embeds these tokens using its rqtransformer
3. Embeddings are reshaped to account for multiple frames
4. Each frame's embeddings are decoded into pixel values
5. Frames are combined into a video sequence

Sources: [vila_u/model/vila_u_arch.py:642-671]()

## Integration with VILA-U

The Vision Tower integrates with the other components of VILA-U as follows:

```mermaid
graph TD
    subgraph "VILA-U Model Architecture"
        A["Input: Text/Image/Video"] --> B{Input Type}
        
        B -->|"Visual Input"| C["Vision Tower"]
        B -->|"Text Input"| D["Language Model"]
        
        C -->|"Visual Features"| E["Multimodal Projector"]
        E -->|"Aligned Features"| D
        
        D -->|"Understanding Tasks"| F["Text Response"]
        D -->|"Generation Tasks"| G["Image/Video Tokens"]
        
        G --> C
        C -->|"Decode"| H["Generated Image/Video"]
    end
```

Key integration points:
1. **Input Processing**: The Vision Tower handles all visual inputs (images and videos)
2. **Feature Alignment**: Visual features from the Vision Tower are projected to the language model's embedding space using the Multimodal Projector
3. **Bidirectional Flow**: For understanding tasks, visual information flows to the language model; for generation tasks, the language model generates tokens that flow back to the Vision Tower for decoding

Sources: [vila_u/model/vila_u_arch.py:26-31](), [vila_u/model/vila_u_arch.py:558-592]()

## Implementation Details

### Code Structure

The Vision Tower is implemented in the VILA-U codebase with the following key components:

| Component | Purpose | File Path |
|-----------|---------|-----------|
| RQVAESIGLIPTransformerVisionTower | Main Vision Tower implementation | vila_u/model/multimodal_encoder/rqvaesigliptransformer_encoder.py |
| build_vision_tower | Factory function to create the Vision Tower | vila_u/model/multimodal_encoder/builder.py |
| encode_images | Method to process images through the Vision Tower | vila_u/model/vila_u_arch.py:192-204 |
| RQTransformer | Handles token embedding for generation | Referenced in vila_u/model/vila_u_arch.py:635 |
| RQVAESIGLIP | Core vision-language alignment module | Referenced in vila_u/model/vila_u_arch.py:635-638 |

Sources: [vila_u/model/vila_u_arch.py:26](), [vila_u/model/vila_u_arch.py:51-52](), [vila_u/model/vila_u_arch.py:192-204]()

### Initialization and Configuration

The Vision Tower is initialized as part of the VILA-U model:

```python
self.vision_tower = build_vision_tower(vision_tower_cfg, config)
```

The configuration for the Vision Tower is loaded from the model config and includes parameters for image and video processing.

During model freezing for fine-tuning, the Vision Tower can be selectively frozen:

```python
if self.get_vision_tower() and not getattr(self.config, "tune_vision_tower", False):
    self.get_vision_tower().eval()
```

Sources: [vila_u/model/vila_u_arch.py:51-52](), [vila_u/model/vila_u_arch.py:187-190]()

## Usage in VILA-U

The Vision Tower is used in different ways depending on the task:

### For Visual Understanding

1. Images or videos are processed by the Vision Tower
2. Visual features are extracted and aligned with the language model's embedding space
3. The language model generates a text response based on the visual content

### For Visual Generation

1. The language model generates image/video tokens based on a text prompt
2. These tokens are passed to the Vision Tower for decoding
3. The Vision Tower converts the tokens into actual images or videos

Examples of both types of usage can be seen in the inference code:

```python
# Image Understanding
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/your_downloaded_model --image_path assets/example_image1.jpg --query "Can you describe what is happening?"

# Image Generation
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/your_downloaded_model --prompt "A snowy mountain." --save_path path/to/save_images --generation_nums 8
```

Sources: [README.md:64-76](), [vila_u/model/vila_u_arch.py:558-592](), [vila_u/model/vila_u_arch.py:615-640](), [vila_u/model/vila_u_arch.py:642-671]()

## Summary

The Vision Tower is a sophisticated visual encoding and decoding component that enables VILA-U to handle both understanding and generation of visual content within a unified architecture. By tokenizing visual information in a way that's compatible with language model processing, it bridges the gap between visual and textual modalities, facilitating multimodal tasks through a single autoregressive next-token prediction framework.

---

# Page: Multimodal Projector

# Multimodal Projector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vila_u/model/vila_u_arch.py](vila_u/model/vila_u_arch.py)

</details>



## Introduction

The Multimodal Projector is a critical component in the VILA-U architecture that bridges the visual understanding and language processing capabilities of the model. It serves as an alignment layer that transforms visual embeddings from the Vision Tower into a representation that is compatible with the Language Model's embedding space.

This document details the purpose, implementation, and operation of the Multimodal Projector component within the VILA-U unified foundation model.

Sources: [vila_u/model/vila_u_arch.py:52-53](), [vila_u/model/vila_u_arch.py:201-202]()

## Purpose and Role

The Multimodal Projector addresses a fundamental challenge in multimodal AI systems: the semantic gap between visual and textual representations. Its primary functions are:

1. **Cross-Modal Alignment**: Converting visual features from the Vision Tower into a format that aligns with the language model's embedding space
2. **Dimensional Compatibility**: Ensuring that the dimensions of visual embeddings match what the language model expects
3. **Feature Transformation**: Adjusting the feature distribution of visual embeddings to be compatible with text embeddings

Without the Multimodal Projector, the visual features and textual features would exist in different embedding spaces, making it difficult for the language model to effectively process and generate responses that incorporate visual information.

Sources: [vila_u/model/vila_u_arch.py:192-204]()

## Architecture Position

The following diagram illustrates where the Multimodal Projector fits within the VILA-U architecture:

```mermaid
flowchart TD
    subgraph "VILA-U Model Architecture"
        A["Input: Text/Image/Video"] --> B["Tokenization"]
        B --> C{"Input Type"}
        
        C -->|"Text"| D["Language Model"]
        C -->|"Visual (Image/Video)"| E["Vision Tower"]
        
        E --> F["RQVAESIGLIPTransformer"]
        F --> G["Multimodal Projector"]
        G --> H["Aligned Visual Features"]
        
        H --> D
        D --> I["Generated Output"]
    end
```

Sources: [vila_u/model/vila_u_arch.py:34-60](), [README.md:6-20]()

## Technical Implementation

The Multimodal Projector is initialized in the VILA-U model as a separate component that processes the output of the Vision Tower before it's passed to the Language Model.

### Initialization Flow

```mermaid
sequenceDiagram
    participant Config as "VILAUConfig"
    participant Model as "VILAUMetaModel"
    participant Builder as "build_mm_projector"
    participant Projector as "Multimodal Projector"
    
    Config->>Model: Initialize with config
    Model->>Model: init_vlm(config)
    Model->>Builder: build_mm_projector(mm_projector_cfg, config)
    Builder->>Projector: Create projector instance
    Projector->>Model: Return initialized projector
    Model->>Model: self.mm_projector = projector
```

Sources: [vila_u/model/vila_u_arch.py:34-60](), [vila_u/model/vila_u_arch.py:77-101]()

## Data Flow

The Multimodal Projector processes data during both inference and training. The following diagram illustrates how data flows through the Multimodal Projector:

```mermaid
flowchart LR
    A["Vision Tower Output"] -->|"image_features, tokens"| B["encode_images()"]
    B --> C["mm_projector(image_features)"]
    C --> D["Projected Features"]
    D --> E["Language Model Input"]
```

The key method that handles this projection is the `encode_images` function:

```mermaid
flowchart TD
    subgraph "encode_images Method"
        A["Input: images, image_ids"] --> B["Get vision_tower"]
        A --> C["Get mm_projector"]
        B --> D["vision_tower(images, vocab_size)"]
        D -->|"image_features, tokens"| E["mm_projector(image_features)"]
        E --> F["Return projected features and tokens"]
    end
```

Sources: [vila_u/model/vila_u_arch.py:192-204]()

## Usage in Inference Process

During inference, the Multimodal Projector is used in the following sequence:

```mermaid
sequenceDiagram
    participant User
    participant Model as "VILA-U Model"
    participant VT as "Vision Tower"
    participant MP as "Multimodal Projector"
    participant LM as "Language Model"
    
    User->>Model: generate_content(prompt with image)
    Model->>Model: process_images()
    Model->>Model: tokenize_conversation()
    Model->>Model: generate()
    Model->>Model: prepare_inputs_labels_for_multimodal()
    Model->>Model: encode_images()
    Model->>VT: vision_tower(images, vocab_size)
    VT->>Model: image_features, tokens
    Model->>MP: mm_projector(image_features)
    MP->>Model: projected_features
    Model->>LM: Generate with projected features
    LM->>Model: output_ids
    Model->>User: Decoded response
```

Sources: [vila_u/model/vila_u_arch.py:557-611](), [vila_u/model/vila_u_arch.py:220-461]()

## State Management

The Multimodal Projector state is preserved alongside other model components during save and load operations:

```mermaid
flowchart TD
    subgraph "save_pretrained"
        A["Call save_pretrained"] --> B{"mm_projector exists?"}
        B -->|"Yes"| C["Extract mm_projector state dict"]
        C --> D["Save mm_projector to output_dir/mm_projector"]
        D --> E["Update config with mm_projector_cfg"]
    end

    subgraph "load_pretrained" 
        F["Call load_pretrained"] --> G["Initialize model with no weights"]
        G --> H["Build mm_projector from config"]
        H --> I["Load weights into mm_projector"]
    end
```

Sources: [vila_u/model/vila_u_arch.py:103-146](), [vila_u/model/vila_u_arch.py:77-101]()

## Training Considerations

During training, the Multimodal Projector can be frozen or fine-tuned based on configuration:

```mermaid
flowchart LR
    A["Training Start"] --> B["model.train()"]
    B --> C["freezed_module_patch()"]
    C --> D{"tune_mm_projector?"}
    D -->|"No"| E["self.get_mm_projector().eval()"]
    D -->|"Yes"| F["Keep mm_projector in training mode"]
```

Sources: [vila_u/model/vila_u_arch.py:180-191]()

## Integration with Other Components

The Multimodal Projector works in tight integration with other VILA-U components:

| Component | Interaction with Multimodal Projector |
|-----------|----------------------------------------|
| Vision Tower | Provides visual features that the Multimodal Projector transforms |
| Language Model | Receives projected features from the Multimodal Projector |
| VILA-U Architecture | Manages the initialization, state, and usage of the Multimodal Projector |

Sources: [vila_u/model/vila_u_arch.py:34-60](), [vila_u/model/vila_u_arch.py:192-204]()

## Practical Example: Image Understanding

When processing an image with a query, the following sequence shows how the Multimodal Projector is used:

1. The image is processed through the Vision Tower to extract visual features
2. The Multimodal Projector transforms these features to align with the Language Model space
3. The Language Model processes the query along with the projected features
4. The model generates a response based on the unified understanding

```mermaid
flowchart TD
    A["Image + Query"] --> B["Vision Tower Processing"]
    B --> C["Extract Visual Features"]
    C --> D["Multimodal Projector Alignment"]
    D --> E["Language Model Processing"]
    E --> F["Generate Response"]
```

Sources: [vila_u/model/vila_u_arch.py:594-611](), [vila_u/model/vila_u_arch.py:192-204]()

## Code Structure

The Multimodal Projector is built using a builder pattern:

```mermaid
classDiagram
    class VILAUMetaModel {
        +llm
        +tokenizer
        +vision_tower
        +mm_projector
        +init_vlm(config)
        +encode_images(images, image_ids)
        +get_mm_projector()
    }
    
    class build_mm_projector {
        <<function>>
    }
    
    VILAUMetaModel --> build_mm_projector: uses
    build_mm_projector --> "Multimodal Projector": creates
```

Sources: [vila_u/model/vila_u_arch.py:34-60](), [vila_u/model/vila_u_arch.py:164-168]()

## Summary

The Multimodal Projector is an essential component in the VILA-U architecture that:

1. Bridges the gap between visual and textual representations
2. Enables the Language Model to understand and generate content based on visual inputs
3. Supports the unified approach of VILA-U for handling both understanding and generation tasks

For information about how the vision tower processes visual inputs before they reach the Multimodal Projector, see [Vision Tower](#2.1). For details on how the Language Model uses the aligned features, see [Language Model Integration](#2.3).

Sources: [vila_u/model/vila_u_arch.py:192-204](), [README.md:30-31]()

---

# Page: Language Model Integration

# Language Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vila_u/model/vila_u_arch.py](vila_u/model/vila_u_arch.py)
- [vila_u/utils/tokenizer.py](vila_u/utils/tokenizer.py)

</details>



This document describes how the language model is integrated into the VILA-U system, serving as the core component for processing both text and visual data in a unified framework. It details how the language model interfaces with the vision tower and multimodal projector to enable multimodal understanding and generation tasks.

For details about the vision tower, see [Vision Tower](#2.1). For information about the multimodal projector, see [Multimodal Projector](#2.2).

## Overview

The language model in VILA-U serves as the primary processor for all tasks, whether they involve understanding images/videos or generating textual responses, images, or videos. Rather than using separate architectures for different tasks, VILA-U passes all inputs through the language model, which uses autoregressive next-token prediction as a unified approach to all modalities.

```mermaid
flowchart TD
    subgraph "Language Model Integration"
        A["User Input (Text/Image/Video)"] --> B["Tokenization"]
        B --> C["Input Processing"]
        
        C --> D["Vision Tower"]
        D --> E["Visual Features"]
        E --> F["Multimodal Projector"]
        F --> G["Aligned Embeddings"]
        
        C --> H["Text Embeddings"]
        
        G --> I["Language Model"]
        H --> I
        
        I --> J["Autoregressive Processing"]
        J --> K["Text Generation"]
        J --> L["Image Token Generation"]
        J --> M["Video Token Generation"]
        
        L --> N["Image Decoding"]
        M --> O["Video Decoding"]
        
        K & N & O --> P["Output"]
    end
```

Sources: [vila_u/model/vila_u_arch.py:219-687]()

## Language Model Initialization

The language model is initialized alongside the vision tower and multimodal projector during the creation of a VILA-U model. The initialization process is handled by the `init_vlm` method, which uses configuration parameters to set up the appropriate language model.

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant VILA_U as VILA-U Model
    participant LLM as Language Model
    participant Tokenizer as Tokenizer
    
    Config->>VILA_U: Provide configuration
    VILA_U->>VILA_U: init_vlm(config)
    VILA_U->>VILA_U: get_model_config(config)
    VILA_U->>LLM: build_llm_and_tokenizer(llm_cfg, config)
    LLM-->>VILA_U: Return initialized LLM
    LLM->>Tokenizer: Initialize tokenizer
    Tokenizer-->>VILA_U: Return initialized tokenizer
    VILA_U->>VILA_U: post_config()
```

Sources: [vila_u/model/vila_u_arch.py:35-56]()

## Multimodal Input Processing

A key aspect of the language model integration is its ability to process multimodal inputs. When images or videos are involved, the following process occurs:

1. Visual inputs are encoded by the vision tower
2. The multimodal projector aligns these visual features with the language model's embedding space
3. The language model processes these aligned features alongside text tokens

This is primarily handled by the `prepare_inputs_labels_for_multimodal` method:

```mermaid
flowchart TD
    A["Input IDs + Images"] --> B["prepare_inputs_labels_for_multimodal"]
    B --> C{"Images Present?"}
    
    C -->|"Yes"| D["Identify Image Tokens"]
    D --> E["Call encode_images"]
    E --> F["Vision Tower processing"]
    F --> G["Multimodal Projector alignment"]
    G --> H["Prepare new input embeddings"]
    
    C -->|"No"| I["Pass through original inputs"]
    
    H & I --> J["Return processed inputs"]
    J --> K["Language Model Processing"]
```

Sources: [vila_u/model/vila_u_arch.py:220-461]()

## Embedding Combination Mechanism

When processing inputs that contain both text and visual elements, VILA-U uses a sophisticated approach to merge these different modalities. The language model receives specially prepared embeddings that combine text token embeddings and visual features.

The process involves identifying image token positions in the input, replacing those tokens with the corresponding visual features from the vision tower and multimodal projector, and then structuring the combined sequence for the language model to process.

This embedding combination helps the language model understand the relationship between text and visual content, enabling it to generate appropriate responses for multimodal queries.

Sources: [vila_u/model/vila_u_arch.py:284-440]()

## Generation Capabilities

The language model in VILA-U supports multiple generation tasks through a unified interface. The system includes several generation methods:

### Text Generation from Multimodal Inputs

The `generate_content` method handles understanding tasks where the model receives an image or video along with a text query and produces a textual response.

### Image Generation

The `generate_image_content` method enables text-to-image generation. It works by:
1. Tokenizing the input prompt
2. Using the language model to generate image tokens autoregressively
3. Decoding these tokens back into an image through the vision tower's components

### Video Generation

Similarly, the `generate_video_content` method enables text-to-video generation, following a similar process but producing multiple frames that form a video.

```mermaid
flowchart LR
    subgraph "Generate Methods"
        A["generate_content"] --> D["Text response"]
        B["generate_image_content"] --> E["Generated image"]
        C["generate_video_content"] --> F["Generated video"]
        
        A & B & C --> G["Language Model generate()"]
        
        B & C --> H["Token Decoding"]
        H --> I["Vision Tower Decoder"]
    end
```

Sources: [vila_u/model/vila_u_arch.py:557-686]()

## Tokenization and Special Tokens

The language model integration relies on special tokenization techniques to handle multimodal content. This includes:

1. Special tokens for image and video content (`DEFAULT_IM_START_TOKEN`, `DEFAULT_VI_START_TOKEN`, etc.)
2. Processing of conversations with embedded media
3. Handling of generation prompts for different modalities

The tokenization process converts conversations and prompts into a format that the language model can process, including special handling for image and video generation tasks.

```mermaid
flowchart TD
    A["Conversation with Media"] --> B["tokenize_conversation()"]
    B --> C{"Task Type?"}
    
    C -->|"Understanding"| D["Standard Tokenization"]
    C -->|"Image Generation"| E["Add Image Start Token"]
    C -->|"Video Generation"| F["Add Video Start Token"]
    
    D & E & F --> G["tokenizer_image_token()"]
    G --> H["Tokenized Input for LLM"]
```

Sources: [vila_u/utils/tokenizer.py:20-63]()

## Special Considerations for Training

During training, the language model can be selectively frozen or fine-tuned, depending on the configuration settings. The `freezed_module_patch` method ensures that if a module is meant to be frozen during training, it remains in evaluation mode even when the overall model is put into training mode.

This selective training approach can be useful for transferring knowledge from pretrained models while adapting specific components to new tasks.

| Module | Config Parameter | Effect when False |
|--------|------------------|-------------------|
| Language Model | `tune_language_model` | LLM remains in training mode with warning |
| Vision Tower | `tune_vision_tower` | Vision tower switched to eval mode |
| Multimodal Projector | `tune_mm_projector` | Projector switched to eval mode |

Sources: [vila_u/model/vila_u_arch.py:180-191]()

## Inference Flow for Understanding and Generation

The complete inference flow through the language model differs depending on whether the task is understanding or generation:

```mermaid
sequenceDiagram
    participant User
    participant Input as Input Processing
    participant VT as Vision Tower
    participant MP as Multimodal Projector
    participant LM as Language Model
    participant Decoder as Vision Decoder
    
    alt Image/Video Understanding
        User->>Input: Provide image/video + query
        Input->>VT: Process visual input
        VT->>MP: Visual features
        MP->>LM: Aligned embeddings
        Input->>LM: Text embeddings
        LM->>User: Generate text response
    else Text-to-Image Generation
        User->>Input: Provide text prompt
        Input->>LM: Tokenized prompt
        LM->>Decoder: Generate image tokens
        Decoder->>User: Decode to image
    else Text-to-Video Generation
        User->>Input: Provide text prompt
        Input->>LM: Tokenized prompt
        LM->>Decoder: Generate video tokens
        Decoder->>User: Decode to video frames
    end
```

Sources: [vila_u/model/vila_u_arch.py:558-671]()

## Summary

The language model integration in VILA-U represents a significant unification of traditionally separate components for understanding and generation tasks. By using a single autoregressive language model to handle text, image, and video content, VILA-U achieves:

1. Architectural simplicity compared to systems that use separate modules
2. Unified training across modalities
3. Flexibility to handle diverse tasks through a common interface

This integration is central to VILA-U's performance on both understanding and generation tasks while maintaining a streamlined architecture.

---

# Page: Data Processing and Training

# Data Processing and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vila_u/data/dataset.py](vila_u/data/dataset.py)

</details>



This document explains how data is processed, tokenized, and used for training the VILA-U unified foundation model. It covers the dataset infrastructure, data preprocessing pipeline, and the training workflows. For detailed information about the tokenization process specifically, see [Tokenization](#3.2).

## Overview of Data Processing and Training

VILA-U's data processing and training system is designed to handle diverse multimodal data including text, images, and videos for both understanding and generation tasks. The system supports a mixture of datasets, various preprocessing techniques, and both pretraining and supervised fine-tuning (SFT) workflows.

```mermaid
flowchart TD
    RawData["Raw Data Sources"] --> DataProcessing["Data Processing"]
    DataProcessing --> DatasetMixture["Datasets Mixture"]
    
    DatasetMixture --> DS1["LazySupervisedDataset"]
    DatasetMixture --> DS2["LazyMMC4Dataset"]
    DatasetMixture --> DS3["LazyVFlanDataset"] 
    DatasetMixture --> DS4["OpenVidGeneration"]
    DatasetMixture --> DS5["LazyGenerationDataset"]
    
    DS1 & DS2 & DS3 & DS4 & DS5 --> Collator["DataCollatorForSupervisedDataset"]
    Collator --> TokenizedBatch["Tokenized Batch Data"]
    
    TokenizedBatch --> Pretrain["Pretrain Script"]
    TokenizedBatch --> SFT["SFT Script"]
    
    Pretrain & SFT --> TrainedModel["VILA-U Trained Model"]
```

Sources: [vila_u/data/dataset.py:849-920]()

## Dataset System

VILA-U employs a flexible dataset system composed of multiple dataset classes designed for specific tasks and data formats.

### Dataset Hierarchy

```mermaid
classDiagram
    class Dataset {
        <<PyTorch Dataset>>
        __len__()
        __getitem__()
    }
    
    class LazySupervisedDataset {
        data_path: str
        image_folder: str
        tokenizer: PreTrainedTokenizer
        data_args: DataArguments
        list_data_dict: List
        __len__()
        __getitem__()
        modality_lengths()
        _load_video()
    }
    
    class LazyMMC4Dataset {
        data_path: str
        image_folder: str
        tokenizer: PreTrainedTokenizer
        data_args: DataArguments
        data_list: List
        __len__()
        __getitem__()
        modality_lengths()
    }
    
    class LazyVFlanDataset {
        data_path: str
        image_folder: str
        tokenizer: PreTrainedTokenizer
        data_args: DataArguments
        list_data_dict: List
        __len__()
        __getitem__()
    }
    
    class OpenVidGeneration {
        data_path: str
        tokenizer: PreTrainedTokenizer
        data_args: DataArguments
        num_video_frames: int
        __len__()
        __getitem__()
    }
    
    class LazyGenerationDataset {
        data_path: str
        tokenizer: PreTrainedTokenizer
        data_args: DataArguments
        dataset: VILAWebDataset
        __len__()
        __getitem__()
    }
    
    Dataset <|-- LazySupervisedDataset
    Dataset <|-- LazyMMC4Dataset
    Dataset <|-- LazyVFlanDataset
    Dataset <|-- OpenVidGeneration
    Dataset <|-- LazyGenerationDataset
```

Sources: [vila_u/data/dataset.py:174-759]()

### Dataset Classes

VILA-U utilizes the following dataset classes:

1. **LazySupervisedDataset** - General-purpose dataset for supervised learning with conversations that may include images or videos.
   - Loads data from JSON files with conversations
   - Supports image and video input processing
   - Handles video frame extraction and processing

2. **LazyMMC4Dataset** - Specialized for the multimodal C4 dataset.
   - Handles multimodal text with interleaved images
   - Processes base64-encoded images
   - Controls image token generation and label masking

3. **LazyVFlanDataset** - Handles Visual FLAN dataset format.
   - Supports both sharded and non-sharded data loading
   - Processes multiple images and video frames
   - Handles special conversational formats

4. **OpenVidGeneration** - Specialized for video generation tasks.
   - Extracts frames from video files
   - Processes captions paired with videos
   - Creates appropriate conversational format for generation

5. **LazyGenerationDataset** - Uses WebDataset format for image generation tasks.
   - Handles various image formats (.jpg, .png, .webp, etc.)
   - Processes captions paired with images
   - Creates conversational format suitable for generation

Sources: [vila_u/data/dataset.py:174-759]()

## Data Processing Pipeline

The data processing pipeline consists of several stages that transform raw data into model-ready inputs.

```mermaid
flowchart TD
    Input["Input Data"] --> DatasetType{{"Dataset Type"}}
    
    DatasetType -->|"Supervised Learning"| LoadJSON["Load JSON Data"]
    DatasetType -->|"MMC4"| LoadPickle["Load Pickle Data"]
    DatasetType -->|"VFlan"| LoadPickle2["Load Pickle Data"]
    DatasetType -->|"Video Generation"| LoadCSV["Load CSV Data"]
    DatasetType -->|"Image Generation"| LoadWebDataset["Load WebDataset"]
    
    LoadJSON & LoadPickle & LoadPickle2 & LoadCSV & LoadWebDataset --> ProcessImages["Process Images/Videos"]
    
    ProcessImages --> FormatConversation["Format Conversation"]
    FormatConversation --> TokenizeInput["Tokenize Input"]
    TokenizeInput --> CreateLabels["Create Labels"]
    CreateLabels --> CollateData["Collate Data into Batches"]
    
    CollateData --> ModelInput["Model-Ready Input"]
```

Sources: [vila_u/data/dataset.py:36-168](), [vila_u/data/dataset.py:763-847]()

### Data Loading and Preparation

The data loading process starts with `build_datasets()` which:

1. Reads data mixture configuration from `data_args`
2. Loads specified datasets from the mixture
3. Selects appropriate dataset class based on dataset type
4. Concatenates datasets using PyTorch's `ConcatDataset`
5. Stores sample lengths for potential weighted sampling

For training, the `make_supervised_data_module()` function creates both training and evaluation datasets and returns them along with a data collator.

Sources: [vila_u/data/dataset.py:849-920]()

### Image and Video Processing

Images and videos are processed using dedicated functions:

1. Images are processed using `process_image()`, which:
   - Loads the image (from file or memory)
   - Applies transformations based on model requirements
   - Returns a tensor representation

2. Videos are processed using `_load_video()` and `opencv_extract_frames()`, which:
   - Extract frames at specified intervals
   - Convert frames to PIL images
   - Process each frame like an image

The system supports multiple image formats (JPG, PNG, WebP, etc.) and handles both file paths and base64-encoded images.

Sources: [vila_u/data/dataset.py:211-228](), [vila_u/data/dataset.py:271-275]()

### Conversation Formatting

The system formats conversations using a structured approach:

1. For understanding tasks:
   - User's query is paired with image/video tokens
   - System processes conversations using `preprocess_multimodal()`
   - Formatted according to conversation templates

2. For generation tasks:
   - User's prompt is formatted as a conversation
   - Target is the image/video tokens
   - Special tokens mark the beginning and end of visual content

The conversation formatting is handled by the `preprocess()` and `preprocess_v1()` functions.

Sources: [vila_u/data/dataset.py:36-168]()

## Training Process

VILA-U supports both pretraining and supervised fine-tuning (SFT) training workflows.

### Training Workflow

```mermaid
sequenceDiagram
    participant DataLoader as "DataLoader"
    participant Datasets as "Dataset Mixture"
    participant Collator as "DataCollator"
    participant Trainer as "HF Trainer"
    participant Model as "VILA-U Model"
    
    Note over Trainer: Training starts
    
    loop For each epoch
        Trainer->>DataLoader: Get batch
        DataLoader->>Datasets: __getitem__(indices)
        Datasets-->>DataLoader: Raw samples
        DataLoader->>Collator: __call__(samples)
        
        Collator->>Collator: Pad input_ids
        Collator->>Collator: Pad labels
        Collator->>Collator: Create attention_mask
        Collator->>Collator: Process images
        
        Collator-->>DataLoader: Collated batch
        DataLoader-->>Trainer: Batch
        
        Trainer->>Model: Forward pass
        Model-->>Trainer: Loss
        Trainer->>Model: Backward pass
        Trainer->>Trainer: Optimizer step
    end
    
    Note over Trainer: Training complete
```

Sources: [README.md:95-103]()

### Data Collation

The `DataCollatorForSupervisedDataset` class is responsible for converting individual samples into batches suitable for training:

1. Collects input IDs, labels, and images from each instance
2. Ensures each image token in input IDs has a corresponding image
3. Pads sequences to the same length with appropriate padding tokens
4. Ensures images are properly aligned with their tokens
5. Creates attention masks for padded sequences
6. Handles additional metadata like generation labels if present

The collator validates that the number of images matches the number of image tokens in the input sequence to prevent misalignment issues.

Sources: [vila_u/data/dataset.py:763-847]()

### Training Scripts

The repository contains scripts for both pretraining and SFT:

1. **Pretraining** (`scripts/train/pretrain.sh`):
   - Uses a larger dataset mixture
   - Focuses on learning the core capabilities
   - Typically runs for more epochs

2. **Supervised Fine-Tuning** (`scripts/train/sft.sh`):
   - Runs after pretraining
   - Uses task-specific datasets
   - Adapts the model for specific types of inputs and outputs

Both scripts utilize distributed training with multiple GPUs for efficiency, as indicated by the `srun` commands in the README.

Sources: [README.md:95-103]()

## Special Considerations

### Handling Token Mismatches

The system includes safeguards for detecting and handling token mismatches, which can occur when:
- The tokenizer produces unexpected results
- Image tokens are not aligned with actual images
- Conversation structures don't match expectations

These cases are handled by either ignoring problematic samples or applying appropriate masking to prevent model confusion.

Sources: [vila_u/data/dataset.py:129-140]()

### Distributed Training Support

The dataset classes support distributed training by:
- Sharding datasets across multiple processes
- Ensuring each process gets a fair share of the data
- Tracking sample offsets to prevent duplication
- Handling world size and process rank appropriately

This allows efficient training on multi-GPU and multi-node systems.

Sources: [vila_u/data/dataset.py:409-420](), [vila_u/data/dataset.py:569-591]()

### Image and Video Token Handling

The system uses special tokens for images and videos:
- `DEFAULT_IMAGE_TOKEN` marks image positions
- `DEFAULT_IM_START_TOKEN` and `DEFAULT_IM_END_TOKEN` mark image boundaries
- `DEFAULT_VI_START_TOKEN` and `DEFAULT_VI_END_TOKEN` mark video boundaries
- `IGNORE_INDEX` marks positions to ignore during loss calculation

These tokens allow the model to distinguish between different modalities and properly align visual and textual content.

Sources: [vila_u/data/dataset.py:24-26]()

## Data Mixture Configuration

VILA-U uses a "mixture of datasets" approach where multiple datasets are combined for training. The dataset mixture is configured in `vila_u/data/datasets_mixture.py` and can be customized through the `data_mixture` and `eval_data_mixture` parameters.

The datasets in the mixture are weighted according to their sizes, and the mixture configuration controls:
- Which datasets are included
- How they are mixed
- Which tasks are emphasized

Sources: [vila_u/data/dataset.py:21-27](), [vila_u/data/dataset.py:855]()

This flexible approach allows VILA-U to learn from diverse data sources and handle multiple tasks within a unified framework.

---

# Page: Dataset System

# Dataset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vila_u/data/dataset.py](vila_u/data/dataset.py)

</details>



This document provides a comprehensive overview of the dataset system in VILA-U, a unified foundation model for visual understanding and generation. The dataset system is responsible for loading, processing, and batching various types of multimodal data (text, images, videos) for training and evaluation.

For information about tokenization used within the dataset system, see [Tokenization](#3.2).

## Dataset Architecture Overview

The VILA-U dataset system is designed to handle multiple dataset types with different structures while providing a unified interface for training. The system supports both understanding and generation tasks across text, image, and video modalities.

```mermaid
graph TD
    subgraph "Dataset System Architecture"
        A["make_supervised_data_module"] --> B["build_datasets"]
        B --> C{{"Dataset Types"}}
        
        C --> D["LazySupervisedDataset"]
        C --> E["LazyMMC4Dataset"]
        C --> F["LazyVFlanDataset"]
        C --> G["OpenVidGeneration"]
        C --> H["LazyGenerationDataset"]
        
        D & E & F & G & H --> I["Data Preprocessing"]
        I --> J["DataCollatorForSupervisedDataset"]
        J --> K["Batched Data for Training"]
    end
```

Sources: [vila_u/data/dataset.py:850-864](), [vila_u/data/dataset.py:867-921]()

## Dataset Classes

The system implements several dataset classes that inherit from PyTorch's `Dataset` class, each handling different data sources and formats:

```mermaid
classDiagram
    class Dataset {
        <<PyTorch>>
        __len__()
        __getitem__()
    }
    
    class LazySupervisedDataset {
        list_data_dict
        tokenizer
        data_args
        image_folder
        __len__()
        __getitem__()
        modality_lengths()
        _load_video()
    }
    
    class LazyMMC4Dataset {
        data_list
        tokenizer
        data_args
        image_folder
        __len__()
        __getitem__()
        modality_lengths()
    }
    
    class LazyVFlanDataset {
        list_data_dict
        tokenizer
        data_args
        image_folder
        __len__()
        __getitem__()
    }
    
    class OpenVidGeneration {
        csv_list
        data_path
        tokenizer
        data_args
        __len__()
        __getitem__()
    }
    
    class LazyGenerationDataset {
        dataset
        data_path
        tokenizer
        data_args
        __len__()
        __getitem__()
    }
    
    Dataset <|-- LazySupervisedDataset
    Dataset <|-- LazyMMC4Dataset
    Dataset <|-- LazyVFlanDataset
    Dataset <|-- OpenVidGeneration
    Dataset <|-- LazyGenerationDataset
```

Sources: [vila_u/data/dataset.py:174-327](), [vila_u/data/dataset.py:329-383](), [vila_u/data/dataset.py:386-528](), [vila_u/data/dataset.py:531-677](), [vila_u/data/dataset.py:680-760]()

### LazySupervisedDataset

This is the primary dataset class for supervised learning tasks. It handles a variety of data formats with images, videos, and text.

Key features:
- Loads data from JSON files
- Processes images and videos
- Handles conversation-style data format
- Supports image and video understanding tasks

Sources: [vila_u/data/dataset.py:174-327]()

### LazyMMC4Dataset

Specialized for handling the Multimodal C4 dataset, which contains text-image pairs.

Key features:
- Loads data from pickle files
- Handles sharded data for distributed training
- Processes base64-encoded images
- Supports text-image alignment

Sources: [vila_u/data/dataset.py:386-528]()

### LazyVFlanDataset

Handles the VFlan dataset format, which contains question-answer pairs with associated images or videos.

Key features:
- Supports sharded data loading
- Processes multiple images for video frames
- Handles base64-encoded images
- Supports QA conversation format

Sources: [vila_u/data/dataset.py:531-677]()

### OpenVidGeneration

Designed specifically for video generation tasks, using the OpenVid-1M dataset.

Key features:
- Loads data from CSV files
- Extracts frames from videos
- Processes image frames for video generation
- Creates appropriate token formats for video generation

Sources: [vila_u/data/dataset.py:329-383]()

### LazyGenerationDataset

Handles generation tasks using VILAWebDataset format.

Key features:
- Integrates with WebDataset format
- Processes images for generation tasks
- Handles multiple image formats (jpg, png, webp, etc.)
- Creates appropriate conversation format for generation

Sources: [vila_u/data/dataset.py:680-760]()

## Data Processing Flow

The dataset system implements a standardized flow for processing multimodal data:

```mermaid
flowchart TD
    A["Raw Data"] --> B["Load Data Sources"]
    B --> C{"Data Type?"}
    
    C -->|"Image Understanding"| D["Image Processing"]
    C -->|"Video Understanding"| E["Video Frame Extraction"]
    C -->|"Text Only"| F["Text Processing"]
    C -->|"Generation"| G["Caption + Image/Video Tokens"]
    
    D & E & F & G --> H["Preprocess Multimodal"]
    H --> I["Tokenize Input"]
    I --> J["Create Labels"]
    J --> K["Return Dictionary"]
    
    subgraph "Data Collator"
        K --> L["Pad Sequences"]
        L --> M["Create Attention Masks"]
        M --> N["Batched Data"]
    end
```

Sources: [vila_u/data/dataset.py:36-59](), [vila_u/data/dataset.py:62-157](), [vila_u/data/dataset.py:763-847]()

## Data Collation

The `DataCollatorForSupervisedDataset` class is responsible for combining individual samples into batches suitable for training:

1. Collects input IDs, labels, images, and texts from all instances
2. Validates that the number of images matches the number of image tokens
3. Pads sequences to uniform length
4. Creates attention masks
5. Handles special case for empty images

Key processing steps:
```
1. Collect input_ids, labels, images from instances
2. Verify image count matches IMAGE_TOKEN_INDEX count
3. Pad sequences using tokenizer.pad_token_id
4. Truncate to tokenizer.model_max_length
5. Create attention_mask from input_ids
6. Collect and process images
7. Return batched dictionary
```

Sources: [vila_u/data/dataset.py:763-847]()

## Dataset Building and Integration

The dataset system provides functions to build and integrate datasets into the training process:

### make_supervised_data_module

Creates a supervised data module with train and evaluation datasets:

```mermaid
flowchart LR
    A["make_supervised_data_module"] --> B["Register Dataset Mixtures"]
    B --> C["Build Train Datasets"]
    B --> D["Build Eval Datasets"]
    C & D --> E["Create Data Collator"]
    E --> F["Return Data Module Dict"]
```

Sources: [vila_u/data/dataset.py:850-864]()

### build_datasets

Builds datasets based on the specified configuration:

1. Parses the data mixture configuration
2. Loads appropriate dataset classes based on dataset_type
3. Creates dataset instances
4. Concatenates datasets into a single dataset
5. Stores sample length information for training args

Key dataset types and their corresponding classes:

| Dataset Type | Dataset Class |
|--------------|--------------|
| torch | LazySupervisedDataset |
| mmc4 | LazyMMC4Dataset |
| internal-generation | LazyGenerationDataset |
| openvid-generation | OpenVidGeneration |
| vflan | LazyVFlanDataset |

Sources: [vila_u/data/dataset.py:867-921]()

## Dataset Mixtures

The dataset system supports mixing multiple datasets during training, which is managed through the `datasets_mixture.py` module:

```mermaid
flowchart TD
    A["Data Mixture Configuration"] --> B["Register Dataset Mixtures"]
    B -->|"Split by '+'"| C["Individual Dataset Names"]
    C --> D["Retrieve Dataset Configurations"]
    D --> E["Create Dataset Instances"]
    E --> F["Concatenate Into Single Dataset"]
```

A dataset mixture configuration is specified as a string with dataset names separated by '+' (e.g., "vflan+mmc4"). Each dataset has its own configuration including data path, dataset type, and other settings.

Sources: [vila_u/data/dataset.py:867-921](), [vila_u/data/datasets_mixture.py]() (referenced but not provided in detail)

## Preprocessing Functions

Several key preprocessing functions are used throughout the dataset system:

### preprocess_multimodal

Processes sources containing multimodal data (text and images/videos):
- Ensures image tokens are properly formatted
- Adds image tokens to the beginning of sentences if needed
- Replaces image tokens with appropriate start/end tokens

Sources: [vila_u/data/dataset.py:36-59]()

### preprocess

Main preprocessing function that handles conversation format:
- Converts conversation format to prompts
- Tokenizes inputs
- Creates target tensors with appropriate masking
- Handles special tokens for images

Sources: [vila_u/data/dataset.py:148-156]()

### generate_video_prompt

Creates prompt templates for video inputs:
- Generates image tokens for each video frame
- Handles key frame intervals for efficiency

Sources: [vila_u/data/dataset.py:160-171]()

## Integration with Training

The dataset system integrates with the training process through the data module created by `make_supervised_data_module`. This module provides:

1. A training dataset (built from specified mixtures)
2. An evaluation dataset (optional)
3. A data collator for batching

Training scripts can then use this module with PyTorch's DataLoader to iterate through batches during training.

Sources: [vila_u/data/dataset.py:850-864]()

---

# Page: Tokenization

# Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vila_u/utils/tokenizer.py](vila_u/utils/tokenizer.py)

</details>



Tokenization in VILA-U refers to the process of converting different types of inputs (text, images, and videos) into token sequences that can be processed by the unified foundation model. This system enables VILA-U to handle both understanding and generation tasks across different modalities within a single framework.

For information about the dataset system that feeds data into the tokenization process, see [Dataset System](#3.1). For details on how the tokenized data is used in training, see [Training Process](#3.3).

## Tokenization Process Overview

VILA-U employs a unified tokenization approach that allows it to process both text and visual inputs (images and videos) through a single autoregressive next-token prediction framework. This unified system is central to VILA-U's ability to perform both understanding and generation tasks without requiring separate architectures.

```mermaid
flowchart TD
    A["Input"] --> B{"Input Type"}
    B -->|"Text"| C["Text Tokenization"]
    B -->|"Image"| D["Image Tokenization"]
    B -->|"Video"| E["Video Tokenization"]
    
    C --> F["Text Tokens"]
    D --> G["Image Tokens"]
    E --> H["Video Tokens"]
    
    F & G & H --> I["Unified Token Sequence"]
    I --> J["VILA-U Model Processing"]
```

Sources: [vila_u/utils/tokenizer.py]()

## Text Tokenization

Text tokenization in VILA-U converts natural language text into token IDs that can be processed by the language model component. The system uses the Hugging Face Transformers library for this purpose.

### Conversation Tokenization

For interactive tasks, VILA-U processes conversations using a structured format that distinguishes between different roles (human and AI). The `tokenize_conversation` function handles this by:

1. Processing a sequence of messages from different participants
2. Formatting them according to a conversation template
3. Adding special tokens when needed (e.g., for generation tasks)
4. Converting the formatted text into token IDs

```mermaid
sequenceDiagram
    participant M as "Messages"
    participant C as "Conversation Object"
    participant T as "Tokenizer"
    
    M->>C: Format messages
    Note over C: Add system prompt if needed
    Note over C: Arrange messages by role
    C->>C: Generate prompt text
    C->>T: Pass prompt text
    Note over T: Add special tokens if needed
    T->>T: Convert to token IDs
    T->>T: Return token tensor
```

Sources: [vila_u/utils/tokenizer.py:20-63]()

## Visual Tokenization

VILA-U employs a unified approach to handling visual inputs, using a "multi-token in, multi-token out" system that allows images and videos to be processed within the same token-based framework as text.

### Image Tokenization

For image understanding, images are processed through the vision tower and converted into visual tokens that are compatible with the language model. For image generation, the model generates image tokens that are later decoded into actual images.

When processing prompts for image generation, a special `DEFAULT_IM_START_TOKEN` is added to signal the model to start generating image tokens:

```mermaid
flowchart LR
    A["Text Prompt"] --> B["Tokenize Prompt"]
    B --> C["Add IM_START_TOKEN"]
    C --> D["Convert to Tensors"]
    D --> E["Pass to Model for Generation"]
```

Sources: [vila_u/utils/tokenizer.py:55-57]()

### Video Tokenization

Videos are processed as sequences of frames. For video generation, a special `DEFAULT_VI_START_TOKEN` is used to indicate video generation:

```mermaid
flowchart LR
    A["Text Prompt"] --> B["Tokenize Prompt"]
    B --> C["Add VI_START_TOKEN"]
    C --> D["Convert to Tensors"]
    D --> E["Pass to Model for Generation"]
```

Sources: [vila_u/utils/tokenizer.py:58-59]()

## Special Tokens and Handling

VILA-U uses several special tokens to manage different aspects of multimodal processing:

| Token | Purpose |
|-------|---------|
| `SENTINEL_TOKEN` | Used for detecting boundaries in conversations |
| `DEFAULT_IM_START_TOKEN` | Signals the start of image generation |
| `DEFAULT_VI_START_TOKEN` | Signals the start of video generation |
| `IGNORE_INDEX` | Used to mask certain tokens during loss calculation |

These special tokens are defined in `vila_u.constants` and are crucial for the model to distinguish between different types of content and tasks.

Sources: [vila_u/utils/tokenizer.py:7](), [vila_u/utils/tokenizer.py:55-61]()

## Tokenizer Implementation

The tokenization system in VILA-U is primarily implemented in the `vila_u/utils/tokenizer.py` file. Key functions include:

### `tokenize_conversation`

This function converts a sequence of messages into tokens for processing by the model:

```mermaid
flowchart TD
    A["Input Messages"] --> B["Strip Message Values"]
    B --> C["Create Conversation Object"]
    C --> D["Process Messages by Role"]
    D --> E{"Generation Type"}
    E -->|"Image Generation"| F["Add IM_START_TOKEN"]
    E -->|"Video Generation"| G["Add VI_START_TOKEN"]
    E -->|"Text Only"| H["No Special Token"]
    F & G & H --> I["Call tokenizer_image_token"]
    I --> J["Return Token Tensor"]
```

The function takes several parameters:
- `messages`: A sequence of message dictionaries
- `tokenizer`: The transformer tokenizer to use
- `add_generation_prompt`: Whether to add a prompt for generation
- `overrides`: Optional dictionary to override message values
- `no_system_prompt`: Whether to skip the system prompt
- `image_generation`: Whether this is for image generation
- `video_generation`: Whether this is for video generation

Sources: [vila_u/utils/tokenizer.py:20-63]()

### `infer_stop_tokens`

This utility function determines appropriate stop tokens for generation by analyzing a dummy conversation:

```mermaid
flowchart LR
    A["Call _maybe_add_sentinel_token"] --> B["Create Dummy Template"]
    B --> C["Initialize with EOS Token"]
    C --> D["Find Sentinel Token Positions"]
    D --> E["Extract Stop Tokens"]
    E --> F["Return Stop Token List"]
```

Sources: [vila_u/utils/tokenizer.py:71-80]()

## Integration with VILA-U Architecture

The tokenization system serves as a crucial bridge between raw inputs and the VILA-U model architecture. It enables the unified processing of different modalities through a single token-based framework.

```mermaid
flowchart TD
    A["Input (Text/Image/Video)"] --> B["Preprocessing"]
    B --> C["Tokenization"]
    
    subgraph "VILA-U Model"
        D["Vision Tower"] --> F["Multimodal Projector"]
        F --> G["Language Model"]
    end
    
    C --> D
    C --> G
    
    G --> H["Token Generation"]
    H --> I["Output (Text/Image/Video)"]
```

This unified tokenization approach is fundamental to VILA-U's ability to handle both understanding and generation tasks across different modalities without requiring separate architectures for each task type.

Sources: [README.md:6-20]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vila_u/data/dataset.py](vila_u/data/dataset.py)

</details>



This document details the training process of VILA-U, a unified foundation model for visual understanding and generation. It covers how the model is trained through both pretraining and supervised fine-tuning (SFT) stages. For information about the dataset system used during training, see [Dataset System](#3.1), and for tokenization details, see [Tokenization](#3.2).

## Overview of the Training Pipeline

VILA-U employs a two-stage training approach: pretraining and supervised fine-tuning. The training pipeline processes mixed datasets, tokenizes multimodal inputs, and trains the model using distributed computing resources.

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Datasets Mixing"]
    B --> C["Tokenization"]
    C --> D["Data Collation"]
    D --> E["Training Phases"]
    E --> F["Pretraining"]
    E --> G["Supervised Fine-Tuning (SFT)"]
    F & G --> H["Evaluation"]
```

Sources: [README.md:93-103](), [vila_u/data/dataset.py:850-865]()

## Dataset Processing for Training

Before training begins, VILA-U processes various types of multimodal datasets. The system supports several dataset types, including standard image-text pairs, video-text pairs, and generative datasets.

```mermaid
graph TD
    subgraph "Dataset Classes"
        C1["LazySupervisedDataset"] --> D1["Image/Text datasets"]
        C2["LazyMMC4Dataset"] --> D2["Web multimodal data"]
        C3["LazyVFlanDataset"] --> D3["Visual instruction data"]
        C4["OpenVidGeneration"] --> D4["Video generation data"]
        C5["LazyGenerationDataset"] --> D5["Image generation data"]
    end
    
    E["build_datasets Function"] --> C1
    E --> C2
    E --> C3
    E --> C4
    E --> C5
    
    E --> F["ConcatDataset"]
    F --> G["make_supervised_data_module"]
    G --> H["DataCollatorForSupervisedDataset"]
    H --> I["Batched Training Data"]
```

Sources: [vila_u/data/dataset.py:174-326](), [vila_u/data/dataset.py:329-383](), [vila_u/data/dataset.py:386-528](), [vila_u/data/dataset.py:531-677](), [vila_u/data/dataset.py:680-760]()

## Data Collation for Batching

The `DataCollatorForSupervisedDataset` class handles the preparation of mixed-modality batches for training. It processes text tokens and visual inputs, pads sequences, and prepares attention masks.

```mermaid
flowchart LR
    A["Dataset Samples"] --> B["DataCollatorForSupervisedDataset"]
    B --> C["Pad input_ids"]
    B --> D["Pad labels"]
    B --> E["Create attention_mask"]
    B --> F["Process image tokens"]
    C & D & E & F --> G["Batched Data"]
    G --> H["Training Loop"]
```

Sources: [vila_u/data/dataset.py:763-847]()

## Pretraining Process

Pretraining focuses on teaching the model to understand the relationship between visual and textual content. This phase uses large-scale multimodal datasets to learn general representations.

### Pretraining Data

The pretraining process uses a mixture of datasets that include:
- Image-text pairs from web data
- Video frames with descriptions
- Multimodal content from various sources

### Pretraining Configuration and Execution

Pretraining is executed using the `pretrain.sh` script with distributed training on multiple nodes:

```mermaid
sequenceDiagram
    participant User
    participant Script as pretrain.sh
    participant Slurm as Slurm Manager
    participant Nodes as Compute Nodes
    participant Model as VILA-U Model
    
    User->>Script: Execute pretrain.sh
    Script->>Slurm: Submit distributed job
    Slurm->>Nodes: Allocate 8 nodes with 8 GPUs each
    Nodes->>Model: Initialize model parameters
    loop Pretraining
        Nodes->>Model: Forward pass with multimodal data
        Model->>Nodes: Compute losses
        Nodes->>Model: Update parameters
        Nodes->>Nodes: Synchronize gradients across nodes
    end
    Nodes->>Script: Save checkpoint
```

Sources: [README.md:96-98]()

## Supervised Fine-Tuning (SFT) Process

Supervised fine-tuning adapts the pretrained model for specific tasks using instruction-based datasets. This process enhances the model's ability to follow instructions and generate appropriate responses.

### SFT Data

The SFT process uses more focused datasets:
- Visual instruction datasets
- Image generation datasets
- Video generation datasets

### SFT Configuration and Execution

Similar to pretraining, SFT is executed using the `sft.sh` script:

```mermaid
sequenceDiagram
    participant User
    participant Script as sft.sh
    participant Slurm as Slurm Manager
    participant Nodes as Compute Nodes
    participant Model as VILA-U Model
    
    User->>Script: Execute sft.sh
    Script->>Slurm: Submit distributed job
    Slurm->>Nodes: Allocate 8 nodes with 8 GPUs each
    Nodes->>Model: Load pretrained model
    loop Fine-tuning
        Nodes->>Model: Forward pass with instruction data
        Model->>Nodes: Compute task-specific losses
        Nodes->>Model: Update parameters
        Nodes->>Nodes: Synchronize gradients across nodes
    end
    Nodes->>Script: Save fine-tuned checkpoint
```

Sources: [README.md:100-102]()

## Data Processing During Training

During training, the system processes various types of inputs including images, videos, and text. The data processing pipeline handles tokenization, image processing, and video frame extraction.

```mermaid
flowchart TD
    subgraph "Input Processing"
        A1["Text Input"] --> B1["Tokenization"]
        A2["Image Input"] --> B2["Image Processing"]
        A3["Video Input"] --> B3["Frame Extraction"]
    end
    
    subgraph "Token Handling"
        B1 --> C1["Text Tokens"]
        B2 --> C2["Image Tokens"]
        B3 --> C3["Video Tokens"]
        C1 & C2 & C3 --> D["Combined Token Sequence"]
    end
    
    D --> E["Labels Creation"]
    D --> F["Attention Mask"]
    E & F --> G["Forward Pass"]
    G --> H["Loss Computation"]
    H --> I["Backward Pass"]
    I --> J["Parameter Update"]
```

Sources: [vila_u/data/dataset.py:36-59](), [vila_u/data/dataset.py:62-145](), [vila_u/data/dataset.py:211-227]()

## Distributed Training Configuration

VILA-U uses Slurm for distributed training across multiple nodes. The training scripts are configured to utilize 8 nodes with 8 GPUs per node for maximum parallelization.

### Distributed Data Handling

The dataset processing accounts for distributed training by properly sharding the data across multiple GPUs:

```mermaid
flowchart TD
    A["Full Dataset"] --> B["Shard by World Size"]
    B --> C["Process 0 Data"]
    B --> D["Process 1 Data"]
    B --> E["..."]
    B --> F["Process N-1 Data"]
    C & D & E & F --> G["Distributed Training"]
```

Sources: [vila_u/data/dataset.py:409-425](), [vila_u/data/dataset.py:569-585]()

## Training Data Mixtures

The training process uses a mixture of datasets that are specified in the training arguments. The `datasets_mixture.py` file defines these mixtures, and the `build_datasets` function creates the appropriate dataset combinations.

```mermaid
flowchart LR
    A["Training Arguments"] --> B["Data Mixtures"]
    B --> C["Dataset Registration"]
    C --> D["Dataset Building"]
    D --> E["Train Dataset"]
    D --> F["Eval Dataset"]
    E & F --> G["Training Loop"]
```

Sources: [vila_u/data/dataset.py:855-865](), [vila_u/data/dataset.py:867-920]()

## Evaluation During Training

During training, the model is periodically evaluated on validation datasets to monitor progress. After training is complete, the model can be evaluated using the `vila_u-eval` command-line tool.

```mermaid
sequenceDiagram
    participant Training
    participant Checkpoint as Model Checkpoint
    participant Eval as Evaluation Tool
    participant Metrics as Performance Metrics
    
    Training->>Checkpoint: Save model checkpoint
    Checkpoint->>Eval: Load model for evaluation
    Eval->>Eval: Run benchmark tests
    Eval->>Metrics: Compute accuracy, BLEU, etc.
    Metrics->>Training: Feedback for continued training
```

Sources: [README.md:85-89]()

## Required Data Preparation

Before starting the training process, users must prepare the necessary datasets. The preparation details are specified in the `vila_u/data/datasets_mixture.py` file, which defines the dataset mixtures and their configurations.

| Training Phase | Required Datasets | Location Configuration |
|----------------|------------------|------------------------|
| Pretraining    | MMC4, VFlan, etc. | Specified in datasets_mixture.py |
| SFT            | Visual instruction data | Specified in datasets_mixture.py |

Sources: [README.md:93-94](), [vila_u/data/dataset.py:21-27]()

## Command-Line Training Execution

The actual training commands use Slurm for job scheduling and resource allocation:

```
# Pretraining
srun -p your_slurm_partition -N 8 -t 04:00:00 -A your_slurm_account -J vila-u:pretrain --gpus-per-node 8 --exclusive --dependency singleton bash scripts/train/pretrain.sh &

# SFT
srun -p your_slurm_partition -N 8 -t 04:00:00 -A your_slurm_account -J vila-u:sft --gpus-per-node 8 --exclusive --dependency singleton bash scripts/train/sft.sh &
```

These commands allocate 8 nodes with 8 GPUs each, set a 4-hour time limit, and execute the respective training scripts.

Sources: [README.md:96-103]()

---

# Page: Image Tasks

# Image Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



This page provides a technical overview of how VILA-U handles image-related tasks, covering both image understanding and image generation capabilities. VILA-U employs a unified architecture that processes both types of image tasks through a common framework, unlike traditional approaches that use separate models for understanding and generation. For detailed information about video tasks, see [Video Tasks](#5).

## Core Image Processing Architecture

VILA-U processes image tasks through a unified architecture that enables both understanding and generation within the same model framework. This is achieved through a token-based representation system where images are processed as discrete tokens, similar to text.

```mermaid
flowchart LR
    subgraph "Image Tasks Architecture"
        direction LR
        Input["Input Source"] --> InputType{"Task Type"}
        
        InputType -->|"Understanding"| ImgUnderstanding["Image + Text Query"]
        InputType -->|"Generation"| ImgGeneration["Text Prompt"]
        
        ImgUnderstanding --> VisionTower["Vision Tower"]
        VisionTower --> Projector["Multimodal Projector"]
        Projector --> TokenizeVisual["Visual Tokens"]
        
        ImgGeneration --> LLMTextEncode["Text Token Encoding"]
        
        TokenizeVisual & LLMTextEncode --> LLM["Language Model"]
        
        LLM -->|"Understanding"| TextOutput["Text Response"]
        LLM -->|"Generation"| ImageTokens["Image Tokens"]
        
        ImageTokens --> VisionDecoder["Vision Token Decoder"]
        VisionDecoder --> GeneratedImage["Generated Image"]
    end
```

Sources: [README.md:5-20](), [inference.py:28-74]()

The key distinction in VILA-U's approach is the unified processing pipeline that handles both understanding and generation through the same autoregressive next-token prediction framework. This contrasts with traditional systems that use separate architectures (like diffusion models) for image generation.

## Image Understanding

Image understanding in VILA-U involves processing an input image along with a text query to generate a textual response that answers questions about the image content.

```mermaid
sequenceDiagram
    participant User
    participant InferenceScript as "inference.py"
    participant VILAModel as "VILA-U Model"
    participant VisionTower as "Vision Tower"
    participant Projector as "Multimodal Projector"
    participant LLM as "Language Model"
    
    User->>InferenceScript: Provide image_path and query
    InferenceScript->>VILAModel: generate_content([image, query])
    VILAModel->>VisionTower: Process image
    VisionTower->>Projector: Image embeddings
    Projector->>LLM: Aligned visual features + query
    LLM->>VILAModel: Generate text response
    VILAModel->>InferenceScript: Return text response
    InferenceScript->>User: Display response
```

Sources: [inference.py:53-57](), [README.md:64-66]()

The image understanding process follows these steps:
1. The image is processed by the Vision Tower to extract visual features
2. The Multimodal Projector aligns these visual features with the language model's embedding space
3. The Language Model processes the combined visual and textual information to generate a response

For in-depth details about image understanding implementation and capabilities, see [Image Understanding](#4.1).

## Image Generation

Image generation in VILA-U involves processing a text prompt to produce a corresponding image. Unlike many other systems that use diffusion models, VILA-U uses an autoregressive approach for generating images.

```mermaid
sequenceDiagram
    participant User
    participant InferenceScript as "inference.py"
    participant VILAModel as "VILA-U Model"
    participant LLM as "Language Model"
    participant VisionDecoder as "Vision Token Decoder"
    
    User->>InferenceScript: Provide prompt and generation parameters
    InferenceScript->>VILAModel: generate_image_content(prompt, cfg, num)
    VILAModel->>LLM: Process text prompt
    LLM->>VILAModel: Generate image tokens
    VILAModel->>VisionDecoder: Convert tokens to pixels
    VisionDecoder->>VILAModel: Return rendered image
    VILAModel->>InferenceScript: Return image tensor
    InferenceScript->>User: Save generated image(s)
```

Sources: [inference.py:70-72](), [README.md:74-76]()

The image generation process follows these steps:
1. The text prompt is processed by the Language Model
2. The Language Model generates a sequence of image tokens
3. These tokens are decoded into pixel values to form the final image

For detailed information about the image generation capabilities and implementation, see [Image Generation](#4.2).

## Code Structure and Implementation

The following diagram shows the relationship between the key code entities involved in image tasks:

```mermaid
graph TD
    subgraph "Code Architecture for Image Tasks"
        CLI["inference.py CLI Interface"] --> Model["VILA-U Model"]
        Model --> ImageUnderstanding["model.generate_content()"]
        Model --> ImageGeneration["model.generate_image_content()"]
        
        ImageUnderstanding --> ProcessImage["Process Image Input"]
        ProcessImage --> VisionTower["Vision Tower Encoding"]
        VisionTower --> Projector["Multimodal Projector"]
        
        ImageGeneration --> ProcessPrompt["Process Text Prompt"]
        ProcessPrompt --> TokenGeneration["Autoregressive Token Generation"]
        TokenGeneration --> ImageTokens["Image Token IDs"]
        ImageTokens --> TokenDecoder["Token-to-Pixel Decoder"]
        
        TokenDecoder & Projector --> SharedComponents["Shared Components"]
    end
```

Sources: [inference.py:28-74]()

### Command-Line Interface

Image tasks can be executed through the command-line interface provided by `inference.py`. The implementation handles both understanding and generation tasks based on the provided arguments:

For image understanding:
```
python inference.py --model_path path/to/your_downloaded_model --image_path assets/example_image1.jpg --query "Can you describe what is happening?"
```

For image generation:
```
python inference.py --model_path path/to/your_downloaded_model --prompt "A snowy mountain." --save_path path/to/save_images --generation_nums 8
```

Sources: [README.md:64-66](), [README.md:74-76](), [inference.py:28-42]()

## Integration with VILA-U System

Image tasks are fully integrated with the rest of the VILA-U architecture, sharing components with video tasks and leveraging the same underlying language model.

```mermaid
graph TD
    subgraph "VILA-U Image Tasks Integration"
        VLM["VILA-U Unified Foundation Model"] --> UnderstandingTasks["Understanding Tasks"]
        VLM --> GenerationTasks["Generation Tasks"]
        
        UnderstandingTasks --> ImgUnderstanding["Image Understanding"]
        UnderstandingTasks --> VidUnderstanding["Video Understanding"]
        
        GenerationTasks --> ImgGeneration["Image Generation"]
        GenerationTasks --> VidGeneration["Video Generation"]
        
        ImgUnderstanding & ImgGeneration --> ImageTasks["Image Tasks"]
        
        ImageTasks --> SharedComponents["Shared Components"]
        SharedComponents --> VisionTower["Vision Tower"]
        SharedComponents --> LLM["Language Model"]
        SharedComponents --> Projector["Multimodal Projector"]
    end
```

Sources: [README.md:1-31]()

Both image understanding and image generation share the same core components:
1. **Vision Tower**: Processes visual inputs and extracts features
2. **Multimodal Projector**: Aligns visual features with the language model's embedding space
3. **Language Model**: Processes the combined representations for both understanding and generation

This unified architecture enables efficient processing of image tasks while maintaining high performance on both understanding and generation capabilities.

## Key Parameters for Image Tasks

The following parameters can be configured when running image tasks:

| Parameter | Type | Description | Default | Used In |
|-----------|------|-------------|---------|---------|
| `--image_path` | string | Path to the input image file | None | Understanding |
| `--query` | string | Text query about the image | None | Understanding |
| `--temperature` | float | Temperature parameter for text generation | 0.9 | Understanding |
| `--top_p` | float | Top-p sampling parameter for text generation | 0.6 | Understanding |
| `--prompt` | string | Text prompt for image generation | None | Generation |
| `--cfg` | float | Classifier-free guidance scale for generation | 3.0 | Generation |
| `--generation_nums` | int | Number of images to generate | 1 | Generation |
| `--save_path` | string | Directory to save generated images | "generated_images/" | Generation |

Sources: [inference.py:28-42]()

These parameters allow fine-tuning of both the image understanding and generation processes to achieve desired results.

---

# Page: Image Understanding

# Image Understanding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/example_image1.jpg](assets/example_image1.jpg)
- [assets/example_image2.jpg](assets/example_image2.jpg)
- [inference.py](inference.py)

</details>



## Purpose and Scope

This document details how VILA-U processes and comprehends images, answering queries about image content. It covers the image understanding pipeline from input processing to response generation. For information about image generation capabilities, see [Image Generation](#4.2).

## Overview of Image Understanding in VILA-U

VILA-U's image understanding capability allows the model to process images alongside text queries and generate meaningful responses about the image content. This is one of the four core visual-language capabilities of the system, alongside video understanding, image generation, and video generation.

```mermaid
flowchart LR
    A["User Input"] --> B["Image + Text Query"]
    B --> C["VILA-U Model"]
    
    subgraph "VILA-U Pipeline"
        C --> D["Vision Tower"]
        D --> E["Multimodal Projector"]
        E --> F["Language Model"]
        F --> G["Response Generation"]
    end
    
    G --> H["Text Response about Image"]
```

Sources: [README.md:31-31](), [inference.py:53-56]()

## Image Understanding Pipeline

The image understanding process in VILA-U follows these steps:

1. **Input Processing**: The system accepts an image and a text query
2. **Image Encoding**: The Vision Tower processes the image to extract visual features
3. **Feature Alignment**: The Multimodal Projector aligns the visual features with the language model's embedding space
4. **Query Processing**: The Language Model processes the text query alongside the aligned visual features
5. **Response Generation**: The model generates a textual response to the query about the image

```mermaid
sequenceDiagram
    participant User
    participant Inference as "Inference Interface"
    participant VisionTower as "Vision Tower"
    participant Projector as "Multimodal Projector"
    participant LLM as "Language Model"
    
    User->>Inference: Provide image + query
    Inference->>VisionTower: Process image
    VisionTower->>Projector: Extract visual features
    Projector->>LLM: Align features with text space
    Inference->>LLM: Send text query
    LLM->>LLM: Process combined visual and text input
    LLM->>Inference: Generate text response
    Inference->>User: Return text response
```

Sources: [inference.py:53-56](), [README.md:64-66]()

## Technical Implementation

### Image Input Processing

When a user provides an image for understanding, the system creates a `vila_u.Image` object from the image path. This object, along with the user's query, is passed to the model's `generate_content` method.

```mermaid
flowchart LR
    A["Image Path"] --> B["vila_u.Image()"]
    C["User Query"] --> D["model.generate_content()"]
    B --> D
    D --> E["Text Response"]
```

Sources: [inference.py:54-56]()

### The Multi-Token Approach

VILA-U uses a unified "Multi-token in, Multi-token out" approach for both understanding and generation tasks. For image understanding:

1. **Input**: The model receives multiple tokens representing both the image and the text query
2. **Processing**: These tokens are processed together through the unified architecture
3. **Output**: The model generates text tokens autogressively as the response

This unified approach eliminates the need for separate understanding and generation components, simplifying the architecture while maintaining high performance.

```mermaid
flowchart TB
    subgraph "Image Understanding"
        A["Image Tokens"] --> C["VILA-U Unified Architecture"]
        B["Text Query Tokens"] --> C
        C --> D["Autoregressive Text Generation"]
        D --> E["Response Tokens"]
    end
```

Sources: [README.md:10-12]()

### Command Line Usage Example

To perform image understanding using the command line interface:

```
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/your_downloaded_model --image_path assets/example_image1.jpg --query "Can you describe what is happening?"
```

The system processes this command by:
1. Loading the specified model
2. Creating an image object from the provided path
3. Passing the image and query to the model
4. Generating and printing the response

Sources: [README.md:64-66](), [inference.py:44-56]()

## Integration with Core Architecture

The image understanding capability is integrated with VILA-U's core components, leveraging the unified architecture for all visual-language tasks.

```mermaid
flowchart TB
    subgraph "VILA-U Image Understanding Components"
        A["User Input"] --> B{"Input Type"}
        B -->|"Image + Query"| C["Image Understanding"]
        
        C --> D["Vision Tower"]
        D --> E["RQVAESIGLIPTransformer"]
        E --> F["Multimodal Projector"]
        F --> G["Language Model"]
        G --> H["Response"]
    end
```

Sources: [README.md:31-31]()

### Generation Configuration

The image understanding process can be fine-tuned through generation parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| temperature | 0.9 | Controls randomness in response generation |
| top_p | 0.6 | Controls diversity via nucleus sampling |

These parameters are set through the model's `default_generation_config` and can be adjusted through command line arguments.

Sources: [inference.py:34-35](), [inference.py:50-52]()

## Image Understanding in the VILA-U Pipeline

In the broader context of VILA-U, image understanding is part of the visual understanding capabilities, which also include video understanding. The image understanding component shares the vision tower and multimodal projector with other visual tasks, but uses them specifically for extracting and aligning features from still images.

```mermaid
graph TD
    subgraph "VILA-U System"
        A["VILA-U Unified Foundation Model"] --> B["Visual Understanding"]
        A --> C["Visual Generation"]
        
        B --> D["Image Understanding"]
        B --> E["Video Understanding"]
        
        subgraph "Image Understanding Pipeline"
            D --> F["Process Image Input"]
            F --> G["Extract Visual Features"]
            G --> H["Align with Text Space"]
            H --> I["Process Query"]
            I --> J["Generate Response"]
        end
    end
```

Sources: [README.md:31-31](), [inference.py:53-56]()

## Summary

VILA-U's image understanding capability leverages the unified foundation model architecture to process images and answer queries about them. By encoding images through the vision tower, aligning visual features with the language model space through the multimodal projector, and processing the combined input through the language model, VILA-U can generate contextually relevant responses about images. This capability is accessible through a simple API that takes an image and a text query as input and produces a text response as output.

---

# Page: Image Generation

# Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/method1.jpg](assets/method1.jpg)
- [inference.py](inference.py)
- [vila_u/model/vila_u_arch.py](vila_u/model/vila_u_arch.py)

</details>



This document details how VILA-U generates images from text prompts. Unlike traditional image generation models that use diffusion-based approaches, VILA-U employs an autoregressive token-based generation mechanism integrated within its unified foundation model. For information about image understanding (analyzing existing images), see [Image Understanding](#4.1).

## Overview of Image Generation in VILA-U

VILA-U generates images by treating image creation as a token prediction task, similar to text generation. When given a text prompt, the model autoregressively generates discrete visual tokens, which are then decoded into a complete image.

```mermaid
flowchart LR
    A["Text Prompt"] --> B["Tokenization"]
    B --> C["VILA-U Model"]
    C --> D["Language Model\nToken Generation"]
    D --> E["Visual Token Prediction"]
    E --> F["Token Decoding"]
    F --> G["Generated Image"]
    
    subgraph "Language Space"
        A
        B
    end
    
    subgraph "Generation Process"
        C
        D
        E
    end
    
    subgraph "Visual Space"
        F
        G
    end
```

Sources: [inference.py:73-75](), [vila_u/model/vila_u_arch.py:614-640]()

## Image Generation Architecture

The image generation capability is built upon the unified architecture of VILA-U, leveraging the same components used for understanding tasks but in a different configuration.

```mermaid
flowchart TD
    A["Text Prompt"] --> B["generate_image_content()"]
    B --> C["Tokenize Conversation"]
    C --> D["Create Input Batches"]
    D --> E["generate()"]
    E --> F["Language Model\nPredicts Image Tokens"]
    F --> G["Collect Image Token IDs"]
    G --> H["Vision Tower Decoding"]
    H --> I["Final Generated Image"]
    
    subgraph "VILA-U Components"
        J["LLM\n(Token Prediction)"] --- F
        K["Vision Tower\n(RQVAESIGLIPTransformer)"] --- H
        L["Token Embedding\nand Decoding"] --- H
    end
```

Sources: [vila_u/model/vila_u_arch.py:614-640](), [README.md:74-76]()

## Image Generation Process

The image generation process in VILA-U follows these specific steps:

1. **Text Prompt Processing**: The user's text prompt is formatted as a conversation and tokenized.
2. **Classifier-Free Guidance Setup**: The system prepares both the actual prompt and an empty prompt (for classifier-free guidance).
3. **Token Generation**: The language model predicts image tokens autoregressively.
4. **Token Decoding**: The generated token IDs are transformed into visual embeddings and decoded into pixel values.

### Detailed Generation Workflow

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "Tokenizer"
    participant LLM as "Language Model"
    participant VisionTower as "Vision Tower"
    
    User->>Tokenizer: Text Prompt
    Tokenizer->>LLM: Tokenized Prompt
    
    Note over Tokenizer,LLM: Also create CFG inputs (empty prompts)
    
    LLM->>LLM: Autoregressive Token Generation
    LLM->>VisionTower: Image Token IDs
    
    VisionTower->>VisionTower: Token Embedding
    VisionTower->>VisionTower: Cumulative Embedding
    VisionTower->>VisionTower: Reshape to Image Dimensions
    
    VisionTower->>User: Decoded Image
```

Sources: [vila_u/model/vila_u_arch.py:614-640](), [inference.py:26-75]()

## Implementation Details

### The `generate_image_content` Method

The core of image generation is implemented in the `generate_image_content` method which:

1. Takes a text prompt, a classifier-free guidance scale (`cfg`), and number of images to generate (`generation_nums`).
2. Prepares the input by tokenizing the prompt in a conversation format.
3. Creates inputs for classifier-free guidance by pairing meaningful prompts with empty prompts.
4. Generates image token IDs using the language model.
5. Processes these tokens through the vision tower to create visual embeddings.
6. Decodes the embeddings into actual images.

The method returns a tensor containing the generated images.

Sources: [vila_u/model/vila_u_arch.py:615-640]()

### Token-Based Image Generation

VILA-U uses a token-based approach for image generation:

1. The vision tower quantizes images into a fixed number of tokens (defined by `self.vision_tower.image_tokens`).
2. During generation, the language model predicts these tokens sequentially.
3. The predicted tokens are embedded and processed to form a coherent image representation.
4. The final embedding is structured as a 2D grid corresponding to image dimensions.
5. The vision tower's decoder converts these embeddings into RGB pixel values.

```mermaid
flowchart LR
    A["Image Token IDs"] --> B["Token Embedding"]
    B --> C["Cumulative Embedding"]
    C --> D["Reshape to Grid\n(√tokens × √tokens)"]
    D --> E["RQVAESIGLIPTransformer\nDecoder"]
    E --> F["Pixel Normalization"]
    F --> G["Final Image"]
    
    subgraph "Token Processing"
        A
        B
        C
    end
    
    subgraph "Image Reconstruction"
        D
        E
        F
        G
    end
```

Sources: [vila_u/model/vila_u_arch.py:633-639]()

## Classifier-Free Guidance

VILA-U employs classifier-free guidance to improve image generation quality:

1. For each prompt, the system generates two sets of predictions:
   - One conditioned on the actual user prompt
   - One conditioned on an empty prompt (unconditional)
2. These predictions are combined using the `cfg` parameter to balance between following the prompt and maintaining image quality.
3. Higher `cfg` values generally produce images that better match the prompt but may reduce image diversity.

Sources: [vila_u/model/vila_u_arch.py:617-632](), [inference.py:39]()

## Usage and Parameters

### Command Line Interface

To generate images using the command line:

```bash
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/your_downloaded_model --prompt "A snowy mountain." --save_path path/to/save_images --generation_nums 8
```

### Key Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| model_path | Path to the VILA-U model | Required |
| prompt | Text description of the image to generate | Required |
| save_path | Directory to save generated images | "generated_images/" |
| generation_nums | Number of images to generate | 1 |
| cfg | Classifier-free guidance scale (higher values follow prompt more closely) | 3.0 |

Sources: [inference.py:27-41](), [README.md:74-76]()

## Output Processing

Generated images are processed and saved as follows:

1. Each generated image is converted from the model's tensor format to a numpy array.
2. Colors are converted from RGB to BGR format (for OpenCV compatibility).
3. Images are saved as PNG files with sequential naming (image_0.png, image_1.png, etc.).

Sources: [inference.py:8-14]()

## Integration with VILA-U System

The image generation capability is fully integrated with the rest of the VILA-U system:

1. It uses the same language model, vision tower, and multimodal projector components as understanding tasks.
2. The unified approach allows for consistent performance across both understanding and generation tasks.
3. Generated images can be directly used in understanding tasks, creating a closed-loop system.

```mermaid
graph TD
    subgraph "VILA-U Unified Foundation Model"
        A["Model Components"]
        A --> B["Language Model"]
        A --> C["Vision Tower\n(RQVAESIGLIPTransformer)"]
        A --> D["Multimodal Projector"]
        
        E["Task Handlers"]
        E --> F["Image Understanding"]
        E --> G["Image Generation"]
        E --> H["Video Understanding"]
        E --> I["Video Generation"]
        
        B --- F & G & H & I
        C --- F & G & H & I
        D --- F & G & H & I
    end
    
    J["User Interface"] --> K["Text Prompt"]
    K --> G
    G --> L["Generated Image"]
    L --> F
    F --> M["Image Understanding Response"]
```

Sources: [vila_u/model/vila_u_arch.py:614-640](), [README.md:30-31]()

## Performance Considerations

When generating images with VILA-U, consider the following:

1. **Compute Requirements**: Image generation is computationally intensive and benefits from GPU acceleration.
2. **Batch Size**: The `generation_nums` parameter allows generating multiple images in a single batch, which is more efficient than sequential generation.
3. **Memory Usage**: Higher resolution images and larger batch sizes require more GPU memory.
4. **Generation Time**: Autoregressive generation requires predicting each token sequentially, which can be time-consuming for high-quality images.

Sources: [inference.py:39-41](), [vila_u/model/vila_u_arch.py:633-639]()

---

# Page: Video Tasks

# Video Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



## Overview

This page documents how VILA-U handles video-related tasks through its unified foundation model. VILA-U supports both video understanding (analyzing videos to answer queries) and video generation (creating videos from text prompts) using the same underlying architecture.

For information about image-related tasks, see [Image Tasks](#4).

Sources: [README.md:68-81]()

## Video Processing Architecture

VILA-U processes videos using its unified architecture that treats videos as sequences of frames. This approach allows the model to handle both understanding and generation tasks within a single framework.

```mermaid
flowchart TD
    subgraph "Video Processing in VILA-U"
        A["Video Input"] --> B["Frame Extraction"]
        B --> C["Vision Tower Processing"]
        C --> D["Visual Features"]
        D --> E["Multimodal Projector"]
        E --> F["Language Model Compatible Features"]
        
        G["Text Prompt/Query"] --> H["Text Tokenization"]
        
        F & H --> I["Language Model"]
        
        I --> J{"Task Type"}
        J -->|"Understanding"| K["Text Response Generation"]
        J -->|"Generation"| L["Video Token Generation"]
        L --> M["Token Decoding"]
        M --> N["Generated Video Frames"]
    end
```

The video processing architecture in VILA-U follows these key steps:
1. Video frames are extracted and processed through the vision tower
2. Visual features are aligned with the language model space via the multimodal projector
3. The language model processes these features along with text input
4. Based on the task, the model either generates text responses (understanding) or video tokens (generation)

Sources: [README.md:7-20](), [inference.py:58-62](), [inference.py:66-69]()

## Video Understanding

Video understanding in VILA-U enables the model to comprehend video content and respond to queries about it. This capability allows users to ask questions about video scenes, objects, actions, and narratives.

```mermaid
sequenceDiagram
    participant User
    participant Inference as "inference.py"
    participant VILA_Video as "vila_u.Video"
    participant Model as "VILA-U Model"
    
    User->>Inference: Provide video path and query
    Inference->>VILA_Video: Load video(video_path)
    VILA_Video->>Inference: Video object
    Inference->>Model: generate_content([video, query])
    Model->>Model: Process video frames
    Model->>Model: Encode query
    Model->>Model: Generate response
    Model->>Inference: Text response
    Inference->>User: Display response
```

### Key Components

- **Video Loading**: Using `vila_u.Video` class to load and preprocess video files
- **Frame Processing**: The vision tower processes video frames to extract visual features
- **Temporal Understanding**: The model incorporates temporal relationships between frames
- **Query Processing**: The language model interprets user queries in context of the video
- **Response Generation**: The model produces text responses that answer the query about the video content

### Usage Example

Video understanding can be invoked through the command line interface:

```
python inference.py --model_path path/to/model --video_path example_video.mp4 --query "What activities are shown in this video?"
```

Sources: [inference.py:58-62](), [README.md:68-72]()

## Video Generation

VILA-U can generate videos from text prompts using an autoregressive next-token prediction framework. This approach differs from many other models that use separate diffusion models for generation tasks.

```mermaid
flowchart LR
    subgraph "Video Generation Process"
        A["Text Prompt"] --> B["Text Tokenization"]
        B --> C["Language Model"]
        C --> D["Video Token Generation"]
        D --> E["Token Decoding"]
        E --> F["Generated Video Frames"]
        F --> G["Video Output"]
    end
```

### Generation Pipeline

```mermaid
flowchart TD
    A["User Prompt"] --> B["model.generate_video_content()"]
    B -->|"cfg=3.0"| C["Classifier-Free Guidance"]
    B -->|"generation_nums=N"| D["Multiple Generation"]
    
    C & D --> E["Autoregressive Generation"]
    E --> F["Video Token IDs"]
    F --> G["Token Decoding"]
    G --> H["Generated Video Frames"]
    H --> I["save_video()"]
    I --> J["Output Files"]
```

### Key Components

- **Prompt Processing**: The text prompt is tokenized and fed to the language model
- **Token Generation**: The model generates video token IDs in an autoregressive manner
- **Classifier-Free Guidance**: The `cfg` parameter controls the adherence to the prompt
- **Token Decoding**: The generated tokens are decoded into video frames
- **Multi-Generation**: The `generation_nums` parameter allows generating multiple videos for the same prompt

### Video Output Format

The generated videos are saved as a sequence of frames combined into a single image for easier visualization. Each row represents a different generated video.

### Usage Example

Video generation can be invoked through the command line interface:

```
python inference.py --model_path path/to/model --prompt "Fireworks in the air." --video_generation True --save_path generated_videos/
```

Sources: [inference.py:66-69](), [inference.py:17-24](), [README.md:79-81]()

## Code Implementation

The video task functionality is implemented through several key components in the codebase:

| Component | Purpose | Key Functions |
|-----------|---------|--------------|
| `vila_u.Video` | Loads and preprocesses video files | Constructor loads video from path |
| `model.generate_content()` | Handles both image and video understanding | Processes visual input with query |
| `model.generate_video_content()` | Specialized function for video generation | Generates video tokens from text prompt |
| `save_video()` | Utility function | Saves generated video frames to disk |

### Video Understanding Implementation

For video understanding, the workflow is:
1. Load video using `vila_u.Video(video_path)`
2. Generate response using `model.generate_content([video, query])`
3. Print the text response

### Video Generation Implementation

For video generation, the workflow is:
1. Generate video frames using `model.generate_video_content(prompt, cfg, generation_nums)`
2. Save the frames using `save_video(response, save_path)`

The `save_video` function:
- Takes the tensor of generated video frames
- Converts them to numpy arrays
- Concatenates frames horizontally
- Saves them as images with BGR color format for OpenCV compatibility

Sources: [inference.py:17-24](), [inference.py:58-62](), [inference.py:66-69]()

## Comparison with Image Tasks

While VILA-U uses a unified architecture for both image and video tasks, there are key differences in how videos are processed:

| Aspect | Image Processing | Video Processing |
|--------|------------------|-----------------|
| Input Format | Single frame | Sequence of frames |
| Temporal Dimension | Not present | Important for understanding actions and changes |
| Processing Complexity | Lower | Higher due to multiple frames |
| Generation Output | Single image | Sequence of related frames |

The unified approach allows VILA-U to leverage the same core components (vision tower, multimodal projector, language model) for both image and video tasks while adapting to the specific requirements of each modality.

Sources: [README.md:7-20](), [inference.py:53-73]()

---

# Page: Video Understanding

# Video Understanding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/example_video1.mp4](assets/example_video1.mp4)
- [assets/example_video2.mp4](assets/example_video2.mp4)
- [inference.py](inference.py)

</details>



## Purpose and Scope

This document details VILA-U's video understanding capabilities, explaining how the model processes and comprehends video content to answer queries about video clips. This page focuses solely on video understanding capabilities - for information about video generation, see [Video Generation](#5.2), and for image-related tasks, see [Image Understanding](#4.1) and [Image Generation](#4.2).

## Overview

Video understanding in VILA-U refers to the model's ability to process video inputs and respond to queries about their content. The system can analyze visual elements, temporal relationships, actions, and other aspects of videos to generate textual descriptions and answers.

```mermaid
flowchart TD
    A["Video Input"] --> B["Frame Extraction"]
    B --> C["Vision Tower Processing"]
    D["User Query"] --> E["Query Tokenization"]
    C --> F["Multimodal Feature Alignment"]
    E --> F
    F --> G["Language Model Processing"]
    G --> H["Text Response Generation"]
```

Sources: [inference.py:58-61](), [README.md:68-71]()

## Technical Implementation

### Video Processing Pipeline

VILA-U follows a multi-step process to understand videos:

1. **Video Loading**: The system loads and processes video files through the `vila_u.Video` class
2. **Frame Extraction**: Key frames are sampled from the video
3. **Visual Encoding**: The Vision Tower encodes video frames into visual embeddings
4. **Multi-modal Projection**: Visual embeddings are aligned with the language space
5. **Query Integration**: The user's query is processed alongside visual features
6. **Response Generation**: The language model generates a textual response based on the video content and query

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant VideoProcessor as "vila_u.Video"
    participant VisionTower as "Vision Tower"
    participant Projector as "Multimodal Projector"
    participant LLM as "Language Model"
    
    User->>CLI: Run inference.py with video_path and query
    CLI->>VideoProcessor: Create Video object with path
    VideoProcessor->>VideoProcessor: Extract frames
    CLI->>LLM: model.generate_content([video, query])
    VideoProcessor->>VisionTower: Process video frames
    VisionTower->>Projector: Output visual features
    Projector->>LLM: Align features with language space
    LLM->>LLM: Process query with visual context
    LLM->>CLI: Return generated text response
    CLI->>User: Display response
```

Sources: [inference.py:58-61]()

### Key Components

The video understanding system integrates several key components:

1. **Video Class**: `vila_u.Video` handles video file loading and preprocessing
2. **Vision Tower**: Processes video frames to extract visual features
3. **Multimodal Projector**: Aligns visual features with language space
4. **Language Model**: Interprets the combined visual and textual information to generate responses

## Usage

### Command Line Interface

The simplest way to use VILA-U for video understanding is through the command line:

```bash
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/model --video_path path/to/video.mp4 --query "Describe what happens in this video."
```

Key parameters include:
- `--model_path`: Path to the VILA-U model
- `--video_path`: Path to the video file
- `--query`: The question or prompt about the video
- `--temperature`: Controls randomness in response generation (default: 0.9)
- `--top_p`: Controls diversity in text generation (default: 0.6)

Sources: [inference.py:27-47](), [README.md:69-71]()

### API Usage

You can also use VILA-U programmatically:

```python
import vila_u

# Load the model
model = vila_u.load("path/to/model")

# Load video and generate response to query
video = vila_u.Video("path/to/video.mp4")
response = model.generate_content([video, "Describe what's happening in this video."])
print(response)
```

This approach allows integration of video understanding capabilities into custom applications or workflows.

Sources: [inference.py:58-61]()

## Technical Details

### Video Frame Handling

When processing videos, VILA-U extracts frames at appropriate intervals to capture the temporal nature of the content while managing computational resources. The exact frame sampling strategy balances coverage of the video content with processing efficiency.

```mermaid
graph TD
    A["Video Input"] --> B["Frame Extraction"]
    B --> C["Frame Selection Strategy"]
    C --> D1["Uniform Sampling"]
    C --> D2["Keyframe Detection"]
    D1 --> E["Selected Frames"]
    D2 --> E
    E --> F["Vision Tower Processing"]
    F --> G["Visual Embeddings"]
    G --> H["Multimodal Projector"]
    H --> I["Language-Aligned Features"]
    I --> J["Language Model"]
    J --> K["Response Generation"]
```

### Query Processing

The user's text query undergoes tokenization before being processed alongside the visual features derived from the video:

```mermaid
graph LR
    A["User Query"] --> B["Tokenization"]
    B --> C["Token Embeddings"]
    
    D["Video"] --> E["Vision Tower"]
    E --> F["Visual Embeddings"]
    F --> G["Multimodal Projector"]
    G --> H["Aligned Embeddings"]
    
    C --> I["Language Model"]
    H --> I
    I --> J["Response"]
```

## Example Use Cases

VILA-U's video understanding capabilities are useful for various applications, including:

1. **Video content analysis**: Describing actions, objects, and scenes in videos
2. **Temporal reasoning**: Understanding the sequence of events in a video
3. **Visual question answering**: Responding to specific queries about video content
4. **Accessibility applications**: Generating detailed descriptions for visually impaired users
5. **Content moderation**: Identifying potentially problematic content in videos

## Limitations

While VILA-U provides strong video understanding capabilities, users should be aware of certain limitations:

1. **Complex motion understanding**: Very rapid or subtle movements may be challenging to interpret
2. **Long-form video analysis**: Very long videos may exceed context length limitations
3. **Audio integration**: The current implementation focuses on visual information without audio processing
4. **Cultural context**: The model may not fully understand culturally specific gestures or references
5. **Technical quality**: Poor lighting or low-resolution videos may impact understanding quality

## Integration with Other Components

Video understanding in VILA-U is part of a comprehensive system that handles multiple modalities and tasks. This integration allows for combining video understanding with other capabilities:

| Related Component | Integration Point |
|-------------------|-------------------|
| Image Understanding | Shares Vision Tower and processing pipeline |
| Video Generation | Complementary capability using same model architecture |
| Language Model | Core component for generating responses to video queries |

Sources: [README.md:30-31]()

---

# Page: Video Generation

# Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/method2.jpg](assets/method2.jpg)
- [inference.py](inference.py)
- [vila_u/model/vila_u_arch.py](vila_u/model/vila_u_arch.py)

</details>



## Purpose and Scope

This document details the video generation system in VILA-U, which enables the model to create short videos from text prompts. This capability is part of VILA-U's unified architecture for visual generation tasks. For information about video understanding capabilities, see [Video Understanding](#5.1) instead. For image generation, see [Image Generation](#4.2).

## Overview

The video generation system in VILA-U uses the same autoregressive token-based generation approach that powers the text and image generation capabilities. Instead of using separate diffusion models typically employed in other systems, VILA-U generates videos directly by predicting sequences of visual tokens that are then decoded into frames.

```mermaid
flowchart TD
    A["Text Prompt"] --> B["Tokenization"]
    B --> C["VILA-U LLM"]
    C --> D["Video Token Generation"]
    D --> E["Token Decoding"]
    E --> F["Final Video Frames"]
    
    subgraph "Video Generation Pipeline"
    B
    C
    D
    E
    end
```

Sources: [vila_u/model/vila_u_arch.py:642-671](), [inference.py:37-41]()

## System Architecture

The video generation capability leverages the unified architecture of VILA-U, which consists of a language model for token prediction, a vision tower for visual encoding/decoding, and a multimodal projector to align visual and textual representations.

```mermaid
flowchart LR
    subgraph "Text-to-Video Generation"
        A["Text Prompt"] --> B["Tokenizer"]
        B --> C["Language Model"]
        C --> D["Video Token Sequence"]
        D --> E["Vision Tower Decoder"]
        E --> F["Generated Video Frames"]
    end
    
    subgraph "Key Components"
        LLM["Language Model\n(Token Prediction)"]
        VT["Vision Tower\n(RQVAESIGLIPTransformer)"]
        MP["Multimodal Projector\n(Alignment)"]
    end
    
    C --- LLM
    E --- VT
    LLM --- MP
    MP --- VT
```

Sources: [vila_u/model/vila_u_arch.py:642-671](), [README.md:10-20]()

## Video Generation Process

### 1. Input Processing

The system takes a text prompt as input and transforms it into a tokenized conversation format suitable for the language model. It also prepares a classifier-free guidance (CFG) input, which helps control the generation process.

```mermaid
sequenceDiagram
    participant User
    participant TokenizeConversation as "tokenize_conversation()"
    participant InputPreparation as "Input Preparation"
    
    User->>TokenizeConversation: Text Prompt
    TokenizeConversation->>InputPreparation: Tokenized Prompt
    TokenizeConversation->>InputPreparation: Tokenized CFG Input
    InputPreparation->>InputPreparation: Prepare Attention Masks
```

Sources: [vila_u/model/vila_u_arch.py:647-660]()

### 2. Token Generation

The language model generates a sequence of video tokens based on the input prompt. The number of tokens is determined by:
- The number of tokens per frame (defined by `vision_tower.image_tokens`)
- The number of frames to generate (set to 8 by default)

```mermaid
sequenceDiagram
    participant InputIDs as "Prepared Input IDs"
    participant GenerateMethod as "generate() Method"
    participant LLM as "Language Model"
    participant VideoTokens as "Generated Video Tokens"
    
    InputIDs->>GenerateMethod: Input IDs + Attention Mask
    GenerateMethod->>LLM: Request Token Generation
    Note over LLM: Autoregressive token prediction
    LLM->>VideoTokens: Video Token Sequence (tokens × frames)
```

Sources: [vila_u/model/vila_u_arch.py:662-663]()

### 3. Video Embedding and Decoding

The generated tokens are converted into visual embeddings and then decoded into actual video frames using the vision tower component:

```mermaid
flowchart TD
    A["Video Tokens"] --> B["RQTransformer Embedding"]
    B --> C["Cumulative Sum of Embeddings"]
    C --> D["Reshape to Frame Dimensions"]
    D --> E["RQVAE Decoding"]
    E --> F["Normalization and Scaling"]
    F --> G["Final Video Frames"]
```

Sources: [vila_u/model/vila_u_arch.py:664-670]()

## Detailed Implementation

### Video Token Generation

The video generation process uses the same autoregressive generation approach as text generation but outputs visual tokens. These tokens are processed through the vision tower's encoding and decoding components:

```
GENERATION_VIDEO_FRAMES = 8  # Default number of frames to generate
```

The model generates `vision_tower.image_tokens * GENERATION_VIDEO_FRAMES` tokens, where `vision_tower.image_tokens` represents the number of tokens per frame (typically 256 for a 16×16 grid of tokens).

The generated tokens are then processed by the RQ (Residual Quantization) transformer and RQVAE (Residual Quantized Variational Autoencoder) components of the vision tower to produce the final video frames.

Sources: [vila_u/model/vila_u_arch.py:644-671]()

### Video Output Format

The output video consists of 8 frames by default, with dimensions determined by the vision tower's configuration. The final output has the shape:

```
[batch_size, frames, channels, height, width]
```

Where:
- `batch_size` is the number of videos generated
- `frames` is the number of frames (default: 8)
- `channels` is 3 (RGB)
- `height` and `width` are determined by the vision tower's configuration

Sources: [vila_u/model/vila_u_arch.py:669-671](), [inference.py:17-24]()

## Usage

### Command Line Interface

To generate videos using the command line interface:

```bash
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/your_downloaded_model \
    --prompt "Fireworks in the air." \
    --video_generation True \
    --save_path path/to/save_videos \
    --cfg 3.0
```

Parameters:
- `--model_path`: Path to the downloaded VILA-U model
- `--prompt`: Text description of the video to generate
- `--video_generation`: Flag to enable video generation mode
- `--save_path`: Directory to save the generated videos
- `--cfg`: Classifier-free guidance scale (default: 3.0)

Sources: [inference.py:37-41](), [README.md:78-81]()

### Programmatic API Usage

To generate videos programmatically:

```python
import vila_u

# Load the model
model = vila_u.load("path/to/your_downloaded_model")

# Generate video
response = model.generate_video_content(
    prompt="Fireworks in the air.",
    cfg=3.0,
    generation_nums=1
)

# Save the video
# response shape: [batch_size, frames, channels, height, width]
```

Sources: [vila_u/model/vila_u_arch.py:642-671](), [inference.py:1-75]()

## Technical Details

### Classifier-Free Guidance

The video generation process employs classifier-free guidance, a technique that helps improve the quality and adherence to the text prompt:

1. For each video to generate, two token sequences are created:
   - One conditioned on the actual text prompt
   - One conditioned on an empty prompt (unconditional)
2. During inference, these two predictions are interpolated using the CFG scale parameter
3. Higher CFG values (e.g., 3.0) generally produce outputs that follow the prompt more closely

Sources: [vila_u/model/vila_u_arch.py:647-660]()

### Integration with Vision Tower

The video generation capability relies on the vision tower's RQVAE and transformer components to:

1. Process the generated tokens into meaningful visual embeddings
2. Decode these embeddings into actual video frames
3. Format the final output as a sequence of frames

The integration between the language model and vision tower is handled by the common token vocabulary and the multimodal projector.

Sources: [vila_u/model/vila_u_arch.py:664-671]()

## Limitations

Current implementation limitations:

1. Fixed number of frames (8) per generated video
2. No explicit control over video duration or frame rate
3. Limited ability to generate long, complex sequences with temporal coherence

For more detailed information about the vision tower that powers the video generation capability, please refer to the [Vision Tower](#2.1) documentation.

---

# Page: Usage and Deployment

# Usage and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment_setup.sh](environment_setup.sh)

</details>



This document provides a comprehensive guide for deploying and using the VILA-U unified foundation model. It covers deployment options, inference workflows, and practical usage instructions. For detailed installation steps, see [Installation and Setup](#6.1).

## Deployment Architecture Overview

VILA-U offers multiple deployment options to accommodate different use cases:

```mermaid
graph TD
    subgraph "VILA-U Deployment Architecture"
        A["User Input"] --> B["Interface Layer"]
        
        subgraph "Interface Layer"
            B1["inference.py\nCommand Line Interface"] 
            B2["app.py\nGradio Web Demo"]
            B3["vila_u Model Classes\nProgrammatic API"]
        end
        
        B --> C["Model Loading and Initialization"]
        
        C --> D["VILA-U Model"]
        
        subgraph "Model Components"
            D1["Vision Tower"]
            D2["Multimodal Projector"]
            D3["Language Model"]
        end
        
        D --> E["Task Handler"]
        
        subgraph "Task Handlers"
            E1["Image Understanding"]
            E2["Video Understanding"]
            E3["Image Generation"]
            E4["Video Generation"]
        end
        
        E --> F["Output Processing"]
        F --> G["Results"]
    end
```

Sources: [README.md:52-81]()

## Deployment Options

The following table summarizes the available deployment options for VILA-U:

| Deployment Option | Implementation | Use Cases | Features |
|-------------------|----------------|-----------|----------|
| Command Line Interface | `inference.py` | Batch processing, scripting, evaluation | All model capabilities (understanding and generation) |
| Gradio Web Demo | `app.py` | Interactive exploration, demonstrations | User-friendly interface for all capabilities |
| Programmatic API | VILA-U model classes | Application integration, custom workflows | Direct access to model functions |

### Command Line Interface

The primary command-line tool for VILA-U is `inference.py`, which supports all model capabilities:

```bash
# Image Understanding
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/vila-u-7b-256 --image_path assets/example_image1.jpg --query "Can you describe what is happening?"

# Video Understanding
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/vila-u-7b-256 --video_path assets/example_video1.mp4 --query "Describe this video."

# Image Generation
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/vila-u-7b-256 --prompt "A snowy mountain." --save_path path/to/save_images --generation_nums 8

# Video Generation
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/vila-u-7b-256 --prompt "Fireworks in the air." --video_generation True --save_path path/to/save_videos
```

For detailed CLI documentation, see [Command Line Interface](#6.2).

Sources: [README.md:64-81]()

### Gradio Web Demo

The Gradio-based web interface provides an interactive experience for exploring VILA-U's capabilities:

```bash
CUDA_VISIBLE_DEVICES=0 python app.py --model_path path/to/vila-u-7b-256
```

For detailed web demo instructions, see [Web Demo](#6.3).

Sources: [README.md:56-59]()

### Programmatic API

For integration into other applications, VILA-U provides a programmatic API via its model classes. For details, see [API Usage](#6.4).

## Inference Workflow

The following sequence diagram illustrates the typical workflow for using VILA-U:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Interface" as Interface
    participant "ModelLoader" as ModelLoader
    participant "VisionTower" as VisionTower
    participant "LanguageModel" as LLM
    participant "OutputHandler" as OutputHandler
    
    User->>Interface: Provide Input & Task Type
    Interface->>ModelLoader: Initialize Model
    
    ModelLoader->>VisionTower: Load Vision Tower
    ModelLoader->>LLM: Load Language Model
    
    alt Image/Video Understanding
        Interface->>VisionTower: Process Visual Input
        VisionTower->>LLM: Pass Visual Embeddings
        Interface->>LLM: Process Query with Visual Context
        LLM->>OutputHandler: Generate Text Response
        OutputHandler->>Interface: Return Formatted Response
    else Image Generation
        Interface->>LLM: Process Text Prompt
        LLM->>OutputHandler: Generate Image Tokens
        OutputHandler->>VisionTower: Decode Image Tokens
        VisionTower->>Interface: Return Generated Image
    else Video Generation
        Interface->>LLM: Process Text Prompt
        LLM->>OutputHandler: Generate Video Tokens
        OutputHandler->>VisionTower: Decode Video Frames
        VisionTower->>Interface: Return Generated Video
    end
    
    Interface->>User: Present Results
```

Sources: [README.md:64-81]()

## Quick Start Guide

### 1. Environment Setup

```bash
git clone https://github.com/mit-han-lab/vila-u
cd vila-u
./environment_setup.sh vila-u
```

The `environment_setup.sh` script:
- Creates a conda environment with Python 3.10
- Installs CUDA toolkit
- Installs FlashAttention2
- Installs VILA-U and its dependencies
- Installs evaluation tools (lmms-eval)
- Replaces specific transformers files for compatibility

Sources: [README.md:36-41](), [environment_setup.sh:1-35]()

### 2. Download Models

```bash
git lfs install
git clone https://huggingface.co/mit-han-lab/vila-u-7b-256
```

Sources: [README.md:43-50]()

### 3. Run Inference

```bash
# Example: Image Understanding
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/vila-u-7b-256 --image_path assets/example_image1.jpg --query "Can you describe what is happening?"
```

Sources: [README.md:64-66]()

## Evaluation

VILA-U provides a dedicated command-line tool for evaluating model performance on visual language benchmarks:

```bash
vila_u-eval -m path/to/model -c vicuna_v1 -ti local
```

For more details on the evaluation process and available options, refer to `vila_u/cli/eval.py`.

Sources: [README.md:84-89]()

## System Requirements

### Hardware Requirements
- CUDA-compatible GPU
- Recommended minimum 24GB GPU memory for the 7B model
- Sufficient disk space for model weights (~15GB)

### Software Requirements
- Python 3.10
- CUDA Toolkit
- Git LFS for model downloads
- Dependencies installed by environment_setup.sh, including:
  - FlashAttention2
  - Transformers (v4.36.2)
  - lmms-eval

Sources: [environment_setup.sh:1-35]()

## Model Variants

The primary model variant available on HuggingFace is:
- `vila-u-7b-256`: 7B parameter model with 256 visual tokens

Check the [HuggingFace collection](https://huggingface.co/collections/mit-han-lab/vila-u-7b-6716f7dd5331e4bdf944ffa6) for additional model variants.

Sources: [README.md:43-50]()

## Common Usage Patterns

The following diagram illustrates common usage patterns for each task type supported by VILA-U:

```mermaid
graph TD
    subgraph "VILA-U Usage Patterns"
        A["Input Type"] --> B["Image Understanding"]
        A --> C["Video Understanding"]
        A --> D["Image Generation"]
        A --> E["Video Generation"]
        
        B --> B1["1. Load image\n2. Formulate query\n3. Run inference.py with --image_path\n4. Get text response"]
        
        C --> C1["1. Load video\n2. Formulate query\n3. Run inference.py with --video_path\n4. Get text response"]
        
        D --> D1["1. Create text prompt\n2. Run inference.py with --prompt\n3. Specify --save_path\n4. Get generated images"]
        
        E --> E1["1. Create text prompt\n2. Run inference.py with --prompt\n3. Enable --video_generation\n4. Get generated video"]
    end
```

Sources: [README.md:64-81]()

For detailed instructions on specific deployment approaches, refer to the dedicated pages:
- [Installation and Setup](#6.1)
- [Command Line Interface](#6.2)
- [Web Demo](#6.3)
- [API Usage](#6.4)

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment_setup.sh](environment_setup.sh)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a comprehensive guide for installing and configuring the VILA-U environment. It covers the prerequisites, installation process, and model setup required to run the unified foundation model. For information about running the system after installation, see [Command Line Interface](#6.2) and [Web Demo](#6.3).

## System Requirements

Before installing VILA-U, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Python    | 3.8 or higher (3.10.14 recommended) |
| CUDA      | CUDA 12.2 or compatible version |
| GPU       | NVIDIA GPU with sufficient VRAM (at least 16GB recommended) |
| Disk Space | At least 50GB for model files and dependencies |

## Installation Process Overview

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Environment Setup"]
    B --> C["Install Dependencies"]
    C --> D["Download Models"]
    D --> E["Verify Installation"]
    
    subgraph "Environment Setup Options"
        F["Automated Setup\n(environment_setup.sh)"]
        G["Manual Setup\n(pip install)"]
    end
    
    B --- F
    B --- G
```

Sources: [README.md:36-41](), [environment_setup.sh:1-33]()

## Step 1: Clone the Repository

First, clone the VILA-U GitHub repository to your local machine:

```bash
git clone https://github.com/mit-han-lab/vila-u
cd vila-u
```

Sources: [README.md:38-39]()

## Step 2: Environment Setup

VILA-U provides two methods for setting up the environment:

### Method A: Automated Setup (Recommended)

The repository includes an environment setup script that creates a Conda environment and installs all required dependencies:

```bash
./environment_setup.sh vila-u
```

This script performs the following operations:
1. Creates a Conda environment named "vila-u" with Python 3.10.14
2. Installs CUDA toolkit (if needed)
3. Installs FlashAttention2
4. Installs the VILA-U package and its dependencies
5. Installs additional requirements for training and evaluation
6. Replaces specific transformers and deepspeed files to ensure compatibility

Sources: [environment_setup.sh:1-33](), [README.md:40-41]()

### Method B: Manual Setup

If you prefer to set up the environment manually, follow these steps:

1. Create and activate a Python environment:
   ```bash
   conda create -n vila-u python=3.10.14 -y
   conda activate vila-u
   ```

2. Install CUDA toolkit (optional if you already have it):
   ```bash
   conda install -c nvidia cuda-toolkit -y
   ```

3. Upgrade pip and setuptools:
   ```bash
   pip install --upgrade pip setuptools
   ```

4. Install FlashAttention2:
   ```bash
   pip install https://github.com/Dao-AILab/flash-attention/releases/download/v2.5.8/flash_attn-2.5.8+cu122torch2.3cxx11abiFALSE-cp310-cp310-linux_x86_64.whl
   ```

5. Install VILA-U and its dependencies:
   ```bash
   pip install -e ".[train,eval]"
   ```

6. Install additional dependencies:
   ```bash
   pip install git+https://github.com/EvolvingLMMs-Lab/lmms-eval.git
   pip install git+https://github.com/huggingface/transformers@v4.36.2
   ```

7. Replace transformers and deepspeed files:
   ```bash
   site_pkg_path=$(python -c 'import site; print(site.getsitepackages()[0])')
   cp -rv ./vila_u/train/transformers_replace/* $site_pkg_path/transformers/
   rm -rf $site_pkg_path/lmms_eval/models/mplug_owl_video/modeling_mplug_owl.py
   ```

Sources: [environment_setup.sh:1-33](), [pyproject.toml:1-45]()

## Step 3: Download Models

VILA-U models are hosted on HuggingFace. To download the model:

1. Install Git LFS (if not already installed):
   ```bash
   git lfs install
   ```

2. Clone the model repository:
   ```bash
   git clone https://huggingface.co/mit-han-lab/vila-u-7b-256
   ```

You can access additional models from the [VILA-U model collection](https://huggingface.co/collections/mit-han-lab/vila-u-7b-6716f7dd5331e4bdf944ffa6).

Sources: [README.md:43-50]()

## VILA-U Dependency Structure

```mermaid
graph TD
    A["VILA-U Package"] --> B["Core Dependencies"]
    A --> C["Optional Dependencies"]
    
    subgraph "Core Dependencies"
        B1["torch==2.3.0"]
        B2["torchvision==0.18.0"]
        B3["transformers>=4.36.2"]
        B4["accelerate==0.34.2"]
        B5["flash-attention==2.5.8"]
        B6["numpy==1.26.4"]
        B7["einops==0.6.1"]
        B8["timm==0.9.12"]
    end
    
    subgraph "Optional Dependencies"
        C1["Training\n(deepspeed, wandb)"]
        C2["Evaluation\n(lmms-eval)"]
        C3["UI\n(gradio)"]
    end
    
    B --> B1 & B2 & B3 & B4 & B5 & B6 & B7 & B8
    C --> C1 & C2 & C3
```

Sources: [pyproject.toml:15-27](), [pyproject.toml:33-35]()

## Step 4: Verify Installation

After completing the installation, you can verify that everything is set up correctly by running a simple inference test:

```bash
# Test image understanding
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/vila-u-7b-256 --image_path assets/example_image1.jpg --query "Can you describe what is happening?"
```

If the test runs without errors and produces a reasonable response, your installation is working correctly.

Sources: [README.md:64-66]()

## Installation File Structure

```mermaid
graph TD
    A["vila-u/\n(Root Directory)"] --> B["environment_setup.sh\n(Setup Script)"]
    A --> C["pyproject.toml\n(Dependencies Configuration)"]
    A --> D["inference.py\n(Inference Script)"]
    A --> E["app.py\n(Gradio Demo)"]
    A --> F["vila_u/\n(Package Directory)"]
    
    F --> G["cli/\n(Command Line Tools)"]
    F --> H["model/\n(Model Implementation)"]
    F --> I["train/\n(Training Scripts)"]
    F --> J["data/\n(Data Processing)"]
    
    G --> K["eval.py\n(Evaluation CLI)"]
```

Sources: [README.md:1-120](), [pyproject.toml:1-45](), [environment_setup.sh:1-33]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Flash Attention installation fails | Incompatible CUDA version | Ensure your CUDA version matches the required version (12.2) |
| Environment setup script fails | Missing execution permissions | Run `chmod +x environment_setup.sh` before executing |
| Model download fails | Git LFS not installed or initialized | Install Git LFS with `apt-get install git-lfs` and initialize with `git lfs install` |
| "CUDA out of memory" error | Insufficient GPU memory | Try using a GPU with more memory or reduce batch size |
| Module not found errors | Package installation issue | Ensure your environment is activated and all dependencies are installed |

### Getting Support

If you encounter persistent issues, you can:
- Open an issue on the [GitHub repository](https://github.com/mit-han-lab/vila-u)
- Check existing issues for similar problems and solutions

## Next Steps

After completing the installation and setup, you can:
- Try running the Gradio demo (see [Web Demo](#6.3))
- Use the command-line interface for inference (see [Command Line Interface](#6.2))
- Explore the API for programmatic access (see [API Usage](#6.4))

Sources: [README.md:52-81]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



This document provides comprehensive information about the command-line interface (CLI) tools available in the VILA-U repository. These tools enable users to perform inference and evaluation tasks directly from the command line without requiring a graphical interface.

For information about using the web interface, see [Web Demo](#6.3). For programmatic integration, see [API Usage](#6.4).

## Overview of CLI Tools

VILA-U provides two primary command-line tools:

1. **inference.py** - A script for running inference tasks (understanding and generation)
2. **vila_u-eval** - A utility for evaluating model performance on benchmarks

## inference.py Script

The `inference.py` script serves as the main entry point for command-line inference with VILA-U. It supports four primary functionalities:

1. Image Understanding: Processing images and answering queries about them
2. Video Understanding: Processing videos and answering queries about them
3. Image Generation: Creating images from text prompts
4. Video Generation: Creating videos from text prompts

### Command-line Arguments

The script uses Python's `argparse` library to parse command-line arguments that control its operation.

#### Common Arguments

| Argument | Description | Default | Required |
|----------|-------------|---------|----------|
| `--model_path` | Path to the VILA-U model checkpoint | None | Yes |

#### Understanding Task Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--image_path` | Path to the input image file | None |
| `--video_path` | Path to the input video file | None |
| `--query` | Question or prompt about the visual content | None |
| `--temperature` | Temperature parameter for text generation | 0.9 |
| `--top_p` | Top-p sampling parameter for text generation | 0.6 |

#### Generation Task Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--prompt` | Text prompt for image/video generation | None |
| `--video_generation` | Flag to enable video generation mode | False |
| `--cfg` | Classifier-free guidance scale for generation | 3.0 |
| `--save_path` | Directory to save generated content | "generated_images/" |
| `--generation_nums` | Number of outputs to generate | 1 |

Sources: [inference.py:27-41]()

### Usage Examples

#### Image Understanding

```bash
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/your_downloaded_model --image_path assets/example_image1.jpg --query "Can you describe what is happening?"
```

This command loads an image, passes it to the VILA-U model along with the query, and prints the generated text response.

Sources: [README.md:64-66](), [inference.py:53-57]()

#### Video Understanding

```bash
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/your_downloaded_model --video_path assets/example_video1.mp4 --query "Elaborate on the visual and narrative elements of the video in detail."
```

This command processes a video, sends it to the model with the specified query, and outputs the model's textual response.

Sources: [README.md:68-70](), [inference.py:58-62]()

#### Image Generation

```bash
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/your_downloaded_model --prompt "A snowy mountain." --save_path path/to/save_images --generation_nums 8
```

This command generates 8 images based on the prompt "A snowy mountain" and saves them to the specified directory.

Sources: [README.md:74-76](), [inference.py:70-73]()

#### Video Generation

```bash
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/your_downloaded_model --prompt "Fireworks in the air." --video_generation True --save_path path/to/save_videos
```

This command generates a video based on the prompt "Fireworks in the air" and saves it to the specified directory.

Sources: [README.md:78-80](), [inference.py:66-69]()

## inference.py Workflow

The following diagram illustrates the execution flow of the `inference.py` script:

```mermaid
flowchart TD
    CLI["Command Line Arguments"] --> Parser["ArgumentParser"]
    Parser --> TaskDetermination["Task Determination"]
    
    TaskDetermination -->|"args.image_path & args.query"| LoadImage["vila_u.Image()"]
    TaskDetermination -->|"args.video_path & args.query"| LoadVideo["vila_u.Video()"]
    TaskDetermination -->|"args.prompt & !args.video_generation"| ImagePrompt["Image Generation"]
    TaskDetermination -->|"args.prompt & args.video_generation"| VideoPrompt["Video Generation"]
    
    LoadImage --> ModelLoad["vila_u.load(args.model_path)"]
    LoadVideo --> ModelLoad
    ImagePrompt --> ModelLoad
    VideoPrompt --> ModelLoad
    
    ModelLoad --> InferenceType["Inference Method Selection"]
    
    InferenceType -->|"Understanding"| GenerateContent["model.generate_content()"]
    InferenceType -->|"Image Generation"| GenerateImage["model.generate_image_content()"]
    InferenceType -->|"Video Generation"| GenerateVideo["model.generate_video_content()"]
    
    GenerateImage --> SaveImage["save_image() Function"]
    GenerateVideo --> SaveVideo["save_video() Function"]
    
    GenerateContent --> PrintResponse["Print Response"]
    SaveImage --> SaveToPath["Save to args.save_path"]
    SaveVideo --> SaveToPath
```

Sources: [inference.py:27-75]()

## vila_u-eval Command

The `vila_u-eval` command is a utility for evaluating the VILA-U model on visual language benchmarks.

### Evaluation Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `-m`, `--model-path` | Path to the model checkpoint | `-m path/to/model` |
| `-c`, `--conv-mode` | Conversation mode for evaluation | `-c vicuna_v1` |
| `-ti`, `--test-init` | Test initialization method | `-ti local` |

### Evaluation Example

```bash
vila_u-eval -m path/to/model -c vicuna_v1 -ti local
```

For more details on available arguments and evaluation options, refer to the implementation in `vila_u/cli/eval.py`.

Sources: [README.md:86-89]()

## CLI Architecture

The following diagram shows the architecture of the command-line tools in VILA-U and their relationship to the underlying API:

```mermaid
flowchart TD
    CLITools["VILA-U CLI Tools"] --> InferenceScript["inference.py"]
    CLITools --> EvalCommand["vila_u-eval"]
    
    InferenceScript --> ImgUnderstanding["Image Understanding"]
    InferenceScript --> VidUnderstanding["Video Understanding"] 
    InferenceScript --> ImgGen["Image Generation"]
    InferenceScript --> VidGen["Video Generation"]
    
    EvalCommand --> EvalModule["Evaluation Module"]
    
    ImgUnderstanding --> ContentGenAPI["model.generate_content()"]
    VidUnderstanding --> ContentGenAPI
    ImgGen --> ImgGenAPI["model.generate_image_content()"]
    VidGen --> VidGenAPI["model.generate_video_content()"]
    
    ContentGenAPI --> VisionLanguageModel["VILA-U Model"]
    ImgGenAPI --> VisionLanguageModel
    VidGenAPI --> VisionLanguageModel
    
    VisionLanguageModel --> VisionTower["Vision Tower"]
    VisionLanguageModel --> LLM["Language Model"]
    VisionLanguageModel --> MultimodalProjector["Multimodal Projector"]
    
    ContentGenAPI --> TextOutput["Text Response"]
    ImgGenAPI --> ImageSaving["save_image()"]
    VidGenAPI --> VideoSaving["save_video()"]
    
    ImageSaving --> OutputFiles["Output Files"]
    VideoSaving --> OutputFiles
```

Sources: [inference.py](), [README.md:27-89]()

## Utility Functions in inference.py

The script includes two utility functions to handle saving the generated content:

1. `save_image()` (lines 8-14): Saves generated images to disk
2. `save_video()` (lines 17-24): Saves generated videos to disk

These functions convert the tensors returned by the model into appropriate image/video formats and save them to the specified directory.

Sources: [inference.py:8-24]()

## Execution Flow Sequence

```mermaid
sequenceDiagram
    participant User
    participant CLI as inference.py
    participant Model as VILA-U Model
    participant Utils as Utility Functions
    
    User->>CLI: Run with arguments
    CLI->>Model: Load model (vila_u.load)
    
    alt Image Understanding
        CLI->>Model: generate_content([image, query])
        Model->>CLI: Return text response
        CLI->>User: Display response
    else Video Understanding
        CLI->>Model: generate_content([video, query])
        Model->>CLI: Return text response
        CLI->>User: Display response
    else Image Generation
        CLI->>Model: generate_image_content(prompt, cfg, nums)
        Model->>CLI: Return image tensors
        CLI->>Utils: save_image(response, path)
        Utils->>User: Save images to disk
    else Video Generation
        CLI->>Model: generate_video_content(prompt, cfg, nums)
        Model->>CLI: Return video tensors
        CLI->>Utils: save_video(response, path)
        Utils->>User: Save videos to disk
    end
```

Sources: [inference.py:27-75]()

## Error Handling

The script includes basic error handling to validate inputs:
- It requires a model path to be provided (line 47)
- It requires either a query for understanding tasks or a prompt for generation tasks (line 74)
- For understanding tasks, it requires either an image or video path (line 64)

If any of these requirements are not met, the script raises a `ValueError` with an appropriate message.

Sources: [inference.py:44-74]()

---

# Page: Web Demo

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This document explains how to run and use the VILA-U web demo, which provides an intuitive graphical interface for interacting with the VILA-U unified foundation model. The web demo allows users to perform image understanding, video understanding, and image generation tasks through a browser-based interface. For command-line usage, see [Command Line Interface](#6.2).

## Overview

The VILA-U web demo is built using Gradio, a Python library for creating customizable ML web interfaces. It provides a user-friendly way to interact with the VILA-U model's capabilities without requiring programming knowledge.

```mermaid
flowchart TD
    subgraph "Web Demo Interface"
        A["User Interface"] --> B["Image Upload"]
        A --> C["Video Upload"]
        A --> D["Text Input"]
        A --> E["Chatbot Output"]
        A --> F["Action Buttons"]
        A --> G["Example Inputs"]
    end
    
    subgraph "VILA-U Model"
        H["Model Instance"] --> I["Image Understanding"]
        H --> J["Video Understanding"]
        H --> K["Image Generation"]
    end
    
    B & C & D --> F
    F --> H
    H --> E
```

Sources: [app.py:93-147]()

## Installation and Setup

Before running the web demo, ensure you have:

1. Cloned the VILA-U repository
2. Set up the environment using the provided script
3. Downloaded the VILA-U model from HuggingFace

```
git clone https://github.com/mit-han-lab/vila-u
cd vila-u
./environment_setup.sh vila-u
git lfs install
git clone https://huggingface.co/mit-han-lab/vila-u-7b-256
```

Sources: [README.md:36-50]()

## Launching the Web Demo

The web demo can be launched with a single command:

```
CUDA_VISIBLE_DEVICES=0 python app.py --model_path path/to/your_downloaded_model
```

The `--model_path` argument should point to your downloaded VILA-U model. Note that CUDA is required to run the demo, as specified in the check at [app.py:84-87]().

Sources: [README.md:56-59](), [app.py:80-88]()

## Interface Components

The web demo interface consists of several key components:

1. **Title and Links** - Header with links to the paper, project, GitHub, and models
2. **Media Upload Area** - For uploading images or videos for understanding tasks
3. **Chatbot Display** - Shows the conversation history and model outputs
4. **Text Input** - For entering questions or generation prompts
5. **Action Buttons** - Submit, Clear, and Retry
6. **Example Sections** - Pre-configured examples for different tasks

```mermaid
flowchart TD
    subgraph "VILA-U Web Demo UI Components"
        A["Gradio Blocks Interface"]
        A --> B["Title & Links Section"]
        A --> C["Media Upload Section"]
        C --> C1["image_input - Image Upload"]
        C --> C2["video_input - Video Upload"]
        A --> D["output_container - Chatbot Display"]
        A --> E["Input Controls Section"]
        E --> E1["question_input - Text Input"]
        E --> E2["submit_button"]
        E --> E3["clear_button"]
        E --> E4["retry_button"]
        A --> F["Examples Section"]
        F --> F1["Image Understanding Examples"]
        F --> F2["Video Understanding Examples"]
        F --> F3["Image Generation Examples"]
    end
```

Sources: [app.py:95-147]()

## Using the Web Demo

The web demo supports three main types of interactions:

### Image Understanding

1. Upload an image using the image upload area
2. Enter a question about the image in the text input field
3. Click "Submit" to get the model's response

### Video Understanding

1. Upload a video using the video upload area
2. Enter a question about the video in the text input field
3. Click "Submit" to get the model's response

### Image Generation

1. Leave the image and video upload areas empty
2. Enter a descriptive prompt in the text input field
3. Click "Submit" to generate an image based on your prompt

You can also click "Clear" to reset the interface or "Retry" to regenerate the last response.

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Gradio Interface"
    participant Model as "VILA-U Model"
    
    alt Image Understanding
        User->>Interface: Upload image
        User->>Interface: Enter question about image
        User->>Interface: Click Submit
        Interface->>Model: Call generate_content with image and query
        Model->>Interface: Return text response
        Interface->>User: Display response in chatbot
    else Video Understanding
        User->>Interface: Upload video
        User->>Interface: Enter question about video
        User->>Interface: Click Submit
        Interface->>Model: Call generate_content with video and query
        Model->>Interface: Return text response
        Interface->>User: Display response in chatbot
    else Image Generation
        User->>Interface: Enter image generation prompt
        User->>Interface: Click Submit
        Interface->>Model: Call generate_image_content with prompt
        Model->>Interface: Return generated image
        Interface->>User: Display generated image in chatbot
    end
```

Sources: [app.py:23-71]()

## Technical Architecture

The web demo connects the Gradio UI to the VILA-U model. Here's the data flow architecture:

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        A["Gradio UI Components"]
        B["User Input Handlers"]
        C["Response Formatters"]
        D["Example Templates"]
    end
    
    subgraph "Application Layer"
        E["generate_response Function"]
        F["clear_chat Function"]
        G["regenerate_last_answer Function"]
        H["Temporary File Management"]
    end
    
    subgraph "Model Layer"
        I["VILA-U Model"]
        J["Generation Config"]
        K["Image/Video Processor"]
    end
    
    A --> B
    B --> E
    E --> I
    I --> C
    C --> A
    D --> B
    
    F --> A
    G --> E
    H <--> E
```

The main components include:

1. **User Interface Layer**: Gradio components that handle user interactions
2. **Application Layer**: Functions that process inputs and manage the conversation flow
3. **Model Layer**: The VILA-U model that performs the actual understanding and generation tasks

Key functions:
- `generate_response`: [app.py:23-49]() - Handles different types of inputs and returns appropriate responses
- `clear_chat`: [app.py:52-53]() - Resets the interface
- `regenerate_last_answer`: [app.py:56-71]() - Regenerates the last response

Sources: [app.py:19-71](), [app.py:88-92]()

## Configuration Parameters

The web demo uses several configuration parameters that affect model behavior:

| Parameter | Value | Description |
|-----------|-------|-------------|
| CFG | 3.0 | Classifier-free guidance scale for image generation |
| TEMPERATURE | 0.9 | Controls randomness in text generation |
| TOP_P | 0.6 | Controls diversity via nucleus sampling |

These parameters are defined at [app.py:14-16]() and are used during inference.

## Online Demo

An online version of the web demo is available at [https://vila-u.mit.edu](https://vila-u.mit.edu), providing access to the VILA-U model without requiring local installation.

Sources: [README.md:3](), [README.md:26]()

## Examples

The web demo includes pre-configured examples for each task type:

1. Image Understanding Examples:
   - Example images with sample questions about their content

2. Video Understanding Examples:
   - Example videos with sample questions about their content

3. Image Generation Examples:
   - Sample prompts for generating various images

These examples can be found in [app.py:127-147]() and serve as good starting points for exploring the model's capabilities.

## Implementation Details

The web demo implementation uses several key functions:

1. `generate_response`: Main function that processes inputs and generates responses based on input type
2. `is_image_file`: Helper function to check if a file is an image
3. `cleanup`: Function to clean up temporary files on exit
4. Event handlers for button clicks

The demo also creates a temporary directory to store generated images, which is cleaned up when the application exits.

Sources: [app.py:19-92]()

---

# Page: API Usage

# API Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)
- [vila_u/model/vila_u_arch.py](vila_u/model/vila_u_arch.py)

</details>



This document provides technical documentation for programmatically interacting with the VILA-U model. It covers the core API methods, their parameters, and usage patterns for both understanding (image/video to text) and generation (text to image/video) tasks. For installation and setup information, see [Installation and Setup](#6.1). For command-line interface usage, see [Command Line Interface](#6.2).

## API Architecture Overview

```mermaid
flowchart TB
    User["Application Code"] --> LoadModel["vila_u.load()"]
    LoadModel --> ModelInstance["VILA-U Model Instance"]
    ModelInstance --> Tasks["API Tasks"]
    
    Tasks --> UnderstandingTasks["Understanding Tasks"]
    Tasks --> GenerationTasks["Generation Tasks"]
    
    UnderstandingTasks --> GenerateContent["generate_content()"]
    GenerateContent --> ImgUnderstanding["Image Understanding"]
    GenerateContent --> VidUnderstanding["Video Understanding"]
    
    GenerationTasks --> GenerateImageContent["generate_image_content()"]
    GenerationTasks --> GenerateVideoContent["generate_video_content()"]
    
    ImgUnderstanding --> |"Input: Image + Query\nOutput: Text"| TextResponse["Text Response"]
    VidUnderstanding --> |"Input: Video + Query\nOutput: Text"| TextResponse
    
    GenerateImageContent --> |"Input: Text Prompt\nOutput: Images"| ImageOutput["Generated Images"]
    GenerateVideoContent --> |"Input: Text Prompt\nOutput: Videos"| VideoOutput["Generated Videos"]
```

Sources: [vila_u/model/vila_u_arch.py:594-612](), [vila_u/model/vila_u_arch.py:615-640](), [vila_u/model/vila_u_arch.py:643-671]()

## Loading the Model

The first step to using the VILA-U API is to load the model:

```python
import vila_u

model = vila_u.load("path/to/your_downloaded_model")
```

The loaded model provides methods for both understanding and generation tasks. The model is loaded with default generation configurations that can be customized as needed.

Sources: [inference.py:44-47]()

## Understanding Tasks API

Understanding tasks involve providing an image or video along with a text query to generate a text response.

### Data Flow for Understanding Tasks

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Media as "vila_u.Image/Video"
    participant Model as "VILA-U Model"
    participant VisionTower as "Vision Tower"
    participant MMProjector as "MM Projector"
    participant LLM as "Language Model"
    
    App->>Media: Create Image/Video object
    App->>Model: generate_content([image/video, query])
    Model->>Model: extract_media()
    Model->>VisionTower: process_images()
    VisionTower->>Model: encoded_images
    
    Model->>Model: tokenize_conversation()
    Model->>Model: generate()
    Model->>VisionTower: encode_images()
    VisionTower->>Model: image_features
    Model->>MMProjector: project(image_features)
    MMProjector->>Model: aligned_features
    
    Model->>LLM: process with combined features
    LLM->>Model: output_ids
    Model->>App: decoded text response
```

Sources: [vila_u/model/vila_u_arch.py:594-612](), [vila_u/model/vila_u_arch.py:558-591](), [vila_u/model/vila_u_arch.py:192-204]()

### Image Understanding Example

```python
from vila_u import Image

# Load an image
image = Image("path/to/image.jpg")

# Ask a question about the image
response = model.generate_content([image, "Can you describe what is happening in this image?"])

# Print the response
print(response)
```

Sources: [inference.py:53-56]()

### Video Understanding Example

```python
from vila_u import Video

# Load a video
video = Video("path/to/video.mp4")

# Ask a question about the video
response = model.generate_content([video, "Describe what happens in this video."])

# Print the response
print(response)
```

Sources: [inference.py:58-61]()

### Understanding API Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| prompt | List | A list containing media objects (Image or Video) and a text query string |
| generation_config | GenerationConfig | Optional configuration for text generation (temperature, top_p, etc.) |

Sources: [vila_u/model/vila_u_arch.py:594-612]()

## Generation Tasks API

Generation tasks involve providing a text prompt to generate either images or videos.

### Data Flow for Generation Tasks

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Model as "VILA-U Model"
    participant Tokenizer as "Tokenizer"
    participant LLM as "Language Model"
    participant VisionTower as "Vision Tower"
    
    App->>Model: generate_image_content/generate_video_content(prompt)
    Model->>Tokenizer: tokenize_conversation()
    Tokenizer->>Model: input_ids
    
    Model->>LLM: generate()
    LLM->>Model: image/video_ids
    
    Model->>VisionTower: decode tokens
    VisionTower->>Model: image/video embeds
    Model->>VisionTower: decode embeds to pixels
    VisionTower->>Model: pixel data
    
    Model->>App: return generated media
```

Sources: [vila_u/model/vila_u_arch.py:615-640](), [vila_u/model/vila_u_arch.py:643-671]()

### Image Generation Example

```python
# Generate an image from a text prompt
images = model.generate_image_content(
    prompt="A serene mountain landscape with snow-capped peaks reflected in a clear lake.",
    cfg=3.0,           # Classifier-free guidance scale
    generation_nums=4  # Number of images to generate
)

# Save the generated images (images is a tensor of shape [batch_size, 3, height, width])
# You can use libraries like PIL or OpenCV to save the images
```

Sources: [inference.py:74-72](), [vila_u/model/vila_u_arch.py:615-640]()

### Video Generation Example

```python
# Generate a video from a text prompt
videos = model.generate_video_content(
    prompt="A timelapse of a blooming flower.",
    cfg=3.0,           # Classifier-free guidance scale
    generation_nums=1  # Number of videos to generate
)

# Save the generated videos (videos is a tensor of shape [batch_size, frames, 3, height, width])
# You can use libraries like OpenCV or torchvision to save the videos
```

Sources: [inference.py:66-69](), [vila_u/model/vila_u_arch.py:643-671]()

### Generation API Parameters

#### Image Generation

| Parameter | Type | Description |
|-----------|------|-------------|
| prompt | str | Text prompt describing the image to generate |
| cfg | float | Classifier-free guidance scale (default: 3.0). Higher values increase adherence to the prompt but might reduce diversity |
| generation_nums | int | Number of images to generate (default: 1) |

#### Video Generation

| Parameter | Type | Description |
|-----------|------|-------------|
| prompt | str | Text prompt describing the video to generate |
| cfg | float | Classifier-free guidance scale (default: 3.0). Higher values increase adherence to the prompt but might reduce diversity |
| generation_nums | int | Number of videos to generate (default: 1) |

Sources: [vila_u/model/vila_u_arch.py:615-640](), [vila_u/model/vila_u_arch.py:643-671]()

## Advanced Configuration

### Generation Config

The VILA-U model comes with default generation configurations, but these can be customized:

```python
from transformers import GenerationConfig

# Create a custom generation config
generation_config = GenerationConfig(
    temperature=0.7,
    top_p=0.9,
    max_length=512,
    # Other parameters as needed
)

# Use the custom config for generation
response = model.generate_content([image, query], generation_config=generation_config)
```

Sources: [vila_u/model/vila_u_arch.py:673-686]()

### Key Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| temperature | float | 0.9 | Controls randomness in generation. Higher values increase diversity, lower values make output more deterministic |
| top_p | float | 0.6 | Nucleus sampling parameter. Only the most probable tokens with cumulative probability ≤ top_p are considered |
| max_length | int | Model-dependent | Maximum length of generated text (in tokens) |

Sources: [inference.py:34-35](), [vila_u/model/vila_u_arch.py:673-686]()

## Model Architecture Components

```mermaid
classDiagram
    class vila_u {
        +load(model_path)
        +Image(image_path)
        +Video(video_path)
    }
    
    class VILAUModel {
        -LLM llm
        -VisionTower vision_tower
        -MMProjector mm_projector
        -Tokenizer tokenizer
        +generate_content(prompt)
        +generate_image_content(prompt, cfg, generation_nums)
        +generate_video_content(prompt, cfg, generation_nums)
        +generate(input_ids, images, attention_mask, cfg)
        +encode_images(images, image_ids)
        -default_generation_config
    }
    
    class VisionTower {
        -RQVAESIGLIPTransformer vision_tower
        -ImageProcessor image_processor
        +__call__(images, vocab_size)
    }
    
    class MMProjector {
        +__call__(image_features)
    }
    
    vila_u --> VILAUModel: loads
    VILAUModel --> VisionTower: has
    VILAUModel --> MMProjector: has
```

Sources: [vila_u/model/vila_u_arch.py:34-217](), [vila_u/model/vila_u_arch.py:219-686]()

## Error Handling

When using the VILA-U API, be aware of these common error scenarios:

1. **Model Path Errors**: Ensure the model path provided to `vila_u.load()` is correct
2. **Input Validation Errors**: When no images/videos or queries are provided to `generate_content()`
3. **Resource Errors**: Insufficient GPU memory for large models or generation tasks
4. **Input Format Errors**: Images or videos in unsupported formats

Example error handling:

```python
try:
    model = vila_u.load("path/to/model")
    response = model.generate_content([image, query])
except ValueError as e:
    print(f"Input error: {e}")
except RuntimeError as e:
    print(f"Runtime error (possibly GPU memory): {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

Sources: [inference.py:44-74]()

## Performance Considerations

- The `cfg` parameter in generation tasks significantly impacts generation quality and speed. Higher values produce outputs more aligned with the prompt but may take longer to generate.
- Generation of multiple images (`generation_nums > 1`) increases memory usage proportionally.
- Video generation is more memory-intensive than image generation due to processing multiple frames.
- For video understanding, longer videos require more processing time and memory.

Sources: [vila_u/model/vila_u_arch.py:615-671]()