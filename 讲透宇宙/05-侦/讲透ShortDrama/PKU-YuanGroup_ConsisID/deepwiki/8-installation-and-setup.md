<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/ConsisID · page 8 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- data_preprocess/util/download_weights_data.py
- eval/util/download_weights_eval.py
- requirements.txt
- util/download_weights.py

</details>



This page provides comprehensive instructions for installing and configuring the ConsisID system, which is designed for identity-preserving text-to-video generation. You'll learn how to set up the necessary environment, install dependencies, and download model weights to get the system running. For information about using the system after installation, see [Inference](#5).

## System Requirements

Before beginning the installation process, ensure your system meets these requirements:

```mermaid
graph TD
    subgraph "Hardware Requirements"
        A["NVIDIA GPU with CUDA support"] 
        B["GPU Memory (≥16GB recommended)"]
        C["Disk Space (≥100GB recommended)"]
        D["RAM (≥16GB recommended)"]
    end
    
    subgraph "Software Requirements"
        E["Python 3.8+"]
        F["CUDA 11.7+ and cuDNN"]
        G["Git LFS (for large files)"]
    end
```

Sources: [requirements.txt:1-37]()

## Installation Process

### 1. Clone the Repository

```bash
git clone https://github.com/PKU-YuanGroup/ConsisID.git
cd ConsisID
```

### 2. Set Up Python Environment

It's recommended to use a virtual environment:

```bash
# Using conda
conda create -n consisid python=3.10
conda activate consisid

# Or using venv
python -m venv consisid_env
source consisid_env/bin/activate  # On Windows: consisid_env\Scripts\activate
```

### 3. Install Dependencies

Install all required packages:

```bash
pip install -r requirements.txt
```

The key dependencies are organized as follows:

```mermaid
graph TD
    subgraph "ConsisID Dependencies"
        A["Core ML Libraries"] --> A1["torch==2.5.1"]
        A --> A2["transformers==4.46.3"]
        A --> A3["diffusers (from git)"]
        A --> A4["xformers==0.0.28.post3"]
        
        B["Face Processing"] --> B1["insightface==0.7.3"]
        B --> B2["facexlib==0.3.0"]
        B --> B3["pyfacer==0.0.4"]
        
        C["Video Tools"] --> C1["decord==0.6.0"]
        C --> C2["moviepy==2.1.1"]
        C --> C3["opencv-python==4.10.0.84"]
        
        D["Optimization"] --> D1["deepspeed==0.15.2"]
        D --> D2["accelerate==1.1.1"]
        D --> D3["peft==0.12.0"]
        
        E["UI & Visualization"] --> E1["gradio==5.6.0"]
        E --> E2["tensorboard==2.17.1"]
        E --> E3["wandb"]
    end
```

Sources: [requirements.txt:1-37]()

## Model Weights

ConsisID requires several pre-trained model weights for different components.

### 1. Main Model Weights

Download the primary model weights:

```bash
python util/download_weights.py
```

This script downloads weights from the Hugging Face repository `BestWishYsh/ConsisID-preview` to the `ckpts` directory.

Sources: [util/download_weights.py:1-9]()

### 2. Data Preprocessing Weights

If you plan to preprocess your own data for training or fine-tuning, download additional weights:

```bash
python data_preprocess/util/download_weights_data.py
```

This script downloads the following models:
- YOLO models for face and head detection
- SAM2.1 segmentation model
- Qwen2-VL-7B-Instruct captioning model
- YOLO pose models

Sources: [data_preprocess/util/download_weights_data.py:1-46]()

### 3. Evaluation Weights

For evaluating generated videos:

```bash
python eval/util/download_weights_eval.py
```

This downloads CLIP models needed for evaluation metrics.

Sources: [eval/util/download_weights_eval.py:1-13]()

## Directory Structure

After downloading model weights, your directory structure should look like this:

```
ConsisID/
├── ckpts/                          # Main model weights directory
│   ├── data_process/               # Data preprocessing models
│   │   ├── step1_yolov8_face.pt    # Face detection model
│   │   ├── step1_yolov8_head.pt    # Head detection model 
│   │   ├── sam2.1_hiera_large.pt   # Segmentation model
│   │   ├── Qwen2-VL-7B-Instruct/   # Captioning model
│   │   ├── yolo11l.pt              # YOLO detection model
│   │   ├── yolo11l-pose.pt         # YOLO pose model
│   │   └── clip-vit-base-patch32/  # CLIP model for evaluation
│   └── ...                         # Other model checkpoints
└── ...                             # Source code and other files
```

Sources: [.gitignore:1-177](), [data_preprocess/util/download_weights_data.py:27-46](), [eval/util/download_weights_eval.py:5-12]()

```mermaid
graph TD
    subgraph "ConsisID Weight Downloader System"
        A["util/download_weights.py"] --> |"Downloads to"| B["../ckpts"]
        C["data_preprocess/util/download_weights_data.py"] --> |"Downloads to"| D["../ckpts/data_process/"]
        E["eval/util/download_weights_eval.py"] --> |"Downloads to"| F["../ckpts/data_process/clip-vit-base-patch32"]
        
        D --> G["step1_yolov8_face.pt"]
        D --> H["step1_yolov8_head.pt"]
        D --> I["sam2.1_hiera_large.pt"]
        D --> J["Qwen2-VL-7B-Instruct/"]
        D --> K["yolo11l.pt"]
        D --> L["yolo11l-pose.pt"]
    end
```

Sources: [util/download_weights.py:1-9](), [data_preprocess/util/download_weights_data.py:1-46](), [eval/util/download_weights_eval.py:1-13]()

## Verification

To verify your installation:

```bash
# Run the web interface
python app.py
```

If the Gradio interface launches successfully, your installation is complete.

## Troubleshooting

### Common Issues

1. **CUDA Compatibility**
   - Ensure your NVIDIA drivers are compatible with PyTorch 2.5.1
   - Run `nvcc --version` and `python -c "import torch; print(torch.cuda.is_available())"` to verify

2. **Memory Errors**
   - If you encounter out-of-memory errors, try reducing batch sizes or using model offloading options

3. **Download Failures**
   - Check your internet connection
   - Try downloading weights manually from the Hugging Face repositories

4. **Missing Libraries Error**
   - Some dependencies may require additional system libraries
   - On Linux: `apt-get install ffmpeg libsm6 libxext6`

## Next Steps

After installation:
- For generating videos, see [Inference](#5)
- For preparing training data, see [Data Preprocessing](#3)
- For training or fine-tuning, see [Training System](#4)

Sources: [util/download_weights.py:1-9](), [data_preprocess/util/download_weights_data.py:1-46](), [eval/util/download_weights_eval.py:1-13](), [requirements.txt:1-37]()

---

