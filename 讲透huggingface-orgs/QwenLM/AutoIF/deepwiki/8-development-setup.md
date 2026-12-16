<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/AutoIF · page 8 Development Setup · fetched 2026-11-18 -->

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive guide for setting up the AutoIF development environment, understanding the project's dependencies, and navigating the codebase structure. This covers the technical requirements, Python environment setup, and project organization needed to run the AutoIF instruction-following enhancement pipeline.

For information about the specific pipeline scripts and their execution order, see [System Architecture](#2). For details about training configurations and model integration, see [Training Integration](#6).

## System Requirements

The AutoIF system requires a Python environment with GPU support for efficient model training and inference. The project is designed to work with CUDA-enabled systems for optimal performance.

### Core Framework Dependencies

The system builds on several key machine learning frameworks that form the foundation of the AutoIF pipeline:

| Component | Version | Purpose |
|-----------|---------|---------|
| `torch` | 2.1.2+cu121 | Core PyTorch framework with CUDA 12.1 support |
| `transformers` | 4.41.2 | HuggingFace model implementations and utilities |
| `accelerate` | 0.31.0 | Distributed training and mixed precision |
| `datasets` | 2.18.0 | Data loading and processing |
| `peft` | 0.11.1 | Parameter-Efficient Fine-Tuning (LoRA, etc.) |
| `trl` | 0.8.6 | Transformer Reinforcement Learning for DPO |

### Specialized ML Libraries

Additional libraries provide specific functionality for the AutoIF pipeline:

```mermaid
graph TB
    subgraph "Model Training"
        A["deepspeed==0.13.0"]
        B["flash-attn==2.5.8"] 
        C["bitsandbytes==0.43.1"]
        D["xformers==0.0.23.post1"]
    end
    
    subgraph "Text Generation"
        E["outlines==0.0.34"]
        F["tiktoken==0.6.0"]
        G["sentencepiece==0.2.0"]
    end
    
    subgraph "External APIs"
        H["openai==1.33.0"]
    end
    
    subgraph "Data Processing"
        I["jsonlines==4.0.0"]
        J["nltk==3.8.1"]
        K["evaluate==0.4.2"]
    end
    
    subgraph "Interface"
        L["gradio==4.36.1"]
        M["fastapi==0.111.0"]
        N["fire==0.6.0"]
    end
```

**Dependency Analysis by AutoIF Pipeline Stage**

Sources: [requirements.txt:1-165]()

### GPU and Compute Requirements

The system requires CUDA-compatible hardware for efficient operation:

- **CUDA Version**: 12.1 (based on torch version)
- **GPU Memory**: Recommended 24GB+ for training larger models
- **Flash Attention**: Enabled via `flash-attn==2.5.8` for memory efficiency
- **Quantization**: Support for 4-bit/8-bit via `bitsandbytes==0.43.1`

## Development Environment Setup

### Environment Isolation

The project uses standard Python virtual environment practices as indicated by the gitignore configuration:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Virtual Environment"]
    B --> C["Activate Environment"]
    C --> D["Install Dependencies"]
    D --> E["Verify GPU Access"]
    E --> F["Test Core Imports"]
    F --> G["Development Ready"]
    
    subgraph "Environment Options"
        H["venv/"]
        I[".venv"]
        J["conda env"]
        K["poetry env"]
    end
    
    B --> H
    B --> I
    B --> J
    B --> K
```

**Environment Setup Flow**

The [.gitignore:123-131]() configuration shows support for multiple environment managers including `venv`, `conda`, and `poetry`.

### Installation Process

1. **Repository Setup**:
   ```bash
   git clone https://github.com/QwenLM/AutoIF
   cd AutoIF
   ```

2. **Environment Creation**:
   ```bash
   python -m venv autoif_env
   source autoif_env/bin/activate  # Linux/Mac
   # or autoif_env\Scripts\activate  # Windows
   ```

3. **Dependency Installation**:
   ```bash
   pip install -r requirements.txt
   ```

4. **GPU Verification**:
   ```python
   import torch
   print(f"CUDA available: {torch.cuda.is_available()}")
   print(f"CUDA version: {torch.version.cuda}")
   ```

Sources: [requirements.txt:1-165](), [.gitignore:123-131]()

## Project Structure Analysis

### Ignored Files and Artifacts

The project follows standard Python development practices for managing artifacts and temporary files:

```mermaid
graph TB
    subgraph "Python Artifacts"
        A["__pycache__/"]
        B["*.py[cod]"]
        C["*.egg-info/"]
        D[".coverage"]
    end
    
    subgraph "Environment Files"
        E[".env"]
        F["venv/"]
        G[".venv"]
        H["ENV/"]
    end
    
    subgraph "Build Artifacts"
        I["build/"]
        J["dist/"]
        K["*.egg"]
        L[".pdm-build/"]
    end
    
    subgraph "IDE and Tools"
        M[".mypy_cache/"]
        N[".pytest_cache/"]
        O[".spyderproject"]
        P["#.idea/"]
    end
    
    subgraph "Documentation"
        Q["docs/_build/"]
        R["/site"]
    end
```

**Development Artifacts Organization**

### Core Project Components

Based on the system architecture, the project contains these primary component types:

| Component Type | Purpose | Examples |
|----------------|---------|----------|
| Pipeline Scripts | Sequential data processing | `1_RFT.py`, `2_verification_funcs_cases_generation.py` |
| Data Files | Input and intermediate data | `seed_instruction.txt`, `*.jsonl` files |
| Configuration | Training and model configs | LLaMA-Factory compatible configs |
| Output Data | Generated training datasets | `IF_sft_data.json`, `dpo_pairs.jsonl` |

### Development Workflow Integration

The gitignore configuration supports multiple development workflows:

- **Package Management**: Supports pip ([.gitignore:95]()), poetry ([.gitignore:98-102]()), and pdm ([.gitignore:104-112]())
- **Testing**: Excludes pytest cache ([.gitignore:51]()) and coverage reports ([.gitignore:40-52]())
- **Documentation**: Ignores Sphinx ([.gitignore:71-72]()) and mkdocs ([.gitignore:140-141]()) build artifacts
- **IDEs**: Compatible with PyCharm ([.gitignore:157-162]()), Spyder ([.gitignore:133-135]()), and others

Sources: [.gitignore:1-163]()

## License and Legal Information

### Apache License 2.0

The AutoIF project is distributed under the Apache License 2.0, which provides:

**Key License Terms**:
- **Commercial Use**: Permitted for commercial applications
- **Distribution**: Can redistribute with proper attribution
- **Modification**: Can modify source code with notice requirements
- **Patent Grant**: Includes patent license grant
- **Liability**: No warranty, limited liability

**Attribution Requirements**:
- Retain copyright notices ([LICENSE:100-103]())
- Include copy of license ([LICENSE:94-95]())
- State changes to modified files ([LICENSE:97-98]())
- Include NOTICE file contents if present ([LICENSE:106-121]())

**Patent Protection**:
The license includes explicit patent grants ([LICENSE:74-87]()) with termination clauses for patent litigation ([LICENSE:81-87]()).

### Development Compliance

When contributing to or extending AutoIF:

1. **File Headers**: Add appropriate copyright notices to new files
2. **Modifications**: Document changes in modified files as required by [LICENSE:97-98]()
3. **Dependencies**: Ensure new dependencies are compatible with Apache 2.0
4. **Attribution**: Maintain existing attribution notices

Sources: [LICENSE:1-202]()

## Quick Start Verification

After environment setup, verify the installation with these key imports that correspond to the main pipeline components:

```python
# Core ML frameworks
import torch
import transformers
from datasets import Dataset

# AutoIF-specific dependencies  
import fire  # CLI interface
import jsonlines  # Data processing
import openai  # External API calls
import outlines  # Structured generation

# Training frameworks
import deepspeed
from peft import LoraConfig
from trl import DPOTrainer

print("AutoIF development environment ready!")
```

This verification ensures all critical dependencies for running the instruction augmentation, query processing, and DPO construction pipelines are properly installed.

Sources: [requirements.txt:40](), [requirements.txt:62](), [requirements.txt:86](), [requirements.txt:89](), [requirements.txt:25](), [requirements.txt:92](), [requirements.txt:148]()

---

