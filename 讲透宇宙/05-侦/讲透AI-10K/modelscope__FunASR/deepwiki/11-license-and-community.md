<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/FunASR · page 11 License and Community · fetched 2026-11-19 -->

# License and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ask_questions.md](.github/ISSUE_TEMPLATE/ask_questions.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/deployment_help.md](.github/ISSUE_TEMPLATE/deployment_help.md)
- [.github/ISSUE_TEMPLATE/error_docs.md](.github/ISSUE_TEMPLATE/error_docs.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Contribution.md](Contribution.md)
- [LICENSE](LICENSE)
- [MODEL_LICENSE](MODEL_LICENSE)
- [docs/blog_whisper_vs_funasr_zh.md](docs/blog_whisper_vs_funasr_zh.md)
- [docs/community_growth_20k.md](docs/community_growth_20k.md)
- [docs/community_projects.md](docs/community_projects.md)
- [docs/community_projects_zh.md](docs/community_projects_zh.md)
- [docs/repository_roles.md](docs/repository_roles.md)
- [docs/repository_roles_zh.md](docs/repository_roles_zh.md)
- [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml](examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml)
- [scripts/check_funasr_website_static.py](scripts/check_funasr_website_static.py)
- [scripts/collect_growth_metrics.py](scripts/collect_growth_metrics.py)
- [tests/test_check_funasr_website_static.py](tests/test_check_funasr_website_static.py)
- [tests/test_collect_growth_metrics.py](tests/test_collect_growth_metrics.py)
- [tests/test_community_projects_entries.py](tests/test_community_projects_entries.py)
- [tests/test_growth_plan_doc.py](tests/test_growth_plan_doc.py)

</details>



This page documents the licensing terms for FunASR software and models, community communication channels, and guidelines for contributing to the project. FunASR employs a dual-license structure: the MIT License governs the framework code, while model weights are released under a separate FunASR Model Open Source License Agreement.

---

## Dual License Structure

FunASR uses two distinct licenses to govern different components of the project:

### Software License: MIT

The FunASR framework code is released under the **MIT License** (Copyright FunASR 2025) [LICENSE:1-2](). This includes all Python modules, training infrastructure, and deployment tools.

**Key Terms:**
- **Permissions**: Free to use, modify, distribute, sublicense, and sell [LICENSE:4-9]().
- **Conditions**: Must include copyright notice and license text [LICENSE:11-12]().
- **Limitations**: Provided "as is" without warranty [LICENSE:14-20]().

**Sources:** [LICENSE:1-20]()

### Model License: FunASR Model Open Source License Agreement

Pre-trained model weights and their fine-tuned derivatives are governed by the **FunASR Model Open Source License Agreement Version 1.1** (Copyright Alibaba Group 2023-2028) [MODEL_LICENSE:1-5]().

**Key Terms:**
- **Permissions**: Free to use, copy, modify, and share model weights [MODEL_LICENSE:16-18]().
- **Requirements**:
  - Must attribute source and author information [MODEL_LICENSE:22-23]().
  - Must retain relevant model names in [FunASR Software] [MODEL_LICENSE:22-23]().
  - Fine-tuned models (derivatives) are included in this scope [MODEL_LICENSE:12]().
- **Purpose**: For reference and learning purposes [MODEL_LICENSE:26]().
- **Liability**: Alibaba Group assumes no responsibility for direct or indirect losses [MODEL_LICENSE:26]().

**Sources:** [MODEL_LICENSE:1-108]()

---

## Repository Roles and Ecosystem

The FunASR ecosystem is distributed across four primary repositories, each with specific maintenance responsibilities to prevent duplicate implementation drift [docs/repository_roles.md:15-16]().

| Repository | Canonical Responsibility |
| :--- | :--- |
| `modelscope/FunASR` | **Toolkit/Runtime**: Framework, inference pipelines, deployment services (WebSocket), and components (VAD/Punctuation/ITN) [docs/repository_roles.md:23](). |
| `QwenAudio/Fun-ASR` | **Model Family**: Fun-ASR-Nano/MLT weights, documentation, benchmarks, and GGUF/vLLM model-level integrations [docs/repository_roles.md:24](). |
| `QwenAudio/SenseVoice` | **Foundation Model**: SenseVoice weights, LID/SER/AED capabilities, and model-side usage [docs/repository_roles.md:25](). |
| `modelscope/FunClip` | **Application**: Video transcription UI, subtitle generation, and LLM-assisted clipping [docs/repository_roles.md:26](). |

**Sources:** [docs/repository_roles.md:1-69](), [docs/repository_roles_zh.md:1-69]()

---

## License Jurisdiction and Code Entities

The following diagram bridges the natural language license concepts to the specific code entities and artifacts they govern within the repository.

**Diagram: License Jurisdiction over Code Entities**
```mermaid
graph TB
    subgraph "MIT_License_Scope"
        ["funasr/"] -- "Core Library"
        ["scripts/"] -- "Utility Scripts"
        ["examples/"] -- "Code Samples"
    end
    
    subgraph "Model_License_Scope"
        WEIGHTS["Model Weights (.pt, .onnx)"]
        DERIVATIVES["Fine-tuned Checkpoints"]
        HUB_MODELS["ModelScope/HF Repositories"]
    end
    
    subgraph "User_Actions"
        INSTALL["pip install funasr"]
        INFERENCE["AutoModel.from_pretrained()"]
        METRICS["python scripts/collect_growth_metrics.py"]
    end
    
    INSTALL --> ["funasr/"]
    METRICS --> ["scripts/"]
    INFERENCE --> HUB_MODELS
    
    ["funasr/"] -. governed_by .-> MIT["MIT License Text"]
    HUB_MODELS -. governed_by .-> MODEL_LIC["Model License Agreement"]
    
    style MIT stroke-dasharray: 5 5
    style MODEL_LIC stroke-dasharray: 5 5
```

**Sources:** [LICENSE:1-20](), [MODEL_LICENSE:1-108](), [scripts/collect_growth_metrics.py:1-20]()

---

## Community Resources and Support

FunASR maintains several channels for community communication and technical support, organized by user needs.

### Official Communication Channels

| Channel | Purpose | Links / Access |
| :--- | :--- | :--- |
| **GitHub Issues** | Bug reports, questions, and feature requests | [Issue Templates](https://github.com/modelscope/FunASR/issues/new/choose) |
| **GitHub Discussions** | Share ideas, showcases, and open-ended questions | [Discussions](https://github.com/modelscope/FunASR/discussions) |
| **Model Hubs** | Access pre-trained checkpoints | [Hugging Face](https://huggingface.co/funasr), [ModelScope](https://www.modelscope.cn/) |
| **Documentation** | Official guides and API references | [FunASR Docs](https://modelscope.github.io/FunASR/) |

**Sources:** [.github/ISSUE_TEMPLATE/config.yaml:3-11](), [Contribution.md:7-13]()

### Community Metrics
The project tracks its growth using `scripts/collect_growth_metrics.py`, which aggregates data from GitHub (stars, forks, issues) and PyPI (version, package info) [scripts/collect_growth_metrics.py:47-71](). This script also monitors integration status in external projects like `huggingface/transformers` and `ray-project/ray` [scripts/collect_growth_metrics.py:35-42]().

---

## Contribution Guidelines

The community welcomes contributions that improve first-time user success, deployment reliability, or benchmark reproducibility [docs/community_growth_20k.md:3-5]().

### High-Impact Areas
- **Quick start reliability**: Installation notes and dependency fixes [docs/community_growth_20k.md:88-92]().
- **Deployment recipes**: OpenAI-compatible API, WebSocket, Docker, and vLLM integration [docs/community_growth_20k.md:94-100]().
- **Benchmarks**: Reproducible speed and WER/CER scripts [docs/community_growth_20k.md:89]().

### Development Workflow
1. **Setup**: Clone the repo and install in editable mode: `pip install -e ./` [CONTRIBUTING.md:16-20]().
2. **Validation**: Run `python -m compileall funasr examples tests` before submitting [CONTRIBUTING.md:33-37]().
3. **Issue Reporting**: Use specific templates for `bug_report.md`, `deployment_help.md`, or `ask_questions.md` to provide environment details [CONTRIBUTING.md:49-52]().

**Diagram: Contribution and Issue Triage Flow**
```mermaid
graph LR
    subgraph "User_Interaction"
        BUG["bug_report.md"]
        HELP["deployment_help.md"]
        STORY["showcase.md"]
    end

    subgraph "Maintenance_Process"
        TRIAGE["Weekly Triage"]
        LABELS["Labels: bug, question, good-first-issue"]
        DOCS["Update Documentation"]
    end

    subgraph "Code_Contribution"
        PR["PULL_REQUEST_TEMPLATE.md"]
        CHECK["compileall validation"]
    end

    BUG --> TRIAGE
    HELP --> TRIAGE
    STORY --> TRIAGE
    TRIAGE --> LABELS
    LABELS --> PR
    PR --> CHECK
    CHECK --> DOCS
```

**Sources:** [CONTRIBUTING.md:1-56](), [.github/ISSUE_TEMPLATE/bug_report.md:1-10](), [docs/community_growth_20k.md:63-68]()

---

## Community Conduct and Enforcement

### Conduct Guidelines
- **Encouraged**: Friendly, polite, and respectful interaction [MODEL_LICENSE:30-32]().
- **Prohibited**: Unjustified denigration, malicious smearing, or baseless insults against [FunASR Software] [MODEL_LICENSE:34-36]().

### Enforcement and Termination
- **Automatic Forfeiture**: Engaging in prohibited behavior results in the automatic forfeiture of all licenses under the Model License Agreement [MODEL_LICENSE:36-37]().
- **Termination**: Violation of any terms results in immediate termination of the license, requiring the user to cease all use and sharing of the software/models [MODEL_LICENSE:39-40]().

**Sources:** [MODEL_LICENSE:30-41](), [MODEL_LICENSE:84-95]()

---

## Summary of Compliance

| Artifact | License | Requirement |
| :--- | :--- | :--- |
| **Framework Code** | MIT | Include copyright and permission notice [LICENSE:11-12](). |
| **Model Weights** | FunASR Model License | Attribute source/author; retain model names [MODEL_LICENSE:22-23](). |
| **Fine-tuned Models** | FunASR Model License | Governed as derivatives of [FunASR Software] [MODEL_LICENSE:12](). |
| **Issues/PRs** | Community Guidelines | Follow templates; maintain respectful discourse [CONTRIBUTING.md:49-52](). |

**Sources:** [LICENSE:1-20](), [MODEL_LICENSE:1-108](), [CONTRIBUTING.md:1-56]()

---

