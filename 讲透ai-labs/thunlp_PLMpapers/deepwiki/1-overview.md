<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/PLMpapers · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an introduction to the PLMpapers repository, a comprehensive collection of research papers focused on Pre-trained Language Models (PLMs) in the field of Natural Language Processing.

## Repository Purpose and Scope

The PLMpapers repository serves as a centralized resource for researchers and practitioners interested in Pre-trained Language Models. It compiles must-read papers on PLMs, showcases their relationships through visual diagrams, and tracks the evolution of this rapidly developing field. The repository has been maintained since 2018, when PLMs began achieving significant success in NLP tasks.

For specific details about individual PLM models, see [Pre-trained Language Models](#2).
For in-depth coverage of various PLM research directions, see [PLM Research Areas](#3).
For prompt-based tuning techniques, see [Prompt-based Tuning](#3.4).

Sources: [README.md:1-11]()

## Repository Organization

The PLMpapers repository is structured as a curated academic resource, organized into the following major sections:

### Repository Structure Diagram

```mermaid
flowchart TD
    repo["PLMpapers Repository"]
    
    repo --> papers["Research Papers"]
    repo --> resources["Resources & Tutorials"]
    repo --> openPLMs["Open-Source PLMs"]
    
    papers --> modelPapers["PLM Models"]
    papers --> compressionPapers["Model Compression & Acceleration"]
    papers --> analysisPapers["Model Analysis"]
    papers --> finetuningPapers["Finetuning & Adaptation"]
    papers --> promptPapers["Prompt-based Tuning"]
    
    modelPapers --> foundationalModels["Foundational Models (BERT, GPT, etc.)"]
    modelPapers --> multimodalModels["Multimodal PLMs (VisualBERT, etc.)"]
    modelPapers --> multilingualModels["Multilingual PLMs (XLM, etc.)"]
    
    resources --> surveys["Survey Papers"]
    resources --> tools["Tools & Libraries (Transformers)"]
```

Sources: [README.md:25-163]()

## PLM Research Areas

The repository categorizes research papers into several key areas that reflect the main directions in PLM development:

### PLM Research Domains

```mermaid
graph TD
    PLM["Pre-trained Language Models Research"]
    PLM --> Models["PLM Model Architectures"]
    PLM --> Compression["Model Compression & Acceleration"]
    PLM --> Analysis["Model Analysis"]
    PLM --> Finetuning["Finetuning & Adaptation"]
    PLM --> Prompt["Prompt-based Tuning"]

    Models --> FoundationalModels["Foundational Models"]
    Models --> CrossLingual["Cross-lingual Models"]
    Models --> Multimodal["Multimodal Models"]
    
    FoundationalModels --> ELMo["ELMo"]
    FoundationalModels --> ULMFiT["ULMFiT"]
    FoundationalModels --> BERT["BERT"]
    FoundationalModels --> GPT["GPT Family"]
    
    Compression --> KD["Knowledge Distillation"]
    Compression --> WeightReduce["Parameter Reduction"]
    Compression --> StructCompress["Structural Compression"]
    
    Analysis --> AttnAnalysis["Attention Analysis"]
    Analysis --> LingAnalysis["Linguistic Knowledge"]
    Analysis --> RepAnalysis["Representation Analysis"]
    
    Finetuning --> Domain["Domain Adaptation"]
    Finetuning --> Task["Task Adaptation"]
    
    Prompt --> ManualPrompt["Manual Prompting"]
    Prompt --> AutoPrompt["Automatic Prompting"]
    Prompt --> SoftPrompt["Soft Prompting"]
```

Sources: [README.md:25-78](), [README.md:79-102](), [README.md:104-148](), [README.md:150-158](), [README.md:160-162]()

## Evolution of PLMs

The following diagram illustrates the chronological development of key PLMs from 2018 to 2021:

### PLM Evolution Timeline

```mermaid
flowchart LR
    ELMo["ELMo (2018)"] --> BERT["BERT (2018)"]
    ULMFiT["ULMFiT (2018)"] --> BERT
    GPT["GPT (2018)"] --> GPT2["GPT-2 (2019)"]
    
    BERT --> RoBERTa["RoBERTa (2019)"]
    BERT --> ELECTRA["ELECTRA (2020)"]
    BERT --> ALBERT["ALBERT (2020)"]
    BERT --> SpanBERT["SpanBERT (2019)"]
    
    BERT --> XLM["XLM (2019)"]
    XLM --> CPM1["CPM-1 (2020)"]
    CPM1 --> CPM2["CPM-2 (2021)"]
    
    BERT --> BART["BART (2019)"]
    BERT --> T5["T5 (2019)"]
```

Sources: [README.md:25-61]()

## PLM Architectural Categories

PLMs can be categorized based on their architecture and pre-training objectives:

### PLM Architecture Types

```mermaid
flowchart TD
    PLM["Pre-trained Language Models"]
    
    PLM --> AR["Autoregressive Models"]
    PLM --> MLM["Masked Language Models"]
    PLM --> Seq2Seq["Sequence-to-Sequence Models"]
    
    AR --> GPT["GPT Family (OpenAI)"]
    AR --> XLNet["XLNet"]
    
    MLM --> BERT["BERT Family (Google)"]
    MLM --> RoBERTa["RoBERTa (Facebook)"]
    MLM --> ALBERT["ALBERT (Google)"]
    MLM --> ELECTRA["ELECTRA"]
    
    Seq2Seq --> T5["T5 (Google)"]
    Seq2Seq --> BART["BART (Facebook)"]
    Seq2Seq --> MASS["MASS (Microsoft)"]
    
    BERT --> Multimodal["Multimodal Extensions"]
    BERT --> Multilingual["Multilingual Extensions"]
    BERT --> KnowledgeEnhanced["Knowledge-Enhanced Extensions"]
    
    Multimodal --> VisualBERT["VisualBERT"]
    Multimodal --> ViLBERT["ViLBERT"]
    Multimodal --> LXMERT["LXMERT"]
    
    Multilingual --> mBERT["Multilingual BERT"]
    Multilingual --> XLM["XLM"]
    
    KnowledgeEnhanced --> ERNIE_THU["ERNIE (Tsinghua)"]
    KnowledgeEnhanced --> KBERT["K-BERT"]
```

Sources: [README.md:25-61]()

## Open PLMs Released by THUNLP

The repository maintainers (THUNLP) have developed and released several open-source PLMs:

| Model Name | Description | Release Year | Resources |
|------------|-------------|--------------|-----------|
| CPM-2 | Cost-Effective Pre-trained Language Models | 2021 | Model & Code available |
| CPM-1 | Chinese Pre-trained Language Model | 2020 | Model, Code & Paper available |
| OpenCLap | Open-source Chinese Language Pre-Trained Model Zoo | 2019 | GitHub repository |

For more detailed information about these models and other open PLMs, see [Open PLMs](#2.1).

Sources: [README.md:13-19]()

## Repository Contributors and License

The PLMpapers repository is maintained by researchers from THUNLP (Tsinghua University Natural Language Processing Group), primarily contributed to by Xiaozhi Wang and Zhengyan Zhang. The repository and its contents are available under the MIT License, which permits free use, modification, and distribution with proper attribution.

Sources: [README.md:3](), [LICENSE:1-21]()

---

