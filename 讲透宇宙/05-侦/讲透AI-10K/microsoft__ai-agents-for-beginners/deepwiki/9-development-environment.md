<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/ai-agents-for-beginners · page 9 Development Environment · fetched 2026-11-19 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.env.example](.env.example)
- [.github/workflows/welcome-issue.yml](.github/workflows/welcome-issue.yml)
- [.github/workflows/welcome-pr.yml](.github/workflows/welcome-pr.yml)
- [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [requirements.txt](requirements.txt)
- [translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)

</details>



This document covers the development infrastructure for the AI Agents for Beginners course, including dev container configuration, language runtime dependencies, authentication patterns, and the automated CI/CD pipeline for content localization. For framework-specific development guides, see [Python Development Guide](#8.1) and [.NET Development Guide](#8.2). For initial course setup and prerequisites, see [Setup and Prerequisites](#1.2).

## Overview

The development environment standardizes tooling across student machines using Visual Studio Code Dev Containers, ensuring consistent Python, .NET, and Node.js runtimes. The infrastructure supports multi-framework development (AutoGen, Semantic Kernel, Azure AI Agent Service, Microsoft Agent Framework) and includes automated translation to 29+ languages via GitHub Actions.

## Dev Container Configuration

### Container Specification

The repository uses a Microsoft-maintained Python 3 base image with additional language runtimes and CLI tools configured in [.devcontainer/devcontainer.json:1-30]().

```mermaid
graph TB
    BaseImage["mcr.microsoft.com/devcontainers/python:3.12"]
    
    subgraph "Language Runtimes"
        Python["Python 3.12<br/>(from base image)"]
        Node["Node.js LTS<br/>(ghcr.io/devcontainers/features/node:1)"]
        DotNet[".NET 10.0<br/>(ghcr.io/devcontainers/features/dotnet:latest)"]
    end
    
    subgraph "CLI Tools"
        AzureCLI["Azure CLI<br/>(feature: azure-cli)"]
        Git["Git<br/>(included in base)"]
    end
    
    subgraph "VS Code Extensions"
        Jupyter["ms-toolsai.jupyter"]
        PythonExt["ms-python.python"]
        DotNetExt["ms-dotnettools.dotnet-interactive-vscode"]
    end
    
    BaseImage --> Python
    BaseImage --> Node
    BaseImage --> DotNet
    BaseImage --> AzureCLI
    BaseImage --> Git
    
    Python --> Jupyter
    Python --> PythonExt
    DotNet --> DotNetExt
```

**Dev Container Architecture**

Sources: [.devcontainer/devcontainer.json:1-30]()

### Resource Requirements

| Resource | Minimum Requirement | Purpose |
|----------|-------------------|---------|
| CPU Cores | 4 | Agent workload execution, LLM inference |
| Memory | Not specified | Recommended 8GB+ for concurrent agents |
| Storage | Not specified | ~500MB for dependencies |

The 4-core CPU requirement [.devcontainer/devcontainer.json:12-14]() reflects the compute-intensive nature of running multiple AI agents concurrently, particularly during multi-agent orchestration patterns.

Sources: [.devcontainer/devcontainer.json:12-14]()

### Lifecycle Commands

The dev container executes commands at specific lifecycle stages:

```mermaid
sequenceDiagram
    participant User
    participant DevContainer
    participant Python
    participant Extensions
    
    User->>DevContainer: Create/Open container
    DevContainer->>DevContainer: onCreateCommand (empty)
    DevContainer->>Python: updateContentCommand
    Python->>Python: python3 -m pip install -r requirements.txt
    DevContainer->>Extensions: Load VS Code extensions
    Extensions-->>User: Environment ready
    
    Note over DevContainer,Python: waitFor: onCreateCommand<br/>ensures dependencies install<br/>before container is ready
```

**Dev Container Lifecycle**

| Stage | Command | Purpose |
|-------|---------|---------|
| `onCreateCommand` | `""` (empty) | Reserved for future initialization |
| `updateContentCommand` | `python3 -m pip install -r requirements.txt` | Install Python dependencies |
| `postCreateCommand` | `""` (empty) | No post-installation tasks |

The `updateContentCommand` [.devcontainer/devcontainer.json:16]() runs on every container rebuild, ensuring dependencies stay synchronized with `requirements.txt`.

Sources: [.devcontainer/devcontainer.json:15-17]()

### VS Code Integration

Three VS Code extensions are pre-installed [.devcontainer/devcontainer.json:23-27]():

| Extension | ID | Purpose |
|-----------|-------|---------|
| Jupyter | `ms-toolsai.jupyter` | Notebook execution for lesson content |
| Python | `ms-python.python` | Python language support, linting, debugging |
| .NET Interactive | `ms-dotnettools.dotnet-interactive-vscode` | .NET polyglot notebooks |

These extensions enable the dual-language notebook experience used throughout lessons 00-14, where Python notebooks (AutoGen, Semantic Kernel) coexist with .NET notebooks (Microsoft Agent Framework).

Sources: [.devcontainer/devcontainer.json:22-28]()

## Language Runtime Matrix

The development environment supports three language ecosystems to accommodate different framework choices:

```mermaid
graph LR
    subgraph "Python Ecosystem"
        Python3["Python 3.12"]
        PipPackages["20+ pip packages<br/>(requirements.txt)"]
        PyFrameworks["AutoGen<br/>Semantic Kernel<br/>Microsoft Agent Framework<br/>MCP SDK"]
    end
    
    subgraph ".NET Ecosystem"
        DotNet10[".NET 10.0"]
        NuGetPackages["NuGet packages<br/>(*.csproj files)"]
        NetFrameworks["Microsoft Agent Framework<br/>Semantic Kernel .NET"]
    end
    
    subgraph "Node.js Ecosystem"
        NodeLTS["Node.js LTS"]
        NPMPackages["npm packages<br/>(if needed)"]
        NodeTools["CLI tooling<br/>Build scripts"]
    end
    
    Python3 --> PipPackages
    PipPackages --> PyFrameworks
    
    DotNet10 --> NuGetPackages
    NuGetPackages --> NetFrameworks
    
    NodeLTS --> NPMPackages
    NPMPackages --> NodeTools
```

**Multi-Language Runtime Architecture**

### Python Runtime

The base image provides Python 3.12 [.devcontainer/devcontainer.json:1](). Python is the primary language for:

- **AutoGen framework**
- **Semantic Kernel Python SDK** [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:9-10]()
- **Microsoft Agent Framework** [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:10]()
- **Model Context Protocol (MCP) SDK** [requirements.txt:12-13]()
- **Data & Utilities** [requirements.txt:17-25]()
- **Cryptographic Receipts** [requirements.txt:27-29]()

### .NET Runtime

.NET 10.0 is installed via the `ghcr.io/devcontainers/features/dotnet:latest` feature [.devcontainer/devcontainer.json:8-10](), enabling:

- **Microsoft Agent Framework**
- **Semantic Kernel .NET SDK**
- **Azure AI Foundry .NET integration**

### Node.js Runtime

Node.js LTS is installed via the `ghcr.io/devcontainers/features/node:1` feature [.devcontainer/devcontainer.json:5-7](). While not heavily used in core lessons, it supports:

- **Build tooling** for custom extensions
- **Package management** for JavaScript-based tools
- **Future protocol implementations** (MCP, NLWeb)

Sources: [.devcontainer/devcontainer.json:1-10]()

## Dependency Management

### Python Dependencies

The repository manages Python packages through `requirements.txt`, installed during container creation [.devcontainer/devcontainer.json:16](). The `requirements.txt` file lists packages across several categories:

| Category | Key Packages | Purpose |
|----------|-------------|---------|
| Azure AI & Identity | `azure-ai-inference`, `azure-ai-projects`, `azure-identity`, `azure-search-documents` | Cloud service connectivity and authentication for Azure AI Foundry and Azure AI Search. |
| Microsoft Agent Framework | `agent-framework`, `a2a-sdk` | Core components for the Microsoft Agent Framework and Agent-to-Agent communication. |
| Model Context Protocol | `mcp[cli]` | SDK for interacting with the Model Context Protocol. |
| OpenAI | `openai` | Client library for OpenAI API interactions, also used for GitHub Models. |
| Data & Utilities | `httpx`, `ipykernel`, `nest-asyncio`, `numpy`, `pandas`, `pillow`, `python-dotenv`, `uvicorn` | General utilities, data manipulation, asynchronous programming, and environment variable loading. |
| Cryptographic Receipts | `jcs`, `pynacl` | Libraries for implementing cryptographic receipts for agent auditability. |

Sources: [requirements.txt:1-30](), [.devcontainer/devcontainer.json:16]()

### .NET Dependencies

.NET projects use NuGet packages declared in `.csproj` files within lesson directories (e.g., lesson 14). Common dependencies include:

- `Microsoft.AI.Agent` - Agent framework core
- `Microsoft.SemanticKernel` - Semantic Kernel .NET SDK
- `Azure.AI.OpenAI` - Azure OpenAI client
- `Azure.Identity` - Azure authentication

Sources: [requirements.txt:1-30](), High-level architecture diagrams

## Authentication Configuration

The course supports three authentication paths for accessing AI models and Azure services:

```mermaid
graph TB
    subgraph "Authentication Sources"
        EnvFile[".env file<br/>(local development)"]
        GHSecrets["GitHub Secrets<br/>(CI/CD)"]
    end
    
    subgraph "GitHub Models Path"
        GitHubToken["GITHUB_TOKEN<br/>(PAT with Models permission)"]
        GitHubModels["GitHub Models API<br/>(gpt-4o-mini free tier)"]
    end
    
    subgraph "Azure AI Foundry Path"
        AzureFoundry["AZURE_AI_PROJECT_ENDPOINT<br/>AZURE_AI_MODEL_DEPLOYMENT_NAME"]
        AzureProject["Azure AI Foundry Project"]
        AzureResources["Deployed Resources<br/>(gpt-4o, embeddings)"]
    end
    
    subgraph "Direct Azure Path"
        AzureOpenAI["AZURE_OPENAI_ENDPOINT<br/>AZURE_OPENAI_API_KEY"]
        AzureSearch["AZURE_SEARCH_SERVICE_ENDPOINT<br/>AZURE_SEARCH_API_KEY"]
        AzureServices["Azure OpenAI<br/>Azure AI Search<br/>Redis Cache"]
    end
    
    EnvFile --> GitHubToken
    EnvFile --> AzureFoundry
    EnvFile --> AzureOpenAI
    EnvFile --> AzureSearch
    
    GHSecrets --> AzureOpenAI
    
    GitHubToken --> GitHubModels
    AzureFoundry --> AzureProject
    AzureProject --> AzureResources
    AzureOpenAI --> AzureServices
    AzureSearch --> AzureServices
```

**Tri-Modal Authentication Architecture**

### Environment Variables

The `.env.example` template defines environment variables for various services:

| Variable Type | Examples | Purpose |
|--------------|----------|---------|
| Azure AI Foundry | `AZURE_AI_PROJECT_ENDPOINT`, `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Required for most lessons to connect to an Azure AI Foundry project. |
| Azure AI Search | `AZURE_SEARCH_SERVICE_ENDPOINT`, `AZURE_SEARCH_API_KEY` | Required for Lesson 05 (Agentic RAG) for Azure AI Search integration. |
| GitHub Models | `GITHUB_TOKEN`, `GITHUB_ENDPOINT`, `GITHUB_MODEL_ID` | Required for Lesson 06 and Lesson 08 GitHub Models workflows to access LLMs. |
| Azure AI Bing Connection | `BING_CONNECTION_ID` | Required for Lesson 08 (Bing grounding workflow). |
| MiniMax | `MINIMAX_API_KEY`, `MINIMAX_BASE_URL`, `MINIMAX_MODEL_ID` | Alternative OpenAI-compatible provider for large-context models. |

These variables are loaded using `python-dotenv` [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:118](), [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:59](), [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb:12]().

Sources: [.env.example:1-26](), [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:118](), [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:59](), [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb:12]()

### DefaultAzureCredential Pattern

For production scenarios, the codebase uses `AzureCliCredential` from `azure.identity` [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:104]() which attempts authentication via the Azure CLI. This pattern eliminates hardcoded credentials in production deployments while maintaining ease of use during local development.

Sources: [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:104]()

## CI/CD Pipeline

### Co-op Translator Workflow

The repository includes an automated translation pipeline that translates course content to 29+ languages on every push to the main branch.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions
    participant Translator as co-op-translator
    participant Azure as Azure AI Service
    participant PR as Pull Request
    
    Dev->>GH: Push to main branch
    GH->>GH: Checkout repository (fetch-depth: 0)
    GH->>GH: Setup Python 3.10
    GH->>GH: pip install co-op-translator
    
    GH->>Translator: translate -l "all" -y
    
    loop For each markdown file
        Translator->>Azure: Translate content (API request)
        Azure-->>Translator: Translated text
        Translator->>Translator: Write to translations/ directory
    end
    
    Translator->>Translator: Generate translated images (if applicable)
    
    GH->>GH: Authenticate via GitHub App
    GH->>PR: Create PR with translations
    PR-->>Dev: Review and merge
    
    Note over GH,Azure: Uses AZURE_AI_SERVICE or<br/>AZURE_OPENAI or<br/>OPENAI credentials
```

**Co-op Translator CI/CD Flow**

Sources: [.github/workflows/co-op-translator.yml]()

### Workflow Configuration

| Configuration | Value | Purpose |
|--------------|-------|---------|
| Trigger | `push` to `main` branch | Automatic translation on content updates |
| Runner | `ubuntu-latest` | Linux environment for Python execution |
| Python Version | `3.10` | Stable version for co-op-translator |
| Permissions | `contents: write`, `pull-requests: write` | Create commits and PRs |

The workflow is defined in [.github/workflows/co-op-translator.yml:1-14]().

### Translation Credentials

The workflow supports three AI service providers via GitHub Secrets [.github/workflows/co-op-translator.yml:33-50]():

| Provider | Required Secrets | Purpose |
|----------|-----------------|---------|
| Azure AI Service | `AZURE_AI_SERVICE_API_KEY`, `AZURE_AI_SERVICE_ENDPOINT` | Multi-language translation |
| Azure OpenAI | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_CHAT_DEPLOYMENT_NAME` | GPT-based translation |
| OpenAI | `OPENAI_API_KEY`, `OPENAI_ORG_ID`, `OPENAI_CHAT_MODEL_ID` | Direct OpenAI API access |

The co-op-translator attempts Azure AI Service first, falling back to Azure OpenAI, then OpenAI if credentials are unavailable.

Sources: [.github/workflows/co-op-translator.yml:33-50]()

### Translation Execution

The core translation command [.github/workflows/co-op-translator.yml:51-71]() is:

```bash
translate -l "all" -y
```

Flags:
- `-l "all"`: Translate to all configured languages (~29 languages)
- `-y`: Auto-confirm without interactive prompts

For large repositories, the workflow comments [.github/workflows/co-op-translator.yml:57-71]() suggest batching languages to avoid GitHub's 6-hour runner timeout:

```bash
# Example batches
translate -l "ar ur tl mr ne pa" -y
translate -l "de es fa fr hi ko" -y
translate -l "lt pl pt zh hk tw" -y
```

Sources: [.github/workflows/co-op-translator.yml:51-71]()

### Pull Request Automation

After translation completes, the workflow creates a pull request using the `peter-evans/create-pull-request` action [.github/workflows/co-op-translator.yml:80-103]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `token` | GitHub App token | Allows PR creation from Actions |
| `commit-message` | "🌐 Update translations via Co-op Translator" | Standardized commit format |
| `branch` | `update-translations` | Dedicated branch for translations |
| `base` | `main` | Target branch for merge |
| `delete-branch` | `true` | Clean up after merge |
| `add-paths` | `translations/`, `translated_images/` | Scope PR to translation outputs |

The automated PR body [.github/workflows/co-op-translator.yml:86-96]() includes:
- Summary of changes (translated markdown + images)
- Link reflection notice (updates to links/structure propagated)
- Attribution to co-op-translator

Sources: [.github/workflows/co-op-translator.yml:80-103]()

### GitHub App Authentication

The workflow uses GitHub App authentication [.github/workflows/co-op-translator.yml:73-78]() rather than `GITHUB_TOKEN` to bypass branch protection rules:

```yaml
- name: Authenticate GitHub App
  id: generate_token
  uses: tibdex/github-app-token@v1
  with:
    app_id: ${{ secrets.GH_APP_ID }}
    private_key: ${{ secrets.GH_APP_PRIVATE_KEY }}
```

This pattern allows the automated workflow to create PRs even if the repository requires status checks or reviews.

Sources: [.github/workflows/co-op-translator.yml:73-78]()

## Development Workflow

### Local Development

```mermaid
graph TB
    Start["Clone repository"]
    Open["Open in VS Code"]
    Container["Reopen in container"]
    
    subgraph "Container Initialization"
        Build["Build dev container"]
        Install["pip install -r requirements.txt"]
        Extensions["Load VS Code extensions"]
    end
    
    EnvSetup["Copy .env.example to .env"]
    Configure["Configure authentication"]
    
    subgraph "Development Loop"
        Edit["Edit notebooks/code"]
        Run["Run cells/tests"]
        Debug["Debug with breakpoints"]
    end
    
    Commit["Commit changes"]
    Push["Push to branch"]
    
    Start --> Open
    Open --> Container
    Container --> Build
    Build --> Install
    Install --> Extensions
    Extensions --> EnvSetup
    EnvSetup --> Configure
    Configure --> Edit
    Edit --> Run
    Run --> Debug
    Debug --> Edit
    Edit --> Commit
    Commit --> Push
```

**Local Development Flow**

1. **Clone and Open**: Clone repository, open in VS Code
2. **Container Setup**: VS Code prompts to "Reopen in Container"
3. **Dependency Installation**: Automatic via `updateContentCommand` [.devcontainer/devcontainer.json:16]()
4. **Environment Configuration**: Copy `.env.example` to `.env`, populate secrets
5. **Development**: Edit notebooks, run cells, iterate
6. **Commit**: Standard git workflow

### CI/CD Workflow

```mermaid
graph LR
    Branch["Feature branch"]
    PR1["Create PR"]
    Review["Code review"]
    Merge["Merge to main"]
    
    Trigger["Workflow trigger"]
    Translate["Co-op translator runs"]
    TranslatePR["Translation PR created"]
    Review2["Review translations"]
    MergeTranslate["Merge translations"]
    
    Branch --> PR1
    PR1 --> Review
    Review --> Merge
    Merge --> Trigger
    Trigger --> Translate
    Translate --> TranslatePR
    TranslatePR --> Review2
    Review2 --> MergeTranslate
```

**CI/CD Translation Flow**

1. **Feature Development**: Create branch, make changes, create PR
2. **Review and Merge**: Code review, merge to main
3. **Automatic Translation**: Workflow triggers on push to main [.github/workflows/co-op-translator.yml:3-6]()
4. **Translation PR**: Automated PR created with translated content
5. **Translation Review**: Optional review of translations
6. **Merge Translations**: Complete localization cycle

Sources: [.github/workflows/co-op-translator.yml:1-104](), [.devcontainer/devcontainer.json:1-30]()

## Infrastructure Dependencies

The development environment assumes connectivity to external services:

| Service | Purpose | Configuration |
|---------|---------|---------------|
| GitHub Models | Free tier LLM access | `GITHUB_TOKEN` with Models scope |
| Azure AI Foundry | Enterprise model deployments | `AZURE_AI_PROJECT_*` variables |
| Azure OpenAI | Direct model API | `AZURE_OPENAI_*` variables |
| Azure AI Search | Vector search and RAG | `AZURE_SEARCH_*` variables |
| Redis | Session caching | `REDIS_CONNECTION_STRING` |
| Langfuse | Trace collection | `LANGFUSE_*` variables |

While most lessons work with GitHub Models alone, advanced lessons (05-07, 10, 12-14) require Azure services for RAG, memory, and observability features.

Sources: [.env.example:1-26](), Course documentation

## Troubleshooting

### Common Issues

| Issue | Symptom | Resolution |
|-------|---------|------------|
| Container build fails | "Error response from daemon" | Increase Docker memory (8GB+), restart Docker |
| Dependency conflicts | `pip` resolver errors | Delete container, rebuild with `--no-cache` |
| Authentication failures | "401 Unauthorized" | Verify `.env` file exists with correct tokens |
| Notebook kernel unavailable | "No kernel found" | Restart VS Code, ensure Python extension loaded |
| Translation workflow fails | Workflow shows red X | Check GitHub Secrets configured, Azure quota |

### Dev Container Rebuild

To force a clean rebuild:

1. Command Palette (`Ctrl/Cmd+Shift+P`)
2. "Dev Containers: Rebuild Container"
3. Select "Rebuild Without Cache"

This re-executes [.devcontainer/devcontainer.json:16]() and reinstalls all dependencies.

Sources: [.devcontainer/devcontainer.json:1-30](), [.github/workflows/co-op-translator.yml:1-104]()

---

