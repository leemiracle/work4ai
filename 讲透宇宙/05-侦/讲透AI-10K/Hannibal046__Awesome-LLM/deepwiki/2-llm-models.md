<!-- source: DeepWiki mcp.deepwiki.com · repo Hannibal046/Awesome-LLM · page 2 LLM Models · fetched 2026-11-19 -->

# LLM Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [paper_list/Retrieval_Augmented_Generation.md](paper_list/Retrieval_Augmented_Generation.md)
- [resources/creepy_llm.jpeg](resources/creepy_llm.jpeg)

</details>



This document provides a comprehensive overview of the Large Language Model (LLM) catalog maintained within the Awesome-LLM repository. It covers the organizational structure of available models, their categorization by developing entities, and the evaluation systems used to benchmark their performance.

For detailed information about specific open-source models, see [Open LLMs](#2.1). For evaluation platforms and benchmarks, see [LLM Leaderboards](#2.2).

## Repository Model Organization

The Awesome-LLM repository organizes language models through a hierarchical structure within the main documentation file, providing both trending highlights and comprehensive catalogs.

### Trending Projects Structure

The repository maintains a dynamic section highlighting current developments in the LLM space through the `Trending LLM Projects` section.

```mermaid
graph TB
    subgraph "README.md Structure"
        TrendingSection["Trending LLM Projects<br/>Lines 8-17"]
        OpenLLMSection["Open LLM Section<br/>Lines 189-391"] 
        LeaderboardSection["LLM Leaderboard<br/>Lines 151-186"]
    end
    
    subgraph "Trending Entries"
        TinyZero["TinyZero<br/>github.com/Jiayi-Pan/TinyZero"]
        OpenR1["open-r1<br/>github.com/huggingface/open-r1"]
        DeepSeekR1["DeepSeek-R1<br/>github.com/deepseek-ai/DeepSeek-R1"]
        Qwen25Max["Qwen2.5-Max<br/>qwenlm.github.io/blog/qwen2.5-max/"]
    end
    
    TrendingSection --> TinyZero
    TrendingSection --> OpenR1  
    TrendingSection --> DeepSeekR1
    TrendingSection --> Qwen25Max
    
    style TrendingSection fill:#f9f9f9,stroke:#333,stroke-width:2px
    style OpenLLMSection fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LeaderboardSection fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:8-17](), [README.md:189-391](), [README.md:151-186]()

## Model Categorization Framework

The repository employs a company-based organizational structure using HTML `<details>` elements to create collapsible sections for each developing entity.

### Organizational Hierarchy

```mermaid
graph TD
    subgraph "README.md Open LLM Section"
        OpenLLMHeader["## Open LLM<br/>Line 189"]
    end
    
    subgraph "Company Categories"
        DeepSeekDetails["<details><summary>DeepSeek</summary><br/>Lines 191-203"]
        AlibabaDetails["<details><summary>Alibaba</summary><br/>Lines 204-221"] 
        MetaDetails["<details><summary>Meta</summary><br/>Lines 224-233"]
        MistralDetails["<details><summary>Mistral AI</summary><br/>Lines 236-243"]
        GoogleDetails["<details><summary>Google</summary><br/>Lines 245-252"]
        MicrosoftDetails["<details><summary>Microsoft</summary><br/>Lines 260-266"]
    end
    
    subgraph "Model Entries Pattern"
        ModelFormat["- [Model-Name-ParameterSize](HuggingFace/GitHub-URL)"]
        ExampleEntry["- [DeepSeek-V3](github.com/deepseek-ai/DeepSeek-V3)"]
        CollectionEntry["- [Qwen-1.8B|7B|14B|72B](collections/Qwen/qwen)"]
    end
    
    OpenLLMHeader --> DeepSeekDetails
    OpenLLMHeader --> AlibabaDetails
    OpenLLMHeader --> MetaDetails
    OpenLLMHeader --> MistralDetails
    OpenLLMHeader --> GoogleDetails
    OpenLLMHeader --> MicrosoftDetails
    
    DeepSeekDetails --> ModelFormat
    AlibabaDetails --> CollectionEntry
    MetaDetails --> ExampleEntry
    
    style OpenLLMHeader fill:#e1f5fe,stroke:#333,stroke-width:3px
    style ModelFormat fill:#f3e5f5,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:189-391](), [README.md:191-203](), [README.md:204-221]()

## Model Metadata Structure

Each model entry follows a consistent pattern that includes parameter counts, model variants, and external repository links.

### Entry Format Analysis

| Company | Model Family | Parameter Variants | Repository Type |
|---------|-------------|-------------------|----------------|
| DeepSeek | DeepSeek-V3 | Single model | GitHub |
| Alibaba | Qwen2.5 | 0.5B\|1.5B\|3B\|7B\|14B\|32B\|72B | HuggingFace Collections |
| Meta | Llama 3.2 | 1\|3\|11\|90B | Official Website |
| Microsoft | Phi3 | 3.8\|7\|14B | HuggingFace |

**Sources:** [README.md:200](), [README.md:210](), [README.md:226](), [README.md:264]()

## Evaluation Integration

The repository connects model catalogs with evaluation systems through the leaderboard infrastructure, enabling performance comparison across different models.

### Evaluation Ecosystem

```mermaid
graph LR
    subgraph "Model Sources"
        DeepSeekModels["DeepSeek Models<br/>DeepSeek-V3, DeepSeek-R1"]
        QwenModels["Qwen Models<br/>Qwen2.5 Series"]  
        LlamaModels["Meta Models<br/>Llama 3.x Series"]
        OpenSource["Other Open Models"]
    end
    
    subgraph "Evaluation Platforms"
        ChatbotArena["Chatbot Arena Leaderboard<br/>lmsys/chatbot-arena-leaderboard"]
        LiveBench["LiveBench<br/>livebench.ai"]
        OpenLLMBoard["Open LLM Leaderboard<br/>open-llm-leaderboard/open_llm_leaderboard"]
        AlpacaEval["AlpacaEval<br/>tatsu-lab.github.io/alpaca_eval/"]
    end
    
    subgraph "Specialized Benchmarks"
        BeHonest["BeHonest<br/>Honesty Assessment"]
        MathEval["MathEval<br/>Mathematical Abilities"] 
        SciBench["SciBench<br/>Scientific Problems"]
        LawBench["LawBench<br/>Legal Domain"]
    end
    
    DeepSeekModels --> ChatbotArena
    QwenModels --> LiveBench
    LlamaModels --> OpenLLMBoard
    OpenSource --> AlpacaEval
    
    ChatbotArena --> BeHonest
    LiveBench --> MathEval
    OpenLLMBoard --> SciBench
    AlpacaEval --> LawBench
    
    style ChatbotArena fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LiveBench fill:#f9f9f9,stroke:#333,stroke-width:2px
    style OpenLLMBoard fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:152-155](), [README.md:160-184]()

## Model Development Timeline

The repository tracks both milestone papers and current trending projects, creating a temporal view of LLM development.

### Historical Context Integration

```mermaid
timeline
    title "LLM Evolution Tracking in Repository"
    
    section "Milestone Papers"
        2017-06 : "Attention Is All You Need"
                : "Transformers Foundation"
        2018-06 : "GPT 1.0"
                : "OpenAI"
        2023-02 : "LLaMA"
                : "Meta Foundation Models"
        2024-12 : "DeepSeek-V3"
                : "Open Source GPT-4o Level"
    
    section "Current Trending" 
        2025-01 : "TinyZero"
                : "Clean DeepSeek R1-Zero Reproduction"
        2025-01 : "DeepSeek-R1"
                : "First-generation Reasoning Models"
        2025-01 : "Kimi-K2"
                : "32B Active MoE Model"
```

**Sources:** [README.md:35-105](), [README.md:10-16]()

## Repository Maintenance Structure

The model catalog is maintained through a structured contribution system that ensures consistency in model documentation and organization.

### Content Organization Pattern

The repository uses a standardized format for organizing model information:

- **Company-based sections**: Each major AI company or research institution has a dedicated collapsible section
- **Model parameter notation**: Uses vertical bar (`|`) separation for multiple parameter sizes
- **Link standardization**: Consistent linking to HuggingFace collections, GitHub repositories, or official websites
- **Version tracking**: Models are organized by major version releases and capabilities

**Sources:** [README.md:614-625](), [README.md:189-391]()

---

