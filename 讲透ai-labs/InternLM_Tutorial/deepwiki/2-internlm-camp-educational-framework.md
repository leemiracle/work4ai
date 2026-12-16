<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · page 2 InternLM Camp Educational Framework · fetched 2026-11-19 -->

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

