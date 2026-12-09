<!-- source: DeepWiki mcp.deepwiki.com · repo prateeky2806/ties-merging · page 9 Development Setup · fetched 2026-11-28 -->

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE.txt](LICENSE.txt)
- [environment.yml](environment.yml)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive guidance for setting up a development environment for the TIES-Merging repository. It covers environment configuration, dependency management, project structure understanding, and verification procedures for contributors to the codebase.

For information about system architecture and component interactions, see [System Architecture](#4). For details about configuration files and parameters, see [Configuration Reference](#6).

## Environment Configuration

The TIES-Merging project uses a hybrid dependency management approach with both Conda and pip packages to support the complex machine learning and natural language processing requirements.

### Primary Environment Setup

The repository provides a comprehensive Conda environment specification that establishes the foundation for development work.

#### Environment Setup Flow

```mermaid
graph TD
    A["Clone Repository"] --> B["Install Conda/Miniconda"]
    B --> C["Create Environment from environment.yml"]
    C --> D["Activate geocl Environment"]
    D --> E["Verify Core Dependencies"]
    E --> F["Install Additional pip Requirements"]
    F --> G["Validate Installation"]
    G --> H["Development Ready"]
    
    C --> I["Python 3.7.13 Base"]
    C --> J["Jupyter Lab Setup"]
    C --> K["Core System Libraries"]
    
    F --> L["transformers==4.24.0"]
    F --> M["torch==1.12.1+cu113"]
    F --> N["datasets==2.8.0"]
```

Sources: [environment.yml:1-294](), [requirements.txt:1-14]()

The environment uses the name `geocl` and establishes Python 3.7.13 as the base interpreter. The setup process involves creating the Conda environment first, then supplementing with additional pip packages for specialized ML functionality.

### Core Dependency Categories

The development environment organizes dependencies into several functional categories that directly support the system components.

#### Dependency-to-System Component Mapping

```mermaid
graph LR
    subgraph "ML_Framework"
        torch["torch==1.12.1+cu113"]
        pytorch_lightning["pytorch-lightning==1.8.6"]
        transformers["transformers==4.24.0"]
    end
    
    subgraph "Data_Processing"
        datasets["datasets==2.8.0"]
        sentencepiece["sentencepiece==0.1.97"]
        promptsource["promptsource==0.2.3"]
    end
    
    subgraph "Training_System"
        deepspeed["deepspeed==0.5.10"]
        accelerate["accelerate==0.13.1"]
        wandb["wandb"]
    end
    
    subgraph "Evaluation_Framework"
        evaluate["evaluate"]
        scikit_learn["scikit-learn"]
        rouge_score["rouge-score==0.1.2"]
    end
    
    subgraph "Development_Tools"
        jupyter["jupyter"]
        ipdb["ipdb"]
        black["black"]
    end
    
    torch --> training_py["src/training.py"]
    transformers --> model_config["src/model/ModelConfig.py"]
    datasets --> data_readers["src/data/"]
    deepspeed --> training_py
    evaluate --> evaluator["src/eval/Evaluator.py"]
    jupyter --> ties_minimal["src/ties_minimal.ipynb"]
```

Sources: [environment.yml:129-294](), [requirements.txt:1-14]()

### Critical Dependencies

| Component | Version | Purpose | System Integration |
|-----------|---------|---------|-------------------|
| `transformers` | 4.24.0 | Model architecture support | Core model loading in `ModelConfig` |
| `torch` | 1.12.1+cu113 | GPU acceleration | Training and inference pipelines |
| `datasets` | 2.8.0 | Dataset management | Data pipeline in `src/data/` |
| `deepspeed` | 0.5.10 | Distributed training | Training optimization |
| `wandb` | latest | Experiment tracking | Training monitoring |
| `promptsource` | 0.2.3 | Prompt templates | Evaluation framework |

Sources: [environment.yml:154](), [environment.yml:273](), [requirements.txt:3-4]()

## Project Architecture for Development

Understanding the codebase structure is essential for effective development contribution. The repository follows a modular design with clear separation of concerns.

### Development-Oriented Code Structure

```mermaid
graph TD
    subgraph "Entry_Points"
        training_py["src/training.py<br/>Main Training Script"]
        inference_py["src/inference.py<br/>Evaluation Runner"]
        ties_merging_py["src/ties_merging.py<br/>Merging Algorithms"]
    end
    
    subgraph "Core_Systems"
        model_dir["src/model/<br/>ModelConfig.py<br/>Checkpointer.py"]
        data_dir["src/data/<br/>Batcher.py<br/>PytorchDataset.py"]
        eval_dir["src/eval/<br/>Evaluator.py<br/>Scorer.py"]
    end
    
    subgraph "Configuration"
        configs["configs/<br/>*.json files"]
        env_yml["environment.yml"]
        req_txt["requirements.txt"]
    end
    
    subgraph "Development_Resources"
        jupyter_demo["src/ties_minimal.ipynb"]
        gitignore[".gitignore"]
        license["LICENSE.txt"]
    end
    
    training_py --> model_dir
    training_py --> data_dir
    inference_py --> eval_dir
    ties_merging_py --> model_dir
    
    configs --> training_py
    configs --> inference_py
    env_yml --> "Development Environment"
    req_txt --> "Additional Dependencies"
```

Sources: [environment.yml:1](), [requirements.txt:1](), [LICENSE.txt:1]()

## Development Workflow Setup

The development environment supports multiple workflows depending on the contribution focus.

### Environment Activation Commands

```bash
# Create environment from specification
conda env create -f environment.yml

# Activate the development environment  
conda activate geocl

# Install additional pip requirements
pip install -r requirements.txt
```

### Jupyter Development Support

The environment includes comprehensive Jupyter support for interactive development and experimentation.

| Package | Purpose | Development Use |
|---------|---------|-----------------|
| `jupyter` | Core notebook functionality | Interactive development |
| `jupyterlab` | Advanced notebook interface | Full-featured development |
| `ipykernel` | Python kernel support | Code execution |
| `ipywidgets` | Interactive widgets | UI components |

Sources: [environment.yml:39-47]()

### Code Quality Tools

The development environment includes tools for maintaining code quality and consistency.

| Tool | Configuration | Purpose |
|------|---------------|---------|
| `black` | Code formatter | Consistent style |
| `flake8` | Linting | Error detection |
| `ipdb` | Debugger | Interactive debugging |

Sources: [environment.yml:143](), [requirements.txt:1](), [environment.yml:159]()

## GPU and Distributed Training Setup

The environment specifically configures CUDA support for GPU acceleration and distributed training capabilities.

### CUDA Configuration

The PyTorch installation includes CUDA 11.3 support, enabling GPU acceleration for training and inference operations.

```mermaid
graph LR
    cuda_torch["torch==1.12.1+cu113"] --> gpu_training["GPU Training Support"]
    cuda_vision["torchvision==0.13.1+cu113"] --> image_processing["Image Processing"]
    cuda_audio["torchaudio==0.12.1+cu113"] --> audio_processing["Audio Processing"]
    
    deepspeed["deepspeed==0.5.10"] --> distributed["Distributed Training"]
    accelerate["accelerate==0.13.1"] --> optimization["Training Optimization"]
    
    gpu_training --> training_py["src/training.py"]
    distributed --> training_py
    optimization --> training_py
```

Sources: [environment.yml:273-276](), [environment.yml:154](), [environment.yml:131]()

## Installation Verification

After environment setup, verify the installation by checking key components and their integration with the codebase.

### Verification Steps

| Component | Verification Command | Expected Result |
|-----------|---------------------|-----------------|
| Python Version | `python --version` | Python 3.7.13 |
| PyTorch CUDA | `python -c "import torch; print(torch.cuda.is_available())"` | True (if GPU available) |
| Transformers | `python -c "import transformers; print(transformers.__version__)"` | 4.24.0 |
| Datasets | `python -c "import datasets; print(datasets.__version__)"` | 2.8.0 |

### Integration Testing

Test the environment against actual system components to ensure proper setup.

```bash
# Verify data pipeline components
python -c "from src.data.Batcher import Batcher; print('Data pipeline OK')"

# Verify model configuration
python -c "from src.model.ModelConfig import ModelConfig; print('Model config OK')"  

# Verify evaluation framework
python -c "from src.eval.Evaluator import Evaluator; print('Evaluation OK')"
```

Sources: [environment.yml:99](), [environment.yml:273](), [environment.yml:279](), [environment.yml:152]()

## Development Environment Considerations

### Version Compatibility Notes

The environment specification contains some version considerations that developers should be aware of:

- **Python 3.7**: Required for compatibility with the specific transformer and torch versions
- **CUDA 11.3**: Matches the PyTorch build for GPU acceleration
- **Transformers 4.24.0**: Specific version required for model compatibility

### License and Contribution Guidelines

The repository uses BSD 3-Clause License, allowing modification and redistribution with proper attribution. Contributors should review the license terms before contributing.

Sources: [LICENSE.txt:1-14](), [environment.yml:99](), [environment.yml:273](), [environment.yml:279]()

### Environment Name Convention

The environment uses the name `geocl`, which appears to be inherited from a related project. Developers can rename this environment if needed for their local development setup.

Sources: [environment.yml:1]()