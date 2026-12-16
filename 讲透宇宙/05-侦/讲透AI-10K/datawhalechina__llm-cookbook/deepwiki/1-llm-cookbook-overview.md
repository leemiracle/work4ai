<!-- source: DeepWiki mcp.deepwiki.com · repo datawhalechina/llm-cookbook · page 1 LLM Cookbook Overview · fetched 2026-11-19 -->

# LLM Cookbook Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The LLM Cookbook is a comprehensive handbook for developers focusing on large language models (LLMs). This project addresses the practical needs of developers by providing hands-on instruction for working with LLMs, from basic prompt engineering to advanced retrieval-augmented generation (RAG) development and model fine-tuning. The content is adapted from Andrew Ng's series of LLM courses, modified to better suit developers with translated materials, code examples, and implementation guidance.

For detailed setup instructions, see [Setting Up Your Environment](#5).
For information about contributing to this project, see [Contributing to the Project](#6).

Sources: [README.md:5-11]()

## Project Structure

The LLM Cookbook is organized into two main categories of learning materials:

1. **Required Courses**: Foundational content essential for all LLM developers
2. **Elective Courses**: Specialized topics for deeper exploration in specific areas

This structure allows beginners to systematically build core skills before branching into specialized applications based on their interests and needs.

```mermaid
flowchart TD
    A["LLM Cookbook"] --> B["Required Courses"]
    A --> C["Elective Courses"]
    
    B --> D["Prompt Engineering for Developers"]
    B --> E["Building Systems with ChatGPT API"]
    B --> F["LangChain for LLM Application Development"]
    B --> G["LangChain Chat with Your Data"]
    
    C --> H["Advanced Prompting Techniques"]
    C --> I["Functions, Tools and Agents with LangChain"]
    C --> J["Advanced Retrieval with Chroma"]
    C --> K["Evaluating and Debugging Generative AI"]
    C --> L["Other Specialized Topics"]
```

Sources: [README.md:38-63]()

## Target Audience

The LLM Cookbook is designed for:
- Developers with basic Python programming knowledge
- Individuals looking to enter the field of large language models
- Practitioners seeking practical implementation guidance
- Developers interested in building LLM-powered applications

Prerequisites for using these materials include:
- Access to at least one LLM API (preferably OpenAI)
- Ability to work with Python Jupyter Notebooks

Sources: [README.md:27-42]()

## Learning Paths

The repository is structured to support different learning paths based on developer interests and goals. The recommended approach is to first complete the required courses in sequence, then choose elective courses based on specific interests.

```mermaid
graph TD
    Start["Start Here"] --> PE["Prompt Engineering"]
    PE --> CS["Building Systems with ChatGPT API"]
    CS --> LC["LangChain Application Development"]
    LC --> LCD["LangChain Chat with Your Data"]
    
    LCD --> |"Interested in Advanced Retrieval"| CR["Advanced Retrieval with Chroma"]
    LCD --> |"Interested in Agents"| AG["Functions, Tools and Agents"]
    LCD --> |"Interested in Custom UIs"| GR["Building AI Apps with Gradio"]
    LCD --> |"Interested in Evaluation"| EV["Evaluating & Debugging Generative AI"]
    LCD --> |"Interested in Model Customization"| FT["Fine-tuning LLMs"]
    
    PE --> |"Advanced Techniques"| AP["Advanced Prompting Techniques"]
```

Sources: [README.md:36-63]()

## Course Material Organization

The project content is organized in a structured format to facilitate learning and practical implementation.

### Directory Structure

| Directory | Description | Purpose |
|-----------|-------------|---------|
| `content` | Bilingual reproduced code | Runnable Jupyter notebooks with the highest update frequency |
| `docs` | Text tutorials | Formatted Markdown files for the required courses, optimized for reading |
| `figures` | Image files | Visual resources used throughout the materials |

Sources: [README.md:74-80]()

## Core Components and Relationships

The LLM Cookbook covers several interconnected technologies and methodologies. The following diagram illustrates how these different components relate to each other within the LLM development ecosystem:

```mermaid
flowchart TD
    subgraph "Foundation"
        LLM["Large Language Models"]
        API["API Interfaces"]
        Prompt["Prompt Engineering"]
    end
    
    subgraph "Frameworks"
        LC["LangChain"]
    end
    
    subgraph "Capabilities"
        RAG["Retrieval Augmented Generation"]
        Agents["Agents & Tools"]
        UI["User Interfaces"]
    end
    
    subgraph "Infrastructure"
        Eval["Evaluation & Debugging"]
        Finetune["Model Fine-tuning"]
        VectorDB["Vector Databases"]
    end
    
    LLM --> API
    API --> Prompt
    API --> LC
    
    Prompt --> LC
    Prompt --> RAG
    Prompt --> Agents
    
    LC --> RAG
    LC --> Agents
    LC --> UI
    
    RAG --> VectorDB
    RAG --> Eval
    
    Agents --> Eval
    
    VectorDB --> Finetune
```

Sources: [README.md:45-62]()

## Required Courses in Detail

The required courses form the foundation of the LLM Cookbook, providing essential knowledge for all LLM developers.

### 1. Prompt Engineering for Developers

This introductory course teaches developers how to construct effective prompts and leverage OpenAI's API to implement common functionalities such as summarization, inference, and transformation.

Key topics include:
- Basic prompt design principles
- Techniques for different use cases
- API integration for practical applications

Sources: [README.md:49]()

### 2. Building Systems with ChatGPT API

This course guides developers through building complete question-answering systems using the ChatGPT API, covering:
- Full development workflow with ChatGPT
- Implementation of moderation systems
- Evaluation frameworks
- Chain-of-thought prompting techniques

Sources: [README.md:50]()

### 3. LangChain for LLM Application Development

This course provides an in-depth introduction to the LangChain framework, teaching developers how to:
- Simplify complex LLM application development
- Implement chaining mechanisms
- Utilize memory capabilities
- Leverage integration features for comprehensive applications

Sources: [README.md:51]()

### 4. LangChain Chat with Your Data

This course expands on LangChain, focusing specifically on creating chat applications that can access and utilize personal data through:
- Document processing techniques
- Embedding methodologies
- Retrieval strategies for personalized services

Sources: [README.md:52]()

## Elective Courses Overview

The elective courses build upon the foundation established in the required courses, allowing developers to specialize in areas of interest.

```mermaid
graph TD
    subgraph "Advanced Techniques"
        AP["Advanced Prompting Techniques"]
        FT["Fine-tuning Large Language Models"]
    end
    
    subgraph "Application Development"
        GR["Building AI Apps with Gradio"]
        LC_FTA["Functions, Tools and Agents with LangChain"]
    end
    
    subgraph "Retrieval Systems"
        SS["Large Language Models with Semantic Search"]
        CR["Advanced Retrieval with Chroma"]
        RAG["Building and Evaluating RAG Applications"]
    end
    
    subgraph "Quality Assurance"
        ED["Evaluating and Debugging Generative AI"]
    end
    
    AP --> LC_FTA
    AP --> RAG
    
    SS --> CR
    CR --> RAG
    
    ED --> FT
    ED --> RAG
    
    GR --> LC_FTA
    GR --> RAG
```

Sources: [README.md:54-62]()

## Practical Application Development Flow

The following diagram illustrates the typical flow for developing LLM-powered applications using the techniques taught in the LLM Cookbook:

```mermaid
flowchart LR
    subgraph "Input Processing"
        Query["User Query"]
        Doc["Document Collection"]
        Doc --> DocProcess["Document Processing"]
        DocProcess --> Split["Document Splitting"]
        DocProcess --> Embed["Embedding Generation"]
        
        Split --> VectorStore["Vector Database Storage"]
        Embed --> VectorStore
    end
    
    subgraph "Retrieval"
        Query --> QueryProc["Query Processing"]
        QueryProc --> QueryEmbed["Query Embedding"]
        
        QueryEmbed --> Retrieve["Retrieval Mechanism"]
        VectorStore --> Retrieve
        
        Retrieve --> Context["Context Assembly"]
    end
    
    subgraph "Generation"
        Context --> Prompt["Prompt Construction"]
        Prompt --> LLM["Large Language Model"]
        LLM --> Response["Generated Response"]
    end
    
    subgraph "Post-Processing"
        Response --> Evaluate["Response Evaluation"]
        Response --> Format["Response Formatting"]
        Format --> FinalOutput["Final Output to User"]
    end
```

Sources: [README.md:45-52]()

## Available Resources

The LLM Cookbook provides various resources to support different learning preferences:

- **Online reading**: Available through the project's documentation site
- **PDF download**: Complete guide available for offline reference
- **Video tutorials**: Bilingual subtitled videos for visual learners
- **Code examples**: Practical implementations in Jupyter notebooks

Sources: [README.md:13-21](), [README.md:65-68]()

## Conclusion

The LLM Cookbook serves as a comprehensive guide for developers entering the field of large language models. By providing structured learning paths, practical code examples, and detailed explanations, it enables developers to quickly build proficiency in working with LLMs and developing sophisticated applications.

For more specific learning paths based on your interests or goals, see [Learning Paths and Recommendations](#4).

Sources: [README.md:19-25]()

---

