# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/L2/Agent/readme.md](docs/L2/Agent/readme.md)
- [docs/L2/Agent/task.md](docs/L2/Agent/task.md)

</details>



This document provides a comprehensive introduction to the InternLM Tutorial repository, a structured educational framework designed to teach AI model development and application using the InternLM ecosystem. It serves as the central reference point for understanding the repository's purpose, organization, and technical components.

## Purpose and Scope

The InternLM Tutorial repository has been designed as a comprehensive educational platform with a clear learning progression from fundamental skills to advanced AI applications. It serves two primary purposes:

1. To provide a structured learning path for developing skills in large language model (LLM) technologies
2. To demonstrate practical implementations of InternLM's AI model ecosystem through hands-on challenges

The repository covers essential development tools, basic model applications, and advanced AI systems including multi-agent frameworks, deployment solutions, and multimodal capabilities.

## Repository Organization

The repository is structured as a "camp" with progressive challenge levels, each building upon previous knowledge.

```mermaid
graph TD
    InternLM["InternLM Tutorial Repository"] --> Camp["Educational Framework"]
    InternLM --> ModelSystems["AI Model Systems"]
    InternLM --> DevTools["Development Tools"]
    
    Camp --> L0["L0: Fundamentals"]
    Camp --> L1["L1: Basic Applications"]
    Camp --> L2["L2: Advanced Applications"]
    Camp --> EE["Easter Egg Island"]
    
    ModelSystems --> LLM["InternLM Models"]
    ModelSystems --> VLM["InternVL Multimodal"]
    ModelSystems --> Agents["Lagent Multi-Agent"]
    ModelSystems --> RAG["LlamaIndex RAG"]
    ModelSystems --> Deploy["LMDeploy"]
    ModelSystems --> Tuning["XTuner Fine-tuning"]
    ModelSystems --> Eval["Model Evaluation"]
    
    DevTools --> Git["Git Tools"]
    DevTools --> Python["Python Environment"]
    DevTools --> ModelHubs["Model Hub Access"]
    DevTools --> VSCode["VSCode & Debugging"]
```

Sources: [README.md:1-92]()

## InternLM Camp Educational Framework

The core of the repository is its educational framework, which consists of three primary challenge levels plus a specialized "Easter Egg Island" section.

```mermaid
flowchart TD
    subgraph "InternLM Camp Structure"
        Camp["Educational Framework"] --> L0["L0: Fundamentals"]
        Camp --> L1["L1: Basic Applications"]
        Camp --> L2["L2: Advanced Applications"]
        Camp --> EE["Easter Egg Island"]
        
        L0 --> L0_L["Linux Basics\ndocs/L0/linux"]
        L0 --> L0_P["Python Environment\ndocs/L0/Python"]
        L0 --> L0_G["Git Fundamentals\ndocs/L0/git"]
        L0 --> L0_M["Model Hub Access\ndocs/L0/maas"]
        
        L1 --> L1_I["InternLM Intro\ndocs/L1/InternIntro"]
        L1 --> L1_P["Prompt Engineering\ndocs/L1/Prompt"]
        L1 --> L1_R["LlamaIndex RAG\ndocs/L1/LlamaIndex"]
        L1 --> L1_X["XTuner Fine-tuning\ndocs/L1/XTuner"]
        L1 --> L1_E["Model Evaluation\ndocs/L1/Evaluation"]
        
        L2 --> L2_A["Lagent Multi-Agent\ndocs/L2/Agent"]
        L2 --> L2_D["LMDeploy\ndocs/L2/LMDeploy"]
        L2 --> L2_V["InternVL\ndocs/L2/InternVL"]
        L2 --> L2_H["Huixiangdou\ndocs/L2/huixiangdou"]
        L2 --> L2_M["MindSearch\ndocs/L2/MindSearch"]
        
        EE --> EE_W["InternLM+WasmEdge\nAgent Deployment"]
    end
```

Sources: [README.md:16-53]()

### Challenge Levels

Each level serves a specific educational purpose and offers incentives for completion:

| Level | Description | Challenge Count | Points per Challenge |
|-------|-------------|----------------|---------------------|
| L0: Fundamentals | Basic development tools and environments | 4 | 50 算力点 |
| L1: Basic Applications | Core LLM applications and capabilities | 6 | 100 算力点 |
| L2: Advanced Applications | Complex AI systems and deployments | 6 | 100 算力点 |
| Easter Egg Island | Specialized implementation examples | 1 | - |

Sources: [README.md:14-53]()

Each challenge follows a consistent structure with specified tasks, supporting documentation, tutorial videos, and incentive points. Completing all challenges qualifies participants for a certificate of completion.

## Core AI Systems

The repository focuses on several key AI technologies and their integration:

```mermaid
graph TD
    subgraph "Model Foundation"
        LLM["InternLM Large Language Models"]
        VLM["InternVL Visual Language Models"]
    end
    
    subgraph "Enhancement Tools"
        RAG["LlamaIndex RAG\ndocs/L1/LlamaIndex"]
        Tuning["XTuner Fine-tuning\ndocs/L1/XTuner"]
        Deploy["LMDeploy\ndocs/L2/LMDeploy"]
    end
    
    subgraph "Applications"
        Agents["Lagent Multi-Agent\ndocs/L2/Agent"]
        Search["MindSearch\ndocs/L2/MindSearch"]
        HXD["Huixiangdou\ndocs/L2/huixiangdou"]
    end
    
    subgraph "Evaluation"
        LLME["OpenCompass\ndocs/L1/Evaluation"]
        VLME["VLMEvalKit"]
    end
    
    LLM --> RAG
    LLM --> Tuning
    LLM --> Deploy
    LLM --> Agents
    LLM --> Search
    LLM --> LLME
    
    VLM --> VLME
    VLM --> Tuning
    VLM --> Deploy
    
    RAG -.-> Agents
    Tuning -.-> Agents
    Deploy -.-> Agents
```

Sources: [README.md:28-47](), [docs/L2/Agent/readme.md:1-201]()

### Key Technical Components

#### Lagent Multi-Agent Framework

Lagent is a lightweight framework for building LLM-based agents that can interact with external tools. The framework architecture enables agent development with standardized components:

```mermaid
graph TD
    subgraph "Lagent Framework"
        Agent["Agent Class"] --> LLM["LLM Interface"]
        Agent --> Actions["Actions/Tools"]
        Agent --> Parser["Output Parsers"]
        
        Actions --> BaseAction["BaseAction Class"]
        Actions --> BuiltInTools["Built-in Tools"]
        
        BuiltInTools --> ArxivSearch["ArxivSearch"]
        BuiltInTools --> IPython["IPythonInterpreter"]
        BuiltInTools --> Google["GoogleSearch"]
        BuiltInTools --> Custom["Custom Tools"]
        
        Parser --> PluginParser["PluginParser"]
    end
    
    BaseAction --> WeatherQuery["Custom WeatherQuery\nImplementation"]
    
    subgraph "Agent Paradigms"
        Paradigm["Agent Paradigms"]
        Paradigm --> ReAct["ReAct\nReason+Action"]
        Paradigm --> ReWoo["ReWoo\nReason without Observation"]
    end
```

Sources: [docs/L2/Agent/readme.md:42-111](), [docs/L2/Agent/readme.md:438-462]()

Lagent supports multiple agent paradigms:

1. **ReAct**: Alternates between reasoning and actions, allowing the agent to analyze the current state and take appropriate actions based on that analysis.

2. **ReWoo**: Generates a complete tool chain in a single pass, reducing token consumption and execution time by planning all actions in advance.

The framework allows for easy creation of custom tools by:
- Inheriting from `BaseAction`
- Implementing the `run` method
- Using the `@tool_api` decorator

Example implementations include weather query tools and multi-agent blog writing systems.

Sources: [docs/L2/Agent/readme.md:69-94](), [docs/L2/Agent/readme.md:438-607](), [docs/L2/Agent/readme.md:622-882]()

#### Other Core Components

- **LlamaIndex RAG**: Implementation of Retrieval-Augmented Generation for enhancing LLM responses with external knowledge sources.

- **XTuner Fine-tuning**: Tools and workflows for efficiently fine-tuning InternLM models for specific tasks and custom assistants.

- **Model Evaluation**: Frameworks for evaluating language model performance using standardized benchmarks.

- **LMDeploy**: Toolkit for optimizing and deploying language models efficiently.

- **InternVL Multimodal**: Multimodal capabilities combining vision and language understanding.

- **MindSearch**: AI-powered search engine implementation based on InternLM models.

## Development Environment

The repository supports multiple development environment options:

```mermaid
flowchart TD
    Dev["Development Environment"] --> IS["InternStudio Platform"]
    Dev --> Local["Local Development"]
    
    IS --> SSH["SSH Connection"]
    IS --> WebIDE["Web IDE Interface"]
    IS --> Storage["/root Persistent Storage"]
    
    Local --> ModelHubs["Model Hub Access"]
    ModelHubs --> HF["Hugging Face"]
    ModelHubs --> MS["ModelScope/魔搭"]
    ModelHubs --> ML["Modelers/魔乐"]
    ModelHubs --> WM["WiseModel/始智"]
    
    Dev --> PyEnv["Python Environment"]
    PyEnv --> Conda["Conda Management"]
    PyEnv --> Pip["Package Installation"]
    
    Dev --> GitFlow["Git Workflow"]
```

Sources: [README.md:16-21](), [docs/L2/Agent/readme.md:114-149]()

### InternStudio Platform

A cloud-based development platform with GPU resources specifically designed for the tutorial, including:
- SSH access
- Web-based IDE
- Persistent storage
- Pre-configured environments

### Local Development

Alternative setup for running the tutorials locally, with detailed instructions for Python environment configuration, package installation, and source code access.

### Model Hub Access

The repository provides guidance for accessing models from multiple repositories including Hugging Face, ModelScope (魔搭), Modelers (魔乐), and WiseModel (始智).

## Community Engagement

The repository includes a "书生共学计划" (co-learning plan) that incentivizes sharing the camp with others:

| Achievement | Reward |
|-------------|--------|
| Inviting 1 participant | 50 算力点 |
| Inviting 3 participants | 24GB A100 GPU access + 80GB storage |
| Inviting 6 participants | 40GB A100 GPU access + 120GB storage |
| Inviting 16 participants | 80GB A100 GPU access + 200GB storage |

This creates a community-driven expansion of the learning ecosystem.

Sources: [README.md:62-91]()

## Conclusion

The InternLM Tutorial repository provides a comprehensive educational framework for learning about large language models, with a focus on hands-on, practical learning through defined challenges and real-world applications. For detailed information about specific components, please refer to their respective wiki pages in the InternLM Camp Educational Framework ([Page #2](#2)) and its subpages.

---

# Page: InternLM Camp Educational Framework

# InternLM Camp Educational Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/.gitkeep](configs/.gitkeep)
- [data/.gitkeep](data/.gitkeep)
- [docs/.gitkeep](docs/.gitkeep)
- [docs/EasterEgg/.gitkeep](docs/EasterEgg/.gitkeep)
- [docs/L0/.gitkeep](docs/L0/.gitkeep)
- [docs/L1/.gitkeep](docs/L1/.gitkeep)
- [docs/L2/.gitkeep](docs/L2/.gitkeep)
- [docs/L2/Agent/readme.md](docs/L2/Agent/readme.md)
- [docs/L2/Agent/task.md](docs/L2/Agent/task.md)
- [tools/.gitkeep](tools/.gitkeep)

</details>



The InternLM Camp Educational Framework is a comprehensive structured learning path designed to guide participants through mastering large language models (LLMs) and multimodal models within the InternLM ecosystem. The framework provides a gamified approach to learning with progressive difficulty levels, hands-on challenges, practical tasks, and incentive mechanisms to encourage completion and knowledge sharing.

For information about the specific implementations of technologies, see the specialized wiki pages for each technology, such as [Lagent Multi-Agent System](#2.3.1), [LlamaIndex RAG Implementation](#2.2.2), or [XTuner Fine-tuning](#2.2.3).

## Framework Structure

The InternLM Camp is organized into three primary challenge levels of increasing complexity, plus a bonus "Easter Egg Island" for additional content:

```mermaid
graph TD
    Camp["InternLM Camp"] --> L0["L0: Fundamentals"]
    Camp --> L1["L1: Basic Applications"]
    Camp --> L2["L2: Advanced Applications"]
    Camp --> EE["Easter Egg Island"]
    
    L0 --> L0_G["Git Fundamentals"]
    L0 --> L0_L["Linux Basics"]
    L0 --> L0_P["Python Environment"]
    L0 --> L0_M["Model Hub Access"]
    
    L1 --> L1_TC["InternLM Tool Chain"]
    L1 --> L1_MM["Multimodal Dialogue & AI Search"]
    L1 --> L1_PE["Prompt Engineering"]
    L1 --> L1_RAG["LlamaIndex RAG"]
    L1 --> L1_FT["XTuner Fine-tuning"]
    L1 --> L1_EV["Model Evaluation"]
    
    L2 --> L2_CE["Capability Exploration"]
    L2 --> L2_MA["Lagent Multi-Agent"]
    L2 --> L2_DE["LMDeploy Advanced"]
    L2 --> L2_MO["InternVL Deployment"]
    L2 --> L2_KB["Huixiangdou Knowledge Base"]
    L2 --> L2_SE["MindSearch Engine"]
    
    EE --> EE_WA["InternLM+WasmEdge Deployment"]
```

Sources: [README.md:9-47]()

## Repository Organization

The camp content is organized in the GitHub repository with a structure that mirrors the educational framework:

```mermaid
graph TD
    subgraph "Educational Framework"
        Camp["InternLM Camp"]
        L0["L0: Fundamentals"]
        L1["L1: Basic Applications"]
        L2["L2: Advanced Applications"]
        EE["Easter Egg Island"]
    end
    
    subgraph "Repository Structure"
        Repo["Tutorial Repository"]
        Docs["docs Directory"]
        Tools["tools Directory"]
        Configs["configs Directory"]
        Data["data Directory"]
    end
    
    Camp --> Repo
    
    Repo --> Docs
    Repo --> Tools
    Repo --> Configs
    Repo --> Data
    
    Docs --> L0_Dir["docs/L0/"]
    Docs --> L1_Dir["docs/L1/"]
    Docs --> L2_Dir["docs/L2/"]
    Docs --> EE_Dir["docs/EasterEgg/"]
    
    L0 --> L0_Dir
    L1 --> L1_Dir
    L2 --> L2_Dir
    EE --> EE_Dir
    
    L0_Dir --> Git_Dir["docs/L0/git/"]
    L0_Dir --> Linux_Dir["docs/L0/linux/"]
    L0_Dir --> Python_Dir["docs/L0/Python/"]
    L0_Dir --> Maas_Dir["docs/L0/maas/"]
    
    L1_Dir --> Intro_Dir["docs/L1/InternIntro/"]
    L1_Dir --> Prompt_Dir["docs/L1/Prompt/"]
    L1_Dir --> Llama_Dir["docs/L1/LlamaIndex/"]
    L1_Dir --> XTuner_Dir["docs/L1/XTuner/"]
    L1_Dir --> Eval_Dir["docs/L1/Evaluation/"]
    
    L2_Dir --> Agent_Dir["docs/L2/Agent/"]
    L2_Dir --> Deploy_Dir["docs/L2/LMDeploy/"]
    L2_Dir --> VL_Dir["docs/L2/InternVL/"]
    L2_Dir --> HXD_Dir["docs/L2/huixiangdou/"]
    L2_Dir --> MS_Dir["docs/L2/MindSearch/"]
```

Sources: [docs/L0/.gitkeep](), [docs/L1/.gitkeep](), [docs/L2/.gitkeep](), [docs/EasterEgg/.gitkeep](), [tools/.gitkeep](), [configs/.gitkeep](), [data/.gitkeep]()

## Challenge Levels

### L0: Fundamental Tools

The entry level focuses on establishing essential technical prerequisites required for AI development with InternLM:

| Challenge | Description | Key Technologies | Incentive |
|-----------|-------------|------------------|-----------|
| Linux Basics | Environment setup and commands | SSH, terminal operations | 50元算力点 |
| Python Environment | Package management and setup | Conda, pip, virtual environments | 50元算力点 |
| Git Fundamentals | Version control workflow | Git, GitHub collaboration | 50元算力点 |
| Model Hub Access | Working with model repositories | Hugging Face, ModelScope, Modelers | 50元算力点 |

Each L0 challenge comes with a task document (`task.md`) and supporting documentation to guide participants through the required skills.

Sources: [README.md:14-21]()

### L1: Basic Applications

This level introduces participants to fundamental applications and techniques for working with LLMs:

| Challenge | Description | Key Technologies | Incentive |
|-----------|-------------|------------------|-----------|
| InternLM Tool Chain | Overview of ecosystem | InternLM framework components | 100元算力点 |
| Multimodal Dialogue and AI Search | Using InternLM products | 书生·浦语 dialogue systems, AI search | 100元算力点 |
| Prompt Engineering | Advanced prompting techniques | LangGPT, structured prompts | 100元算力点 |
| RAG Implementation | Retrieval-augmented generation | LlamaIndex, document indexing | 100元算力点 |
| XTuner Fine-tuning | Model customization | Parameter-efficient fine-tuning | 100元算力点 |
| Model Evaluation | Performance assessment | OpenCompass benchmarks | 100元算力点 |

Sources: [README.md:24-34]()

### L2: Advanced Applications

This level focuses on complex implementations and deployments for advanced users:

| Challenge | Description | Key Technologies | Incentive |
|-----------|-------------|------------------|-----------|
| Capability Exploration | Testing model boundaries | Advanced use cases | 100元算力点 |
| Multi-Agent Systems | Building agent frameworks | Lagent, agent architecture | 100元算力点 |
| Model Deployment | Optimization for production | LMDeploy, quantization | 100元算力点 |
| Multimodal Models | Visual-language models | InternVL, multimodal fine-tuning | 100元算力点 |
| Knowledge Base Q&A | Enterprise solutions | Huixiangdou framework | 100元算力点 |
| Search Engine | AI-powered search | MindSearch implementation | 100元算力点 |

Sources: [README.md:38-47]()

### Easter Egg Island

Bonus content focused on specialized deployments:

| Challenge | Description | Key Technologies |
|-----------|-------------|------------------|
| WasmEdge Agents | WebAssembly deployment | InternLM, WasmEdge |

Sources: [README.md:49-53]()

## Challenge Workflow Pattern

Each challenge in the InternLM Camp follows a consistent structure to ensure a comprehensive learning experience:

```mermaid
flowchart TD
    Task["Challenge Task Document"]
    Docs["Supporting Documentation"]
    Video["Tutorial Video"]
    
    Task --> Implement["Implement Solution"]
    Docs --> Implement
    Video --> Implement
    
    Implement --> Submit["Submit Solution"]
    Submit --> Review["Review & Verification"]
    Review --> Points["Receive Incentive Points"]
```

A typical challenge directory contains:
- `task.md`: Specific challenge requirements and submission instructions
- Additional documentation files: Technical details and implementation guides
- Links to video tutorials hosted on platforms like Bilibili

Sources: [docs/L2/Agent/task.md:1-15]()

## Certification and Incentives

### Point System

The InternLM Camp uses a point-based incentive system to promote progression:

- **L0 Challenges**: 50元算力点 per challenge
- **L1 Challenges**: 100元算力点 per challenge
- **L2 Challenges**: 100元算力点 per challenge

These computational resource points can be used within the InternStudio platform for model training and experimentation.

### Certification

Participants who complete all challenges in the Advanced level (L2) receive a formal completion certificate, recognizing their proficiency with the InternLM ecosystem.

Sources: [README.md:55-59]()

## Co-Learning Program

The "书生共学计划" (Scholar Co-Learning Plan) encourages community building and knowledge sharing:

| Referral Tier | Reward |
|---------------|--------|
| 1 referral | 50 points (算力点) |
| 3 referrals | 24GB A100 GPU access and 80GB storage |
| 6 referrals | 40GB A100 GPU access and 120GB storage |
| 16 referrals | 80GB A100 GPU access and 200GB storage |

Each participant receives a personalized poster to share with others, helping to expand the community while providing additional computational resources to active participants.

Sources: [README.md:62-91]()

## Example Challenge: Lagent Multi-Agent System

To illustrate the challenge structure, let's examine the Lagent Multi-Agent challenge from the L2 level:

```mermaid
graph TD
    Task["Lagent Multi-Agent Task"] --> Requirements["Task Requirements:
    1. Reproduce Agent Implementation
    2. Reproduce Multi-Agent Blog System
    3. Deploy to Hugging Face/ModelScope"]
    
    Requirements --> Materials["Learning Materials:
    - Documentation
    - Screenshots
    - Source Code"]
    
    Materials --> Submission["Submit completed task 
    to questionnaire form"]
    
    Submission --> Reward["Receive 100元算力点"]
```

This challenge requires participants to:
1. Use the Lagent framework to implement custom agents
2. Build a multi-agent blogging system
3. Deploy the solution to a model hosting platform

The task includes detailed documentation about agent concepts, implementation details, and step-by-step instructions with code examples.

Sources: [docs/L2/Agent/task.md:1-15](), [docs/L2/Agent/readme.md:1-443]()

The InternLM Camp Educational Framework provides a comprehensive, structured approach to learning advanced AI technologies with practical, hands-on challenges and clear incentives for progression.

---

# Page: L0: Fundamental Tools

# L0: Fundamental Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/EasterEgg/.gitkeep](docs/EasterEgg/.gitkeep)
- [docs/L0/.gitkeep](docs/L0/.gitkeep)
- [docs/L1/.gitkeep](docs/L1/.gitkeep)
- [docs/L2/.gitkeep](docs/L2/.gitkeep)
- [docs/L2/Agent/readme.md](docs/L2/Agent/readme.md)
- [docs/L2/Agent/task.md](docs/L2/Agent/task.md)

</details>



## Purpose and Scope

This document provides an overview of the foundational tools and environments required to effectively work with the InternLM ecosystem. L0 represents the entry-level challenge set in the InternLM Camp Educational Framework, focusing on establishing the core technical skills necessary before progressing to building AI applications in subsequent levels.

The fundamental tools covered in this document serve as the prerequisite knowledge for accessing, developing, and deploying AI models in the InternLM ecosystem. For information about basic applications built with these tools, see [L1: Basic Applications](#2.2). For advanced applications, see [L2: Advanced Applications](#2.3).

Sources: [README.md:14-21]()

## Overview of Fundamental Tools

L0 consists of four essential components that form the foundation of the InternLM development environment:

```mermaid
flowchart TD
    L0["L0: Fundamental Tools"]
    L0 --> Linux["Linux Basics in InternStudio"]
    L0 --> Python["Python Environment Setup"]
    L0 --> Git["Git Version Control"]
    L0 --> ModelHubs["Model Hub Access"]
    
    Linux --> SSH["SSH Connections"]
    Linux --> PortMapping["Port Mapping"]
    Linux --> StorageManagement["Persistent Storage"]
    
    Python --> Conda["Conda Environment Management"]
    Python --> Pip["Package Installation"]
    Python --> VSCode["VSCode Debugging"]
    
    Git --> GitWorkflow["Fork-Branch-PR Workflow"]
    Git --> GitCommands["Basic Git Commands"]
    
    ModelHubs --> HF["Hugging Face"]
    ModelHubs --> ModelScope["ModelScope/魔搭"]
    ModelHubs --> Modelers["Modelers/魔乐"]
    ModelHubs --> WiseModel["WiseModel/始智"]
```

Each component is designed to provide specific capabilities required for working with AI models:

| Component | Purpose | Key Skills |
|-----------|---------|------------|
| Linux Basics | Provide command-line proficiency for the development environment | Terminal commands, SSH, file management |
| Python Environment | Enable installation and management of AI libraries | Conda, Pip, virtual environments |
| Git Fundamentals | Facilitate collaborative development and version control | Forking, branching, committing, pull requests |
| Model Hub Access | Allow retrieval of pre-trained models | Using Hugging Face, ModelScope, and other repositories |

Sources: [README.md:14-21]()

## Development Environment Architecture

The InternLM Tutorial leverages the InternStudio platform as the primary development environment, providing access to computational resources and persistent storage.

```mermaid
flowchart TD
    subgraph "Development Environment"
        InternStudio["InternStudio Platform"]
        LocalMachine["Local Machine"]
    end
    
    subgraph "InternStudio Components"
        Compute["GPU Compute Resources"]
        Storage["Persistent Storage (/root)"]
        WebIDE["Web-based IDE"]
    end
    
    subgraph "Connection Methods"
        SSH["SSH Connection"]
        PortMapping["Port Mapping"]
        WebAccess["Direct Web Access"]
    end
    
    subgraph "Development Tools"
        VSCode["VSCode Remote-SSH"]
        Terminal["Command Line Terminal"]
        Jupyter["Jupyter Notebooks"]
    end
    
    InternStudio --> Compute
    InternStudio --> Storage
    InternStudio --> WebIDE
    
    LocalMachine -- "SSH Access" --> SSH
    SSH --> VSCode
    SSH --> Terminal
    
    LocalMachine -- "Port Forwarding" --> PortMapping
    PortMapping --> Jupyter
    
    WebIDE --> WebAccess
```

The development environment provides GPU compute resources for model training and inference, persistent storage for saving models and code, and various access methods including SSH and web-based IDE.

Sources: [docs/L2/Agent/readme.md:118-127]()

## Linux Basics and InternStudio Environment

### InternStudio Platform

InternStudio serves as the cloud-based development platform for the InternLM Tutorial, providing GPU resources and a persistent development environment. Users select GPU resources (such as A100) and a compatible CUDA version to set up their environment.

### SSH Connections and Port Mapping

Connecting to the InternStudio environment requires SSH, with port mapping to access web services running on the development machine:

```mermaid
sequenceDiagram
    participant "Local Machine" as Local
    participant "SSH Tunnel" as SSH
    participant "InternStudio Server" as Server
    participant "Web Applications" as Web
    
    Local->>SSH: "ssh -CNg -L local_port:127.0.0.1:remote_port user@host -p port"
    SSH->>Server: "Establish secure connection"
    Local->>Local: "Open browser to localhost:local_port"
    Local->>SSH: "Request through tunnel"
    SSH->>Server: "Forward request to remote_port"
    Server->>Web: "Process request"
    Web->>Server: "Return response"
    Server->>SSH: "Forward response"
    SSH->>Local: "Display in browser"
```

This setup allows running applications like Streamlit, Jupyter, or other web services on the remote server while accessing them from the local machine's browser.

Sources: [docs/L2/Agent/readme.md:396-401]()

## Python Environment Setup

Python environment management is critical for maintaining compatibility between different AI libraries and frameworks. The L0 level covers the essential skills for creating and managing isolated Python environments.

### Conda Environment Management

```mermaid
flowchart TD
    Conda["Conda Environment Manager"]
    CreateEnv["Create Environment:\nconda create -n env_name python=3.x -y"]
    ActivateEnv["Activate Environment:\nconda activate env_name"]
    InstallPackages["Install Packages:\nconda install package_name"]
    
    Conda --> CreateEnv
    CreateEnv --> ActivateEnv
    ActivateEnv --> InstallPackages
```

Conda provides isolation, dependency management, and reproducible environments for AI development. The tutorial recommends specific environments for different parts of the InternLM ecosystem.

### Package Installation

Python packages for AI development are installed using both Conda and Pip:

```python
# Example package installation for Lagent
conda install pytorch==2.1.2 torchvision==0.16.2 torchaudio==2.1.2 pytorch-cuda=12.1 -c pytorch -c nvidia -y
pip install termcolor==2.4.0
pip install streamlit==1.39.0
pip install class_registry==2.1.2
pip install datasets==3.1.0
```

This approach ensures compatibility between packages and leverages both package managers' strengths.

Sources: [docs/L2/Agent/readme.md:132-144]()

## Git Fundamentals

Git version control is essential for collaborative development and managing code changes. The L0 level introduces the basic Git workflow and commands.

### Git Workflow

```mermaid
flowchart LR
    subgraph "GitHub/GitLab"
        UpstreamRepo["Upstream Repository\n(InternLM/Tutorial)"]
        ForkedRepo["Forked Repository\n(user/Tutorial)"]
    end
    
    subgraph "Local Environment"
        LocalRepo["Local Repository"]
        WorkingDir["Working Directory"]
        StagingArea["Staging Area"]
    end
    
    UpstreamRepo -- "Fork" --> ForkedRepo
    ForkedRepo -- "git clone" --> LocalRepo
    LocalRepo -- "git checkout -b" --> BranchCreate["Create Feature Branch"]
    BranchCreate --> WorkingDir
    WorkingDir -- "git add" --> StagingArea
    StagingArea -- "git commit" --> LocalRepo
    LocalRepo -- "git push" --> ForkedRepo
    ForkedRepo -- "Create Pull Request" --> UpstreamRepo
```

The typical workflow involves:
1. Forking the repository
2. Cloning the fork to a local machine
3. Creating a branch for specific changes
4. Making changes and committing them
5. Pushing changes to the fork
6. Creating a pull request to the upstream repository

Sources: [docs/L2/Agent/readme.md:160-161]()

## Model Hub Access

### Model Repositories Architecture

The InternLM ecosystem integrates with multiple model repositories to provide access to a wide range of pre-trained models.

```mermaid
flowchart TD
    subgraph "Model Hub Access Layer"
        HF["Hugging Face Hub"]
        MS["ModelScope/魔搭"]
        ML["Modelers/魔乐"]
        WM["WiseModel/始智"]
    end
    
    subgraph "Authentication Methods"
        APITokens["API Tokens"]
        Cookies["Cookie-based Authentication"]
        DownloadUtils["Download Utilities"]
    end
    
    subgraph "Model Categories"
        LLMs["Large Language Models"]
        VLMs["Visual Language Models"]
        FineTuned["Fine-tuned Variants"]
    end
    
    User["Developer"] --> APITokens
    User --> Cookies
    
    APITokens --> HF
    APITokens --> MS
    Cookies --> ML
    Cookies --> WM
    
    HF --> LLMs
    HF --> VLMs
    MS --> LLMs
    MS --> FineTuned
    ML --> LLMs
    WM --> LLMs
    
    LLMs -- "Example: InternLM2.5" --> Applications["AI Applications"]
    VLMs -- "Example: InternVL" --> Applications
```

This architecture enables seamless access to various model repositories, each providing different models and capabilities for AI development.

### Accessing Models

The tutorial covers how to authenticate with different model hubs and download models for local use:

```python
# Example for Hugging Face access
from huggingface_hub import login
login(token="your_token_here")

# Example for downloading models
from transformers import AutoTokenizer, AutoModel
tokenizer = AutoTokenizer.from_pretrained("internlm/internlm2.5-7b-chat")
model = AutoModel.from_pretrained("internlm/internlm2.5-7b-chat")
```

Each model repository requires specific authentication methods and provides different interfaces for model access.

Sources: [docs/L2/Agent/readme.md:454-467]()

## Integration with Advanced Components

The fundamental tools in L0 provide the foundation for working with more advanced components in the InternLM ecosystem:

```mermaid
flowchart TD
    subgraph "L0: Fundamental Tools"
        Git["Git Version Control"]
        Linux["Linux & InternStudio"]
        Python["Python Environment"]
        ModelHubs["Model Hub Access"]
    end
    
    subgraph "L1: Basic Applications"
        RAG["LlamaIndex RAG"]
        XTuner["XTuner Fine-tuning"]
        Prompt["Prompt Engineering"]
        Eval["Model Evaluation"]
    end
    
    subgraph "L2: Advanced Applications"
        Agent["Lagent Multi-Agent System"]
        Deploy["LMDeploy"]
        MultiModal["InternVL Applications"]
        Search["MindSearch"]
    end
    
    Git --> L1Connection1["Version Control for Applications"]
    Linux --> L1Connection2["Execution Environment"]
    Python --> L1Connection3["Library Dependencies"]
    ModelHubs --> L1Connection4["Model Access"]
    
    L1Connection1 --> RAG
    L1Connection1 --> XTuner
    L1Connection1 --> Prompt
    L1Connection1 --> Eval
    
    L1Connection2 --> RAG
    L1Connection2 --> XTuner
    L1Connection2 --> Prompt
    L1Connection2 --> Eval
    
    L1Connection3 --> RAG
    L1Connection3 --> XTuner
    L1Connection3 --> Prompt
    L1Connection3 --> Eval
    
    L1Connection4 --> RAG
    L1Connection4 --> XTuner
    L1Connection4 --> Prompt
    L1Connection4 --> Eval
    
    RAG --> Agent
    XTuner --> MultiModal
    Eval --> Deploy
    Prompt --> Search
```

Mastering the fundamental tools in L0 enables progression through the InternLM Camp Educational Framework, building increasingly sophisticated AI applications.

Sources: [README.md:14-46]()

## Conclusion

The L0: Fundamental Tools level establishes the essential skills and environment setup required for developing AI applications with the InternLM ecosystem. By mastering Linux basics, Python environment management, Git version control, and model hub access, users gain the foundation needed to progress to more advanced levels involving model fine-tuning, deployment, and application development.

Each component provides specific capabilities that will be leveraged throughout the InternLM Camp Educational Framework, enabling a structured learning path from fundamental tools to sophisticated AI systems.

Sources: [README.md:14-21]()

---

# Page: Git Fundamentals

# Git Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L0/git/readme.md](docs/L0/git/readme.md)
- [docs/L0/git/task.md](docs/L0/git/task.md)

</details>



## Purpose and Scope

This document covers the fundamental concepts of Git version control, its core functionality, and practical workflows for the InternLM Tutorial repository. It provides essential knowledge required to complete the L0 Git challenge tasks. For information about Python environment setup, see [Python Environment Setup](#2.1.3), and for InternStudio environment details, see [Linux and InternStudio Environment](#2.1.2).

Sources: [docs/L0/git/readme.md:1-4]()

## What is Git?

Git is an open-source distributed version control system designed to handle projects of all sizes with speed and efficiency. It was created to address common collaboration challenges in software development:

- Traditional methods like file compression and sharing via email, cloud storage, or messaging apps suffer from:
  - Low efficiency due to manual transfer processes
  - Inability to track history and changes
  - Limited support for collaborative development

Git solves these problems by providing:
- Multi-user simultaneous development support
- Network-based synchronization of project progress
- Differential, incremental code updates to reduce bandwidth usage
- Historical tracking for easy version management and rollback

Sources: [docs/L0/git/readme.md:31-49]()

## Git Core Concepts

### Basic Structure

```mermaid
flowchart LR
    WD["Working Directory"] --"git add"--> SA["Staging Area"]
    SA --"git commit"--> LR["Local Repository"]
    LR --"git push"--> RR["Remote Repository"]
    RR --"git pull"--> WD
    RR --"git fetch"--> LR
```

Git divides your project environment into three main areas:

| Area | Description |
|------|-------------|
| Working Directory | The folder where you edit and work on your files |
| Staging Area | A temporary area where changes are prepared for commitment |
| Repository | The .git directory that stores your project history and metadata |

Sources: [docs/L0/git/readme.md:55-64]()

### File Status Types

```mermaid
stateDiagram-v2
    [*] --> "Untracked"
    "Untracked" --> "Staged": git add
    "Staged" --> "Unmodified": git commit
    "Unmodified" --> "Modified": edit file
    "Modified" --> "Staged": git add
    "Unmodified" --> "Untracked": git rm
```

Files in your Git repository can have the following states:

| Status | Description |
|--------|-------------|
| Untracked | New files not yet tracked by Git |
| Unmodified | Files tracked by Git with no changes since last commit |
| Modified | Files tracked by Git with changes since last commit |
| Staged | Files ready to be included in the next commit |

Sources: [docs/L0/git/readme.md:66-77]()

### Branches

Branches are a core feature of Git that allow for parallel development work. They enable:

- Creating separate lines of development
- Working on features without affecting the main codebase
- Experimental changes that can be easily merged or discarded
- Collaborative workflows among team members

Sources: [docs/L0/git/readme.md:80-83]()

## Git Core Functionality

Git provides several key capabilities that make it essential for modern software development:

### Code History Tracking

Git records every code commit, allowing users to review project history and understand development details at each stage.

### Team Collaboration

Git supports multiple people working on the same project simultaneously through branching, merging, and version control features that ensure efficient integration of code.

### Change Review

Git enables developers to review specific code changes, tracking who made what modifications and when, which is critical for code review and quality control.

Sources: [docs/L0/git/readme.md:87-98]()

### Implementation Mechanisms

| Feature | Description |
|---------|-------------|
| Distributed Architecture | Unlike centralized systems, Git stores a complete copy of the code repository on each developer's machine, including full history, enhancing data security and access efficiency |
| Branch Management | Git provides flexible branch management, allowing seamless switching between development lines and independent feature development |
| Snapshot System | Git stores snapshots of the entire project rather than just differences, linking to previous file snapshots when files haven't changed |

Sources: [docs/L0/git/readme.md:100-107]()

## Git Platforms

Several platforms provide Git repository hosting services with additional features:

```mermaid
graph TD
    Git["Git Version Control"] --> GH["GitHub"]
    Git --> GL["GitLab"]
    Git --> GE["Gitee"]
    
    subgraph "Platform Features"
        GH --> GH_F["Code Hosting<br/>Project Management<br/>Open Source Community"]
        GL --> GL_F["Self-hosted Option<br/>DevOps Toolchain<br/>CI/CD"]
        GE --> GE_F["Domestic Platform<br/>Fast Access in China<br/>Chinese UI"]
    end
```

### GitHub
The world's largest code hosting platform with a rich ecosystem of open-source projects and developer communities. It provides version control, project management, and collaborative development features.

### GitLab
A self-hosted or cloud-based platform offering a complete DevOps toolchain, including code hosting, continuous integration/deployment (CI/CD), and issue tracking.

### Gitee
A domestic Chinese code hosting platform providing code hosting, project management, and collaborative development features, with faster access speeds for users in China.

Sources: [docs/L0/git/readme.md:108-120]()

## Setting Up Git

### Installation

Different operating systems have different installation methods:

#### Windows
1. Download and install from [Git's official website](https://git-scm.com/download/win)
2. Follow the installation wizard (default settings are usually sufficient)
3. Verify installation by running `git --version` in Command Prompt

#### Linux
Run the following commands in terminal:
```bash
sudo apt-get install git
sudo apt-get update
sudo apt-get upgrade
```
Verify with `git --version`

Sources: [docs/L0/git/readme.md:123-137]()

### Configuration

Git configuration can be applied at global (all repositories) or local (specific repository) levels:

#### Global Configuration
```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

#### Local Repository Configuration
```bash
git config --local user.name "Your Name"
git config --local user.email "your.email@example.com"
```

#### Verifying Configuration
Check your settings with:
```bash
git config --global --list  # Global settings
git config --local --list   # Repository-specific settings
git config user.name        # Check specific setting
git config user.email
```

#### Credential Storage
To avoid repeatedly entering credentials:
```bash
git config --global credential.helper store
```
Note: This stores credentials in plaintext, so consider security implications.

Sources: [docs/L0/git/readme.md:139-193]()

## Common Git Operations

### Git Four-Step Workflow

```mermaid
flowchart LR
    A["Add<br/>(git add)"] --> C["Commit<br/>(git commit)"]
    C --> P1["Pull<br/>(git pull)"]
    P1 --> P2["Push<br/>(git push)"]
```

The core Git workflow consists of four essential commands:

1. **Add** (`git add <file>` or `git add .`)
   - Adds modified files to the staging area
   - Prepares files for commitment
   - Allows selective inclusion of changes

2. **Commit** (`git commit -m 'message'`)
   - Records staged changes to the local repository
   - Creates a snapshot with a descriptive message
   - Documents the purpose of changes

3. **Pull** (`git pull`)
   - Fetches changes from the remote repository
   - Merges them into your current branch
   - Ensures you're working with the latest code

4. **Push** (`git push`)
   - Sends your committed changes to the remote repository
   - Makes your work available to team members
   - Shares your contributions with the project

Sources: [docs/L0/git/readme.md:207-231]()

### Common Git Commands

The following tables list frequently used Git commands:

#### Basic Commands

| Command | Description |
|---------|-------------|
| `git config` | Configure user information and preferences |
| `git init` | Initialize a new Git repository |
| `git clone` | Clone a remote repository to local machine |
| `git status` | Show repository status and changed files |
| `git add` | Add file changes to the staging area |
| `git commit` | Commit staged changes to repository |
| `git branch` | List, create, or delete branches |
| `git checkout` | Switch branches or restore files |
| `git merge` | Merge two or more development histories |
| `git pull` | Fetch and merge changes from remote |
| `git push` | Update remote repository with local changes |
| `git remote` | Manage tracked remote repositories |
| `git fetch` | Download data from remote without merging |

#### Advanced Commands

| Command | Description |
|---------|-------------|
| `git stash` | Temporarily save changes to switch branches |
| `git cherry-pick` | Apply a specific commit to the current branch |
| `git rebase` | Move commits from one branch to another |
| `git reset` | Reset HEAD to a specific state |
| `git revert` | Create a new commit that undoes previous changes |
| `git mv` | Move or rename files while updating Git index |
| `git rm` | Remove files from working directory and index |

Each command has specific options and parameters. For detailed usage information, use the help option: `git command -h` (e.g., `git pull -h`).

Sources: [docs/L0/git/readme.md:234-333]()

## InternLM Tutorial Git Workflow

```mermaid
flowchart TD
    A["Fork Repository<br/>on GitHub"] --> B["Clone to<br/>Local Machine"]
    B --> C["Create New<br/>Branch"]
    C --> D["Make Changes"]
    D --> E["Add and Commit<br/>Changes"]
    E --> F["Push to<br/>Your Fork"]
    F --> G["Create<br/>Pull Request"]
    G --> H["Pull Request<br/>Reviewed"]
    H --> I["Merged to<br/>Main Repository"]
```

### Repository Structure

The InternLM Tutorial repository is organized with a specific branch structure:

- `main` - Main development branch
- `camp4` - Branch for the 4th InternLM Camp
- `class` - Branch for class-related materials and submissions

For the Git challenge, you'll be working with the `class` branch and creating your own feature branch.

Sources: [docs/L0/git/readme.md:337-353](), [docs/L0/git/task.md:4-17]()

### Step-by-Step Task Workflow

1. **Fork the Repository**
   - Go to the [InternLM Tutorial repository](https://github.com/InternLM/Tutorial)
   - Click "Fork" to create a copy under your account
   - Ensure you uncheck "Copy the main branch only" to get all branches

2. **Clone Your Fork**
   ```bash
   git clone https://github.com/YOUR-USERNAME/Tutorial.git
   cd Tutorial/
   git branch -a
   git checkout -b class origin/class
   ```

3. **Create Your Feature Branch**
   ```bash
   git checkout -b class_YOUR-UID
   ```
   Replace "YOUR-UID" with your registration ID

4. **Create Self-Introduction File**
   - Create a new file in the `icamp4` directory
   - Name it `YOUR-UID.md` (replace with your actual UID)
   - Add your self-introduction using the template format

5. **Commit Your Changes**
   ```bash
   git add .
   git commit -m "add git_YOUR-UID_introduction"
   ```

6. **Push to Your Fork**
   ```bash
   git push origin class_YOUR-UID
   ```

7. **Create a Pull Request**
   - Go to your fork on GitHub
   - Click "Compare & pull request"
   - Set title to "add git_YOUR-UID_introduction"
   - Submit the pull request to the original repository's `class` branch

Sources: [docs/L0/git/readme.md:389-603]()

## Challenge Tasks

The InternLM Camp Git challenge consists of two required tasks:

### Task 1: Self-Introduction

Submit a self-introduction following these guidelines:
- File should be named `<id>.md`, where `<id>` is your registration UID
- Place the file in the `./icamp4/` directory
- Include a section stating "【大家可以叫我】" (what others can call you)
- Submit via Pull Request to the `class` branch of the repository

### Task 2: Personal Project

Create and maintain a public LLM-related project or notes repository:
- Submit the GitHub repository link with your assignment
- You may use alternative platforms like Gitee if preferred
- Include a hyperlink to the [GitHub repository](https://github.com/InternLM/Tutorial) in your project description
- Optionally register your project for the 4th InternLM Camp project evaluation to unlock additional computing resources

Sources: [docs/L0/git/task.md:1-34]()

## Submission Requirements

Compile all challenge materials into a document and submit via the provided questionnaire link. After instructor review, you'll receive 50 computational points as a reward. If you've applied for the project, contact the InternLM assistant (WeChat ID: InternLM) to apply for additional team project computational resources.

Sources: [docs/L0/git/task.md:30-34]()

---

# Page: Linux and InternStudio Environment

# Linux and InternStudio Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L0/linux/readme.md](docs/L0/linux/readme.md)
- [docs/L0/linux/task.md](docs/L0/linux/task.md)

</details>



This document provides a technical guide to working with Linux in the InternStudio environment, including SSH connections, port mapping, and essential command-line operations. These foundational skills enable effective development when working with large language models in the InternLM ecosystem. For Python environment setup and package management, see [Python Environment Setup](#2.1.3).

## 1. InternStudio Platform Overview

InternStudio is a cloud computing platform designed specifically for AI model development. It provides development machines with pre-configured GPU resources, persistent storage, and multiple interface options.

```mermaid
graph TD
    User["User"] --> UI["InternStudio Web UI"]
    UI --> DevMachine["Development Machine"]
    UI --> CloudDisk["Cloud Storage"]
    DevMachine --> Docker["Docker Container"]
    Docker --> GPU["GPU Resources"]
    Docker --> Libs["Pre-installed Libraries"]
    CloudDisk --> PersistentStorage["/root Directory\n(Persistent Storage)"]
    DevMachine --> Interfaces["Interface Modes"]
    Interfaces --> JupyterLab["JupyterLab"]
    Interfaces --> Terminal["Terminal"]
    Interfaces --> VSCode["Web VSCode"]
```

### 1.1 Creating a Development Machine

To create a development machine:

1. Log in to the InternStudio platform (https://studio.intern-ai.org.cn/)
2. Click "Create Development Machine"
3. Select "Personal Development Machine"
4. Provide a name (e.g., "test")
5. Select CUDA version (e.g., 12.2)
6. Choose resource configuration (e.g., 10%)
7. Set duration as needed

### 1.2 Development Machine Interface Modes

The platform offers three primary interfaces:

1. **JupyterLab**: Interactive programming environment with integrated terminal
2. **Terminal**: Lightweight command-line interface
3. **VSCode**: Web-based code editor with development tools

Only the `/root` directory provides persistent storage. Files stored elsewhere will be lost when the machine restarts.

Sources: [docs/L0/linux/readme.md:8-65]()

## 2. SSH Remote Connections

SSH (Secure Shell) enables secure remote connections to the development machine through encryption and authentication.

```mermaid
sequenceDiagram
    participant LocalMachine as "Local Machine"
    participant SSHServer as "SSH Server"
    participant DevContainer as "Development Container"
    
    LocalMachine->>SSHServer: Connect to port (e.g., 37367)
    SSHServer->>LocalMachine: Request authentication
    LocalMachine->>SSHServer: Provide password or SSH key
    SSHServer->>LocalMachine: Authentication successful
    SSHServer->>DevContainer: Establish session
    LocalMachine->>DevContainer: Secure shell session established
```

### 2.1 Password-Based Connection

1. Find your SSH connection details on the development machine page
2. Copy the login command (e.g., `ssh -p 37367 root@ssh.intern-ai.org.cn`)
3. Open a terminal on your local machine and paste the command
4. Enter the provided password when prompted

### 2.2 SSH Key-Based Connection (Passwordless)

For more convenient access without repeatedly entering passwords:

1. Generate an SSH key pair:
   ```
   ssh-keygen -t rsa
   ```
2. View your public key:
   ```
   # Windows PowerShell
   Get-Content ~/.ssh/id_rsa.pub
   
   # Linux/Mac
   cat ~/.ssh/id_rsa.pub
   ```
3. Add your public key to InternStudio:
   - Navigate to SSH Key configuration in InternStudio
   - Click "Add SSH Public Key"
   - Paste your public key
   - The name will be automatically detected
   - Click "Add Now"

### 2.3 VSCode Remote SSH Connection

For a more integrated development experience:

1. Install the "Remote - SSH" extension in VSCode
2. Click the Remote Explorer icon in the sidebar
3. Add a new SSH connection with your login command
4. Connect to the development machine
5. Choose your workspace folder (typically `/root`)

Sources: [docs/L0/linux/readme.md:65-235]()

## 3. Port Mapping

Port mapping allows you to access services running on the development machine from your local browser, which is essential for web applications and UIs.

```mermaid
graph TD
    SSHCommand["SSH Port Mapping Command"] --> CmdParts["Command Components"]
    
    CmdParts --> SSHBase["ssh -p PORT root@ssh.intern-ai.org.cn"]
    CmdParts --> Flags["-CNg"]
    CmdParts --> Mapping["-L LOCAL_PORT:127.0.0.1:REMOTE_PORT"]
    CmdParts --> Options["-o StrictHostKeyChecking=no"]
    
    Mapping --> LocalPort["Local Port: 7860"]
    Mapping --> RemoteAddr["Remote Address: 127.0.0.1"]
    Mapping --> RemotePort["Remote Port: 7860"]
    
    WebApp["Web Application\n(Gradio, Streamlit, etc.)"] --> RemotePort
    LocalPort --> Browser["Local Browser Access"]
```

### 3.1 SSH Port Mapping Command

The standard format for port mapping:

```
ssh -p 37367 root@ssh.intern-ai.org.cn -CNg -L 7860:127.0.0.1:7860 -o StrictHostKeyChecking=no
```

Parameter explanation:
- `-p 37367`: SSH port number (specific to your development machine)
- `root@ssh.intern-ai.org.cn`: Username and hostname
- `-CNg`: Enables compression (`C`), prevents executing remote commands (`N`), and allows remote hosts to connect (`g`)
- `-L 7860:127.0.0.1:7860`: Maps local port 7860 to remote port 7860
- `-o StrictHostKeyChecking=no`: Disables strict host key checking

### 3.2 VSCode Port Forwarding

VSCode simplifies port mapping when connected via SSH:

1. Open a terminal in VSCode (Ctrl+Shift+~)
2. View the "PORTS" tab in the terminal panel
3. Running services that open ports will be automatically detected
4. Access forwarded ports from your local browser

### 3.3 Port Mapping Example

Example using a simple Gradio application:

1. Create a file named `hello_world.py`:
   ```python
   import gradio as gr
   
   with gr.Blocks() as demo:
       gr.Markdown("# Hello World from InternStudio!")
       
   demo.launch()
   ```

2. Install Gradio: `pip install gradio==4.29.0`
3. Run: `python hello_world.py`
4. Set up port mapping with the SSH command above
5. Access `http://127.0.0.1:7860` in your local browser

Sources: [docs/L0/linux/readme.md:235-370]()

## 4. Essential Linux Commands

Effective use of Linux commands is crucial for development on InternStudio.

```mermaid
graph LR
    LinuxCommands["Linux Commands"] --> FileOps["File Operations"]
    LinuxCommands --> ProcessMgmt["Process Management"]
    LinuxCommands --> Tools["Development Tools"]
    
    FileOps --> Create["touch/mkdir"]
    FileOps --> Navigate["cd/pwd/ls"]
    FileOps --> Modify["cp/mv/ln/rm"]
    FileOps --> View["cat/less/vim"]
    
    ProcessMgmt --> Monitor["ps/top/nvidia-smi"]
    ProcessMgmt --> Control["kill/bg/fg"]
    
    Tools --> TMUX["tmux"]
    Tools --> Grep["grep/find"]
    Tools --> Sed["sed"]
```

### 4.1 File Management Commands

| Command | Purpose | Common Usage |
|---------|---------|-------------|
| `touch` | Create empty files | `touch file.py` |
| `mkdir` | Create directories | `mkdir -p dir1/dir2` |
| `cd` | Change directory | `cd ~` (home), `cd ..` (parent) |
| `pwd` | Print working directory | `pwd` |
| `ls` | List directory contents | `ls -la` (all files with details) |
| `cat` | Display file contents | `cat file.txt` |
| `vim` | Text editor | `vim file.py` |
| `cp` | Copy files/directories | `cp -r source/ dest/` |
| `ln` | Create links | `ln -s /path/to/model model_link` |
| `mv` | Move or rename files | `mv old.txt new.txt` |
| `rm` | Remove files | `rm -rf directory/` |
| `find` | Search for files | `find . -name "*.py"` |

For large model files, use symbolic links instead of copying to save disk space:
```bash
ln -s /share/models/internlm-chat-7b /root/models/internlm-chat-7b
```

### 4.2 Process Management

| Command | Purpose | Example |
|---------|---------|---------|
| `ps` | View running processes | `ps aux | grep python` |
| `top` | Dynamic process monitor | `top` |
| `nvidia-smi` | Monitor GPU usage | `nvidia-smi -l 1` (update every second) |
| `kill` | Terminate processes | `kill -9 PID` (force kill) |

The `nvidia-smi` command is particularly important for monitoring GPU resources during model training and inference:

```
nvidia-smi
```

### 4.3 TMUX (Terminal Multiplexer)

TMUX allows you to run processes that continue even if your SSH connection drops, which is crucial for long-running tasks like model fine-tuning.

Installation:
```bash
apt install tmux
```

Basic TMUX commands:
- Start a session: `tmux`
- Detach session: `Ctrl+b` then `d`
- List sessions: `tmux ls`
- Reattach session: `tmux attach -t 0` (where 0 is session number)

Sources: [docs/L0/linux/readme.md:370-676]()

## 5. Challenge Tasks

The Linux and InternStudio environment challenge includes the following tasks:

| Task | Description | Estimated Time |
|------|-------------|----------------|
| Main task | Complete SSH connection and port mapping to run `hello_world.py` | 10 min |
| Optional task 1 | Practice Linux basic commands on the development machine | 10 min |
| Optional task 2 | Use VSCode for remote connection and create a conda environment | 10 min |

To complete the main task, you'll need to:
1. Create a development machine in InternStudio
2. Establish SSH connection to the machine
3. Set up port mapping to run a web application
4. Capture screenshots of your completed tasks

Sources: [docs/L0/linux/task.md:1-16]()

## 6. Common Issues and Troubleshooting

### 6.1 Resetting a Development Machine Environment

If your development environment becomes corrupted:

1. SSH into the development machine (don't use the web interface)
2. Execute `rm -rf /root` (WARNING: This deletes all your data)
3. Restart the development machine
4. Run `ln -s /share /root/share`

This will restore the default environment, but you'll lose all data in `/root`.

### 6.2 Web UI Loading Issues

If web UIs don't load completely when running through InternStudio's built-in interfaces, use SSH port mapping as described in section 3 to access them from your local browser.

Sources: [docs/L0/linux/readme.md:1070-1080]()

## Summary

This document has covered the essential aspects of working with Linux in the InternStudio environment:

1. Creating and configuring development machines in InternStudio
2. Establishing secure SSH connections
3. Setting up port mapping for web services
4. Using essential Linux commands for file and process management
5. Completing the challenge tasks

These foundational skills are necessary for the subsequent tutorials in the InternLM Training Camp, where you'll work with large language models and their applications.

---

# Page: Python Environment Setup

# Python Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L0/Python/ch6_python_intro.md](docs/L0/Python/ch6_python_intro.md)
- [docs/L0/Python/readme.md](docs/L0/Python/readme.md)
- [docs/L0/Python/task.md](docs/L0/Python/task.md)

</details>



This page provides a comprehensive guide to setting up Python environments for the InternLM Tutorial repository. We'll cover Conda virtual environments, package management with pip, and debugging Python code using VSCode. This foundational knowledge is essential for completing subsequent challenges in the InternLM Camp.

For Linux basics and InternStudio environment setup, see [Linux and InternStudio Environment](#2.1.2). For model hub access instructions, see [Model Hub Access](#2.1.4).

## 1. Conda Virtual Environment Management

Virtual environments are crucial for Python development, allowing you to isolate dependencies for different projects. Conda is a powerful package and environment manager that simplifies this process.

```mermaid
flowchart TD
    subgraph "Python Environment Management"
        CondaEnv["Conda Environment Management"]
        Pip["Package Management (pip)"]
        VSCode["VSCode Integration"]
        Debug["Python Debugging"]
    end

    CondaEnv --> |"create"| NewEnv["New Environment"]
    CondaEnv --> |"activate"| ActiveEnv["Active Environment"]
    CondaEnv --> |"list"| EnvList["Environment List"]
    CondaEnv --> |"remove"| RemoveEnv["Remove Environment"]
    
    Pip --> |"install"| Packages["Python Packages"]
    Pip --> |"install -r"| ReqFile["requirements.txt"]
    Pip --> |"install --target"| CustomDir["Custom Directory"]
    
    ActiveEnv --> Pip
    ActiveEnv --> VSCode
    
    VSCode --> Debug
    Debug --> Breakpoints["Breakpoints"]
    Debug --> StepExec["Step Execution"]
    Debug --> VarInspect["Variable Inspection"]
```

### 1.1 Creating New Environments

To create a new virtual environment with Conda, use the following command:

```
conda create --name myenv python=3.9
```

This creates an environment named `myenv` with Python 3.9. You'll be prompted to confirm the installation, which you can do by typing `y`.

### 1.2 Environment Management Commands

Here are the key commands for managing Conda environments:

| Command | Description |
|---------|-------------|
| `conda activate myenv` | Activate the environment named `myenv` |
| `conda deactivate` | Return to the base environment |
| `conda env list` | View all environments |
| `conda list` | List all packages in the current environment |
| `conda env remove myenv` | Delete the environment named `myenv` |

### 1.3 Installing to Specific Directories

To create an environment in a specific directory (useful for sharing environments):

```
conda create --prefix /root/envs/myenv python=3.9
```

To activate this environment:

```
conda activate /root/envs/myenv
```

This approach allows you to copy the entire environment folder to any machine with Conda installed, making it easy to share environments in local networks or across InternStudio development machines.

Sources: [docs/L0/Python/readme.md:26-69]()

## 2. Package Management with pip

Within Conda environments, pip is used for installing and managing Python packages. Always activate your target environment before using pip.

```mermaid
flowchart TD
    subgraph "Package Installation Workflow"
        ActivateEnv["1. Activate Environment: conda activate myenv"]
        InstallPkg["2. Install Package: pip install <package>"]
        ReqFile["3. Install Requirements: pip install -r requirements.txt"]
        CustomDir["4. Install to Custom Directory: pip install --target /path <package>"]
        ImportPkg["5. Import Package in Python"]
    end
    
    ActivateEnv --> InstallPkg
    ActivateEnv --> ReqFile
    ActivateEnv --> CustomDir
    
    InstallPkg --> ImportPkg
    ReqFile --> ImportPkg
    CustomDir --> SysPath["Add directory to sys.path"]
    SysPath --> ImportPkg
    
    subgraph "Package Installation Locations"
        CondaDir["Conda Environment Directory"]
        UserDir["User-specified Directory"]
    end
    
    InstallPkg --> CondaDir
    ReqFile --> CondaDir
    CustomDir --> UserDir
```

### 2.1 Basic Package Installation

To install packages using pip:

```
pip install <packagename>         # Install a single package
pip install pandas numpy          # Install multiple packages
pip install numpy==2.0            # Install specific version
pip install numpy>=1.19,<2.0      # Install within version range
```

### 2.2 Installing from Requirements Files

Many projects include a `requirements.txt` file listing all required packages:

```
pip install -r requirements.txt
```

### 2.3 Installing to Custom Directories

For shared environments with read-only restrictions, you can install packages to a custom directory:

```
mkdir -p /root/myenvs
pip install <packagename> --target /root/myenvs
```

To use packages installed in a custom directory, add the directory to Python's path in your script:

```python
import sys
your_directory = '/root/myenvs'
if your_directory not in sys.path:
    sys.path.append(your_directory)
# Now you can import packages from this directory
```

Sources: [docs/L0/Python/readme.md:71-134]()

## 3. VSCode Connection to InternStudio

Visual Studio Code (VSCode) provides a powerful environment for Python development with excellent debugging capabilities. You can connect VSCode to InternStudio development machines for remote coding.

### 3.1 Setting Up SSH Connection

1. Install the `Remote-SSH` extension in VSCode
2. Access the Remote Explorer tab
3. Add a new SSH connection using InternStudio's SSH command
4. Enter the SSH password when prompted
5. Choose Linux as the remote platform

After connecting, you should see the SSH connection status in the bottom-left corner of VSCode. Install the Python extension on the remote machine for debugging capabilities.

### 3.2 Selecting Python Interpreter

After creating a Python file, select the appropriate Python interpreter from the bottom-right corner of VSCode. This will display all available Python environments on the development machine.

### 3.3 Opening Terminals

You can open a terminal in VSCode using:
1. Click the terminal icon in the status bar
2. Use the keyboard shortcut Ctrl+` (backtick)

Sources: [docs/L0/Python/readme.md:136-237]()

## 4. Python Debugging with VSCode

Debugging is the process of finding and fixing bugs in your code. VSCode provides excellent tools for Python debugging.

```mermaid
flowchart TD
    subgraph "VSCode Debug Process"
        Configure["1. Configure Debugger"]
        Breakpoint["2. Set Breakpoints"]
        Launch["3. Start Debugging"]
        StepExec["4. Step Through Code"]
        Inspect["5. Inspect Variables"]
        Fix["6. Fix Code & Restart"]
    end
    
    Configure --> Breakpoint
    Breakpoint --> Launch
    Launch --> StepExec
    StepExec --> Inspect
    Inspect --> Fix
    Fix --> |"if needed"| Launch
    
    subgraph "Breakpoint Types"
        RegularBP["Regular Breakpoint"]
        ConditionalBP["Conditional Breakpoint"]
        HitCountBP["Hit Count Breakpoint"]
        LogPointBP["Log Point"]
    end
    
    Breakpoint --> RegularBP
    Breakpoint --> ConditionalBP
    Breakpoint --> HitCountBP
    Breakpoint --> LogPointBP
    
    subgraph "Debug Controls"
        Continue["Continue (F5)"]
        StepOver["Step Over (F10)"]
        StepInto["Step Into (F11)"]
        StepOut["Step Out (Shift+F11)"]
        Restart["Restart"]
        Stop["Stop"]
    end
    
    StepExec --> Continue
    StepExec --> StepOver
    StepExec --> StepInto
    StepExec --> StepOut
    StepExec --> Restart
    StepExec --> Stop
```

### 4.1 Debugging Single Python Files

To debug a Python file:

1. Install the Python extension in VSCode
2. Open your Python file
3. Click on the "Run and Debug" icon in the sidebar
4. Configure debugger for "Python File"
5. Set breakpoints by clicking in the gutter next to line numbers
6. Click the green arrow or press F5 to start debugging
7. When execution pauses at a breakpoint, examine variables in the "Variables" panel
8. Use the debug toolbar to step through code

The debug toolbar provides these controls:
- Continue: Resume execution until the next breakpoint
- Step Over: Execute current line without stepping into functions
- Step Into: Step into function calls
- Step Out: Complete the current function and return to the calling function
- Restart: Restart the debugging session
- Stop: End debugging

### 4.2 Types of Breakpoints

VSCode supports several types of breakpoints:

1. **Regular breakpoints**: Execution pauses unconditionally
2. **Conditional breakpoints**: Execution pauses only when a condition is true
3. **Hit count breakpoints**: Execution pauses after the breakpoint is hit a specified number of times
4. **Log points**: Logs a message to the console without pausing execution

To set a conditional breakpoint, right-click on a regular breakpoint and select the type of condition you want to apply.

### 4.3 Command-Line Debugging

For more complex debugging scenarios involving command-line arguments or multiple files:

1. Configure VSCode for remote debugging by creating a launch configuration
2. Install debugpy: `pip install debugpy`
3. Start the debug server from your terminal:
   ```
   python -m debugpy --listen 5678 --wait-for-client ./myscript.py
   ```
4. Connect VSCode to the debug server by selecting the "Remote Attach" configuration
5. Start debugging in VSCode

For persistent access to this functionality, create a bash alias for the debug command:
```
alias pyd='python -m debugpy --wait-for-client --listen 5678'
```

Then use:
```
pyd ./myscript.py
```

Sources: [docs/L0/Python/readme.md:239-549](), [docs/L0/Python/task.md:19-62]()

## 5. Calling InternLM API

To use the InternLM API in Python applications, you'll need to set up API authentication and integrate with the OpenAI Python SDK.

### 5.1 Getting an API Key

1. Visit the [InternLM API documentation](https://internlm.intern-ai.org.cn/api/document)
2. Log in and navigate to API tokens
3. Create a new API token
4. Save the token securely (it's only shown once)

### 5.2 Using the API

Use the OpenAI Python SDK to call the InternLM API:

```python
from openai import OpenAI
import os

def internlm_gen(prompt, client):
    response = client.chat.completions.create(
        model="internlm2.5-latest",
        messages=[
            {"role": "user", "content": prompt},
        ],
        stream=False
    )
    return response.choices[0].message.content

# Store API key in environment variable (recommended)
api_key = os.getenv('api_key')
client = OpenAI(base_url="https://internlm-chat.intern-ai.org.cn/puyu/api/v1/", api_key=api_key)

prompt = "Hello! Who are you?"
response = internlm_gen(prompt, client)
print(response)
```

To set the API key as an environment variable (recommended for security):
```
export api_key="your_api_token"
```

For permanent configuration, add this to your `~/.bashrc` file.

Sources: [docs/L0/Python/readme.md:550-629]()

## 6. Practical Tasks

To practice these skills, try completing these tasks:

1. Solve [LeetCode 383](https://leetcode.cn/problems/ransom-note/description/) and include your solution in a note
2. Debug a Python script that calls the InternLM API, focusing on identifying issues with the LLM's output format
3. (Optional) Install numpy to a custom directory (`/root/myenvs`) and successfully import it in a new Python file

Sources: [docs/L0/Python/task.md:1-66]()

## Summary

A properly configured Python environment is essential for developing with large language models. This guide covered:

1. Setting up and managing Conda virtual environments
2. Installing packages with pip, including to custom directories
3. Connecting VSCode to remote development machines
4. Debugging Python code with various techniques
5. Calling the InternLM API securely

With these foundations in place, you're now ready to tackle more advanced challenges in the InternLM Camp educational framework.

---

# Page: Model Hub Access

# Model Hub Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L0/maas/readme.md](docs/L0/maas/readme.md)
- [docs/L0/maas/task.md](docs/L0/maas/task.md)

</details>



This technical documentation provides a comprehensive guide for accessing and utilizing various AI model repositories within the InternLM Tutorial ecosystem. The document covers model downloading, uploading, and platform-specific features for Hugging Face, ModelScope (魔搭社区), Modelers (魔乐社区), and WiseModel (始智AI).

For information about Python environment setup required for working with these model repositories, see [Python Environment Setup](#2.1.3).

## Model Hub Ecosystem Overview

```mermaid
graph TD
    DevEnv["Development Environment"] --> ModelHubAccess["Model Hub Access"]
    ModelHubAccess --> HF["HuggingFace"]
    ModelHubAccess --> MS["ModelScope/魔搭"]
    ModelHubAccess --> ML["Modelers/魔乐"]
    ModelHubAccess --> WM["WiseModel/始智"]
    
    HF --> HF_DL["Download Models\n(hf_hub_download)"]
    HF --> HF_UL["Upload Models\n(git-lfs)"]
    HF --> HF_SP["Create Spaces"]
    
    MS --> MS_DL["Download Models\n(modelscope download)"]
    MS --> MS_UL["Upload Models"]
    MS --> MS_DEV["Create Dev Machine"]
    
    ML --> ML_DL["Download Models\n(git-lfs)"]
    ML --> ML_UL["Upload Models"]
    ML --> ML_OMD["Use openMind Library"]
    
    WM --> WM_DL["Download Models\n(git-lfs)"]
    WM --> WM_UL["Upload Models"]
    
    HF_DL --> Local["Local Development"]
    MS_DL --> Local
    ML_DL --> Local
    WM_DL --> Local
```

Sources: [docs/L0/maas/readme.md:14-40](docs/L0/maas/readme.md:14-40), [docs/L0/maas/readme.md:407-425](docs/L0/maas/readme.md:407-425), [docs/L0/maas/readme.md:483-516](docs/L0/maas/readme.md:483-516), [docs/L0/maas/readme.md:520-540](docs/L0/maas/readme.md:520-540)

## Model Access Workflow

```mermaid
flowchart TD
    Start["Start Development"] --> SelectHub["Select Model Repository"]
    SelectHub --> HF_Auth["HuggingFace Authentication\n(huggingface-cli login)"]
    SelectHub --> MS_Auth["ModelScope Authentication"]
    SelectHub --> ML_Auth["Modelers Authentication"]
    SelectHub --> WM_Auth["WiseModel Authentication"]
    
    HF_Auth --> HF_DL["Download via transformers\n(AutoModelForCausalLM.from_pretrained)"]
    HF_Auth --> HF_Hub["Download via Hub\n(hf_hub_download)"]
    
    MS_Auth --> MS_DL["Download via CLI\n(modelscope download)"]
    
    ML_Auth --> ML_Git["Download via Git\n(git clone)"]
    ML_Auth --> ML_OM["Download via openMind\n(AutoModel.from_pretrained)"]
    
    WM_Auth --> WM_Git["Download via Git\n(git clone)"]
    
    HF_DL --> LocalModel["Local Model Files"]
    HF_Hub --> LocalModel
    MS_DL --> LocalModel
    ML_Git --> LocalModel
    ML_OM --> LocalModel
    WM_Git --> LocalModel
    
    LocalModel --> Inference["Model Inference"]
```

Sources: [docs/L0/maas/readme.md:26-67](docs/L0/maas/readme.md:26-67), [docs/L0/maas/readme.md:70-167](docs/L0/maas/readme.md:70-167), [docs/L0/maas/readme.md:426-461](docs/L0/maas/readme.md:426-461), [docs/L0/maas/readme.md:487-510](docs/L0/maas/readme.md:487-510), [docs/L0/maas/readme.md:526-539](docs/L0/maas/readme.md:526-539)

## 1. Hugging Face Platform

Hugging Face is a leading platform for machine learning models, often referred to as the "GitHub of machine learning." It hosts over 100,000 pre-trained models and 10,000 datasets.

### 1.1 Registration and Access

1. Register at https://huggingface.co/
2. Generate an access token for authentication:
   - Go to Settings → Access Tokens
   - Create a new token with "Write" permissions

Sources: [docs/L0/maas/readme.md:14-26](docs/L0/maas/readme.md:14-26), [docs/L0/maas/readme.md:284-326](docs/L0/maas/readme.md:284-326)

### 1.2 Model Downloading

There are several methods to download models from Hugging Face:

#### Using Transformers Library

```python
from transformers import AutoTokenizer, AutoModelForCausalLM

# Download and load the model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("internlm/internlm2_5-1_8b", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("internlm/internlm2_5-1_8b", trust_remote_code=True)

# Generate text
inputs = tokenizer(["A beautiful flower"], return_tensors="pt")
output = model.generate(**inputs, max_length=128, top_p=0.8, temperature=0.8, do_sample=True)
output_text = tokenizer.decode(output[0].tolist(), skip_special_tokens=True)
print(output_text)
```

Sources: [docs/L0/maas/readme.md:136-167](docs/L0/maas/readme.md:136-167)

#### Downloading Specific Files

For large models, downloading only specific files can be more efficient:

```python
import os
from huggingface_hub import hf_hub_download

# Specify model identifier
repo_id = "internlm/internlm2_5-7b"

# Specify files to download
files_to_download = [
    {"filename": "config.json"},
    {"filename": "model.safetensors.index.json"}
]

# Create directory for downloaded files
local_dir = f"{repo_id.split('/')[1]}"
os.makedirs(local_dir, exist_ok=True)

# Download each file
for file_info in files_to_download:
    file_path = hf_hub_download(
        repo_id=repo_id,
        filename=file_info["filename"],
        local_dir=local_dir
    )
    print(f"{file_info['filename']} file downloaded to: {file_path}")
```

Sources: [docs/L0/maas/readme.md:70-108](docs/L0/maas/readme.md:70-108)

### 1.3 Creating Spaces

Hugging Face Spaces allows you to host interactive web applications for your models:

1. Go to https://huggingface.co/spaces
2. Click "Create new Space"
3. Choose a template (e.g., Static, Gradio, Streamlit)
4. Clone the space repository and push your code

```bash
# Clone your space
git clone https://huggingface.co/<your_username>/<space_name>

# Edit files (e.g., index.html)

# Add files, commit and push
git add .
git commit -m "Update space"
git push
```

If you encounter authentication issues, set the remote URL with your token:
```bash
git remote set-url origin https://<user_name>:<token>@huggingface.co/spaces/<user_name>/<space_name>
```

Sources: [docs/L0/maas/readme.md:185-281](docs/L0/maas/readme.md:185-281)

### 1.4 Model Uploading

To upload a model to Hugging Face:

1. Install git-lfs for handling large files:
   ```bash
   git lfs install
   ```

2. Login to Hugging Face CLI:
   ```bash
   huggingface-cli login
   ```

3. Create a new model repository:
   ```bash
   huggingface-cli repo create <model_name>
   ```

4. Clone the repository:
   ```bash
   git clone https://huggingface.co/<your_username>/<model_name>
   ```

5. Add your model files, commit and push:
   ```bash
   cd <model_name>
   # Add your model files here
   git add .
   git commit -m "Add model files"
   git push
   ```

Sources: [docs/L0/maas/readme.md:284-390](docs/L0/maas/readme.md:284-390)

## 2. ModelScope (魔搭社区) Platform

ModelScope is a "Model as a Service" (MaaS) platform launched by Alibaba DAMO Academy, designed to collect state-of-the-art machine learning models.

### 2.1 Creating Development Machines

1. Register at ModelScope
2. Create a development machine with appropriate resources (e.g., 10% GPU, CUDA 12.2)
3. Access the development machine via the provided terminal interface

Sources: [docs/L0/maas/readme.md:407-420](docs/L0/maas/readme.md:407-420)

### 2.2 Environment Configuration

```bash
# Activate environment
conda activate /root/share/pre_envs/pytorch2.1.2cu12.1

# Install ModelScope
pip install modelscope -t /root/env/maas
pip install numpy==1.26.0 -t /root/env/maas
pip install packaging -t /root/env/maas

# Export path for dependencies
export PATH=$PATH:/root/env/maas/bin
export PYTHONPATH=/root/env/maas:$PYTHONPATH

# Create working directory
mkdir -p /root/ms_demo
```

Sources: [docs/L0/maas/readme.md:425-449](docs/L0/maas/readme.md:425-449)

### 2.3 Downloading Models

Using ModelScope CLI to download specific files:

```bash
modelscope download \
    --model 'Shanghai_AI_Laboratory/internlm2_5-7b-chat' \
    tokenizer.json config.json model.safetensors.index.json \
    --local_dir '/root/ms_demo'
```

Sources: [docs/L0/maas/readme.md:451-470](docs/L0/maas/readme.md:451-470)

### 2.4 Model Uploading

Models can be uploaded through the platform interface or using Git:

```bash
# Clone your model repository
git clone https://www.modelscope.cn/<your_username>/<your_model>

# Add files, commit and push
cd <your_model>
# Add your model files here
git add .
git commit -m "Add model files"
git push
```

Sources: [docs/L0/maas/readme.md:472-482](docs/L0/maas/readme.md:472-482)

## 3. Modelers (魔乐社区) Platform

Modelers is a platform providing diverse open-source models to promote collaboration among developers and researchers.

### 3.1 Model Downloading

```bash
# Install git-lfs for large file support
apt-get install git-lfs
git lfs install

# Clone model repository
git clone https://modelers.cn/Intern/internlm2_5-1_8b-chat.git
```

Sources: [docs/L0/maas/readme.md:483-506](docs/L0/maas/readme.md:483-506)

### 3.2 Using openMind Library

openMind Library is a deep learning development kit with simple APIs supporting model pre-training, fine-tuning, and inference:

```python
from openmind import AutoModel

# Load model
model = AutoModel.from_pretrained("Intern/internlm2_5-1_8b-chat", trust_remote_code="True")
```

Sources: [docs/L0/maas/readme.md:506-516](docs/L0/maas/readme.md:506-516)

### 3.3 Model Uploading

Models can be uploaded using openMind API or Git commands, similar to other platforms.

Sources: [docs/L0/maas/readme.md:517-519](docs/L0/maas/readme.md:517-519)

## 4. WiseModel (始智AI) Platform

WiseModel is a neutral and open AI community providing diverse open-source models, datasets, and a one-stop platform for training and fine-tuning.

### 4.1 Model Downloading

```bash
git lfs install
git clone https://www.wisemodel.cn/<username>/llava-internlm2-7b.git
```

Sources: [docs/L0/maas/readme.md:520-541](docs/L0/maas/readme.md:520-541)

### 4.2 Model Uploading

```bash
cd my_test_model
cp -rf /work/my_model_dir/* .
git add -A .
git commit -m "commit message"
git push
```

Sources: [docs/L0/maas/readme.md:543-553](docs/L0/maas/readme.md:543-553)

## Comparison of Model Hubs

| Feature | Hugging Face | ModelScope | Modelers | WiseModel |
|---------|--------------|------------|----------|-----------|
| Focus | Global ML community | Alibaba ecosystem | Chinese ML community | Chinese AI community |
| Model variety | Very high | High | Medium | Medium |
| Special features | Spaces, Datasets | Development machines | openMind Library | One-stop platform |
| CLI tools | huggingface-cli | modelscope | openmind | Git-based |
| Authentication | Token-based | Account-based | Account-based | Account-based |
| InternLM models | Available | Available | Available | Available |

Sources: [docs/L0/maas/readme.md:14-553](docs/L0/maas/readme.md:14-553)

## InternStudio Integration

In the InternStudio platform, pre-downloaded InternLM models are available in the `/root/share` directory:

```bash
# Path to InternLM2.5-7B-Chat model in InternStudio
/root/share/new_models/Shanghai_AI_Laboratory/internlm2_5-7b-chat
```

This allows you to use these models directly without downloading them, which is especially useful when working with large models on limited bandwidth connections.

Sources: [docs/L0/maas/readme.md:130-134](docs/L0/maas/readme.md:130-134)

---

# Page: L1: Basic Applications

# L1: Basic Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/L2/Agent/readme.md](docs/L2/Agent/readme.md)
- [docs/L2/Agent/task.md](docs/L2/Agent/task.md)

</details>



This document provides an overview of basic AI model applications taught in L1 level of the InternLM Tutorial. L1 serves as the intermediate stage in the learning progression, building on the fundamental tools from [L0: Fundamental Tools](#2.1) and preparing users for the advanced applications in [L2: Advanced Applications](#2.3). The focus is on practical implementations using large language models through retrieval augmentation, fine-tuning, prompt engineering and evaluation methodologies.

## Learning Path Context

L1 represents the second level in the three-tiered educational structure of the InternLM Camp framework, focusing on foundational applications of large language models.

**Mermaid: L1 Position in Education Framework**
```mermaid
flowchart TD
    subgraph "InternLM Camp Educational Framework"
        L0["L0: Fundamentals"]
        L1["L1: Basic Applications"]
        L2["L2: Advanced Applications"]
        
        L0 -->|Prerequisite for| L1
        L1 -->|Prerequisite for| L2
        
        subgraph "L0 Components"
            L0_G["Git Fundamentals"]
            L0_L["Linux & InternStudio"]
            L0_P["Python Environment"]
            L0_M["Model Hub Access"]
        end
        
        subgraph "L1 Components"
            L1_I["InternLM Introduction"]
            L1_R["LlamaIndex RAG Implementation"]
            L1_T["XTuner Fine-tuning"]
            L1_P["Prompt Engineering"]
            L1_E["Model Evaluation"]
        end
        
        subgraph "L2 Components"
            L2_A["Lagent Multi-Agent"]
            L2_D["LMDeploy"]
            L2_M["InternVL Multimodal"]
            L2_S["MindSearch Implementation"]
        end
        
        L0 --- L0_G
        L0 --- L0_L
        L0 --- L0_P
        L0 --- L0_M
        
        L1 --- L1_I
        L1 --- L1_R
        L1 --- L1_T
        L1 --- L1_P
        L1 --- L1_E
        
        L2 --- L2_A
        L2 --- L2_D
        L2 --- L2_M
        L2 --- L2_S
    end
```

Sources: [README.md:24-35]()

## L1 Components Overview

The L1 level consists of five main components, each building upon the foundation established in L0 while introducing practical applications of large language models:

| Component | Purpose | Task Value | Documentation |
|-----------|---------|------------|---------------|
| InternLM Introduction | Introduction to the 书生·浦语 products | 100 points | [docs/L1/InternIntro]() |
| Prompt Engineering | Techniques for effective prompt engineering | 100 points | [docs/L1/Prompt]() |
| LlamaIndex RAG | Retrieval-augmented generation implementation | 100 points | [docs/L1/LlamaIndex]() |
| XTuner Fine-tuning | Fine-tuning models for personalized assistants | 100 points | [docs/L1/XTuner]() |
| Model Evaluation | Evaluation of language models with OpenCompass | 100 points | [docs/L1/Evaluation]() |

Sources: [README.md:28-34]()

## Technical Implementation Architecture

The L1 components form a coherent technical stack for building and refining AI applications based on the InternLM ecosystem.

**Mermaid: L1 Technical Implementation Architecture**
```mermaid
graph TD
    subgraph "Foundation Models"
        InternLM2["InternLM2 Models"]
    end
    
    subgraph "L1: Basic Applications"
        Intro["InternLM_Introduction"]
        RAG["LlamaIndex_RAG"]
        XTuner["XTuner_FineTuning"]
        Prompt["Prompt_Engineering"]
        Eval["OpenCompass_Evaluation"]
    end
    
    subgraph "Implementation Techniques"
        prompt_tech["LangGPT"]
        retrieval["Knowledge Base Integration"]
        finetune["LoRA Fine-tuning"]
        benchmark["Performance Benchmarking"]
    end
    
    InternLM2 --> Intro
    Intro --> RAG
    Intro --> XTuner
    
    Prompt --> prompt_tech
    prompt_tech --> RAG
    prompt_tech --> XTuner
    
    RAG --> retrieval
    XTuner --> finetune
    
    RAG --> Eval
    XTuner --> Eval
    Eval --> benchmark
```

Sources: [README.md:24-35]()

## Component Details

### 1. InternLM Introduction

This component introduces users to the 书生·浦语 (InternLM) suite of products, including:
- Overview of InternLM2.5 model capabilities
- Multimodal dialogue features
- AI search functionality using InternLM-powered tools

The introduction establishes a foundation for understanding the technical capabilities that will be leveraged in subsequent components.

Sources: [README.md:30]()

### 2. Prompt Engineering

Prompt engineering focuses on developing effective prompts for InternLM models using frameworks like LangGPT. Key aspects include:
- Structured prompt design techniques
- Domain-specific prompt optimization
- Chain-of-thought and reasoning prompts

This component provides the methodological foundation for effectively communicating with the models to achieve desired outputs.

Sources: [README.md:31]()

### 3. LlamaIndex RAG Implementation

Retrieval-Augmented Generation (RAG) combines InternLM with LlamaIndex to enhance response generation with external knowledge:
- Document ingestion and vectorization
- Query-based knowledge retrieval
- Response synthesis with retrieved context

The implementation connects the model's generative capabilities with structured external knowledge bases.

Sources: [README.md:32]()

### 4. XTuner Fine-tuning

XTuner enables customization of InternLM2.5 models through fine-tuning:
- Parameter-efficient fine-tuning using LoRA
- Dataset preparation and preprocessing
- Training and hyperparameter optimization
- Model evaluation and deployment

This component allows users to adapt models to specific domains or personal assistants.

Sources: [README.md:33]()

### 5. Model Evaluation

OpenCompass provides comprehensive evaluation methodologies for assessing LLM capabilities:
- Benchmark suite implementation
- Automatic evaluation metrics
- Performance analysis across multiple dimensions
- Comparative model assessment

The evaluation component helps users understand model strengths and limitations through systematic testing.

Sources: [README.md:34]()

## Technical Data Flow

The following diagram illustrates how data flows through the L1 components in a typical implementation scenario:

**Mermaid: L1 Component Data Flow**
```mermaid
flowchart LR
    subgraph "Input"
        user_query["User Query"]
        knowledge_base["Knowledge Base"]
        training_data["Training Data"]
    end
    
    subgraph "Processing"
        prompt_engineering["prompt_engineering()"]
        retrieval_system["retrieval_system()"]
        fine_tuning["fine_tuning()"]
        inference["inference()"]
    end
    
    subgraph "Output"
        enhanced_response["Enhanced Response"]
        evaluation_report["Evaluation Report"]
        fine_tuned_model["Fine-tuned Model"]
    end
    
    user_query --> prompt_engineering
    knowledge_base --> retrieval_system
    training_data --> fine_tuning
    
    prompt_engineering --> inference
    retrieval_system --> inference
    fine_tuning --> fine_tuned_model
    fine_tuned_model --> inference
    
    inference --> enhanced_response
    inference --> evaluation_report
```

Sources: [README.md:28-34](), [docs/L2/Agent/readme.md:60-64]()

## Practical Implementation Considerations

When implementing solutions using the L1 components, consider the following technical aspects:

1. **Model Selection**: InternLM2.5 is available in different sizes (7B and 20B parameters) with varying capabilities and resource requirements.

2. **Knowledge Base Integration**: LlamaIndex supports various document types and database backends for implementing effective RAG systems.

3. **Fine-tuning Resources**: XTuner works with different hardware configurations, but fine-tuning typically requires at least 30% of an A100 GPU for efficient training.

4. **Evaluation Metrics**: OpenCompass provides multiple evaluation dimensions including reasoning, factuality, and safety benchmarks.

5. **Integration Path**: Components can be used independently but are designed to work together in an integrated AI application pipeline.

Sources: [docs/L2/Agent/readme.md:116-127]()

## Connection to Advanced Applications

The skills and techniques learned in L1 form the foundation for the more advanced applications in L2:

- L1's prompt engineering leads to L2's Lagent multi-agent systems
- L1's model evaluation prepares for L2's deployment optimization
- L1's RAG implementation provides context for L2's MindSearch implementation
- L1's understanding of model capabilities enables L2's multimodal applications

Each L1 component builds specific competencies that are directly applicable to the more complex systems developed in L2.

Sources: [README.md:24-47]()

---

# Page: InternLM Introduction

# InternLM Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L1/InternIntro/README.md](docs/L1/InternIntro/README.md)
- [docs/L1/InternIntro/tasks.md](docs/L1/InternIntro/tasks.md)

</details>



This document provides a technical overview of InternLM and the 书生 (Shusheng) product family, including their core models, capabilities, and integration within the InternLM Tutorial framework. For information about implementing advanced applications using these technologies, see [L2: Advanced Applications](#2.3).

## 1. 书生 (Shusheng) Product Ecosystem

The 书生 product ecosystem consists of several interconnected AI models and applications that form the foundation of the InternLM Tutorial repository.

### InternLM Product Architecture
```mermaid
graph TD
    InternLM["InternLM Ecosystem"]
    InternLM2_5["InternLM2.5-20B"]
    InternVL["InternVL"]
    Puyu["书生·浦语"]
    Wanxiang["书生·万象"]
    MindSearch["MindSearch"]
    
    InternLM --> InternLM2_5
    InternLM --> InternVL
    InternLM2_5 --> Puyu
    InternLM2_5 --> MindSearch
    InternVL --> Wanxiang
```

The ecosystem includes:

| Product | Base Model | Description | URL Endpoint |
|---------|------------|-------------|--------------|
| 书生·浦语 (Shusheng Puyu) | InternLM2.5-20B | Chat application | internlm-chat.intern-ai.org.cn |
| MindSearch | InternLM2.5-20B | AI search engine | internlm-chat.intern-ai.org.cn/suggestion |
| 书生·万象 (Shusheng Wanxiang) | InternVL | Multimodal dialogue | internvl.opengvlab.com |

All products are freely available to community users with no subscription fees or advertisements.

Sources: [docs/L1/InternIntro/README.md:8-20]()

## 2. 书生·浦语 (Shusheng Puyu)

书生·浦语 is a chat application powered by the InternLM2.5-20B model, supporting a wide range of conversation capabilities.

### 2.1 Dialogue Capabilities

The application supports interaction across multiple domains:
- Code programming
- Creative writing
- Brainstorming
- Role-playing
- Language translation
- Logical reasoning

Users can engage in multi-turn dialogues and employ prompt engineering techniques to guide the model's responses.

Sources: [docs/L1/InternIntro/README.md:20-26]()

### 2.2 API Integration

### 书生·浦语 API Architecture
```mermaid
graph LR
    UserApp["User Application"]
    TokenAuth["Bearer Token Auth"]
    APIEndpoint["/puyu/api/v1/chat/completions"]
    ModelInference["internlm2.5-latest"]
    JSONResponse["JSON Response"]
    
    UserApp-- "HTTP Request" -->TokenAuth
    TokenAuth-- "Valid Token" -->APIEndpoint
    APIEndpoint-- "Model Request" -->ModelInference
    ModelInference-- "Completion" -->JSONResponse
    JSONResponse-- "Return" -->UserApp
```

Key API features:
- OpenAI-compatible interface
- Tool Call (Beta) functionality
- Bearer token authentication
- Both streaming and non-streaming responses

Available model configurations:

| Model ID | Description | Context Window | Max Output |
|----------|-------------|----------------|------------|
| internlm2.5-latest | Points to internlm2.5-20b-0719 | 32K tokens | 4,096 tokens |

Example API call:

```bash
curl --location 'https://internlm-chat.intern-ai.org.cn/puyu/api/v1/chat/completions' \
--header 'Authorization: Bearer xxxxxxx' \
--header 'Content-Type: application/json' \
--data '{
        "model": "internlm2.5-latest",  
        "messages": [{
                "role": "user",
                "content": "你知道刘慈欣吗？"
        }],
        "temperature": 0.8,
        "top_p": 0.9
}'
```

Sources: [docs/L1/InternIntro/README.md:29-73]()

### 2.3 Resource Allocation and Limits

Default allocations for community users:

| Resource | Allocation |
|----------|------------|
| Input Tokens | 1 million per month |
| Output Tokens | 3 million per month |
| Requests per Minute (RPM) | 10 |
| Tokens per Minute (TPM) | 5,000 |

Usage monitoring is available through:
- API Usage module for token consumption tracking
- API Rate Limits module for viewing current limit settings

Sources: [docs/L1/InternIntro/README.md:98-111]()

## 3. MindSearch

MindSearch is an open-source AI search engine that processes complex questions through decomposition, web searching, and synthesis of comprehensive answers with citations.

### MindSearch Architecture
```mermaid
flowchart TD
    UserQuestion["User Question"]
    MainNode["Main Node (InternLM2.5-20B)"]
    SubQuestion1["Sub-Question 1"]
    SubQuestion2["Sub-Question 2"]
    SubNode1["Sub Node 1"]
    SubNode2["Sub Node 2"]
    WebSearch["Web Search"]
    WebPage1["Web Page 1"]
    WebPage2["Web Page 2"]
    WebPage3["Web Page 3"]
    SubAnswer1["Sub-Answer 1"]
    SubAnswer2["Sub-Answer 2"]
    FinalAnswer["Final Answer"]
    
    UserQuestion --> MainNode
    MainNode -- "Decomposition" --> SubQuestion1
    MainNode -- "Decomposition" --> SubQuestion2
    SubQuestion1 --> SubNode1
    SubQuestion2 --> SubNode2
    
    SubNode1 -- "Keywords" --> WebSearch
    SubNode2 -- "Keywords" --> WebSearch
    WebSearch -- "Results" --> WebPage1
    WebSearch -- "Results" --> WebPage2
    WebSearch -- "Results" --> WebPage3
    
    WebPage1 -- "Analysis" --> SubNode1
    WebPage2 -- "Analysis" --> SubNode1
    WebPage2 -- "Analysis" --> SubNode2
    WebPage3 -- "Analysis" --> SubNode2
    
    SubNode1 -- "Synthesis" --> SubAnswer1
    SubNode2 -- "Synthesis" --> SubAnswer2
    SubAnswer1 --> MainNode
    SubAnswer2 --> MainNode
    MainNode -- "Synthesis" --> FinalAnswer
    FinalAnswer --> UserQuestion
```

The MindSearch workflow consists of three main steps:

1. **Problem Decomposition**: 
   - The main node analyzes and breaks down complex questions into sub-questions
   - Example: "2024年诺贝尔物理学奖为何会颁发给Geoffrey E. Hinton？"

2. **Sub-problem Resolution**:
   - Generate search keywords
   - Search the internet for relevant information
   - Select and read pertinent web pages
   - Synthesize an answer with sources

3. **Final Synthesis**:
   - Combine all sub-answers
   - Create a cohesive, comprehensive response
   - Include citations for factual statements

Sources: [docs/L1/InternIntro/README.md:124-156]()

## 4. 书生·万象 (Shusheng Wanxiang)

书生·万象 is a multimodal dialogue product powered by the InternVL visual language model. It supports image-based conversations with capabilities including:
- OCR (Optical Character Recognition)
- Image content understanding and analysis
- Visual reasoning

The system allows users to upload images and ask questions about their content, enabling sophisticated visual AI interactions.

Sources: [docs/L1/InternIntro/README.md:18-19](), [docs/L1/InternIntro/tasks.md:9]()

## 5. Integration with InternLM Camp

### InternLM Products in Educational Framework
```mermaid
graph TD
    L1["L1: Basic Applications"]
    InternLMIntro["InternLM Introduction"]
    RAGImpl["LlamaIndex RAG"]
    XTunerFT["XTuner Fine-tuning"]
    PromptEng["Prompt Engineering"]
    ModelEval["Model Evaluation"]
    
    L1 --> InternLMIntro
    L1 --> RAGImpl
    L1 --> XTunerFT
    L1 --> PromptEng
    L1 --> ModelEval
    
    InternLMIntro -- "Models for" --> RAGImpl
    InternLMIntro -- "Models to tune" --> XTunerFT
    InternLMIntro -- "Models to prompt" --> PromptEng
    InternLMIntro -- "Models to evaluate" --> ModelEval
```

The InternLM products serve as foundational technologies within the L1 (Basic Applications) segment of the InternLM Camp Educational Framework. Practical tasks for learning these technologies include:

1. **MindSearch Exploration**:
   - Researching AI advancements
   - Investigating the 2024 Nobel Prize in Physics awarded to Geoffrey E. Hinton
   - Exploring storylines in Chinese video games

2. **书生·浦语 Interaction**:
   - Engaging in multi-turn conversations
   - Testing capabilities across various domains
   - Experimenting with prompt engineering techniques

3. **书生·万象 Visual Understanding**:
   - Utilizing OCR functionality
   - Testing image content understanding
   - Conducting multimodal dialogues

These practical experiences form the foundation for advanced applications covered in later sections of the InternLM Camp curriculum.

Sources: [docs/L1/InternIntro/tasks.md:1-9]()

---

# Page: LlamaIndex RAG Implementation

# LlamaIndex RAG Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L1/LlamaIndex/readme.md](docs/L1/LlamaIndex/readme.md)
- [docs/L1/LlamaIndex/readme_api.md](docs/L1/LlamaIndex/readme_api.md)
- [docs/L1/LlamaIndex/readme_local.md](docs/L1/LlamaIndex/readme_local.md)
- [docs/L1/LlamaIndex/task.md](docs/L1/LlamaIndex/task.md)

</details>



## Purpose and Scope

This document covers the implementation of Retrieval Augmented Generation (RAG) using LlamaIndex with InternLM models. It provides technical guidance on setting up and using LlamaIndex to enhance Large Language Models (LLMs) with external knowledge sources without requiring model retraining. The document focuses on two implementation approaches: using InternLM API or deploying InternLM locally.

For API integration details only, see [LlamaIndex+InternLM API Practice](#2.2.2.1).

Sources: [docs/L1/LlamaIndex/readme.md:1-27](). [docs/L1/LlamaIndex/readme_api.md:12-21]()

## Understanding RAG and LlamaIndex

Retrieval Augmented Generation (RAG) is a technique that enhances LLMs by providing them with external knowledge without modifying their parameters.

There are two main approaches to injecting new knowledge into LLMs:
1. **Internal (parameter-based)**: Update the model's weights through training or fine-tuning
2. **External (context-based)**: Provide additional context or information to the model without changing its weights

RAG follows the second approach, which is more efficient and less resource-intensive. LlamaIndex is a framework that facilitates this process by providing tools to index, retrieve, and augment LLMs with external information.

### RAG Architecture and Data Flow

```mermaid
flowchart LR
    U["User"] -->|"Query"| QP["Query Processor"]
    QP --> VE["Vector Embedding"]
    VE --> VS["Vector Search"]
    KB[("Knowledge Base")] --> VS
    VS -->|"Relevant Documents"| CA["Context Augmenter"]
    CA -->|"Query + Context"| LLM["InternLM Model"]
    LLM -->|"Enhanced Response"| U
```

This diagram illustrates how RAG works: user queries are processed, converted to vector embeddings, used to retrieve relevant documents from a knowledge base, and then combined with the original query to provide context to the LLM.

Sources: [docs/L1/LlamaIndex/readme.md:13-21](). [docs/L1/LlamaIndex/readme_api.md:15-21]()

## LlamaIndex Components for RAG

```mermaid
flowchart TD
    D["Documents"] --> SDR["SimpleDirectoryReader"]
    SDR -->|"load_data()"| DC["Document Collection"]
    DC --> VSI["VectorStoreIndex"]
    EM["Embedding Model\n(Sentence Transformer)"] --> VSI
    VSI --> VS[("Vector Store")]
    
    Q["User Query"] --> QE["index.as_query_engine()"]
    VS --> QE
    EM --> QE
    QE -->|"query(text)"| LM["LLM\n(InternLM API or Local)"]
    LM --> R["Enhanced Response"]
```

The diagram shows the main components of LlamaIndex used in RAG implementation:
- **SimpleDirectoryReader**: Reads documents from a directory
- **VectorStoreIndex**: Converts documents to vector embeddings and stores them
- **Embedding Model**: Transforms text into vector representations
- **Query Engine**: Processes queries, finds relevant documents, and generates responses

Sources: [docs/L1/LlamaIndex/readme_api.md:260-265](). [docs/L1/LlamaIndex/readme_local.md:263-298]()

## Environment Setup

### Creating Conda Environment
```bash
conda create -n llamaindex python=3.10
conda activate llamaindex
pip install einops==0.7.0 protobuf==5.26.1
```

### API-Based Implementation Dependencies
```bash
pip install llama-index==0.11.20
pip install llama-index-llms-replicate==0.3.0
pip install llama-index-llms-openai-like==0.2.0
pip install llama-index-embeddings-huggingface==0.3.1
pip install llama-index-embeddings-instructor==0.2.1
pip install torch==2.5.0 torchvision==0.20.0 torchaudio==2.5.0 --index-url https://download.pytorch.org/whl/cu121
```

### Local Implementation Dependencies
```bash
pip install llama-index==0.10.38 llama-index-llms-huggingface==0.2.0 "transformers[torch]==4.41.1"
pip install huggingface_hub==0.23.1 sentence-transformers==2.7.0 sentencepiece==0.2.0
pip install llama-index-embeddings-huggingface==0.2.0 llama-index-embeddings-instructor==0.1.3
conda install pytorch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2 pytorch-cuda=11.7 -c pytorch -c nvidia
```

Sources: [docs/L1/LlamaIndex/readme_api.md:45-83](). [docs/L1/LlamaIndex/readme_local.md:45-144]()

## Embedding Model Setup

The implementation requires a Sentence Transformer model for embedding text into vector form. The repository recommends using `paraphrase-multilingual-MiniLM-L12-v2`.

```python
# Download the model
import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
os.system('huggingface-cli download --resume-download sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 --local-dir /root/model/sentence-transformer')

# Use the model in LlamaIndex
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
embed_model = HuggingFaceEmbedding(
    model_name="/root/model/sentence-transformer"
)
Settings.embed_model = embed_model
```

Sources: [docs/L1/LlamaIndex/readme_api.md:85-118](). [docs/L1/LlamaIndex/readme_local.md:146-196]()

## Implementation Approaches

### API-Based Implementation

This approach uses InternLM's API endpoints to interact with the hosted model.

```mermaid
flowchart LR
    Q["User Query"] --> VE["Vector Embeddings\nHuggingFaceEmbedding"]
    VE --> VS["Vector Search"]
    VS --> RC["Retrieved Context"]
    RC --> P["Augmented Prompt"]
    P --> API["OpenAILike API Client"]
    API -->|"HTTP Request"| EP["InternLM API Endpoint"]
    EP -->|"HTTP Response"| R["Enhanced Response"]
```

The key components for API implementation are:
1. **OpenAILike Client** from `llama_index.llms.openai_like`
2. **API Configuration** including base URL and API key
3. **LlamaIndex Setup** with the client as the LLM provider

```python
from llama_index.llms.openai_like import OpenAILike

api_base_url = "https://internlm-chat.intern-ai.org.cn/puyu/api/v1/"
model = "internlm2.5-latest"
api_key = "your_api_key"

llm = OpenAILike(
    model=model, 
    api_base=api_base_url, 
    api_key=api_key, 
    is_chat_model=True,
    callback_manager=callback_manager
)

Settings.llm = llm
```

Sources: [docs/L1/LlamaIndex/readme_api.md:232-255](). [docs/L1/LlamaIndex/readme_api.md:309-317]()

### Local Deployment Implementation

This approach runs InternLM locally on your machine using Hugging Face's model loading capabilities.

```mermaid
flowchart LR
    Q["User Query"] --> VE["Vector Embeddings\nHuggingFaceEmbedding"]
    VE --> VS["Vector Search"]
    VS --> RC["Retrieved Context"]
    RC --> P["Augmented Prompt"]
    P --> HFLLM["HuggingFaceLLM"]
    HFLLM --> LM["Local InternLM Model"]
    LM --> R["Enhanced Response"]
```

The key components for local implementation are:
1. **HuggingFaceLLM** from `llama_index.llms.huggingface`
2. **Local Model Path** to the downloaded InternLM model
3. **LlamaIndex Setup** with the local model as the LLM provider

```python
from llama_index.llms.huggingface import HuggingFaceLLM

llm = HuggingFaceLLM(
    model_name="/root/model/internlm2-chat-1_8b",
    tokenizer_name="/root/model/internlm2-chat-1_8b",
    model_kwargs={"trust_remote_code": True},
    tokenizer_kwargs={"trust_remote_code": True}
)

Settings.llm = llm
```

Sources: [docs/L1/LlamaIndex/readme_local.md:218-229](). [docs/L1/LlamaIndex/readme_local.md:280-287]()

## Creating and Using a Knowledge Base

### Building the Knowledge Base

```mermaid
flowchart TD
    D1["Document 1"] --> SDR["SimpleDirectoryReader"]
    D2["Document 2"] --> SDR
    D3["Document N"] --> SDR
    
    SDR --> DL["documents = reader.load_data()"]
    DL --> VSI["VectorStoreIndex.from_documents()"]
    EM["HuggingFaceEmbedding"] --> VSI
    VSI --> VI["Vector Index"]
```

To create a knowledge base with LlamaIndex:

1. Prepare documents in a directory
2. Use `SimpleDirectoryReader` to load documents
3. Create a `VectorStoreIndex` from the documents

```python
# Load documents
documents = SimpleDirectoryReader("/root/llamaindex_demo/data").load_data()

# Create index
index = VectorStoreIndex.from_documents(documents)

# Create query engine
query_engine = index.as_query_engine()
```

Sources: [docs/L1/LlamaIndex/readme_api.md:258-263](). [docs/L1/LlamaIndex/readme_local.md:289-295]()

### Querying the Knowledge Base

Once the index is created, you can query it to retrieve information:

```python
# Process a query
response = query_engine.query("xtuner是什么?")
print(response)
```

The query process:
1. Query is converted to a vector using the embedding model
2. Vector similarity search finds relevant documents in the index
3. Retrieved documents are used to augment the context
4. LLM generates a response based on the augmented context

Sources: [docs/L1/LlamaIndex/readme_api.md:264-266](). [docs/L1/LlamaIndex/readme_local.md:296-298]()

## Web Interface with Streamlit

Both implementations include a Streamlit web interface for interactive use of the RAG system.

```mermaid
flowchart TD
    UI["Streamlit UI"] -->|"User Input"| QP["Query Processing"]
    QP --> QE["Query Engine"]
    QE --> LLM["LLM\n(API or Local)"]
    LLM --> RG["Response Generation"]
    RG --> UI
    
    subgraph "Backend"
        QP
        QE
        LLM
        RG
    end
    
    subgraph "Frontend"
        UI
    end
```

Key components of the Streamlit implementation:
- **@st.cache_resource**: Initializes models and index only once
- **Session state**: Stores conversation history
- **Chat interface**: Provides user input and displays responses

```python
@st.cache_resource
def init_models():
    # Initialize embedding model
    # Initialize LLM (API or local)
    # Load documents and create index
    # Return query engine

# Process user input
def generate_llama_index_response(prompt_input):
    response = st.session_state['query_engine'].query(prompt_input)
    return response
```

To run the Streamlit interface:
```bash
streamlit run app.py
```

Sources: [docs/L1/LlamaIndex/readme_api.md:300-383](). [docs/L1/LlamaIndex/readme_local.md:331-403]()

## Performance Comparison

### Without RAG vs. With RAG

The following table compares model responses with and without RAG for information not in the training data:

| Query | Without RAG | With RAG |
|-------|-------------|----------|
| "xtuner是什么?" | Inaccurate/general response with no specific details about XTuner | Accurate information retrieved from XTuner documentation in the knowledge base |

Using RAG significantly improves model responses for queries about topics not covered in the model's training data, as demonstrated by the XTuner example where the model initially couldn't answer correctly but provided accurate information after RAG implementation.

Sources: [docs/L1/LlamaIndex/readme_api.md:24-27](). [docs/L1/LlamaIndex/readme_api.md:193-196](). [docs/L1/LlamaIndex/readme_local.md:240-241]()

## Conclusion

LlamaIndex provides a powerful framework for implementing RAG with InternLM models, allowing users to enhance model responses with external knowledge without retraining. Both API-based and local deployment approaches offer effective solutions depending on your resource availability and requirements.

The implementation demonstrated here shows how to:
1. Set up the necessary environment and dependencies
2. Create a knowledge base from document files
3. Query the knowledge base using LlamaIndex
4. Deploy a user-friendly web interface with Streamlit

This approach enables models to provide more accurate and informed responses by leveraging external knowledge sources, as demonstrated by the improved answers to queries about information not present in the model's training data.

Sources: [docs/L1/LlamaIndex/readme_api.md:405-406](). [docs/L1/LlamaIndex/readme_local.md:425-426]()

---

# Page: XTuner Fine-tuning

# XTuner Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L1/XTuner/README.md](docs/L1/XTuner/README.md)
- [docs/L1/XTuner/easy_README.md](docs/L1/XTuner/easy_README.md)
- [docs/L1/XTuner/task.md](docs/L1/XTuner/task.md)

</details>



## Purpose and Scope

This document provides a comprehensive guide to fine-tuning large language models (LLMs) using XTuner within the InternLM ecosystem. XTuner is a specialized tool that enables efficient adaptation of LLMs for specific use cases through techniques like QLoRA (Quantized Low-Rank Adaptation). The primary focus is on fine-tuning the [InternLM2.5-7B-Chat](https://huggingface.co/internlm/internlm2_5-7b-chat) model to create a personalized assistant with custom knowledge or behavior.

After completing this guide, you will be able to:
- Set up the XTuner environment
- Prepare and customize training data
- Configure and execute the fine-tuning process
- Convert and merge model weights
- Deploy your fine-tuned model for interactive use

For more general information about the InternLM educational framework, see [InternLM Camp Educational Framework](#2).

## Fine-tuning Process Overview

```mermaid
flowchart TD
    subgraph "XTuner Fine-tuning Pipeline"
        A["Environment Setup"] --> B["Data Preparation"]
        B --> C["Configuration"]
        C --> D["Training"]
        D --> E["Weight Conversion"]
        E --> F["Model Merging"]
        F --> G["Deployment"]
    end
    
    subgraph "Key Components"
        M["Base Model\n(InternLM2.5-7B-Chat)"]
        D1["Training Data\n(JSONL format)"]
        C1["Configuration Files"]
        A1["LoRA Adapter"]
        F1["Merged Model"]
    end
    
    M -.-> D
    D1 -.-> B
    C1 -.-> C
    D --> A1
    A1 --> E
    M -.-> F
    A1 -.-> F
    F --> F1
    F1 -.-> G
```

Sources: [docs/L1/XTuner/README.md:10-17](), [docs/L1/XTuner/README.md:339-468]()

## Environment Setup

Before beginning the fine-tuning process, you need to set up a suitable environment with XTuner and its dependencies.

### Prerequisites

- Python 3.10 environment (recommended)
- GPU with at least 30% of an A100's capacity
- Access to the InternLM2.5-7B-Chat model

### Installation Steps

1. Create and activate a Python 3.10 virtual environment:
   ```bash
   mkdir -p /root/finetune && cd /root/finetune
   conda create -n xtuner-env python=3.10 -y
   conda activate xtuner-env
   ```

2. Install XTuner and its dependencies:
   ```bash
   cd /path/to/Tutorial/docs/L1/XTuner
   pip install -r requirements.txt
   ```

3. Verify the installation by checking if configuration files can be listed:
   ```bash
   xtuner list-cfg
   ```

Sources: [docs/L1/XTuner/README.md:20-62]()

## Data Preparation

XTuner requires training data in a specific format. This section explains how to prepare and customize your training data.

### Data Structure

The training data should be in JSONL format with the following structure:

```mermaid
classDiagram
    class "Training Data Format" {
        +List~Conversation~ conversations
    }
    
    class "Conversation" {
        +List~Message~ messages
    }
    
    class "Message" {
        +String role
        +String content
    }
    
    "Training Data Format" --> "Conversation" : contains
    "Conversation" --> "Message" : contains
```

### Customizing Training Data

The tutorial provides a script to modify existing training data by replacing specific text (e.g., changing the assistant's name):

1. Create a data directory and copy the sample data:
   ```bash
   mkdir -p /root/finetune/data && cd /root/finetune/data
   cp -r /root/Tutorial/data/assistant_Tuner.jsonl /root/finetune/data
   ```

2. Create and modify a script to customize the data:
   ```bash
   touch /root/finetune/data/change_script.py
   # Edit the script to replace "尖米" with your preferred name
   ```

3. Run the script to generate customized training data:
   ```bash
   python change_script.py ./assistant_Tuner.jsonl ./assistant_Tuner_change.jsonl
   ```

Sources: [docs/L1/XTuner/README.md:112-243]()

## Configuration Setup

XTuner uses configuration files to control the fine-tuning process. This section explains how to set up and modify these configurations.

### Creating a Configuration File

1. Create a configuration directory:
   ```bash
   mkdir -p /root/finetune/config && cd /root/finetune/config
   ```

2. Copy a template configuration:
   ```bash
   xtuner copy-cfg internlm2_5_chat_7b_qlora_alpaca_e3 ./
   ```

3. Modify the configuration file to specify:
   - The path to the pre-trained model
   - The path to your custom training data
   - Evaluation prompts
   - Dataset processing parameters

```mermaid
flowchart LR
    subgraph "Configuration Components"
        A["Model Settings"] --> A1["pretrained_model_name_or_path"]
        A --> A2["prompt_template"]
        
        B["Data Settings"] --> B1["alpaca_en_path"]
        B --> B2["dataset_map_fn"]
        
        C["Training Settings"] --> C1["max_length"]
        C --> C2["batch_size"]
        C --> C3["learning_rate"]
        C --> C4["max_epochs"]
        
        D["Evaluation Settings"] --> D1["evaluation_inputs"]
    end
```

### Key Configuration Parameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `pretrained_model_name_or_path` | Path to base model | `/root/finetune/models/internlm2_5-7b-chat` |
| `alpaca_en_path` | Path to training data | `/root/finetune/data/assistant_Tuner_change.jsonl` |
| `max_length` | Maximum token length | 2048 |
| `batch_size` | Batch size per device | 1 |
| `max_epochs` | Number of training epochs | 3 |
| `lr` | Learning rate | 2e-4 |
| `warmup_ratio` | Learning rate warmup ratio | 0.03 |
| `evaluation_inputs` | Prompts for evaluation | ["请介绍一下你自己", "Please introduce yourself"] |

Sources: [docs/L1/XTuner/README.md:253-303](), [docs/L1/XTuner/README.md:307-332]()

## Training Process

Once the environment, data, and configuration are set up, you can start the fine-tuning process.

### Model Preparation

1. Create a models directory and link to the base model:
   ```bash
   mkdir /root/finetune/models
   ln -s /path/to/internlm2_5-7b-chat /root/finetune/models/internlm2_5-7b-chat
   ```

### Running Fine-tuning

Execute the training with DeepSpeed for efficient GPU memory usage:

```bash
cd /root/finetune
xtuner train ./config/internlm2_5_chat_7b_qlora_alpaca_e3_copy.py --deepspeed deepspeed_zero2 --work-dir ./work_dirs/assistTuner
```

The `--deepspeed deepspeed_zero2` option enables efficient memory usage through the DeepSpeed optimization library, while `--work-dir` specifies where to save training outputs and checkpoints.

```mermaid
flowchart TD
    subgraph "Training Architecture"
        A["XTuner"] --> B["DeepSpeed Zero-2"]
        B --> C["QLoRA Mechanism"]
        C --> D["Base Model\n(Frozen Weights)"]
        C --> E["LoRA Adapter\n(Trainable Weights)"]
    end
    
    subgraph "Training Process"
        F["Configuration"] --> A
        G["Training Data"] --> A
        A --> H["Checkpoint Files"]
        H --> I["Final Model (.pth)"]
    end
```

Sources: [docs/L1/XTuner/README.md:340-356]()

## Model Conversion and Merging

After fine-tuning, you need to convert the trained weights and merge them with the base model.

### Weight Conversion

Convert the PyTorch checkpoint to the HuggingFace format:

```bash
cd /root/finetune/work_dirs/assistTuner
pth_file=`ls -t /root/finetune/work_dirs/assistTuner/*.pth | head -n 1 | sed 's/:$//'`
export MKL_SERVICE_FORCE_INTEL=1
export MKL_THREADING_LAYER=GNU
xtuner convert pth_to_hf ./internlm2_5_chat_7b_qlora_alpaca_e3_copy.py ${pth_file} ./hf
```

This creates a HuggingFace-compatible adapter model in the `./hf` directory.

### Model Merging

Merge the LoRA adapter with the base model to create a complete, fine-tuned model:

```bash
export MKL_SERVICE_FORCE_INTEL=1
export MKL_THREADING_LAYER=GNU
xtuner convert merge /root/finetune/models/internlm2_5-7b-chat ./hf ./merged --max-shard-size 2GB
```

This creates a fully merged model in the `./merged` directory, with weights split into multiple files of maximum 2GB each.

```mermaid
flowchart LR
    subgraph "Conversion Process"
        A["PyTorch Checkpoint (.pth)"] --> B["xtuner convert pth_to_hf"]
        B --> C["HuggingFace LoRA Adapter"]
    end
    
    subgraph "Merging Process"
        D["Base Model"] --> E["xtuner convert merge"]
        C --> E
        E --> F["Merged Model"]
    end
```

Sources: [docs/L1/XTuner/README.md:358-467]()

## Model Deployment

After obtaining the merged model, you can deploy it for interactive use.

### Using the Streamlit Web UI

1. Modify the provided demo script to use your fine-tuned model:
   ```bash
   cd ~/Tutorial/tools/L1_XTuner_code
   # Edit the script to point to your merged model
   ```

2. Launch the Streamlit interface:
   ```bash
   conda activate xtuner-env
   pip install streamlit==1.31.0
   streamlit run /root/Tutorial/tools/L1_XTuner_code/xtuner_streamlit_demo.py
   ```

3. Access the interface through your browser at `http://127.0.0.1:8501`

Sources: [docs/L1/XTuner/README.md:469-503]()

## Advanced Settings and Troubleshooting

### Fine-tuning Parameters

XTuner allows customization of numerous parameters to optimize the fine-tuning process:

| Parameter Category | Example Parameters |
|-------------------|-------------------|
| Data Processing | `max_length`, `pack_to_max_length` |
| Training Strategy | `accumulative_counts`, `max_epochs` |
| Optimization | `lr`, `betas`, `weight_decay`, `warmup_ratio` |
| Model Saving | `save_steps`, `save_total_limit` |

### Common Issues

1. **SSL Certificate Errors**: If you encounter SSL certificate verification errors during installation, you might need to use the `--trusted-host` option:
   ```bash
   pip install --trusted-host mirrors.aliyun.com -e '.[deepspeed]' -i https://mirrors.aliyun.com/pypi/simple/
   ```

2. **Path Errors**: Ensure all file paths in the configuration file are correct and accessible.

3. **Memory Issues**: If you encounter out-of-memory errors, try reducing the batch size or using DeepSpeed with a more aggressive optimization level.

Sources: [docs/L1/XTuner/README.md:43-51](), [docs/L1/XTuner/README.md:307-332]()

## Conclusion

XTuner provides a streamlined workflow for fine-tuning InternLM models to create customized assistants with specific knowledge or behavior patterns. By following this guide, you should be able to successfully fine-tune an InternLM2.5-7B-Chat model and deploy it for interactive use.

For more advanced applications and multi-agent systems, see [Lagent Multi-Agent System](#2.3.1).

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L1/Prompt/README.md](docs/L1/Prompt/README.md)
- [docs/L1/Prompt/book.md](docs/L1/Prompt/book.md)
- [docs/L1/Prompt/practice.md](docs/L1/Prompt/practice.md)
- [docs/L1/Prompt/tasks.md](docs/L1/Prompt/tasks.md)

</details>



## Purpose and Scope

This document introduces prompt engineering techniques for large language models (LLMs), with a focus on structured approaches including LangGPT and other frameworks. It covers fundamental prompt design principles, optimization strategies, and practical applications to enhance model responses for various use cases. The content is designed for users looking to craft more effective prompts for AI systems like InternLM.

For practical implementation of these techniques in retrieval-augmented generation systems, see [LlamaIndex RAG Implementation](#2.2.2). For fine-tuning techniques that go beyond prompting, see [XTuner Fine-tuning](#2.2.3).

Sources: [docs/L1/Prompt/README.md:1-16]()

## What is a Prompt?

A prompt is an input used to guide generative AI models (like large language models) in producing desired content, whether text, images, or other formats. Prompts typically include keywords, phrases, or specific instructions that help direct model output toward a particular topic, style, or format.

Prompts can range from simple queries to complex instructions containing context, examples, and detailed requirements. For instance, a simple prompt might be "What is artificial intelligence?", while a more sophisticated one could include role specifications, formatting requirements, and specific constraints for the generated content.

Sources: [docs/L1/Prompt/README.md:9-15]()

## What is Prompt Engineering?

Prompt engineering is the technique of designing and refining inputs to improve model performance or control output results. It's based on the principle of "next token prediction" - how language models process input text features to predict subsequent text.

```mermaid
flowchart LR
    A["User Input"] --> B["Process Text Features"]
    B --> C["Predict Next Token"]
    C --> D["Generate Response"]
    D --> C
```
**Diagram: Basic Next Token Prediction Flow**

The fundamental principles of prompt engineering include:
- Clear instructions
- Providing reference content
- Breaking complex tasks into subtasks
- Giving the model "thinking time" (showing work)
- Using external tools
- Systematic testing of variations

Sources: [docs/L1/Prompt/README.md:19-36]()

## Prompt Design Frameworks

Several frameworks have been developed to standardize prompt creation and improve effectiveness. These structured approaches help ensure prompts contain all necessary elements for optimal AI responses.

### CRISPE Framework

The CRISPE framework consists of five key components:

```mermaid
graph TD
    CRISPE["CRISPE Framework"] --> C["C: Capacity and Role
    Define the AI's role"]
    CRISPE --> R["R: Insight
    Provide context/background"]
    CRISPE --> I["I: Statement
    What you want the AI to do"]
    CRISPE --> S["S: Personality
    Desired style or approach"]
    CRISPE --> E["E: Experiment
    Request multiple answers"]
```
**Diagram: CRISPE Framework Components**

Sources: [docs/L1/Prompt/README.md:79-92]()

### CO-STAR Framework

The CO-STAR framework organizes prompts into six distinct elements:

```mermaid
graph TD
    COSTAR["CO-STAR Framework"] --> C["C: Context
    Task background information"]
    COSTAR --> O["O: Objective
    Define the LLM's task"]
    COSTAR --> S["S: Style
    Desired writing style"]
    COSTAR --> T["T: Tone
    Emotional basis for replies"]
    COSTAR --> A["A: Audience
    Target audience for response"]
    COSTAR --> R["R: Response
    Specify response format"]
```
**Diagram: CO-STAR Framework Components**

Sources: [docs/L1/Prompt/README.md:93-137]()

## LangGPT: Structured Prompt Engineering

LangGPT (Language For GPT-like LLMs) is a methodology for creating high-quality structured prompts. It provides a modular, standardized approach to prompt design based on role-based structure.

### LangGPT Structure

```mermaid
graph TD
    subgraph "LangGPT Framework"
        root["Prompt"] --> modules["Modules"]
        modules --> elements["Internal Elements"]
        
        elements --> valueType["Value-type Elements
        Descriptive information"]
        elements --> methodType["Method-type Elements
        Required actions"]
    end
    
    subgraph "Common Modules"
        modules2["Module Examples"] --> role["Role"]
        modules2 --> profile["Profile"]
        modules2 --> skills["Skills"]
        modules2 --> rules["Rules"]
        modules2 --> workflow["Workflow"]
        modules2 --> initialization["Initialization"]
    end
```
**Diagram: LangGPT Structured Framework**

LangGPT draws inspiration from object-oriented programming design, organizing prompts into a two-tier structure: modules and internal elements. Modules represent aspects like background information, constraints, or guidance for the LLM, while internal elements are the specific components within each module.

Sources: [docs/L1/Prompt/README.md:139-146]() [docs/L1/Prompt/README.md:147-189]()

### Key Writing Techniques

1. **Constructing Global Chain of Thought**: Design your prompt template with logical flow, such as:
   > Role → Profile → Skills → Rules → Workflow → Initialization → Actual use

2. **Maintaining Context Semantic Consistency**: Ensure both format and content consistency throughout the prompt, avoiding mixed use of formatting elements or semantic contradictions.

3. **Integrating Other Prompt Techniques**: LangGPT can incorporate methods like:
   - Detail method (providing clear, specific instructions)
   - Decomposition method (breaking complex tasks into subtasks)
   - Memory method (ensuring the model remembers its task)
   - Explanation method (having the model explain reasoning)
   - Voting method (generating multiple results and choosing the best)
   - Example method (providing input-output examples)

Sources: [docs/L1/Prompt/README.md:151-189]()

### Common LangGPT Modules

LangGPT offers flexibility to use modules based on specific needs. Here are some commonly used modules arranged alphabetically:

| Module | Purpose |
|--------|---------|
| Attention | Key points to emphasize |
| Background | Context and need identification |
| Constraints | Limitations and boundaries |
| Command | Define specific LLM instructions |
| Definition | Define key terms |
| Example | Few-shot examples |
| Goal | Objectives to achieve |
| Output Format | Specify response format |
| Role | Model's character or identity |
| Skills | Abilities the model should demonstrate |
| Tone | Style and approach for responses |
| Workflow | Process steps to follow |

Sources: [docs/L1/Prompt/README.md:191-225]()

## Practical Applications

### Automated LangGPT Prompt Generation

You can use a meta-prompt to guide InternLM in creating structured prompts:

```
You are a prompt expert, designing high-quality (clear and accurate) prompts for large language models based on user input.
- Skills:
- 📊 Analysis, writing, coding
- 🚀 Automation of tasks
- ✍ Following prompt engineering best practices
# Output requirements:
- Structured output
- Provide detailed, accurate, and in-depth content
# 📝 Prompt template:
```

Sources: [docs/L1/Prompt/README.md:237-267]()

### Social Media Content Creator

A practical example of structured prompts is a social media content creator specialized for platforms like Xiaohongshu:

```mermaid
graph TD
    XHS["Xiaohongshu Content Creator Prompt"] --> role["Role Definition:
    Xiaohongshu content expert"]
    
    XHS --> title["Title Creation Skills:
    - Punctuation techniques
    - Challenge/suspense creation
    - Current trends integration
    - Outcome specification
    - Emoji usage"]
    
    XHS --> content["Content Creation Skills: 
    - Opening techniques
    - Authentic friendly tone
    - Logical structure
    - Visual formatting"]
    
    XHS --> output["Output Requirements:
    - Multiple title options
    - Matching content
    - Platform-specific formatting"]
```
**Diagram: Social Media Content Creator Prompt Structure**

Sources: [docs/L1/Prompt/README.md:276-324]()

### Book Writing Application

A more complex application demonstrates how multiple prompts can be chained together in a complete system:

```mermaid
flowchart TD
    A["User Input: Book Theme"] --> B["Title Generator Prompt"]
    B --> C["Book Title & Introduction"]
    C --> D["Outline Generator Prompt"]
    D --> E["Chapter Outline"]
    
    subgraph "Parallel Processing"
        E --> F1["Chapter Writer Prompt (Ch.1)"]
        E --> F2["Chapter Writer Prompt (Ch.2)"]
        E --> F3["Chapter Writer Prompt (Ch.3)"]
        E --> F4["Chapter Writer Prompt (Ch.n)"]
    end
    
    F1 --> G["Final Book Content"]
    F2 --> G
    F3 --> G
    F4 --> G
```
**Diagram: Book Writing System Prompt Chain**

This application breaks down book writing into distinct stages:
1. Title generation
2. Outline creation
3. Chapter writing

Each stage uses a specialized prompt optimized for its specific task, demonstrating the divide-and-conquer approach to complex tasks.

Sources: [docs/L1/Prompt/README.md:331-345]() [docs/L1/Prompt/practice.md:1-188]()

## Implementation Example: Book Writer System

The BookWriter class in the repository shows how to implement prompt-based applications:

```mermaid
classDiagram
    class BookWriter {
        +API_KEY: string
        +BASE_URL: string
        +MODEL_NAME: string
        +assistant: Assistant
        +create_assistant(model_name, api_key, base_url, system_prompt)
        +generate_title_and_intro(book_theme, prompt_file)
        +generate_outline(book_theme, book_title_and_intro, prompt_file)
        +generate_chapter(book_content, chapter_intro, prompt_file)
        +generate_book(custom_theme, save_file)
    }
```
**Diagram: BookWriter Class Structure**

The system uses three key prompt templates:
1. `title_writer.txt` - Generates book title and introduction
2. `outline_writer.txt` - Creates chapter outline
3. `chapter_writer.txt` - Produces detailed chapter content

Each prompt is designed for its specific task within the larger workflow, and the application orchestrates the process through sequential and parallel API calls.

Sources: [docs/L1/Prompt/practice.md:190-404]()

## Practical Exercises

The course provides structured exercises to practice prompt engineering skills:

### Basic Task
- Design a prompt that correctly answers how many 'r' letters are in the word "strawberry"
- This challenges students to overcome LLMs' occasional difficulties with specific letter counting

### Advanced Task
- Create LangGPT-formatted prompts for applications like:
  - Official document assistants
  - Business email communication
  - Character role-playing
  - Personality tests
  - Script writing
  - Science fiction generators

The advanced tasks require demonstrating improved performance over baseline responses, showcasing better creative writing, more accurate answers, or improved process adherence.

Sources: [docs/L1/Prompt/tasks.md:1-37]()

## Conclusion

Prompt engineering is a powerful skill that enables more effective interaction with large language models. By employing structured frameworks like LangGPT, users can design prompts that consistently produce higher quality outputs across a wide range of applications.

The combination of clear principles, modular structure, and practical application makes prompt engineering accessible to users of all technical backgrounds. Whether creating a simple assistant or developing complex applications, these techniques serve as the foundation for successful AI interactions.

Key takeaways:
- Structure your prompts logically with clear roles and instructions
- Maintain semantic consistency throughout your prompts
- Integrate multiple prompt techniques for complex tasks
- Test and refine prompts systematically
- Use the modular approach to create reusable prompt components

Sources: [docs/L1/Prompt/README.md:335-346]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L1/Evaluation/readme.md](docs/L1/Evaluation/readme.md)
- [docs/L1/Evaluation/task.md](docs/L1/Evaluation/task.md)
- [docs/L1/Evaluation/vlmevalkit.md](docs/L1/Evaluation/vlmevalkit.md)

</details>



## Purpose and Overview

This document covers methods and tools for evaluating language models (LLMs) and visual language models (VLMs) in the InternLM ecosystem. It focuses on two primary evaluation frameworks:

1. **OpenCompass**: For evaluating large language models
2. **VLMEvalKit**: For evaluating multimodal models

Model evaluation is a critical phase in the AI development lifecycle, providing quantitative and qualitative assessment of model capabilities across various benchmarks and datasets.

## Evaluation Framework Architecture

```mermaid
graph TD
    subgraph "Model Evaluation Systems"
        OpenCompass["OpenCompass"] --> OpenCompassAPIEval["opencompass.models.OpenAISDK"]
        OpenCompass --> OpenCompassLocalEval["opencompass.models.HuggingFace"]
        
        VLMEvalKit["VLMEvalKit"] --> VLMEvalImgEval["vlmeval.InternVLChat"]
        VLMEvalKit --> VLMEvalVideoEval["vlmeval.models.VideoChat"]
    end
    
    subgraph "Benchmark Datasets"
        LLMDatasets["LLM Benchmarks"] --> CEval["C-Eval"]
        LLMDatasets --> CMMLU["CMMLU"]
        
        VLMDatasets["VLM Benchmarks"] --> MMBench["MMBench"]
        VLMDatasets --> MME["MME"]
        VLMDatasets --> SEEDBench["SEEDBench_IMG"]
    end
    
    OpenCompass --> LLMDatasets
    VLMEvalKit --> VLMDatasets
```

Sources: 
- [docs/L1/Evaluation/readme.md:4-26]()
- [docs/L1/Evaluation/vlmevalkit.md:1-4]()

## OpenCompass for Language Model Evaluation

OpenCompass provides two primary evaluation modes:

1. **API Mode**: For models deployed as API services
2. **Local Mode**: For models with accessible weights

### Installation and Setup

```bash
conda create -n opencompass python=3.10
conda activate opencompass

cd /root
git clone -b 0.3.3 https://github.com/open-compass/opencompass
cd opencompass
pip install -e .
pip install -r requirements.txt
pip install huggingface_hub==0.25.2
pip install importlib-metadata
```

Sources: 
- [docs/L1/Evaluation/readme.md:10-26]()

### OpenCompass Evaluation Workflow

```mermaid
graph TD
    subgraph "Configuration"
        ModelConfig["Model Config (.py)"] --> ModelTypes["Model Types"]
        ModelTypes --> OpenAISDK["OpenAISDK (API Models)"]
        ModelTypes --> HFModel["HuggingFacewithChatTemplate (Local Models)"]
        
        DatasetConfig["Dataset Config (.py)"] --> DatasetTypes["Dataset Types"]
        DatasetTypes --> CEvalGen["ceval_gen"]
        DatasetTypes --> CMMUGen["cmmlu_gen"]
    end
    
    subgraph "Execution"
        RunPy["run.py/opencompass CLI"] --> RunArgs["Command Arguments"]
        RunArgs --> ModelsArg["--models (model config)"]
        RunArgs --> DatasetsArg["--datasets (dataset config)"]
        RunArgs --> DebugFlag["--debug (sequential mode)"]
    end
    
    Configuration --> Execution
    Execution --> Results["Evaluation Results (.csv)"]
```

Sources: 
- [docs/L1/Evaluation/readme.md:30-102]()

### Evaluating API Models

For models accessed via API services:

1. **Obtain API credentials**:
   - Get API key from model provider (e.g., InternLM official site)
   - Set API key in environment: `export INTERNLM_API_KEY=xxxxxxxxxxxxxxxxxxxxxxx`

2. **Configure model**:
   ```python
   # Example: puyu_api.py
   import os
   from opencompass.models import OpenAISDK

   internlm_url = 'https://internlm-chat.intern-ai.org.cn/puyu/api/v1/'
   internlm_api_key = os.getenv('INTERNLM_API_KEY')

   models = [
       dict(
           type=OpenAISDK,
           path='internlm2.5-latest',
           key=internlm_api_key,
           openai_api_base=internlm_url,
           rpm_verbose=True,
           query_per_second=0.16,
           max_out_len=1024,
           max_seq_len=4096,
           temperature=0.01,
           batch_size=1,
           retry=3,
       )
   ]
   ```

3. **Configure dataset**:
   ```python
   # Example: demo_cmmlu_chat_gen.py
   from mmengine import read_base

   with read_base():
       from ..cmmlu.cmmlu_gen_c13365 import cmmlu_datasets

   for d in cmmlu_datasets:
       d['abbr'] = 'demo_' + d['abbr']
       d['reader_cfg']['test_range'] = '[0:1]'  # Sample only 1 example
   ```

4. **Run evaluation**:
   ```bash
   python run.py --models puyu_api.py --datasets demo_cmmlu_chat_gen.py --debug
   ```

Sources: 
- [docs/L1/Evaluation/readme.md:30-95]()

### Evaluating Local Models

For models with accessible weights:

1. **Install required dependencies**:
   ```bash
   cd /root/opencompass
   conda activate opencompass
   conda install pytorch==2.3.1 torchvision==0.18.1 torchaudio==2.3.1 pytorch-cuda=12.1 -c pytorch -c nvidia -y
   apt-get update
   apt-get install cmake
   pip install protobuf==4.25.3

   # Fix dependency issues
   pip uninstall numpy -y
   pip install "numpy<2.0.0,>=1.23.4"
   pip uninstall pandas -y
   pip install "pandas<2.0.0"
   pip install onnxscript
   pip uninstall transformers -y
   pip install transformers==4.39.0
   ```

2. **Download evaluation datasets** (optional):
   ```bash
   cp /share/temp/datasets/OpenCompassData-core-20231110.zip /root/opencompass/
   unzip OpenCompassData-core-20231110.zip
   ```

3. **Configure model**:
   ```python
   # Example: hf_internlm2_5_1_8b_chat.py
   from opencompass.models import HuggingFacewithChatTemplate

   models = [
       dict(
           type=HuggingFacewithChatTemplate,
           abbr='internlm2_5-1_8b-chat-hf',
           path='/share/new_models/Shanghai_AI_Laboratory/internlm2_5-1_8b-chat/',
           max_out_len=2048,
           batch_size=8,
           run_cfg=dict(num_gpus=1),
       )
   ]
   ```

4. **Run evaluation**:
   ```bash
   python run.py --datasets ceval_gen --models hf_internlm2_5_1_8b_chat --debug
   ```

Sources: 
- [docs/L1/Evaluation/readme.md:102-182]()

### Deploying Local Models as API Services

You can deploy local models as API services using LMDeploy:

1. **Install LMDeploy**:
   ```bash
   pip install lmdeploy==0.6.1 openai==1.52.0
   ```

2. **Deploy model as API service**:
   ```bash
   lmdeploy serve api_server /share/new_models/Shanghai_AI_Laboratory/internlm2_5-1_8b-chat/ --server-port 23333
   ```

3. **Get registered model name**:
   ```python
   from openai import OpenAI
   client = OpenAI(
       api_key='sk-123456',  # Any value works for local deployment
       base_url="http://0.0.0.0:23333/v1"
   )
   model_name = client.models.list().data[0].id
   ```

4. **Configure model for evaluation**:
   ```python
   # Example: hf_internlm2_5_1_8b_chat_api.py
   from opencompass.models import OpenAI

   api_meta_template = dict(round=[
       dict(role='HUMAN', api_role='HUMAN'),
       dict(role='BOT', api_role='BOT', generate=True),
   ])

   models = [
       dict(
           abbr='InternLM-2.5-1.8B-Chat',
           type=OpenAI,
           path='/share/new_models/Shanghai_AI_Laboratory/internlm2_5-1_8b-chat/',  # Model name
           key='sk-123456',
           openai_api_base='http://0.0.0.0:23333/v1/chat/completions',
           meta_template=api_meta_template,
           query_per_second=1,
           max_out_len=2048,
           max_seq_len=4096,
           batch_size=8),
   ]
   ```

5. **Run evaluation**:
   ```bash
   opencompass --models hf_internlm2_5_1_8b_chat_api --datasets ceval_gen --debug
   ```

Sources: 
- [docs/L1/Evaluation/readme.md:212-283]()

## VLMEvalKit for Multimodal Model Evaluation

VLMEvalKit is designed for evaluating Large Vision-Language Models (LVLMs), supporting one-click evaluation across various benchmarks without heavy data preparation.

### VLMEvalKit Component Architecture

```mermaid
graph TD
    subgraph "VLMEvalKit Core"
        Config["vlmeval/config.py"] --> ModelRegistry["supported_VLM registry"]
        ModelRegistry --> ModelImplementations["Model Implementations"]
        ModelImplementations --> InternVLChat["InternVLChat class"]
        ModelImplementations --> OpenAIVLM["OpenAIVLM class"]
        
        DatasetConfig["vlmeval/utils/dataset_config.py"] --> DatasetRegistry["Dataset Registry"]
        DatasetRegistry --> DatasetLoaders["Dataset Loaders"]
        
        RunPy["run.py"] --> EvalEngine["Evaluation Engine"]
        EvalEngine --> Inference["Inference Module"]
        EvalEngine --> Metrics["Metrics Calculation"]
        
        JudgeLLM["Judge LLM"] --> ExactMatch["Exact Matching"]
        JudgeLLM --> LLMJudge["LLM-based Judging"]
    end
    
    Config --> RunPy
    DatasetConfig --> RunPy
    JudgeLLM --> EvalEngine
```

Sources: 
- [docs/L1/Evaluation/vlmevalkit.md:1-4]()
- [docs/L1/Evaluation/vlmevalkit.md:31-56]()

### Installation and Setup

```bash
git clone https://github.com/open-compass/VLMEvalKit.git
cd VLMEvalKit/
pip install -e .
pip install timm==1.0.11
```

To use API models or LLM-based judges, you'll need to set API keys in `$VLMEvalKit/.env` or as environment variables.

Sources: 
- [docs/L1/Evaluation/vlmevalkit.md:15-30]()

### Configuring Models

Models are configured in `vlmeval/config.py`:

```python
# Example: InternVL series configuration
internvl_series = {
    'InternVL-Chat-V1-5': partial(InternVLChat, model_path='OpenGVLab/InternVL-Chat-V1-5', version='V1.5'),
    'Mini-InternVL-Chat-2B-V1-5': partial(InternVLChat, model_path='OpenGVLab/Mini-InternVL-Chat-2B-V1-5', version='V1.5'),
    # InternVL2 series
    'InternVL2-1B': partial(InternVLChat, model_path='OpenGVLab/InternVL2-1B', version='V2.0'),
    'InternVL2-2B': partial(InternVLChat, model_path="/share/new_models/OpenGVLab/InternVL2-2B", version='V2.0'),
    'InternVL2-4B': partial(InternVLChat, model_path='OpenGVLab/InternVL2-4B', version='V2.0'),
}
```

Sources: 
- [docs/L1/Evaluation/vlmevalkit.md:31-54]()

### Running Evaluations

Use `run.py` with the following parameters:

- `--data`: Dataset names (e.g., MMBench_DEV_EN, MME, SEEDBench_IMG)
- `--model`: Model names (e.g., InternVL2-2B)
- `--mode`: Evaluation mode ('all' for inference and evaluation, 'infer' for inference only)
- `--work-dir`: Directory for storing results

Example:
```bash
python run.py --data MMBench_DEV_EN MME SEEDBench_IMG --model InternVL2-2B --verbose
```

Results are output in logs and saved as CSV files in your working directory.

Sources: 
- [docs/L1/Evaluation/vlmevalkit.md:62-87]()

### Using Local Language Models as Judges

To use a local model as the judging LLM:

1. **Deploy local model using LMDeploy**:
   ```bash
   lmdeploy serve api_server /share/new_models/Shanghai_AI_Laboratory/internlm2_5-1_8b-chat/ --cache-max-entry-count 0.4 --server-port 23333
   ```

2. **Get registered model name**:
   ```python
   from openai import OpenAI
   client = OpenAI(
       api_key='sk-123456',
       base_url="http://0.0.0.0:23333/v1"
   )
   model_name = client.models.list().data[0].id
   ```

3. **Configure environment variables**:
   ```
   OPENAI_API_KEY=sk-123456
   OPENAI_API_BASE=http://0.0.0.0:23333/v1/chat/completions
   LOCAL_LLM='/share/new_models/Shanghai_AI_Laboratory/internlm2_5-1_8b-chat'
   ```

4. **Run evaluation with local judge**:
   ```bash
   python run.py --data MMBench_DEV_EN MME SEEDBench_IMG --model InternVL2-2B --verbose
   ```

Sources: 
- [docs/L1/Evaluation/vlmevalkit.md:89-131]()

## Common Evaluation Benchmarks

### Language Model Benchmarks

| Benchmark | Description | Evaluation Format |
|-----------|-------------|-------------------|
| C-Eval    | Chinese evaluation suite for foundation models | Multiple-choice |
| CMMLU     | Chinese Multi-task Language Understanding | Multiple-choice |

### Multimodal Model Benchmarks

| Benchmark | Description | Evaluation Format |
|-----------|-------------|-------------------|
| MMBench_DEV_EN | English development set of MMBench | Image understanding with multiple-choice |
| MME | Multimodal Evaluation suite | Image understanding with multiple tasks |
| SEEDBench_IMG | Image understanding benchmark | Image understanding with multiple tasks |

Sources: 
- [docs/L1/Evaluation/readme.md:104-178]()
- [docs/L1/Evaluation/vlmevalkit.md:76-82]()

## Evaluation Process Flow

```mermaid
flowchart TD
    subgraph "Preparation"
        InstallTools["Install Evaluation Tools"] --> SetupEnv["Setup Environment"]
        SetupEnv --> ConfigModel["Configure Model"]
        ConfigModel --> ConfigDataset["Configure Dataset"]
    end

    subgraph "Evaluation Pipeline"
        RunCommand["Run Evaluation Command"] --> ModelLoad["Model Loading"]
        ModelLoad --> DataLoader["Dataset Loading"]
        DataLoader --> InferenceRun["Inference"]
        InferenceRun --> ResultProcess["Result Processing"]
        ResultProcess --> MetricCalc["Metric Calculation"]
    end
    
    Preparation --> EvaluationPipeline
    EvaluationPipeline --> Results["View Results (.csv)"]
```

Sources: 
- [docs/L1/Evaluation/readme.md:30-95]()
- [docs/L1/Evaluation/readme.md:102-182]()
- [docs/L1/Evaluation/vlmevalkit.md:62-87]()

This page covers the essential tools and methods for evaluating both language models and multimodal models in the InternLM ecosystem. For information about fine-tuning models, see [XTuner Fine-tuning](#2.2.3).

---

# Page: L2: Advanced Applications

# L2: Advanced Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/L2/Agent/readme.md](docs/L2/Agent/readme.md)
- [docs/L2/Agent/task.md](docs/L2/Agent/task.md)

</details>



## Purpose and Scope

This document provides an overview of the advanced applications taught in the L2 level of the InternLM Camp educational framework. These applications represent sophisticated implementations that build upon fundamental concepts from [L0: Fundamental Tools](#2.1) and [L1: Basic Applications](#2.2). L2 focuses on complex AI systems including multi-agent frameworks, model deployment, multimodal applications, and specialized search technologies.

## Overview of L2 Components

The L2 level consists of the following advanced application components:

```mermaid
flowchart TD
    L2["L2: Advanced Applications"] --> Agent["Lagent Multi-Agent System"]
    L2 --> Deploy["LMDeploy Quantization & Deployment"]
    L2 --> Multimodal["InternVL Multimodal Applications"]
    L2 --> Search["MindSearch Implementation"]
    L2 --> KB["茴香豆 Enterprise Knowledge Base Q&A"]
    
    Agent --> AgentBasics["Agent Concepts"]
    Agent --> CustomTools["Custom Tool Building"]
    Agent --> MultiAgents["Multi-Agent Coordination"]
    
    Deploy --> Quantization["Model Quantization"]
    Deploy --> Performance["Performance Optimization"]
    
    Multimodal --> VLMDeploy["Model Deployment"]
    Multimodal --> VLMTuning["Fine-tuning Techniques"]
    
    Search --> SearchEngine["AI-Powered Search"]
    
    KB --> QASystem["Knowledge Base QA"]
```

Sources: [README.md:41-47](). [docs/L2/Agent/readme.md:1-2]()

## Lagent Multi-Agent System

Lagent is a lightweight open-source framework for efficiently building intelligent agents based on large language models. It provides a structured approach to developing agents that can interact with various tools to enhance the capabilities of language models.

### Agent Fundamentals

An agent is defined as an entity that can autonomously perceive its environment and take actions based on those perceptions. In the context of large language models, agents serve as a bridge between model capabilities and real-world interactions.

Key characteristics of agents include:
- **Autonomy**: Making decisions without external intervention
- **Interactivity**: Exchanging information with the environment
- **Adaptability**: Adjusting behavior based on environmental changes
- **Goal-orientation**: Focusing actions on achieving specific objectives

```mermaid
flowchart LR
    subgraph "Agent Architecture"
        LLM["Language Model\n(GPTAPI)"] --> Agent["Agent\n(AgentForInternLM)"]
        Agent --> Tools["Tools\n(ArxivSearch, WeatherQuery, etc.)"]
        Tools --> Environment["Environment"]
        Environment --> Agent
    end
```

Sources: [docs/L2/Agent/readme.md:3-39]()

### Lagent Framework Overview

The Lagent framework supports multiple agent paradigms including AutoGPT and ReAct. It includes built-in tools such as:

- Arxiv search
- Bing maps
- Google Scholar search
- Google search
- Interactive IPython interpreter
- Python interpreter
- PPT generation

```mermaid
flowchart TD
    subgraph "Lagent Code Structure"
        LagentFramework["lagent/"]
        LagentFramework --> Agents["lagent/agents/\n(Agent classes)"]
        LagentFramework --> Actions["lagent/actions/\n(Tool implementations)"]
        LagentFramework --> Prompts["lagent/prompts/\n(Templates & Parsers)"]
        LagentFramework --> Schema["lagent/schema/\n(Data structures)"]
        LagentFramework --> Hooks["lagent/hooks/\n(Message processors)"]
        LagentFramework --> LLMs["lagent/llms/\n(Model interfaces)"]
    end
```

Sources: [docs/L2/Agent/readme.md:45-63]()

### Agent Paradigms

Lagent supports two main categories of tool calling capabilities:

#### Universal Agent Paradigms
These paradigms don't require special tokens to define tool calling boundaries. Instead, they rely on the model's instruction-following capabilities.

- **ReAct** (Reason + Action): Alternates between reasoning steps and action steps until reaching a final result
- **ReWoo** (Reason without Observation): Generates a complete tool chain for execution, reducing redundancy and token consumption

#### Model-Specific Agent Paradigms
These paradigms use special tokens (like `<|action_start|>` and `<|action_end|>` in InternLM2) to explicitly mark tool calling boundaries.

Sources: [docs/L2/Agent/readme.md:67-110]()

### Hands-On Implementation

#### Environment Setup

To set up the environment for Lagent:

```bash
conda create -n lagent python=3.10 -y
conda activate lagent
conda install pytorch torchvision torchaudio pytorch-cuda -c pytorch -c nvidia -y
pip install termcolor streamlit class_registry datasets
git clone https://github.com/InternLM/lagent.git
cd lagent && git checkout e304e5d && pip install -e . && cd ..
pip install griffe==0.48.0
```

Sources: [docs/L2/Agent/readme.md:132-162]()

#### Building a Basic Agent

The implementation involves:

1. Creating a web interface with Streamlit
2. Setting up API access to InternLM2.5
3. Configuring plugins like ArxivSearch
4. Handling user interactions

Key code components:
- `GPTAPI` class: Encapsulates API calls to language models
- `StreamlitUI` class: Manages the user interface
- `AgentForInternLM` class: Coordinates between the LLM and tools

The basic workflow consists of:
1. Initializing the agent with appropriate models and plugins
2. Processing user input through the agent
3. Rendering the agent's response in the UI

Sources: [docs/L2/Agent/readme.md:166-430]()

#### Custom Tool Development

Creating custom tools in Lagent requires:

1. Inheriting from `BaseAction` class
2. Implementing the `run` method (or individual tool functions)
3. Decorating methods with `@tool_api`

Example of a custom Weather Query tool that calls the QWeather API:

```mermaid
flowchart TD
    subgraph "Custom Tool Integration"
        UserQuery["User Query\n(e.g., 'What's the weather in Shanghai?')"]
        UserQuery --> |"Processed by"| AgentEntity["AgentForInternLM"]
        AgentEntity --> |"Identifies need for"| WeatherTool["WeatherQuery\n(BaseAction subclass)"]
        WeatherTool --> |"Makes API call to"| QWeatherAPI["QWeather API"]
        QWeatherAPI --> |"Returns data to"| WeatherTool
        WeatherTool --> |"Formats and returns to"| AgentEntity
        AgentEntity --> |"Generates response for"| User["User Interface"]
    end
```

The custom tool requires:
- Registration in `lagent/actions/__init__.py`
- Configuration in the agent setup code

Sources: [docs/L2/Agent/readme.md:438-604]()

#### Multi-Agent System Implementation

Lagent supports building complex multi-agent systems where specialized agents collaborate to accomplish tasks. A blog writing system example includes:

1. **Content Generator Agent**: Creates initial content based on a topic
2. **Critic Agent**: Reviews content and suggests improvements with literature references
3. **Workflow Management**: Coordinates the agents' interactions

```mermaid
flowchart TD
    subgraph "Multi-Agent Blog System"
        User["User Input\n(Topic)"] --> AsyncBlogger["AsyncBlogger\n(Coordinator)"]
        
        subgraph "Agent Interaction Flow"
            AsyncBlogger --> |"Step 1: Generate"| WriterAgent["Writer Agent\n(Internal LLM)"]
            WriterAgent --> |"Initial Content"| CriticAgent["Critic Agent\n(Internal LLM)"]
            CriticAgent --> |"Feedback & References"| ArxivTool["ArxivSearch Tool"]
            ArxivTool --> |"Literature"| WriterAgent
            WriterAgent --> |"Final Content"| FinalOutput["Final Blog Post"]
        end
        
        FinalOutput --> User
    end
```

Key components:
- `AsyncBlogger` class: Manages the multi-agent workflow
- `Agent` instances with different prompts for specific roles
- `PrefixedMessageHook` for message transformation between agents

Sources: [docs/L2/Agent/readme.md:622-883]()

#### Deployment to Hugging Face Spaces

The deployment process includes:
1. Creating a Hugging Face Space with Streamlit SDK
2. Setting up environment variables or secrets for API keys
3. Implementing a multi-page navigation system
4. Managing dependencies with a requirements.txt file

Sources: [docs/L2/Agent/readme.md:887-1073]()

## LMDeploy Quantization and Deployment

LMDeploy is an advanced toolkit for deploying large language models with optimized performance. It focuses on model quantization and serving techniques to improve inference efficiency.

Key features include:
- Quantization techniques for model optimization
- Performance tuning for inference speed
- Deployment strategies for various hardware configurations

Sources: [README.md:44]()

## InternVL Multimodal Applications

InternVL is a multimodal model that combines vision and language understanding. This section covers its deployment and fine-tuning for practical applications.

Key aspects include:
- Multimodal model architecture
- Deployment strategies for vision-language tasks
- Fine-tuning techniques for specialized use cases

Sources: [README.md:45]()

## MindSearch Implementation

MindSearch is an AI-powered search engine that provides advanced information retrieval capabilities using large language models.

The implementation focuses on:
- Search engine architecture
- Integration with language models
- Result ranking and presentation
- Deployment and scaling strategies

Sources: [README.md:47]()

## 茴香豆 Enterprise Knowledge Base Q&A

茴香豆 (Huixiangdou) is an enterprise-level knowledge base question answering tool built on large language models.

Key components include:
- Knowledge base construction and management
- Question processing and understanding
- Answer generation with citations
- Enterprise integration considerations

Sources: [README.md:46]()

## System Integration

The advanced applications in L2 are interconnected within the broader InternLM ecosystem:

```mermaid
flowchart TD
    subgraph "InternLM Ecosystem"
        LLM["InternLM2 Models"] --> Deploy["LMDeploy"]
        LLM --> Agents["Lagent Multi-Agent"]
        
        VLM["InternVL Multimodal"] --> MM_Deploy["Multimodal Deployment"]
        VLM --> MM_Tuning["Multimodal Fine-tuning"]
        
        LLM --> Search["MindSearch"]
        LLM --> KB["茴香豆 Knowledge Base"]
        
        subgraph "Advanced Applications (L2)"
            Agents
            Deploy
            MM_Deploy
            MM_Tuning
            Search
            KB
        end
    end
```

Sources: [README.md:41-47]()

These advanced applications represent the cutting edge of large language model capabilities, enabling sophisticated AI systems that can perform complex tasks through tool integration, multimodal understanding, optimized deployment, and specialized use cases.

---

# Page: Lagent Multi-Agent System

# Lagent Multi-Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/L2/Agent/readme.md](docs/L2/Agent/readme.md)
- [docs/L2/Agent/task.md](docs/L2/Agent/task.md)

</details>



This page documents the Lagent framework - a lightweight open-source agent framework for building intelligent systems based on large language models (LLMs). Lagent enables developers to create both single agents with enhanced capabilities through external tools, and multi-agent systems where multiple specialized agents collaborate to accomplish complex tasks.

For information about LMDeploy, see [2.3.3](#2.3.3). For information about RAG implementation, see [2.2.2](#2.2.2).

## 1. Agent Fundamentals

An agent is **an entity capable of autonomously perceiving its environment and taking actions based on those perceptions**, functioning as a system that takes perception sequences as input and produces actions as output. Agents can exist as software (chatbots, recommendation systems) or in physical form (self-driving vehicles, robots).

Key agent characteristics:
- **Autonomy**: Can make decisions without external intervention
- **Interactivity**: Exchanges information with the environment
- **Adaptability**: Adjusts behavior based on environmental changes
- **Goal-orientation**: All behaviors are directed toward achieving specific goals

```mermaid
graph TD
    Agent["Agent"] --> Perception["Environment Perception"]
    Agent --> Reasoning["Reasoning Process"]
    Agent --> Action["Action Execution"]
    
    Perception --> Reasoning
    Reasoning --> Action
    Action --> Perception
    
    classDef default stroke-width:2px;
```

Sources: [docs/L2/Agent/readme.md:4-17]()

## 2. Lagent Architecture

Lagent is designed as a modular framework that integrates large language models with external tools to create intelligent agents. The architecture primarily consists of agent handlers, action executors, and prompt parsers.

```mermaid
graph TD
    subgraph "Lagent Framework"
        LLM["Large Language Model\n(GPTAPI/InternLM2)"]
        Actions["Actions/Tools"]
        Agent["Agent Handler"]
        Parser["PluginParser"]
    end
    
    User["User Input"] --> Agent
    Agent --> LLM
    LLM --> Parser
    Parser --> Actions
    Actions --> Agent
    Agent --> Response["Response to User"]
    
    classDef default stroke-width:2px;
```

Lagent supports multiple agent paradigms including:

1. **ReAct (Reason + Action)**: Alternates between reasoning and action execution
   - **Reason**: Analyzes task context and determines next steps
   - **Action**: Executes concrete tool calls based on reasoning

2. **ReWoo (Reason without Observation)**: Generates complete tool chains upfront
   - More efficient by reducing token consumption and execution time
   - Planning and execution are decoupled

Sources: [docs/L2/Agent/readme.md:60-96]()

## 3. Lagent Components

The framework consists of several core components:

```mermaid
classDiagram
    class BaseAction {
        +name: str
        +description: str
        +run(parameters) ActionReturn
    }
    
    class Agent {
        +llm: BaseAPILLM
        +plugins: List
        +name: str
        +__call__(message) AgentMessage
    }
    
    class GPTAPI {
        +model_type: str
        +api_base: str
        +key: str
        +generate(prompt) str
    }
    
    class PluginParser {
        +template: str
        +prompt: str
        +parse(text) dict
    }
    
    BaseAction <|-- ArxivSearch
    BaseAction <|-- WeatherQuery
    Agent --> GPTAPI
    Agent --> BaseAction
    Agent --> PluginParser
    
    classDef default stroke-width:2px;
```

### 3.1 Actions and Tools

Lagent provides various built-in tools to enhance LLM capabilities:

- **Arxiv Search**: Searches academic papers on Arxiv
- **Bing Maps**: Provides geographical information
- **Google Scholar/Search**: Searches academic papers and web content
- **Python Interpreters**: Executes Python code (Interactive and non-interactive)
- **PPT**: Creates presentation slides
- **Custom tools**: User-defined tools like WeatherQuery

Creating custom tools involves these steps:
1. Inherit from `BaseAction` class
2. Implement the `run` method for tool functionality
3. Optionally decorate with `@tool_api` for parameter validation

Sources: [docs/L2/Agent/readme.md:46-58](), [docs/L2/Agent/readme.md:178-180](), [docs/L2/Agent/readme.md:480-557]()

## 4. Building Single Agents with Lagent

Creating a single agent involves configuring the LLM connection, defining available tools, and implementing the agent handler.

The example implementation demonstrates a weather query agent that integrates with an external weather API:

```mermaid
flowchart TB
    subgraph "Weather Query Agent Implementation"
        WeatherQuery["WeatherQuery Class"] --> BaseAction["BaseAction Base Class"]
        WeatherQueryRun["run(location) Method"] --> WeatherAPI["Weather API Call"]
        WeatherAPI --> ResponseParsing["Parse API Response"]
        ResponseParsing --> FormattedResult["Formatted Weather Data"]
    end
    
    subgraph "Agent Demo Application"
        GPTAPI["GPTAPI Connection"] --> APIAuth["API Authentication"]
        ActionList["Register Actions/Tools"] --> WeatherQuery
        ActionList --> ArxivSearch["ArxivSearch Tool"]
        StreamlitUI["Streamlit User Interface"] --> UserInput["User Query Input"]
        UserInput --> AgentHandler["Agent Call Handler"]
        AgentHandler --> GPTAPI
        GPTAPI --> ActionExecution["Action Execution"]
        ActionExecution --> ResponseGeneration["Response Generation"]
    end
    
    classDef default stroke-width:2px;
```

The implementation consists of:

1. **WeatherQuery class**: Custom action that inherits from BaseAction
2. **GPTAPI integration**: Connects to InternLM2.5 API
3. **Streamlit UI**: Provides user interface for agent interaction
4. **Agent handler**: Manages conversation flow and tool invocation

Sources: [docs/L2/Agent/readme.md:438-613]()

## 5. Multi-Agent Systems with Lagent

Multi-agent systems involve multiple specialized agents collaborating to solve complex tasks. Lagent supports creating these systems by enabling inter-agent communication and coordination.

The blog writing system example demonstrates a multi-agent implementation with writer and critic agents:

```mermaid
sequenceDiagram
    participant User
    participant Writer as "Writer Agent"
    participant Critic as "Critic Agent"
    participant ArxivSearch as "Arxiv Search Tool"
    
    User->>Writer: Request Blog Post
    Writer->>Writer: Generate Initial Content
    Writer->>Critic: Send Content for Review
    Critic->>Critic: Analyze Content
    Critic->>ArxivSearch: Search Relevant Literature
    ArxivSearch->>Critic: Return Literature
    Critic->>Writer: Provide Feedback & References
    Writer->>Writer: Revise Content
    Writer->>User: Deliver Final Blog Post
    
    Note over Writer,Critic: Communication via AgentMessage objects
```

Key components of the multi-agent blog system:

1. **AsyncBlogger class**: Coordinates the multi-agent workflow
2. **Writer agent**: Generates initial content based on user prompt
3. **Critic agent**: Reviews content and suggests improvements with literature references
4. **Communication flow**: Structured as a three-step process (generate, critique, revise)

The system uses hooks to manage inter-agent communication, with the `PrefixedMessageHook` prepending context to messages between agents.

Sources: [docs/L2/Agent/readme.md:622-883]()

## 6. Implementation Examples

### 6.1 Custom Weather Query Tool

The WeatherQuery tool demonstrates how to create custom capabilities by integrating external APIs:

```python
class WeatherQuery(BaseAction):
    def __init__(self):
        super().__init__()
        self.api_key = os.getenv("weather_token")
        
    @tool_api
    def run(self, location: str) -> dict:
        """
        Query real-time weather information.
        
        Args:
            location (str): Location name or coordinates
            
        Returns:
            dict: Weather information dictionary
        """
        # Implementation calls weather API and formats response
```

The tool converts location names to coordinates, fetches weather data, and returns structured information including temperature, wind direction, humidity, etc.

Sources: [docs/L2/Agent/readme.md:480-557]()

### 6.2 Multi-Agent Blog Writing System

The blog writing system demonstrates agent collaboration:

```python
class AsyncBlogger:
    def __init__(self, model_type, api_base, writer_prompt, critic_prompt, critic_prefix='', max_turn=2):
        # Initialize LLM and agents
        self.llm = GPTAPI(
            model_type=model_type,
            api_base=api_base,
            key=YOUR_TOKEN_HERE,
            max_new_tokens=4096,
        )
        self.writer = Agent(self.llm, writer_prompt, name='写作者')
        self.critic = Agent(
            self.llm,
            critic_prompt,
            name='批评者',
            hooks=[PrefixedMessageHook(critic_prefix, ['写作者'])]
        )
```

The workflow consists of:
1. Content generation by writer agent
2. Content review and recommendation by critic agent
3. Content revision by writer agent based on feedback

Sources: [docs/L2/Agent/readme.md:689-785]()

## 7. Deployment Options

Lagent applications can be deployed in various ways:

1. **Local Development**:
   - Run with Streamlit for interactive UI
   - Use port forwarding for remote access

2. **Hugging Face Spaces**:
   - Environment variable management for API keys
   - Multiple page navigation for different agent demos

The deployment process involves:
- Setting up environment variables for API keys
- Creating a Streamlit application entry point
- Managing dependencies through requirements.txt
- Handling user authentication for API access

Sources: [docs/L2/Agent/readme.md:886-1073]()

## 8. Integration with InternLM Ecosystem

Lagent is positioned within the InternLM ecosystem as an advanced application framework in the L2 level. It leverages the InternLM2.5 models through API integration and can be extended with other components of the ecosystem.

```mermaid
graph TD
    subgraph "InternLM Ecosystem"
        LLM["InternLM2.5 Models"]
        Lagent["Lagent Multi-Agent Framework"]
        LlamaIndex["LlamaIndex RAG"]
        LMDeploy["LMDeploy"]
        
        LLM --> Lagent
        LLM --> LlamaIndex
        LLM --> LMDeploy
        
        LlamaIndex -.-> Lagent
        
        subgraph "Lagent Components"
            Agent["Agent Classes"]
            Actions["Action Classes"]
            Parser["Plugin Parser"]
            
            Agent --> Actions
            Agent --> Parser
        end
    end
    
    classDef default stroke-width:2px;
```

Lagent can be combined with other InternLM components:
- Use RAG (Retrieval-Augmented Generation) with LlamaIndex for knowledge enhancement
- Deploy agents with LMDeploy for production environments
- Integrate with InternVL for multimodal capabilities

Sources: [README.md:42-43]()

## 9. Summary

Lagent provides a flexible framework for building both single agents and multi-agent systems powered by large language models. Its modular architecture allows for easy extension through custom tools and specialized agents that can collaborate to solve complex tasks.

Key advantages of the Lagent framework:
- Lightweight and easy to integrate with InternLM models
- Support for various agent paradigms (ReAct, ReWoo)
- Extensible through custom actions and tools
- Built-in support for multi-agent communication
- Simple deployment options via Streamlit and Hugging Face Spaces

For developers looking to build advanced AI applications with agent capabilities, Lagent offers a structured approach to leverage large language models for autonomous and collaborative task execution.

---

# Page: InternVL Deployment and Fine-tuning

# InternVL Deployment and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L2/InternVL/README.md](docs/L2/InternVL/README.md)
- [docs/L2/InternVL/easy_README.md](docs/L2/InternVL/easy_README.md)
- [docs/L2/InternVL/task.md](docs/L2/InternVL/task.md)

</details>



## Purpose and Scope

This document provides a comprehensive guide to deploying and fine-tuning InternVL, a multimodal vision-language model in the InternLM ecosystem. It covers environment setup, deployment using LMDeploy, fine-tuning with XTuner, and practical applications with the FoodieQA dataset. For information about other advanced applications in the InternLM Camp Educational Framework, see [L2: Advanced Applications](#2.3).

## 1. System Architecture

InternVL is a multimodal model that processes both images and text, generating responses that incorporate visual understanding. It integrates with deployment tools (LMDeploy) for inference and fine-tuning frameworks (XTuner) for customization.

### InternVL Architecture and Component Integration

```mermaid
graph TD
    subgraph "InternVL_System"
        direction TB
        VisionEncoder["VisionEncoder"]
        Projector["Vision-Language Projector"]
        LLM["InternLM2 Language Model"]
    end

    subgraph "Deployment_Tools"
        direction TB
        Pipeline["lmdeploy.pipeline"]
        TurbomindEngine["TurbomindEngineConfig"]
        GenerationConfig["GenerationConfig"]
    end

    subgraph "Fine-tuning_Framework"
        direction TB
        XTuner["XTuner"]
        LoRA["LoRA Adapters"]
        DeepSpeed["DeepSpeed Integration"]
    end

    ImageInput["Image Input"] --> VisionEncoder
    TextInput["Text Prompt"] --> LLM
    VisionEncoder --> Projector
    Projector --> LLM
    LLM --> Response["Multimodal Response"]
    
    InternVL_System --> Pipeline
    Pipeline --> TurbomindEngine
    TurbomindEngine --> GenerationConfig
    
    InternVL_System --> XTuner
    XTuner --> LoRA
    LoRA --> DeepSpeed
```

Sources: [docs/L2/InternVL/README.md:79-108]()

## 2. Environment Setup

Setting up proper environments for both training and inference is essential.

### 2.1 Training Environment

```bash
conda create --name xtuner-env python=3.10 -y
conda activate xtuner-env
pip install xtuner==0.1.23 timm==1.0.9
pip install 'xtuner[deepspeed]'
pip install torch==2.4.1 torchvision==0.19.1 torchaudio==2.4.1 --index-url https://download.pytorch.org/whl/cu121
pip install transformers==4.39.0 tokenizers==0.15.2 peft==0.13.2 datasets==3.1.0 accelerate==1.2.0 huggingface-hub==0.26.5
```

Sources: [docs/L2/InternVL/README.md:51-66]()

### 2.2 Inference Environment

```bash
conda create -n lmdeploy python=3.10 -y
conda activate lmdeploy
pip install lmdeploy==0.6.1 gradio==4.44.1 timm==1.0.9
```

Sources: [docs/L2/InternVL/README.md:73-77]()

## 3. LMDeploy Deployment

LMDeploy allows efficient inference and deployment of InternVL models.

### 3.1 Core Deployment Components and Flow

```mermaid
graph TD
    subgraph "LMDeploy_Pipeline"
        direction TB
        Import["Import Libraries"]
        LoadModel["Load InternVL Model"]
        InitializePipeline["Initialize Pipeline"]
        ConfigureGeneration["Configure Generation Parameters"]
        CreateChatSession["Create Chat Session"]
        ProcessResponse["Process Response"]
    end
    
    subgraph "Code_Entities"
        direction TB
        lmdeploy_import["from lmdeploy import pipeline, TurbomindEngineConfig"]
        image_load["from lmdeploy.vl import load_image"]
        pipeline_init["pipe = pipeline(model_path, backend_config=TurbomindEngineConfig())"]
        load_image["image = load_image('path')"]
        gen_config["GenerationConfig(top_p=0.8, temperature=0.8)"]
        chat_method["pipe.chat(('prompt', image), gen_config)"]
    end
    
    Import --> lmdeploy_import
    Import --> image_load
    LoadModel --> pipeline_init
    InitializePipeline --> load_image
    ConfigureGeneration --> gen_config
    CreateChatSession --> chat_method
    
    lmdeploy_import --> LoadModel
    pipeline_init --> InitializePipeline
    load_image --> ConfigureGeneration
    gen_config --> CreateChatSession
    chat_method --> ProcessResponse
```

Sources: [docs/L2/InternVL/README.md:85-108]()

### 3.2 Basic Usage

The core code for deploying InternVL with LMDeploy includes:

```python
# Import dependencies
from lmdeploy import pipeline, TurbomindEngineConfig, GenerationConfig
from lmdeploy.vl import load_image

# Initialize the pipeline with your model
model_path = "your_model_path"
pipe = pipeline(model_path, backend_config=TurbomindEngineConfig(session_len=8192))

# Load an image
image = load_image('your_image_path')

# Configure generation parameters
gen_config = GenerationConfig(top_p=0.8, temperature=0.8)

# Start a chat session
sess = pipe.chat(('describe this image', image), gen_config=gen_config)
print(sess.response.text)

# Continue the conversation
sess = pipe.chat('What is in the image?', session=sess, gen_config=gen_config)
print(sess.response.text)
```

Sources: [docs/L2/InternVL/README.md:88-108]()

### 3.3 Web Application Deployment

To deploy a web interface for interacting with InternVL:

1. Clone the repository:
   ```bash
   git clone https://github.com/Control-derek/InternVL2-Tutorial.git
   cd InternVL2-Tutorial
   ```

2. Configure the model path in `demo.py`

3. Run the demo:
   ```bash
   conda activate lmdeploy
   python demo.py
   ```

Sources: [docs/L2/InternVL/README.md:116-138]()

### 3.4 Troubleshooting

If you encounter errors when using multiple images or handling multi-turn conversations, there's a known issue with the engine.py file. The solution involves:

1. Locating lines 126-127 in the engine.py file
2. Adding `self._create_event_loop_task()` after these lines

This workaround is documented in [GitHub issue #2101](https://github.com/InternLM/lmdeploy/issues/2101).

Sources: [docs/L2/InternVL/README.md:152-170]()

## 4. XTuner Fine-tuning

XTuner allows fine-tuning InternVL for improved performance on specific domains.

### 4.1 Fine-tuning Workflow

```mermaid
graph TD
    subgraph "XTuner_Workflow"
        direction TB
        ConfigSetup["Configuration Setup"]
        DatasetPrep["Dataset Preparation"]
        Training["Training with DeepSpeed"]
        ModelConversion["Model Conversion"]
        Evaluation["Evaluation & Testing"]
    end
    
    subgraph "Code_Components"
        direction TB
        config_file["internvl_v2_internlm2_2b_lora_finetune_food.py"]
        data_process["process_food.py"]
        train_cmd["xtuner train <config_file> --deepspeed deepspeed_zero2"]
        convert_cmd["convert_to_official.py <config> <checkpoint> <output_dir>"]
        demo_py["demo.py (update MODEL_PATH)"]
    end
    
    ConfigSetup --> config_file
    DatasetPrep --> data_process
    Training --> train_cmd
    ModelConversion --> convert_cmd
    Evaluation --> demo_py
    
    config_file --> Training
    data_process --> Training
    train_cmd --> ModelConversion
    convert_cmd --> Evaluation
```

Sources: [docs/L2/InternVL/README.md:174-196](), [docs/L2/InternVL/README.md:302-307]()

### 4.2 Configuration Setup

Prepare a configuration file for XTuner:

```bash
cp /root/InternVL2-Tutorial/xtuner_config/internvl_v2_internlm2_2b_lora_finetune_food.py /root/xtuner/xtuner/configs/internvl/v2/
```

Key parameters in the configuration file include:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `path` | Path to pre-trained model | `/root/share/pretrained_models/internvl/internvl-v2-internlm2-2b` |
| `data_root` | Dataset root directory | `/root/share/datasets/FoodieQA` |
| `max_length` | Maximum token length | 2048 |
| `batch_size` | Training batch size | 1 |
| `accumulative_counts` | Gradient accumulation steps | 16 |
| `max_epochs` | Training epochs | 10 |
| `lr` | Learning rate | 3.5e-5 |
| `r` | LoRA rank | 16 |
| `lora_alpha` | LoRA scaling factor | 32 |
| `lora_dropout` | LoRA dropout rate | 0.05 |

Sources: [docs/L2/InternVL/README.md:197-240]()

### 4.3 Dataset Preparation

For this guide, we use the FoodieQA dataset for fine-tuning food recognition capabilities:

1. Option 1: Download from Hugging Face (requires login and approval):
   ```bash
   huggingface-cli login
   huggingface-cli download --repo-type dataset --resume-download lyan62/FoodieQA --local-dir /root/huggingface/FoodieQA --local-dir-use-symlinks False
   ```
   
   Then process the data:
   ```bash
   python process_food.py
   ```

2. Option 2: Use the pre-processed dataset at `/root/share/datasets/FoodieQA`

Sources: [docs/L2/InternVL/README.md:243-286]()

### 4.4 Training Process

Start the fine-tuning process:

```bash
xtuner train internvl_v2_internlm2_2b_lora_finetune_food --deepspeed deepspeed_zero2
```

If XTuner cannot find the configuration file, specify the full path:

```bash
xtuner train /root/xtuner/xtuner/configs/internvl/v2/internvl_v2_internlm2_2b_lora_finetune_food.py --deepspeed deepspeed_zero2
```

Sources: [docs/L2/InternVL/README.md:302-316]()

### 4.5 Model Conversion

After fine-tuning, convert the checkpoint to the format required for inference:

```bash
python xtuner/configs/internvl/v1_5/convert_to_official.py \
    xtuner/configs/internvl/v2/internvl_v2_internlm2_2b_lora_finetune_food.py \
    ./work_dirs/internvl_v2_internlm2_2b_lora_finetune_food/iter_640.pth \
    ./work_dirs/internvl_v2_internlm2_2b_lora_finetune_food/lr35_ep10/
```

Sources: [docs/L2/InternVL/README.md:323-327]()

## 5. Practical Applications

The fine-tuned InternVL model demonstrates improved domain-specific capabilities, particularly in food recognition.

### 5.1 Testing the Fine-tuned Model

To test your fine-tuned model:

1. Update the `MODEL_PATH` in demo.py to point to your fine-tuned model
2. Run the web interface:
   ```bash
   cd /root/InternVL2-Tutorial
   conda activate lmdeploy
   python demo.py
   ```

Sources: [docs/L2/InternVL/README.md:330-343]()

### 5.2 Performance Improvements

The fine-tuned model shows significant improvements in food recognition tasks:

| Case | Before Fine-tuning | After Fine-tuning |
|------|-------------------|-------------------|
| 肠粉 (Rice noodle rolls) | Misidentified as dumplings | Correctly identified with cultural context |
| 锅包肉 (Northeastern Chinese dish) | Unable to recognize | Correctly identified with preparation details |

Sources: [docs/L2/InternVL/README.md:345-366]()

## 6. Summary

This guide has covered:

1. Setting up training and inference environments for InternVL
2. Deploying InternVL using LMDeploy for inference
3. Fine-tuning InternVL with XTuner on the FoodieQA dataset
4. Testing and comparing the performance of the fine-tuned model

By following these steps, you can deploy and customize InternVL for specific domain applications, particularly enhancing its visual recognition capabilities in specialized areas.

Sources: [docs/L2/InternVL/README.md](), [docs/L2/InternVL/easy_README.md](), [docs/L2/InternVL/task.md]()

---

# Page: MindSearch Implementation

# MindSearch Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L2/MindSearch/readme.md](docs/L2/MindSearch/readme.md)
- [docs/L2/MindSearch/task.md](docs/L2/MindSearch/task.md)

</details>



This document covers the implementation and deployment of MindSearch, an open-source AI search engine framework comparable to Perplexity.ai Pro. It explains how to set up MindSearch locally and deploy it to Hugging Face Spaces.

## 1. Introduction to MindSearch

MindSearch is an AI search engine framework that allows users to build their own search engines powered by large language models (LLMs). It can work with both closed-source LLMs (such as GPT and Claude) and open-source models like InternLM2.5, which has been specially optimized for the MindSearch framework.

### Key Features

- Comprehensive question answering through web search integration
- Deep knowledge exploration by processing hundreds of web pages
- Transparent solution paths showing thinking process and search keywords
- Multiple user interface options (React, Gradio, Streamlit, local debugging)
- Dynamic graph construction that breaks queries into sub-problems

```mermaid
flowchart TD
    subgraph "MindSearch Framework"
        UI["User Interfaces"]
        BE["Backend Engine"]
        GC["Graph Constructor"]
    end
    
    subgraph "External Services"
        LLM["Large Language Models"]
        SE["Search Engines"]
    end
    
    User --> UI
    UI --> BE
    BE --> GC
    GC --> BE
    BE --> LLM
    BE --> SE
    SE --> BE
    BE --> UI
    
    UI --> |"Multiple Options"| UI1["React UI"]
    UI --> |"Multiple Options"| UI2["Gradio UI"]
    UI --> |"Multiple Options"| UI3["Streamlit UI"]
    
    SE --> |"Multiple Options"| SE1["DuckDuckGoSearch"]
    SE --> |"Multiple Options"| SE2["BingSearch"]
    SE --> |"Multiple Options"| SE3["TencentSearch"]
    SE --> |"Multiple Options"| SE4["GoogleSearch"]
    
    LLM --> |"Multiple Options"| LLM1["InternLM2.5"]
    LLM --> |"Multiple Options"| LLM2["GPT/Claude"]
```

Sources: [docs/L2/MindSearch/readme.md:12-26]()

## 2. System Architecture

MindSearch uses a client-server architecture with a clear separation between frontend and backend components. The backend handles the LLM integration, search engine queries, and dynamic graph construction, while the frontend provides the user interface.

### 2.1 Component Interaction

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend (Gradio)"
    participant Backend as "Backend Engine"
    participant GraphConstructor as "Graph Constructor"
    participant LLM as "LLM API (InternLM2.5)"
    participant SearchEngine as "Search Engine API"
    
    User->>Frontend: Submit query
    Frontend->>Backend: Forward query
    Backend->>GraphConstructor: Break down query
    GraphConstructor->>Backend: Return subproblems
    
    loop For each subproblem
        Backend->>SearchEngine: Request search results
        SearchEngine->>Backend: Return search results
        Backend->>LLM: Generate analysis with context
        LLM->>Backend: Return response
    end
    
    Backend->>Frontend: Return complete answer
    Frontend->>User: Display results
```

Sources: [docs/L2/MindSearch/readme.md:24-26]()

### 2.2 Dynamic Graph Construction

One of MindSearch's key features is its ability to break down complex queries into subproblems represented as a graph structure. This approach allows for more comprehensive and accurate responses.

```mermaid
graph TD
    subgraph "Dynamic Graph Construction"
        Root["Root Query Node"] --> Sub1["Subproblem 1"]
        Root --> Sub2["Subproblem 2"]
        Root --> Sub3["Subproblem 3"]
        
        Sub1 --> Sub1_1["Sub-subproblem 1.1"]
        Sub1 --> Sub1_2["Sub-subproblem 1.2"]
        
        Sub3 --> Sub3_1["Sub-subproblem 3.1"]
    end
    
    subgraph "Web Search Integration"
        Sub1_1 --> |"Search Results"| Res1_1["Web Results 1.1"]
        Sub1_2 --> |"Search Results"| Res1_2["Web Results 1.2"]
        Sub2 --> |"Search Results"| Res2["Web Results 2"]
        Sub3_1 --> |"Search Results"| Res3_1["Web Results 3.1"]
        Sub3 --> |"Search Results"| Res3["Web Results 3"]
    end
    
    subgraph "Answer Synthesis"
        Res1_1 --> Answer["Final Synthesized Answer"]
        Res1_2 --> Answer
        Res2 --> Answer
        Res3 --> Answer
        Res3_1 --> Answer
    end
```

Sources: [docs/L2/MindSearch/readme.md:25]()

## 3. Implementation Options

MindSearch can be implemented either locally using GitHub CodeSpace or deployed on Hugging Face Spaces. Both methods leverage SiliconFlow's API to access the InternLM2.5-7B-Chat model without requiring GPU resources.

### 3.1 Local Implementation with GitHub CodeSpace

This method allows you to run MindSearch locally for development and testing.

| Step | Description |
|------|-------------|
| 1 | Create a Blank CodeSpace template |
| 2 | Set up conda environment with Python 3.10 |
| 3 | Clone MindSearch repository and install dependencies |
| 4 | Obtain SiliconFlow API key |
| 5 | Start backend with appropriate configuration |
| 6 | Start frontend (Gradio interface) |
| 7 | Access the application via port forwarding |

Sources: [docs/L2/MindSearch/readme.md:28-134]()

### 3.2 Deployment to Hugging Face Spaces

For sharing your MindSearch instance with others, deployment to Hugging Face Spaces provides a simple solution.

| Step | Description |
|------|-------------|
| 1 | Visit the official MindSearch Spaces application |
| 2 | Select "Duplicate this Space" |
| 3 | Configure with hardware options (2vCPU is sufficient) |
| 4 | Add your SiliconFlow API key as an environment variable |
| 5 | Wait for deployment to complete |
| 6 | Test with example queries |
| 7 | Restart Space if necessary |

Sources: [docs/L2/MindSearch/readme.md:150-212]()

## 4. Backend Configuration Options

When starting the MindSearch backend, several configuration options can be specified to customize its behavior.

### 4.1 Language Options

The `--lang` parameter sets the language mode:
- `en`: English mode
- `cn`: Chinese mode

### 4.2 Model Format Options

The `--model_format` parameter specifies which LLM to use:
- `internlm_silicon`: InternLM2.5-7b-chat via SiliconFlow API

### 4.3 Search Engine Options

The `--search_engine` parameter selects the search engine:
- `DuckDuckGoSearch`: DuckDuckGo search engine
- `BingSearch`: Bing search engine
- `BraveSearch`: Brave search engine
- `GoogleSearch`: Google Serper search engine
- `TencentSearch`: Tencent search engine

### 4.4 Backend Startup Command Structure

```
python -m mindsearch.app --lang [LANGUAGE] --model_format [MODEL] --search_engine [SEARCH_ENGINE] --asy
```

Sources: [docs/L2/MindSearch/readme.md:80-101]()

## 5. Frontend Options

MindSearch supports multiple frontend interfaces, though the examples focus on the Gradio implementation.

### 5.1 Starting the Gradio Frontend

To start the Gradio interface, run:

```
python frontend/mindsearch_gradio.py
```

The frontend connects to the backend API and provides a user-friendly interface for submitting queries and viewing results.

Sources: [docs/L2/MindSearch/readme.md:107-111]()

## 6. Usage Examples and Testing

After deployment, you can test MindSearch with various queries. Some example queries include:

- "Find legal precedents in contract law."
- "What are the top 10 e-commerce websites?"

The system will process these queries by breaking them down into subproblems, searching for relevant information online, and synthesizing a comprehensive answer.

```mermaid
graph TB
    subgraph "Example Query Flow"
        Query["Query: 'What are the top 10 e-commerce websites?'"]
        
        Query --> |"Graph Construction"| Sub1["Market Leaders"]
        Query --> |"Graph Construction"| Sub2["Regional Players"]
        Query --> |"Graph Construction"| Sub3["Specialty Retailers"]
        
        Sub1 --> |"Web Search"| Data1["Search Results"]
        Sub2 --> |"Web Search"| Data2["Search Results"]
        Sub3 --> |"Web Search"| Data3["Search Results"]
        
        Data1 --> Synthesis["Answer Synthesis"]
        Data2 --> Synthesis
        Data3 --> Synthesis
        
        Synthesis --> Response["Comprehensive Response with Citations"]
    end
```

Sources: [docs/L2/MindSearch/readme.md:129-207]()

## 7. Troubleshooting

Common issues and their solutions:

| Issue | Solution |
|-------|----------|
| Frontend page stuck loading | Check backend logs for errors |
| Syntax errors in graph construction | Restart the Space (for Hugging Face deployment) |
| Search engine errors | Try an alternative search engine (BingSearch, TencentSearch) |
| "Running" status not showing | Refresh the page after restart completes |

Sources: [docs/L2/MindSearch/readme.md:194-207]()

## 8. Task Completion Requirements

For the InternLM Camp challenge task, you need to:

1. Deploy MindSearch to your own Hugging Face Spaces
2. Include "MindSearch" in the Space name
3. Take screenshots of key steps and successful dialogue test results
4. Publish your work on a social media platform (Zhihu, CSDN, etc.)
5. Submit the work link to the required questionnaire

Upon successful review by teaching assistants, you will receive 100 computing power points as a reward.

Sources: [docs/L2/MindSearch/task.md:1-11]()

---

# Page: Development Tools and Resources

# Development Tools and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/L0/Python/ch6_python_intro.md](docs/L0/Python/ch6_python_intro.md)
- [docs/L0/Python/readme.md](docs/L0/Python/readme.md)
- [docs/L0/Python/task.md](docs/L0/Python/task.md)
- [docs/L0/linux/readme.md](docs/L0/linux/readme.md)
- [docs/L0/linux/task.md](docs/L0/linux/task.md)
- [docs/L2/Agent/readme.md](docs/L2/Agent/readme.md)
- [docs/L2/Agent/task.md](docs/L2/Agent/task.md)

</details>



This page provides an overview of the development tools and resources available in the InternLM Tutorial repository. It focuses on the foundational tools and environments necessary for developing applications with the InternLM models, debugging code, and accessing model resources. For information about specific AI model implementations, see [AI Model Systems](#2), and for the educational framework details, see [InternLM Camp Educational Framework](#1).

## Development Environment Overview

The InternLM Tutorial repository supports development in two main environments: the InternStudio cloud platform (provided for camp participants) and local development machines. Both environments require similar setup processes but with some notable differences.

```mermaid
flowchart TD
    Dev["Development Environment"] --> IS["InternStudio Platform"]
    Dev --> Local["Local Development"]
    
    IS --> SSH["SSH Connection"]
    IS --> WebIDE["Web IDE Interface"]
    IS --> Storage["/root Persistent Storage"]
    
    SSH --> VSC["VSCode Remote-SSH"]
    SSH --> Term["Terminal Access"]
    
    Local --> ModelHubs["Model Hub Access"]
    ModelHubs --> HF["Hugging Face"]
    ModelHubs --> MS["ModelScope/魔搭"]
    ModelHubs --> ML["Modelers/魔乐"]
    ModelHubs --> WM["WiseModel/始智"]
    
    Dev --> PyEnv["Python Environment"]
    PyEnv --> Conda["Conda Management"]
    PyEnv --> Pip["Package Installation"]
    
    Dev --> GitFlow["Git Workflow"]
    GitFlow --> Fork["Fork Repository"]
    GitFlow --> Branch["Create Branch"]
    GitFlow --> PR["Create Pull Request"]
```

Sources: 
- [README.md:14-21](). Basic information about available development environments.
- [docs/L0/Python/readme.md:137-148](). Information about VSCode connections.

## Python Environment Management

### Conda Virtual Environments

Conda is the recommended tool for managing Python environments in the InternLM ecosystem. It allows creating isolated environments with specific Python versions and dependencies.

```bash
# Create a new environment with Python 3.9
conda create --name myenv python=3.9

# Activate the environment
conda activate myenv

# List all environments
conda env list

# Remove an environment
conda env remove --name myenv
```

For sharing environments or working in teams, you can create environments in specific directories:

```bash
# Create environment in a custom location
conda create --prefix /root/envs/myenv python=3.9

# Activate environment from custom location
conda activate /root/envs/myenv
```

Sources:
- [docs/L0/Python/readme.md:26-68](). Details about Conda environment management.

### Package Installation

Two primary approaches for installing Python packages exist in the InternLM development environment:

1. **Standard installation** - installs packages into the active Conda environment
2. **Target directory installation** - installs packages to a specific directory (useful for environments with limited write permissions)

```bash
# Standard installation
pip install <package_name>

# Install multiple packages
pip install pandas numpy

# Install specific version
pip install numpy==1.19.0

# Install from requirements.txt
pip install -r requirements.txt

# Install to custom directory
mkdir -p /root/myenvs
pip install <package_name> --target /root/myenvs
```

To use packages installed in a custom location:

```python
import sys
sys.path.append('/root/myenvs')
# Now you can import packages from the custom location
```

Sources:
- [docs/L0/Python/readme.md:71-134](). Information about pip installation methods.
- [docs/L0/Python/task.md:64-66](). Information about custom directory installation.

## Development Tools

### VSCode and Remote Development

Visual Studio Code (VSCode) is the recommended IDE for InternLM development. Its Remote-SSH extension allows you to connect to InternStudio development machines.

```mermaid
sequenceDiagram
    participant Local as "Local VSCode"
    participant Remote as "InternStudio"
    
    Local->>Local: Install "Remote-SSH" extension
    Local->>Remote: Connect via SSH
    Note over Local,Remote: ssh -p <port> root@ssh.intern-ai.org.cn
    Remote-->>Local: Authentication prompt
    Local->>Remote: Enter password
    Remote-->>Local: Connection established
    Local->>Remote: Open folder
    Remote-->>Local: Display project files
    Note over Local,Remote: Development with local UI, remote execution
```

To set up VSCode for remote development:

1. Install the "Remote - SSH" extension in VSCode
2. Get your SSH connection details from the InternStudio console
3. In VSCode, select "Remote Explorer" and add a new SSH host
4. Enter your SSH command: `ssh -p <port> root@ssh.intern-ai.org.cn`
5. Install the Python extension on the remote machine
6. Open your project folder on the remote machine

Sources:
- [docs/L0/Python/readme.md:136-217](). VSCode setup for remote development.

### Debugging Techniques

VSCode provides powerful debugging capabilities for Python code, which are particularly useful when working with complex AI applications.

#### Basic Debugging

1. Set breakpoints by clicking in the gutter next to line numbers
2. Select a Python interpreter for the project
3. Start debugging by pressing F5 or using the Run menu
4. Use the debug toolbar to step through code execution
5. Inspect variables, call stack, and evaluate expressions

#### Advanced Debugging with Conditional Breakpoints

Three types of conditional breakpoints are available:

| Type | Description | Example |
|------|-------------|---------|
| Expression | Breaks when expression evaluates to true | `x == 10` |
| Hit Count | Breaks after being hit a specified number of times | `5` |
| Log Message | Doesn't break execution but logs a message | `"Current value: {x}"` |

#### Remote Debugging

For more complex scenarios, you can use `debugpy` to start a debug server:

```bash
# Start Python with debugpy listening on port 5678
python -m debugpy --listen 5678 --wait-for-client your_script.py

# For newer Python versions that use frozen modules
python -Xfrozen_modules=off -m debugpy --listen 5678 --wait-for-client your_script.py
```

Then in VSCode:
1. Create a "Python: Remote Attach" debug configuration
2. Set host to "localhost" and port to "5678"
3. Start debugging using this configuration

Sources:
- [docs/L0/Python/readme.md:239-524](). Detailed instructions on VSCode debugging.
- [docs/L0/Python/task.md:15-28](). Examples of debugging tasks.

## API Access for InternLM Models

The repository includes tools for accessing InternLM models through APIs, enabling integration with various applications.

### Setting Up API Access

1. Obtain an API key from the [InternLM API website](https://internlm.intern-ai.org.cn/api/document)
2. Set the API key as an environment variable (recommended) or use it in your code

```bash
# Set API key as environment variable
export api_key="your_api_key"
```

### Using the API

```python
from openai import OpenAI
import os

def internlm_gen(prompt, client):
    """
    LLM generation function
    """
    response = client.chat.completions.create(
        model="internlm2.5-latest",
        messages=[
            {"role": "user", "content": prompt},
        ],
        stream=False
    )
    return response.choices[0].message.content

# Get API key from environment variable
api_key = os.getenv('api_key')
client = OpenAI(
    base_url="https://internlm-chat.intern-ai.org.cn/puyu/api/v1/",
    api_key=api_key
)

# Generate content
prompt = "Hello! Who are you?"
response = internlm_gen(prompt, client)
print(response)
```

Sources:
- [docs/L0/Python/readme.md:549-630](). API setup and usage examples.
- [docs/L0/Python/task.md:20-61](). Example of API usage with debugging.

## Model Hub Access

The InternLM ecosystem supports several model hubs for downloading and uploading models, allowing access to a wide range of pre-trained models.

```mermaid
graph TD
    ModelHubs["Model Hub Access"]
    
    ModelHubs --> HF["Hugging Face"]
    ModelHubs --> MS["ModelScope/魔搭"]
    ModelHubs --> ML["Modelers/魔乐"]
    ModelHubs --> WM["WiseModel/始智"]
    
    HF --> HFModels["InternLM Models"]
    HF --> HFTokenizer["Tokenizers"]
    
    MS --> MSModels["Chinese LLMs"]
    
    ML --> MLModels["Fine-tuned Models"]
    
    WM --> WMModels["Large-scale Models"]
```

### Supported Model Hubs

| Model Hub | Description | Notes |
|-----------|-------------|-------|
| Hugging Face | The most popular model repository for machine learning | Primary source for InternLM models |
| ModelScope (魔搭) | Alibaba's model platform | Good for Chinese language models |
| Modelers (魔乐) | Chinese model hub community | Specialized fine-tuned models |
| WiseModel (始智) | Large model platform | Additional model options |

### Accessing Models

Most models can be accessed using the platform-specific Python libraries or through standardized interfaces like Hugging Face's `transformers` library.

Sources:
- [README.md:18-21](). References to model hub access tasks.

## Agent Development Tools

The InternLM Tutorial repository includes powerful tools for Agent development, particularly for building applications with Lagent, a lightweight agent framework.

### Lagent Framework

Lagent simplifies the creation of LLM-powered agents that can use various tools, including:

- Arxiv search
- Bing maps
- Google search and Google Scholar
- Python interpreters
- Web browsers
- Weather queries

```mermaid
graph TD
    Lagent["Lagent Framework"] --> Agent["Agent Class"]
    Lagent --> Actions["Action Tools"]
    Lagent --> Prompts["Prompt Templates"]
    
    Actions --> ArxivSearch["ArxivSearch"]
    Actions --> BingMap["BINGMap"]
    Actions --> GoogleSearch["GoogleSearch"] 
    Actions --> PythonInterp["PythonInterpreter"]
    Actions --> WeatherQuery["WeatherQuery"]
    Actions --> Custom["Custom Actions"]
    
    Agent --> SingleAgent["Single Agent"]
    Agent --> MultiAgent["Multi-Agent System"]
    
    Prompts --> PluginParser["PluginParser"]
    Prompts --> Templates["System Templates"]
```

### Creating Custom Agents

To create a custom agent, you can:

1. Inherit from `BaseAction` class
2. Implement the `run` method for your tool functionality
3. Use the `@tool_api` decorator for the run method
4. Register your custom action in the agent's action list

Sources:
- [docs/L2/Agent/readme.md:42-1070](). Comprehensive Lagent framework documentation.

## Configuration Examples

The repository includes configuration examples for various components, helping you get started with common setups:

### Web Demo Configurations

The repository includes examples for creating web interfaces for agents, such as:

- Simple API-based web demos
- Multi-agent collaborative systems
- Configuration for deployment platforms

```python
# Sample configuration for setting up an Agent
agent = AgentForInternLM(
    llm=chatbot,
    plugins=plugins,
    output_format=dict(
        type=PluginParser,
        template=PLUGIN_CN,
        prompt=get_plugin_prompt(plugin_action)
    )
)
```

Sources:
- [docs/L2/Agent/readme.md:182-381](). Configuration examples for Agent web demos.
- [docs/L2/Agent/readme.md:646-846](). Multi-agent configuration examples.

## Deployment Resources

The repository provides resources for deploying your applications to platforms like Hugging Face Spaces:

### Hugging Face Spaces Deployment

Steps for deploying to Hugging Face Spaces:

1. Create a new Space with Streamlit SDK
2. Set up environment secrets for API keys
3. Configure the `requirements.txt` file with necessary dependencies
4. Create an `app.py` entry file for the Streamlit application
5. Handle multiple pages using `runpy` for navigation between agents

Sources:
- [docs/L2/Agent/readme.md:887-1070](). Detailed deployment instructions.

## Conclusion

The development tools and resources in the InternLM Tutorial repository provide a comprehensive environment for building, testing, and deploying AI applications based on the InternLM models. By leveraging these tools effectively, you can streamline your development process and focus on creating innovative applications.

---

# Page: XTuner Utilities

# XTuner Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/L1_XTuner_code/Q_list.txt](tools/L1_XTuner_code/Q_list.txt)
- [tools/L1_XTuner_code/change_script.py](tools/L1_XTuner_code/change_script.py)
- [tools/L1_XTuner_code/get_data.py](tools/L1_XTuner_code/get_data.py)
- [tools/L1_XTuner_code/xtuner_streamlit_demo.py](tools/L1_XTuner_code/xtuner_streamlit_demo.py)

</details>



This document covers the utility tools provided to support XTuner fine-tuning workflows in the InternLM Tutorial repository. These utilities facilitate data preparation, modification, and model testing through a streamlined interface.

For information about the actual fine-tuning process with XTuner, see [XTuner Fine-tuning](#2.2.3).

## Overview of Utilities

The XTuner utilities include:

1. Data preparation tools for generating training datasets
2. Data modification utilities for customizing training data
3. Interactive testing interface for fine-tuned models
4. Sample question data for experimentation

All utilities are located in the `tools/L1_XTuner_code/` directory.

## Data Preparation Utilities

### API-based Data Collection

The repository provides classes for generating training data by querying language models through APIs.

#### Data Collection Architecture

```mermaid
classDiagram
    class BaseDataAPI {
        +__init__(questions_path, save_path, repeat, client_name)
        +get_answer(question)
        +build_data(question, chat_rsp)
        +save(train_data)
        +load_txt(path)
        +read_questions()
    }
    
    class GetDataApi {
        +run()
    }
    
    class ChatData {
        +__init__(train_data, save_path, client_name)
        +load_data()
        +ask_for_tts(question)
        +__call__()
    }
    
    BaseDataAPI <|-- GetDataApi
    BaseDataAPI <|-- ChatData
```

Sources: [tools/L1_XTuner_code/get_data.py:28-78](), [tools/L1_XTuner_code/get_data.py:80-99](), [tools/L1_XTuner_code/get_data.py:100-149]()

The key components include:

- `BaseDataAPI`: Base class that handles API connections to different models (internlm, glm, deepseek), formats responses, and saves data
- `GetDataApi`: Extension that implements parallel processing with ThreadPoolExecutor for batch question handling
- `ChatData`: Specialized class for generating conversation-style training data from text questions

#### Data Processing Flow

```mermaid
flowchart TD
    Questions["Questions Text File"] --> ReadQuestions["read_questions()"]
    ReadQuestions --> ThreadPool["ThreadPoolExecutor"]
    ThreadPool --> ModelAPI["OpenAI-compatible API"]
    ModelAPI --> ResponseQueue["answer_queue"]
    ResponseQueue --> JSONLWriter["JSONL Writer"]
    JSONLWriter --> TrainingData["XTuner Training Data"]
```

Sources: [tools/L1_XTuner_code/get_data.py:82-98](), [tools/L1_XTuner_code/get_data.py:130-149]()

The data preparation flow:
1. Reads questions from a text file
2. Processes questions in parallel through a thread pool
3. Sends requests to language model APIs
4. Collects responses in a queue
5. Formats and saves as JSONL files compatible with XTuner

### Data Modification Utility

A tool for modifying existing JSONL training data files to customize text content across the dataset.

#### Text Replacement Process

```mermaid
flowchart LR
    InputFile["Input JSONL"] --> ProcessLine["process_line()"]
    ProcessLine --> ReplaceText["replace_text()"]
    ReplaceText --> OutputFile["Output JSONL"]
    
    subgraph "replace_text() Function"
        CheckDict["Check if dict"] -->|Yes| RecursiveDict["Recursive process dict"]
        CheckDict -->|No| CheckList["Check if list"]
        CheckList -->|Yes| RecursiveList["Recursive process list"]
        CheckList -->|No| CheckString["Check if string"]
        CheckString -->|Yes| ReplaceString["Replace target text"]
        CheckString -->|No| ReturnUnchanged["Return unchanged"]
    end
```

Sources: [tools/L1_XTuner_code/change_script.py:5-24](), [tools/L1_XTuner_code/change_script.py:26-37]()

Key functions:

- `process_line()`: Handles individual JSON objects and returns modified JSON string
- `replace_text()`: Recursively traverses JSON structures to replace target text
- `main()`: Processes the entire file with progress tracking via tqdm

This utility is particularly useful for:
- Changing character names consistently across a dataset
- Updating specific terminology or phrasing
- Creating variations of training datasets

## Model Interaction Utilities

### Streamlit Demo Interface

A web-based interface for interacting with fine-tuned models to evaluate their performance.

#### Demo Architecture

```mermaid
flowchart TD
    ModelLoad["load_model()\n@st.cache_resource"] --> Model["AutoModelForCausalLM"]
    ModelLoad --> Tokenizer["AutoTokenizer"]
    
    ConfigSetup["prepare_generation_config()"] --> GenerationConfig["GenerationConfig\ntemperature, top_p, etc."]
    
    UserInput["st.chat_input()"] --> CombineHistory["combine_history()"]
    SessionState["st.session_state.messages"] --> CombineHistory
    
    CombineHistory --> GenerateInteractive["generate_interactive()"]
    Model --> GenerateInteractive
    Tokenizer --> GenerateInteractive
    GenerationConfig --> GenerateInteractive
    
    GenerateInteractive --> ResponseStream["Token Stream Yield"]
    ResponseStream --> UIUpdate["Update message_placeholder"]
    UIUpdate --> SessionUpdate["Update st.session_state.messages"]
```

Sources: [tools/L1_XTuner_code/xtuner_streamlit_demo.py:35-43](), [tools/L1_XTuner_code/xtuner_streamlit_demo.py:46-175](), [tools/L1_XTuner_code/xtuner_streamlit_demo.py:182-189](), [tools/L1_XTuner_code/xtuner_streamlit_demo.py:233-287]()

Key components:

- `GenerationConfig`: Dataclass controlling text generation parameters (temperature, top_p, etc.)
- `generate_interactive()`: Core function that handles token-by-token generation and streaming
- `load_model()`: Cached function for loading the fine-tuned model and tokenizer
- `combine_history()`: Creates properly formatted context from conversation history

The demo uses a specific prompt template for conversation handling with `<|im_start|>` and `<|im_end|>` tags for compatibility with InternLM2 models.

Sources: [tools/L1_XTuner_code/xtuner_streamlit_demo.py:209-212]()

## Sample Data Resources

The repository includes sample question data for fine-tuning experiments.

### Question Categories

```mermaid
graph TD
    subgraph "Q_list.txt"
        A["Self-awareness Questions"]
        B["Emotional Capability Questions"]
        C["Cognitive Ability Questions"]
        D["Identity Questions"]
        E["Philosophical Questions"]
    end
    
    A --> Q1["你知道你是人工智能吗?"]
    A --> Q2["你有自我意识吗?"]
    
    B --> Q3["你能感受到情感吗?"]
    B --> Q4["你会感到开心或难过吗?"]
    
    C --> Q5["你有自己的思想吗?"]
    C --> Q6["你能学习新知识吗?"]
    
    D --> Q7["你觉得自己是谁?"]
    D --> Q8["你有名字吗?"]
    
    E --> Q9["你有自由意志吗?"]
    E --> Q10["你能理解自己的存在吗?"]
```

Source: [tools/L1_XTuner_code/Q_list.txt]()

The `Q_list.txt` file contains 150 questions covering topics such as:
- AI self-awareness and consciousness
- Emotional capabilities
- Cognitive abilities
- Identity and personification
- Philosophical concepts

These questions serve as source material for training data generation and model evaluation.

## XTuner End-to-End Workflow

The utilities form a complete workflow for XTuner fine-tuning:

```mermaid
graph TD
    subgraph "Data Preparation Phase"
        Q["Q_list.txt"] --> DataAPI["get_data.py\nChatData class"]
        DataAPI --> Raw["Raw Training Data\nJSONL format"]
        Raw --> TextReplace["change_script.py"]
        TextReplace --> Processed["Processed Training Data"]
    end
    
    subgraph "Fine-tuning Phase"
        Processed --> XTuner["XTuner\nFine-tuning Process"]
        XTuner --> FineTuned["Fine-tuned Model\ninternlm2-chat-7b"]
    end
    
    subgraph "Testing Phase"
        FineTuned --> Streamlit["xtuner_streamlit_demo.py"]
        Streamlit --> Evaluation["Interactive Evaluation"]
    end
```

Sources: [tools/L1_XTuner_code/get_data.py](), [tools/L1_XTuner_code/change_script.py](), [tools/L1_XTuner_code/xtuner_streamlit_demo.py](), [tools/L1_XTuner_code/Q_list.txt]()

The workflow demonstrates how the utilities connect to form a complete fine-tuning pipeline:
1. Start with question data (`Q_list.txt`)
2. Generate training data (`get_data.py`)
3. Modify data as needed (`change_script.py`)
4. Fine-tune with XTuner
5. Test and evaluate the model (`xtuner_streamlit_demo.py`)

## Usage Examples

### Data Generation

```python
from tools.L1_XTuner_code.get_data import ChatData

# Initialize the ChatData class with input questions and output path
chat_data = ChatData(
    train_data='./tools/L1_XTuner_code/Q_list.txt',
    save_path='./data/train_basic.jsonl',
    client_name='internlm'
)

# Execute data generation
chat_data()
```

Source: [tools/L1_XTuner_code/get_data.py:151-160]()

### Data Modification

```bash
python tools/L1_XTuner_code/change_script.py \
    ./data/train_basic.jsonl \
    ./data/train_modified.jsonl \
    --old_text "尖米" \
    --new_text "闻星"
```

Source: [tools/L1_XTuner_code/change_script.py:39-47]()

### Running the Demo Interface

```bash
streamlit run tools/L1_XTuner_code/xtuner_streamlit_demo.py \
    --server.address=0.0.0.0 \
    --server.port 7860
```

Source: [tools/L1_XTuner_code/xtuner_streamlit_demo.py:13-15]()

This command starts a web server that loads the fine-tuned model and provides an interactive chat interface for evaluation.

---

# Page: Configuration Examples

# Configuration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/internlm2_5_chat_7b_qlora_alpaca_e3_copy.py](configs/internlm2_5_chat_7b_qlora_alpaca_e3_copy.py)

</details>



## Purpose and Scope

This document provides detailed examples of configuration files used within the InternLM Tutorial repository. Configuration files define how models are trained, fine-tuned, evaluated, and deployed. Understanding these configurations is essential for customizing AI models to your specific needs.

The examples focus primarily on XTuner configuration files, which are used for fine-tuning large language models. For information about using XTuner utilities, see [XTuner Utilities](#3.1).

## XTuner Configuration Structure

XTuner configurations are Python files that define all aspects of the fine-tuning process. These configurations follow a modular structure with specialized sections for different components of the training pipeline.

### Configuration File Structure

A typical XTuner configuration file is organized into five main parts:

1. **Basic Settings**: Model paths, dataset locations, training hyperparameters
2. **Model & Tokenizer**: Model architecture and tokenization settings
3. **Dataset & Dataloader**: Data processing and loading configuration
4. **Scheduler & Optimizer**: Learning rate scheduling and optimization settings
5. **Runtime Configuration**: Training loop, hooks, environment settings

```mermaid
flowchart TD
    subgraph "XTuner Configuration File"
        A["Part 1: Basic Settings"] --> B["Part 2: Model & Tokenizer"]
        B --> C["Part 3: Dataset & Dataloader"]
        C --> D["Part 4: Scheduler & Optimizer"] 
        D --> E["Part 5: Runtime Configuration"]
    end
    
    A --> A1["Model paths"]
    A --> A2["Dataset paths"]
    A --> A3["Training hyperparameters"]
    
    B --> B1["Model loading parameters"]
    B --> B2["Tokenizer settings"]
    B --> B3["LoRA configuration"]
    
    C --> C1["Dataset processing"]
    C --> C2["Dataloader settings"]
    
    D --> D1["Optimizer configuration"]
    D --> D2["Learning rate scheduler"]
    
    E --> E1["Training loop settings"]
    E --> E2["Hooks configuration"]
    E --> E3["Environment settings"]
```

Sources: [configs/internlm2_5_chat_7b_qlora_alpaca_e3_copy.py:23-220]()

## QLoRA Fine-tuning Configuration Example

The repository includes a QLoRA (Quantized Low-Rank Adaptation) fine-tuning configuration for InternLM2.5-7B model. QLoRA is a memory-efficient fine-tuning technique that enables adapting large language models using limited computational resources.

### Key Components of QLoRA Configuration

```mermaid
graph TD
    subgraph "QLoRA Fine-tuning Process"
        LLM["Pre-trained LLM\n(InternLM2.5-7B)"]
        QConfig["Quantization Config\n(4-bit load)"]
        LoRA["LoRA Adapter\n(r=64, alpha=16)"]
        Data["Training Data\n(Alpaca format)"]
        Training["Training Loop\n(SupervisedFinetune)"]
        Output["Fine-tuned Model"]
    end
    
    LLM --> |"Load with"| QConfig
    QConfig --> Training
    LoRA --> Training
    Data --> |"Process with\ntemplate_map_fn"| Training
    Training --> Output
```

Sources: [configs/internlm2_5_chat_7b_qlora_alpaca_e3_copy.py:66-95](), [configs/internlm2_5_chat_7b_qlora_alpaca_e3_copy.py:100-120]()

## Configuration Components in Detail

### 1. Basic Settings Configuration

The basic settings section defines fundamental parameters for the fine-tuning process:

| Parameter | Example Value | Description |
|-----------|---------------|-------------|
| `pretrained_model_name_or_path` | `/root/finetune/models/internlm2_5-7b-chat` | Path to the pre-trained model |
| `use_varlen_attn` | `False` | Whether to use variable length attention |
| `alpaca_en_path` | `/root/finetune/data/assistant_Tuner_change.jsonl` | Path to training data in Alpaca format |
| `prompt_template` | `PROMPT_TEMPLATE.internlm2_chat` | Template for formatting input prompts |
| `max_length` | `2048` | Maximum sequence length for training |
| `batch_size` | `1` | Batch size per device |
| `max_epochs` | `3` | Number of training epochs |
| `lr` | `2e-4` | Learning rate |

Sources: [configs/internlm2_5_chat_7b_qlora_alpaca_e3_copy.py:23-61]()

### 2. Model and Tokenizer Configuration

The model configuration defines how the base model is loaded and the LoRA adapter is applied:

```python
# Model configuration example (simplified)
model = dict(
    type=SupervisedFinetune,               # Training approach
    llm=dict(                              # Base LLM settings
        type=AutoModelForCausalLM.from_pretrained,
        pretrained_model_name_or_path=pretrained_model_name_or_path,
        torch_dtype=torch.float16,
        quantization_config=dict(          # Quantization for memory efficiency
            type=BitsAndBytesConfig,
            load_in_4bit=True,
            bnb_4bit_quant_type='nf4')),
    lora=dict(                             # LoRA adapter settings
        type=LoraConfig,
        r=64,                              # Rank of LoRA matrices
        lora_alpha=16,                     # LoRA scaling factor
        lora_dropout=0.1,
        bias='none',
        task_type='CAUSAL_LM'))
```

The tokenizer is configured to work with the base model:

```python
# Tokenizer configuration example (simplified)
tokenizer = dict(
    type=AutoTokenizer.from_pretrained,
    pretrained_model_name_or_path=pretrained_model_name_or_path,
    trust_remote_code=True,
    padding_side='right')
```

Sources: [configs/internlm2_5_chat_7b_qlora_alpaca_e3_copy.py:66-95]()

### 3. Dataset and Dataloader Configuration

The dataset configuration defines how training data is processed and loaded:

```mermaid
flowchart LR
    subgraph "Dataset Processing Pipeline"
        A["Raw Data\n(JSONL file)"] --> B["HF Dataset\n(load_dataset)"]
        B --> C["Process Dataset\n(process_hf_dataset)"]
        C --> D["Apply Template\n(template_map_fn)"]
        D --> E["Pack Sequences\n(pack_to_max_length)"]
        E --> F["Dataloader\n(batch_size, sampler)"]
    end
```

Key dataset configuration components:
- Dataset loading from JSONL files using Hugging Face's `load_dataset`
- Processing with `process_hf_dataset` to tokenize inputs
- Template mapping to format inputs according to model requirements
- Sequence packing to optimize training efficiency
- Dataloader configuration with batch size and sampling strategy

Sources: [configs/internlm2_5_chat_7b_qlora_alpaca_e3_copy.py:100-120]()

### 4. Scheduler and Optimizer Configuration

The optimizer and learning rate scheduler control how model parameters are updated during training:

```mermaid
flowchart TD
    subgraph "Optimizer and Scheduler Configuration"
        A["AdamW Optimizer\n(lr=2e-4, betas=(0.9, 0.999))"] --> B["AmpOptimWrapper\n(mixed precision training)"]
        C["Learning Rate Scheduler"] --> C1["LinearLR\n(warmup phase)"]
        C --> C2["CosineAnnealingLR\n(main training phase)"]
        B --> D["Training Loop"]
        C1 --> D
        C2 --> D
    end
```

Key optimizer and scheduler settings:
- AdamW optimizer with configured learning rate and betas
- Mixed precision training with `AmpOptimWrapper`
- Gradient clipping to prevent exploding gradients
- Learning rate warmup with `LinearLR`
- Learning rate decay with `CosineAnnealingLR`

Sources: [configs/internlm2_5_chat_7b_qlora_alpaca_e3_copy.py:125-155]()

### 5. Runtime Configuration

The runtime configuration controls training execution, logging, evaluation, and checkpointing:

| Component | Purpose |
|-----------|---------|
| `train_cfg` | Defines training loop type and maximum epochs |
| `custom_hooks` | Custom hooks for dataset info, evaluation, etc. |
| `default_hooks` | Standard hooks for logging, checkpointing, etc. |
| `env_cfg` | Environment configuration (CUDA, distributed training) |
| `visualizer` | Visualization configuration (none in example) |
| `log_level` | Logging verbosity |
| `randomness` | Random seed and deterministic settings |

Notable hooks:
- `DatasetInfoHook`: Logs dataset information
- `EvaluateChatHook`: Periodically evaluates the model's chat capabilities
- `IterTimerHook`: Records iteration time
- `LoggerHook`: Logs training metrics
- `CheckpointHook`: Saves model checkpoints periodically

Sources: [configs/internlm2_5_chat_7b_qlora_alpaca_e3_copy.py:160-219]()

## Customizing Configuration Files

When customizing XTuner configurations for your own fine-tuning tasks, focus on these key areas:

### 1. Model and Data Paths

```python
# Update paths to your model and data
pretrained_model_name_or_path = '/path/to/your/model'
alpaca_en_path = '/path/to/your/data.jsonl'
```

### 2. Training Hyperparameters

Common hyperparameters to adjust:
- `batch_size`: Increase for faster training if memory allows
- `max_epochs`: Adjust based on dataset size and convergence
- `lr`: Learning rate (typically 1e-4 to 3e-4 for LoRA fine-tuning)
- `max_length`: Maximum sequence length (affects memory usage)
- `lora.r`: LoRA rank (higher values = more parameters, better adaptation)

### 3. Evaluation Settings

```python
# Customize evaluation prompts
evaluation_inputs = [
    'Your custom prompt 1', 
    'Your custom prompt 2'
]
evaluation_freq = 1000  # Adjust evaluation frequency
```

### 4. Saving Configuration

```python
# Adjust checkpoint saving frequency and limits
save_steps = 1000
save_total_limit = 3  # Keep only the last 3 checkpoints
```

## Integration with Overall Training Pipeline

The configuration file serves as the central control point for the fine-tuning process, connecting various components of the training pipeline:

```mermaid
graph TD
    subgraph "Fine-tuning Pipeline"
        Config["Configuration File"] --> Model["Model Loading"]
        Config --> Data["Data Processing"]
        Config --> Train["Training Loop"]
        Config --> Eval["Evaluation"]
        Config --> Save["Checkpointing"]
    end

    Model --> |"Load pre-trained model\nand apply LoRA"| Train
    Data --> |"Process and batch data"| Train
    Train --> |"Periodically evaluate"| Eval
    Train --> |"Save checkpoints"| Save
    
    subgraph "External Components"
        PreTrainedModel["Pre-trained Model\n(InternLM2.5)"] --> Model
        DataFiles["Training Data Files\n(JSONL format)"] --> Data
    end
```

Sources: [configs/internlm2_5_chat_7b_qlora_alpaca_e3_copy.py:1-220]()

---

# Page: Sample Data

# Sample Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/assistant_Tuner.jsonl](data/assistant_Tuner.jsonl)

</details>



## Introduction

This document provides an overview of the sample data included in the InternLM Tutorial repository. These datasets support the educational objectives of the InternLM Camp framework, enabling hands-on learning with various AI models and applications.

For information about configuration files used with these datasets, see [Configuration Examples](#3.2). For information about XTuner utilities, see [XTuner Utilities](#3.1).

## Data Categories

The repository includes various categories of sample data aligned with the different systems and applications covered in the tutorial:

```mermaid
graph TD
    SampleData["Sample Data"] --> L1Data["L1: Basic Applications Data"]
    SampleData --> L2Data["L2: Advanced Applications Data"]
    
    L1Data --> RAGData["RAG Data"]
    L1Data --> FinetuningData["Fine-tuning Data"]
    L1Data --> EvalData["Evaluation Data"]
    
    L2Data --> AgentData["Agent Data"]
    L2Data --> MultimodalData["Multimodal Data"]
    L2Data --> SearchData["Search Engine Data"]
```

## RAG Implementation Data

Datasets for building retrieval-augmented generation systems using LlamaIndex, including document collections and example queries:

```mermaid
flowchart LR
    RAGData["RAG Data"] --> Documents["Document Collections"]
    RAGData --> KB["Knowledge Bases"]
    RAGData --> Queries["Example Queries"]
    
    Documents --> Indexing["Indexing"]
    Indexing --> VectorStore["Vector Store"]
    
    VectorStore --> Retrieval["Retrieval"]
    Queries --> Retrieval
    Retrieval --> Context["Context"]
    
    Context --> Generation["Generation"]
    Queries --> Generation
    Generation --> Response["Response"]
```

These datasets allow students to:
- Build document indices from various text sources
- Perform semantic search across knowledge bases
- Generate contextually relevant responses

## Fine-tuning Data

Sample datasets for adapting InternLM models using XTuner:

```mermaid
flowchart TD
    FinetuningData["Fine-tuning Data"] --> Instructions["Instruction Sets"]
    FinetuningData --> Conversations["Conversation Examples"]
    FinetuningData --> DomainSpecific["Domain-Specific Samples"]
    
    Instructions --> Preprocessing["Preprocessing"]
    Conversations --> Preprocessing
    DomainSpecific --> Preprocessing
    
    Preprocessing --> TrainingData["Training Data"]
    TrainingData --> XTuner["XTuner"]
    BaseModel["Base Model"] --> XTuner
    XTuner --> FineTunedModel["Fine-tuned Model"]
```

The fine-tuning examples include:
- Instruction datasets formatted for supervised fine-tuning
- Conversation templates for chat model tuning
- Domain-specific examples for specialized adaptation

## Multi-Agent System Data

Examples for developing multi-agent systems with Lagent:

```mermaid
graph TD
    AgentData["Agent Data"] --> TaskDefs["Task Definitions"]
    AgentData --> ToolSpecs["Tool Specifications"]
    AgentData --> AgentRoles["Agent Roles"]
    
    TaskDefs --> Planning["Planning Tasks"]
    TaskDefs --> Problem["Problem-Solving Tasks"]
    
    ToolSpecs --> WebTools["Web Tools"]
    ToolSpecs --> DataTools["Data Processing Tools"]
    
    AgentRoles --> Coordinator["Coordinator"]
    AgentRoles --> Specialist["Specialist"]
    AgentRoles --> Critic["Critic"]
```

These datasets demonstrate:
- How to define complex tasks for multi-agent systems
- Creating specifications for tool-augmented agents
- Implementing collaborative agent workflows

## Multimodal Data

Datasets for visual-language tasks with InternVL:

```mermaid
flowchart LR
    MultimodalData["Multimodal Data"] --> ImageText["Image-Text Pairs"]
    MultimodalData --> VQA["Visual QA Examples"]
    MultimodalData --> Descriptions["Visual Descriptions"]
    
    ImageText --> InternVL["InternVL Model"]
    VQA --> InternVL
    Descriptions --> InternVL
    
    Image["Image Input"] --> InternVL
    Prompt["Text Prompt"] --> InternVL
    
    InternVL --> Output["Generated Output"]
```

The multimodal datasets include:
- Image-text pairs for training and evaluation
- Visual question-answering examples
- Image captioning and description samples

## Search Engine Data

Examples for implementing MindSearch:

```mermaid
flowchart TD
    SearchData["Search Engine Data"] --> QueryExamples["Query Examples"]
    SearchData --> DocumentIndex["Document Index"]
    SearchData --> EvalSets["Evaluation Sets"]
    
    QueryExamples --> SearchProcess["Search Process"]
    DocumentIndex --> SearchProcess
    SearchProcess --> Results["Search Results"]
    
    Results --> Evaluation["Evaluation"]
    EvalSets --> Evaluation
    Evaluation --> Metrics["Performance Metrics"]
```

These datasets support:
- Building and testing search functionality
- Evaluating search quality and relevance
- Implementing AI-powered information retrieval

## Data Formats

The sample data is provided in several standard formats to support different use cases:

| Format | Extension | Primary Use |
|--------|-----------|------------|
| JSON Lines | `.jsonl` | Fine-tuning datasets, conversation data |
| CSV | `.csv` | Structured datasets, evaluation results |
| Plain text | `.txt` | Document corpora for RAG |
| Markdown | `.md` | Documentation, complex text examples |
| Images | `.jpg`, `.png` | Multimodal tasks, visual language models |

## Working with Sample Data

### Data Preparation Workflow

```mermaid
flowchart TD
    RawData["Raw Data"] --> Preprocessing["Preprocessing"]
    Preprocessing --> Cleaning["Cleaning"]
    Preprocessing --> Formatting["Formatting"]
    Preprocessing --> Splitting["Train/Val/Test Splitting"]
    
    Cleaning --> ProcessedData["Processed Data"]
    Formatting --> ProcessedData
    Splitting --> ProcessedData
    
    ProcessedData --> ModelTraining["Model Training"]
    ProcessedData --> Evaluation["Evaluation"]
```

When working with the sample data, follow these general guidelines:

1. **Examine structure and format** - Understand how the data is organized
2. **Preprocess as needed** - Apply necessary transformations
3. **Align with model requirements** - Ensure compatibility with target systems
4. **Evaluate results** - Compare outputs with expected outcomes

## Integration with InternLM Ecosystem

The sample data is designed to work seamlessly with different components of the InternLM ecosystem:

```mermaid
flowchart TD
    SampleData["Sample Data"] --> Components["InternLM Components"]
    
    Components --> LlamaIndex["LlamaIndex"]
    Components --> XTuner["XTuner"]
    Components --> Lagent["Lagent"]
    Components --> InternVL["InternVL"]
    Components --> MindSearch["MindSearch"]
    Components --> EvalFrameworks["Evaluation Frameworks"]
    
    LlamaIndex --> RAGApps["RAG Applications"]
    XTuner --> AdaptedModels["Adapted Models"]
    Lagent --> AgentSystems["Agent Systems"]
    InternVL --> MultimodalApps["Multimodal Applications"]
    MindSearch --> SearchEngine["Search Engine"]
    EvalFrameworks --> Performance["Performance Assessment"]
```

Each tutorial section provides specific instructions for utilizing the relevant sample data with these components.

Sources: This documentation is based on the overall repository structure and purpose as documented in the system diagrams.