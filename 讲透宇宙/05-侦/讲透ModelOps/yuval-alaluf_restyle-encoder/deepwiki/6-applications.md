<!-- source: DeepWiki mcp.deepwiki.com · repo yuval-alaluf/restyle-encoder · page 6 Applications · fetched 2026-11-28 -->

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cog.yaml](cog.yaml)
- [predict.py](predict.py)

</details>



This document provides an overview of the primary applications of the ReStyle encoder system and their implementation details. ReStyle enables various image manipulation tasks through its iterative refinement approach to StyleGAN inversion. For technical details about the model architecture itself, see [Model Architecture](#3).

## 1. Image Inversion

Image inversion is the core application of the ReStyle system, which converts real images into StyleGAN's latent space for further manipulation. Unlike traditional one-shot encoding methods, ReStyle uses an iterative refinement process to achieve higher-quality inversions.

The inversion process follows these steps:

```mermaid
flowchart LR
    A["Input Image"] --> B["Face Alignment (if faces)"]
    B --> C["Initial Average Latent"]
    C --> D["Iterative Refinement Loop"]
    
    subgraph "Refinement Process"
        D --> |"Iteration 1"| E["Concat Input + Average Image"]
        E --> F["Encoder Forward Pass"]
        F --> G["Update Latent"]
        G --> H["StyleGAN Generation"]
        H --> |"Next Iteration"| I["Concat Input + Previous Output"]
        I --> F
    end
    
    D --> J["Final Latent Code"]
    J --> K["Final Output Image"]
```

Sources: [predict.py:117-126](), [README.md:229-240]()

The inversion functionality is implemented across two main inference methods:

1. **Standard inference**: For inverting images to their corresponding latent codes
2. **Step-by-step inference**: For visualizing the progressive refinement process

These inference modes can be run using the provided scripts:

```mermaid
flowchart TD
    A["inference_iterative.py"] -->|"Standard Inference"| B["run_on_batch()"]
    C["inference_iterative_save_coupled.py"] -->|"Visualization"| B
    B --> D["ReStyle Encoder"]
    D --> E["StyleGAN Generator"]
    
    F["Input Parameters"] --> G{{"n_iters_per_batch"}}
    G --> B
```

Sources: [README.md:229-280](), [predict.py:82-142]()

## 2. Image Editing

ReStyle enables powerful semantic image editing capabilities by leveraging the disentangled latent space of StyleGAN. Once an image is inverted into the latent space, various edits can be applied by manipulating the latent code along specific directions.

The editing workflow:

```mermaid
flowchart LR
    A["Input Image"] --> B["ReStyle Inversion"]
    B --> C["Latent Code W+"]
    C --> D["Latent Manipulation"]
    D --> E["StyleGAN Generation"]
    E --> F["Edited Image"]
    
    subgraph "Edit Directions"
        G["Age"]
        H["Pose"]
        I["Smile"]
    end
    
    G --> D
    H --> D
    I --> D
```

Sources: [README.md:308-335]()

The system implements editing functionality specifically for the facial domain using directions obtained via InterFaceGAN. The editing directions supported include:

| Direction | Description |
|-----------|-------------|
| Age | Modifies perceived age of the subject |
| Pose | Adjusts the head pose/orientation |
| Smile | Adds or removes smile expression |

The editing functionality is particularly effective when using the `e4e` encoder variant, which is designed to produce more editable latent codes.

Sources: [README.md:316-335]()

## 3. Toonification via Encoder Bootstrapping

A unique application of ReStyle is image toonification, which transforms real face photographs into stylized cartoon versions. This is achieved through a technique called "encoder bootstrapping," which requires no paired training data.

```mermaid
flowchart TD
    A["Input Image"] --> B["Face Alignment"]
    B --> C["FFHQ Domain Encoder"]
    C --> D["Initial Latent Code"]
    D --> E["Toon Domain Encoder"]
    E --> F["Refined Latent Code"]
    F --> G["Toon StyleGAN Generator"]
    G --> H["Toonified Image"]
```

Sources: [README.md:337-370](), [predict.py:144-204]()

The implementation details include:

1. A standard FFHQ-trained ReStyle encoder first inverts the image
2. The resulting latent code is then passed to a toon-domain encoder
3. The toon-domain encoder refines the latent to suit the toon generator
4. The toon StyleGAN generator produces the final toonified image

This process is implemented in the `encoder_bootstrapping_inference.py` script and can be used through the `run_toonify_bootstrapping` method in the predictor:

```mermaid
flowchart TD
    A["Predictor"] --> |"toonify request"| B["run_toonify_bootstrapping()"]
    B --> C["load_models()"]
    C --> D["net_ffhq"]
    C --> E["net_toonify"]
    D --> F["run_on_batch()"]
    E --> F
    F --> G["StyleGAN Generation"]
    G --> H["Output Image"]
```

Sources: [predict.py:144-204](), [README.md:344-370]()

## 4. Animation Generation

ReStyle supports creating smooth animations by interpolating between latent codes of different images. This allows for seamless transitions between different faces or objects.

```mermaid
flowchart LR
    A["Source Image"] --> B["ReStyle Inversion"]
    C["Target Image"] --> D["ReStyle Inversion"]
    B --> E["Source Latent Code"]
    D --> F["Target Latent Code"]
    E --> G["Latent Space Interpolation"]
    F --> G
    G --> H["Frame Generation"]
    H --> I["Animation Sequence"]
```

Sources: [README.md:12-13](), [README.md:225-227]()

The animation functionality is provided through a dedicated Colab notebook (`animations_playground.ipynb`), which:

1. Inverts source and target images to their latent representations
2. Creates interpolation frames by linearly combining the latent codes
3. Generates output frames using StyleGAN
4. Combines frames into a smooth animation

This application showcases the quality of ReStyle's inversion by demonstrating smooth transitions between real images.

Sources: [README.md:12-13](), [README.md:225-227]()

## 5. Domain-Specific Applications

The ReStyle framework has been applied across various domains beyond facial images:

| Domain | Model Variant | Application Examples |
|--------|---------------|---------------------|
| FFHQ Faces | ReStyle-pSp, ReStyle-e4e | Facial editing, toonification, animation |
| Cars | ReStyle-pSp, ReStyle-e4e | Car design modification, style transfer |
| Churches | ReStyle-pSp, ReStyle-e4e | Architectural style transfer |
| AFHQ Wild | ReStyle-pSp, ReStyle-e4e | Animal image manipulation |
| Horses | ReStyle-e4e | Horse appearance editing |

Each domain has pre-trained models available and specific applications leveraging the unique characteristics of that domain.

Sources: [README.md:63-86](), [predict.py:19-33]()

## Implementation Details

The applications are implemented through a combination of scripts and notebooks:

1. **Inference Scripts**:
   - `inference_iterative.py` - Standard inference for inversion
   - `inference_iterative_save_coupled.py` - Visualization of iterative refinement
   - `inference_editing.py` - For semantic editing operations
   - `encoder_bootstrapping_inference.py` - For toonification via bootstrapping

2. **Notebooks**:
   - `inference_playground.ipynb` - Interactive exploration of inversion capabilities
   - `animations_playground.ipynb` - For creating animation sequences

3. **Predictor Interface**:
   - `predict.py` - Provides a unified interface for the various applications

The implementation allows for configuration of the number of iterative refinement steps, choice of encoder architecture (pSp or e4e), and domain-specific settings.

Sources: [predict.py:54-81](), [README.md:219-227]()

---

