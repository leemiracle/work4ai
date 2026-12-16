<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maskgit · page 3 Class-Conditional Image Generation · fetched 2026-11-24 -->

# Class-Conditional Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MaskGIT_demo.ipynb](MaskGIT_demo.ipynb)
- [maskgit/inference.py](maskgit/inference.py)

</details>



This page documents the class-conditional image generation capabilities of MaskGIT, explaining how the system generates high-quality images based on specified ImageNet class labels. MaskGIT uses a non-autoregressive parallel decoding approach that allows it to generate images efficiently while maintaining high fidelity.

For information about region-based image editing using MaskGIT, see [Image Editing](#4).

## Overview

Class-conditional image generation enables the creation of images that correspond to specific categories without needing additional input beyond the class label. MaskGIT implements this functionality through a two-stage process:

1. **Tokenization**: Converting images to and from discrete tokens using a VQGAN model
2. **Masked Token Modeling**: Predicting masked tokens conditioned on a class label using a transformer

The generation process starts with a class label and proceeds through iterative refinement using parallel decoding, resulting in high-quality, diverse images that belong to the specified class.

Sources: [maskgit/inference.py:36-98](), [MaskGIT_demo.ipynb:208-248]()

## System Architecture

The class-conditional generation system consists of the following key components:

```mermaid
flowchart TD
    subgraph "Class-Conditional Generation System"
        ImageNetGenerator["ImageNet_class_conditional_generator"]
        TokenizerModel["VQVAE Tokenizer"]
        TransformerModel["MaskGIT Transformer"]
        ParallelDecode["Parallel Decode"]
        
        ImageNetGenerator --> TokenizerModel
        ImageNetGenerator --> TransformerModel
        ImageNetGenerator --> ParallelDecode
        
        classlabel["Class Label Input"] --> InputTokens["create_input_tokens_normal()"]
        InputTokens --> MaskedSeq["Masked Token Sequence"]
        MaskedSeq --> DecodeFn["generate_samples()"]
        DecodeFn --> TokensToLogits["tokens_to_logits()"]
        TokensToLogits --> TransformerModel
        DecodeFn --> ParallelDecode
        ParallelDecode --> OutputTokens["Output Tokens"]
        OutputTokens --> TokenizerDecode["tokenizer_model.decode_from_indices()"]
        TokenizerDecode --> GeneratedImage["Generated Image"]
    end
```

The `ImageNet_class_conditional_generator` class serves as the main interface for class-conditional generation, orchestrating the interaction between the tokenizer, transformer, and parallel decoding components.

Sources: [maskgit/inference.py:36-41](), [maskgit/inference.py:74-97]()

## Generation Process

The process of generating class-conditional images follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Generator as "ImageNet_class_conditional_generator"
    participant Transformer as "Transformer Model"
    participant Decode as "Parallel Decode"
    participant Tokenizer as "VQGAN Tokenizer"
    
    User->>Generator: Select class label (0-999)
    Generator->>Generator: create_input_tokens_normal(label)
    Note over Generator: Prepend class token and<br/>fill with mask tokens
    Generator->>Decode: decode(input_tokens, rng)
    
    loop For num_iterations
        Decode->>Transformer: tokens_to_logits(current_tokens)
        Transformer-->>Decode: token predictions
        Decode->>Decode: Score token confidences
        Decode->>Decode: Keep high-confidence tokens
        Decode->>Decode: Mask low-confidence tokens
    end
    
    Decode-->>Generator: Final token sequence
    Generator->>Generator: Reshape tokens to 2D grid
    Generator->>Tokenizer: decode_from_indices(tokens)
    Tokenizer-->>Generator: Generated image
    Generator-->>User: Return image
```

During each iteration of the parallel decoding process, the transformer predicts all masked tokens simultaneously. The tokens with the highest confidence scores are kept, while the less confident ones are masked again for the next iteration. This process continues until all tokens have been generated or the maximum number of iterations is reached.

Sources: [maskgit/inference.py:74-97](), [MaskGIT_demo.ipynb:222-248]()

## Input Token Creation

The creation of input tokens is a critical step in the generation process. The system prepends a class token to a sequence of mask tokens, allowing the transformer to condition its generation on the specified class.

```mermaid
flowchart LR
    subgraph "Input Token Creation"
        ClassLabel["Class Label (0-999)"] --> |"+ codebook_size"| ShiftedLabel["Shifted Class Token"]
        ShiftedLabel --> Concat["Concatenate"]
        MaskTokens["Mask Tokens"] --> Concat
        Concat --> InputSequence["Input Sequence"]
    end
```

The class token is shifted by adding the codebook size to avoid overlap with the token IDs used for image content. The resulting sequence serves as the starting point for the parallel decoding process.

Sources: [maskgit/inference.py:99-108]()

## API Reference

### Main Class

The `ImageNet_class_conditional_generator` class provides the primary interface for class-conditional image generation.

#### Constructor Parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| image_size | int | The size of generated images (default: 256) |

#### Important Methods:

| Method | Description | Parameters |
|--------|-------------|------------|
| create_input_tokens_normal | Creates input tokens based on a class label | label: int (0-999) |
| generate_samples | Generates images from input tokens | input_tokens: array, rng: PRNGKey, start_iter: int (optional), num_iterations: int (optional) |
| p_generate_samples | Parallelized version of generate_samples | start_iter: int (optional), num_iterations: int (optional) |
| pmap_input_tokens | Prepares input tokens for parallelized generation | input_tokens: array |

Sources: [maskgit/inference.py:36-133]()

## Generation Example

The following example demonstrates how to generate images using the class-conditional generator:

1. Initialize the generator:
```python
generator = ImageNet_class_conditional_generator(image_size=256)
```

2. Choose a class label (e.g., "90) lorikeet") and extract the label ID:
```python
label = 90  # Index of the desired ImageNet class
```

3. Create input tokens:
```python
input_tokens = generator.create_input_tokens_normal(label)
```

4. Generate samples:
```python
rng = jax.random.PRNGKey(42)  # Random seed
generated_images = generator.generate_samples(input_tokens, rng)
```

For improved performance on compatible hardware, the parallelized version can be used:
```python
p_generate = generator.p_generate_samples()
pmap_tokens = generator.pmap_input_tokens(input_tokens)
sample_rngs = jax.random.split(rng, jax.local_device_count())
generated_images = p_generate(pmap_tokens, sample_rngs)
```

Sources: [MaskGIT_demo.ipynb:203-247]()

## Implementation Details

### Parallel Decoding

The core of MaskGIT's generation capability is its parallel decoding approach, which allows it to generate tokens in parallel rather than sequentially:

```mermaid
flowchart TB
    subgraph "Parallel Decoding Process"
        InputSeq["Input Sequence with<br/>Class Token + Mask Tokens"] --> Iteration1["Iteration 1"]
        
        Iteration1 --> Prediction1["Transformer Predictions"]
        Prediction1 --> Confidence1["Token Confidence Scoring"]
        Confidence1 --> Selection1["Select Tokens to Unmask"]
        Selection1 --> NextIterInput["Next Iteration Input"]
        
        subgraph "Iterations 2...N"
            NextIterInput --> |"Repeat"| FinalTokens["Final Token Sequence"]
        end
        
        FinalTokens --> Reshape["Reshape to 2D Grid"]
        Reshape --> DecodedImage["Decoded Image"]
    end
```

The number of tokens unmasked in each iteration follows a schedule that typically unmasks more tokens in earlier iterations and fewer in later iterations, ensuring stable generation.

Sources: [maskgit/inference.py:74-97](), [MaskGIT_demo.ipynb:222-248]()

### Token-to-Logits Function

The `tokens_to_logits` function is a critical component that interfaces between the token sequence and the transformer model:

```mermaid
flowchart LR
    subgraph "tokens_to_logits function"
        TokenSeq["Token Sequence"] --> TransformerApply["transformer_model.apply()"]
        TransformerApply --> FullLogits["Full Logits"]
        FullLogits --> SliceLogits["Slice to codebook_size"]
        SliceLogits --> OutputLogits["Output Logits"]
    end
```

This function takes the current token sequence, runs it through the transformer model, and returns logits for each position. Only the logits corresponding to the visual tokens (up to codebook_size) are used, excluding logits for class tokens or special tokens.

Sources: [maskgit/inference.py:75-78]()

## Performance Considerations

The generation process in MaskGIT offers two execution modes:

1. **Normal Mode**: Standard execution mode suitable for most hardware
2. **PMAP Mode**: Parallel execution using JAX's `pmap` functionality for accelerators with sufficient memory

The PMAP mode offers substantial speedup but requires more memory. On supported hardware like TPUs or high-memory GPUs, generation time can be reduced to less than 1 second per image.

Sources: [MaskGIT_demo.ipynb:150-176](), [maskgit/inference.py:110-126]()

---

