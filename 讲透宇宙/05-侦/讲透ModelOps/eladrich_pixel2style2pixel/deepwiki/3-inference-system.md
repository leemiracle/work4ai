<!-- source: DeepWiki mcp.deepwiki.com · repo eladrich/pixel2style2pixel · page 3 Inference System · fetched 2026-11-28 -->

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/inference.py](scripts/inference.py)

</details>



## Purpose and Scope

The Inference System in the Pixel2Style2Pixel (pSp) framework provides mechanisms for applying trained pSp models to perform various image-to-image translation tasks. This document details the components, workflows, and usage patterns of the inference system, enabling users to leverage trained models for tasks such as StyleGAN inversion, face frontalization, sketch-to-face conversion, segmentation-to-face conversion, super-resolution, and toonification.

For information about training pSp models, see [Training System](#2).

## Core Components

```mermaid
graph TD
    subgraph "Inference System Components"
        CLI["Command-line Inference
        (inference.py)"]
        SM["Style Mixing
        (style_mixing.py)"]
        INB["Inference Notebook
        (inference_playground.ipynb)"]
        PRED["Predictor API
        (predictor.py)"]
        
        pSp["pSp Model"]
        FA["Face Alignment"]
        
        CLI --> pSp
        SM --> pSp
        INB --> pSp
        PRED --> pSp
        
        FA --> CLI
        FA --> INB
    end
    
    subgraph "Data Flow"
        Input["Input Images"]
        Output["Output Images"]
        
        Input --> FA
        Input --> CLI
        Input --> SM
        Input --> INB
        Input --> PRED
        
        CLI --> Output
        SM --> Output
        INB --> Output
        PRED --> Output
    end
```

Sources: [README.md:325-349](), [README.md:352-376]()

The Inference System consists of four main components for using trained pSp models:

1. **Command-line Inference** - Implemented in `inference.py`, this script provides a straightforward way to process batches of images using a trained model.
2. **Style Mixing** - Implemented in `style_mixing.py`, this component enables multi-modal synthesis by injecting random style vectors into specific layers.
3. **Inference Notebook** - An interactive Jupyter notebook that allows for exploratory inference.
4. **Predictor API** - A programmatic interface for incorporating pSp inference into other applications.

## Inference Workflow

```mermaid
sequenceDiagram
    participant User
    participant Script as "inference.py"
    participant Model as "pSp Model"
    participant Dataset as "InferenceDataset"
    participant Storage as "File System"
    
    User->>Script: Run with options (checkpoint_path, data_path, etc.)
    Script->>Storage: Load checkpoint
    Script->>Model: Initialize pSp with options
    Script->>Dataset: Create dataset from input directory
    
    loop For each batch of images
        Script->>Dataset: Get input batch
        Script->>Model: run_on_batch(input_batch)
        Model-->>Script: Return result_batch
        
        loop For each image in batch
            Script->>Storage: Save result image
            opt If couple_outputs is True
                Script->>Storage: Save side-by-side comparison
            end
        end
    end
    
    Script->>Storage: Save runtime statistics
```

Sources: [scripts/inference.py:22-109]()

### Loading the Model

The inference system loads a trained pSp model from a checkpoint file and initializes it with options from both the checkpoint and user-provided test options. This ensures that the model is configured correctly for the specific task:

```python
# Load checkpoint and update options
ckpt = torch.load(test_opts.checkpoint_path, map_location='cpu')
opts = ckpt['opts']
opts.update(vars(test_opts))
# Initialize model
net = pSp(opts)
net.eval()
net.cuda()
```

Sources: [scripts/inference.py:39-51]()

### Processing Input Images

The system supports various input types through the `InferenceDataset` class, which applies appropriate transformations based on the dataset type:

```python
# Create dataset and dataloader
dataset_args = data_configs.DATASETS[opts.dataset_type]
transforms_dict = dataset_args['transforms'](opts).get_transforms()
dataset = InferenceDataset(root=opts.data_path,
                           transform=transforms_dict['transform_inference'],
                           opts=opts)
dataloader = DataLoader(dataset,
                        batch_size=opts.test_batch_size,
                        shuffle=False,
                        num_workers=int(opts.test_workers),
                        drop_last=True)
```

Sources: [scripts/inference.py:53-63]()

### Generating Outputs

The core inference functionality is implemented in the `run_on_batch` function, which handles the forward pass through the model:

```mermaid
flowchart TD
    subgraph "run_on_batch function"
        Input["Input Batch"] --> CheckMask["Check for Latent Mask"]
        
        CheckMask -->|"No Mask"| StandardInference["Standard Inference:
        net(inputs, randomize_noise=False)"]
        
        CheckMask -->|"Has Mask"| StyleMixing["Style Mixing Process"]
        
        StyleMixing --> GenerateLatent["Generate Random Latent Vector"]
        GenerateLatent --> InjectLatent["Inject Latent into Specified Layers"]
        InjectLatent --> MixedOutput["Output with Mixed Styles"]
        
        StandardInference --> Output["Result Batch"]
        MixedOutput --> Output
    end
```

Sources: [scripts/inference.py:112-132]()

When no latent mask is provided, the function performs standard inference. When a latent mask is specified, it performs style mixing by:
1. Generating a random latent vector
2. Injecting this vector into specific layers of the StyleGAN generator (specified by the latent mask)
3. Controlling the mixing strength with the alpha parameter

## Style Mixing for Multi-Modal Synthesis

Style mixing enables generating multiple outputs from a single input image by injecting random style vectors into specific layers of the StyleGAN generator:

```mermaid
graph TD
    subgraph "Style Mixing Process"
        Input["Input Image"] --> Encoder["pSp Encoder"]
        Encoder --> LatentW["W+ Latent Space"]
        
        RandomLatent["Random Latent
        Vectors"] --> Injection["Latent Injection"]
        
        LatentW --> Injection
        LatentMask["Latent Mask
        e.g. 8,9,10,...,17"] --> Injection
        MixAlpha["Mix Alpha
        (Mixing Strength)"] --> Injection
        
        Injection --> StyleGAN["StyleGAN Generator"]
        StyleGAN --> OutputVariants["Multiple Output
        Variants"]
    end
```

Sources: [README.md:352-376]()

The style mixing functionality is controlled by several parameters:
- `latent_mask`: Specifies which StyleGAN layers to inject the random latent code into (e.g., `8,9,10,11,12,13,14,15,16,17` for fine details)
- `mix_alpha`: Controls the mixing strength between the input latent and the randomly drawn latent
- `n_outputs_to_generate`: Determines how many variants to generate for each input image

Style mixing is particularly useful for conditional image synthesis tasks (sketch-to-face, segmentation-to-face) and super-resolution, where multiple plausible outputs might exist for a single input.

## Command-line Interface

The inference system provides a command-line interface through `scripts/inference.py` with the following key options:

| Option | Description |
|--------|-------------|
| `--exp_dir` | Directory to save experiment results |
| `--checkpoint_path` | Path to model checkpoint |
| `--data_path` | Path to the test data |
| `--test_batch_size` | Batch size for testing |
| `--test_workers` | Number of test workers |
| `--couple_outputs` | Whether to save a side-by-side comparison of input and output |
| `--resize_outputs` | Whether to resize outputs to 256x256 (default is 1024x1024) |
| `--resize_factors` | Comma-separated downsampling factors for super-resolution |
| `--latent_mask` | Comma-separated list of latent indices to manipulate |
| `--mix_alpha` | Alpha value for latent mixing (default=None) |
| `--n_images` | Maximum number of images to process |

Sources: [scripts/inference.py:1-136](), [README.md:325-349]()

## Applications and Use Cases

The inference system supports various image-to-image translation applications:

### StyleGAN Inversion

Maps real images to the StyleGAN latent space, enabling high-quality reconstruction.

### Face Frontalization

Generates front-facing faces from profile or angled face images.

### Conditional Image Synthesis

Transforms sketch images or segmentation maps into photorealistic face images.

### Super Resolution

Upscales low-resolution images to higher resolutions with realistic details.

### Toonification

Converts real face images into toonified versions using a specialized StyleGAN generator.

Sources: [README.md:76-103](), [README.md:411-419]()

## Inference Outputs

The system saves outputs in two directories:
1. `inference_results`: Contains only the output images
2. `inference_coupled`: Contains side-by-side comparisons of input and output (when `--couple_outputs` is used)

For super-resolution tasks, the coupled output includes the original high-resolution image, the downsampled input, and the generated output.

Sources: [scripts/inference.py:82-101]()

## Runtime Performance

The system measures and reports inference runtime statistics, saving them to a `stats.txt` file in the experiment directory:

```
Runtime {mean}+-{std}
```

where `mean` and `std` are the mean and standard deviation of processing time per batch.

Sources: [scripts/inference.py:104-109]()

---

