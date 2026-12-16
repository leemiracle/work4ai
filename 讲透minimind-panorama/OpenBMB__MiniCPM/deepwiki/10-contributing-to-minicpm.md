<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM · page 10 Contributing to MiniCPM · fetched 2026-11-26 -->

# Contributing to MiniCPM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bad_case.yaml](.github/ISSUE_TEMPLATE/bad_case.yaml)
- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [LICENSE](LICENSE)

</details>



This document provides technical guidelines and instructions for contributing to the MiniCPM project. The MiniCPM repository is a comprehensive language model system spanning model architectures, training frameworks, inference systems, and specialized applications.

For information about deploying MiniCPM models, see page 4. For fine-tuning procedures, see page 5. For quantization techniques, see page 6.

## Project License

MiniCPM is licensed under the Apache License 2.0, which permits both commercial and non-commercial use, modification, and distribution. All contributions must comply with this license. The license defines "Contribution" as any work of authorship intentionally submitted to the Licensor for inclusion in the Work [LICENSE:48-53](). By submitting a contribution, you grant a perpetual, worldwide, royalty-free copyright and patent license to the project [LICENSE:66-81]().

Sources: [LICENSE:1-128]()

## Contribution Areas

### Core System Components

| Component | Description | Key Files/Directories |
|-----------|-------------|----------------------|
| Model Architectures | MiniCPM 1.0-5.0 implementations | `modeling_minicpm.py`, `configuration_minicpm.py` |
| Inference Systems | HuggingFace, vLLM, SGLang, CPM.cu integrations | `demo/`, `inference/` |
| Training Framework | SFT, LoRA, DeepSpeed configurations | `finetune/`, `train/` |
| Quantization | AWQ, GPTQ, BitsAndBytes implementations | `quantize/` |
| Specialized Apps | Function calling, code interpreter, survey generation | `function_calling/`, `MiniCPM-Survey/` |

### Technical Contribution Types

- **Core model improvements**: Architecture optimizations, attention mechanisms.
- **Framework integrations**: New inference backends, training optimizations.
- **Quantization methods**: Novel compression techniques, calibration improvements.
- **Application development**: Function calling tools, specialized agents.
- **Performance optimization**: CUDA kernels, memory efficiency improvements.
- **Documentation**: Technical specifications, API references.

Sources: Repository structure analysis

## Technical Contribution Workflow

### Code Contribution Process

```mermaid
flowchart TD
    A["fork_repo"] --> B["git_clone"]
    B --> C["setup_environment"]
    C --> D["create_feature_branch"]
    D --> E{"contribution_type"}
    
    E -->|"model_arch"| F["modify_modeling_minicpm"]
    E -->|"inference"| G["update_demo_scripts"]
    E -->|"training"| H["modify_finetune_configs"]
    E -->|"quantization"| I["update_quantize_scripts"]
    
    F --> J["test_model_loading"]
    G --> K["test_inference_demo"]
    H --> L["test_training_script"]
    I --> M["test_quantization"]
    
    J --> N["run_unit_tests"]
    K --> N
    L --> N  
    M --> N
    
    N --> O["commit_changes"]
    O --> P["push_to_fork"]
    P --> Q["create_pull_request"]
    Q --> R["code_review"]
    R --> S["merge_to_main"]
```

### Issue Tracking Process

The project uses GitHub Issue Templates to categorize incoming reports. Users are encouraged to search existing issues before creating new ones to avoid duplication [.github/ISSUE_TEMPLATE/bug_report.yaml:14-20]().

```mermaid
flowchart LR
    A["identify_issue"] --> B["search_existing_issues"]
    B --> C{"issue_exists"}
    C -->|"yes"| D["comment_on_existing"]
    C -->|"no"| E{"issue_type"}
    
    E -->|"bug"| F["bug_report.yaml"]
    E -->|"feature"| G["feature_request.yaml"] 
    E -->|"bad_case"| H["bad_case.yaml"]
    
    F --> I["fill_bug_template"]
    G --> J["fill_feature_template"]
    H --> K["fill_badcase_template"]
    
    I --> L["create_github_issue"]
    J --> L
    K --> L
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:14-20](), [.github/ISSUE_TEMPLATE/feature_request.yaml:1-5](), [.github/ISSUE_TEMPLATE/bad_case.yaml:1-5]()

## Reporting Issues

### Bug Reports

If you encounter a bug or unexpected behavior while using MiniCPM, please report it using the `bug_report.yaml` template [.github/ISSUE_TEMPLATE/bug_report.yaml:1-5]().

#### Technical Bug Report Requirements
When submitting bug reports, include technical details specific to MiniCPM components:

- **Description**: A clear and concise description of the bug [.github/ISSUE_TEMPLATE/bug_report.yaml:27-31]().
- **Reproduction**: Step-by-step instructions to reproduce the behavior [.github/ISSUE_TEMPLATE/bug_report.yaml:37-41]().
- **Environment**: OS version, PyTorch version, CUDA version, and hardware device (e.g., RTX3090) [.github/ISSUE_TEMPLATE/bug_report.yaml:77-87]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:25-95]()

### Feature Requests

Have an idea for improving MiniCPM? Use the `feature_request.yaml` template to suggest:
1. Improvements to the MiniCPM project [.github/ISSUE_TEMPLATE/feature_request.yaml:10]().
2. New papers/datasets to help optimize the model [.github/ISSUE_TEMPLATE/feature_request.yaml:11]().
3. Test results or application examples [.github/ISSUE_TEMPLATE/feature_request.yaml:12]().

When submitting, provide reference links (e.g., ArXiv links or repository URLs) [.github/ISSUE_TEMPLATE/feature_request.yaml:23-25]().

Sources: [.github/ISSUE_TEMPLATE/feature_request.yaml:1-28]()

### Bad Case Reports

For instances where the model produces incorrect outputs, use the `bad_case.yaml` template [.github/ISSUE_TEMPLATE/bad_case.yaml:1-5](). These reports require:
- **Conversation context**: The specific prompt and model response [.github/ISSUE_TEMPLATE/bad_case.yaml:21-24]().
- **Expected result**: What the correct answer should have been [.github/ISSUE_TEMPLATE/bad_case.yaml:26]().
- **Explanation**: Why the model's answer is wrong and how it should be improved [.github/ISSUE_TEMPLATE/bad_case.yaml:34-36]().

Sources: [.github/ISSUE_TEMPLATE/bad_case.yaml:15-37]()

## Contributing Code

### Development Environment Setup

#### System Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | 3.8+ | Core runtime |
| PyTorch | 2.0+ | Model execution |
| CUDA | 11.8+ | GPU acceleration |
| Memory | 16GB+ RAM | Model loading |
| Storage | 50GB+ | Model checkpoints |

#### Environment Configuration

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/MiniCPM.git
cd MiniCPM

# Install base dependencies
pip install transformers accelerate
pip install -r requirements.txt
```

### Code Quality Standards

#### Python Style Guidelines
- **PEP 8 compliance**: Use `black` formatter and `flake8` linter.
- **Type hints**: Add type annotations for public APIs.
- **Docstrings**: Follow Google-style docstring format.

#### Documentation Requirements
All modifications to the codebase should be accompanied by relevant documentation updates. If you change a file, you must include a prominent notice stating the changes [LICENSE:97-98]().

Sources: [LICENSE:94-104](), Repository structure analysis

## MiniCPM Technical Architecture and Contribution Mapping

### System Components and Code Entities

This diagram maps natural language functional areas to specific code entities within the repository.

```mermaid
graph TB
    subgraph "model_implementations"
        A["modeling_minicpm.py"]
        B["configuration_minicpm.py"] 
        C["tokenization_minicpm.py"]
    end
    
    subgraph "inference_backends"
        D["demo/vllm_inference.py"]
        E["demo/sglang_inference.py"]
        F["demo/hf_inference.py"]
        G["cpm_cu/inference.py"]
    end
    
    subgraph "training_systems"
        H["finetune/finetune.py"]
        I["finetune/lora_finetune.py"]
        J["train/sft_finetune.sh"]
        K["train/deepspeed_config.json"]
    end
    
    subgraph "quantization_modules"
        L["quantize/awq_quantize.py"]
        M["quantize/gptq_quantize.py"]
        N["quantize/bnb_quantize.py"]
        O["quantize/quantize_eval.py"]
    end
    
    subgraph "specialized_apps"
        P["function_calling/tool_parser.py"]
        Q["MiniCPM-Survey/rl_training.py"]
        R["MiniCPM-MCP/mcp_client.py"]
        S["code_interpreter/executor.py"]
    end
```

### Contribution Impact Matrix

| Contribution Area | Primary Files | Testing Strategy | Impact Scope |
|-------------------|---------------|------------------|--------------|
| Model Architecture | `modeling_minicpm.py`, `configuration_minicpm.py` | Unit tests, inference verification | Core functionality |
| Inference Optimization | `demo/*.py`, `cpm_cu/` | Performance benchmarks, correctness tests | Runtime efficiency |
| Training Framework | `finetune/`, `train/` | Training convergence, loss validation | Model quality |
| Quantization | `quantize/*.py` | Perplexity evaluation, size reduction | Deployment efficiency |
| Applications | `function_calling/`, `MiniCPM-*/` | End-to-end functionality tests | User experience |

Sources: Repository structure analysis, system component mapping

## Community Resources

- **Issue Tracker**: [GitHub Issues](https://github.com/OpenBMB/MiniCPM/issues) [.github/ISSUE_TEMPLATE/bug_report.yaml:20]()
- **License**: Apache 2.0 [LICENSE:1]()

Thank you for your interest in contributing to MiniCPM! Your contributions help make MiniCPM better for everyone.

---

