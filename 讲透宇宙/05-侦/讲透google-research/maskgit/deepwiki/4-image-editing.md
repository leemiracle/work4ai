<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maskgit · page 4 Image Editing · fetched 2026-11-24 -->

# Image Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MaskGIT_demo.ipynb](MaskGIT_demo.ipynb)
- [maskgit/inference.py](maskgit/inference.py)

</details>



## Purpose and Scope

This document describes the region-based image editing capabilities of MaskGIT, which allows for targeted modification of specific areas within an existing image while preserving the rest of the content. The editing is class-conditional, meaning users can specify the desired object class for the edited region.

For information about generating entirely new images from scratch, see [Class-Conditional Image Generation](#3).

## Overview of Image Editing

MaskGIT's image editing feature enables precise modifications to regions of interest within an image by leveraging the same masked token modeling approach used in image generation. The key difference is that instead of generating all tokens from scratch, editing retains tokens from unmodified regions and only regenerates tokens in the specified area.

```mermaid
flowchart LR
    subgraph "Region-Based Image Editing Process"
        A["Input Image"] --> B["VQGAN Encoder"]
        B --> C["Image Tokens"]
        
        D["Region Mask"] --> E["Mask Selected Tokens"]
        C --> E
        
        F["Target Class"] --> G["Class Conditioning"]
        E --> H["Iterative Parallel Decoding"]
        G --> H
        
        H --> I["Generated Tokens"]
        I --> J["VQGAN Decoder"]
        J --> K["Edited Region"]
        
        K --> L["Composite with Original"]
        A --> L
        
        L --> M["Final Edited Image"]
    end
```

Sources: [MaskGIT_demo.ipynb:255-343](), [maskgit/inference.py:134-172]()

## Editing Process in Detail

The editing process involves several key steps that transform a region of an input image according to a target class:

### 1. Image Tokenization and Mask Creation

The first step involves tokenizing the entire input image and creating a mask for the region to be edited.

```mermaid
flowchart TD
    A["Input Image"] --> B["VQGAN Encoder"]
    B --> C["Image Tokens\n(16x smaller than image)"]
    
    D["Bounding Box\n(x, y, width, height)"] --> E["Create Latent Mask"]
    E --> F["Mask for Selected Region"]
    
    C --> G["Apply Mask to Tokens"]
    F --> G
    G --> H["Masked Image Tokens"]
```

The process:
1. The input image is encoded using the VQGAN encoder to create discrete tokens
2. A latent mask is created from the provided bounding box, scaled to match the token resolution
3. Tokens within the masked region are replaced with mask tokens

Sources: [maskgit/inference.py:137-155]()

### 2. Conditional Token Generation

After masking the region to be edited, MaskGIT generates new tokens for that region based on the target class:

```mermaid
flowchart LR
    A["Masked Tokens"] --> B["Input to Transformer"]
    C["Target Class Label"] --> D["Create Class Token"]
    D --> E["Prepend to Tokens"]
    B --> E
    
    E --> F["Transformer Prediction"]
    F --> G["Iterative Parallel Decoding"]
    G --> H["Final Token Sequence"]
    
    H --> I["Extract Image Tokens"]
    I --> J["VQGAN Decoder"]
    J --> K["Decoded Image"]
```

The process:
1. A class token representing the target class is created and prepended to the masked token sequence
2. The transformer model predicts token distributions for masked positions
3. Parallel decoding iteratively refines token predictions
4. The final token sequence is decoded back to an image using the VQGAN decoder

Sources: [maskgit/inference.py:74-97](), [MaskGIT_demo.ipynb:310-336]()

### 3. Image Compositing

The final step blends the edited region with the original image using a soft mask:

```mermaid
flowchart TD
    A["Original Image"] --> D["Composite Result"]
    B["Generated Image"] --> D
    C["Soft Mask"] --> D
    
    E["Latent Mask"] --> F["Resize to Image Size"]
    F --> G["Apply Gaussian Blur"]
    G --> C
```

The process:
1. The binary latent mask is resized to match the original image dimensions
2. A Gaussian blur is applied to create a soft transition between edited and original regions
3. The generated image and original image are blended according to the soft mask

Sources: [maskgit/inference.py:166-172]()

## Using the Image Editing API

### Key Components

MaskGIT's image editing functionality is implemented in the `ImageNet_class_conditional_generator` class, which provides methods for creating input tokens, generating masked predictions, and compositing results.

```mermaid
classDiagram
    class "ImageNet_class_conditional_generator" {
        +tokenizer_model
        +transformer_model
        +generate_samples()
        +create_latent_mask_and_input_tokens_for_image_editing()
        +composite_outputs()
    }
```

Sources: [maskgit/inference.py:36-172]()

### API Usage Example

The following steps demonstrate how to use the image editing API:

1. **Create a bounding box** for the region to edit
2. **Load the input image**
3. **Create a mask and input tokens** for editing
4. **Generate edited tokens** using the transformer
5. **Composite** the edited region with the original image

Here's a simplified example based on the demo notebook:

```
# Initialize the generator
generator = ImageNet_class_conditional_generator(image_size=512)

# Define bounding box and load image
bbox = Bbox("128_64_256_288")  # Format: top_left_height_width
image = read_image_from_url(img_url, height=512, width=512)

# Create mask and input tokens
latent_mask, input_tokens = generator.create_latent_mask_and_input_tokens_for_image_editing(
    image, bbox, target_label)

# Generate the edited image
results = generator.generate_samples(
    input_tokens,
    rng,
    start_iter=2,  # Start from iteration 2 since we're editing existing content
    num_iterations=12
)

# Composite the result with the original image
composite_images = generator.composite_outputs(image, latent_mask, results)
```

Sources: [MaskGIT_demo.ipynb:277-336]()

## Implementation Details

### Mask Creation

The latent mask is created by converting the bounding box coordinates to token space (16x smaller than the original image):

```python
latent_mask = np.zeros((batch_size, image_size//16, image_size//16))
latent_t = max(0, bbox.top//16-1)
latent_b = min(image_size//16, bbox.height//16+bbox.top//16+1)
latent_l = max(0, bbox.left//16-1)
latent_r = min(image_size//16, bbox.left//16+bbox.width//16+1)
latent_mask[:, latent_t:latent_b, latent_l:latent_r] = 1
```

Sources: [maskgit/inference.py:147-153]()

### Token Preparation for Editing

The method `create_latent_mask_and_input_tokens_for_image_editing` performs several key operations:

1. Encodes the input image to tokens
2. Creates a mask corresponding to the edit region
3. Replaces tokens in the masked region with mask token IDs
4. Prepends a class token for the target class

The resulting token sequence serves as input to the transformer model.

Sources: [maskgit/inference.py:137-164]()

### Parallel Decoding for Editing

The image editing process uses the same parallel decoding approach as generation, but with a different starting point:

```
p_edit_samples = generator_512.p_edit_samples()  # Default start_iter=2
```

By default, editing starts from iteration 2 (rather than 0), which acknowledges the fact that some tokens are already known from the input image. This speeds up the process and helps maintain coherence between the edited region and the rest of the image.

Sources: [maskgit/inference.py:116-120](), [MaskGIT_demo.ipynb:312-329]()

### Compositing with Smooth Transitions

To create a seamless blend between the edited region and the original image, a Gaussian blur is applied to the mask:

```python
composit_mask = Image.fromarray(np.uint8(latent_mask[0] * 255.))
composit_mask = composit_mask.resize((image_size, image_size))
composit_mask = composit_mask.filter(ImageFilter.GaussianBlur(radius=image_size//16-1))
composit_mask = np.float32(composit_mask)[:, :, np.newaxis] / 255.
return outputs * composit_mask + (1-composit_mask) * imgs
```

This creates a soft transition that helps avoid harsh boundaries between the edited and unedited regions.

Sources: [maskgit/inference.py:166-172]()

## Limitations and Considerations

When using the image editing functionality, consider the following:

1. **Coherence with surrounding content**: The edited region needs to be semantically compatible with the rest of the image for best results
   
2. **Context sensitivity**: The model works best when the surrounding context provides cues about the appropriate appearance of the edited region
   
3. **Resolution constraints**: Editing is performed at the token resolution (16x smaller than the image), which limits the precision of edits for small details

4. **Performance considerations**: Editing in high resolution (512×512) requires more memory and computation time than lower resolution (256×256)

Sources: [MaskGIT_demo.ipynb:146-164](), [MaskGIT_demo.ipynb:312-329]()

---

