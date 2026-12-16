<!-- source: DeepWiki mcp.deepwiki.com · repo XingangPan/DragGAN · page 4 Pre-trained Models · fetched 2026-11-19 -->

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/download_model.py](scripts/download_model.py)
- [scripts/download_models.json](scripts/download_models.json)

</details>



This page documents the pre-trained StyleGAN2 models available for use with DragGAN, how to obtain them, and how they integrate into the system. For information about specialized StyleGAN Human models, see [StyleGAN Human Models](#4.1).

## Available Pre-trained Models

DragGAN relies on pre-trained StyleGAN2 models to generate and manipulate images. Several models are provided by default, with others available for manual download.

### Default Models (Automatically Downloaded)

The following models can be automatically downloaded using the provided script:

| Model Name | Resolution | Description | Filename |
|------------|------------|-------------|----------|
| StyleGAN2 Lions | 512×512 | Trained on lion images | stylegan2_lions_512_pytorch.pkl |
| StyleGAN2 Dogs | 1024×1024 | Trained on dog images | stylegan2_dogs_1024_pytorch.pkl |
| StyleGAN2 Horses | 256×256 | Trained on horse images | stylegan2_horses_256_pytorch.pkl |
| StyleGAN2 Elephants | 512×512 | Trained on elephant images | stylegan2_elephants_512_pytorch.pkl |
| StyleGAN2 FFHQ | 512×512 | Trained on human faces (Flickr-Faces-HQ) | stylegan2-ffhq-512x512.pkl |
| StyleGAN2 AFHQ Cat | 512×512 | Trained on cat faces from AFHQ dataset | stylegan2-afhqcat-512x512.pkl |
| StyleGAN2 Car | Varies | Trained on car images | stylegan2-car-config-f.pkl |
| StyleGAN2 Cat | Varies | Trained on cat images | stylegan2-cat-config-f.pkl |

Sources: [scripts/download_models.json:1-10]()

### Additional Models (Manual Download Required)

| Model Name | Description | Storage Location |
|------------|-------------|-----------------|
| StyleGAN-Human | Specialized for human body images | ./checkpoints |
| LHQ (Landscapes HQ) | High-quality landscape images | ./checkpoints |

Sources: [README.md:95-96]()

## Model Integration with DragGAN

The following diagram illustrates how pre-trained models integrate with the core components of DragGAN:

### Model Architecture and Integration

```mermaid
graph TD
    subgraph "Model Layer"
        StyleGANModels["Pre-trained Models\n(checkpoints/*.pkl)"]
    end
    
    subgraph "Core Components"
        Renderer["Renderer System"]
        LatentCode["Latent Code\nManipulation"]
        FeatureExtractor["Feature Extraction"]
    end
    
    subgraph "User Interfaces"
        GradioUI["Gradio Web UI"]
        DesktopUI["Desktop GUI"]
    end
    
    StyleGANModels --> Renderer
    Renderer --> LatentCode
    Renderer --> FeatureExtractor
    GradioUI --> Renderer
    DesktopUI --> Renderer
```

Sources: [README.md:88-97]()

## Downloading Pre-trained Models

### Automatic Download

The easiest way to obtain the default pre-trained models is to use the provided script:

```bash
python scripts/download_model.py
```

This script creates a `checkpoints` directory and downloads all models listed in the configuration file.

Sources: [README.md:89-93](), [scripts/download_model.py:57-78]()

### Download Process

```mermaid
flowchart TD
    Start["Start download script"] --> ReadConfig["Read download_models.json"]
    ReadConfig --> IterateModels["Process each model URL"]
    
    subgraph "Per-Model Process"
        IterateModels --> CheckExists{"Model file\nexists?"}
        CheckExists -- "Yes" --> CheckSize{"Size\nmatches?"}
        CheckSize -- "Yes" --> Skip["Skip download"]
        CheckSize -- "No" --> Download["Redownload model"]
        CheckExists -- "No" --> Download
        Download --> SaveModel["Save to checkpoints/"]
    end
    
    IterateModels --> Complete["All models downloaded"]
```

Sources: [scripts/download_model.py:7-56]()

### Manual Download

For StyleGAN-Human and LHQ (Landscapes HQ) models, manual download is required:

1. Download the StyleGAN-Human model from Google Drive (see README)
2. Download the LHQ model from Google Drive (see README)
3. Place the downloaded files in the `./checkpoints` directory

Sources: [README.md:95-96]()

## Using Models in DragGAN

### Model Selection and Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "User Interface"
    participant Renderer as "Renderer"
    participant StyleGAN as "StyleGAN Model"
    
    User->>UI: Select model from dropdown
    UI->>Renderer: Request model load
    Renderer->>StyleGAN: Load model from checkpoints
    StyleGAN-->>Renderer: Model loaded
    Renderer-->>UI: Model ready
    UI-->>User: Display initial generated image
    
    User->>UI: Define drag points
    UI->>Renderer: Pass drag points
    Renderer->>StyleGAN: Generate and manipulate features
    StyleGAN-->>Renderer: Generate modified image
    Renderer-->>UI: Return updated image
    UI-->>User: Display manipulated image
```

Sources: [README.md:100-115]()

### Model Selection in User Interfaces

Both the Desktop GUI and Gradio web interface provide model selection dropdowns that allow users to choose from available pre-trained models. Once a model is selected:

1. The model is loaded from the `checkpoints` directory
2. An initial image is generated based on a random seed or user-specified seed
3. The user can then define drag points to manipulate the image

Sources: [README.md:100-115]()

## Model Storage and Organization

All pre-trained models are stored in the `checkpoints` directory at the root of the DragGAN repository. The download script creates this directory automatically.

Structure:
```
DragGAN/
├── checkpoints/
│   ├── stylegan2_lions_512_pytorch.pkl
│   ├── stylegan2_dogs_1024_pytorch.pkl
│   ├── stylegan2_horses_256_pytorch.pkl
│   ├── ...
```

Sources: [scripts/download_model.py:65-66]()

## Supporting Custom Pre-trained Models

DragGAN supports loading custom pretrained StyleGAN models. To use a custom model:

1. Place your StyleGAN2 model file (in pickle format) in the `checkpoints` directory
2. Select it through the UI if it's automatically detected

Sources: [README.md:97]()

## Troubleshooting

### Common Issues

- **Model Not Found**: Ensure the model file is in the `checkpoints` directory
- **Download Fails**: Check your internet connection or try downloading manually from the URLs in `scripts/download_models.json`
- **Model Incompatibility**: Ensure you're using StyleGAN2-compatible models

Sources: [scripts/download_model.py:49-55]()

## Next Steps

- For detailed information about how these models are used in the image manipulation pipeline, see [Image Manipulation Pipeline](#3.2)
- For specialized tools for working with human images, see [StyleGAN Human Models](#4.1)
- For advanced usage options, see [Advanced Usage](#5)

---

