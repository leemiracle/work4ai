<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/open_clip · page 3 Using Pretrained Models · fetched 2026-11-19 -->

# Using Pretrained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/LOW_ACC.md](docs/LOW_ACC.md)
- [docs/PRETRAINED.md](docs/PRETRAINED.md)
- [docs/model_profile.csv](docs/model_profile.csv)
- [docs/openclip_classification_results.csv](docs/openclip_classification_results.csv)
- [docs/openclip_multilingual_retrieval_results.csv](docs/openclip_multilingual_retrieval_results.csv)
- [docs/openclip_results.csv](docs/openclip_results.csv)
- [docs/openclip_retrieval_results.csv](docs/openclip_retrieval_results.csv)
- [src/open_clip/__init__.py](src/open_clip/__init__.py)
- [src/open_clip/convert.py](src/open_clip/convert.py)
- [src/open_clip/factory.py](src/open_clip/factory.py)
- [src/open_clip/model.py](src/open_clip/model.py)
- [src/open_clip/model_configs/ViT-H-14-378-quickgelu.json](src/open_clip/model_configs/ViT-H-14-378-quickgelu.json)
- [src/open_clip/model_configs/nllb-clip-base-siglip.json](src/open_clip/model_configs/nllb-clip-base-siglip.json)
- [src/open_clip/model_configs/nllb-clip-large-siglip.json](src/open_clip/model_configs/nllb-clip-large-siglip.json)
- [src/open_clip/pretrained.py](src/open_clip/pretrained.py)
- [src/open_clip/push_to_hf_hub.py](src/open_clip/push_to_hf_hub.py)
- [src/open_clip/tokenizer.py](src/open_clip/tokenizer.py)

</details>



This page provides a high-level guide on how to discover, load, and utilize the extensive library of pretrained models in OpenCLIP. It serves as a central hub for understanding the model registry, inference workflows, and performance characteristics.

## Overview of Pretrained Models

OpenCLIP provides access to hundreds of pretrained model checkpoints. These include original OpenAI weights, models trained by the OpenCLIP team on datasets like LAION-400M, LAION-2B, and DataComp-1B, as well as state-of-the-art architectures like SigLIP2, EVA, and MobileCLIP.

For a comprehensive listing of all available architectures and their specific pretrained tags, see **[Available Pretrained Models](#3.1)**.

## Model Loading Workflow

The core of the OpenCLIP inference API is the factory system. This system handles everything from fetching configuration files to downloading weights and setting up the appropriate image transformation pipeline.

### Core Loading Functions
*   `create_model_and_transforms`: The standard entry point that returns the model and both training/validation preprocessing functions [src/open_clip/factory.py:472-533]().
*   `create_model_from_pretrained`: A convenience wrapper optimized for inference that returns the model and a single evaluation transform [src/open_clip/factory.py:536-586]().
*   `get_tokenizer`: Retrieves the correct tokenizer (Simple, HF-based, or SigLIP) associated with a specific model architecture [src/open_clip/factory.py:434-469]().

### Natural Language to Code Entity Space: Loading

```mermaid
flowchart TD
    subgraph "Natural Language Concepts"
        ModelArch["Model Architecture"]
        Weights["Pretrained Weights"]
        Preproc["Preprocessing"]
    end

    subgraph "Code Entity Space (src/open_clip/factory.py)"
        MName["model_name (str)"]
        PTag["pretrained (str)"]
        CMAT["create_model_and_transforms()"]
        CMFP["create_model_from_pretrained()"]
        GMC["get_model_config()"]
    end

    ModelArch --> MName
    Weights --> PTag
    MName --> CMAT
    PTag --> CMAT
    CMAT --> GMC
    GMC --> MConfig["_MODEL_CONFIGS (dict)"]
    CMAT --> CMFP
```
Sources: [src/open_clip/factory.py:27-55](), [src/open_clip/factory.py:472-586]()

For technical details on precision modes (`fp16`, `bf16`), device mapping, and loading from local directories vs. Hugging Face Hub, see **[Loading and Inference](#3.2)**.

## Inference and Usage

Once loaded, OpenCLIP models are typically used to extract features from images and text to compute similarity scores or perform zero-shot classification.

### Feature Extraction Process
1.  **Image Path**: Images are passed through `preprocess_val` and then `model.encode_image()`.
2.  **Text Path**: Text strings are tokenized using `tokenize()` and then passed to `model.encode_text()`.
3.  **Similarity**: Features are usually L2-normalized before computing the dot product to get cosine similarity.

### System Architecture: Feature Flow

```mermaid
sequenceDiagram
    participant User
    participant Factory as "factory.py"
    participant Model as "model.py (CLIP/CustomTextCLIP)"
    participant Transform as "transform.py"

    User->>Factory: create_model_and_transforms(model_name, pretrained)
    Factory-->>User: model, preprocess_val
    
    User->>Transform: preprocess_val(PIL_Image)
    Transform-->>User: Image_Tensor
    
    User->>Model: model.encode_image(Image_Tensor)
    Model-->>User: image_features
    
    User->>Model: model.encode_text(token_ids)
    Model-->>User: text_features
```
Sources: [src/open_clip/factory.py:472-533](), [src/open_clip/model.py:456-491](), [src/open_clip/transform.py:160-201]()

## Performance and Benchmarks

The OpenCLIP repository maintains detailed logs of model performance across 38+ datasets, including ImageNet-1k zero-shot accuracy, retrieval metrics (Recall@K), and robustness benchmarks.

*   **ViT-L/14 (DataComp-1B)**: 79.2% ImageNet zero-shot [README.md:51-51]().
*   **ViT-gopt-16-SigLIP2-384**: 85.0% ImageNet zero-shot [README.md:63-63]().
*   **PE-Core-bigG-14-448**: 85.4% ImageNet zero-shot [README.md:64-64]().

For a full breakdown of GFLOPs, parameter counts, and detailed benchmark results, see **[Model Performance](#3.3)**.

## Child Pages

| Page | Description |
|------|-------------|
| **[Available Pretrained Models](#3.1)** | Comprehensive listing of available pretrained models, registries, and families (ViT, SigLIP2, EVA, etc.). |
| **[Loading and Inference](#3.2)** | Technical guide to loading models, weight conversion, and performing inference. |
| **[Model Performance](#3.3)** | Performance metrics, zero-shot results, and model profiles (GFLOPs/Params). |

Sources: [README.md:42-64](), [docs/PRETRAINED.md:1-13](), [docs/openclip_results.csv:1-10]()

---

