<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/KnowLM · page 9 Development and Community · fetched 2026-11-19 -->

# Development and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitpod.yml](.gitpod.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides guidelines for contributing to the KnowLM project, information about community standards, and details on how to get involved in the development process. For information about using KnowLM's components, please refer to [KnowLM Overview](#1), [Architecture and Components](#2), or [Inference and Deployment](#5).

## 1. Getting Involved

KnowLM is an open-source project that welcomes contributions from developers, researchers, and practitioners. This section outlines how you can contribute effectively to the codebase and community.

### 1.1 Community Structure

The KnowLM project is maintained by contributors from the ZJUNLP group and the broader open-source community.

```mermaid
graph TD
    subgraph "Project Structure"
        Core["Core Maintainers"]
        Contributors["Regular Contributors"]
        FirstTime["First-time Contributors"]
        Users["Users"]
    end
    
    Core -->|"Review & Merge"| Contributors
    Contributors -->|"Submit PRs"| Core
    FirstTime -->|"Submit Issues/PRs"| Contributors
    Users -->|"Report Issues"| FirstTime
    Users -->|"Provide Feedback"| Core
```

Sources: [README.md:104-107]()

### 1.2 Contribution Workflow

The standard workflow for contributing to KnowLM follows these steps:

```mermaid
flowchart LR
    subgraph "Preparation"
        Fork["Fork Repository"] --> Clone["Clone Repository"]
        Clone --> Setup["Set Up Environment"]
    end
    
    subgraph "Development"
        Setup --> Branch["Create Branch"]
        Branch --> Code["Implement Changes"]
        Code --> Test["Test Changes"]
    end
    
    subgraph "Submission"
        Test --> Commit["Commit Changes"]
        Commit --> Push["Push to Fork"]
        Push --> PR["Create Pull Request"]
        PR --> Review["Address Feedback"]
        Review --> Merge["Merged to Main"]
    end
```

Sources: [README.md:104-107]()

## 2. Development Environment Setup

KnowLM supports two methods for setting up a development environment:

### 2.1 Manual Setup

```bash
git clone https://github.com/zjunlp/KnowLM.git
cd KnowLM
conda create -n knowlm python=3.9 -y
conda activate knowlm
pip install torch==1.13.1+cu116 --extra-index-url https://download.pytorch.org/whl/cu116
pip install -r requirements.txt
```

### 2.2 Docker Setup

```bash
docker pull zjunlp/knowlm:v.1
docker run -it zjunlp/knowlm:v.1 /bin/bash
```

Sources: [README.md:116-128](), [.gitpod.yml:7-9]()

## 3. Community Guidelines

### 3.1 Code of Conduct

KnowLM adheres to a comprehensive Code of Conduct to ensure a welcoming and inclusive community environment.

```mermaid
graph TD
    subgraph "Expected Behavior"
        A["Welcoming Language"] 
        B["Respect for Differences"]
        C["Constructive Feedback"]
        D["Community Focus"]
        E["Showing Empathy"]
    end
    
    subgraph "Prohibited Behavior"
        F["Sexualized Language"]
        G["Derogatory Comments"]
        H["Harassment"]
        I["Privacy Violations"]
        J["Unprofessional Conduct"]
    end
    
    subgraph "Enforcement Process"
        K["Correction"] --> L["Warning"]
        L --> M["Temporary Ban"]
        M --> N["Permanent Ban"]
    end
```

The full Code of Conduct details the enforcement process for violations, which scales from private warnings for minor infractions to permanent bans for serious or repeated violations.

Sources: [CODE_OF_CONDUCT.md:4-65]()

### 3.2 Issue Reporting

When reporting issues with KnowLM:

1. First search existing issues to avoid duplicates
2. Provide detailed information including:
   - Specific error messages
   - Code file and execution command used
   - Environment details (whether following requirements.txt or using Docker)
   - Any other relevant context

Using this format helps maintainers quickly diagnose and resolve problems.

Sources: [README.md:764-769]()

## 4. Technical Contribution Areas

KnowLM consists of several components that welcome community contributions. This diagram shows the main areas where development is ongoing:

```mermaid
graph TD
    KnowLM["KnowLM Framework"] --> DataProc["Data Processing"]
    KnowLM --> Pretrain["Pre-training"]
    KnowLM --> Finetune["Fine-tuning"]
    KnowLM --> ModelZoo["Model Zoo"]
    KnowLM --> KnowledgeEnhance["Knowledge Enhancement"]
    KnowLM --> Inference["Inference & Deployment"]
    
    ModelZoo --> Base["KnowLM-13B-Base"]
    ModelZoo --> ZhiXi["KnowLM-13B-ZhiXi"]
    ModelZoo --> IE["KnowLM-13B-IE"]
    ModelZoo --> OceanGPT["OceanGPT"]
    ModelZoo --> OneKE["OneKE"]
    
    KnowledgeEnhance --> EasyInstruct["EasyInstruct"]
    KnowledgeEnhance --> RAG["RAG"]
    KnowledgeEnhance --> EasyDetect["EasyDetect"]
    KnowledgeEnhance --> EasyEdit["EasyEdit"]
    
    Pretrain --> PretrainPipeline["LLaMA-X Pretraining"]
    Finetune --> LoRA["LoRA Fine-tuning"]
    
    Inference --> VLLM["vLLM Serving"]
    Inference --> CLI["Command-line Interface"]
    Inference --> Web["Web Interface"]
```

Sources: [README.md:18-26](), [README.md:64-77]()

### 4.1 Knowledge Enhancement Technologies

A key focus area for KnowLM development is knowledge enhancement capabilities:

```mermaid
graph TD
    Knowledge["Knowledge Enhancement"] --> Prompting["Knowledge Prompting"]
    Knowledge --> Editing["Knowledge Editing"]
    Knowledge --> Interaction["Knowledge Interaction"]
    
    Prompting --> StructuredData["Structured Data Prompts"]
    Prompting --> Constraints["Knowledge Constraints"]
    Prompting --> Extraction["Knowledge Extraction"]
    
    Editing --> Fallacy["Knowledge Fallacy"]
    Editing --> Alignment["Knowledge Alignment"]
    Editing --> EasyEdit["EasyEdit Module"]
    
    Interaction --> Feedback["Interaction & Feedback"]
    Interaction --> ToolLearning["Tool Learning"]
    Interaction --> MultiAgent["Multi-agent Collaboration"]
    
    EasyEdit --> MEND["MEND Method"]
    EasyEdit --> KN["KN Method"]
    EasyEdit --> IKE["IKE Method"]
    EasyEdit --> ROME["ROME Method"]
```

Sources: [README.md:64-77]()

### 4.2 Development Pipeline

The development of KnowLM features follows this pipeline, offering multiple entry points for contribution:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        RawData["Raw Data"] --> Preprocess["Data Preprocessing"]
        Preprocess --> TrainingData["Training Data"]
    end
    
    subgraph "Training Pipeline"
        TrainingData --> Pretrain["Pre-training"]
        Pretrain --> BaseModel["Base Model"]
        BaseModel --> Finetune["LoRA Fine-tuning"]
        Finetune --> FinalModels["Specialized Models"]
    end
    
    subgraph "Inference Systems"
        FinalModels --> CLI["Command-line Interface"]
        FinalModels --> WebUI["Web Interface"]
        FinalModels --> VLLM["vLLM API Server"]
        
        CLI --> GenerateLora["generate_lora.py"]
        CLI --> GenerateFinetune["generate_finetune.py"]
        WebUI --> GenerateLoraWeb["generate_lora_web.py"]
        WebUI --> GenerateFinetuneWeb["generate_finetune_web.py"]
        VLLM --> LaunchVLLM["launch_vllm.py"]
    end
```

Sources: [README.md:116-248]()

## 5. Project Roadmap and Opportunities

### 5.1 Current Limitations

The KnowLM team acknowledges several limitations that present opportunities for contributors:

| Limitation | Description | Contribution Opportunity |
|------------|-------------|--------------------------|
| Instruction tuning approach | Currently uses LoRA instead of full parameter tuning | Implement full parameter tuning |
| Conversation capability | Limited support for multi-turn conversations | Improve dialogue management |
| Output safety | Potential for toxic outputs in certain scenarios | Enhance safety guardrails |
| Training completeness | Incomplete pretraining with prepared data | Expand pretraining corpus and compute |
| Inference performance | Optimization needed for production deployment | Improve inference speed and efficiency |

Sources: [README.md:721-731]()

### 5.2 Planned Improvements

The project roadmap includes the following priority items:

- Instruction tuning using full parameter fine-tuning (rather than LoRA)
- Updated instruction tuning weights using LoRA
- New models based on Llama-7b and Falcon-7b architectures
- Enhanced capabilities for molecule and protein generation with Mol-Instructions
- Multi-agent knowledge extraction across various scenarios (OneKE framework)

Sources: [README.md:735-740](), [README.md:51-53]()

## 6. Communication Channels

The primary communication channels for the KnowLM community are:

- GitHub Issues: For bug reports and feature requests
- GitHub Discussions: For general questions and community discussions
- Pull Requests: For code contributions and reviews

For security-related concerns, contact project maintainers directly rather than creating public issues.

Sources: [README.md:31]()

## 7. License and Legal

### 7.1 MIT License

KnowLM is released under the MIT License, which provides the following permissions:

- Commercial use
- Modification
- Distribution
- Private use

The license requires inclusion of the copyright notice and license in all copies or substantial portions of the software.

Sources: [LICENSE:1-21]()

### 7.2 Contributor Recognition

All contributors to KnowLM are acknowledged on the project's GitHub page. The project uses the "contrib.rocks" service to visualize and recognize contributors.

```
All Thanks To Our Contributors:
<a href="https://github.com/zjunlp/KnowLM/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=zjunlp/KnowLM" />
</a>
```

Sources: [README.md:104-107]()

## 8. Getting Started with Contributing

If you're interested in contributing to KnowLM, here are the recommended steps:

1. **Explore the codebase**: Familiarize yourself with the architecture and existing components
2. **Check issues**: Look for issues labeled "good first issue" or "help wanted"
3. **Join discussions**: Participate in community discussions to understand project needs
4. **Start small**: Begin with documentation improvements or minor bug fixes
5. **Follow guidelines**: Adhere to the contribution workflow and code standards
6. **Ask questions**: Don't hesitate to ask for clarification in issues or discussions

By following these steps, you can effectively contribute to the KnowLM project and become an active member of the community.

Sources: [README.md:116-248]()