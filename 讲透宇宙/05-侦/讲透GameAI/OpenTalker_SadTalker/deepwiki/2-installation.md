<!-- source: DeepWiki mcp.deepwiki.com · repo OpenTalker/SadTalker · page 2 Installation · fetched 2026-11-12 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- req.txt
- requirements.txt
- requirements3d.txt
- scripts/download_models.sh
- scripts/test.sh

</details>



This page provides a comprehensive guide for installing SadTalker, including setting up the necessary environment, installing dependencies, and downloading required pre-trained models. For information on how to use SadTalker after installation, see [Usage](#3).

## System Requirements

Before installing SadTalker, ensure your system meets the following requirements:

- **Operating System**: Linux, Windows, or macOS
- **Python**: Version 3.8+
- **CUDA**: Version 10.2+ (for GPU acceleration)
- **GPU**: NVIDIA GPU with at least 4GB VRAM (8GB+ recommended for 512px resolution)
- **Storage**: At least 5GB of free disk space for pre-trained models

```mermaid
graph TD
    subgraph "Installation Requirements"
        OS["Operating Systems:
        - Linux
        - Windows
        - macOS"]
        PY["Python 3.8+"]
        CUDA["CUDA 10.2+"]
        GPU["NVIDIA GPU
        4GB+ VRAM"]
        STORAGE["5GB+ Storage"]
    end
    
    USER["User"] --> OS & PY & CUDA & GPU & STORAGE
```

Sources: [requirements.txt]()

## Installation Process

The complete installation process involves four main steps:

```mermaid
flowchart LR
    subgraph "Installation Process"
        direction TB
        CLONE["1. Clone Repository"]
        ENV["2. Setup Environment"]
        DEP["3. Install Dependencies"]
        MODELS["4. Download Models"]
    end
    
    CLONE --> ENV --> DEP --> MODELS --> READY["Ready to Use"]
```

### 1. Clone the Repository

First, clone the SadTalker repository from GitHub:

```bash
git clone https://github.com/OpenTalker/SadTalker.git
cd SadTalker
```

### 2. Environment Setup

You can set up a Python environment using either conda or venv:

#### Using Conda (Recommended)

```bash
conda create -n sadtalker python=3.8
conda activate sadtalker
```

#### Using venv

```bash
python -m venv sadtalker_env
# On Linux/Mac
source sadtalker_env/bin/activate
# On Windows
sadtalker_env\Scripts\activate
```

### 3. Install Dependencies

SadTalker requires several Python packages as dependencies. Install them using pip:

```bash
pip install -r requirements.txt
```

For 3D visualization features, install the additional dependencies:

```bash
pip install -r requirements3d.txt
```

#### Key Dependencies

SadTalker relies on several important packages:

| Category | Key Dependencies |
|----------|------------------|
| Computer Vision | face_alignment, kornia, scikit-image |
| Audio Processing | librosa, pydub, resampy |
| Video Processing | imageio, imageio-ffmpeg, av |
| Machine Learning | numpy, scipy, safetensors |
| Face Enhancement | basicsr, facexlib, gfpgan |
| Web Interface | gradio |

Sources: [requirements.txt](), [requirements3d.txt]()

### 4. Download Pre-trained Models

SadTalker requires several pre-trained models to operate. You can download them using the provided script:

```bash
bash scripts/download_models.sh
```

```mermaid
graph TD
    subgraph "Model Download Process"
        script["download_models.sh"]
        dir["Creates ./checkpoints directory"]
        
        subgraph "Core Models"
            mapping1["mapping_00109-model.pth.tar"]
            mapping2["mapping_00229-model.pth.tar"]
            st256["SadTalker_V0.0.2_256.safetensors"]
            st512["SadTalker_V0.0.2_512.safetensors"]
        end
        
        subgraph "Face Enhancement Models"
            dir2["Creates ./gfpgan/weights directory"]
            align["alignment_WFLW_4HG.pth"]
            detect["detection_Resnet50_Final.pth"]
            gfpgan["GFPGANv1.4.pth"]
            parse["parsing_parsenet.pth"]
        end
    end
    
    script --> dir
    script --> dir2
    dir --> mapping1 & mapping2 & st256 & st512
    dir2 --> align & detect & gfpgan & parse
```

Sources: [scripts/download_models.sh:1-32]()

#### Manual Model Download

If the automatic script fails, you can manually download the models from these URLs:

**Core Models** (place in `./checkpoints/`):
- [mapping_00109-model.pth.tar](https://github.com/OpenTalker/SadTalker/releases/download/v0.0.2-rc/mapping_00109-model.pth.tar)
- [mapping_00229-model.pth.tar](https://github.com/OpenTalker/SadTalker/releases/download/v0.0.2-rc/mapping_00229-model.pth.tar)
- [SadTalker_V0.0.2_256.safetensors](https://github.com/OpenTalker/SadTalker/releases/download/v0.0.2-rc/SadTalker_V0.0.2_256.safetensors)
- [SadTalker_V0.0.2_512.safetensors](https://github.com/OpenTalker/SadTalker/releases/download/v0.0.2-rc/SadTalker_V0.0.2_512.safetensors)

**Enhancement Models** (place in `./gfpgan/weights/`):
- [alignment_WFLW_4HG.pth](https://github.com/xinntao/facexlib/releases/download/v0.1.0/alignment_WFLW_4HG.pth)
- [detection_Resnet50_Final.pth](https://github.com/xinntao/facexlib/releases/download/v0.1.0/detection_Resnet50_Final.pth)
- [GFPGANv1.4.pth](https://github.com/TencentARC/GFPGAN/releases/download/v1.3.0/GFPGANv1.4.pth)
- [parsing_parsenet.pth](https://github.com/xinntao/facexlib/releases/download/v0.2.2/parsing_parsenet.pth)

Sources: [scripts/download_models.sh:16-31]()

## Installation Configuration and Dependencies

The following diagram shows the relationship between SadTalker's components and how they are installed:

```mermaid
graph TD
    subgraph "SadTalker Installation Structure"
        repo["GitHub Repository"]
        
        subgraph "Dependencies"
            direction LR
            reqTxt["requirements.txt"]
            req3dTxt["requirements3d.txt"]
            
            subgraph "Core Dependencies"
                face["face_alignment"]
                lib["librosa"]
                img["imageio"]
                sci["scipy, numpy"]
                kor["kornia"]
                gfp["gfpgan"]
            end
            
            subgraph "3D Dependencies"
                trim["trimesh"]
            end
        end
        
        subgraph "Pre-trained Models"
            direction LR
            downloadSh["download_models.sh"]
            
            subgraph "Model Files"
                map["Mapping Networks"]
                st["SadTalker Models"]
                enhance["Enhancement Models"]
            end
        end
    end
    
    repo --> reqTxt & req3dTxt & downloadSh
    reqTxt --> face & lib & img & sci & kor & gfp
    req3dTxt --> face & lib & img & sci & kor & gfp & trim
    downloadSh --> map & st & enhance
```

Sources: [requirements.txt](), [requirements3d.txt](), [scripts/download_models.sh]()

## Verifying the Installation

After completing the installation steps, you can verify that SadTalker is working correctly by running one of the test commands:

```bash
python inference.py --preprocess full --size 256 --enhancer gfpgan
```

This command will process a default example with:
- Full preprocessing mode
- 256px resolution
- GFPGAN face enhancement

If the command runs without errors and generates a video, your installation is successful.

Sources: [scripts/test.sh:17-21]()

## Docker Installation (Alternative)

For users who prefer Docker, a Dockerfile is provided in the repository. To build and run SadTalker in a Docker container:

```bash
# Build the Docker image
docker build -t sadtalker .

# Run the container
docker run --gpus all -it -v /path/to/your/data:/app/data sadtalker
```

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| `face_alignment` installation fails | Install cmake first: `pip install cmake` then retry |
| CUDA errors | Ensure compatible versions of PyTorch and CUDA |
| Memory errors | Try reducing batch size or video resolution |
| Model download failures | Download models manually using links provided |
| Missing Python packages | Check for conflicts in your environment and install missing packages individually |
| Unable to import `safetensors` | Install with `pip install safetensors` |

### Specific Version Requirements

If you're experiencing conflicts, try using these specific versions of key packages that are known to work well:

```bash
pip install numpy==1.23.4
pip install face_alignment==1.3.5
pip install kornia==0.6.8
pip install scipy==1.10.1
```

Sources: [requirements.txt:1-10](), [req.txt:1-22]()

## Next Steps

Once you have successfully installed SadTalker, you can proceed to:

1. [Using the command-line interface](#3.1)
2. [Running the Web UI](#3.2)
3. [Using the Stable Diffusion extension](#3.3)
4. [Experimenting with the Colab demo](#3.4)

For detailed usage instructions, see the [Usage](#3) page.

---

