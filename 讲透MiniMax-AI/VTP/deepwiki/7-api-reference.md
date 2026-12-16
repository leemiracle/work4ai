<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/VTP · page 7 API Reference · fetched 2026-12-14 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides comprehensive API documentation for the VTP (Visual Tokenizer Pre-training) model and its core components. It covers class interfaces, methods, parameters, return types, and usage patterns for the three primary use cases: reconstruction, zero-shot classification, and feature extraction.

For higher-level conceptual information about VTP's three learning paradigms, see [Core Concepts](#3). For practical examples of using these APIs, see [VTP Model Usage](#4) and its sub-pages.

---

## Overview of API Organization

The VTP API is organized into three functional categories based on the three learning paradigms:

| Category | Primary Classes | Key Methods | Documentation |
|----------|----------------|-------------|---------------|
| **Model Configuration** | `VTPConfig`, `VTPModel` | `from_pretrained()`, `from_config()` | [Model Classes](#model-classes) |
| **Reconstruction** | `VTPModel` | `get_reconstruction_latents()`, `get_latents_decoded_images()` | [Reconstruction API](#reconstruction-api) |
| **Zero-Shot Classification** | `VTPModel` | `get_clip_image_feature()`, `get_clip_text_feature()` | [CLIP API](#clip-api) |
| **SSL Feature Extraction** | `VTPModel` | `get_last_layer_feature()`, `get_intermediate_layers_feature()` | [Feature Extraction API](#feature-extraction-api) |

---

## API Architecture Diagram

```mermaid
graph TB
    subgraph "Model Loading"
        Config["VTPConfig"]
        Model["VTPModel.from_pretrained()"]
        Config --> Model
    end
    
    subgraph "Model Components"
        Trunk["model.trunk<br/>(Vision Encoder)"]
        PixelDec["model.pixel_decoder<br/>(Pixel Decoder)"]
        TextTrans["model.text_transformer<br/>(Text Encoder)"]
        Model --> Trunk
        Model --> PixelDec
        Model --> TextTrans
    end
    
    subgraph "Reconstruction API"
        EncLatents["get_reconstruction_latents()"]
        DecLatents["get_latents_decoded_images()"]
        Trunk --> EncLatents
        PixelDec --> DecLatents
    end
    
    subgraph "CLIP API"
        ClipImg["get_clip_image_feature()"]
        ClipText["get_clip_text_feature()"]
        Trunk --> ClipImg
        TextTrans --> ClipText
    end
    
    subgraph "Feature API"
        LastLayer["get_last_layer_feature()"]
        IntermediateLayers["get_intermediate_layers_feature()"]
        Trunk --> LastLayer
        Trunk --> IntermediateLayers
    end
```

**Sources:** [README.md:66-131]()

---

## Model Classes

### VTPConfig

Configuration class for VTPModel parameters. This class follows the HuggingFace `PretrainedConfig` pattern and is automatically loaded when using `VTPModel.from_pretrained()`.

**Module Path:** `vtp.models.vtp_hf.VTPConfig`

#### Key Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `text_context_length` | `int` | Maximum text sequence length for text encoder |
| Model architecture parameters inherited from base config classes | Various | Vision encoder, pixel decoder, and text encoder specifications |

**Usage:**

```python
from vtp.models.vtp_hf import VTPConfig, VTPModel

# Automatically loaded with pretrained model
model = VTPModel.from_pretrained("/path/to/MiniMaxAI/VTP-Large-f16d64")
config = model.config

# Access configuration
print(f"Text context length: {config.text_context_length}")
```

**Sources:** [README.md:70-73]()

---

### VTPModel

Main model class providing unified interface for reconstruction, zero-shot classification, and feature extraction. Extends HuggingFace's `PreTrainedModel` for seamless integration with the HuggingFace ecosystem.

**Module Path:** `vtp.models.vtp_hf.VTPModel`

#### Model Components

The VTPModel contains three primary sub-modules:

```mermaid
graph LR
    VTPModel["VTPModel"]
    
    Trunk["trunk<br/>(Vision Encoder)<br/>~300M params"]
    PixelDecoder["pixel_decoder<br/>(Pixel Decoder)<br/>~50M params"]
    TextTransformer["text_transformer<br/>(Text Encoder)<br/>~60M params"]
    
    VTPModel --> Trunk
    VTPModel --> PixelDecoder
    VTPModel --> TextTransformer
    
    Trunk -.->|"Shared backbone for all tasks"| Tasks["Reconstruction<br/>CLIP<br/>SSL Features"]
```

#### Model Loading

**Method:** `VTPModel.from_pretrained(pretrained_model_name_or_path, **kwargs)`

**Parameters:**
- `pretrained_model_name_or_path` (str): Path to pretrained model directory or HuggingFace model identifier
- `**kwargs`: Additional arguments passed to HuggingFace's `from_pretrained()`

**Returns:** `VTPModel` instance with loaded weights

**Example:**

```python
import torch
from vtp.models.vtp_hf import VTPModel

# Load from local path
model = VTPModel.from_pretrained("/path/to/MiniMaxAI/VTP-Large-f16d64")

# Load from HuggingFace Hub
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")

# Set to evaluation mode
model.eval()

# Move to GPU if available
if torch.cuda.is_available():
    model = model.cuda()
```

#### Parameter Counting

```python
def count_params(m):
    return sum(p.numel() for p in m.parameters()) / 1e6

print(f"Vision Encoder: {count_params(model.trunk):.1f}M")
print(f"Pixel Decoder:  {count_params(model.pixel_decoder):.1f}M")
print(f"Text Encoder:   {count_params(model.text_transformer):.1f}M")
```

**Sources:** [README.md:70-80]()

---

## Reconstruction API

The reconstruction API provides methods for encoding images to latent representations and decoding latents back to images. This API uses the vision encoder (`trunk`) for encoding and the pixel decoder (`pixel_decoder`) for decoding.

### Method: get_reconstruction_latents()

Encodes input images into latent representations using the vision encoder.

**Signature:**
```python
def get_reconstruction_latents(
    self,
    images: torch.Tensor
) -> torch.Tensor
```

**Parameters:**
- `images` (torch.Tensor): Input images with shape `(B, 3, H, W)`
  - Expected to be normalized with ImageNet statistics: mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]
  - Typical resolution: 256x256

**Returns:**
- `torch.Tensor`: Latent representations with shape `(B, 64, H/16, W/16)`
  - For 256x256 images: output shape is `(B, 64, 16, 16)`
  - Data type: typically float16 (f16) with 64 channels (d64), hence "f16d64"

**Example:**

```python
import torch
from PIL import Image
from torchvision import transforms

# Preprocessing
preprocess = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])
image = preprocess(Image.open("image.png")).unsqueeze(0)

# Encode to latents
with torch.no_grad(), torch.autocast("cuda"):
    latents = model.get_reconstruction_latents(image)
    print(f"Latent shape: {latents.shape}")  # (1, 64, 16, 16)
```

---

### Method: get_latents_decoded_images()

Decodes latent representations back into pixel space images using the pixel decoder.

**Signature:**
```python
def get_latents_decoded_images(
    self,
    latents: torch.Tensor
) -> torch.Tensor
```

**Parameters:**
- `latents` (torch.Tensor): Latent representations with shape `(B, 64, H/16, W/16)`
  - Must match the output format of `get_reconstruction_latents()`

**Returns:**
- `torch.Tensor`: Reconstructed images with shape `(B, 3, H, W)`
  - Output is normalized with ImageNet statistics (needs denormalization for display)
  - Resolution matches the input to the encoder (typically 256x256)

**Example:**

```python
# Decode latents back to images
with torch.no_grad(), torch.autocast("cuda"):
    latents = model.get_reconstruction_latents(image)
    reconstructed = model.get_latents_decoded_images(latents)

# Denormalize for display
denormalize = transforms.Normalize(
    mean=[-0.485/0.229, -0.456/0.224, -0.406/0.225],
    std=[1/0.229, 1/0.224, 1/0.225]
)
recon_image = denormalize(reconstructed[0]).clamp(0, 1)
recon_image = recon_image.permute(1, 2, 0).cpu().numpy()

# Save
from PIL import Image
Image.fromarray((recon_image * 255).astype("uint8")).save("reconstructed.png")
```

### Reconstruction Data Flow

```mermaid
graph LR
    Input["Input Image<br/>(B, 3, 256, 256)<br/>Normalized"]
    
    EncMethod["get_reconstruction_latents()"]
    Trunk["model.trunk<br/>(Vision Encoder)"]
    Latents["Latent Tensor<br/>(B, 64, 16, 16)<br/>f16d64 format"]
    
    DecMethod["get_latents_decoded_images()"]
    PixelDec["model.pixel_decoder"]
    Output["Reconstructed Image<br/>(B, 3, 256, 256)<br/>Normalized"]
    
    Input --> EncMethod
    EncMethod --> Trunk
    Trunk --> Latents
    Latents --> DecMethod
    DecMethod --> PixelDec
    PixelDec --> Output
```

**Performance:** VTP-L achieves rFID=0.36 on ImageNet reconstruction.

**Sources:** [README.md:89-100]()

---

## CLIP API

The CLIP API enables zero-shot image classification by computing similarity between image and text features in a shared embedding space. This functionality uses both the vision encoder and text encoder.

### Method: get_clip_image_feature()

Extracts CLIP-style image features from the vision encoder for contrastive learning and zero-shot classification.

**Signature:**
```python
def get_clip_image_feature(
    self,
    images: torch.Tensor,
    normalize: bool = False
) -> torch.Tensor
```

**Parameters:**
- `images` (torch.Tensor): Input images with shape `(B, 3, H, W)`
  - Expected to be normalized with ImageNet statistics
- `normalize` (bool): If `True`, L2-normalize the output features for cosine similarity computation

**Returns:**
- `torch.Tensor`: Image features with shape `(B, D)` where D is the embedding dimension
  - If `normalize=True`: features are unit vectors suitable for cosine similarity

**Example:**

```python
with torch.no_grad(), torch.autocast("cuda"):
    image_features = model.get_clip_image_feature(images, normalize=True)
    print(f"Image features shape: {image_features.shape}")  # (B, embedding_dim)
```

---

### Method: get_clip_text_feature()

Extracts CLIP-style text features from the text encoder for contrastive learning and zero-shot classification.

**Signature:**
```python
def get_clip_text_feature(
    self,
    text_tokens: torch.Tensor,
    normalize: bool = False
) -> torch.Tensor
```

**Parameters:**
- `text_tokens` (torch.Tensor): Tokenized text with shape `(B, context_length)`
  - Must be tokenized using a compatible tokenizer (e.g., from `vtp.tokenizers.get_tokenizer()`)
- `normalize` (bool): If `True`, L2-normalize the output features for cosine similarity computation

**Returns:**
- `torch.Tensor`: Text features with shape `(B, D)` where D is the embedding dimension
  - If `normalize=True`: features are unit vectors suitable for cosine similarity

### Zero-Shot Classification Example

```python
from vtp.tokenizers import get_tokenizer

# Get tokenizer
tokenizer = get_tokenizer('ViT-B-32', context_length=model.config.text_context_length)

# Prepare text prompts
text = tokenizer(["a diagram", "a dog", "a cat", "a person"])

# Extract features
with torch.no_grad(), torch.autocast("cuda"):
    image_features = model.get_clip_image_feature(image, normalize=True)
    text_features = model.get_clip_text_feature(text, normalize=True)
    
    # Compute similarity and probabilities
    similarity = 100.0 * image_features @ text_features.T
    text_probs = similarity.softmax(dim=-1)

print("Label probs:", [f"{p:.4f}" for p in text_probs[0].tolist()])
```

### CLIP Data Flow

```mermaid
graph TB
    subgraph "Image Path"
        Img["Input Image<br/>(B, 3, 256, 256)"]
        ImgMethod["get_clip_image_feature()"]
        TrunkImg["model.trunk"]
        ImgFeat["Image Features<br/>(B, D)<br/>normalized"]
    end
    
    subgraph "Text Path"
        Text["Text Tokens<br/>(B, context_length)"]
        TextMethod["get_clip_text_feature()"]
        TextTrans["model.text_transformer"]
        TextFeat["Text Features<br/>(B, D)<br/>normalized"]
    end
    
    subgraph "Similarity Computation"
        Matmul["Cosine Similarity<br/>@ @ .T"]
        Softmax["Softmax"]
        Probs["Classification Probs<br/>(B, num_classes)"]
    end
    
    Img --> ImgMethod
    ImgMethod --> TrunkImg
    TrunkImg --> ImgFeat
    
    Text --> TextMethod
    TextMethod --> TextTrans
    TextTrans --> TextFeat
    
    ImgFeat --> Matmul
    TextFeat --> Matmul
    Matmul --> Softmax
    Softmax --> Probs
```

**Performance:** VTP-L achieves 78.2% zero-shot accuracy on ImageNet.

**Sources:** [README.md:103-112]()

---

## Feature Extraction API

The SSL (self-supervised learning) feature extraction API provides access to deep features from the vision encoder for downstream tasks like linear probing and transfer learning.

### Method: get_last_layer_feature()

Extracts features from the final layer of the vision encoder, including both the class token and patch tokens.

**Signature:**
```python
def get_last_layer_feature(
    self,
    images: torch.Tensor
) -> Dict[str, torch.Tensor]
```

**Parameters:**
- `images` (torch.Tensor): Input images with shape `(B, 3, H, W)`
  - Expected to be normalized with ImageNet statistics

**Returns:**
- `Dict[str, torch.Tensor]`: Dictionary containing:
  - `'cls_token'`: Class token features with shape `(B, D)` where D is embedding dimension
  - `'patch_tokens'`: Patch token features with shape `(B, N, D)` where N is number of patches
    - For 256x256 images: N=256 (16x16 patches)

**Example:**

```python
with torch.no_grad(), torch.autocast("cuda"):
    features = model.get_last_layer_feature(image)
    cls_token = features['cls_token']      # (B, 1024)
    patch_tokens = features['patch_tokens']  # (B, 256, 1024)
    
    print(f"CLS token shape: {cls_token.shape}")
    print(f"Patch tokens shape: {patch_tokens.shape}")
```

---

### Method: get_intermediate_layers_feature()

Extracts features from multiple intermediate layers of the vision encoder, useful for multi-scale feature extraction and comprehensive linear probing.

**Signature:**
```python
def get_intermediate_layers_feature(
    self,
    images: torch.Tensor,
    n: int = 1,
    return_class_token: bool = False
) -> List[Union[torch.Tensor, Tuple[torch.Tensor, torch.Tensor]]]
```

**Parameters:**
- `images` (torch.Tensor): Input images with shape `(B, 3, H, W)`
- `n` (int): Number of last layers to extract features from
  - `n=1`: returns only the last layer
  - `n=4`: returns the last 4 layers
- `return_class_token` (bool): If `True`, returns both patch tokens and class token for each layer

**Returns:**
- `List[Union[torch.Tensor, Tuple[torch.Tensor, torch.Tensor]]]`:
  - If `return_class_token=False`: List of patch token tensors, each with shape `(B, N, D)`
  - If `return_class_token=True`: List of tuples `(patch_tokens, cls_token)` for each layer
    - `patch_tokens`: shape `(B, N, D)`
    - `cls_token`: shape `(B, D)`

**Example:**

```python
with torch.no_grad(), torch.autocast("cuda"):
    # Extract from last 4 layers with class tokens
    intermediate = model.get_intermediate_layers_feature(
        image, n=4, return_class_token=True
    )
    
    # Iterate through layers
    for i in range(1, 5):
        patch_tokens, cls_token = intermediate[-i]
        print(f'Last {i} layer(s):')
        print(f'  Patch tokens shape: {patch_tokens.shape}')
        print(f'  CLS token shape: {cls_token.shape}')
```

### Feature Extraction Data Flow

```mermaid
graph TB
    Input["Input Image<br/>(B, 3, 256, 256)"]
    
    subgraph "Last Layer Features"
        LastMethod["get_last_layer_feature()"]
        LastOut["Dict with:<br/>cls_token: (B, D)<br/>patch_tokens: (B, N, D)"]
    end
    
    subgraph "Intermediate Layer Features"
        IntMethod["get_intermediate_layers_feature()"]
        IntParams["Parameters:<br/>n=num_layers<br/>return_class_token=bool"]
        IntOut["List of tuples:<br/>(patch_tokens, cls_token)<br/>for each of last n layers"]
    end
    
    subgraph "Vision Encoder"
        Trunk["model.trunk"]
        L1["Layer 1"]
        L2["Layer 2"]
        Ln["Layer N"]
        
        Trunk --> L1
        L1 --> L2
        L2 --> Ln
    end
    
    Input --> LastMethod
    Input --> IntMethod
    
    LastMethod --> Trunk
    IntMethod --> Trunk
    
    Trunk --> LastOut
    Trunk --> IntOut
    IntParams --> IntMethod
```

**Performance:** VTP-L achieves 85.7% linear probing accuracy on ImageNet using features from the last 4 layers.

**Sources:** [README.md:115-131]()

---

## Common Usage Patterns

### Pattern 1: Full Reconstruction Pipeline

```python
import torch
from PIL import Image
from torchvision import transforms
from vtp.models.vtp_hf import VTPModel

# Load model
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")
model.eval()
model = model.cuda()

# Preprocess
preprocess = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# Denormalize
denormalize = transforms.Normalize(
    mean=[-0.485/0.229, -0.456/0.224, -0.406/0.225],
    std=[1/0.229, 1/0.224, 1/0.225]
)

# Load and process image
image = preprocess(Image.open("input.png")).unsqueeze(0).cuda()

# Encode and decode
with torch.no_grad(), torch.autocast("cuda"):
    latents = model.get_reconstruction_latents(image)
    reconstructed = model.get_latents_decoded_images(latents)

# Save result
recon_image = denormalize(reconstructed[0]).clamp(0, 1)
recon_image = recon_image.permute(1, 2, 0).cpu().numpy()
Image.fromarray((recon_image * 255).astype("uint8")).save("output.png")
```

### Pattern 2: Zero-Shot Classification

```python
from vtp.models.vtp_hf import VTPModel
from vtp.tokenizers import get_tokenizer

# Load model
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")
model.eval()
model = model.cuda()

# Get tokenizer
tokenizer = get_tokenizer('ViT-B-32', context_length=model.config.text_context_length)

# Prepare inputs (image preprocessing omitted for brevity)
text_labels = ["a cat", "a dog", "a bird", "a car"]
text_tokens = tokenizer(text_labels).cuda()

# Classify
with torch.no_grad(), torch.autocast("cuda"):
    image_features = model.get_clip_image_feature(image, normalize=True)
    text_features = model.get_clip_text_feature(text_tokens, normalize=True)
    logits = 100.0 * image_features @ text_features.T
    probs = logits.softmax(dim=-1)

# Get prediction
predicted_idx = probs.argmax(dim=-1).item()
print(f"Predicted: {text_labels[predicted_idx]} ({probs[0, predicted_idx]:.4f})")
```

### Pattern 3: Feature Extraction for Linear Probing

```python
from vtp.models.vtp_hf import VTPModel
import torch.nn as nn

# Load model
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")
model.eval()
model = model.cuda()

# Extract features from multiple layers
features_list = []
with torch.no_grad(), torch.autocast("cuda"):
    intermediate = model.get_intermediate_layers_feature(
        images, n=4, return_class_token=True
    )
    for patch_tokens, cls_token in intermediate:
        features_list.append(cls_token)

# Concatenate features from multiple layers
features = torch.cat(features_list, dim=-1)  # (B, 4*D)

# Train linear classifier
classifier = nn.Linear(features.shape[-1], num_classes).cuda()
# ... training code ...
```

**Sources:** [README.md:89-131]()

---

## Return Type Reference

### Reconstruction Methods

| Method | Return Type | Shape | Description |
|--------|-------------|-------|-------------|
| `get_reconstruction_latents()` | `torch.Tensor` | `(B, 64, H/16, W/16)` | Latent representation in f16d64 format |
| `get_latents_decoded_images()` | `torch.Tensor` | `(B, 3, H, W)` | Reconstructed images (normalized) |

### CLIP Methods

| Method | Return Type | Shape | Description |
|--------|-------------|-------|-------------|
| `get_clip_image_feature()` | `torch.Tensor` | `(B, D)` | Image embeddings (optionally normalized) |
| `get_clip_text_feature()` | `torch.Tensor` | `(B, D)` | Text embeddings (optionally normalized) |

### Feature Extraction Methods

| Method | Return Type | Shape | Description |
|--------|-------------|-------|-------------|
| `get_last_layer_feature()` | `Dict[str, Tensor]` | `cls_token: (B, D)`<br/>`patch_tokens: (B, N, D)` | Last layer features |
| `get_intermediate_layers_feature()` | `List[Tuple[Tensor, Tensor]]` (if `return_class_token=True`) | Each tuple: `(B, N, D), (B, D)` | Features from last n layers |
| `get_intermediate_layers_feature()` | `List[Tensor]` (if `return_class_token=False`) | Each: `(B, N, D)` | Patch tokens from last n layers |

---

## Model Component Access

### Direct Component Access

The VTPModel exposes its internal components as public attributes for advanced users who need direct access:

```python
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")

# Access vision encoder
vision_encoder = model.trunk
print(f"Vision encoder params: {sum(p.numel() for p in vision_encoder.parameters()) / 1e6:.1f}M")

# Access pixel decoder
pixel_decoder = model.pixel_decoder
print(f"Pixel decoder params: {sum(p.numel() for p in pixel_decoder.parameters()) / 1e6:.1f}M")

# Access text encoder
text_encoder = model.text_transformer
print(f"Text encoder params: {sum(p.numel() for p in text_encoder.parameters()) / 1e6:.1f}M")
```

```mermaid
graph LR
    Model["VTPModel instance"]
    
    Trunk["model.trunk"]
    PixelDec["model.pixel_decoder"]
    TextTrans["model.text_transformer"]
    Config["model.config"]
    
    Model --> Trunk
    Model --> PixelDec
    Model --> TextTrans
    Model --> Config
    
    Trunk -.->|"300M params (VTP-L)"| TrunkUse["Direct forward() calls<br/>Advanced use only"]
    PixelDec -.->|"50M params (VTP-L)"| DecUse["Direct forward() calls<br/>Advanced use only"]
    TextTrans -.->|"60M params (VTP-L)"| TextUse["Direct forward() calls<br/>Advanced use only"]
```

**Warning:** Direct component access is intended for advanced users. For standard use cases, prefer the high-level API methods documented above.

**Sources:** [README.md:76-80]()

---

## Auxiliary Functions

### get_tokenizer()

Helper function for obtaining text tokenizers compatible with VTP's text encoder.

**Module Path:** `vtp.tokenizers.get_tokenizer`

**Signature:**
```python
def get_tokenizer(
    model_name: str,
    context_length: int
) -> Callable[[List[str]], torch.Tensor]
```

**Parameters:**
- `model_name` (str): Name of the tokenizer model (e.g., `'ViT-B-32'`)
- `context_length` (int): Maximum context length for tokenization (from `model.config.text_context_length`)

**Returns:**
- `Callable`: Tokenizer function that takes a list of strings and returns tokenized tensor

**Example:**
```python
from vtp.tokenizers import get_tokenizer

tokenizer = get_tokenizer('ViT-B-32', context_length=model.config.text_context_length)
tokens = tokenizer(["a photo of a cat", "a photo of a dog"])
# tokens is now ready to pass to get_clip_text_feature()
```

**Sources:** [README.md:106]()

---

## Complete API Method Summary

```mermaid
graph TB
    VTPModel["VTPModel"]
    
    subgraph "Model Loading"
        FromPretrained["from_pretrained()"]
    end
    
    subgraph "Reconstruction API"
        EncLatents["get_reconstruction_latents()"]
        DecImages["get_latents_decoded_images()"]
    end
    
    subgraph "CLIP API"
        ClipImage["get_clip_image_feature()"]
        ClipText["get_clip_text_feature()"]
    end
    
    subgraph "Feature Extraction API"
        LastLayer["get_last_layer_feature()"]
        IntermediateLayers["get_intermediate_layers_feature()"]
    end
    
    subgraph "Model Components"
        Trunk["trunk"]
        PixelDecoder["pixel_decoder"]
        TextTransformer["text_transformer"]
        Config["config"]
    end
    
    FromPretrained --> VTPModel
    
    VTPModel --> EncLatents
    VTPModel --> DecImages
    VTPModel --> ClipImage
    VTPModel --> ClipText
    VTPModel --> LastLayer
    VTPModel --> IntermediateLayers
    
    VTPModel --> Trunk
    VTPModel --> PixelDecoder
    VTPModel --> TextTransformer
    VTPModel --> Config
```

**Sources:** [README.md:66-131]()

---

## Related Pages

- For conceptual background on VTP's three learning paradigms, see [Core Concepts](#3)
- For practical usage examples, see [VTP Model Usage](#4)
- For auto-encoder usage details, see [Auto-encoder Mode](#4.1)
- For zero-shot classification examples, see [Zero-Shot Classification](#4.2)
- For feature extraction examples, see [Feature Extraction](#4.3)
- For information on available model variants, see [Model Variants](#8)
- For latent space properties and normalization, see [Understanding Latent Spaces](#9)

---

