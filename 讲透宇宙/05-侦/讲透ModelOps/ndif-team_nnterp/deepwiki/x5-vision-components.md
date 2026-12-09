<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnterp · extra page Vision Components · fetched 2026-11-28 -->

# Vision Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/vision-design.md](docs/developing/vision-design.md)
- [docs/reference/families.md](docs/reference/families.md)
- [docs/usage/residual-stream.md](docs/usage/residual-stream.md)
- [docs/usage/root-values.md](docs/usage/root-values.md)
- [docs/usage/vision.md](docs/usage/vision.md)
- [encyclopedia/entries/phi3.py](encyclopedia/entries/phi3.py)
- [encyclopedia/vision/__init__.py](encyclopedia/vision/__init__.py)
- [encyclopedia/vision/clip.py](encyclopedia/vision/clip.py)
- [encyclopedia/vision/siglip.py](encyclopedia/vision/siglip.py)
- [nnterp/components/__init__.py](nnterp/components/__init__.py)
- [nnterp/components/layer.py](nnterp/components/layer.py)
- [nnterp/components/standard.py](nnterp/components/standard.py)
- [nnterp/components/vision.py](nnterp/components/vision.py)
- [tests/families/suite.py](tests/families/suite.py)
- [tests/families/test_gemma.py](tests/families/test_gemma.py)
- [tests/families/test_phi3.py](tests/families/test_phi3.py)
- [tests/families/vision_suite.py](tests/families/vision_suite.py)

</details>



## Purpose and Scope

The vision components module, located at `nnterp/components/vision.py` [nnterp/components/vision.py:1-30](), standardizes the multimodal extension of image-text-to-text checkpoints (such as LLaVA, Gemma 3, Qwen-VL, Mistral 3, and Llama 4). A multimodal checkpoint comprises a standard text language model, a vision tower, a multimodal projector, and an insertion mechanism (`ImageScatter`) that injects projected visual features into the text token embeddings at designated image tokens [docs/developing/vision-design.md:13-17](). 

This page details how nnterp intercepts and structures the vision tower, instantiates standardized blocks (`VisionLayer`, `VisionAttention`, `VisionMlp`), handles variable resolutions, and manages the spatial bridge between image patch representations and the text sequence stream (`image_token_mask` and `image_features`) [docs/developing/vision-design.md:1-42]().

Sources: [nnterp/components/vision.py:1-30](), [docs/developing/vision-design.md:1-42]()

---

## Core Vision Envoys and Layouts

Unlike the text token stream, the vision tower operates over image patches, crops, or tiles. nnterp defines strict `jaxtyping` shapes to preserve dimensions across disparate vision transformer architectures (SigLIP, CLIP, Pixtral, and Qwen ViT) [nnterp/components/vision.py:46-55]() and [docs/developing/vision-design.md:72-84]():

| Layout Type | Shape Expression | Description |
| --- | --- | --- |
| `Patches` | `Float[Tensor, "images patches vision_hidden_size"]` | The tower's stream: one row per image/crop, by patch tokens (with CLIP/SigLIP CLS token first), dimensioned to `vision_hidden_size` [nnterp/components/vision.py:46-49]() |
| `ImageTokenMask` | `Bool[Tensor, "batch seq"]` | A boolean mask tracking which positions within the text model's batch sequences hold an image token [nnterp/components/vision.py:50-51]() |
| `ImageFeatures` | `Float[Tensor, "image_tokens hidden_size"]` | Flattened tensor containing the projected features that are scattered into the text model's embedding stream at image token locations [nnterp/components/vision.py:52-54]() |

Sources: [nnterp/components/vision.py:40-55](), [docs/developing/vision-design.md:72-84]()

---

## Natural Language Space to Code Entity Space: Vision Architecture Bridge

This diagram maps high-level multimodal conceptual entities to their concrete classes and resolution paths within the `nnterp` codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        VT["Vision Tower Model"]
        VB["Vision Transformer Block"]
        PR["Multimodal Projector"]
        SC["Image Feature Scatterer"]
    end

    subgraph "Code Entity Space"
        CP["nnterp.components.vision.Vision"]
        VL["nnterp.components.vision.VisionLayer"]
        PJ["model.projector"]
        IS["nnterp.components.vision.ImageScatter"]
    end

    VT --> CP
    VB --> VL
    PR --> PJ
    SC --> IS

    CP -.->|"aliases via RENAME"| R1["model.vision"]
    VL -.->|"aliases via ENVOYS"| R2["vision.layers[i]"]
    IS -.->|"hosts scatter target"| R3["scatter_host()"]
```
Sources: [nnterp/components/vision.py:1-30](), [docs/developing/vision-design.md:10-42]()

---

## Vision Block System and Inheritance

The vision tower's interior blocks inherit from standard text components while adapting their tensor spaces to `Patches` [nnterp/components/vision.py:11-23]():

- **`Vision`**: The tower's root envoy, accessed via `model.vision`. It exposes tower-specific configuration dimensions (e.g., `vision_hidden_size`, `num_layers`) separately from the language model's root attributes [docs/developing/vision-design.md:28-30]().
- **`VisionLayer`**: Subclass of `Layer`, managing pre-norm attention and MLP structures for vision transformers [nnterp/components/vision.py:41-43]().
- **`VisionAttention`**: Subclass of `Attention`. Attention probabilities form a `Pattern` whose query and key axes represent image patches rather than causal text sequences [nnterp/components/vision.py:16-19]().
- **`VisionMlp`**: Subclass of `Mlp`, processing patch embeddings through the tower's intermediate dimensions.

Packed or 2-D image tensors (such as those in the Qwen ViT, which output `[patches, vision_hidden_size] without a leading image dimension`) are automatically promoted via `as_patches()` to maintain uniform tensor ranks across diverse backends [nnterp/components/vision.py:137-140]().

Sources: [nnterp/components/vision.py:11-44](), [docs/developing/vision-design.md:72-100]()

---

## Data Flow: From Image Input to Text Stream Insertion

The following diagram tracks the processing pipeline of visual inputs through the tower, projector, and scatter insertion point.

```mermaid
graph LR
    subgraph "Image Input Pipeline"
        IMG["PIL Image / Pixel Values"] --> TOWER["model.vision (Vision)"]
        TOWER --> BLKS["vision.layers[i] (VisionLayer)"]
        BLKS --> TOUT["tower_output"]
    end

    subgraph "Projection & Alignment"
        TOUT --> PROJ["model.projector"]
        PROJ --> FEATS["vision.image_features"]
    end

    subgraph "Text Embedding Stream"
        PROMPTS["Text Tokens + Image Placeholders"] --> MASK["vision.image_token_mask"]
        FEATS --> SCATTER["ImageScatter / ROOT_SCATTER"]
        MASK --> SCATTER
        SCATTER --> EMB["layers[0].input"]
    end
```
Sources: [nnterp/components/vision.py:1-30](), [docs/developing/vision-design.md:64-70]()

---

## Image Integration: Mask, Features, and Scatter

Where visual features intersect with the language model is governed by dedicated helper functions and properties within `nnterp/components/vision.py`:

- **`image_token_id(config)`**: Scans configuration attributes (`image_token_id`, `image_token_index`) to locate the reserved token ID assigned to image placeholders [nnterp/components/vision.py:57-63]().
- **`vision.image_token_mask`**: Evaluates input identifiers against the image token ID to return a boolean mask of shape `[batch, seq]` [nnterp/components/vision.py:50-51]() and [nnterp/components/vision.py:75-80]().
- **`vision.image_features`**: Read at the exact point of injection within the module designated by `ImageScatter` or `ROOT_SCATTER` [nnterp/components/vision.py:83-118](). It satisfies the invariant:
  $$\text{layers}[0].\text{input}[\text{vision}.\text{image\_token\_mask}] == \text{vision}.\text{image\_features}$$ [nnterp/components/vision.py:24-29]()
- **`variable_resolution(vision)`**: Raises an `Unavailable` exception on towers that accept dynamic resolutions (e.g., Qwen-VL series with `image_grid_thw`), providing instructions to read dimensions from processor outputs instead [nnterp/components/vision.py:66-73]().

Sources: [nnterp/components/vision.py:57-140](), [docs/usage/vision.md:10-49]()

---

## Tower Variants and Mapping Catalog

Different model families employ distinct native names for their vision modules. The family registry maps these variations into standard `nnterp` paths via `RENAME` configurations:

| Vision Architecture | Tower Root Path (`model.vision`) | Patch Embedding (`vision.patch_embed`) | Layers Path (`vision.layers`) | Projector Path (`model.projector`) |
| --- | --- | --- | --- | --- |
| **SigLIP** (Gemma 3, PaliGemma, Idefics 3) | `model.vision_tower` (or `vision_model`) [docs/usage/vision.md:74]() | `embeddings.patch_embedding` [docs/usage/vision.md:74]() | `encoder.layers` [docs/usage/vision.md:74]() | `model.multi_modal_projector` (or `connector`) [docs/usage/vision.md:74]() |
| **CLIP** (Llava 1.5, BakLLaVA) | `model.vision_tower` [docs/usage/vision.md:75]() | `embeddings.patch_embedding` [docs/usage/vision.md:75]() | `encoder.layers` [docs/usage/vision.md:75]() | `model.multi_modal_projector` [docs/usage/vision.md:75]() |
| **Pixtral** (Mistral 3) | `model.vision_tower` [docs/usage/vision.md:76]() | `patch_conv` [docs/usage/vision.md:76]() | `transformer.layers` [docs/usage/vision.md:76]() | `model.multi_modal_projector` [docs/usage/vision.md:76]() |
| **Qwen ViT** (Qwen2/2.5/3-VL) | `model.visual` [docs/usage/vision.md:77]() | `patch_embed` [docs/usage/vision.md:77]() | `blocks` [docs/usage/vision.md:77]() | `visual.merger` (Internal) [docs/usage/vision.md:77]() |

Sources: [docs/usage/vision.md:64-78](), [tests/families/vision_suite.py:66-102]()

---

