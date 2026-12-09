<!-- source: DeepWiki mcp.deepwiki.com · repo eladrich/pixel2style2pixel · page 5 Appendix · fetched 2026-11-28 -->

# Appendix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [licenses/LICENSE_HuangYG123](licenses/LICENSE_HuangYG123)
- [licenses/LICENSE_S-aiueo32](licenses/LICENSE_S-aiueo32)
- [licenses/LICENSE_TreB1eN](licenses/LICENSE_TreB1eN)
- [licenses/LICENSE_lessw2020](licenses/LICENSE_lessw2020)
- [licenses/LICENSE_rosinality](licenses/LICENSE_rosinality)

</details>



This appendix provides essential reference information to support users of the Pixel2Style2Pixel (pSp) framework. It covers installation instructions, environment setup, and comprehensive licensing information for all components used in the codebase. For information about the core architecture of pSp, see [Core Architecture](#1.1). For details about specific applications, see [Applications](#1.2).

## 5.1 Installation and Setup

This section provides detailed instructions for setting up the pSp environment and installing all necessary dependencies.

### Prerequisites

The pSp framework requires the following system setup:

- Linux or macOS operating system
- NVIDIA GPU with CUDA CuDNN installed (CPU operation may be possible with modifications but is not officially supported)
- Python 2 or 3

### Installation Process

```mermaid
flowchart TD
    subgraph "Installation Workflow"
        Start["Start Installation"] --> Clone["Clone Repository"]
        Clone --> Environment["Set Up Anaconda Environment"]
        Environment --> Models["Download Pretrained Models"]
        Models --> End["Ready to Use"]
    end
    
    Clone --> |"git clone"| GitRepo["pixel2style2pixel repository"]
    Environment --> |"environment/psp_env.yaml"| Conda["Anaconda"]
    Models --> |"Download from Google Drive"| ModelTypes["Model Types"]
    
    subgraph "Pretrained Models"
        ModelTypes --> AppModels["Application Models"]
        ModelTypes --> AuxModels["Auxiliary Models"]
        
        AppModels --> Inversion["StyleGAN Inversion"]
        AppModels --> Front["Face Frontalization"]
        AppModels --> Sketch["Sketch to Image"]
        AppModels --> Seg["Segmentation to Image"]
        AppModels --> SR["Super Resolution"]
        AppModels --> Toon["Toonify"]
        
        AuxModels --> StyleGAN["FFHQ StyleGAN"]
        AuxModels --> IRSE["IR-SE50 Model"]
        AuxModels --> MoCo["MoCo ResNet-50"]
        AuxModels --> CurricularFace["CurricularFace Backbone"]
        AuxModels --> MTCNN["MTCNN"]
    end
```

**Step 1: Clone the repository**
```
git clone https://github.com/eladrich/pixel2style2pixel.git
cd pixel2style2pixel
```

**Step 2: Set up the Anaconda environment**
The repository provides an environment file with all dependencies at `environment/psp_env.yaml`. Create and activate the environment using:
```
conda env create -f environment/psp_env.yaml
conda activate psp_env
```

**Step 3: Download pretrained models**
The framework requires several pretrained models for different tasks. Download these from the links below and place them in the appropriate directories.

Sources: [README.md:107-137]()

### Pretrained Models

The pSp framework relies on several pretrained models for both applications and auxiliary purposes:

#### Application Models

| Model | Description | Path |
|-------|-------------|------|
| [StyleGAN Inversion](https://drive.google.com/file/d/1bMTNWkh5LArlaWSc_wa8VKyq2V42T2z0/view?usp=sharing) | pSp trained with the FFHQ dataset for StyleGAN inversion | `pretrained_models/psp_ffhq_encode.pt` |
| [Face Frontalization](https://drive.google.com/file/d/1_S4THAzXb-97DbpXmanjHtXRyKxqjARv/view?usp=sharing) | pSp trained with the FFHQ dataset for face frontalization | `pretrained_models/psp_ffhq_frontalize.pt` |
| [Sketch to Image](https://drive.google.com/file/d/1lB7wk7MwtdxL-LL4Z_T76DuCfk00aSXA/view?usp=sharing) | pSp trained with the CelebA-HQ dataset for image synthesis from sketches | `pretrained_models/psp_celebs_sketch_to_face.pt` |
| [Segmentation to Image](https://drive.google.com/file/d/1VpEKc6E6yG3xhYuZ0cq8D2_1CbT0Dstz/view?usp=sharing) | pSp trained with the CelebAMask-HQ dataset for image synthesis from segmentation maps | `pretrained_models/psp_celebs_seg_to_face.pt` |
| [Super Resolution](https://drive.google.com/file/d/1ZpmSXBpJ9pFEov6-jjQstAlfYbkebECu/view?usp=sharing) | pSp trained with the CelebA-HQ dataset for super resolution | `pretrained_models/psp_celebs_super_resolution.pt` |
| [Toonify](https://drive.google.com/file/d/1YKoiVuFaqdvzDP5CZaqa3k5phL-VDmyz/view) | pSp trained with the FFHQ dataset for toonification | `pretrained_models/psp_ffhq_toonify.pt` |

#### Auxiliary Models

| Model | Description | Path |
|-------|-------------|------|
| [FFHQ StyleGAN](https://drive.google.com/file/d/1EM87UquaoQmk17Q8d5kYIAHqu0dkYqdT/view?usp=sharing) | StyleGAN model pretrained on FFHQ (1024x1024 resolution) | `pretrained_models/stylegan2-ffhq-config-f.pt` |
| [IR-SE50 Model](https://drive.google.com/file/d/1KW7bjndL3QG3sxBbZxreGHigcCCpsDgn/view?usp=sharing) | Pretrained IR-SE50 model for ID loss during training | `pretrained_models/model_ir_se50.pth` |
| [MoCo ResNet-50](https://drive.google.com/file/d/18rLcNGdteX5LwT7sv_F7HWr12HpVEzVe/view?usp=sharing) | Pretrained ResNet-50 model for MoCo-based similarity loss | `pretrained_models/moco_v2_800ep_pretrain.pt` |
| [CurricularFace](https://drive.google.com/file/d/1f4IwVa2-Bn9vWLwB-bUwm53U_MlvinAj/view?usp=sharing) | Pretrained CurricularFace model for ID similarity metrics | `pretrained_models/CurricularFace_Backbone.pth` |
| [MTCNN](https://drive.google.com/file/d/1tJ7ih-wbCO6zc3JhI_1ZGjmwXKKaPlja/view?usp=sharing) | Weights for MTCNN model for face detection and alignment | `pretrained_models/mtcnn/*.npy` |

By default, all models should be placed in the `pretrained_models` directory. Path configurations can be modified in `configs/path_configs.py`.

Sources: [README.md:128-150]()

## 5.2 License Information

The Pixel2Style2Pixel framework incorporates several external components, each with its own licensing terms. This section provides detailed information about the licenses governing each component.

```mermaid
graph TD
    subgraph "License Structure"
        pSp["pixel2style2pixel"]
        
        subgraph "MIT Licensed Components"
            StyleGAN2["StyleGAN2 Implementation<br>(rosinality)"]
            FaceModels["MTCNN, IR-SE50, ArcFace<br>(TreB1eN)"]
            CurricularFace["CurricularFace<br>(HuangYG123)"]
        end
        
        subgraph "Other Licenses"
            LPIPS["LPIPS Implementation<br>(S-aiueo32)<br>BSD 2-Clause"]
            Ranger["Ranger Optimizer<br>(lessw2020)<br>Apache License 2.0"]
            CUDA["StyleGAN2 CUDA Operations<br>Nvidia Source Code License-NC"]
        end
        
        pSp --> StyleGAN2
        pSp --> FaceModels
        pSp --> CurricularFace
        pSp --> LPIPS
        pSp --> Ranger
        pSp --> CUDA
    end
```

### Component Licenses

The pSp codebase incorporates the following components with their respective licenses:

#### MIT License

1. **StyleGAN2 Implementation**
   - Copyright (c) 2019 Kim Seonghyeon
   - GitHub: https://github.com/rosinality/stylegan2-pytorch
   - License: MIT

2. **MTCNN, IR-SE50, and ArcFace Models and Implementations**
   - Copyright (c) 2018 TreB1eN
   - GitHub: https://github.com/TreB1eN/InsightFace_Pytorch
   - License: MIT

3. **CurricularFace Model and Implementation**
   - Copyright (c) 2020 HuangYG123
   - GitHub: https://github.com/HuangYG123/CurricularFace
   - License: MIT

#### BSD 2-Clause License

4. **LPIPS Implementation**
   - Copyright (c) 2020, Sou Uchida
   - GitHub: https://github.com/S-aiueo32/lpips-pytorch
   - License: BSD 2-Clause

#### Apache License 2.0

5. **Ranger Optimizer Implementation**
   - GitHub: https://github.com/lessw2020/Ranger-Deep-Learning-Optimizer
   - License: Apache License 2.0

#### Nvidia Source Code License-NC

6. **StyleGAN2 CUDA Operations**
   - The CUDA files under `models/stylegan2/op` directory are made available under the Nvidia Source Code License-NC
   - License: https://nvlabs.github.io/stylegan2/license.html

This summary provides an overview of the licensing terms for each component. Users should consult the original license files for complete details about rights and limitations.

Sources: [licenses/LICENSE_TreB1eN](), [licenses/LICENSE_S-aiueo32](), [licenses/LICENSE_HuangYG123](), [licenses/LICENSE_lessw2020](), [licenses/LICENSE_rosinality](), [README.md:452-480]()

## 5.3 Repository Structure

The pSp codebase is organized into several key directories, each serving specific functions within the framework:

```mermaid
graph TD
    Root["pixel2style2pixel"] --> Configs["configs/"]
    Root --> Criteria["criteria/"]
    Root --> Datasets["datasets/"]
    Root --> Environment["environment/"]
    Root --> Models["models/"]
    Root --> Notebook["notebook/"]
    Root --> Options["options/"]
    Root --> Scripts["scripts/"]
    Root --> Training["training/"]
    Root --> Utils["utils/"]
    
    Configs --> PathConfigs["path_configs.py<br>Define model/data paths"]
    Configs --> TransformConfigs["transforms_config.py<br>Define data transforms"]
    Configs --> DataConfigs["data_configs.py<br>Define dataset configurations"]
    
    Criteria --> LossFunctions["Loss functions<br>(LPIPS, ID, L2, etc.)"]
    
    Models --> Encoders["encoders/<br>pSp encoder implementations"]
    Models --> MTCNN["mtcnn/<br>Face detection"]
    Models --> StyleGAN2["stylegan2/<br>StyleGAN2 generator"]
    Models --> PSP["psp.py<br>Main model implementation"]
    
    Scripts --> Train["train.py<br>Main training script"]
    Scripts --> Inference["inference.py<br>Inference script"]
    Scripts --> StyleMixing["style_mixing.py<br>Style mixing script"]
    Scripts --> Metrics["Evaluation metrics scripts"]
```

### Directory Descriptions

| Directory | Description |
|-----------|-------------|
| `configs/` | Configuration files defining paths, transforms, and dataset settings |
| `criteria/` | Loss functions implementation for training |
| `datasets/` | Dataset objects and data augmentation implementations |
| `environment/` | Anaconda environment file for setup |
| `models/` | Core model implementations including encoders, StyleGAN2, and pSp |
| `notebook/` | Jupyter notebook for inference playground |
| `options/` | Command-line options for training and testing |
| `scripts/` | Running scripts for training, inference, and evaluation |
| `training/` | Training logic and optimizer implementations |
| `utils/` | Utility functions used throughout the codebase |

Sources: [README.md:432-450]()

## 5.4 Command-Line Reference

This section provides a reference for the command-line options used in the primary scripts of the pSp framework.

### Training Script Options

The main training script is located at `scripts/train.py`. Key options include:

| Option | Description | Default |
|--------|-------------|---------|
| `--dataset_type` | Type of dataset to use (e.g., ffhq_encode, ffhq_frontalize) | Required |
| `--exp_dir` | Path to save experiment outputs | Required |
| `--workers` | Number of data loading workers | 4 |
| `--batch_size` | Batch size for training | 4 |
| `--test_batch_size` | Batch size for testing | 2 |
| `--test_workers` | Number of test data loading workers | 2 |
| `--val_interval` | Validation interval | 1000 |
| `--save_interval` | Model checkpoint interval | 5000 |
| `--encoder_type` | Type of encoder to use | Required |
| `--start_from_latent_avg` | Start from latent average | False |
| `--lpips_lambda` | LPIPS loss weight | 0 |
| `--l2_lambda` | L2 loss weight | 0 |
| `--id_lambda` | ID loss weight | 0 |
| `--moco_lambda` | MoCo-based similarity loss weight | 0 |
| `--w_norm_lambda` | W-norm regularization loss weight | 0 |
| `--output_size` | Output image resolution | 1024 |

### Inference Script Options

The inference script is located at `scripts/inference.py`. Key options include:

| Option | Description | Default |
|--------|-------------|---------|
| `--exp_dir` | Path to experiment outputs | Required |
| `--checkpoint_path` | Path to model checkpoint | Required |
| `--data_path` | Path to test data | Required |
| `--test_batch_size` | Batch size for testing | 2 |
| `--test_workers` | Number of test data loading workers | 2 |
| `--couple_outputs` | Save input and output side-by-side | False |
| `--resize_outputs` | Resize outputs to 256x256 | False |
| `--latent_mask` | Latent mask for conditional generation | None |
| `--resize_factors` | Resize factor for super-resolution | None |

### Style Mixing Script Options

The style mixing script is located at `scripts/style_mixing.py`. Key options include:

| Option | Description | Default |
|--------|-------------|---------|
| `--exp_dir` | Path to experiment outputs | Required |
| `--checkpoint_path` | Path to model checkpoint | Required |
| `--data_path` | Path to test data | Required |
| `--test_batch_size` | Batch size for testing | 2 |
| `--test_workers` | Number of test data loading workers | 2 |
| `--n_images` | Number of images to test | None |
| `--n_outputs_to_generate` | Number of outputs to generate per image | 5 |
| `--latent_mask` | Latent mask for style mixing | None |
| `--mix_alpha` | Alpha value for style mixing | None |
| `--resize_outputs` | Resize outputs to 256x256 | False |

For a complete list of options and their descriptions, refer to `options/train_options.py` and `options/test_options.py`.

Sources: [README.md:187-401]()

---

