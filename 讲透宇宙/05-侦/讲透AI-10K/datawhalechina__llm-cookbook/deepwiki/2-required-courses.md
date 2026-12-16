<!-- source: DeepWiki mcp.deepwiki.com · repo datawhalechina/llm-cookbook · page 2 Required Courses · fetched 2026-11-19 -->

# Required Courses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Introduction

The Required Courses form the essential foundation for developers entering the world of Large Language Model (LLM) development. These four core courses provide the fundamental knowledge and skills needed for working with LLMs across all application domains. They are specifically selected and arranged to provide a coherent learning path for developers who wish to build practical applications with LLMs.

These courses are adapted from Andrew Ng's series on LLMs, with content curated, translated, and optimized for practical implementation.

Sources: [README.md:46-53]()

## Overview of Required Courses

The required courses are structured to build upon each other, providing a progression from basic interaction with LLMs to developing sophisticated applications.

```mermaid
flowchart TB
    subgraph "Required Courses"
        direction TB
        A["Prompt Engineering for Developers"]
        B["Building Systems with ChatGPT API"]
        C["LangChain for LLM Application Development"]
        D["LangChain Chat with Your Data"]
        
        A --> B
        B --> C
        C --> D
    end

    A -.-> "Foundation skills for all LLM interactions"
    B -.-> "Complete system development with direct APIs"
    C -.-> "Framework-based application development"
    D -.-> "Personal data integration capabilities"
```

Sources: [README.md:46-53]()

## Required Course Progression and Dependencies

The required courses have been carefully sequenced to ensure that learners build knowledge systematically:

```mermaid
graph TD
    subgraph "Knowledge Dependencies"
        PE["Prompt Engineering"] -->|Enables| CS["ChatGPT Systems"]
        CS -->|Extends to| LC["LangChain Development"]
        LC -->|Specializes into| LCD["LangChain Data Access"]
        
        PE -->|"Provides foundations for"| LC
        
        subgraph "Core Skills Acquired"
            PE_SKILLS["Prompt construction\nAPI interaction\nBasic use cases"]
            CS_SKILLS["System design\nChain of thought\nEvaluation"]
            LC_SKILLS["Memory handling\nChaining\nApplication architecture"]
            LCD_SKILLS["Document processing\nRetrieval\nVector databases"]
        end
        
        PE --- PE_SKILLS
        CS --- CS_SKILLS
        LC --- LC_SKILLS
        LCD --- LCD_SKILLS
    end
```

Sources: [README.md:46-53]()

## Course Details

### 1. Prompt Engineering for Developers

This foundational course introduces developers to effective prompt construction techniques for various use cases using OpenAI's APIs. It's the essential first step into LLM development.

**Key Topics:**
- Basic prompt engineering principles
- Constructing effective prompts for different tasks
- Using OpenAI APIs for common functions
- Implementing summarization, inference, and transformation capabilities

**Learning Outcomes:**
- Ability to interact with LLMs through well-designed prompts
- Understanding how to optimize prompts for different tasks
- Practical experience with implementing LLM-based functions

Sources: [README.md:49]()

### 2. Building Systems with ChatGPT API

This course guides developers through building complete, comprehensive intelligent Q&A systems using the ChatGPT API. It establishes the practical foundation for LLM-based development.

**Key Topics:**
- End-to-end system development with ChatGPT
- Content moderation implementation
- Evaluation methodologies
- Chain of thought prompting techniques

**Learning Outcomes:**
- Building complete question-answering systems
- Understanding the full development workflow with LLMs
- Implementing evaluation and moderation features

Sources: [README.md:50]()

### 3. LangChain for LLM Application Development

This course provides a comprehensive introduction to the LangChain framework and demonstrates how it simplifies the development of complex LLM applications through its powerful features.

**Key Topics:**
- LangChain architecture and capabilities
- Memory handling and state management
- Chaining LLM operations
- Integration capabilities with external systems

**Learning Outcomes:**
- Ability to use LangChain for application development
- Understanding how to chain operations for complex functionality
- Experience with building complete applications with powerful capabilities

Sources: [README.md:51]()

### 4. LangChain Chat with Your Data

This advanced course expands on LangChain capabilities by focusing specifically on creating chat applications that can access and utilize personal data through specialized techniques.

**Key Topics:**
- Document processing methodologies
- Embedding techniques
- Vector database integration
- Retrieval strategies for personal data

**Learning Outcomes:**
- Building chat applications with personalized data access
- Implementing document processing pipelines
- Creating effective retrieval systems for custom data

Sources: [README.md:52]()

## Technical Components Across Required Courses

The following diagram illustrates the key technical components covered across the required courses and how they relate to each other:

```mermaid
flowchart TD
    subgraph "LLM Integration Components"
        API["API Interaction"]
        PROMPT["Prompt Engineering"]
        CHAIN["Chain Construction"]
        MEMORY["Memory Systems"]
        DOC["Document Processing"]
        EMBED["Embedding Generation"]
        VDB["Vector Databases"]
        RETR["Retrieval Techniques"]
        
        API --> PROMPT
        PROMPT --> CHAIN
        CHAIN --> MEMORY
        DOC --> EMBED
        EMBED --> VDB
        VDB --> RETR
        RETR --> PROMPT
    end
    
    subgraph "Course Coverage"
        PE["Prompt Engineering\nCourse"]
        CS["ChatGPT Systems\nCourse"]
        LC["LangChain Development\nCourse"]
        LCD["LangChain Data\nCourse"]
    end
    
    PE -.-> API
    PE -.-> PROMPT
    CS -.-> API
    CS -.-> PROMPT
    CS -.-> CHAIN
    LC -.-> CHAIN
    LC -.-> MEMORY
    LCD -.-> DOC
    LCD -.-> EMBED
    LCD -.-> VDB
    LCD -.-> RETR
```

Sources: [README.md:46-53]()

## Prerequisites for Required Courses

Before beginning the required courses, learners should have:

1. Basic Python programming knowledge
2. Access to at least one LLM API (preferably OpenAI's)
3. Ability to use Python Jupyter Notebooks
4. Basic understanding of API concepts

These prerequisites ensure you can effectively follow along with the course materials and implement the examples provided.

Sources: [README.md:37-42]()

## Learning Path Recommendation

The recommended approach to these required courses is:

1. Start with "Prompt Engineering for Developers" to build fundamental LLM interaction skills
2. Progress to "Building Systems with ChatGPT API" to learn complete system development
3. Continue with "LangChain for LLM Application Development" to explore framework-based development
4. Complete with "LangChain Chat with Your Data" to master personal data integration

This sequential approach ensures each course builds upon knowledge from previous courses, creating a solid foundation before moving to more advanced topics covered in the elective courses (see [Elective Courses](#3)).

Sources: [README.md:46-53]()

## Educational Format and Resources

The required courses are available in multiple formats to accommodate different learning preferences:

- **Interactive Jupyter Notebooks**: Fully operational code examples
- **Online Documentation**: Readable text versions optimized for learning
- **PDF Downloads**: Offline access to course materials
- **Video Resources**: Selected materials have video explanations

Each course includes bilingual resources (Chinese and English) to support learners from different linguistic backgrounds.

Sources: [README.md:73-80]()

---

