<!-- source: DeepWiki mcp.deepwiki.com · repo wdndev/llm_interview_note · page 10 Additional Resources · fetched 2026-11-19 -->

# Additional Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pdf_note/LangChain.pdf](pdf_note/LangChain.pdf)
- [pdf_note/RLHF.pdf](pdf_note/RLHF.pdf)

</details>



## Purpose and Scope

This page provides a comprehensive list of supplementary materials, references, and learning resources to support your understanding of Large Language Models beyond the core content covered in this repository. These resources are designed to complement the knowledge base and provide additional depth for interview preparation and practical implementation.

For information about LLM evaluation methods, see [LLM Evaluation](#8). For details on specific LLM applications, see [LLM Applications](#7).

Sources: [README.md:11-16]()

## Recommended Learning Resources

The repository creator recommends several complementary projects that can enhance your understanding of Large Language Models through hands-on implementation:

| Repository | Description | Key Features |
|------------|-------------|--------------|
| [llama3-from-scratch-zh](https://github.com/wdndev/llama3-from-scratch-zh) | Implementation of Llama 3 from scratch (in Chinese) | - Loads official Meta weights<br>- Runs on basic hardware (16GB RAM laptop)<br>- Step-by-step implementation |
| [tiny-rag](https://github.com/wdndev/tiny-rag) | Simple RAG system implementation | - Multi-path retrieval<br>- Reranking functionality<br>- Quick introduction to search concepts |
| [AI Interview Note](https://github.com/wdndev/ai_interview_note) | General AI engineering knowledge | - Deep learning<br>- Machine learning<br>- Recommendation systems<br>- Search systems |

The [tiny-llm-zh](https://github.com/wdndev/tiny-llm-zh) project is particularly useful for hands-on practice, allowing you to build a small-parameter Chinese language model that can run on limited resources. A demo is available at [ModelScope Tiny LLM](https://www.modelscope.cn/studios/wdndev/tiny_llm_92m_demo/summary).

Sources: [README.md:8-15]()

## Repository Resource Map

```mermaid
flowchart TD
    subgraph "Core_LLM_Knowledge"
        WikiContent["LLM Interview Note\nCore Content"]
        OnlineReading["Online Reading Platform\nwdndev.github.io/llm_interview_note"]
    end
    
    subgraph "Supplementary_Projects"
        TinyLLM["tiny-llm-zh\nSmall Chinese LLM"]
        Llama3FromScratch["llama3-from-scratch-zh\nImplementation Tutorial"]
        TinyRAG["tiny-rag\nSimple RAG System"]
        AIInterviewNote["AI Interview Note\nGeneral AI Knowledge"]
    end
    
    subgraph "Content_Areas"
        Fundamentals["LLM Fundamentals"]
        Architecture["LLM Architecture"]
        Training["Training Methodologies"]
        Inference["Inference Optimization"]
        RAG["RAG & Agents"]
        Applications["LLM Applications"]
    end
    
    WikiContent --- OnlineReading
    WikiContent --- Content_Areas
    
    Fundamentals --- TinyLLM
    Architecture --- Llama3FromScratch
    RAG --- TinyRAG
    Applications --- AIInterviewNote
    
    TinyLLM --- ModelScope["ModelScope Demo\nTiny LLM (92M)"]
```

Sources: [README.md:8-21]()

## PDF Reference Materials

Throughout the repository, supplementary PDF reference materials are available that provide deeper dives into specific LLM topics. These PDFs complement the Markdown documentation and offer more technical details on implementation approaches.

### Reference Document Categories

```mermaid
graph LR
    subgraph "Reference_Documents"
        Research["Research Papers"]
        Tutorials["Implementation Tutorials"]
        Guides["Technical Guides"]
        Notes["Lecture Notes"]
    end
    
    subgraph "Topic_Areas"
        T1["Transformer Architecture"]
        T2["Attention Mechanisms"]
        T3["MoE Models"]
        T4["Distributed Training"]
        T5["Fine-tuning Techniques"]
        T6["Reinforcement Learning"]
        T7["RAG Implementation"]
    end
    
    Reference_Documents --> Topic_Areas
```

Sources: [README.md:1-165]()

## Online Reading Platform

The repository content is accessible as an online documentation site for convenient reading and reference. This platform provides a structured navigation system to explore the knowledge base.

**Online Reading Link**: [LLM Interview Note](http://wdndev.github.io/llm_interview_note)

### Documentation Structure

```mermaid
flowchart TD
    subgraph "Documentation_Platform"
        DocsifyFramework["Docsify\nWeb Framework"]
        Navigation["Navigation System"]
        Search["Search Functionality"]
        ContentPages["Knowledge Base\nContent Pages"]
    end
    
    subgraph "Knowledge_Categories"
        KC1["LLM Fundamentals"]
        KC2["Model Architecture"]
        KC3["Training Methods"]
        KC4["Inference & Optimization"]
        KC5["Applications & RAG"]
        KC6["Interview Questions"]
    end
    
    DocsifyFramework --> Navigation
    DocsifyFramework --> Search
    Navigation --> ContentPages
    ContentPages --> Knowledge_Categories
```

Sources: [README.md:19-21]()

## Internal Repository Resources

The repository contains a wealth of internal resources organized by topic area. These resources provide detailed explanations, code examples, and theoretical foundations for various aspects of Large Language Models.

### Content Organization

| Section | Resources Available | Related Topics |
|---------|---------------------|----------------|
| LLM Fundamentals | Language models, tokenization, word vectors | NLP basics, deep learning concepts |
| LLM Architecture | Transformer model, attention mechanisms, positional encoding | Model architecture details, specific models (LLaMA, ChatGLM) |
| Training Data & Methods | Data formats, parameter information | Model training fundamentals |
| Distributed Training | Data parallelism, pipeline parallelism, tensor parallelism | DeepSpeed, Megatron, training acceleration |
| Fine-tuning | Supervised fine-tuning, LoRA, adapter tuning | Practical fine-tuning examples |
| Inference | Framework comparisons, optimization techniques, quantization | vLLM, TRT-LLM, inference performance |
| Reinforcement Learning | Policy gradient, PPO, RLHF | DPO, reward modeling |
| RAG & Agents | Retrieval-augmented generation, agent technology | Practical implementation approaches |
| LLM Evaluation | Testing methodologies, hallucination analysis | Model evaluation criteria |
| LLM Applications | Chain-of-thought prompting, LangChain framework | Practical use cases |

Sources: [README.md:33-156]()

## Community Resources

Additional community resources are available to support your learning journey:

1. **WeChat Public Account**: For regular updates on LLM content and interview experiences
   - Referenced in [README.md:28-30]()

2. **ModelScope Platform**: For accessing the demo of the tiny-llm-zh project
   - [ModelScope Tiny LLM Demo](https://www.modelscope.cn/studios/wdndev/tiny_llm_92m_demo/summary)

## Getting Started with Supplementary Resources

To effectively use these additional resources:

1. **For theoretical understanding**: Start with the core content in this repository
2. **For practical implementation**: Explore the recommended GitHub repositories
3. **For specific topics**: Refer to the corresponding PDF references
4. **For broader AI knowledge**: Check the AI Interview Note repository

### Resource-to-Topic Mapping

```mermaid
graph TD
    subgraph "Learning_Path"
        Theory["Theoretical Foundations"]
        Practice["Practical Implementation"]
        SpecificTopics["Specialized Topics"]
        InterviewPrep["Interview Preparation"]
    end
    
    subgraph "Resources"
        R1["LLM Interview Note\nMain Repository"]
        R2["tiny-llm-zh\nPractical LLM Building"]
        R3["llama3-from-scratch-zh\nModel Implementation"]
        R4["tiny-rag\nRAG Implementation"]
        R5["AI Interview Note\nGeneral AI Knowledge"]
        R6["PDF References\nDetailed Documentation"]
    end
    
    Theory --> R1
    Theory --> R6
    
    Practice --> R2
    Practice --> R3
    Practice --> R4
    
    SpecificTopics --> R6
    SpecificTopics --> R1
    
    InterviewPrep --> R1
    InterviewPrep --> R5
```

Sources: [README.md:4-16]()

## Contribution and Updates

The repository welcomes contributions and feedback on the content. If you find inaccuracies or have suggestions for improvements, you can contribute to enhancing the knowledge base.

Sources: [README.md:24-26]()