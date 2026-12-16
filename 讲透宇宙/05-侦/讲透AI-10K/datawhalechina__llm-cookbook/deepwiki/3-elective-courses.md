<!-- source: DeepWiki mcp.deepwiki.com · repo datawhalechina/llm-cookbook · page 3 Elective Courses · fetched 2026-11-19 -->

# Elective Courses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the specialized elective courses in the LLM Cookbook that extend knowledge beyond the foundation established in the required courses. These elective courses focus on specific application areas and advanced techniques for working with Large Language Models. For information about the foundational content, see [Required Courses](#2).

Sources: [README.md:54-63]()

## Overview of Elective Courses

The LLM Cookbook includes eight elective courses, each focusing on a specialized area of LLM application development:

| Course | Focus Area | Description |
|--------|------------|-------------|
| Advanced Prompting Techniques | Prompt Engineering | Chain-of-Thought, self-consistency, emotional prompting, and program-assisted LLM usage |
| Functions, Tools and Agents with LangChain | Agent Development | Building intelligent agents that use tools, execute functions, and maintain conversations |
| Advanced Retrieval with Chroma | RAG Systems | Advanced retrieval techniques using the Chroma vector database, including optimization strategies |
| Evaluating and Debugging Generative AI | Evaluation | Systematically tracking, evaluating, and improving generative AI models using tools like Weights & Biases |
| Building AI Apps with Gradio | UI Development | Creating user interfaces for generative AI applications using Gradio |
| Fine-tuning LLMs | Model Customization | Efficiently fine-tuning open-source LLMs using personal data |
| LLMs with Semantic Search | Search & Retrieval | Advanced retrieval techniques for more accurate and efficient RAG implementations |
| Building & Evaluating RAG Apps | RAG Development | Key technologies and evaluation frameworks for high-quality RAG systems |

Sources: [README.md:54-63]()

## Elective Courses Architecture

### Elective Courses Overview

```mermaid
flowchart TD
    subgraph "Elective Courses"
        direction TB
        subgraph "Prompt Engineering"
            direction LR
            AdvPrompt["Advanced Prompting Techniques"]
        end
        
        subgraph "Agent Development"
            direction LR
            Agents["Functions, Tools & Agents with LangChain"]
        end
        
        subgraph "RAG & Retrieval Systems"
            direction TB
            Chroma["Advanced Retrieval with Chroma"]
            Semantic["LLMs with Semantic Search"]
            RAG["Building & Evaluating RAG Apps"]
        end
        
        subgraph "Tooling & Infrastructure"
            direction TB
            Gradio["Building AI Apps with Gradio"]
            Eval["Evaluating & Debugging Generative AI"]
        end
        
        subgraph "Model Customization"
            direction LR
            Finetune["Fine-tuning LLMs"]
        end
    end
```

Sources: [README.md:54-63]()

### Dependencies and Learning Paths

```mermaid
flowchart TD
    subgraph "Required Courses"
        PE["Prompt Engineering for Developers"]
        CS["Building Systems with ChatGPT API"]
        LC["LangChain for LLM Application Development"]
        LCD["LangChain Chat with Your Data"]
    end
    
    subgraph "Elective Courses"
        AdvPrompt["Advanced Prompting Techniques"]
        Agents["Functions, Tools & Agents"]
        Chroma["Advanced Retrieval with Chroma"]
        Eval["Evaluating & Debugging Generative AI"]
        Gradio["Building AI Apps with Gradio"]
        Finetune["Fine-tuning LLMs"]
        Semantic["LLMs with Semantic Search"]
        RAG["Building & Evaluating RAG Apps"]
    end
    
    PE --> AdvPrompt
    CS --> Gradio
    CS --> Eval
    LC --> Agents
    LCD --> Semantic
    LCD --> Chroma
    LCD --> RAG
    
    Semantic --> RAG
    Chroma --> RAG
    Eval --> Finetune
```

Sources: [README.md:46-63]()

## Course Descriptions

### Advanced Prompting Techniques

This course covers sophisticated prompt engineering strategies that go beyond basic prompting methods taught in the required courses. Topics include:

- Chain-of-Thought (CoT) prompting to guide LLMs through complex reasoning
- Self-consistency techniques for improving response reliability
- Emotional prompting to control tone and style
- Program-assisted LLM usage that combines code and language models

This course builds directly on "Prompt Engineering for Developers" and provides techniques applicable across all LLM applications.

Sources: [README.md:63]()

### Functions, Tools and Agents with LangChain

This course focuses on building autonomous agents using LangChain's architecture. Topics include:

- Creating agents that can use external tools
- Implementing function calling capabilities
- Designing conversational agents that maintain context
- Building multi-step reasoning systems
- Integrating LangChain's agent framework with custom tools

This course extends the foundations established in "LangChain for LLM Application Development."

Sources: [README.md:62]()

### RAG and Retrieval Systems

The LLM Cookbook includes three complementary courses on Retrieval Augmented Generation (RAG) systems:

1. **Advanced Retrieval with Chroma**: Focuses on using the Chroma vector database for efficient retrieval, covering:
   - Optimization strategies for retrieval performance
   - Common pitfalls and how to avoid them
   - Advanced indexing techniques

2. **LLMs with Semantic Search**: Addresses advanced semantic search techniques:
   - Query optimization strategies
   - Embedding model selection and optimization
   - Hybrid retrieval approaches

3. **Building & Evaluating RAG Applications**: Covers end-to-end RAG system development:
   - System architecture design
   - Comprehensive evaluation frameworks
   - Performance optimization techniques

These courses build upon the foundations established in "LangChain Chat with Your Data."

Sources: [README.md:59-61]()

### Tooling and Infrastructure

Two elective courses focus on the tools and infrastructure needed for effective LLM application development:

1. **Building AI Apps with Gradio**: Teaches how to rapidly create user interfaces for generative AI applications:
   - Creating interactive UIs for LLM applications
   - Building demonstration prototypes
   - Implementing feedback mechanisms

2. **Evaluating and Debugging Generative AI**: Covers systematic approaches to evaluating and improving LLM applications:
   - Using Weights & Biases for experiment tracking
   - Implementing evaluation metrics
   - Debugging common LLM issues
   - Continuous improvement methodologies

These courses complement all other courses by providing essential tooling for development and evaluation.

Sources: [README.md:56-57]()

### Fine-tuning LLMs

This course focuses on adapting open-source large language models to specific domains or tasks through fine-tuning:

- Efficient fine-tuning techniques for resource-constrained environments
- Data preparation for fine-tuning
- Integration of the lamini framework
- Evaluation of fine-tuned models

This course is particularly relevant for developers working with domain-specific applications or contexts where general LLMs need adaptation.

Sources: [README.md:58]()

## Technical Integration Points

### RAG System Component Relationships

```mermaid
flowchart TB
    subgraph "RAG Components"
        direction TB
        subgraph "Document Processing"
            DocSplit["Document Splitting"]
            Embedding["Embedding Generation"]
            VectorDB["Vector Database (Chroma)"]
        end
        
        subgraph "Query Processing"
            QProc["Query Processing"]
            QEmbed["Query Embedding"]
            QExpand["Query Expansion"]
        end
        
        subgraph "Retrieval"
            Retriever["Retriever"]
            Reranker["Reranker"]
        end
        
        subgraph "Generation"
            Prompt["Prompt Template"]
            LLM["Large Language Model"]
            Response["Response Generator"]
        end
    end
    
    DocSplit --> Embedding
    Embedding --> VectorDB
    
    QProc --> QEmbed
    QProc --> QExpand
    
    QEmbed --> Retriever
    QExpand --> Retriever
    VectorDB --> Retriever
    
    Retriever --> Reranker
    Reranker --> Prompt
    Prompt --> LLM
    LLM --> Response
```

Sources: [README.md:59-61]()

### Agent System Architecture

```mermaid
flowchart LR
    subgraph "Agent System"
        direction TB
        subgraph "Core Components"
            Memory["Memory"]
            Planner["Planner"]
            Executor["Executor"]
            LLM["Large Language Model"]
        end
        
        subgraph "Tool Integration"
            ToolRegistry["Tool Registry"]
            FuncCalling["Function Calling"]
            APITools["API Tools"]
            LocalTools["Local Tools"]
        end
        
        subgraph "Conversation Management"
            History["Conversation History"]
            Parser["Output Parser"]
            Formatter["Response Formatter"]
        end
    end
    
    Memory --> Planner
    Planner --> LLM
    LLM --> Executor
    
    Executor --> ToolRegistry
    ToolRegistry --> FuncCalling
    ToolRegistry --> APITools
    ToolRegistry --> LocalTools
    
    FuncCalling --> LLM
    APITools --> LLM
    LocalTools --> LLM
    
    LLM --> Parser
    Parser --> Formatter
    Formatter --> History
    History --> Memory
```

Sources: [README.md:62]()

## Integration with Learning Paths

The elective courses in the LLM Cookbook are designed to complement the required courses, allowing learners to specialize in particular aspects of LLM application development. There are several potential learning paths:

1. **RAG Specialist Path**:
   - Start with the required courses
   - Continue with "LLMs with Semantic Search"
   - Progress to "Advanced Retrieval with Chroma"
   - Culminate with "Building & Evaluating RAG Applications"

2. **Agent Developer Path**:
   - Complete the required courses
   - Take "Functions, Tools and Agents with LangChain"
   - Add "Advanced Prompting Techniques" for improved agent capabilities
   - Incorporate "Evaluating and Debugging Generative AI" for agent performance optimization

3. **Application Builder Path**:
   - Master the required courses
   - Learn "Building AI Apps with Gradio" for UI development
   - Study "Evaluating and Debugging Generative AI" for quality assurance
   - Add domain-specific courses based on application needs

4. **Domain Adaptation Path**:
   - Complete required courses
   - Take "Fine-tuning LLMs" to adapt models to specific domains
   - Add "Evaluating and Debugging Generative AI" to assess model performance
   - Incorporate relevant specialized courses based on domain requirements

Sources: [README.md:37-63]()

## Recommended Resources

To effectively engage with the elective courses, we recommend:

1. Prior completion of the [Required Courses](#2), which provide essential foundations
2. Access to necessary APIs (OpenAI API or alternatives)
3. Working environment for Python and Jupyter Notebooks
4. Access to sufficient computational resources for running models (especially for fine-tuning)
5. Domain-specific data for specialized applications

Sources: [README.md:40-42]()

---

