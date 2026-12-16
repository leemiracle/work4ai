<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM-6B · page 7 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)

</details>



This document provides guidance for developers who want to contribute to the ChatGLM-6B project, including development environment setup, contribution workflows, and understanding the codebase structure. For information about reporting bugs and requesting features, see [Reporting Issues and Feature Requests](#7.1). For community resources and support channels, see [Community Resources and Support](#5.2).

## Development Environment Setup

Setting up a development environment for ChatGLM-6B requires understanding both the core model dependencies and the various interface components that may need testing.

### Core Development Dependencies

The development environment mirrors the standard installation requirements but includes additional considerations for testing multiple interfaces and fine-tuning capabilities.

```mermaid
graph TB
    subgraph "Development Environment"
        PYTHON["Python 3.8+"]
        PYTORCH["PyTorch 2.0+"]
        TRANSFORMERS["transformers>=4.27.1"]
        ACCELERATE["accelerate"]
        QUANTIZATION["cpm_kernels, bitsandbytes"]
    end
    
    subgraph "Interface Dependencies"
        GRADIO["gradio>=3.38"]
        STREAMLIT["streamlit>=1.24.0"]
        FASTAPI["fastapi, uvicorn"]
        VISION_DEPS["PIL, torchvision"]
    end
    
    subgraph "Training Dependencies"
        DEEPSPEED["deepspeed>=0.9.0"]
        DATASETS["datasets"]
        ROUGE["rouge_chinese"]
        NLTK["nltk"]
    end
    
    subgraph "Development Tools"
        GIT["Git for version control"]
        CUDA["CUDA toolkit"]
        NVIDIA_DRIVER["NVIDIA drivers"]
    end
    
    PYTHON --> PYTORCH
    PYTORCH --> TRANSFORMERS
    TRANSFORMERS --> ACCELERATE
    ACCELERATE --> QUANTIZATION
    
    PYTHON --> GRADIO
    PYTHON --> STREAMLIT
    PYTHON --> FASTAPI
    PYTHON --> VISION_DEPS
    
    PYTORCH --> DEEPSPEED
    TRANSFORMERS --> DATASETS
    DATASETS --> ROUGE
    ROUGE --> NLTK
    
    CUDA --> PYTORCH
    NVIDIA_DRIVER --> CUDA
```

Sources: [requirements.txt](), [web_demo.py:1-10](), [api.py:1-15](), [ptuning/main.py:1-20]()

### Codebase Structure for Development

Understanding the project structure is essential for effective contribution. The codebase follows a modular design with clear separation between interfaces, training, and core functionality.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI_DEMO["cli_demo.py"]
        WEB_DEMO["web_demo.py"]
        WEB_DEMO2["web_demo2.py"]
        API_PY["api.py"]
        CLI_VISION["cli_demo_vision.py"]
        WEB_VISION["web_demo_vision.py"]
    end
    
    subgraph "Core Utilities"
        UTILS_PY["utils.py"]
        MODEL_LOADING["load_model_on_gpus()"]
        AUTO_CONFIGURE["auto_configure_device_map()"]
    end
    
    subgraph "Training System"
        PTUNING_DIR["ptuning/"]
        MAIN_PY["ptuning/main.py"]
        TRAINER_PY["ptuning/trainer.py"]
        ARGUMENTS_PY["ptuning/arguments.py"]
        TRAIN_SH["ptuning/train.sh"]
        DS_TRAIN_SH["ptuning/ds_train_finetune.sh"]
    end
    
    subgraph "Configuration"
        ISSUE_TEMPLATES[".github/ISSUE_TEMPLATE/"]
        BUG_REPORT["bug_report.yaml"]
        FEATURE_REQUEST["feature_request.yml"]
        REQUIREMENTS["requirements.txt"]
    end
    
    subgraph "Community Assets"
        PROJECT_MD["PROJECT.md"]
        IMPROVE_DIR["improve/"]
        RESOURCES_DIR["resources/"]
    end
    
    CLI_DEMO --> UTILS_PY
    WEB_DEMO --> UTILS_PY
    API_PY --> UTILS_PY
    UTILS_PY --> MODEL_LOADING
    UTILS_PY --> AUTO_CONFIGURE
    
    MAIN_PY --> TRAINER_PY
    MAIN_PY --> ARGUMENTS_PY
    TRAIN_SH --> MAIN_PY
    DS_TRAIN_SH --> MAIN_PY
    
    ISSUE_TEMPLATES --> BUG_REPORT
    ISSUE_TEMPLATES --> FEATURE_REQUEST
```

Sources: [cli_demo.py](), [web_demo.py](), [api.py](), [utils.py](), [ptuning/main.py](), [.github/ISSUE_TEMPLATE/bug_report.yaml](), [.github/ISSUE_TEMPLATE/feature_request.yml]()

## Code Contribution Workflow

### GitHub Development Process

Contributing to ChatGLM-6B follows standard GitHub collaboration patterns with specific considerations for the machine learning model deployment context.

| Stage | Action | Key Files | Validation Required |
|-------|--------|-----------|-------------------|
| Setup | Fork repository | All project files | Environment setup verification |
| Development | Create feature branch | Modified source files | Local testing |
| Testing | Run demos and training | `*_demo.py`, `ptuning/` | Multi-interface validation |
| Documentation | Update relevant docs | `README.md`, wiki pages | Accuracy verification |
| Submission | Create pull request | Changed files | CI/CD pipeline |

### Local Development Testing

Before submitting contributions, developers should verify functionality across the major interface entry points to ensure compatibility.

```mermaid
graph LR
    subgraph "Testing Entry Points"
        TEST_CLI["python cli_demo.py"]
        TEST_WEB["python web_demo.py"]
        TEST_API["python api.py"]
        TEST_PTUNING["bash ptuning/train.sh"]
    end
    
    subgraph "Validation Steps"
        MODEL_LOAD["Model Loading"]
        RESPONSE_GEN["Response Generation"]
        STREAM_FUNC["stream_chat() Function"]
        TOKENIZER_FUNC["tokenizer.decode()"]
    end
    
    subgraph "Environment Checks"
        CUDA_CHECK["torch.cuda.is_available()"]
        MEM_CHECK["GPU Memory Usage"]
        DEPS_CHECK["Import Validation"]
    end
    
    TEST_CLI --> MODEL_LOAD
    TEST_WEB --> MODEL_LOAD
    TEST_API --> MODEL_LOAD
    TEST_PTUNING --> MODEL_LOAD
    
    MODEL_LOAD --> RESPONSE_GEN
    RESPONSE_GEN --> STREAM_FUNC
    STREAM_FUNC --> TOKENIZER_FUNC
    
    MODEL_LOAD --> CUDA_CHECK
    CUDA_CHECK --> MEM_CHECK
    MEM_CHECK --> DEPS_CHECK
```

Sources: [cli_demo.py:50-80](), [web_demo.py:30-60](), [api.py:40-70](), [ptuning/train.sh]()

## Testing and Quality Assurance

### Interface Compatibility Testing

Contributors should ensure changes maintain compatibility across all provided interfaces. Each interface has specific requirements and interaction patterns.

| Interface | Entry Point | Key Functions | Test Requirements |
|-----------|-------------|---------------|------------------|
| CLI | `cli_demo.py` | `main()`, input handling | Terminal interaction flow |
| Web Gradio | `web_demo.py` | `predict()`, `reset_user_input()` | Browser functionality |
| Web Streamlit | `web_demo2.py` | Streamlit components | UI responsiveness |
| REST API | `api.py` | FastAPI endpoints | HTTP request/response |
| Vision CLI | `cli_demo_vision.py` | Image processing | Multimodal capabilities |
| Vision Web | `web_demo_vision.py` | Image upload handling | File processing |

### Model Loading Validation

Changes affecting model loading require testing across different hardware configurations and quantization settings.

```mermaid
graph TB
    subgraph "Model Loading Tests"
        STANDARD_LOAD["AutoModel.from_pretrained()"]
        QUANT_LOAD["Quantized Loading"]
        PTUNING_LOAD["P-Tuning Checkpoint Loading"]
        MULTI_GPU_LOAD["load_model_on_gpus()"]
    end
    
    subgraph "Hardware Configurations"
        SINGLE_GPU["Single GPU: .half().cuda()"]
        MULTI_GPU_DIST["Multiple GPUs: device_map"]
        CPU_ONLY["CPU: .float()"]
        APPLE_MPS["Apple Silicon: .to('mps')"]
    end
    
    subgraph "Memory Validation"
        FP16_MEM["FP16: ~13GB"]
        INT8_MEM["INT8: ~8GB"]
        INT4_MEM["INT4: ~6GB"]
        CPU_MEM["CPU: ~32GB RAM"]
    end
    
    STANDARD_LOAD --> SINGLE_GPU
    QUANT_LOAD --> SINGLE_GPU
    PTUNING_LOAD --> SINGLE_GPU
    MULTI_GPU_LOAD --> MULTI_GPU_DIST
    
    STANDARD_LOAD --> CPU_ONLY
    STANDARD_LOAD --> APPLE_MPS
    
    SINGLE_GPU --> FP16_MEM
    SINGLE_GPU --> INT8_MEM
    SINGLE_GPU --> INT4_MEM
    CPU_ONLY --> CPU_MEM
```

Sources: [utils.py:20-50](), [cli_demo.py:20-40](), [web_demo.py:20-40]()

## Project Architecture for Contributors

### Core Component Relationships

Understanding how the main components interact helps contributors identify the impact scope of their changes.

```mermaid
graph TB
    subgraph "Model Core"
        CHATGLM_MODEL["ChatGLMForConditionalGeneration"]
        CHATGLM_TOKENIZER["ChatGLMTokenizer"]
        STREAM_CHAT_METHOD["model.stream_chat()"]
        CHAT_METHOD["model.chat()"]
    end
    
    subgraph "Interface Layer"
        GRADIO_PREDICT["predict() in web_demo.py"]
        STREAMLIT_COMPONENTS["Streamlit UI components"]
        FASTAPI_ENDPOINTS["/chat endpoint in api.py"]
        CLI_MAIN["main() in cli_demo.py"]
    end
    
    subgraph "Utility Functions"
        LOAD_MODEL_FUNC["load_model_on_gpus()"]
        AUTO_CONFIG_FUNC["auto_configure_device_map()"]
        TORCH_GC["torch.cuda.empty_cache()"]
    end
    
    subgraph "Training Extensions"
        PREFIX_ENCODER["PrefixEncoder class"]
        SEQ2SEQ_TRAINER["Seq2SeqTrainer"]
        PTUNING_ARGS["ModelArguments, TrainingArguments"]
    end
    
    CHATGLM_MODEL --> STREAM_CHAT_METHOD
    CHATGLM_MODEL --> CHAT_METHOD
    CHATGLM_TOKENIZER --> STREAM_CHAT_METHOD
    
    STREAM_CHAT_METHOD --> GRADIO_PREDICT
    STREAM_CHAT_METHOD --> STREAMLIT_COMPONENTS
    STREAM_CHAT_METHOD --> FASTAPI_ENDPOINTS
    STREAM_CHAT_METHOD --> CLI_MAIN
    
    LOAD_MODEL_FUNC --> CHATGLM_MODEL
    AUTO_CONFIG_FUNC --> LOAD_MODEL_FUNC
    TORCH_GC --> GRADIO_PREDICT
    
    PREFIX_ENCODER --> CHATGLM_MODEL
    SEQ2SEQ_TRAINER --> PREFIX_ENCODER
    PTUNING_ARGS --> SEQ2SEQ_TRAINER
```

Sources: [cli_demo.py:30-50](), [web_demo.py:40-80](), [api.py:50-90](), [utils.py:30-80](), [ptuning/trainer.py](), [ptuning/arguments.py]()

### File Modification Impact Analysis

Different files have varying impact scopes when modified. Contributors should understand these relationships to assess testing requirements.

| File Category | Files | Impact Scope | Testing Required |
|---------------|-------|--------------|------------------|
| Core Model Interface | `utils.py` | All demos and API | Complete interface testing |
| Web Interfaces | `web_demo.py`, `web_demo2.py` | Browser-based access | UI/UX validation |
| API Service | `api.py` | Programmatic access | HTTP endpoint testing |
| CLI Interfaces | `cli_demo.py`, `cli_demo_vision.py` | Terminal usage | Command-line workflows |
| Training System | `ptuning/*.py` | Fine-tuning capabilities | Training pipeline validation |
| Configuration | `.github/`, `requirements.txt` | Development environment | Setup verification |

## Community Contribution Guidelines

### Issue Reporting and Feature Requests

The project uses structured GitHub issue templates to streamline community contributions. For detailed information about using these templates, see [Reporting Issues and Feature Requests](#7.1).

The issue templates are located in [.github/ISSUE_TEMPLATE/]() and include:

- **Bug Reports**: [bug_report.yaml]() with required fields for environment details, reproduction steps, and current/expected behavior
- **Feature Requests**: [feature_request.yml]() for suggesting new functionality with solution descriptions

### Contribution Areas

| Contribution Type | Examples | Entry Point | Validation Requirements |
|-------------------|----------|-------------|------------------------|
| Interface Improvements | UI enhancements, new demo features | `*_demo.py` files | Cross-interface compatibility |
| Performance Optimization | Memory usage, inference speed | `utils.py`, core functions | Benchmark comparisons |
| Training Enhancements | New fine-tuning techniques | `ptuning/` directory | Training pipeline testing |
| Documentation | Wiki updates, code comments | Documentation files | Accuracy verification |
| Bug Fixes | Error handling, edge cases | Relevant source files | Regression testing |
| Integration Support | New hardware, frameworks | Platform-specific code | Multi-environment testing |

### Code Review Process

Pull requests undergo review focusing on:

1. **Functionality**: Changes work as intended across supported configurations
2. **Compatibility**: Modifications maintain backward compatibility with existing interfaces
3. **Performance**: Changes don't negatively impact model loading or inference speed
4. **Documentation**: Code changes include appropriate comments and documentation updates
5. **Testing**: Adequate validation across relevant interface entry points

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-64](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-27]()

---

