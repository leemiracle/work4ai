<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/PDF-Extract-Kit · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/get_started/installation.rst](docs/en/get_started/installation.rst)
- [docs/zh_cn/_build/doctrees/get_started/installation.doctree](docs/zh_cn/_build/doctrees/get_started/installation.doctree)
- [docs/zh_cn/_build/doctrees/get_started/pretrained_model.doctree](docs/zh_cn/_build/doctrees/get_started/pretrained_model.doctree)
- [docs/zh_cn/_build/doctrees/get_started/quickstart.doctree](docs/zh_cn/_build/doctrees/get_started/quickstart.doctree)
- [docs/zh_cn/_build/html/_sources/get_started/installation.rst](docs/zh_cn/_build/html/_sources/get_started/installation.rst)
- [docs/zh_cn/_build/html/_sources/get_started/quickstart.rst](docs/zh_cn/_build/html/_sources/get_started/quickstart.rst)
- [docs/zh_cn/_build/html/get_started/installation.html](docs/zh_cn/_build/html/get_started/installation.html)
- [docs/zh_cn/_build/html/get_started/quickstart.html](docs/zh_cn/_build/html/get_started/quickstart.html)
- [docs/zh_cn/_build/html/index.html](docs/zh_cn/_build/html/index.html)
- [docs/zh_cn/get_started/installation.rst](docs/zh_cn/get_started/installation.rst)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for installing PDF-Extract-Kit and setting up your environment with all necessary dependencies and model weights. For information about the overall system architecture, see [System Architecture](#3).

## 1. System Requirements

Before installing PDF-Extract-Kit, ensure your system meets the following requirements:

| Requirement | Description |
|-------------|-------------|
| Python | Version 3.10 |
| GPU (Optional) | NVIDIA GPU with CUDA support for optimal performance |
| CPU-only | Possible but with reduced performance |
| RAM | Minimum 8GB, 16GB recommended for large PDFs |
| Disk Space | At least 10GB for code, dependencies, and models |

Sources: [requirements.txt](), [requirements-cpu.txt]()

## 2. Installation Process

### 2.1 Installation Overview

Below is the high-level installation flow for PDF-Extract-Kit:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Set Up Environment"]
    B --> C["Install Dependencies"]
    C --> D["Download Model Weights"]
    D --> E["Verification"]
    
    subgraph "Environment Setup"
        B1["Create Conda Environment"]
        B2["Activate Environment"]
    end
    
    subgraph "Install Dependencies"
        C1["GPU Version"]
        C2["CPU Version"]
    end
    
    B --> B1
    B1 --> B2
    
    C --> C1
    C --> C2
```

Sources: [README_zh-CN.md:97-107]()

### 2.2 Environment Setup

PDF-Extract-Kit recommends using a dedicated conda environment with Python 3.10:

```bash
conda create -n pdf-extract-kit-1.0 python=3.10
conda activate pdf-extract-kit-1.0
```

Sources: [README_zh-CN.md:99-101](), [docs/zh_cn/get_started/installation.rst:14-18]()

### 2.3 Installing Dependencies

PDF-Extract-Kit provides two dependency sets depending on your hardware configuration:

#### For GPU Environment (Recommended)

```bash
pip install -r requirements.txt
```

#### For CPU-only Environment

```bash
pip install -r requirements-cpu.txt
```

Sources: [README_zh-CN.md:102-105](), [docs/zh_cn/get_started/installation.rst:22-27]()

#### Special Installation Notes

If you encounter issues installing `doclayout-yolo`, use the following command:

```bash
pip install doclayout-yolo==0.0.2 --extra-index-url=https://pypi.org/simple
```

Sources: [README_zh-CN.md:106-107]()

### 2.4 Dependency Structure

PDF-Extract-Kit's dependencies are organized according to different processing tasks:

```mermaid
flowchart TD
    PDF["PDF-Extract-Kit"] --> Core["Core Dependencies"]
    PDF --> Model["Model-Specific Dependencies"]
    
    subgraph "Core Dependencies"
        Dep1["omegaconf"]
        Dep2["matplotlib"]
        Dep3["PyMuPDF"]
    end
    
    subgraph "Model-Specific Dependencies"
        Task1["Layout Detection"]
        Task2["Formula Detection"]
        Task3["Formula Recognition"]
        Task4["OCR"]
        Task5["Table Recognition"]
    end
    
    Task1 --> LD1["ultralytics>=8.2.85"]
    Task1 --> LD2["doclayout-yolo==0.0.2"]
    
    Task2 --> FD1["ultralytics>=8.2.85"]
    
    Task3 --> FR1["unimernet==0.2.1"]
    
    Task4 --> OCR1["paddlepaddle-gpu/paddlepaddle"]
    Task4 --> OCR2["paddleocr==2.7.3"]
    
    Task5 --> TR1["struct-eqtable"]
```

Sources: [requirements.txt:1-10](), [requirements-cpu.txt:1-9](), [docs/zh_cn/get_started/installation.rst:30-37]()

## 3. Downloading Model Weights

PDF-Extract-Kit requires pre-trained model weights for various tasks. These weights are hosted on both HuggingFace and ModelScope platforms.

### 3.1 Using `snapshot_download` (Recommended)

#### From HuggingFace

```python
from huggingface_hub import snapshot_download

# Download all model weights
snapshot_download(repo_id='opendatalab/pdf-extract-kit-1.0', local_dir='./', max_workers=20)

# Or download only specific model weights (e.g., formula detection)
snapshot_download(repo_id='opendatalab/pdf-extract-kit-1.0', local_dir='./', 
                  allow_patterns='models/MFD/YOLO/*')
```

To improve download speed, you can set:

```bash
export HF_HUB_ENABLE_HF_TRANSFER=1
```

Sources: [docs/zh_cn/_build/doctrees/get_started/pretrained_model.doctree:11-14]()

#### From ModelScope

```python
from modelscope import snapshot_download

# Download all model weights
snapshot_download(model_id='opendatalab/pdf-extract-kit-1.0', cache_dir='./')

# Or download only specific model weights
snapshot_download(model_id='opendatalab/pdf-extract-kit-1.0', cache_dir='./', 
                  allow_patterns='models/MFD/YOLO/*')
```

Sources: [docs/zh_cn/_build/doctrees/get_started/pretrained_model.doctree:34-36]()

### 3.2 Using Git LFS

```bash
git lfs install
# From HuggingFace
git lfs clone https://huggingface.co/opendatalab/pdf-extract-kit-1.0
# From ModelScope
git clone https://www.modelscope.cn/opendatalab/pdf-extract-kit-1.0.git
```

Sources: [docs/zh_cn/_build/doctrees/get_started/pretrained_model.doctree:59-62]()

## 4. Model Weight Organization

After downloading, the model weights will be organized in the following structure:

```mermaid
flowchart TD
    Models["models/"] --> Layout["LayoutDetection/"]
    Models --> MFD["MFD/"]
    Models --> Formula["FormulaRecognition/"]
    Models --> OCR["OCR/"]
    Models --> Table["TableRecognition/"]
    
    Layout --> DocYOLO["DocLayout-YOLO/"]
    Layout --> YOLOv10["YOLOv10/"]
    Layout --> LayoutLMv3["LayoutLMv3/"]
    
    MFD --> YOLO["YOLO/"]
    
    Formula --> UniMERNet["UniMERNet/"]
    
    OCR --> PaddleOCR["PaddleOCR/"]
    
    Table --> TableMaster["PaddleOCR+TableMaster/"]
    Table --> StructEqTable["StructEqTable/"]
```

This organization mirrors the modular task structure of PDF-Extract-Kit, with separate models for each processing task.

Sources: [README_zh-CN.md:42-49]()

## 5. Verification and Basic Usage

After installation and model weight download, verify your setup by running example scripts.

### 5.1 Layout Detection Example

```bash
python scripts/layout_detection.py --config=configs/layout_detection.yaml
```

Results will be saved to the `outputs/layout_detection` directory.

Sources: [README_zh-CN.md:117-120](), [docs/zh_cn/_build/doctrees/get_started/quickstart.doctree:15-20]()

### 5.2 Formula Detection Example

```bash
python scripts/formula_detection.py --config=configs/formula_detection.yaml
```

Results will be saved to the `outputs/formula_detection` directory.

Sources: [README_zh-CN.md:124-125](), [docs/zh_cn/_build/doctrees/get_started/quickstart.doctree:33-35]()

### 5.3 OCR Example

```bash
python scripts/ocr.py --config=configs/ocr.yaml
```

Results will be saved to the `outputs/ocr` directory.

Sources: [README_zh-CN.md:131-134]()

### 5.4 Formula Recognition Example

```bash
python scripts/formula_recognition.py --config=configs/formula_recognition.yaml
```

Results will be saved to the `outputs/formula_recognition` directory.

Sources: [README_zh-CN.md:139-142]()

### 5.5 Table Recognition Example

```bash
python scripts/table_parsing.py --config configs/table_parsing.yaml
```

Results will be saved to the `outputs/table_parsing` directory.

Sources: [README_zh-CN.md:148-150]()

## 6. Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| CUDA/GPU Issues | Ensure compatible CUDA drivers are installed |
| CPU-only Environment | Use `requirements-cpu.txt` |
| doclayout-yolo Installation | Use `pip install doclayout-yolo==0.0.2 --extra-index-url=https://pypi.org/simple` |
| Slow Model Downloads | Try Git LFS method or set `export HF_HUB_ENABLE_HF_TRANSFER=1` |
| Memory Issues | Close other applications or use a machine with more RAM |

For more detailed information on using each component, see:
- [Layout Detection](#4.1)
- [Formula Detection and Recognition](#4.2)
- [OCR](#4.3)
- [Table Recognition](#4.4)
- [PDF to Markdown Conversion](#5)

Sources: [README_zh-CN.md:104-107]()

---

