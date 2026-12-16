<!-- source: DeepWiki mcp.deepwiki.com · repo bmaltais/kohya_ss · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [.release](.release)
- [README.md](README.md)
- [config example.toml](config example.toml)
- [docs/LoRA/options.md](docs/LoRA/options.md)
- [kohya_gui/class_advanced_training.py](kohya_gui/class_advanced_training.py)
- [kohya_gui/class_basic_training.py](kohya_gui/class_basic_training.py)
- [kohya_gui/class_configuration_file.py](kohya_gui/class_configuration_file.py)
- [kohya_gui/class_flux1.py](kohya_gui/class_flux1.py)
- [kohya_gui/class_source_model.py](kohya_gui/class_source_model.py)
- [kohya_gui/common_gui.py](kohya_gui/common_gui.py)
- [kohya_gui/dreambooth_gui.py](kohya_gui/dreambooth_gui.py)
- [kohya_gui/finetune_gui.py](kohya_gui/finetune_gui.py)
- [kohya_gui/lora_gui.py](kohya_gui/lora_gui.py)
- [kohya_gui/textual_inversion_gui.py](kohya_gui/textual_inversion_gui.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [uv.lock](uv.lock)

</details>



This page provides technical definitions for domain-specific terms, architectural patterns, and jargon used within the `kohya_ss` codebase. It serves as a reference for engineers onboarding to the repository.

## Core Concepts & Architectures

### LoRA (Low-Rank Adaptation)
A training technique that freezes the weights of the base model and injects trainable rank decomposition matrices into each layer of the Transformer architecture. In `kohya_ss`, LoRA is the primary training method supported across multiple tabs [kohya_gui/lora_gui.py:12-54]().

### LyCORIS
**L**o**y**er-**C**onstrained **O**ptimized **R**ank-**I**ncremental **S**liding. A library of algorithms (including LoHa and LoKr) that extend the LoRA concept to more complex weight manipulations.
*   **LoHa (Hadamard Product LoRA):** Uses Hadamard products for weight updates, potentially offering higher capacity than standard LoRA.
*   **LoKr (Kronecker Product LoRA):** Uses Kronecker products to approximate weight updates, significantly reducing parameter count [kohya_gui/lora_gui.py:92-99]().

### DreamBooth
A fine-tuning method used to teach a model a specific subject or style using a small set of images (3-5). It often utilizes "Prior Preservation" by training on regularization images to prevent language drift [kohya_gui/dreambooth_gui.py:127-131]().

### Textual Inversion (TI)
A method to find a specific pseudo-word (embedding) in the model's token space that represents a new concept. Unlike LoRA, it does not modify the U-Net or Text Encoder weights, only the embedding table [kohya_gui/textual_inversion_gui.py:140-145]().

### LLLite (ControlNet-LLLite)
A lightweight implementation of ControlNet designed for SDXL, allowing for spatial conditioning (like Canny edges or Depth maps) with significantly fewer parameters than a full ControlNet [README.md:14-19]().

---

## Technical Infrastructure

### FIELD_REGISTRY
A pattern used in the GUI modules (e.g., `lora_gui.py`, `dreambooth_gui.py`) to track the mapping between Gradio component instances and their internal parameter names. This registry is essential for the "Save/Load Configuration" logic and for bridging the GUI state to the CLI arguments [kohya_gui/lora_gui.py:74-78]().

### TOML/JSON Config Duality
*   **JSON:** Used by the GUI to save the state of all UI components (sliders, checkboxes, paths) for easy reloading in the browser [kohya_gui/lora_gui.py:2-6]().
*   **TOML:** The format required by the underlying `sd-scripts` backend. The GUI translates UI states into a TOML file which is then passed to the training script via the `--dataset_config` or `--config_file` arguments [kohya_gui/common_gui.py:31-34]().

### Headless Mode
A execution state (triggered by `--headless`) where the GUI process skips native OS dialogs (like `easygui` or `tkinter` file pickers) that would otherwise hang the process in SSH or remote environments [kohya_gui/common_gui.py:122-143]().

### Logic Flow: GUI to CLI Execution
The following diagram illustrates how user input in the Gradio interface is transformed into a background process.

**Data Flow: Configuration to Execution**
```mermaid
graph TD
    subgraph "Gradio UI (Natural Language Space)"
        A["User Input (Batch Size, LR, etc.)"] --> B["FIELD_REGISTRY"]
    end

    subgraph "Backend Logic (Code Entity Space)"
        B --> C["SaveConfigFile (common_gui.py)"]
        C --> D["TOML Configuration File"]
        D --> E["CommandExecutor (class_command_executor.py)"]
    end

    subgraph "Execution"
        E --> F["accelerate launch (subprocess)"]
        F --> G["sd-scripts/train_network.py"]
    end
```
Sources: [kohya_gui/lora_gui.py:74-85](), [kohya_gui/common_gui.py:235-241](), [kohya_gui/class_command_executor.py:41-44]()

---

## Training Parameters

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Bucket** | A grouping of training images by aspect ratio to allow training on non-square images without cropping. | [kohya_gui/class_basic_training.py:78-80]() |
| **Cache Latents** | Pre-calculating the VAE latent representations of images and storing them (in RAM or disk) to speed up training. | [kohya_gui/class_basic_training.py:146-153]() |
| **Noise Offset** | Adds a mean offset to the noise during training, allowing the model to generate very dark or very light images. | [kohya_gui/class_advanced_training.py:56-71]() |
| **Min-SNR Gamma** | A loss weighting strategy that improves training stability by scaling loss based on the Signal-to-Noise Ratio. | [kohya_gui/class_advanced_training.py:205-205]() |
| **v-parameterization** | A specific model distillation/sampling formulation used in SD 2.1 768px and some SDXL models. | [kohya_gui/common_gui.py:44-48]() |
| **Block Swapping** | A memory optimization for Flux.1 training that swaps model blocks between CPU and GPU to fit large models on smaller VRAM. | [kohya_gui/dreambooth_gui.py:253-255]() |

---

## Environment & Dependencies

### accelerate
A library by Hugging Face that abstracts the complexities of multi-GPU, TPU, and mixed-precision training. The GUI uses `AccelerateLaunch` to build the execution command [kohya_gui/class_accelerate_launch.py:33-36]().

### uv
A high-performance Python package installer and resolver used in the project's setup scripts as a faster alternative to `pip` [README.md:77-81]().

### bitsandbytes
A library providing 8-bit optimizers (like `AdamW8bit`) and quantization functions, critical for training large models on consumer hardware [pyproject.toml:11-11]().

### xformers
A library providing optimized attention mechanisms (Memory Efficient Attention) that significantly reduce VRAM usage during training [pyproject.toml:56-56]().

### Safetensors
A secure and fast file format for storing tensors (model weights), replacing the legacy and potentially unsafe Python `pickle` format [pyproject.toml:39-39]().

### System Architecture: Component Interaction
This diagram maps the high-level functional blocks to the specific classes and files that implement them.

**System Component Map**
```mermaid
graph LR
    subgraph "GUI Layer"
        GUI["kohya_gui.py"]
        LORA["lora_gui.py"]
        DB["dreambooth_gui.py"]
    end

    subgraph "Parameter Classes"
        BT["class_basic_training.py"]
        AT["class_advanced_training.py"]
        SM["class_source_model.py"]
    end

    subgraph "Execution Layer"
        AL["class_accelerate_launch.py"]
        CE["class_command_executor.py"]
    end

    GUI --> LORA
    GUI --> DB
    LORA --> BT
    LORA --> AT
    LORA --> SM
    BT --> AL
    AT --> AL
    AL --> CE
```
Sources: [kohya_gui/lora_gui.py:36-40](), [kohya_gui/dreambooth_gui.py:33-40](), [kohya_gui/common_gui.py:68-101]()