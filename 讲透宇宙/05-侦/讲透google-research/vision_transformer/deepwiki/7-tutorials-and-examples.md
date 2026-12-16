<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vision_transformer · page 7 Tutorials and Examples · fetched 2026-11-24 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [lit.ipynb](lit.ipynb)
- [vit_jax.ipynb](vit_jax.ipynb)
- [vit_jax_augreg.ipynb](vit_jax_augreg.ipynb)

</details>



This page provides a comprehensive guide to the tutorial notebooks and example code included in the Vision Transformer repository. These tutorials demonstrate how to use the implemented models (ViT, MLP-Mixer, and LiT), explore pre-trained checkpoints, and fine-tune models on custom datasets. For information about model architectures, see [Model Architectures](#2) and for details on checkpoint management, see [Checkpoint Management](#6).

## Available Notebooks

The repository includes three main interactive Colab notebooks that serve as tutorials for different aspects of the codebase:

| Notebook | Description | Target Audience |
|----------|-------------|-----------------|
| vit_jax.ipynb | Demonstrates JAX implementation of Vision Transformers and MLP-Mixers, annotated step-by-step with editable code | Users who want to understand the underlying code |
| vit_jax_augreg.ipynb | For exploring over 50k pre-trained checkpoints, selecting models, and fine-tuning on custom datasets | Users looking for practical model selection and fine-tuning |
| lit.ipynb | Focuses on LiT (Locked-image text Tuning) models with both image and text encoders | Users interested in vision-language models |

Sources: [README.md:46-75]()

## Notebook Workflow Diagram

```mermaid
flowchart TD
    subgraph "Available Tutorials"
        vitJax["vit_jax.ipynb"]
        vitAugreg["vit_jax_augreg.ipynb"]
        litNotebook["lit.ipynb"]
    end

    subgraph "Model Architectures"
        vitModel["Vision Transformer (ViT)"]
        mixerModel["MLP-Mixer"]
        litModel["LiT Models"]
    end

    subgraph "Capabilities"
        understand["Understand Code Implementation"]
        explore["Explore Pre-trained Checkpoints"]
        finetune["Fine-tune Models"]
        customData["Work with Custom Datasets"]
        inference["Run Inference"]
    end

    vitJax --> vitModel
    vitJax --> mixerModel
    vitJax --> understand
    vitJax --> inference
    
    vitAugreg --> vitModel
    vitAugreg --> explore
    vitAugreg --> finetune
    vitAugreg --> customData
    
    litNotebook --> litModel
    litNotebook --> inference
```

Sources: [README.md:46-75](), [vit_jax.ipynb:9-21]()

## Vision Transformer (ViT) and MLP-Mixer Tutorial

The `vit_jax.ipynb` notebook provides an interactive environment for understanding the JAX implementation of Vision Transformers and MLP-Mixer models. This notebook is designed to help users:

1. Understand the code structure and implementation 
2. Set up the development environment
3. Load pre-trained models
4. Process image data
5. Run inference with the models

### Setup and Environment

The notebook begins with setting up the environment, including:

1. Cloning the repository and installing dependencies
2. Downloading pre-trained model checkpoints
3. Setting up JAX to work with available accelerators (GPU/TPU)

Key code areas to review:

- Repository setup: [vit_jax.ipynb:172-175]()
- Dependency installation: [vit_jax.ipynb:182-203]()
- Model checkpoint downloading: [vit_jax.ipynb:321-333]()

### Data Processing Pipeline

The notebook demonstrates how to load and process image data for both inference and fine-tuning:

```mermaid
flowchart LR
    raw["Raw Images"]
    datasets["TFDS Datasets"]
    processed["Processed Data"]
    model["Model Input"]
    
    raw -->|"Load via TFDS"| datasets
    datasets -->|"input_pipeline.get_data_from_tfds()"| processed
    processed -->|"Resizing & Normalization"| model
    
    subgraph "Data Processing Steps"
        resize["Resize (224x224)"]
        normalize["Normalize (-1 to 1)"]
        batch["Batch Formation"]
        augment["Data Augmentation"]
    end
    
    processed --> resize
    resize --> normalize
    normalize --> augment
    augment --> batch
    batch --> model
```

Sources: [vit_jax.ipynb:933-938](), [vit_jax.ipynb:963-971]()

### Model Loading and Inference

The notebook shows how to:

1. Load a pre-trained ViT or MLP-Mixer model
2. Process input images
3. Run inference to get predictions

Key code sections:

- Model loading: [vit_jax.ipynb:321-333]()
- Image preprocessing: [vit_jax.ipynb:593-624]()
- Running inference: [vit_jax.ipynb:974-986]()

## AugReg Checkpoints Tutorial

The `vit_jax_augreg.ipynb` notebook focuses on exploring the over 50,000 Vision Transformer and hybrid checkpoints that were trained with varying degrees of data augmentation and model regularization as described in the "How to train your ViT?" paper.

### Checkpoint Selection Process

```mermaid
flowchart TD
    start["Start"]
    explore["Explore Available Checkpoints"]
    select["Select Checkpoint by Performance"]
    download["Download Selected Checkpoint"]
    finetune["Fine-tune on Target Dataset"]
    evaluate["Evaluate Performance"]
    
    start --> explore
    explore --> select
    select --> download
    download --> finetune
    finetune --> evaluate
    
    subgraph "Checkpoint Filtering Options"
        modelSize["Model Size (Ti/S/B/L)"]
        resolution["Resolution (16/32)"]
        pretraining["Pretraining Dataset"]
        augmentation["Augmentation Strategy"]
    end
    
    select --- modelSize
    select --- resolution
    select --- pretraining
    select --- augmentation
```

Sources: [README.md:146-153](), [README.md:217-226]()

### Fine-tuning on Custom Datasets

The notebook allows users to fine-tune models on:

1. Standard TFDS datasets (CIFAR-10, CIFAR-100, ImageNet, etc.)
2. Custom datasets from Google Drive
3. Datasets with examples in individual JPEG files

The fine-tuning process involves:

1. Selecting an appropriate pre-trained checkpoint
2. Configuring the training parameters
3. Running the fine-tuning process
4. Evaluating the fine-tuned model

Example command for fine-tuning (as shown in the notebook):

```
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/augreg.py:R_Ti_16 \
    --config.dataset=oxford_iiit_pet \
    --config.base_lr=0.01
```

Sources: [README.md:146-153](), [README.md:112-129]()

## LiT (Locked-image text Tuning) Tutorial

The `lit.ipynb` notebook demonstrates how to use LiT models, which combine vision and language models for zero-shot transfer capabilities.

### LiT Model Architecture

```mermaid
flowchart TD
    subgraph "LiT Model Structure"
        imageEncoder["Image Encoder (Vision Transformer)"]
        textEncoder["Text Encoder (Transformer)"]
        projection["Projection Layers"]
        similarity["Similarity Computation"]
    end
    
    subgraph "Inputs"
        images["Images"]
        texts["Text Prompts"]
    end
    
    subgraph "Outputs"
        imageEmbeddings["Image Embeddings"]
        textEmbeddings["Text Embeddings"]
        scores["Similarity Scores"]
    end
    
    images --> imageEncoder
    texts --> textEncoder
    
    imageEncoder --> imageEmbeddings
    textEncoder --> textEmbeddings
    
    imageEmbeddings --> projection
    textEmbeddings --> projection
    
    projection --> similarity
    similarity --> scores
```

Sources: [lit.ipynb:5-17](), [README.md:306-335]()

### Using LiT Models

The notebook demonstrates:

1. Loading pre-trained LiT models
2. Processing images with the image encoder
3. Converting text descriptions to tokens with the text encoder
4. Computing similarity between images and text

Key sections in the notebook:

- Model loading: [lit.ipynb:127-164]()
- Image preprocessing: [lit.ipynb:416-454]()
- Text tokenization and processing (not fully shown in the provided excerpts)
- Computing similarities for zero-shot classification or retrieval

Available LiT models include:

- LiT-B16B: Base model with ViT-B/16 image encoder
- LiT-L16L: Large model with ViT-L/16 image encoder
- LiT-L16S: Large image encoder with smaller text encoder
- LiT-L16Ti: Large image encoder with tiny text encoder

Sources: [lit.ipynb:99-114](), [README.md:306-347]()

## Common Usage Patterns

All three notebooks follow similar patterns for setting up the environment and loading models:

1. **Installation and Setup**:
   ```python
   # Clone repository and install dependencies
   git clone --depth=1 https://github.com/google-research/vision_transformer
   pip install -r vit_jax/requirements.txt  # For GPU
   # or
   pip install -r vit_jax/requirements-tpu.txt  # For TPU
   ```

2. **Loading Pre-trained Models**:
   ```python
   # For ViT/MLP-Mixer
   from vit_jax import models
   model = models.get_model('ViT-B_32')  # or other model name
   variables = model.load_variables()
   
   # For LiT
   model_name = 'LiT-B16B'
   lit_model = models.get_model(model_name)
   lit_variables = lit_model.load_variables()
   tokenizer = lit_model.get_tokenizer()
   ```

3. **Data Processing**:
   ```python
   # For image data
   from vit_jax import input_pipeline
   ds_train = input_pipeline.get_data_from_tfds(config=config, mode='train')
   ds_test = input_pipeline.get_data_from_tfds(config=config, mode='test')
   ```

Sources: [vit_jax.ipynb:171-204](), [vit_jax.ipynb:572-579](), [lit.ipynb:65-166]()

## Running the Tutorials on Cloud

For larger datasets or more compute-intensive fine-tuning, the README provides instructions for setting up the tutorials on Google Cloud VMs with GPUs or TPUs.

### VM Setup Process

```mermaid
flowchart TD
    createVM["Create VM with GPU/TPU"]
    setupEnv["Set Up Environment"]
    clone["Clone Repository"]
    install["Install Dependencies"]
    download["Download Pre-trained Models"]
    run["Run Fine-tuning/Inference"]
    
    createVM --> setupEnv
    setupEnv --> clone
    clone --> install
    install --> download
    download --> run
    
    subgraph "GPU Setup"
        gpuImage["Select ML Image"]
        gpuMachine["Choose Machine Type"]
        gpuAccel["Add GPU Accelerators"]
    end
    
    subgraph "TPU Setup"
        tpuIdentity["Set Up Service Identity"]
        tpuVM["Create TPU VM"]
        tpuVersion["Select TPU Version"]
    end
    
    createVM --- gpuImage
    createVM --- gpuMachine
    createVM --- gpuAccel
    
    createVM --- tpuIdentity
    createVM --- tpuVM
    createVM --- tpuVersion
```

Sources: [README.md:356-420](), [README.md:421-458]()

## Expected Results from Tutorials

The README provides expected results for various models on different datasets, which serves as a benchmark for users running the tutorials:

| Model | Dataset | Expected Accuracy | Training Time |
|-------|---------|-------------------|---------------|
| ViT-B/16 | CIFAR-10 | 98.86% | 39 minutes |
| ViT-B/16 | CIFAR-100 | 91.15% | 39 minutes |
| Mixer-B/16 | CIFAR-10 | 96.82% | 9.6 hours |
| Mixer-L/16 | CIFAR-10 | 98.34% | 10.0 hours |
| LiT-B16B | ImageNet zero-shot | 73.9% | - |
| LiT-L16L | ImageNet zero-shot | 75.7% | - |

Sources: [README.md:252-258](), [README.md:298-303](), [README.md:339-347]()

## Extending the Examples

The tutorials are designed to be extended for various purposes:

1. **Custom Datasets**: The `vit_jax_augreg.ipynb` notebook demonstrates how to use custom datasets for fine-tuning
2. **Different Model Configurations**: All notebooks show how to select and configure different model variants
3. **Hyperparameter Tuning**: Examples of adjusting learning rates, batch sizes, and other training parameters
4. **Model Export**: While not explicitly covered, the notebooks show how to load and manipulate model parameters

When extending the examples, users should consider:
- Memory constraints (adjusting batch sizes or using gradient accumulation)
- Dataset size and preprocessing needs
- Training time (TPUs offer significant speedups)
- Checkpoint selection (larger models may give better accuracy but require more compute)

Sources: [README.md:169-173](), [README.md:146-158]()

## Troubleshooting Common Issues

The tutorials include information on handling common issues:

1. **Out-of-memory errors**: Increase `--config.accum_steps` or decrease `--config.batch`
2. **Host OOM errors**: Decrease `--config.shuffle_buffer`
3. **TPU connectivity**: Ensure proper setup with `jax.tools.colab_tpu.setup_tpu()`
4. **Model loading errors**: Verify paths and model names against available checkpoints

Sources: [README.md:169-173](), [vit_jax.ipynb:362-369]()

---

