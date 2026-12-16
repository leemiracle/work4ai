<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · page 1 Overview · fetched 2026-11-19 -->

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

