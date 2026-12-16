<!-- source: DeepWiki mcp.deepwiki.com · repo dair-ai/Prompt-Engineering-Guide · page 8 Research Papers and Findings · fetched 2026-11-19 -->

# Research Papers and Findings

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

</details>



This document organizes the extensive research literature on prompt engineering, large language models (LLMs), and related techniques. The repository maintains a collection of 600+ research papers, systematically categorized by topic and continuously updated. This page serves as a guide to navigating the research literature, understanding the taxonomy of approaches, and accessing deep-dive analyses on specialized topics like Retrieval Augmented Generation (RAG) and LLM agents.

For practical implementation guides of techniques discussed in these papers, see [Prompting Techniques](#4). For model-specific capabilities and benchmarks, see [LLM Models Documentation](#6).

## Research Collection Structure

The research papers collection is organized into three primary categories defined in [pages/papers.en.mdx:1-185]():

1. **Overviews** - Survey papers and systematic reviews of prompt engineering and LLM capabilities
2. **Approaches** - Papers introducing new prompting techniques, optimization methods, and reasoning strategies
3. **Applications** - Papers demonstrating domain-specific applications and use cases

```mermaid
graph TB
    subgraph "Research Organization Structure"
        PapersPage["pages/papers.en.mdx<br/>600+ papers<br/>Daily updates"]
        ReadingsPage["pages/readings.en.mdx<br/>Additional resources<br/>Community content"]
        
        subgraph "Category: Overviews"
            Surveys["Survey Papers<br/>- Systematic surveys<br/>- Meta-analyses<br/>- Field overviews"]
        end
        
        subgraph "Category: Approaches"
            Techniques["Technique Papers<br/>- CoT variants<br/>- Optimization methods<br/>- Novel architectures"]
        end
        
        subgraph "Category: Applications"
            UseCases["Application Papers<br/>- Domain-specific<br/>- Task-specific<br/>- Industry applications"]
        end
        
        subgraph "Deep Dives"
            RAGResearch["pages/research/rag.en.mdx<br/>RAG deep dive"]
            AgentResearch["pages/research/llm-agents.en.mdx<br/>Agents deep dive"]
        end
        
        PapersPage --> Surveys
        PapersPage --> Techniques
        PapersPage --> UseCases
        
        Techniques --> RAGResearch
        Techniques --> AgentResearch
        UseCases --> RAGResearch
        UseCases --> AgentResearch
    end
```

Sources: [pages/papers.en.mdx:1-185](), [pages/research/rag.en.mdx:1-184](), [pages/research/llm-agents.en.mdx:1-172]()

## Papers Collection Organization

### Overview Papers

The collection includes major survey papers that provide comprehensive reviews of the field. Key surveys are catalogued in [pages/papers.en.mdx:5-25]():

| Survey Type | Notable Papers | Release Period |
|------------|----------------|----------------|
| Systematic Surveys | "The Prompt Report: A Systematic Survey of Prompting Techniques" | June 2024 |
| Hallucination Studies | "A Survey on Hallucination in Large Language Models" | November 2023 |
| RLHF Perspectives | "An RL Perspective on RLHF, Prompting, and Beyond" | October 2023 |
| Methodology Comparisons | "Few-shot Fine-tuning vs. In-context Learning" | May 2023 |
| Comprehensive Reviews | "Pre-train, Prompt, and Predict: A Systematic Survey" | July 2021 |

These papers are referenced throughout the guide to provide theoretical grounding for practical techniques.

Sources: [pages/papers.en.mdx:5-25]()

### Approach Papers

The approaches category contains 150+ papers on novel prompting techniques organized chronologically in [pages/papers.en.mdx:27-185](). The taxonomy includes:

```mermaid
graph TB
    Approaches["Approach Papers<br/>pages/papers.en.mdx:27-185"]
    
    subgraph "Reasoning Enhancement"
        CoTFamily["Chain-of-Thought Family<br/>- Zero-Shot CoT<br/>- Auto-CoT<br/>- Self-Consistency"]
        TreeBased["Tree-Based Methods<br/>- Tree of Thoughts<br/>- Graph of Thoughts<br/>- Skeleton-of-Thought"]
    end
    
    subgraph "Knowledge Integration"
        Retrieval["Retrieval Methods<br/>- RAG papers<br/>- Generated Knowledge<br/>- Query rewriting"]
        Tools["Tool Usage<br/>- ReAct<br/>- ART<br/>- HuggingGPT"]
    end
    
    subgraph "Optimization"
        AutoPrompt["Automated Prompting<br/>- APE<br/>- Active-Prompt<br/>- EvoPrompting"]
        Compression["Efficiency<br/>- LLMLingua<br/>- Prompt compression<br/>- Context optimization"]
    end
    
    subgraph "Specialized"
        Multimodal["Multimodal<br/>- Multimodal CoT<br/>- Vision+Text"]
        CodeGen["Code Generation<br/>- PAL<br/>- Program synthesis"]
    end
    
    Approaches --> CoTFamily
    Approaches --> TreeBased
    Approaches --> Retrieval
    Approaches --> Tools
    Approaches --> AutoPrompt
    Approaches --> Compression
    Approaches --> Multimodal
    Approaches --> CodeGen
```

Sources: [pages/papers.en.mdx:27-185]()

### Application Papers

Application papers demonstrate practical implementations across domains, catalogued in [pages/papers.en.mdx:186-end](). Major application areas include:

| Domain | Example Papers | File Reference |
|--------|---------------|----------------|
| Healthcare | Medical Q&A, diagnosis support, patient interaction | [pages/papers.en.mdx:270-271]() |
| Software Engineering | Code generation, debugging, testing | [pages/papers.en.mdx:233-235]() |
| Scientific Research | Chemistry automation, academic writing, data analysis | [pages/papers.en.mdx:267-268]() |
| Finance | Stock analysis, risk assessment, KPI retrieval | [pages/papers.en.mdx:234]() |
| Education | Tutoring, grading, question generation | [pages/papers.en.mdx:213]() |
| Content Generation | Summarization, translation, creative writing | [pages/papers.en.mdx:228-229]() |

Sources: [pages/papers.en.mdx:186-end]()

## Research Deep Dives

### RAG Research Deep Dive

The repository includes a comprehensive deep dive into RAG research at [pages/research/rag.en.mdx:1-184](). This section synthesizes findings from the survey "Retrieval-Augmented Generation for Large Language Models: A Survey" (Gao et al., 2023).

**RAG Research Architecture:**

```mermaid
graph TB
    RAGResearch["RAG Research Deep Dive<br/>pages/research/rag.en.mdx"]
    
    subgraph "RAG Paradigms"
        NaiveRAG["Naive RAG<br/>Traditional index-retrieve-generate<br/>pages/research/rag.en.mdx:51-57"]
        AdvancedRAG["Advanced RAG<br/>Pre/post-retrieval optimization<br/>pages/research/rag.en.mdx:59-67"]
        ModularRAG["Modular RAG<br/>Flexible component architecture<br/>pages/research/rag.en.mdx:69-81"]
    end
    
    subgraph "Core Components"
        Retrieval["Retrieval Component<br/>- Semantic representations<br/>- Query alignment<br/>pages/research/rag.en.mdx:85-108"]
        Generation["Generation Component<br/>- Post-retrieval processing<br/>- LLM fine-tuning<br/>pages/research/rag.en.mdx:110-116"]
        Augmentation["Augmentation Process<br/>- Iterative retrieval<br/>- Adaptive retrieval<br/>pages/research/rag.en.mdx:118-139"]
    end
    
    subgraph "Evaluation"
        Metrics["RAG Metrics<br/>- Context relevance<br/>- Answer faithfulness<br/>pages/research/rag.en.mdx:153-165"]
        Benchmarks["Benchmarks<br/>- RGB, RECALL<br/>- RAGAS, ARES<br/>pages/research/rag.en.mdx:164"]
    end
    
    RAGResearch --> NaiveRAG
    RAGResearch --> AdvancedRAG
    RAGResearch --> ModularRAG
    
    ModularRAG --> Retrieval
    ModularRAG --> Generation
    ModularRAG --> Augmentation
    
    Augmentation --> Metrics
    Metrics --> Benchmarks
```

**Key Research Findings:**

| Research Area | Key Insights | File Reference |
|---------------|--------------|----------------|
| Chunking Strategies | Model performance varies by block size; sentence transformers excel on single sentences, ada-002 on 256-512 tokens | [pages/research/rag.en.mdx:92]() |
| Fine-tuning Embeddings | Domain-specific fine-tuning significantly improves retrieval relevance (e.g., BGE-large-EN) | [pages/research/rag.en.mdx:93]() |
| Query Rewriting | Query2Doc, ITER-RETGEN, and HyDE improve semantic alignment | [pages/research/rag.en.mdx:99]() |
| Post-retrieval Optimization | Reranking and compression address context window limits | [pages/research/rag.en.mdx:114-115]() |
| RAG vs Fine-tuning | RAG excels at integrating new knowledge; fine-tuning improves format/style adherence | [pages/research/rag.en.mdx:141-151]() |

Sources: [pages/research/rag.en.mdx:1-184]()

### LLM Agents Research

The LLM agents research section at [pages/research/llm-agents.en.mdx:1-172]() provides a comprehensive analysis of agent architectures, capabilities, and applications.

**LLM Agent Framework Architecture:**

```mermaid
graph TB
    AgentFramework["LLM Agent Framework<br/>pages/research/llm-agents.en.mdx:28-43"]
    
    subgraph "Core Components"
        Brain["Agent/Brain Module<br/>LLM coordinator<br/>pages/research/llm-agents.en.mdx:39-44"]
        Planning["Planning Module<br/>- Task decomposition<br/>- Feedback loops<br/>pages/research/llm-agents.en.mdx:46-71"]
        Memory["Memory Module<br/>- Short-term context<br/>- Long-term storage<br/>pages/research/llm-agents.en.mdx:73-83"]
        Tools["Tool Integration<br/>- External APIs<br/>- Code execution<br/>pages/research/llm-agents.en.mdx:85-97"]
    end
    
    subgraph "Planning Strategies"
        NoFeedback["Without Feedback<br/>- CoT decomposition<br/>- ToT exploration<br/>pages/research/llm-agents.en.mdx:47-52"]
        WithFeedback["With Feedback<br/>- ReAct pattern<br/>- Reflexion<br/>pages/research/llm-agents.en.mdx:54-71"]
    end
    
    subgraph "Applications"
        ChemCrow["ChemCrow<br/>Chemistry automation<br/>pages/research/llm-agents.en.mdx:113"]
        MetaGPT["MetaGPT<br/>Software engineering<br/>pages/research/llm-agents.en.mdx:117"]
        DBAdmin["D-Bot<br/>Database administration<br/>pages/research/llm-agents.en.mdx:118"]
    end
    
    subgraph "Evaluation"
        AgentBench["AgentBench<br/>8 environments<br/>pages/research/llm-agents.en.mdx:145-157"]
        Benchmarks["Other Benchmarks<br/>ALFWorld, WebArena<br/>ToolBench, etc.<br/>pages/research/llm-agents.en.mdx:156"]
    end
    
    AgentFramework --> Brain
    Brain --> Planning
    Brain --> Memory
    Brain --> Tools
    
    Planning --> NoFeedback
    Planning --> WithFeedback
    
    Brain --> ChemCrow
    Brain --> MetaGPT
    Brain --> DBAdmin
    
    AgentFramework --> AgentBench
    AgentFramework --> Benchmarks
```

**Notable Agent Research Papers:**

| Application Domain | Notable Papers | File Reference |
|-------------------|----------------|----------------|
| Scientific Research | ChemCrow (chemistry), Boiko et al. (experiment automation) | [pages/research/llm-agents.en.mdx:113-114]() |
| Software Engineering | ChatDev, ToolLLM, MetaGPT | [pages/research/llm-agents.en.mdx:117]() |
| Healthcare | Ma et al. (mental health support) | [pages/research/llm-agents.en.mdx:108]() |
| Economics | Horton (economic behavior simulation) | [pages/research/llm-agents.en.mdx:109]() |
| Social Simulation | Generative Agents, AgentSims (daily life simulation) | [pages/research/llm-agents.en.mdx:110]() |
| Database Systems | D-Bot (database administration) | [pages/research/llm-agents.en.mdx:118]() |

**Agent Framework Tools:**

The research references key frameworks implemented in the ecosystem:

| Framework | Purpose | File Reference |
|-----------|---------|----------------|
| LangChain | Multi-agent applications | [pages/research/llm-agents.en.mdx:130]() |
| AutoGen | Conversational multi-agent systems | [pages/research/llm-agents.en.mdx:133]() |
| LlamaIndex | Data connection framework | [pages/research/llm-agents.en.mdx:135]() |
| OpenAgents | Open agent hosting platform | [pages/research/llm-agents.en.mdx:134]() |

Sources: [pages/research/llm-agents.en.mdx:1-172]()

## Model Documentation and Research

### LLM Collection

The repository maintains comprehensive documentation on 70+ LLM models at [pages/models/collection.en.mdx:1-108](). The collection spans from 2018 to 2023 and includes:

```mermaid
graph LR
    ModelCollection["LLM Collection<br/>pages/models/collection.en.mdx<br/>70+ models"]
    
    subgraph "Model Families"
        GPTFamily["GPT Family<br/>GPT → GPT-2 → GPT-3 → GPT-4<br/>pages/models/collection.en.mdx:52"]
        OpenModels["Open Models<br/>LLaMA, Mistral, Falcon<br/>pages/models/collection.en.mdx:11-14"]
        InstructModels["Instruction-Tuned<br/>FLAN, T0, InstructGPT<br/>pages/models/collection.en.mdx:61-80"]
        CodeModels["Code Models<br/>Codex, CodeGen, StarCoder<br/>pages/models/collection.en.mdx:29-31"]
    end
    
    subgraph "Model Details"
        Capabilities["Capabilities<br/>Benchmarks<br/>Performance metrics"]
        Limitations["Limitations<br/>Known issues<br/>Failure modes"]
        Papers["Associated Papers<br/>Technical reports<br/>Research papers"]
    end
    
    ModelCollection --> GPTFamily
    ModelCollection --> OpenModels
    ModelCollection --> InstructModels
    ModelCollection --> CodeModels
    
    GPTFamily --> Capabilities
    GPTFamily --> Limitations
    GPTFamily --> Papers
```

**Model Timeline Table:**

| Model | Release Date | Parameters | Key Features | File Reference |
|-------|--------------|------------|--------------|----------------|
| GPT | Jun 2018 | - | Generative pre-training | [pages/models/collection.en.mdx:100]() |
| BERT | Oct 2018 | - | Bidirectional encoder | [pages/models/collection.en.mdx:99]() |
| GPT-2 | Nov 2019 | 1.5B | Unsupervised multitask | [pages/models/collection.en.mdx:97]() |
| GPT-3 | May 2020 | 175B | Few-shot learning | [pages/models/collection.en.mdx:92]() |
| Codex | Jul 2021 | 12B | Code generation | [pages/models/collection.en.mdx:85]() |
| InstructGPT | Mar 2022 | 175B | RLHF training | [pages/models/collection.en.mdx:70]() |
| ChatGPT | Nov 2022 | - | Conversational AI | [pages/models/collection.en.mdx:54]() |
| LLaMA | Feb 2023 | 7-65B | Efficient foundations | [pages/models/collection.en.mdx:53]() |
| GPT-4 | Mar 2023 | - | Multimodal capabilities | [pages/models/collection.en.mdx:52]() |
| Mistral-7B | Sep 2023 | 7B | Sliding-window attention | [pages/models/collection.en.mdx:12]() |

Sources: [pages/models/collection.en.mdx:1-108]()

### Model-Specific Research

**GPT-4 Research:**

The GPT-4 documentation at [pages/models/gpt-4.en.mdx:1-282]() includes extensive research findings:

- **Vision Capabilities:** Multimodal processing with image+text inputs [pages/models/gpt-4.en.mdx:39-76]()
- **Function Calling:** Structured tool integration with JSON schemas [pages/models/gpt-4.en.mdx:188-213]()
- **Limitations:** Documented failure modes and hallucination issues [pages/models/gpt-4.en.mdx:215-240]()
- **Research Papers:** 35+ papers evaluating GPT-4 capabilities [pages/models/gpt-4.en.mdx:245-282]()

**ChatGPT Research:**

The ChatGPT documentation at [pages/models/chatgpt.en.mdx:1-282]() catalogs 80+ research papers analyzing:

- Conversational capabilities and RLHF training [pages/models/chatgpt.en.mdx:18-23]()
- Domain-specific performance (medical, legal, educational) [pages/models/chatgpt.en.mdx:163-282]()
- Biases and fairness concerns [pages/models/chatgpt.en.mdx:169-170]()
- Multilingual capabilities [pages/models/chatgpt.en.mdx:206-207]()

Sources: [pages/models/gpt-4.en.mdx:1-282](), [pages/models/chatgpt.en.mdx:1-282]()

## Research-to-Implementation Pipeline

```mermaid
graph TB
    subgraph "Research Papers"
        SurveyPapers["Survey Papers<br/>pages/papers.en.mdx:5-25"]
        TechniquePapers["Technique Papers<br/>pages/papers.en.mdx:27-185"]
        ApplicationPapers["Application Papers<br/>pages/papers.en.mdx:186-end"]
    end
    
    subgraph "Deep Dive Analysis"
        RAGAnalysis["RAG Deep Dive<br/>pages/research/rag.en.mdx"]
        AgentAnalysis["Agent Deep Dive<br/>pages/research/llm-agents.en.mdx"]
    end
    
    subgraph "Implementation Guides"
        TechniqueGuides["Technique Guides<br/>pages/techniques/*.mdx<br/>CoT, ToT, RAG, ReAct"]
        ApplicationGuides["Application Guides<br/>pages/applications/*.mdx<br/>Function calling, fine-tuning"]
        ModelGuides["Model Guides<br/>pages/models/*.mdx<br/>GPT-4, ChatGPT, LLaMA"]
    end
    
    subgraph "Executable Examples"
        Notebooks["Jupyter Notebooks<br/>notebooks/pe-*.ipynb<br/>Practical implementations"]
    end
    
    SurveyPapers --> RAGAnalysis
    TechniquePapers --> RAGAnalysis
    TechniquePapers --> AgentAnalysis
    
    RAGAnalysis --> TechniqueGuides
    AgentAnalysis --> TechniqueGuides
    TechniquePapers --> TechniqueGuides
    
    TechniqueGuides --> ApplicationGuides
    ApplicationPapers --> ApplicationGuides
    
    ModelGuides --> ApplicationGuides
    ApplicationGuides --> Notebooks
```

This pipeline shows how research findings flow from papers through analysis into practical implementation guides and executable code examples.

Sources: [pages/papers.en.mdx:1-end](), [pages/research/rag.en.mdx:1-184](), [pages/research/llm-agents.en.mdx:1-172]()

## Additional Reading Materials

The [pages/readings.en.mdx:1-124]() file contains supplementary resources including:

**Resource Categories:**

| Category | Count | Examples | File Reference |
|----------|-------|----------|----------------|
| Academic Courses | 5+ | CS324 (Stanford), CS224N | [pages/readings.en.mdx:29-31]() |
| Technical Guides | 20+ | OpenAI Cookbook, Lilian Weng's blog | [pages/readings.en.mdx:75-86]() |
| Community Resources | 30+ | Awesome ChatGPT Prompts, prompt templates | [pages/readings.en.mdx:16-17]() |
| Industry Insights | 15+ | AI job trends, production challenges | [pages/readings.en.mdx:13-14]() |
| Tool Documentation | 10+ | LangChain docs, prompt engineering tools | [pages/readings.en.mdx:85-86]() |

Sources: [pages/readings.en.mdx:1-124]()

## Research Update Process

The papers collection is maintained through a daily update process. New papers are:

1. Added to [pages/papers.en.mdx]() with date, title, and arXiv link
2. Categorized into Overviews, Approaches, or Applications
3. Analyzed for integration into technique guides
4. Considered for deep-dive sections if significant

The localized versions (e.g., [pages/papers.pt.mdx:1-end]()) are updated in parallel to maintain multilingual accessibility.

Sources: [pages/papers.en.mdx:3-4](), [pages/papers.pt.mdx:3-4]()

## Navigating the Research Collection

**By Research Interest:**

- **Theoretical Foundations:** Start with Overview papers [pages/papers.en.mdx:5-25]()
- **Technique Development:** Explore Approaches section [pages/papers.en.mdx:27-185]()
- **Practical Applications:** Review Applications section [pages/papers.en.mdx:186-end]()
- **Specialized Topics:** Read RAG or Agents deep dives [pages/research/]()

**By Implementation Need:**

- **Building RAG systems:** [pages/research/rag.en.mdx]() → RAG technique guide (#4.7)
- **Creating agents:** [pages/research/llm-agents.en.mdx]() → Agents guide (#7)
- **Model selection:** [pages/models/collection.en.mdx]() → Model-specific guides (#6)
- **Specific techniques:** Papers → Technique guides (#4) → Notebooks (#11)

**Research Metrics:**

The collection emphasizes papers with:
- High citation counts in the prompt engineering community
- Novel technical contributions to the field
- Reproducible results and open-source implementations
- Practical applicability to real-world systems

Sources: [pages/papers.en.mdx:1-end](), [pages/research/rag.en.mdx:1-184](), [pages/research/llm-agents.en.mdx:1-172]()

---

