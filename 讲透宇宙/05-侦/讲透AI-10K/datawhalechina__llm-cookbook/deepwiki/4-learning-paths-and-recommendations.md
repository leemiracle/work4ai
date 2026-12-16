<!-- source: DeepWiki mcp.deepwiki.com · repo datawhalechina/llm-cookbook · page 4 Learning Paths and Recommendations · fetched 2026-11-19 -->

# Learning Paths and Recommendations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides structured guidance on how to navigate the LLM Cookbook learning materials based on your specific goals, experience level, and areas of interest. It outlines recommended learning sequences for different development paths and suggests course combinations that align with common LLM application development roles. For information about setting up your environment to begin working with these materials, see [Setting Up Your Environment](#5).

Sources: [README.md:36-45]()

## Learning Path Overview

The LLM Cookbook organizes courses into two categories: required fundamental courses that establish core concepts for all LLM development paths, and specialized elective courses that allow you to focus on specific application areas. The diagram below illustrates the high-level organization of these learning materials.

```mermaid
graph TD
    Start["Start Here"] --> Required["Required Courses"]
    Required --> Elective["Elective Courses"]
    
    subgraph "Required Core Courses"
        PE["Prompt Engineering\nfor Developers"]
        CS["Building Systems with\nChatGPT API"]
        LC["LangChain for LLM\nApplication Development"]
        LCD["LangChain Chat\nwith Your Data"]
    end
    
    subgraph "Specialized Elective Courses"
        AP["Advanced Prompting\nTechniques"]
        TA["Functions, Tools and\nAgents with LangChain"]
        CR["Advanced Retrieval\nwith Chroma"]
        ED["Evaluating and Debugging\nGenerative AI"]
        GR["Building AI Apps\nwith Gradio"]
        FT["Fine-tuning LLMs"]
        SS["LLMs with\nSemantic Search"]
        RAG["Building & Evaluating\nRAG Applications"]
    end
    
    Start --> PE
    PE --> CS
    CS --> LC
    LC --> LCD
    
    LCD --> Elective
    
    Elective --> AP
    Elective --> TA
    Elective --> CR
    Elective --> ED
    Elective --> GR
    Elective --> FT
    Elective --> SS
    Elective --> RAG
```

Sources: [README.md:46-62]()

## Recommended Learning Sequences

### Foundation Path (For All Beginners)

All learners should start with the required courses in the following sequence:

1. **Prompt Engineering for Developers** [#2.1] - Learn the basics of effective prompt construction and how to use OpenAI's API for common tasks like summarization, inference, and transformation.
2. **Building Systems with ChatGPT API** [#2.2] - Develop complete question-answering systems with moderation, evaluation, and chain-of-thought prompting.
3. **LangChain for LLM Application Development** [#2.3] - Master the LangChain framework for building complex LLM applications with chaining and memory capabilities.
4. **LangChain Chat with Your Data** [#2.4] - Learn how to create applications that can access and utilize personal data through document processing and retrieval.

This foundation path provides essential skills for all LLM development and should be completed before proceeding to any specialized paths.

Sources: [README.md:47-52]()

### Specialized Learning Paths

After completing the foundation path, you can choose one or more specialized paths based on your interests:

```mermaid
flowchart TD
    Foundation["Foundation Path\n(Required Courses)"]
    
    Foundation --> RAGPath["RAG Developer Path"]
    Foundation --> AgentPath["Agent Developer Path"]
    Foundation --> UIPath["UI/UX Developer Path"]
    Foundation --> EvalPath["Evaluation Specialist Path"]
    Foundation --> FineTunePath["Fine-tuning Specialist Path"]
    
    RAGPath --> LCD["LangChain Chat\nwith Your Data"]
    RAGPath --> SS["LLMs with\nSemantic Search"]
    RAGPath --> CR["Advanced Retrieval\nwith Chroma"]
    RAGPath --> RAG["Building & Evaluating\nRAG Applications"]
    
    AgentPath --> TA["Functions, Tools and\nAgents with LangChain"]
    AgentPath --> AP["Advanced Prompting\nTechniques"]
    
    UIPath --> GR["Building AI Apps\nwith Gradio"]
    
    EvalPath --> ED["Evaluating and Debugging\nGenerative AI"]
    EvalPath --> RAG["Building & Evaluating\nRAG Applications"]
    
    FineTunePath --> FT["Fine-tuning LLMs"]
```

Sources: [README.md:54-62]()

#### RAG Developer Path

For developers focused on building applications that effectively retrieve and use information from documents and databases:

1. **LangChain Chat with Your Data** [#2.4]
2. **LLMs with Semantic Search** [#3.4]
3. **Advanced Retrieval with Chroma** [#3.3]
4. **Building & Evaluating RAG Applications** [#3.6]

This path equips you with advanced techniques for document processing, embedding generation, vector databases, and retrieval optimization to build high-quality information retrieval systems for LLMs.

Sources: [README.md:59-60]()

#### Agent Developer Path

For developers interested in building AI agents that can use tools and execute functions:

1. **Functions, Tools and Agents with LangChain** [#3.2]
2. **Advanced Prompting Techniques** [#3.1]

This path teaches you how to develop intelligent agents that can use external tools, maintain conversational context, and make decisions with advanced prompting strategies like Chain-of-Thought.

Sources: [README.md:62-63]()

#### UI/UX Developer Path

For developers focused on building user interfaces for generative AI applications:

1. **Building AI Apps with Gradio** [#3.1]

This path teaches you how to create effective user interfaces for generative AI applications using the Gradio framework.

Sources: [README.md:56]()

#### Evaluation Specialist Path

For developers who need to evaluate, debug, and improve generative AI applications:

1. **Evaluating and Debugging Generative AI** [#3.4]
2. **Building & Evaluating RAG Applications** [#3.6]

This path provides systematic methods and tools for tracking, evaluating, and debugging generative AI models and RAG systems.

Sources: [README.md:57, 61]()

#### Fine-tuning Specialist Path

For developers who want to customize LLMs for specific tasks or domains:

1. **Fine-tuning LLMs** [#3.3]

This path covers techniques for efficiently fine-tuning open-source large language models on custom datasets.

Sources: [README.md:58]()

## Technology Focus Areas and Skill Development

The following diagram maps the core technology areas covered across the LLM Cookbook courses:

```mermaid
graph TD
    subgraph "API Integration"
        API["API Usage"]
        ChatGPT["ChatGPT API"]
        ModelIO["Input/Output Handling"]
        Eval["Evaluation Methods"]
    end
    
    subgraph "Prompt Engineering"
        Basic["Basic Prompt Techniques"]
        Advanced["Advanced Techniques"]
        CoT["Chain-of-Thought"]
        PromptChaining["Prompt Chaining"]
    end
    
    subgraph "LangChain Framework"
        LC["Core Components"]
        Agents["Agents & Tools"]
        DataAccess["Data Access"]
        Memory["Memory Systems"]
    end
    
    subgraph "Retrieval Systems"
        RAG["Retrieval Augmented Generation"]
        VectorDB["Vector Databases"]
        Embeddings["Embedding Generation"]
        Retrieval["Retrieval Techniques"]
        Splitting["Document Splitting"]
    end
    
    subgraph "Development Tools"
        Gradio["Gradio UI"]
        WandB["Weights & Biases"]
        FineTuning["Model Fine-tuning"]
    end
    
    API --> ChatGPT
    API --> ModelIO
    API --> Eval
    
    Basic --> Advanced
    Basic --> CoT
    Basic --> PromptChaining
    
    LC --> Agents
    LC --> DataAccess
    LC --> Memory
    
    DataAccess --> RAG
    RAG --> VectorDB
    RAG --> Embeddings
    RAG --> Retrieval
    RAG --> Splitting
```

Sources: [README.md:5-11]()

## Role-Based Learning Recommendations

Depending on your role or the skills you want to develop, the following table provides recommended course combinations:

| Role/Goal | Primary Courses | Secondary Courses | Key Skills Developed |
|-----------|-----------------|-------------------|----------------------|
| LLM Application Developer | #2.1, #2.2, #2.3 | #3.1, #3.4 | Prompt engineering, API integration, application architecture |
| RAG System Developer | #2.4, #3.3, #3.6 | #3.4, #3.5 | Document processing, vector databases, retrieval optimization |
| AI Agent Builder | #2.3, #3.2, #3.1 | #3.4 | Tool integration, function calling, complex decision making |
| UI/UX for AI Applications | #2.1, #2.2, #3.1 | #3.4 | User interface design, interaction handling, user experience |
| LLM Evaluation Specialist | #2.2, #3.4, #3.6 | #3.3 | Testing methodologies, metrics tracking, systematic evaluation |
| Domain-Specific LLM Developer | #2.1, #2.2, #3.3 | #2.4, #3.6 | Model fine-tuning, domain adaptation, performance optimization |

Sources: [README.md:47-63]()

## Practical Application Pipeline

The following diagram illustrates how the skills learned across different courses come together in a practical end-to-end LLM application pipeline:

```mermaid
flowchart LR
    subgraph "Input Processing"
        UserQueries["User Queries"]
        Documents["Documents"]
        QueryProc["Query Processing"]
        DocProc["Document Processing"]
    end
    
    subgraph "Retrieval System"
        Splitting["Document Splitting"]
        Embedding["Embeddings Generation"]
        VectorDB["Vector Database"]
        Retrieval["Retrieval"]
        Reranking["Reranking"]
    end
    
    subgraph "LLM Integration"
        Prompting["Prompt Engineering"]
        ChainOfThought["Chain of Thought"]
        PromptChaining["Prompt Chaining"]
        Agents["Agents & Tools"]
    end
    
    subgraph "Output Handling"
        Generation["Response Generation"]
        Evaluation["Evaluation"]
        Moderation["Content Moderation"]
        UI["User Interface"]
    end
    
    UserQueries --> QueryProc
    Documents --> DocProc
    
    DocProc --> Splitting
    DocProc --> Embedding
    
    Splitting --> VectorDB
    Embedding --> VectorDB
    
    QueryProc --> Retrieval
    VectorDB --> Retrieval
    
    Retrieval --> Reranking
    
    Reranking --> Prompting
    
    Prompting --> ChainOfThought
    Prompting --> PromptChaining
    Prompting --> Agents
    
    ChainOfThought --> Generation
    PromptChaining --> Generation
    Agents --> Generation
    
    Generation --> Evaluation
    Generation --> Moderation
    Generation --> UI
```

Sources: [README.md:47-63]()

## Prerequisites and Background Knowledge

Before beginning any of the learning paths, ensure you have:

1. Access to at least one LLM API (preferably OpenAI API)
2. Ability to use Python Jupyter Notebook
3. Basic Python programming knowledge

For detailed setup instructions, see [Setting Up Your Environment](#5).

Sources: [README.md:40-45]()

## Additional Resources

Beyond the structured courses, the following additional resources are available:

- Dual-language subtitled videos of the Prompt Engineering course
- Community forums and discussion groups
- Project contribution guidelines if you wish to help expand the course offerings

For information about contributing to the project, see [Contributing to the Project](#6).

Sources: [README.md:66-70](), [README.md:110-120]()

---

