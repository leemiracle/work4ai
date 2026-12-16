<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maxim · page 2 Installation and Setup · fetched 2026-11-24 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for installing and setting up the MAXIM (Multi-Axis MLP for Image Processing) system. It covers environment preparation, package installation, checkpoint downloading, and verification steps to ensure proper functionality. For information about using MAXIM after installation, see [Using MAXIM](#4).

## 1. System Requirements

Before installing MAXIM, ensure your system meets the following requirements:

```mermaid
graph TD
    subgraph "System Requirements"
        Python["Python 3.7+"]
        PIP["pip package manager"]
        ML["ML Frameworks"]
    end
    
    ML --> TF["TensorFlow 2.0+"]
    ML --> JAX["JAX 0.1.55+"]
    ML --> JAXLIB["JAXLIB 0.1.37+"]
    
    subgraph "Optional Requirements"
        GPU["CUDA-compatible GPU"]
        CUDA["CUDA Toolkit"]
        CUDNN["cuDNN"]
    end
    
    GPU --- CUDA
    CUDA --- CUDNN
    
    GPU -.- |"Recommended for\nfaster inference"| Performance["Performance"]
```

**Hardware Requirements:**
- CPU: Any 64-bit processor
- RAM: 8GB minimum (16GB+ recommended)
- GPU: Optional but recommended for faster inference
- Storage: At least 1GB for the codebase and additional space for model checkpoints (~100MB per checkpoint)

**Software Requirements:**
- Python 3.7 or higher
- pip package manager

Sources: [requirements.txt:1-12](), [README.md:66-78]()

## 2. Basic Installation

Follow these steps to install MAXIM:

### 2.1. Clone the Repository

First, clone the MAXIM repository from GitHub:

```bash
git clone https://github.com/google-research/maxim.git
cd maxim
```

### 2.2. Install Dependencies

Install all required dependencies using pip:

```bash
pip install -r requirements.txt
```

This command installs the following key packages:
- absl-py (≥0.12.0)
- chex (≥0.0.7)
- clu (≥0.0.3)
- einops (≥0.3.0)
- flax (≥0.3.3)
- ml-collections (==0.1.0)
- numpy (≥1.19.5)
- pandas (≥1.1.0)
- tensorflow (≥2.0.0-beta1)
- jax (≥0.1.55)
- jaxlib (≥0.1.37)

### 2.3. Install MAXIM Package

Install the MAXIM package:

```bash
pip install .
```

This makes the `maxim` package available in your Python environment.

Sources: [README.md:66-78](), [setup.py:17-43]()

## 3. Installation Architecture

The following diagram illustrates how the MAXIM components are organized within the Python package structure:

```mermaid
graph TD
    subgraph "Python Package Structure"
        maxim_pkg["maxim package"] --> maxim_mod["maxim module"]
        maxim_pkg --> models_mod["maxim.models module"]
    end
    
    subgraph "Code Organization"
        maxim_mod --> predict["predict.py: Prediction API"]
        maxim_mod --> run_eval["run_eval.py: Evaluation/CLI"]
        
        models_mod --> model_impl["maxim.py: Model Implementation"]
        models_mod --> init["__init__.py: Model Exports"]
    end
    
    subgraph "Installation Process"
        setup["setup.py"] --> |"installs"| maxim_pkg
        requirements["requirements.txt"] --> |"defines"| deps["Dependencies"]
        deps --> |"required by"| setup
    end
```

Sources: [setup.py:27-43]()

## 4. Downloading Pre-trained Models

MAXIM provides pre-trained model checkpoints for various image processing tasks. Use the following instructions to download and use them:

### 4.1. Available Checkpoints

The following diagram shows the available model variants and their respective tasks:

```mermaid
graph LR
    subgraph "Model Variants"
        MAXIM2S["MAXIM-2S: 14.1M params, 216G FLOPs"]
        MAXIM3S["MAXIM-3S: 22.2M params, 339G FLOPs"]
    end
    
    subgraph "Image Processing Tasks"
        subgraph "MAXIM-3S Tasks"
            Denoising["Denoising (SIDD, DND)"]
            Deblurring["Deblurring (GoPro, HIDE, REDS, RealBlur)"]
        end
        
        subgraph "MAXIM-2S Tasks"
            Deraining["Deraining (Rain13k, Raindrop)"]
            Dehazing["Dehazing (RESIDE-Indoor, RESIDE-Outdoor)"]
            Enhancement["Enhancement (LOL, FiveK)"]
        end
    end
    
    MAXIM3S --> Denoising
    MAXIM3S --> Deblurring
    MAXIM2S --> Deraining
    MAXIM2S --> Dehazing
    MAXIM2S --> Enhancement
```

### 4.2. Checkpoint Download

Checkpoints can be downloaded from Google Cloud Storage. Here's a table of available checkpoints:

| Task | Dataset | Model | Checkpoint URL |
|------|---------|-------|---------------|
| Denoising | SIDD | MAXIM-3S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Denoising/SIDD/) |
| Deblurring | GoPro | MAXIM-3S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deblurring/GoPro) |
| Deblurring | REDS | MAXIM-3S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deblurring/REDS) |
| Deblurring | RealBlur-R | MAXIM-3S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deblurring/RealBlur_R) |
| Deblurring | RealBlur-J | MAXIM-3S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deblurring/RealBlur_J) |
| Deraining | Rain13k | MAXIM-2S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deraining/Rain13k) |
| Deraining | Raindrop | MAXIM-2S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deraining/Raindrop) |
| Dehazing | SOTS-Indoor | MAXIM-2S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Dehazing/SOTS-Indoor) |
| Dehazing | SOTS-Outdoor | MAXIM-2S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Dehazing/SOTS-Outdoor) |
| Enhancement | LOL | MAXIM-2S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Enhancement/LOL) |
| Enhancement | FiveK | MAXIM-2S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Enhancement/FiveK) |

After downloading, organize the checkpoints in a directory structure that matches the task and dataset names for easier access.

Sources: [README.md:80-99]()

## 5. Verifying Installation

To verify that your installation was successful, run one of the provided example commands using a downloaded checkpoint:

```bash
python3 maxim/run_eval.py --task Denoising --ckpt_path ${SIDD_CKPT_PATH} \
  --input_dir maxim/images/Denoising --output_dir maxim/images/Results --has_target=False
```

Replace `${SIDD_CKPT_PATH}` with the path to your downloaded checkpoint.

If the command runs successfully and produces output images in the specified output directory, your installation is working correctly.

Sources: [README.md:103-171]()

## 6. Alternative Installation Methods

### 6.1. Interactive Demos

For quick testing without full installation, you can use:

```mermaid
graph TD
    subgraph "Demo Options"
        colab["Colab Notebook"]
        replicate["Replicate Web Demo"]
        huggingface["Hugging Face Spaces"]
    end
    
    colab --> |"Interactive Python\nEnvironment"| colabURL["github.com/google-research/maxim/blob/master/colab_inference_demo.ipynb"]
    
    replicate --> |"Web Interface"| replicateURL["replicate.com/google-research/maxim"]
    
    huggingface --> |"Task-specific\nDemos"| denoising["Denoising Space"]
    huggingface --> enhancement["Enhancement Space"]
    huggingface --> dehazing["Dehazing Space"]
    huggingface --> deraining["Deraining Space"]
    huggingface --> deblurring["Deblurring Space"]
```

- **Colab Notebook**: Run in browser without local installation
  ```
  https://colab.research.google.com/github/google-research/maxim/blob/master/colab_inference_demo.ipynb
  ```

- **Replicate Web Demo**: Upload and process images via web interface
  ```
  https://replicate.com/google-research/maxim
  ```

- **Hugging Face Spaces**: Task-specific demos
  - [Denoising](https://huggingface.co/spaces/sayakpaul/sidd-denoising-maxim)
  - [Low-light enhancement](https://huggingface.co/spaces/sayakpaul/lol-enhancement-maxim)
  - [Image retouching](https://huggingface.co/spaces/sayakpaul/fivek-retouching-maxim)
  - [Dehazing indoors](https://huggingface.co/spaces/sayakpaul/sots-indoor-dehazing-maxim)
  - [Dehazing outdoors](https://huggingface.co/spaces/sayakpaul/sots-outdoor-dehazing-maxim)
  - [Image deraining](https://huggingface.co/spaces/sayakpaul/rain13k-deraining-maxim)
  - [Image deblurring](https://huggingface.co/spaces/sayakpaul/gopro-deblurring-maxim)

### 6.2. TensorFlow Port

A TensorFlow port of MAXIM is available for users who prefer the TensorFlow ecosystem:

```bash
# Install the TensorFlow port
pip install git+https://github.com/sayakpaul/maxim-tf.git
```

The TensorFlow port provides the same functionality as the original JAX implementation but can be used within TensorFlow workflows.

Sources: [README.md:36-45](), [README.md:47-59]()

## 7. Troubleshooting

### 7.1. Common Installation Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| ImportError for JAX or TensorFlow | Version incompatibility | Install specific versions: `pip install jax==0.1.55 jaxlib==0.1.37` |
| CUDA-related errors | CUDA/cuDNN mismatch | Ensure compatible versions of CUDA and cuDNN are installed |
| ModuleNotFoundError | Package not installed | Check if all dependencies are installed: `pip install -r requirements.txt` |
| Memory errors during inference | Model too large for available RAM/VRAM | Use smaller MAXIM-2S model variant or reduce batch size |

### 7.2. Checkpoint Loading Issues

If you encounter issues loading checkpoints, verify:

1. The checkpoint path is correct
2. You're using the appropriate task parameter for the checkpoint
3. The checkpoint files are not corrupted (try re-downloading)

For additional help, refer to [Using MAXIM](#4) for detailed usage instructions.

Sources: [README.md:66-78](), [README.md:103-171]()

---

