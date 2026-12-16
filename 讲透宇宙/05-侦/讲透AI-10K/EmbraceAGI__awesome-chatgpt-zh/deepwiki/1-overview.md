<!-- source: DeepWiki mcp.deepwiki.com · repo EmbraceAGI/awesome-chatgpt-zh · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/AI_money.md](docs/AI_money.md)
- [docs/LLM_RAG.md](docs/LLM_RAG.md)

</details>



## Purpose and Scope

The awesome-chatgpt-zh repository is a comprehensive Chinese guide to ChatGPT and related technologies. It serves as a centralized knowledge base that helps Chinese users understand, access, and effectively use ChatGPT, while also providing resources for developers building applications with ChatGPT and other Large Language Models (LLMs). The repository covers the full spectrum of ChatGPT interaction - from basic access methods to advanced implementation techniques like Retrieval-Augmented Generation (RAG).

For information about AI monetization strategies, see [AI Monetization](#1.1). For accessing ChatGPT through various channels, see [ChatGPT Access Methods](#2).

Sources: [README.md:12-13]()

## Repository Structure and Organization

The awesome-chatgpt-zh repository is structured as a central documentation hub with multiple specialized sections addressing different aspects of the ChatGPT ecosystem.

```mermaid
graph TD
    subgraph "Awesome ChatGPT ZH Repository"
        README["README.md - Main Hub"]
        ACCESS["ChatGPT Access Methods"]
        PROMPTS["Prompt Engineering"]
        TOOLS["ChatGPT Tools Ecosystem"]
        DEV["Development with ChatGPT"]
        LLMS["Large Language Models"]
        ADVANCED["Advanced AI Technologies"]
    end

    README --> ACCESS
    README --> PROMPTS
    README --> TOOLS
    README --> DEV
    README --> LLMS
    README --> ADVANCED
    README --> MONEY["AI Monetization"]

    TOOLS --> PROJECTS["Top ChatGPT Projects"]
    TOOLS --> PLUGINS["ChatGPT Plugins"]
    
    DEV --> RAG["RAG Implementation Guide"]
    
    ADVANCED --> SORA["Sora Documentation"]
    ADVANCED --> AGI["AGI Resources"]
```

The repository is organized into logical sections that progress from basic ChatGPT usage to advanced implementation and cutting-edge AI technologies.

Sources: [README.md:14-33]()

## Target Audience and Use Cases

The repository caters to multiple user personas with different needs and technical expertise levels.

```mermaid
flowchart LR
    subgraph "User Types"
        BEGINNER["Beginner Users"]
        ADVANCED["Advanced Users"]
        DEVELOPERS["Developers"]
        RESEARCHERS["AI Researchers"]
        ENTREPRENEURS["AI Entrepreneurs"]
    end

    subgraph "Resource Categories"
        ACCESS["Access Methods"]
        PROMPTS["Prompt Engineering"]
        TOOLS["Tools & Plugins"]
        DEV["Development Resources"]
        FRAMEWORKS["LLM Frameworks"]
        RAG["RAG Implementation"]
        MODELS["LLM Documentation"]
        CUTTING_EDGE["Cutting-edge AI"]
        MONEY["AI Monetization"]
    end

    BEGINNER --> ACCESS
    BEGINNER --> PROMPTS
    BEGINNER --> TOOLS
    
    ADVANCED --> PROMPTS
    ADVANCED --> TOOLS
    ADVANCED --> DEV
    
    DEVELOPERS --> DEV
    DEVELOPERS --> FRAMEWORKS
    DEVELOPERS --> RAG
    DEVELOPERS --> MODELS
    
    RESEARCHERS --> MODELS
    RESEARCHERS --> CUTTING_EDGE
    
    ENTREPRENEURS --> TOOLS
    ENTREPRENEURS --> MONEY
```

This diagram illustrates how different user types interact with various sections of the repository based on their needs and expertise level.

Sources: [README.md:12-13](), [README.md:35-39]()

## Key Components

### ChatGPT Access Methods

This section documents various ways to access ChatGPT, including official channels, unofficial mirror sites, and alternatives. It addresses one of the primary challenges for Chinese users: how to access ChatGPT given regional restrictions.

Sources: [README.md:40-41]()

### Prompt Engineering

The repository provides comprehensive guidance on crafting effective prompts for ChatGPT and other LLMs, which is crucial for getting optimal results from these models.

Sources: [README.md:42]()

### Tools and Applications Ecosystem

```mermaid
graph TD
    subgraph "ChatGPT Tools Ecosystem"
        TOOLS["ChatGPT Applications"]
        TOP_PROJECTS["Top ChatGPT Projects"]
        PLUGINS["ChatGPT Plugins"]
        AI_TOOLS["AI Productivity Tools"]
    end
    
    TOOLS --> CONTENT["Content Generation Tools"]
    TOOLS --> CODE["Code Assistant Tools"]
    TOOLS --> PRODUCTIVITY["Productivity Enhancers"]
    
    TOP_PROJECTS --> OPEN_SOURCE["Open Source ChatGPT Projects"]
    TOP_PROJECTS --> STARS["10K+ Stars Projects"]
    
    PLUGINS --> OFFICIAL["Official Plugins"]
    PLUGINS --> CUSTOM["Custom Plugin Development"]
    
    AI_TOOLS --> WRITING["Writing Assistants"]
    AI_TOOLS --> RESEARCH["Research Tools"]
    AI_TOOLS --> CREATION["Creation Tools"]
```

This section catalogs the diverse ecosystem of tools and applications built around ChatGPT, including top open-source projects and plugins for extending ChatGPT's functionality.

Sources: [README.md:44-46](), [README.md:52]()

### Development Resources

The repository provides extensive resources for developers building applications with ChatGPT, including:

1. Application development guides
2. RAG implementation techniques
3. Vector databases and embedding models
4. Integration frameworks

```mermaid
graph TD
    subgraph "Development Resources"
        DEV["ChatGPT App Development"]
        RAG["RAG Implementation"]
        FRAMEWORKS["LLM Frameworks"]
        EMBEDDING["Embedding Models"]
    end
    
    DEV --> API["OpenAI API Usage"]
    DEV --> ARCHITECTURE["Application Architecture"]
    DEV --> DEPLOYMENT["Deployment Strategies"]
    
    RAG --> FRAMEWORKS
    RAG --> EMBEDDING
    RAG --> VECTOR_DB["Vector Databases"]
    RAG --> RERANKER["Reranker Models"]
    
    FRAMEWORKS --> LLAMAINDEX["LlamaIndex"]
    FRAMEWORKS --> LANGCHAIN["LangChain"]
    FRAMEWORKS --> FASTGPT["FastGPT"]
    FRAMEWORKS --> GRAPHRAG["GraphRAG"]
    
    EMBEDDING --> BGE["FlagEmbedding/BGE"]
    EMBEDDING --> BCE["BCEmbedding"]
    EMBEDDING --> JINA["Jina Embeddings"]
```

Sources: [README.md:47-48](), [docs/LLM_RAG.md:1-25]()

### Large Language Models

This section provides a comprehensive overview of various open-source and commercial LLMs, with special attention to Chinese language capabilities.

| Category | Examples |
|----------|----------|
| Commercial LLMs | GPT-4, GPT-3.5, Claude, Bard |
| Open Source LLMs | Llama 2, Llama 3, Mistral, Falcon |
| Chinese LLMs | Baichuan, ChatGLM, Wenxin, Xinghuo |
| Edge Models | Gemma, Phi-3, SmolLM |

Sources: [README.md:50-51]()

### Advanced AI Technologies

The repository also covers cutting-edge AI technologies beyond standard ChatGPT use cases, including:

1. OpenAI's Sora text-to-video model
2. Artificial General Intelligence (AGI) research and projects

Sources: [README.md:49](), [README.md:51]()

### AI Monetization

This section explores various ways to monetize AI technologies, providing resources for entrepreneurs and businesses looking to build commercial applications with ChatGPT and other LLMs.

Sources: [README.md:53](), [docs/AI_money.md:1-11]()

## Repository File Organization

The repository uses a straightforward file organization pattern where the main README.md serves as the central hub, with specialized documentation files in the docs/ directory covering specific topics in depth.

| File Path | Purpose |
|-----------|---------|
| README.md | Main documentation hub with links to all sections |
| docs/ChatGPT_access.md | ChatGPT access methods documentation |
| docs/ChatGPT_prompts.md | Prompt engineering guidance |
| docs/ChatGPT_Top_Project.md | Top ChatGPT projects documentation |
| docs/ChatGPT_tools.md | ChatGPT applications and tools |
| docs/ChatGPT_plugins.md | ChatGPT plugins documentation |
| docs/ChatGPT_dev.md | Development guidance for ChatGPT applications |
| docs/LLM_RAG.md | RAG implementation guide |
| docs/Sora.md | Sora text-to-video model documentation |
| docs/LLMs.md | Large language models overview |
| docs/AGI.md | AGI resources and documentation |
| docs/AI_tools.md | AI productivity tools |
| docs/AI_money.md | AI monetization strategies |

Sources: [README.md:40-53]()

## Contribution and Community

The awesome-chatgpt-zh repository encourages contributions from the community through issues and pull requests. It also maintains active communication channels through WeChat public accounts and Telegram groups.

Sources: [README.md:57-68](), [README.md:75-79]()

## Conclusion

The awesome-chatgpt-zh repository provides a comprehensive, well-organized collection of resources for Chinese users interested in ChatGPT and related technologies. From basic usage to advanced development techniques, it covers the full spectrum of the ChatGPT ecosystem, serving as an invaluable resource for users at all levels of expertise.

---

