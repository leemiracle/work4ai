<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/inksight · page 2 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment.yml](environment.yml)

</details>



This page covers the essential steps to set up and begin using InkSight, a system for converting offline handwritten text into digital ink. You'll learn how to install the required dependencies, set up your environment, download model weights, and run your first inference. For detailed information about the system architecture and components, see [System Architecture](#3).

## System Requirements

Before installing InkSight, ensure your system meets the following requirements:

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|-------------|
| Python    | 3.10                | 3.10        |
| RAM       | 8GB                 | 16GB+       |
| GPU       | Not required        | NVIDIA GPU with CUDA support |
| Disk Space| 2GB                 | 5GB+        |
| OS        | Linux, macOS, Windows | Linux     |

**Important Note:** InkSight requires TensorFlow and tensorflow-text between versions 2.15.0 and 2.17.0. Versions later than 2.17.0 may lead to unexpected behavior.

Sources: [README.md:65-66]()

## Installation Process

The recommended way to install InkSight is using Conda, which manages the environment and dependencies. The following diagram illustrates the installation process:

**Installation Workflow**
```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Conda Environment"]
    B --> C["Activate Environment"]
    C --> D["Download Model Weights"]
    D --> E["Run Example Notebook"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

### 1. Clone the Repository

First, clone the InkSight repository to your local machine:

```bash
git clone https://github.com/google-research/inksight.git
cd inksight
```

Sources: [README.md:92-93]()

### 2. Set Up the Conda Environment

InkSight provides an `environment.yml` file that contains all necessary dependencies. Create and activate the environment:

```bash
conda env create -f environment.yml
conda activate inksight
```

This will create a Conda environment named `inksight` with all required packages, including:
- TensorFlow 2.16.1
- tensorflow-text 2.16.1
- matplotlib
- numpy
- pytesseract
- and other dependencies

Sources: [README.md:95-97](), [environment.yml:1-201]()

**Dependency Structure**
```mermaid
flowchart LR
    inksight["inksight environment"] --> tf["tensorflow 2.16.1"]
    inksight --> tftext["tensorflow-text 2.16.1"]
    inksight --> py["python 3.10"]
    inksight --> ocr["pytesseract 0.3.13"]
    inksight --> vis["matplotlib 3.7.1"]
    inksight --> util["numpy, pandas, etc."]
    
    style inksight stroke-width:2px
```

## Model Weights

InkSight provides several model variants. For getting started, you'll likely want to use the Small-p model:

**Available Models:**
- Public version [Small-p model for CPU/GPU inference](https://huggingface.co/Derendering/InkSight-Small-p)
- Public version [Small-p model for TPU inference](https://storage.googleapis.com/derendering_model/small-p-tpu.zip)

Download the appropriate model weights for your hardware setup. For most users, the CPU/GPU inference model is recommended.

Sources: [README.md:70-72]()

## Basic Usage

After installation and downloading the model weights, you can begin using InkSight through the provided example notebook:

**System Components Interaction**
```mermaid
flowchart TD
    Input["Input Image"] --> Preproc["Preprocessing"]
    Preproc --> TextDet["Text Detection"]
    TextDet --> Model["InkSight Model"]
    Model --> DigitalInk["Digital Ink Output"]
    
    subgraph "Text Detection Options"
        docTR["docTR"]
        Tesseract["Tesseract OCR"]
        GCV["Google Cloud Vision API"]
    end
    
    TextDet --- docTR
    TextDet --- Tesseract
    TextDet --- GCV
    
    style Input stroke-width:2px
    style Model stroke-width:2px
    style DigitalInk stroke-width:2px
```

The example Colab notebook demonstrates both word-level and full-page handwriting conversion. It provides examples using free, open-source text detection options:
- docTR
- Tesseract OCR

You can run the notebook directly in Colab or locally after setting up your environment.

Sources: [README.md:76]()

### Running the Example Notebook

To run the example notebook locally:

```bash
jupyter notebook colab.ipynb
```

Or open it directly in Google Colab using the link provided in the repository README.

Sources: [README.md:37-39]()

## Using the Gradio Playground

InkSight also provides a Gradio-based interactive playground that offers a user-friendly interface for experimenting with the model:

**Gradio Playground Setup**
```mermaid
flowchart LR
    Clone["Clone HF Space"] --> Install["Install Requirements"]
    Install --> Run["Run app.py"]
    Run --> Interface["Interactive UI"]
    
    style Clone stroke-width:2px
    style Run stroke-width:2px
    style Interface stroke-width:2px
```

To set up and run the Gradio Playground locally:

1. Clone the Hugging Face space:
```bash
git clone https://huggingface.co/spaces/Derendering/Model-Output-Playground
```

2. Install the required dependencies:
```bash
cd Model-Output-Playground
pip install -r requirements.txt
```

3. Run the Gradio application:
```bash
python app.py
```

This will start a local web server where you can interact with the InkSight model through a user-friendly interface.

Sources: [README.md:102-119]()

## Troubleshooting

If you encounter issues during installation or while running the model, consider these common solutions:

| Issue | Solution |
|-------|----------|
| TensorFlow version conflicts | Ensure you're using TensorFlow and tensorflow-text between versions 2.15.0 and 2.17.0 |
| CUDA errors | Verify your NVIDIA drivers are compatible with the installed CUDA version |
| Memory errors | Try running inference on smaller images or reduce batch size if applicable |
| Model loading failures | Check that you've downloaded the correct model weights for your hardware |

If problems persist, consider opening an issue on the GitHub repository with details about your environment and the error message.

Sources: [README.md:65-66](), [README.md:98-99]()

## Next Steps

After successfully setting up InkSight, you may want to explore:

- [System Architecture](#3) for understanding how InkSight works internally
- [Model Variants](#3.1) to learn about different model options
- [Inference Modes](#3.2) to understand the different ways to use InkSight
- [Example Usage](#4) for more detailed usage examples
- [Dataset](#5) to explore the available datasets for testing

Sources: [README.md:51-53]()

---

