<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/omniglue · page 2 Installation Guide · fetched 2026-11-24 -->

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This guide provides step-by-step instructions for installing OmniGlue, a generalizable feature matching system with foundation model guidance. For a comprehensive overview of the system architecture and components, see [System Architecture](#1.1).

## Prerequisites

Before installing OmniGlue, ensure that your system meets the following requirements:

| Requirement | Minimum Version | Recommended Version |
|-------------|-----------------|---------------------|
| Python      | 3.8             | 3.9 or higher       |
| conda       | 4.9.0           | Latest              |
| Git         | 2.20.0          | Latest              |
| Disk Space  | 5 GB            | 10 GB               |

Sources: [requirements.txt](), [pyproject.toml:4-9]()

## Installation Components

### Component Architecture

```mermaid
graph TD
    User["User"] --> |"1. Clone"| Repo["OmniGlue Repository"]
    Repo --> |"2. pip install -e ."| Package["omniglue Package"]
    User --> |"3a. Download"| SP["SuperPoint Model"]
    User --> |"3b. Download"| DINO["DINOv2 Model"]
    User --> |"3c. Download"| OG["OmniGlue Matcher Model"]
    
    Package --> |"Requires"| Dependencies["Python Dependencies"]
    Dependencies --> TF["TensorFlow"]
    Dependencies --> PT["PyTorch"]
    Dependencies --> CV["OpenCV"]
    Dependencies --> MPL["Matplotlib"]
    Dependencies --> NP["NumPy"]
    Dependencies --> PIL["Pillow"]
    
    SP --> |"Stored in"| ModelsDir["./models/ Directory"]
    DINO --> |"Stored in"| ModelsDir
    OG --> |"Stored in"| ModelsDir
    
    Package --> |"Uses"| SP
    Package --> |"Uses"| DINO
    Package --> |"Uses"| OG
```

Sources: [README.md:57-68](), [requirements.txt:1-7]()

### Software Dependencies

```mermaid
graph TD
    OmniGlue["OmniGlue Class"] --> SP["SuperPoint"]
    OmniGlue --> DINO["DINOv2"]
    OmniGlue --> OGM["OmniGlue Matcher"]
    
    SP --> SPW["sp_v6 weights"]
    DINO --> DINOW["dinov2_vitb14_pretrain.pth"]
    OGM --> OGW["og_export weights"]
    
    OmniGlue --> FindMatches["FindMatches() method"]
    
    OmniGlue --> TF["TensorFlow"]
    OmniGlue --> PT["PyTorch"]
    OmniGlue --> CV["OpenCV"]
    OmniGlue --> NP["NumPy"]
```

Sources: [README.md:100-118]()

## Step 1: Environment Setup

OmniGlue recommends using a conda environment for installation. This isolates the package dependencies from your system Python environment.

```bash
conda create -n omniglue pip
conda activate omniglue
```

Sources: [README.md:62-64]()

## Step 2: Repository Installation

Clone the OmniGlue repository and install it in development mode:

```bash
git clone https://github.com/google-research/omniglue.git
cd omniglue
pip install -e .
```

This will install OmniGlue and its dependencies specified in the `requirements.txt` file:

| Dependency     | Purpose                       |
|----------------|-------------------------------|
| matplotlib     | Visualization of matches      |
| numpy          | Numerical operations          |
| opencv-python  | Image processing              |
| Pillow         | Image loading and manipulation|
| tensorflow     | Model inference               |
| torch          | Model inference               |
| gdown          | Download utilities            |

Sources: [README.md:65-67](), [requirements.txt:1-7]()

## Step 3: Model Weights Download

OmniGlue requires three model weights to function properly. Create a `models` directory and download the weights:

```bash
mkdir models
cd models
```

### 3.1 SuperPoint Model

SuperPoint is used for keypoint detection:

```bash
git clone https://github.com/rpautrat/SuperPoint.git
mv SuperPoint/pretrained_models/sp_v6.tgz . && rm -rf SuperPoint
tar zxvf sp_v6.tgz && rm sp_v6.tgz
```

### 3.2 DINOv2 Model

DINOv2 (ViT-B/14) is used for feature extraction:

```bash
wget https://dl.fbaipublicfiles.com/dinov2/dinov2_vitb14/dinov2_vitb14_pretrain.pth
```

### 3.3 OmniGlue Matcher Model

Download the OmniGlue matcher weights:

```bash
wget https://storage.googleapis.com/omniglue/og_export.zip
unzip og_export.zip && rm og_export.zip
```

Sources: [README.md:70-88](), [README.md:90-94]()

## File Structure After Installation

After successfully completing the installation, your directory structure should look like this:

```mermaid
graph TD
    Root["omniglue/"] --> SRC["src/"]
    Root --> ModelsDir["models/"]
    Root --> Demo["demo.py"]
    Root --> Res["res/"]
    Root --> OtherFiles["Other Repository Files"]
    
    ModelsDir --> SP["sp_v6/"]
    ModelsDir --> DINO["dinov2_vitb14_pretrain.pth"]
    ModelsDir --> OG["og_export/"]
    
    SP --> SPFiles["SuperPoint Model Files"]
    OG --> OGFiles["OmniGlue Model Files"]
    
    Res --> DemoImages["Demo Images (demo1.jpg, demo2.jpg)"]
```

Sources: [README.md:74-88]()

## Verification

You can verify your installation by running the demo script:

```bash
conda activate omniglue
python demo.py ./res/demo1.jpg ./res/demo2.jpg
```

The verification process works as follows:

```mermaid
sequenceDiagram
    participant User
    participant Demo as "demo.py"
    participant OG as "OmniGlue Class"
    participant Models as "Model Weights"
    
    User->>Demo: Run demo.py with image paths
    Demo->>OG: Initialize OmniGlue(og_export, sp_export, dino_export)
    OG->>Models: Load model weights
    Models-->>OG: Return loaded models
    Demo->>OG: Call FindMatches(image0, image1)
    OG-->>Demo: Return matches and confidences
    Demo->>User: Display matching visualization (demo_output.png)
```

This should produce an output image `demo_output.png` showing matched features between the two input images.

Sources: [README.md:120-133]()

## Troubleshooting

### Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| `ModuleNotFoundError` | Package not installed properly | Ensure you've activated the conda environment and run `pip install -e .` |
| Model loading failure | Missing model weights | Verify all model files are downloaded correctly to `./models/` |
| CUDA errors | Incompatible PyTorch/CUDA versions | Check CUDA compatibility with your installed PyTorch version |
| Memory errors | Insufficient GPU/system memory | Try processing smaller images or using CPU mode |

### Custom Model Paths

If you have installed the models in a different location than the default `./models/`, you need to specify the paths when initializing the `OmniGlue` class:

```python
og = omniglue.OmniGlue(
  og_export='path/to/og_export',
  sp_export='path/to/sp_v6',
  dino_export='path/to/dinov2_vitb14_pretrain.pth',
)
```

Sources: [README.md:107-111]()

## Alternative Downloads

If the automated download commands don't work, you can manually download the models from these links:

1. SuperPoint weights: From [github.com/rpautrat/SuperPoint](https://github.com/rpautrat/SuperPoint)
2. DINOv2 weights: https://dl.fbaipublicfiles.com/dinov2/dinov2_vitb14/dinov2_vitb14_pretrain.pth
3. OmniGlue weights: https://storage.googleapis.com/omniglue/og_export.zip

Sources: [README.md:90-94]()

## Next Steps

After successful installation, refer to the [API Reference](#3) to learn how to use OmniGlue in your applications, or check out the [Demo Walkthrough](#4) for a detailed explanation of the demo script.

Sources: [README.md:96-118]()

---

