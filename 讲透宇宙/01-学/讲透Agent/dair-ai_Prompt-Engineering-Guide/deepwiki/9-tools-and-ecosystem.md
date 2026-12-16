<!-- source: DeepWiki mcp.deepwiki.com · repo dair-ai/Prompt-Engineering-Guide · page 9 Tools and Ecosystem · fetched 2026-11-13 -->

# Tools & Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pages/models/chatgpt.en.mdx](pages/models/chatgpt.en.mdx)
- [pages/models/collection.en.mdx](pages/models/collection.en.mdx)
- [pages/models/collection.zh.mdx](pages/models/collection.zh.mdx)
- [pages/models/gpt-4.en.mdx](pages/models/gpt-4.en.mdx)
- [pages/models/llama.en.mdx](pages/models/llama.en.mdx)
- [pages/papers.en.mdx](pages/papers.en.mdx)
- [pages/papers.pt.mdx](pages/papers.pt.mdx)
- [pages/readings.en.mdx](pages/readings.en.mdx)
- [pages/research/llm-agents.en.mdx](pages/research/llm-agents.en.mdx)
- [pages/research/rag.en.mdx](pages/research/rag.en.mdx)
- [pages/risks/biases.en.mdx](pages/risks/biases.en.mdx)
- [pages/tools.ca.mdx](pages/tools.ca.mdx)
- [pages/tools.en.mdx](pages/tools.en.mdx)
- [pages/tools.es.mdx](pages/tools.es.mdx)
- [pages/tools.fi.mdx](pages/tools.fi.mdx)
- [pages/tools.fr.mdx](pages/tools.fr.mdx)
- [pages/tools.it.mdx](pages/tools.it.mdx)
- [pages/tools.jp.mdx](pages/tools.jp.mdx)
- [pages/tools.kr.mdx](pages/tools.kr.mdx)
- [pages/tools.pt.mdx](pages/tools.pt.mdx)
- [pages/tools.tr.mdx](pages/tools.tr.mdx)
- [pages/tools.zh.mdx](pages/tools.zh.mdx)

</details>



This document provides a comprehensive overview of tools and libraries used for prompt engineering. It covers software resources that assist in creating, testing, optimizing, and deploying prompts for large language models (LLMs).

## Purpose and Scope

The tools and libraries documented here support the prompt engineering workflow from conception to production. For information about specific prompt engineering techniques, see [Prompting Techniques](#3), and for information about AI agents that leverage these tools, see [AI Agents](#6).

Sources: [pages/tools.en.mdx:1-69]()

## Categories of Prompt Engineering Tools

Prompt engineering tools can be organized into several functional categories based on their primary purpose in the development workflow:

```mermaid
flowchart TD
    PE["Prompt Engineering Tools"] --> Creation["Prompt Creation & Design"]
    PE --> Testing["Testing & Evaluation"]
    PE --> Development["Development Frameworks"]
    PE --> Deployment["Deployment & Production"]
    PE --> Marketplace["Marketplaces & Sharing"]
    PE --> ImageGen["Image Generation"]
    
    Creation --> Playgrounds["Model Playgrounds"]
    Creation --> Builders["Visual Prompt Builders"]
    Creation --> Generators["Prompt Optimizers"]
    
    Testing --> Evaluators["Prompt Evaluators"]
    Testing --> Adversarial["Adversarial Testing"]
    Testing --> Bench["Benchmarking Tools"]
    
    Development --> Frameworks["LLM Frameworks"]
    Development --> Libs["Utility Libraries"]
    Development --> RAG["RAG Frameworks"]
    
    Deployment --> Platforms["Application Platforms"]
    Deployment --> Integration["Integration Tools"]
    Deployment --> Monitoring["Monitoring Solutions"]
    
    Marketplace --> Community["Community Platforms"]
    Marketplace --> Commercial["Commercial Marketplaces"]
```

Sources: [pages/tools.en.mdx:5-68]()

## Prompt Engineering Workflow

This diagram illustrates how different categories of tools support the prompt engineering lifecycle:

```mermaid
flowchart LR
    subgraph "Problem Definition"
        PD["Define Requirements"]
    end
    
    subgraph "Prompt Development"
        PC["Prompt Creation"]
        PI["Prompt Iteration"]
        PT["Prompt Testing"]
    end
    
    subgraph "Deployment"
        PD2["Integration"]
        PM["Monitoring"]
    end
    
    PD --> PC
    PC --> PI
    PI --> PT
    PT -->|Needs Improvement| PI
    PT -->|Satisfactory| PD2
    PD2 --> PM
    PM -->|Feedback Loop| PI
    
    subgraph "Supporting Tools"
        TC["Creation Tools:
        - OpenAI Playground
        - Visual Prompt Builder
        - PromptPerfect"]
        
        TE["Evaluation Tools:
        - betterprompt
        - PromptTools
        - YiVal"]
        
        TF["Frameworks:
        - LangChain
        - LlamaIndex
        - Guidance"]
        
        TD["Deployment Tools:
        - Dify
        - Chainlit
        - Promptly"]
        
        TM["Monitoring Tools:
        - LangSmith
        - Portkey AI
        - EmergentMind"]
    end
    
    PC -.-> TC
    PT -.-> TE
    PI -.-> TF
    PD2 -.-> TD
    PM -.-> TM
```

Sources: [pages/tools.en.mdx:5-68]()

## Key Tools by Category

### 1. Prompt Creation and Design

Model playgrounds and visual builders provide interfaces for experimenting with prompts:

| Tool | Type | Description |
|------|------|-------------|
| [OpenAI Playground](https://beta.openai.com/playground) | Playground | Official interface for OpenAI models |
| [Google AI Studio](https://ai.google.dev/) | Playground | Interface for Google's AI models |
| [LM Studio](https://lmstudio.ai/) | Desktop App | Run open-source LLMs locally |
| [ollama](https://github.com/jmorganca/ollama) | CLI Tool | Run LLMs locally from the command line |
| [Visual Prompt Builder](https://tools.saxifrage.xyz/prompt) | Builder | Visual interface for constructing prompts |
| [ClickPrompt](https://github.com/prompt-engineering/click-prompt) | Builder | Open-source prompt builder with templates |
| [PromptPerfect](https://promptperfect.jina.ai/) | Optimizer | Tool for optimizing prompts for better performance |
| [OptimusPrompt](https://www.optimusprompt.ai) | Optimizer | AI-powered prompt optimization platform |

Sources: [pages/tools.en.mdx:12-17, 39-42, 45-46, 52-54, 58]()

### 2. Testing and Evaluation

Tools for assessing prompt quality, robustness, and performance:

| Tool | Type | Description |
|------|------|-------------|
| [betterprompt](https://github.com/stjordanis/betterprompt) | Evaluator | Library for evaluating prompt quality |
| [PromptTools](https://github.com/hegelai/prompttools) | Testing Platform | Comprehensive prompt testing framework |
| [PromptBench](https://github.com/microsoft/promptbench) | Benchmarking | Framework for evaluating prompt robustness |
| [hwchase17/adversarial-prompts](https://github.com/hwchase17/adversarial-prompts) | Adversarial Testing | Collection of adversarial prompts |
| [PromptInject](https://github.com/agencyenterprise/PromptInject) | Security Testing | Framework for testing prompt injection vulnerabilities |
| [LangBear](https://langbear.runbear.io) | Benchmarking | Platform for language model benchmarking |
| [GPTTools](https://gpttools.com/comparisontool) | Comparison | Tool for comparing prompt performance |
| [YiVal](https://github.com/YiVal/YiVal) | Evaluation | Open-source framework for evaluating prompts |

Sources: [pages/tools.en.mdx:10, 26-27, 30, 51, 55, 60-61, 68]()

### 3. Development Frameworks and Libraries

Frameworks and libraries for building LLM-powered applications:

| Tool | Type | Description |
|------|------|-------------|
| [LangChain](https://github.com/hwchase17/langchain) | Framework | Framework for developing LLM applications |
| [LangSmith](https://docs.smith.langchain.com) | Development Tool | Debugging and monitoring for LangChain |
| [GPT Index/LlamaIndex](https://github.com/jerryjliu/gpt_index) | Framework | Framework for connecting data to LLMs |
| [Guidance](https://github.com/microsoft/guidance) | Library | Microsoft's framework for controlled text generation |
| [Outlines](https://github.com/normal-computing/outlines) | Library | Library for structured text generation |
| [OpenPrompt](https://github.com/thunlp/OpenPrompt) | Library | Library for prompt-learning research |
| [Prompt Engine](https://github.com/microsoft/prompt-engine) | Library | Microsoft's prompt engineering library |
| [fastRAG](https://github.com/IntelLabs/fastRAG) | RAG Framework | Optimized framework for RAG applications |

Sources: [pages/tools.en.mdx:21, 24-25, 31-32, 36-37, 40-41, 44, 52]()

### 4. Deployment and Production

Platforms and tools for deploying LLM applications:

| Tool | Type | Description |
|------|------|-------------|
| [Dify](https://dify.ai/) | Application Platform | Open-source platform for LLM applications |
| [DUST](https://dust.tt) | Development Platform | Platform for building LLM-powered applications |
| [Agenta](https://github.com/Agenta-AI/agenta) | Development Platform | Open-source platform for LLM application development |
| [Promptly](https://trypromptly.com/) | Application Platform | Platform for building AI applications |
| [Chainlit](https://github.com/chainlit/chainlit) | UI Framework | Library for building ChatGPT-like interfaces |
| [Portkey AI](https://portkey.ai/) | API Gateway | API gateway and observability for LLMs |
| [ActionSchema](https://actionschema.com) | Integration | Framework for defining action schemas for LLMs |
| [AnySolve](https://www.anysolve.ai) | Monitoring | AI observability and analytics platform |

Sources: [pages/tools.en.mdx:5-8, 11, 13-16, 46, 59]()

### 5. Marketplaces and Sharing Platforms

Platforms for discovering, sharing, and trading prompts:

| Tool | Type | Description |
|------|------|-------------|
| [FlowGPT](https://flowgpt.com) | Community | Platform for sharing prompts |
| [Prompt Base](https://promptbase.com) | Marketplace | Marketplace for buying and selling prompts |
| [sharegpt](https://sharegpt.com) | Sharing | Platform for sharing ChatGPT conversations |
| [Prompt Apps](https://chatgpt-prompt-apps.com/) | Collection | Collection of prompt-based applications |
| [PromptSource](https://github.com/bigscience-workshop/promptsource) | Repository | Repository of prompts for research |
| [Scale SpellBook](https://scale.com/spellbook) | Enterprise | Enterprise prompt management platform |
| [Promptmetheus](https://promptmetheus.com) | Collaboration | Collaborative prompt engineering platform |
| [EmergentMind](https://www.emergentmind.com) | Community | Platform for tracking prompts in production |

Sources: [pages/tools.en.mdx:18, 20, 48-50, 57, 62-63]()

### 6. Image Generation Tools

Tools specifically designed for generating images using prompts:

| Tool | Type | Description |
|------|------|-------------|
| [DreamStudio](https://beta.dreamstudio.ai) | Interface | Interface for Stability AI's image generation models |
| [Playground](https://playgroundai.com) | Platform | Platform for AI image generation |
| [Lexica](https://lexica.art) | Search Engine | Search engine and generator for AI art |
| [Prodia](https://app.prodia.com/#/) | Platform | AI image generation platform |

Sources: [pages/tools.en.mdx:14, 33, 45, 47]()

## Comprehensive Tool Directory

The following table provides an alphabetical listing of all tools and libraries referenced in this guide:

| Tool | Category | URL |
|------|----------|-----|
| ActionSchema | Integration | https://actionschema.com |
| Agenta | Application Platform | https://github.com/Agenta-AI/agenta |
| AI Test Kitchen | Playground | https://aitestkitchen.withgoogle.com |
| AnySolve | Monitoring | https://www.anysolve.ai |
| AnythingLLM | RAG Framework | https://github.com/Mintplex-Labs/anything-llm |
| betterprompt | Evaluation | https://github.com/stjordanis/betterprompt |
| Chainlit | UI Framework | https://github.com/chainlit/chainlit |
| ChatGPT Prompt Generator | Generator | https://huggingface.co/spaces/merve/ChatGPT-prompt-generator |
| ClickPrompt | Builder | https://github.com/prompt-engineering/click-prompt |
| DreamStudio | Image Generation | https://beta.dreamstudio.ai |
| Dify | Application Platform | https://dify.ai/ |
| DUST | Development Platform | https://dust.tt |
| Dyno | Testing | https://trydyno.com |
| EmergentMind | Community | https://www.emergentmind.com |
| EveryPrompt | Builder | https://www.everyprompt.com |
| FlowGPT | Community | https://flowgpt.com |
| fastRAG | RAG Framework | https://github.com/IntelLabs/fastRAG |
| Google AI Studio | Playground | https://ai.google.dev/ |
| Guardrails | Validation | https://github.com/ShreyaR/guardrails |
| Guidance | Framework | https://github.com/microsoft/guidance |
| GPT Index/LlamaIndex | Framework | https://github.com/jerryjliu/gpt_index |
| GPTTools | Comparison | https://gpttools.com/comparisontool |
| hwchase17/adversarial-prompts | Adversarial Testing | https://github.com/hwchase17/adversarial-prompts |
| Interactive Composition Explorer | Research | https://github.com/oughtinc/ice |
| Knit | Collaboration | https://promptknit.com |
| LangBear | Benchmarking | https://langbear.runbear.io |
| LangChain | Framework | https://github.com/hwchase17/langchain |
| LangSmith | Development Tool | https://docs.smith.langchain.com |
| Lexica | Image Generation | https://lexica.art |
| LMFlow | Framework | https://github.com/OptimalScale/LMFlow |
| LM Studio | Desktop App | https://lmstudio.ai/ |
| loom | Research | https://github.com/socketteer/loom |
| Metaprompt | Optimizer | https://metaprompt.vercel.app/?task=gpt |
| ollama | CLI Tool | https://github.com/jmorganca/ollama |
| OpenAI Playground | Playground | https://beta.openai.com/playground |
| OpenICL | Research | https://github.com/Shark-NLP/OpenICL |
| OpenPrompt | Library | https://github.com/thunlp/OpenPrompt |
| OpenPlayground | Playground | https://nat.dev/ |
| OptimusPrompt | Optimizer | https://www.optimusprompt.ai |
| Outlines | Library | https://github.com/normal-computing/outlines |
| Playground | Image Generation | https://playgroundai.com |
| Portkey AI | API Gateway | https://portkey.ai/ |
| Prodia | Image Generation | https://app.prodia.com/#/ |
| Prompt Apps | Collection | https://chatgpt-prompt-apps.com/ |
| PromptAppGPT | Tool | https://github.com/mleoking/PromptAppGPT |
| Prompt Base | Marketplace | https://promptbase.com |
| PromptBench | Benchmarking | https://github.com/microsoft/promptbench |
| Prompt Engine | Library | https://github.com/microsoft/prompt-engine |
| prompted.link | Builder | https://prompted.link |
| Prompter | Builder | https://prompter.engineer |
| PromptInject | Security Testing | https://github.com/agencyenterprise/PromptInject |
| Prompts.ai | Builder | https://github.com/sevazhidkov/prompts-ai |
| Promptmetheus | Collaboration | https://promptmetheus.com |
| PromptPerfect | Optimizer | https://promptperfect.jina.ai/ |
| Promptly | Application Platform | https://trypromptly.com/ |
| PromptSource | Repository | https://github.com/bigscience-workshop/promptsource |
| PromptTools | Testing Platform | https://github.com/hegelai/prompttools |
| Scale SpellBook | Enterprise | https://scale.com/spellbook |
| sharegpt | Sharing | https://sharegpt.com |
| SmartGPT | Tool | https://getsmartgpt.com |
| ThoughtSource | Research | https://github.com/OpenBioLink/ThoughtSource |
| Visual Prompt Builder | Builder | https://tools.saxifrage.xyz/prompt |
| Wordware | Content Generation | https://www.wordware.ai |
| YiVal | Evaluation | https://github.com/YiVal/YiVal |

Sources: [pages/tools.en.mdx:5-68]()

## Integration Patterns

Different tools can be combined to create comprehensive prompt engineering pipelines:

```mermaid
flowchart TD
    subgraph "User Interface"
        UI1["Playgrounds
        - OpenAI Playground
        - Google AI Studio"]
        
        UI2["Visual Tools
        - ClickPrompt
        - Visual Prompt Builder"]
        
        UI3["Custom UIs
        - Chainlit
        - Dify"]
    end
    
    subgraph "Development"
        DV1["Frameworks
        - LangChain
        - LlamaIndex"]
        
        DV2["Libraries
        - Prompt Engine
        - Guidance"]
        
        DV3["RAG Solutions
        - fastRAG
        - AnythingLLM"]
    end
    
    subgraph "Evaluation"
        EV1["Testing
        - PromptTools
        - betterprompt"]
        
        EV2["Benchmarking
        - LangBear
        - GPTTools"]
    end
    
    subgraph "Deployment"
        DP1["Platforms
        - Promptly
        - DUST"]
        
        DP2["Integration
        - Portkey AI
        - ActionSchema"]
        
        DP3["Monitoring
        - LangSmith
        - EmergentMind"]
    end
    
    subgraph "Model Layer"
        ML1["API Models
        - OpenAI
        - Google"]
        
        ML2["Open Source
        - via ollama
        - via LM Studio"]
    end
    
    UI1 --> DV1
    UI2 --> DV1
    UI3 --> DV1
    
    DV1 --> DV2
    DV1 --> DV3
    
    DV1 --> EV1
    DV2 --> EV1
    EV1 --> EV2
    
    EV2 --> DP1
    DV1 --> DP1
    DP1 --> DP2
    DP2 --> DP3
    
    DP1 --> ML1
    DP1 --> ML2
    ML1 -.-> DP3
    ML2 -.-> DP3
```

Sources: [pages/tools.en.mdx:5-68]()

---

