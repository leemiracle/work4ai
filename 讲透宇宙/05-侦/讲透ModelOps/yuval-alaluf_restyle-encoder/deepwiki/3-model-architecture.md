<!-- source: DeepWiki mcp.deepwiki.com · repo yuval-alaluf/restyle-encoder · page 3 Model Architecture · fetched 2026-11-28 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/e4e.py](models/e4e.py)
- [models/encoders/restyle_e4e_encoders.py](models/encoders/restyle_e4e_encoders.py)
- [models/mtcnn/mtcnn_pytorch/src/detector.py](models/mtcnn/mtcnn_pytorch/src/detector.py)
- [models/psp.py](models/psp.py)
- [notebooks/animations_playground.ipynb](notebooks/animations_playground.ipynb)

</details>



This page provides a comprehensive overview of the ReStyle encoder system's model architecture, explaining the key components that enable the iterative refinement process for StyleGAN inversion. The architecture combines specialized encoder networks with StyleGAN generators to transform input images into the latent space and back.

For specific details about the individual encoder implementations, see [pSp Encoder](#3.1) and [e4e Encoder](#3.2).

## Overall Architecture

The ReStyle framework extends existing GAN inversion encoders by introducing an iterative refinement mechanism. Rather than producing the final latent code in a single pass, the system predicts residual updates to progressively refine the latent representation.

```mermaid
flowchart TD
    subgraph "ReStyle Framework"
        I["Input Image"] --> C["Concat with Previous Output"]
        C --> E["Encoder"]
        E --> R["Residual Latent"]
        R --> A["Add to Previous Latent"]
        A --> W["W+ Latent Space"]
        W --> G["StyleGAN Generator"]
        G --> O["Output Image"]
        O --> |"Next Iteration"| C
    end
    
    subgraph "Initialization"
        LA["Latent Average"]
        LA --> |"First Iteration"| A
        I2["Input Image"] --> |"First Iteration"| C
    end
```

Sources: [models/psp.py:54-67](), [models/e4e.py:53-63]()

## Encoder Options

ReStyle supports two types of encoder architectures, each with different trade-offs between reconstruction quality and editability:

```mermaid
flowchart TD
    subgraph "Encoder Options"
        E["ReStyle Encoder"] --> PSP["pSp Encoder"]
        E --> E4E["e4e Encoder"]
        
        PSP --> |"Better for"| REC["Reconstruction"]
        E4E --> |"Better for"| EDT["Editability"]
        
        PSP --> PSPBB["Backbone Options"]
        E4E --> E4EBB["Backbone Options"]
        
        PSPBB --> PSPIR["IR-SE50 for Faces"]
        PSPBB --> PSPRN["ResNet34 for Other Domains"]
        
        E4EBB --> E4EIR["IR-SE50 for Faces"]
        E4EBB --> E4ERN["ResNet34 for Other Domains"]
        
        E4E --> PROG["Progressive Training"]
    end
```

Sources: [models/psp.py:27-38](), [models/e4e.py:27-34]()

### pSp Encoder

The pSp (Pixel2Style2Pixel) encoder maps input images directly to the W+ latent space of StyleGAN. It features:

- A backbone encoder (either IRSE50 or ResNet34)
- A simplified architecture where style vectors are extracted from feature maps
- Direct mapping to the W+ space without progressive constraints

### e4e Encoder

The e4e (Encoder for Editing) encoder is designed to produce more disentangled latent codes that allow for better editing. Key features include:

- Progressive training scheme that gradually activates different layers
- Delta-based learning of latent codes (starting from a base W and learning deltas)
- Regularization to keep latents close to the W space for better editability

```mermaid
flowchart TD
    subgraph "e4e Progressive Training"
        I["Input Image"] --> BB["Backbone Encoder"]
        BB --> FM["Feature Maps"]
        FM --> MS0["Map2Style 0"]
        FM --> MS1["Map2Style 1"]
        FM --> MSN["Map2Style n"]
        
        MS0 --> W0["w0 (Base)"]
        MS1 --> D1["Delta 1"]
        MSN --> DN["Delta n"]
        
        W0 --> |"Repeat"| WR["w0 × 18"]
        WR --> ADD1["Add Delta 1"]
        ADD1 --> ADD2["Add Delta 2"]
        ADD2 --> ADDN["Add Remaining Deltas"]
        
        ADDN --> W["Final W+"]
    end
```

Sources: [models/encoders/restyle_e4e_encoders.py:32-89]()

## Iterative Refinement Mechanism

The core innovation of ReStyle is its iterative refinement approach, which produces progressively better reconstructions:

```mermaid
sequenceDiagram
    participant I as Input Image
    participant E as Encoder
    participant G as Generator
    
    Note over I,G: Iteration 1
    I->>E: Original Image
    E->>E: + Avg Latent Code
    E->>G: Initial W+ Code
    G->>I: Output Image 1
    
    Note over I,G: Iteration 2
    I->>E: Concatenate (Original, Output 1)
    E->>E: + Previous Latent
    E->>G: Refined W+ Code
    G->>I: Output Image 2
    
    Note over I,G: Iterations 3-5...
    I->>E: Concatenate (Original, Output n-1)
    E->>E: + Previous Latent
    E->>G: Refined W+ Code
    G->>I: Final Output Image
```

Sources: [models/psp.py:54-67](), [models/e4e.py:53-63]()

## Encoder-Decoder Structure

The model follows an encoder-decoder architecture where the encoder maps images to latent codes and the StyleGAN generator acts as the decoder:

```mermaid
flowchart LR
    subgraph "Model Structure"
        I["Input Image"] --> E["Encoder"]
        E --> L["Latent Code (W+)"]
        L --> G["StyleGAN Generator"]
        G --> O["Output Image"]
        
        subgraph "Encoder Components"
            BB["Backbone Network"] --> FE["Feature Extractor"]
            FE --> MS["Map2Style Blocks"]
        end
        
        subgraph "StyleGAN Components"
            M["Mapping Network"] 
            S["Synthesis Network"]
            N["Noise Inputs"]
            
            M --> S
            N --> S
        end
    end
```

Sources: [models/psp.py:14-26](), [models/e4e.py:14-26]()

## Model Implementation Details

The ReStyle framework is implemented using two primary model classes:

1. `pSp` class - Implements the ReStyle mechanism with pSp encoder
2. `e4e` class - Implements the ReStyle mechanism with e4e encoder

Both share similar structure but use different encoders:

```mermaid
classDiagram
    class pSp {
        +encoder
        +decoder
        +latent_avg
        +n_styles
        +set_encoder()
        +forward(x, latent)
        +load_weights()
    }
    
    class e4e {
        +encoder
        +decoder
        +latent_avg
        +n_styles
        +set_encoder()
        +forward(x, latent)
        +load_weights()
    }
    
    class BackboneEncoder {
        +input_layer
        +body
        +styles
        +forward(x)
    }
    
    class ProgressiveBackboneEncoder {
        +input_layer
        +body
        +styles
        +progressive_stage
        +forward(x)
        +set_progressive_stage()
    }
    
    class Generator {
        +style
        +convs
        +to_rgbs
        +forward(styles, input_is_latent)
    }
    
    pSp --> BackboneEncoder: uses
    pSp --> Generator: uses
    e4e --> ProgressiveBackboneEncoder: uses
    e4e --> Generator: uses
```

Sources: [models/psp.py:14-142](), [models/e4e.py:14-138](), [models/encoders/restyle_e4e_encoders.py:32-89]()

## Forward Pass Process

The forward pass in both model architectures includes several key steps:

1. **Initial Forward Pass**:
   - For the first iteration: Input image → Encoder → Residual code + Latent average → Generator
   - For subsequent iterations: Concatenated input → Encoder → Residual code + Previous latent → Generator

2. **Residual Learning**:
   - Instead of predicting the full latent code, the encoder predicts a residual update
   - This residual is added to either the latent average (first step) or previous prediction

3. **StyleGAN Generation**:
   - The updated latent code is passed to the StyleGAN generator
   - The generated image becomes input for the next iteration

Here's the pseudocode for the forward pass:

```
# First iteration
latent = latent_avg
for i in range(n_iterations):
    if i == 0:
        input = original_image
    else:
        input = concat(original_image, previous_output)
    
    residual = encoder(input)
    latent = residual + latent
    output = generator(latent)
    previous_output = output
```

Sources: [models/psp.py:54-95](), [models/e4e.py:53-91]()

## Input-Output Characteristics

| Component | Input | Output | Dimensions |
|-----------|-------|--------|------------|
| Encoder (First Iteration) | RGB Image (3 channels) | W+ Latent Code | (batch_size, 18, 512) |
| Encoder (Later Iterations) | Concatenated Image (6 channels) | Residual W+ Code | (batch_size, 18, 512) |
| StyleGAN Generator | W+ Latent Code | Output Image | (batch_size, 3, output_size, output_size) |
| Overall ReStyle | Input Image | Refined Output Image | (batch_size, 3, output_size, output_size) |

Sources: [models/psp.py:54-67](), [models/e4e.py:53-63]()

## Domain-Specific Configurations

The ReStyle framework can be configured for different domains with appropriate backbone networks:

| Domain | Encoder Backbone | Loss Functions | Output Resolution |
|--------|------------------|----------------|-------------------|
| Human Faces (FFHQ) | IR-SE50 | LPIPS, L2, ID | 1024×1024 |
| Cars | ResNet34 | LPIPS, L2, MoCo | 512×384 |
| Churches | ResNet34 | LPIPS, L2, MoCo | 256×256 |
| Horses | ResNet34 | LPIPS, L2, MoCo | 256×256 |
| AFHQ Wild | ResNet34 | LPIPS, L2, MoCo | 512×512 |

Sources: [models/psp.py:104-134](), [models/e4e.py:104-130]()

## Model Initialization and Weights Loading

Both encoder architectures load weights either from a checkpoint or from pre-trained models:

1. If a checkpoint is provided, the encoder and decoder weights are loaded from it
2. Otherwise:
   - The encoder is initialized with pre-trained weights (IR-SE50 for faces, ResNet34 for other domains)
   - The StyleGAN generator is loaded from a pre-trained model
   - The latent average is computed and stored

Sources: [models/psp.py:40-53](), [models/e4e.py:36-49]()

This architecture allows for efficient, high-quality image inversion with the ability to balance between reconstruction quality and editability through the choice of encoder.

---

