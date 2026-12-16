<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM3 · page 8 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature-request.yaml](.github/ISSUE_TEMPLATE/feature-request.yaml)
- [.github/PULL_REQUEST_TEMPLATE/pr_template.md](.github/PULL_REQUEST_TEMPLATE/pr_template.md)
- [.gitignore](.gitignore)

</details>



This document provides comprehensive guidance for developers who want to contribute to, extend, or understand the internal architecture of the ChatGLM3 project. It covers repository structure, contribution workflows, development setup, and the underlying code organization patterns used throughout the codebase.

For information about deploying ChatGLM3 in production environments, see [Deployment and Production](#7). For details about the internal system architecture and design patterns, see [System Architecture and Internal Design](#8.2).

## Repository Structure and Organization

The ChatGLM3 repository follows a modular structure that separates core functionality, demonstrations, fine-tuning capabilities, and deployment configurations. Understanding this organization is essential for effective contribution.

### Core Repository Layout

```mermaid
graph TB
    subgraph "Root Directory Structure"
        ROOT["/"]
        API["api/"]
        BASIC_DEMO["basic_demo/"]
        COMPOSITE_DEMO["composite_demo/"]
        FINETUNE_DEMO["finetune_demo/"]
        OPENAI_API_DEMO["openai_api_demo/"]
        TOOLS["tools/"]
        DOCKER["docker/"]
        GITHUB[".github/"]
    end
    
    subgraph "API Server Components"
        API_SERVER["api_server.py"]
        API_UTILS["utils.py"]
        API_CLIENT["client.py"]
    end
    
    subgraph "Demo Applications"
        CLI_DEMO["cli_demo.py"]
        WEB_DEMO["web_demo.py"]
        GRADIO_DEMO["web_demo_gradio.py"]
        STREAMLIT_DEMO["web_demo_streamlit.py"]
    end
    
    subgraph "Fine-tuning Infrastructure"
        FINETUNE_HF["finetune_hf.py"]
        CONFIGS["configs/"]
        INFERENCE_HF["inference_hf.py"]
        DATA_MANAGER["data_manager.py"]
    end
    
    subgraph "GitHub Workflows"
        PR_TEMPLATE["PULL_REQUEST_TEMPLATE/"]
        ISSUE_TEMPLATES["ISSUE_TEMPLATE/"]
        BUG_REPORT["bug_report.yaml"]
        FEATURE_REQUEST["feature-request.yaml"]
    end
    
    ROOT --> API
    ROOT --> BASIC_DEMO
    ROOT --> COMPOSITE_DEMO
    ROOT --> FINETUNE_DEMO
    ROOT --> OPENAI_API_DEMO
    ROOT --> TOOLS
    ROOT --> DOCKER
    ROOT --> GITHUB
    
    API --> API_SERVER
    API --> API_UTILS
    API --> API_CLIENT
    
    BASIC_DEMO --> CLI_DEMO
    BASIC_DEMO --> WEB_DEMO
    BASIC_DEMO --> GRADIO_DEMO
    BASIC_DEMO --> STREAMLIT_DEMO
    
    FINETUNE_DEMO --> FINETUNE_HF
    FINETUNE_DEMO --> CONFIGS
    FINETUNE_DEMO --> INFERENCE_HF
    FINETUNE_DEMO --> DATA_MANAGER
    
    GITHUB --> PR_TEMPLATE
    GITHUB --> ISSUE_TEMPLATES
    ISSUE_TEMPLATES --> BUG_REPORT
    ISSUE_TEMPLATES --> FEATURE_REQUEST
```

**Sources:** [.gitignore:1-11](), [.github/PULL_REQUEST_TEMPLATE/pr_template.md:1-34](), [.github/ISSUE_TEMPLATE/bug_report.yaml:1-77](), [.github/ISSUE_TEMPLATE/feature-request.yaml:1-34]()

### Development Environment Setup

The repository includes specific files and directories that are excluded from version control to maintain a clean development environment.

| Directory/Pattern | Purpose | Development Impact |
|------------------|---------|-------------------|
| `__pycache__` | Python bytecode cache | Automatically generated during execution |
| `finetune_demo/output` | Training outputs and checkpoints | Generated during fine-tuning processes |
| `finetune_demo/data` | Training datasets | Downloaded or generated data files |
| `finetune_demo/formatted_data` | Processed training data | Converted conversation format data |
| `ToolAlpaca/` | External tool dataset | Third-party data integration |
| `AdvertiseGen/` | Advertisement generation dataset | Domain-specific training data |

**Sources:** [.gitignore:1-11]()

## Contributing Workflow and Guidelines

The project implements a structured contribution process with specific templates and validation requirements to ensure code quality and project relevance.

### Pull Request Process

```mermaid
graph LR
    subgraph "Contribution Lifecycle"
        IDEA["Feature Idea or Bug Fix"]
        ISSUE["GitHub Issue Creation"]
        DISCUSSION["Community Discussion"]
        DEVELOPMENT["Code Development"]
        PR_CREATION["Pull Request Creation"]
        REVIEW["Code Review Process"]
        MERGE["Merge to Main Branch"]
    end
    
    subgraph "PR Template Requirements"
        GUIDELINES_CHECK["Read Contributor Guidelines"]
        ISSUE_LINK["Link to GitHub Issue"]
        DOCS_UPDATE["Update Documentation"]
        TESTS_WRITTEN["Write Required Tests"]
        SINGLE_ISSUE["Address Single Issue Only"]
    end
    
    subgraph "Quality Gates"
        RELEVANCE_CHECK["Project Relevance Check"]
        DUPLICATION_CHECK["Avoid Duplicate PRs"]
        IMPROVEMENT_DESC["Clear Improvement Description"]
        TYPE_SEPARATION["Separate Different Issue Types"]
    end
    
    IDEA --> ISSUE
    ISSUE --> DISCUSSION
    DISCUSSION --> DEVELOPMENT
    DEVELOPMENT --> PR_CREATION
    PR_CREATION --> GUIDELINES_CHECK
    PR_CREATION --> ISSUE_LINK
    PR_CREATION --> DOCS_UPDATE
    PR_CREATION --> TESTS_WRITTEN
    PR_CREATION --> SINGLE_ISSUE
    
    GUIDELINES_CHECK --> REVIEW
    ISSUE_LINK --> REVIEW
    DOCS_UPDATE --> REVIEW
    TESTS_WRITTEN --> REVIEW
    SINGLE_ISSUE --> REVIEW
    
    REVIEW --> RELEVANCE_CHECK
    REVIEW --> DUPLICATION_CHECK
    REVIEW --> IMPROVEMENT_DESC
    REVIEW --> TYPE_SEPARATION
    
    RELEVANCE_CHECK --> MERGE
    DUPLICATION_CHECK --> MERGE
    IMPROVEMENT_DESC --> MERGE
    TYPE_SEPARATION --> MERGE
```

**Sources:** [.github/PULL_REQUEST_TEMPLATE/pr_template.md:1-34]()

### Contribution Guidelines

The project enforces specific standards for pull requests to maintain code quality and project coherence:

#### Required Checklist Items
- Read the Contributor Guidelines Pull Request section
- Obtain discussion/approval via GitHub issue or forum with linked reference
- Update documentation to reflect changes
- Write comprehensive tests for new functionality
- Address only one issue per pull request

#### Prohibited Pull Request Types
1. **Vague Improvement Proposals** - PRs without clear improvement descriptions
2. **Multi-Issue Combinations** - Multiple unrelated issues in single PR
3. **Duplicate Submissions** - PRs highly similar to existing submissions

**Sources:** [.github/PULL_REQUEST_TEMPLATE/pr_template.md:14-26]()

## Issue Reporting and Feature Requests

The project provides structured templates for different types of contributions, ensuring comprehensive information collection for effective issue resolution.

### Bug Report Structure

```mermaid
graph TB
    subgraph "Bug Report Components"
        SYSTEM_INFO["System Information"]
        MAINTAINER_TAG["Maintainer Tagging"]
        ISSUE_TYPE["Issue Type Classification"]
        REPRODUCTION["Reproduction Steps"]
        EXPECTED_BEHAVIOR["Expected Behavior"]
    end
    
    subgraph "System Information Requirements"
        CUDA_VERSION["CUDA Version"]
        TRANSFORMERS_VERSION["Transformers Version"]
        PYTHON_VERSION["Python Version"]
        OS_INFO["Operating System"]
        HARDWARE_INFO["Hardware Information"]
    end
    
    subgraph "Demo-Specific Maintainers"
        FINETUNE_LEAD["@Btlmd - finetune_demo"]
        LANGCHAIN_LEAD["@yincf - langchain_demo"]
        COMPOSITE_LEAD["@abmfy - composite_demo"]
        GENERAL_MAINTAINER["General Maintainer Assignment"]
    end
    
    subgraph "Issue Classification"
        OFFICIAL_SCRIPTS["Official Example Scripts"]
        MODIFIED_SCRIPTS["Modified Scripts and Tasks"]
    end
    
    SYSTEM_INFO --> CUDA_VERSION
    SYSTEM_INFO --> TRANSFORMERS_VERSION
    SYSTEM_INFO --> PYTHON_VERSION
    SYSTEM_INFO --> OS_INFO
    SYSTEM_INFO --> HARDWARE_INFO
    
    MAINTAINER_TAG --> FINETUNE_LEAD
    MAINTAINER_TAG --> LANGCHAIN_LEAD
    MAINTAINER_TAG --> COMPOSITE_LEAD
    MAINTAINER_TAG --> GENERAL_MAINTAINER
    
    ISSUE_TYPE --> OFFICIAL_SCRIPTS
    ISSUE_TYPE --> MODIFIED_SCRIPTS
```

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:1-77]()

### Feature Request Process

Feature requests require structured information to evaluate implementation feasibility and project alignment:

| Component | Requirements | Purpose |
|-----------|-------------|---------|
| **Feature Description** | Brief functional proposal with paper/code links | Technical feasibility assessment |
| **Motivation** | Clear justification with GitHub issue links | Project alignment verification |
| **Contribution Plan** | PR links or assistance offers | Implementation planning |

**Sources:** [.github/ISSUE_TEMPLATE/feature-request.yaml:1-34]()

## Development Environment Configuration

### File Organization Patterns

The repository follows consistent patterns for organizing development artifacts and maintaining clean separation between core functionality and generated content.

```mermaid
graph TD
    subgraph "Generated Content Management"
        OUTPUT_DIR["finetune_demo/output/"]
        DATA_DIR["finetune_demo/data/"]
        FORMATTED_DIR["finetune_demo/formatted_data/"]
        CACHE_DIR["__pycache__/"]
    end
    
    subgraph "External Dependencies"
        TOOL_ALPACA["ToolAlpaca/"]
        ADVERTISE_GEN["AdvertiseGen/"]
        COMPRESSED_FILES["*.gz"]
    end
    
    subgraph "Development Artifacts"
        IDE_CONFIG["*.idea"]
        OS_FILES[".DS_Store"]
        PYTHON_CACHE["Python Bytecode"]
    end
    
    subgraph "Version Control Exclusions"
        GITIGNORE[".gitignore"]
        EXCLUDED_PATTERNS["Exclusion Patterns"]
    end
    
    GITIGNORE --> EXCLUDED_PATTERNS
    EXCLUDED_PATTERNS --> OUTPUT_DIR
    EXCLUDED_PATTERNS --> DATA_DIR
    EXCLUDED_PATTERNS --> FORMATTED_DIR
    EXCLUDED_PATTERNS --> CACHE_DIR
    EXCLUDED_PATTERNS --> TOOL_ALPACA
    EXCLUDED_PATTERNS --> ADVERTISE_GEN
    EXCLUDED_PATTERNS --> COMPRESSED_FILES
    EXCLUDED_PATTERNS --> IDE_CONFIG
    EXCLUDED_PATTERNS --> OS_FILES
    EXCLUDED_PATTERNS --> PYTHON_CACHE
```

**Sources:** [.gitignore:1-11]()

### Code Organization Principles

The ChatGLM3 codebase follows specific organizational principles that developers should understand when contributing:

1. **Modular Demo Structure** - Each demo type (`basic_demo`, `composite_demo`, `finetune_demo`) maintains independent functionality
2. **API Separation** - Server and client components are clearly separated in the `api/` directory
3. **Configuration Management** - Training configurations are centralized in `configs/` directories
4. **Tool Integration** - External tools and utilities are organized in dedicated `tools/` directories

### Development Workflow Integration

For effective contribution, developers should follow these integration patterns:

1. **Local Development Setup** - Configure environment to respect `.gitignore` patterns
2. **Testing Protocol** - Ensure all demo components function independently
3. **Documentation Updates** - Maintain consistency with existing documentation patterns
4. **Code Quality Standards** - Follow established patterns for error handling and API design

The project maintainers provide specific guidance for different subsystem contributions, with designated experts for fine-tuning, LangChain integration, and composite demo functionality.

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:28-35]()

---

