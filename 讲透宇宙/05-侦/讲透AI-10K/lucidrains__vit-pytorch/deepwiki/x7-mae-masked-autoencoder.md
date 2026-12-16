<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · extra page MAE (Masked Autoencoder) · fetched 2026-11-19 -->

# MAE (Masked Autoencoder)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/mae.png](images/mae.png)
- [vit_pytorch/mae.py](vit_pytorch/mae.py)

</details>



## Purpose and Scope

This document describes the implementation of Masked Autoencoder (MAE) in the vit-pytorch library, a self-supervised learning technique for pre-training Vision Transformers. MAE works by masking random patches of an image and training the model to reconstruct the missing patches. This page covers the architecture, workflow, and implementation details of the MAE class. For other self-supervised learning techniques like DINO and EsViT, see [DINO and EsViT](#5.2.2).

## Overview

Masked Autoencoder (MAE) is a self-supervised pre-training approach for Vision Transformers that:

1. Randomly masks a large portion (typically 75%) of image patches
2. Processes only the visible (unmasked) patches through an encoder
3. Uses a lightweight decoder to reconstruct the masked patches
4. Trains the model by minimizing the reconstruction error

This approach enables Vision Transformers to learn useful visual representations without requiring labeled data, which is especially valuable when labeled datasets are limited.

```mermaid
flowchart LR
    subgraph "MAE Training Process"
        A["Input Image"] --> B["Patch Embedding"]
        B --> C["Mask 75% Patches"]
        C --> D["Encode Visible Patches"]
        D --> E["Decode with Mask Tokens"]
        E --> F["Reconstruct Masked Patches"]
        F --> G["MSE Loss"]
    end
```

Sources: [vit_pytorch/mae.py:8-104]()

## Architecture

The MAE implementation consists of two main components: an encoder (which is the Vision Transformer to be trained) and a lightweight decoder that reconstructs the masked patches.

```mermaid
graph TD
    subgraph "MAE Architecture"
        img["Input Image"] --> patches["Image Patches"]
        patches --> |"Random Masking"| visPatches["Visible Patches (25%)"]
        patches --> |"Random Masking"| maskedPatches["Masked Patches (75%)"]
        
        visPatches --> |"Patch Embedding"| visTokens["Visible Tokens"]
        visTokens --> |"Position Embedding"| posVisTokens["Positioned Visible Tokens"]
        
        posVisTokens --> encoder["Encoder (ViT)"]
        encoder --> encTokens["Encoded Tokens"]
        
        encTokens --> |"Projection"| decTokens["Decoder Tokens"]
        
        decTokens --> |"+ Position Embeddings"| posDecTokens["Positioned Decoder Tokens"]
        maskToken["Learnable Mask Token"] --> |"+ Position Embeddings"| posMaskTokens["Positioned Mask Tokens"]
        
        posDecTokens --> concat["Token Concatenation"]
        posMaskTokens --> concat
        
        concat --> decoder["Lightweight Decoder"]
        decoder --> decodedTokens["Decoded Tokens"]
        
        decodedTokens --> |"Extract Mask Positions"| maskedDecoded["Decoded Mask Tokens"]
        maskedDecoded --> |"Projection to Pixels"| predPatches["Predicted Patches"]
        
        predPatches --> loss["MSE Loss"]
        maskedPatches --> loss
    end
```

Sources: [vit_pytorch/mae.py:8-39]()

## Implementation Details

### Class Definition and Initialization

The `MAE` class is defined with the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `encoder` | Vision Transformer model to be trained | Required |
| `decoder_dim` | Dimension of decoder's latent space | Required |
| `masking_ratio` | Fraction of patches to mask | 0.75 |
| `decoder_depth` | Number of transformer layers in decoder | 1 |
| `decoder_heads` | Number of attention heads in decoder | 8 |
| `decoder_dim_head` | Dimension of each attention head | 64 |

The initialization:
1. Saves the encoder and extracts hyperparameters like number of patches and encoder dimension
2. Extracts patch embedding functions from the encoder
3. Creates a learnable mask token
4. Initializes the decoder transformer
5. Creates decoder positional embeddings
6. Sets up projection layers between different dimensions

Sources: [vit_pytorch/mae.py:8-39]()

### Forward Pass

The forward pass of the MAE model follows these steps:

```mermaid
sequenceDiagram
    participant Image
    participant PatchEmbedder
    participant RandomMasker
    participant Encoder
    participant Decoder
    participant Loss
    
    Image->>PatchEmbedder: Input image
    PatchEmbedder->>RandomMasker: Image patches
    RandomMasker->>Encoder: Unmasked patches (25%)
    RandomMasker-->>Loss: Masked patches (75%)
    Encoder->>Decoder: Encoded unmasked tokens
    Decoder->>Decoder: Add mask tokens at masked positions
    Decoder->>Loss: Reconstructed masked patches
    Loss->>Loss: Compare predictions with original masked patches
```

In detail:
1. Convert input images to patches
2. Apply patch embedding to get tokens
3. Add positional embeddings
4. Randomly select patches to mask (75% by default)
5. Process only unmasked tokens through the encoder
6. Project encoder outputs to decoder dimensions
7. Create mask tokens for masked positions and add positional embeddings
8. Combine unmasked tokens and mask tokens in their original sequence positions
9. Process through the decoder
10. Extract predictions for masked positions
11. Calculate MSE loss between predicted and actual pixels

Sources: [vit_pytorch/mae.py:41-104]()

## Code Components

### Masking Mechanism

The masking mechanism randomly selects patches to mask:

```python
num_masked = int(self.masking_ratio * num_patches)
rand_indices = torch.rand(batch, num_patches, device=device).argsort(dim=-1)
masked_indices, unmasked_indices = rand_indices[:, :num_masked], rand_indices[:, num_masked:]
```

This creates a random permutation of indices and then splits them into masked and unmasked sets based on the masking ratio.

Sources: [vit_pytorch/mae.py:58-61]()

### Encoder-Decoder Bridge

The encoder processes only unmasked tokens, and then the decoder reconstructs all tokens with special attention to the masked positions:

```python
# Process unmasked tokens through encoder
tokens = tokens[batch_range, unmasked_indices]
encoded_tokens = self.encoder.transformer(tokens)

# Project to decoder dimension
decoder_tokens = self.enc_to_dec(encoded_tokens)
```

Sources: [vit_pytorch/mae.py:65-78]()

### Reconstruction Process

The reconstruction process involves:
1. Creating mask tokens for masked positions
2. Combining unmasked encoded tokens with mask tokens
3. Processing through the decoder
4. Extracting predictions for masked positions

```python
# Create mask tokens with positional embeddings
mask_tokens = repeat(self.mask_token, 'd -> b n d', b=batch, n=num_masked)
mask_tokens = mask_tokens + self.decoder_pos_emb(masked_indices)

# Combine tokens at their correct positions
decoder_tokens = torch.zeros(batch, num_patches, self.decoder_dim, device=device)
decoder_tokens[batch_range, unmasked_indices] = unmasked_decoder_tokens
decoder_tokens[batch_range, masked_indices] = mask_tokens

# Decode and extract predictions
decoded_tokens = self.decoder(decoder_tokens)
mask_tokens = decoded_tokens[batch_range, masked_indices]
pred_pixel_values = self.to_pixels(mask_tokens)
```

Sources: [vit_pytorch/mae.py:86-99]()

## Usage Pattern

To use MAE for self-supervised pre-training:

```python
# 1. Create a Vision Transformer encoder
encoder = ViT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 1024,
    depth = 6,
    heads = 16,
    mlp_dim = 2048
)

# 2. Create the MAE model
mae = MAE(
    encoder = encoder,
    decoder_dim = 512,  # Smaller dimension for decoder
    masking_ratio = 0.75
)

# 3. Train the MAE model
optimizer = torch.optim.Adam(mae.parameters(), lr=1e-4)

for images in dataloader:
    optimizer.zero_grad()
    loss = mae(images)
    loss.backward()
    optimizer.step()

# 4. After training, the encoder can be used for downstream tasks
```

Sources: [vit_pytorch/mae.py:8-104]()

## Relationship to Other Components

MAE fits into the broader self-supervised learning ecosystem of the vit-pytorch library:

```mermaid
graph TD
    subgraph "Self-Supervised Learning Methods"
        MAE["MAE (Masked Autoencoder)"]
        DINO["DINO (Self-Distillation)"]
        EsViT["EsViT (Emerging Structures)"]
    end
    
    subgraph "Core Components"
        ViT["Vision Transformer"]
        SimpleViT["Simple Vision Transformer"]
    end
    
    MAE --> ViT["Uses as encoder"]
    MAE --> Transformer["Uses for decoder"]
    DINO --> ViT
    EsViT --> ViT
    
    subgraph "Training Pipeline"
        Pretraining["Self-Supervised Pretraining"]
        Finetuning["Supervised Finetuning"]
        Downstream["Downstream Tasks"]
    end
    
    MAE --> Pretraining
    Pretraining --> Finetuning
    Finetuning --> Downstream
```

Sources: [vit_pytorch/mae.py:6-7](), [vit_pytorch/mae.py:24-25]()

## Conclusion

The MAE implementation in vit-pytorch provides an efficient self-supervised learning approach for pre-training Vision Transformers. By masking a high percentage of image patches and training the model to reconstruct them, it forces the encoder to learn meaningful representations of the visual data. The asymmetric encoder-decoder design (with a heavier encoder and lighter decoder) makes the approach computationally efficient while still achieving strong performance on various downstream tasks.

---

