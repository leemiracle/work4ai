<!-- source: DeepWiki mcp.deepwiki.com · repo CompVis/stable-diffusion · page 6 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ldm/models/diffusion/ddpm.py](ldm/models/diffusion/ddpm.py)
- [main.py](main.py)

</details>



## Purpose and Scope

This guide provides technical information for developers who want to extend, modify, or understand the implementation details of Stable Diffusion. It covers the project structure, core components, training pipeline, and guidance for customizing the model. For basic usage instructions, see [Usage Guide](#3) and for details on the model architecture itself, see [Model Architecture](#4).

## Project Structure

Stable Diffusion is organized with a clear structure to separate different components of the system. Understanding this organization is essential for developers looking to extend or modify the model.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["Root Directory"] --> Scripts["scripts/"]
        Root --> LDM["ldm/"]
        Root --> Configs["configs/"]
        Root --> Assets["assets/"]
        Root --> Models["models/"]
        
        Scripts --> txt2img["txt2img.py"]
        Scripts --> img2img["img2img.py"]
        
        LDM --> Models_LDM["models/"]
        LDM --> Modules["modules/"]
        LDM --> Data["data/"]
        
        Models_LDM --> Diffusion["diffusion/"]
        Diffusion --> ddpm["ddpm.py"]
        Diffusion --> ddim["ddim.py"]
        Diffusion --> dpm_solver["dpm_solver/"]
        
        Modules --> DiffusionModules["diffusionmodules/"]
        Modules --> Encoders["encoders/"]
        
        Configs --> LatentDiffusion["latent-diffusion/"]
    end
```

Sources: [README.md:1-52](), [ldm/models/diffusion/ddpm.py:1-33]()

### Key Directories

| Directory | Purpose |
|-----------|---------|
| `scripts/` | Contains entry point scripts for image generation (`txt2img.py`, `img2img.py`) |
| `ldm/` | Core implementation of Latent Diffusion Models |
| `ldm/models/` | Model implementations including diffusion models |
| `ldm/modules/` | Building blocks like UNet, attention, etc. |
| `ldm/data/` | Dataset handling code |
| `configs/` | Configuration files for model variants |
| `models/` | Directory for storing model checkpoints |

The repository follows a modular design, making it possible to extend different parts of the system independently.

## Core Components and Architecture

Stable Diffusion is built on a hierarchical class structure that implements the diffusion model framework. Understanding these classes and their relationships is crucial for extending the model.

```mermaid
classDiagram
    class LightningModule {
        +training_step()
        +validation_step()
        +configure_optimizers()
    }
    
    class DDPM {
        +register_schedule()
        +p_sample_loop()
        +q_sample()
        +p_losses()
    }
    
    class LatentDiffusion {
        +encode_first_stage()
        +decode_first_stage()
        +get_learned_conditioning()
        +sample()
    }
    
    class DiffusionWrapper {
        +forward()
    }
    
    class Sampler {
        +sample()
    }
    
    class DDIMSampler {
        +sample()
        +p_sample_ddim()
    }
    
    class PLMSSampler {
        +sample()
    }
    
    LightningModule <|-- DDPM
    DDPM <|-- LatentDiffusion
    LatentDiffusion ..> DiffusionWrapper: uses
    LatentDiffusion ..> Sampler: uses
    Sampler <|-- DDIMSampler
    Sampler <|-- PLMSSampler
```

Sources: [ldm/models/diffusion/ddpm.py:44-424](), [ldm/models/diffusion/ddpm.py:1395-1421]()

### Key Classes

1. **DDPM** (`ldm/models/diffusion/ddpm.py`): Base class implementing the Denoising Diffusion Probabilistic Model. It extends PyTorch Lightning's `LightningModule` and provides:
   - Noise scheduling management via `register_schedule()`
   - Forward and reverse diffusion processes
   - Loss computation for training

2. **LatentDiffusion** (`ldm/models/diffusion/ddpm.py`): The main class implementing Stable Diffusion, extending DDPM to work in latent space:
   - Encoding/decoding between pixel and latent space
   - Conditioning mechanisms (text, image, etc.)
   - Sampling interfaces

3. **DiffusionWrapper** (`ldm/models/diffusion/ddpm.py`): Wraps the UNet model and handles conditional inputs according to the conditioning key (concat, cross-attention, etc.).

4. **Samplers**: Various sampling algorithms are implemented as separate classes (DDIM, PLMS, DPM-Solver), each with specialized sampling strategies.

Sources: [ldm/models/diffusion/ddpm.py:424-1393]()

## Development Workflow

### Setting Up Development Environment

To set up a development environment:

1. Clone the repository:
```bash
git clone https://github.com/CompVis/stable-diffusion.git
cd stable-diffusion
```

2. Create and activate the conda environment:
```bash
conda env create -f environment.yaml
conda activate ldm
```

3. Install the package in development mode:
```bash
pip install -e .
```

Sources: [README.md:22-38]()

### Modifying the Model

When extending or modifying the model, focus on these common extension points:

1. **New Conditioning Methods**: Extend `LatentDiffusion` and modify the `get_learned_conditioning()` method.

2. **Custom Samplers**: Create a new sampler class implementing the sampling interface, following the pattern in existing samplers like `DDIMSampler`.

3. **UNet Architecture Changes**: Modify the UNet architecture in the `ldm/modules/diffusionmodules` directory.

4. **Custom Training Objectives**: Override the `p_losses()` method in `LatentDiffusion` or `DDPM`.

## Training Pipeline

Stable Diffusion uses PyTorch Lightning for its training pipeline, making it relatively easy to customize the training process.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        Config["Configuration Loading"] --> ModelInit["Model Initialization"]
        ModelInit --> DataInit["Data Module Setup"]
        DataInit --> Train["Training Loop"]
        Train --> Checkpoint["Checkpointing"]
        
        Callbacks["Callbacks"] --> |"Logging,\nVisualization"| Train
        Train --> Validation["Validation"]
        Validation --> |"Feedback"| Train
    end
    
    subgraph "Config System"
        YAMLConfig["YAML Config Files"] --> CLIOverrides["CLI Parameter Overrides"]
        CLIOverrides --> MergedConfig["Final Configuration"]
        MergedConfig --> Config
    end
```

Sources: [main.py:418-459](), [main.py:513-569]()

### Configuration System

Stable Diffusion uses a hierarchical configuration system based on OmegaConf, allowing for flexible model configuration:

1. **Base Configs**: YAML files in the `configs/` directory define base model configurations.
2. **Command-line Overrides**: Parameters can be overridden via command line arguments.
3. **Configuration Merging**: Multiple configuration files can be merged in order.

Example structure of a configuration:

```yaml
model:
  base_learning_rate: 1.0e-4
  target: ldm.models.diffusion.ddpm.LatentDiffusion
  params:
    linear_start: 0.0015
    linear_end: 0.0195
    ...
```

Sources: [main.py:513-517](), [main.py:425-458]()

### Training a Model

To train or fine-tune a model:

1. Prepare your configuration file specifying model architecture, dataset, and training parameters.
2. Run the training script:

```bash
python main.py --base configs/your-config.yaml -t --gpus 0,1
```

The training script supports various options including:
- `--base`: Path to the base configuration file(s)
- `-t`/`--train`: Enable training mode
- `--gpus`: Specify GPUs to use
- `--scale_lr`: Scale learning rate based on batch size and GPUs

Sources: [main.py:717-724](), [main.py:36-122]()

### Checkpointing and Logging

The training pipeline includes:

1. **Checkpointing**: Automatic saving of model checkpoints based on a monitored metric.
2. **Logging**: Support for TensorBoard and WandB logging.
3. **Image Visualization**: Periodic generation of sample images during training.

Checkpoints are saved in the `logs/{run_name}/checkpoints/` directory.

Sources: [main.py:569-613](), [main.py:289-392]()

## Extending the Model

### Adding a New Sampler

To implement a new sampling method:

1. Create a new sampler class that implements the required interface (`sample()` method).
2. Integrate it with `LatentDiffusion` by calling it from the appropriate methods.

Example skeleton for a custom sampler:

```python
class CustomSampler:
    def __init__(self, model):
        self.model = model
        
    def sample(self, S, batch_size, shape, conditioning, **kwargs):
        # Implementation of your sampling algorithm
        return samples, intermediates
```

### Implementing Custom Conditioning

To add a new conditioning method:

1. Modify the `get_learned_conditioning()` method in `LatentDiffusion`.
2. Update the `forward()` method in `DiffusionWrapper` to handle the new conditioning type.
3. Update the UNet model if necessary to process the new conditioning information.

Sources: [ldm/models/diffusion/ddpm.py:551-562](), [ldm/models/diffusion/ddpm.py:1402-1420]()

## Safety Features

Stable Diffusion implements two key safety features that developers should be aware of:

1. **Safety Checker**: A classifier that filters outputs that may contain NSFW content.
2. **Invisible Watermarking**: A system that embeds an invisible watermark in generated images.

These features are integrated in the sampling scripts (`txt2img.py` and `img2img.py`).

```mermaid
flowchart LR
    subgraph "Safety Pipeline"
        GeneratedImg["Generated Image"] --> SafetyChecker["Safety Checker"]
        SafetyChecker --> |"Safe"| Watermarker["Watermarker"]
        SafetyChecker --> |"Unsafe"| FilteredImg["Filtered Image"]
        Watermarker --> FinalOutput["Final Output"]
    end
```

Sources: [README.md:86-91]()

### Working with Safety Features

When developing new extensions or modifications:

1. Maintain the safety checker integration for responsible AI deployment.
2. Use the safety checker during inference by passing the generated images through it.
3. Consider watermarking generated content to maintain traceability.

The safety checker can be disabled for specific research purposes, but it's recommended to keep it enabled for any public-facing applications.

## Debugging and Troubleshooting

When debugging the model:

1. Enable debug mode with the `--debug` flag which activates post-mortem debugging.
2. Use logging at different verbosity levels to track the model's behavior.
3. Check compatibility between model checkpoints and your code version.

Sources: [main.py:85-93](), [main.py:726-731]()

## Contribution Guidelines

When contributing to Stable Diffusion:

1. Follow the existing code style and architecture patterns.
2. Add tests for new functionality.
3. Document your changes thoroughly.
4. Ensure backward compatibility with existing model checkpoints when possible.

By following these guidelines, you can effectively extend and modify the Stable Diffusion model for your specific needs while maintaining compatibility with the core codebase.

---

