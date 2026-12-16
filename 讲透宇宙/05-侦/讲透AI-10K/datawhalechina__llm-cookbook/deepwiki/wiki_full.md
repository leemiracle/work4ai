# Page: LLM Cookbook Overview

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

# Page: Required Courses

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

# Page: Prompt Engineering for Developers

# Prompt Engineering for Developers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/Chatbot-pizza-cn.png](figures/Chatbot-pizza-cn.png)
- [figures/docs/C0/Anaconda-file-list.png](figures/docs/C0/Anaconda-file-list.png)
- [figures/docs/C0/openai-choose.png](figures/docs/C0/openai-choose.png)
- [figures/docs/C0/openai-get-key.png](figures/docs/C0/openai-get-key.png)
- [figures/docs/C0/readme.md](figures/docs/C0/readme.md)
- [figures/docs/C1/Chatbot-pizza-cn.png](figures/docs/C1/Chatbot-pizza-cn.png)
- [figures/docs/C1/readme.md](figures/docs/C1/readme.md)
- [figures/docs/C2/readme.md](figures/docs/C2/readme.md)
- [figures/docs/C3/readme.md](figures/docs/C3/readme.md)
- [figures/docs/C4/readme.md](figures/docs/C4/readme.md)

</details>



Prompt engineering is a critical skill for effectively working with Large Language Models (LLMs) like GPT-4. This page provides a comprehensive guide to prompt engineering techniques, principles, and best practices specifically tailored for developers who want to build applications powered by LLMs.

## Purpose and Scope

This document covers:
- Fundamental principles of prompt engineering
- Techniques for crafting effective prompts for different use cases
- Strategies to improve prompt reliability and performance
- Methods to guide LLM behavior through careful prompt design

For building complete systems using prompts, see [Building Systems with ChatGPT API](#2.2). For implementing LLM applications with frameworks, see [LangChain for LLM Application Development](#2.3).

## What is Prompt Engineering?

Prompt engineering is the process of designing, refining, and optimizing inputs to language models to achieve desired outputs. Unlike traditional programming where you write explicit instructions, prompt engineering involves communicating with AI systems through natural language to achieve predictable, useful results.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Prompts["User Prompts"]
        Instructions["Instructions"]
        Examples["Examples"]
        Context["Context Information"]
    end

    subgraph "LLM Processing"
        LLM["Language Model"]
    end

    subgraph "Output Space"
        GeneratedText["Generated Text"]
        Decisions["Decisions"]
        Structures["Structured Data"]
        Code["Code"]
    end

    Prompts --> LLM
    Instructions --> LLM
    Examples --> LLM
    Context --> LLM
    
    LLM --> GeneratedText
    LLM --> Decisions
    LLM --> Structures
    LLM --> Code
```

Sources: figures/Chatbot-pizza-cn.png

## Principles of Effective Prompt Engineering

### Clear Instructions

Provide explicit, unambiguous instructions. LLMs perform best when given clear directives about the task, output format, and constraints.

### Context Provision

Supply relevant context that helps the model understand the background information necessary to generate an accurate response.

### Examples (Few-shot Learning)

Include examples of desired inputs and outputs to guide the model toward the expected pattern.

### Specificity

Be specific about what you want. Vague prompts lead to variable responses.

### Iterative Refinement

Treat prompt creation as an iterative process - test, evaluate, and refine prompts to improve results.

```mermaid
flowchart LR
    subgraph "Prompt Engineering Cycle"
        direction LR
        Design["Design Prompt"] --> Test["Test with LLM"]
        Test --> Evaluate["Evaluate Output"]
        Evaluate --> Refine["Refine Prompt"]
        Refine --> Design
    end
```

## Basic Prompt Techniques

### Zero-shot Prompting

Direct instruction without examples:

| Technique | Example |
|-----------|---------|
| Zero-shot | "Explain quantum computing in simple terms." |

### One-shot Prompting

Providing a single example before asking for similar output:

| Technique | Example |
|-----------|---------|
| One-shot | "Q: What is machine learning? A: Machine learning is a subset of AI that enables systems to learn from data. Q: What is prompt engineering?" |

### Few-shot Prompting

Providing multiple examples to establish a pattern:

| Technique | Example |
|-----------|---------|
| Few-shot | "Translate English to French: English: The sky is blue. French: Le ciel est bleu. English: I love programming. French: J'aime programmer. English: How are you today?" |

```mermaid
flowchart TD
    subgraph "Prompt Techniques"
        ZeroShot["Zero-shot Prompting"]
        OneShot["One-shot Prompting"]
        FewShot["Few-shot Prompting"]
        SpecificInstructions["Specific Instructions"]
        FormatDirectives["Format Directives"]
    end

    subgraph "Advanced Techniques"
        CoT["Chain-of-Thought"]
        SelfConsistency["Self-Consistency"]
        TreeOfThoughts["Tree of Thoughts"]
        ReActPrompting["ReAct Prompting"]
    end

    ZeroShot --> CoT
    OneShot --> CoT
    FewShot --> CoT
    
    CoT --> SelfConsistency
    CoT --> TreeOfThoughts
    CoT --> ReActPrompting
```

Sources: figures/Chatbot-pizza-cn.png

## Designing Effective Prompts

### Components of a Well-Structured Prompt

```mermaid
flowchart TD
    subgraph "Prompt Structure"
        Instruction["Instruction/Task\n(What to do)"]
        Context["Context\n(Background information)"]
        Input["Input/Question\n(Specific query)"]
        OutputFormat["Output Format\n(How to structure the response)"]
        Examples["Examples\n(Demonstration of expected pattern)"]
        Constraints["Constraints\n(Limitations/Guidelines)"]
    end

    Instruction --> WellStructuredPrompt["Well-Structured Prompt"]
    Context --> WellStructuredPrompt
    Input --> WellStructuredPrompt
    OutputFormat --> WellStructuredPrompt
    Examples --> WellStructuredPrompt
    Constraints --> WellStructuredPrompt
```

### Role Prompting

Assigning a specific role to the LLM can help elicit responses with particular characteristics or expertise:

| Role | Purpose | Example |
|------|---------|---------|
| Expert | Get specialized knowledge | "As a cybersecurity expert, explain how zero-trust architecture works." |
| Educator | Simplify complex topics | "As a teacher explaining to a 10-year-old, describe how the internet works." |
| Devil's Advocate | Get counterarguments | "As someone who disagrees with climate change policies, what arguments would you present?" |
| Process Guide | Walk through procedures | "As a software debugging guide, walk me through how to find a memory leak in my application." |

## Chain-of-Thought Prompting

Chain-of-Thought (CoT) prompting is a technique that encourages the model to show its reasoning process step-by-step before arriving at a final answer. This is particularly effective for complex tasks requiring multi-step reasoning.

```mermaid
flowchart LR
    subgraph "Chain-of-Thought Process"
        direction LR
        Question["Question"] --> Reasoning["Step-by-Step Reasoning"]
        Reasoning --> Solution["Final Solution"]
    end
```

### Example of CoT Prompting

| Component | Content |
|-----------|---------|
| Problem | "If John has 5 apples and gives 2 to Mary, then buys 3 more but uses 4 to make a pie, how many apples does John have left?" |
| CoT Prompt | "Let's solve this step-by-step: 1) John starts with 5 apples. 2) John gives 2 apples to Mary, so he has 5-2=3 apples. 3) John buys 3 more apples, so he has 3+3=6 apples. 4) John uses 4 apples to make a pie, so he has 6-4=2 apples left." |
| Result | "John has 2 apples left." |

## Setting Up Your Environment

To get started with prompt engineering, you'll need access to LLM APIs like OpenAI's GPT models.

### OpenAI API Setup

1. Sign up for an OpenAI account
2. Navigate to the API section
3. Generate an API key
4. Store the key securely in your development environment

```mermaid
flowchart TD
    subgraph "OpenAI API Setup"
        Signup["Create OpenAI Account"]
        Navigate["Navigate to API Section"]
        Generate["Generate API Key"]
        Store["Store Key Securely"]
        Use["Use Key in Applications"]
    end
    
    Signup --> Navigate
    Navigate --> Generate
    Generate --> Store
    Store --> Use
```

Sources: figures/docs/C0/openai-get-key.png, figures/docs/C0/openai-choose.png

## Advanced Prompt Engineering Techniques

### System and User Messages in ChatGPT

When working with chat-based models like ChatGPT, understanding the different message types is crucial:

| Message Type | Purpose | Example |
|--------------|---------|---------|
| System | Set the behavior, persona, or context | "You are a helpful assistant specializing in Python programming." |
| User | Provide the actual query or instruction | "Write a function to find prime numbers up to n." |
| Assistant | Model's response (can be included as examples) | "Here's a Python function to find prime numbers:" |

### Output Format Control

Specify the exact format you want the output in:

| Format Type | Example Prompt |
|-------------|----------------|
| JSON | "Return your answer as a valid JSON object with fields 'title', 'description', and 'priority'." |
| Markdown | "Format your response in Markdown with appropriate headings, lists, and code blocks." |
| CSV | "Return the data as comma-separated values with the first row being the headers." |
| Custom Structure | "Respond with exactly three paragraphs: first defining the problem, second analyzing it, and third providing a solution." |

### Handling Hallucinations

LLMs can sometimes generate incorrect information confidently. Strategies to mitigate this include:

1. Explicitly instruct the model to say "I don't know" when uncertain
2. Ask the model to cite sources for factual claims
3. Use prompts that encourage the model to "think step by step" before answering
4. Verify critical information from authoritative sources

## Practical Applications

### Chatbot Development

```mermaid
flowchart TD
    subgraph "Chatbot Development"
        UserInput["User Input"] --> InputProcessing["Input Processing"]
        InputProcessing --> PromptConstruction["Prompt Construction"]
        PromptConstruction --> LLMQuery["LLM Query"]
        LLMQuery --> ResponseGeneration["Response Generation"]
        ResponseGeneration --> OutputFormatting["Output Formatting"]
        OutputFormatting --> UserResponse["User Response"]
    end
```

Sources: figures/Chatbot-pizza-cn.png

### Code Generation

When using LLMs for code generation, include:

1. Clear specification of the programming language
2. Description of the functionality needed
3. Input/output examples
4. Any constraints or edge cases to handle
5. Preferred coding style or conventions

### Text Summarization

For effective summarization prompts:

1. Specify the desired length of the summary
2. Indicate the target audience and technical level
3. Highlight which aspects of the content to focus on
4. Request formatting that improves readability

## Best Practices

### Security Considerations

- Never include sensitive information in prompts
- Be aware that prompts may be used to train future models
- Validate and sanitize any model outputs before using them in your applications
- Consider implementing guardrails for production applications

### Prompt Version Control

Track changes to your prompts just like you would with code:

| Aspect | Implementation |
|--------|----------------|
| Storage | Store prompts in version-controlled repositories |
| Documentation | Document the purpose and expected behavior of each prompt |
| Testing | Create test cases to verify prompt effectiveness |
| Versioning | Tag or version prompts with semantic versioning |

### Evaluation Frameworks

```mermaid
flowchart LR
    subgraph "Prompt Evaluation Framework"
        direction LR
        PromptTest["Test Prompt"] --> EvaluateMetrics["Evaluate Metrics"]
        EvaluateMetrics --> CompareBaseline["Compare to Baseline"]
        CompareBaseline --> IdentifyImprovements["Identify Improvements"]
        IdentifyImprovements --> RefinePrompt["Refine Prompt"]
        RefinePrompt --> PromptTest
    end
```

## Common Challenges and Solutions

| Challenge | Solution |
|-----------|----------|
| Inconsistent outputs | Increase specificity, add more examples, use structured output formats |
| Token limitations | Summarize inputs, focus on essential information, use pagination techniques |
| Model hallucinations | Request citations, use fact-checking prompts, verify critical information |
| Complex reasoning tasks | Implement Chain-of-Thought prompting, break tasks into subtasks |
| Context switching | Provide clear transitions, maintain state in multi-turn conversations |

## Conclusion

Prompt engineering is both an art and a science that will continue to evolve alongside LLM technology. By mastering these techniques, developers can unlock the full potential of LLMs in their applications.

Experiment with different approaches, keep up with emerging best practices, and develop your own library of effective prompts for common tasks. Remember that prompt engineering is an iterative process that improves with experience and systematic evaluation.

For more advanced prompting techniques, see [Advanced Prompting Techniques](#3.1). To learn about integrating LLMs into larger systems, explore [Building Systems with ChatGPT API](#2.2).

Sources: figures/Chatbot-pizza-cn.png, figures/docs/C0/openai-get-key.png, figures/docs/C0/openai-choose.png

---

# Page: Building Systems with ChatGPT API

# Building Systems with ChatGPT API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/docs/C2/ch6-products.png](figures/docs/C2/ch6-products.png)
- [figures/docs/C2/ch8-example.png](figures/docs/C2/ch8-example.png)
- [figures/docs/C2/chat-format.png](figures/docs/C2/chat-format.png)
- [figures/docs/C2/tokens.png](figures/docs/C2/tokens.png)

</details>



## Purpose and Scope

This document explains how to develop complete question-answering systems using the ChatGPT API. We cover fundamental implementation patterns including API integration, prompt construction, token management, content moderation, response evaluation, and chain of thought prompting. This material focuses on directly using OpenAI's API services to build systems, rather than using higher-level frameworks.

For more information about prompt engineering fundamentals, see [Prompt Engineering for Developers](#2.1). For framework-based development approaches using LangChain, see [LangChain for LLM Application Development](#2.3).

## Understanding the ChatGPT API

The ChatGPT API provides programmatic access to OpenAI's language models through a request-response pattern. Developers send carefully structured prompts and receive text completions in return.

**Basic API Interaction Flow**

```mermaid
sequenceDiagram
    participant "Client" as client
    participant "ChatGPT_API" as api
    
    client->>api: Send Request (Prompt, Parameters)
    Note right of client: System message<br/>User messages<br/>Model parameters
    api->>api: Process Request
    api-->>client: Return Response
    Note left of api: Generated text<br/>Usage statistics<br/>Metadata
```

Sources: figures/docs/C2/tokens.png

### Key API Concepts

| Concept | Description |
|---------|-------------|
| **Tokens** | The basic units the model processes, representing pieces of words |
| **Model Parameters** | Settings like temperature and max_tokens that control response generation |
| **System Message** | Instructions that set the behavior of the assistant |
| **User Message** | The actual query or prompt from the user |
| **Assistant Message** | The model's response |
| **Conversation History** | Previous messages that provide context for the current exchange |

## System Architecture

A complete ChatGPT API system typically includes several core components that work together to process user inputs and generate appropriate responses.

**ChatGPT System Architecture**

```mermaid
graph TD
    User["User"] --> Frontend["Frontend Interface"]
    Frontend --> APIHandler["API Request Handler"]
    APIHandler --> PromptManager["Prompt Manager"]
    PromptManager --> ChatCompletion["Chat Completion Client"]
    ChatCompletion --> OpenAI["OpenAI API"]
    APIHandler --> ModerationService["Moderation Service"]
    ModerationService --> OpenAIMod["OpenAI Moderation API"]
    ChatCompletion --> ResponseProcessor["Response Processor"]
    ResponseProcessor --> EvalFramework["Evaluation Framework"]
    ResponseProcessor --> Frontend
```

Sources: figures/docs/C2/ch8-example.png

### Token Management

Understanding and managing tokens is essential for effective API usage, as models have token limits and pricing is based on token usage.

**Token Processing Pipeline**

```mermaid
graph LR
    Input["Input Text"] --> Tokenizer["Tokenizer"]
    Tokenizer --> TokenIDs["Token IDs"]
    TokenIDs --> ModelProcessing["Model Processing"]
    ModelProcessing --> OutputTokens["Output Token IDs"]
    OutputTokens --> Detokenizer["Detokenizer"]
    Detokenizer --> OutputText["Output Text"]
```

Sources: figures/docs/C2/tokens.png

## Input Handling and Prompt Construction

Effective input handling requires validating user input, constructing well-formed prompts, and properly formatting system and user messages.

**Input Processing Flow**

```mermaid
graph TD
    RawInput["Raw User Input"] --> InputValidation["Input Validation"]
    InputValidation --> PromptConstruction["Prompt Construction"]
    PromptConstruction --> SystemMessage["System Message Definition"]
    PromptConstruction --> UserMessage["User Message Formatting"]
    PromptConstruction --> Parameters["Parameter Selection"]
    SystemMessage --> APIRequest["API Request"]
    UserMessage --> APIRequest
    Parameters --> APIRequest
```

Sources: figures/docs/C2/tokens.png

### Best Practices for Prompt Construction

1. **Clear Instructions**: Provide explicit, unambiguous instructions in the system message
2. **Context Inclusion**: Include relevant context to help the model generate accurate responses
3. **Role Definition**: Define the assistant's role and expected behavior
4. **Format Specification**: Specify the desired output format when needed
5. **Example Inclusion**: Provide examples of desired outputs when appropriate

## Content Moderation

Content moderation ensures that both user inputs and model outputs adhere to appropriate guidelines and policies. The OpenAI API provides a dedicated moderation endpoint for this purpose.

**Moderation Workflow**

```mermaid
graph TD
    UserInput["User Input"] --> PreMod["Pre-moderation Check"]
    PreMod -- "Flagged" --> Rejection["Rejection Handler"]
    PreMod -- "Passed" --> APIReq["API Request"]
    APIReq --> APIResp["API Response"]
    APIResp --> PostMod["Post-moderation Check"]
    PostMod -- "Flagged" --> ContentFilter["Content Filter"]
    PostMod -- "Passed" --> Delivery["Response Delivery"]
    ContentFilter --> Delivery
```

Sources: figures/docs/C2/ch8-example.png

### Implementation Strategy

A comprehensive moderation approach includes:

1. **Pre-moderation**: Check user inputs before sending to the API
2. **Post-moderation**: Verify model outputs before presenting to users
3. **Policy Communication**: Clearly explain moderation policies to users
4. **Appropriate Handling**: Provide helpful error messages when content is flagged
5. **Feedback Loops**: Allow users to report problematic responses

## Chain of Thought Prompting

Chain of Thought (CoT) prompting is a technique that encourages the model to break down complex reasoning tasks into intermediate steps, leading to more accurate and reliable responses.

**Chain of Thought Process**

```mermaid
graph LR
    ComplexQuestion["Complex Question"] --> CoTPrompt["CoT Prompt"]
    CoTPrompt --> StepByStepReasoning["Step-by-Step Reasoning"]
    StepByStepReasoning --> FinalAnswer["Final Answer"]
```

Sources: figures/docs/C2/ch8-example.png

### Effective CoT Patterns

A typical Chain of Thought prompt follows this pattern:

```
Let's solve this problem step by step:
1. First, I'll identify the key information...
2. Next, I'll analyze the relationships...
3. Then, I'll apply the relevant rules...
4. Finally, I'll synthesize the results to get the answer...
```

This approach works especially well for:
- Mathematical problems
- Logical reasoning
- Complex decision making
- Multi-step analysis

## Response Evaluation

Evaluating model outputs helps ensure quality and identify areas for improvement in your system.

**Evaluation Framework**

```mermaid
graph TD
    SystemOutput["System Output"] --> EvalFramework["Evaluation Framework"]
    EvalFramework --> AccuracyAssess["Accuracy Assessment"]
    EvalFramework --> RelevanceScore["Relevance Scoring"]
    EvalFramework --> SafetyCheck["Safety Check"]
    EvalFramework --> CoherenceAnalysis["Coherence Analysis"]
    AccuracyAssess --> AggregatedScores["Aggregated Scores"]
    RelevanceScore --> AggregatedScores
    SafetyCheck --> AggregatedScores
    CoherenceAnalysis --> AggregatedScores
    AggregatedScores --> ImprovementActions["Improvement Actions"]
```

Sources: figures/docs/C2/ch8-example.png

### Evaluation Methods

| Method | Description |
|--------|-------------|
| **Manual Review** | Human evaluators assess response quality |
| **Automated Metrics** | Programmatic evaluation using predefined metrics |
| **Model-based Evaluation** | Using another model to evaluate responses |
| **User Feedback** | Collecting and analyzing user ratings or comments |
| **A/B Testing** | Comparing different system configurations |

## Building Complete Question-Answering Systems

A complete question-answering system integrates all the components discussed above to handle user queries effectively.

**End-to-End System Flow**

```mermaid
sequenceDiagram
    participant "User" as user
    participant "Frontend" as frontend
    participant "Backend" as backend
    participant "Moderation" as moderation
    participant "ChatGPT" as chatgpt
    participant "Evaluation" as evaluation
    
    user->>frontend: Submit Question
    frontend->>backend: Forward Request
    backend->>moderation: Check Content
    moderation-->>backend: Content Status
    
    alt Content Flagged
        backend-->>frontend: Rejection Message
        frontend-->>user: Display Warning
    else Content Approved
        backend->>chatgpt: Send API Request
        chatgpt-->>backend: Return Response
        backend->>evaluation: Assess Quality
        evaluation-->>backend: Quality Score
        
        alt Quality Insufficient
            backend->>chatgpt: Refine Request
            chatgpt-->>backend: Improved Response
        end
        
        backend-->>frontend: Send Final Response
        frontend-->>user: Display Answer
    end
```

Sources: figures/docs/C2/ch8-example.png, figures/docs/C2/tokens.png

## Implementation Patterns

Different use cases require different implementation patterns. Here are common patterns for ChatGPT API integration:

**Common Implementation Patterns**

```mermaid
graph TD
    ChatGPTAPI["ChatGPT API"] --> SimpleQA["Simple Q&A System"]
    ChatGPTAPI --> ConvInterface["Conversational Interface"]
    ChatGPTAPI --> DocAnalysis["Document Analysis System"]
    ChatGPTAPI --> CodeGen["Code Generation Tool"]
    ChatGPTAPI --> ContentCreation["Content Creation Assistant"]
```

Sources: figures/docs/C2/ch8-example.png

### Pattern Details

| Pattern | Description | Key Components |
|---------|-------------|----------------|
| **Simple Q&A** | Direct query-response pattern | Basic prompt templating, minimal context management |
| **Conversational** | Maintaining conversation history | Message history management, context window handling |
| **Document Analysis** | Processing document content | Document parsing, chunking, summarization prompts |
| **Code Generation** | Creating code from specifications | Specialized prompts, syntax validation, execution testing |
| **Content Creation** | Generating creative content | Creative prompting, iterative refinement, style guidance |

## Best Practices for Production Systems

### Error Handling

Implement robust error handling for:
- API rate limits
- Timeout errors
- Invalid requests
- Service interruptions

### Caching and Performance Optimization

- Cache common responses to reduce API calls
- Implement request batching when appropriate
- Use streaming responses for better user experience
- Optimize token usage to reduce costs

### Monitoring and Logging

- Track API usage metrics
- Monitor response quality
- Log errors and edge cases
- Analyze user interactions for improvement opportunities

### Security Considerations

- Sanitize user inputs
- Protect API credentials
- Implement proper authorization
- Address prompt injection vulnerabilities

## Integration with Other Systems

ChatGPT API systems often integrate with other components to form complete solutions.

**Integration Possibilities**

```mermaid
graph TD
    ChatGPTSystem["ChatGPT API System"] --> WebApps["Web Applications"]
    ChatGPTSystem --> MobileApps["Mobile Apps"]
    ChatGPTSystem --> VoiceAssistants["Voice Assistants"]
    ChatGPTSystem --> SupportSystems["Customer Support Systems"]
    ChatGPTSystem --> EduPlatforms["Educational Platforms"]
    ChatGPTSystem --> DataTools["Data Analysis Tools"]
```

Sources: figures/docs/C2/ch8-example.png

### Common Integration Patterns

1. **REST API Wrappers**: Create custom endpoints that process and forward requests to the ChatGPT API
2. **Webhooks**: Trigger ChatGPT API calls based on events in other systems
3. **Message Queues**: Handle asynchronous processing of ChatGPT API requests
4. **Service Orchestration**: Coordinate multiple API calls as part of a larger workflow
5. **Database Integration**: Store and retrieve conversation history and generated content

By following these guidelines and implementation patterns, you can build robust, effective systems that leverage the power of the ChatGPT API to solve a wide range of natural language processing challenges.

---

# Page: LangChain for LLM Application Development

# LangChain for LLM Application Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/chat_bot.png](figures/chat_bot.png)

</details>



## Purpose and Scope

This document provides an overview of LangChain, a framework designed to simplify the development of applications powered by Large Language Models (LLMs). We'll cover the core concepts, components, and patterns for creating scalable LLM applications using the LangChain framework. The material focuses on fundamental LangChain concepts that serve as building blocks for more advanced applications.

For more specific information about using LangChain with your own data, see [LangChain Chat with Your Data](#2.4).
For advanced agent techniques using LangChain, see [Functions, Tools and Agents with LangChain](#3.2).

## Introduction to LangChain

LangChain is an open-source framework that makes it easier to build applications powered by LLMs. It provides a standardized interface for chains, a collection of LLM prompts that are executed in sequence, along with additional components that support memory, tools, and agents.

The framework addresses key challenges in LLM application development:

- **Chaining prompts together**: Creating pipelines that coordinate multiple interactions with LLMs
- **Context management**: Tracking and managing conversational state
- **Integration with external tools**: Connecting LLMs to databases, APIs, and other sources

```mermaid
flowchart TD
    subgraph "LangChain Framework"
        direction TB
        Models["Models Interface"]
        Prompts["Prompt Management"]
        Chains["Chain Construction"]
        Memory["Memory Systems"]
        Tools["Tool Integration"]
        Agents["Agent Architecture"]
    end
    
    User["User"] --> Application["LLM Application"]
    Application --> Chains
    Chains --> Models
    Chains --> Prompts
    Chains --> Memory
    Models --> "External LLM APIs"
    Agents --> Tools
    Chains --> Agents
```

Sources: No specific source file available, this is an overview diagram.

## Core Components

LangChain is organized around a set of modular components that can be combined in various ways to build LLM applications.

### Models

LangChain provides a unified interface for working with different language models. This abstraction allows you to easily switch between models from providers like OpenAI, Anthropic, Hugging Face, and others.

The primary model types are:

- **LLMs**: Models that take a string prompt and return a string completion
- **Chat Models**: Models that take a series of messages and return a message response
- **Text Embedding Models**: Models that convert text into vector representations

```mermaid
classDiagram
    class BaseLanguageModel {
        <<interface>>
        +generate()
        +predict()
    }
    
    class LLM {
        +call(prompt: String): String
        +generate(prompts: List): LLMResult
    }
    
    class ChatModel {
        +predictMessages(messages: List): ChatMessage
        +generate(messages: List): ChatResult
    }
    
    class TextEmbeddingModel {
        +embedDocuments(documents: List): List
        +embedQuery(query: String): List
    }
    
    BaseLanguageModel <|-- LLM
    BaseLanguageModel <|-- ChatModel
    
    LLM <|-- OpenAI
    LLM <|-- HuggingFaceLLM
    
    ChatModel <|-- ChatOpenAI
    ChatModel <|-- ChatAnthropic
    
    TextEmbeddingModel <|-- OpenAIEmbeddings
    TextEmbeddingModel <|-- HuggingFaceEmbeddings
```

Sources: No specific source file available, this is a conceptual diagram.

### Prompts

Prompts are templates for generating inputs to language models. LangChain provides tools for creating, managing, and optimizing prompts.

Key prompt components include:

- **PromptTemplates**: Templates with input variables that can be filled in dynamically
- **Example Selectors**: Methods for choosing examples to include in few-shot prompting
- **Output Parsers**: Utilities for parsing model outputs into structured formats

```mermaid
flowchart LR
    subgraph "Prompt Engineering Process"
        direction LR
        Template["PromptTemplate"] --> Variables["Input Variables"]
        Template --> Text["Template Text"]
        Template --> Formatting["Format Method"]
        Formatting --> FormattedPrompt["Formatted Prompt"]
        FormattedPrompt --> LLM["Language Model"]
        LLM --> Output["Raw Output"]
        Output --> Parser["Output Parser"]
        Parser --> StructuredData["Structured Data"]
    end
```

Sources: No specific source file available, this is a conceptual diagram.

### Chains

Chains are sequences of operations that typically involve calling an LLM. They can be simple (a single LLM call with a prompt) or complex (multiple LLM calls with different tools).

Common chain types include:

| Chain Type | Description | Use Case |
|------------|-------------|----------|
| LLMChain | Basic chain that passes a prompt to an LLM | Simple text generation |
| SequentialChain | Executes multiple chains in sequence | Multi-step reasoning |
| RouterChain | Dynamically selects which chain to use based on input | Handling different query types |
| RetrievalQAChain | Retrieves documents and then generates an answer | Question answering |
| ConversationalRetrievalChain | Retrieval chain with conversation history | Chatbot with knowledge base |

```mermaid
flowchart TD
    subgraph "Chain Architecture"
        direction TB
        Input["Input"] --> Preparation["Input Preparation"]
        Preparation --> LLMPrompt["Prompt Construction"]
        LLMPrompt --> ModelCall["Model Call"]
        ModelCall --> Processing["Output Processing"]
        Processing --> FinalOutput["Final Output"]
    end
    
    subgraph "Chain Types"
        direction TB
        SimpleChain["LLMChain"]
        SequentialChain["SequentialChain"]
        RouterChain["RouterChain"]
        RetrievalChain["RetrievalQAChain"]
        ConversationalChain["ConversationalRetrievalChain"]
    end
```

Sources: No specific source file available, this is a conceptual diagram.

### Memory

Memory systems in LangChain help manage and persist information across chain or agent calls, enabling conversational applications.

Types of memory implementations:

| Memory Type | Description | Use Case |
|-------------|-------------|----------|
| ConversationBufferMemory | Stores messages in a buffer | Simple chatbots |
| ConversationBufferWindowMemory | Keeps last K messages | Limited context window management |
| ConversationSummaryMemory | Summarizes old messages | Long conversations |
| VectorStoreMemory | Stores embeddings of messages | Semantic search in conversation history |

```mermaid
flowchart TD
    subgraph "Memory Architecture"
        Input["User Input"] --> MemorySystem["Memory System"]
        MemorySystem --> Context["Context Preparation"]
        Context --> Chain["LLM Chain"]
        Chain --> Response["Response"]
        Response --> MemoryUpdate["Memory Update"]
        MemoryUpdate --> MemorySystem
    end
    
    subgraph "Memory Types"
        ConversationBuffer["ConversationBufferMemory"]
        WindowBuffer["ConversationBufferWindowMemory"]
        Summary["ConversationSummaryMemory"]
        VectorMemory["VectorStoreMemory"]
    end
```

Sources: No specific source file available, this is a conceptual diagram.

### Tools and Agents

Tools are functions that perform specific tasks, and agents are LLMs that can decide which tools to use and in what order.

**Tool examples:**
- Web search tools
- Database query tools
- Code execution engines
- API integrations

**Agent types:**
- ReAct (Reasoning and Acting) agents
- Plan-and-execute agents
- OpenAI function-calling agents

```mermaid
flowchart LR
    subgraph "Agent System"
        direction TB
        Input["User Query"] --> AgentThought["Agent Thought Process"]
        AgentThought --> ToolSelection["Tool Selection"]
        ToolSelection --> ToolExecution["Tool Execution"]
        ToolExecution --> ResultEvaluation["Result Evaluation"]
        ResultEvaluation --> NextStep{{"Decision Point"}}
        NextStep -->|"More tools needed"| AgentThought
        NextStep -->|"Complete"| FinalAnswer["Final Answer"]
    end
    
    subgraph "Available Tools"
        WebSearch["WebSearchTool"]
        Calculator["CalculatorTool"]
        DBQuery["DatabaseQueryTool"]
        CodeExecution["PythonREPLTool"]
    end
    
    ToolSelection --> WebSearch
    ToolSelection --> Calculator
    ToolSelection --> DBQuery
    ToolSelection --> CodeExecution
```

Sources: No specific source file available, this is a conceptual diagram.

## Developing Applications with LangChain

### Basic Application Pattern

A typical LangChain application follows these steps:

1. Define model(s) to use
2. Create prompt templates
3. Set up necessary tools and retrievers
4. Configure memory if needed
5. Define and compose chains
6. Run the application and handle outputs

```mermaid
flowchart TB
    subgraph "LangChain Application Development"
        direction TB
        Setup["Model & Component Setup"] --> PromptDef["Prompt Definition"]
        PromptDef --> ChainConstruct["Chain Construction"]
        ChainConstruct --> MemoryConfig["Memory Configuration"]
        MemoryConfig --> ToolIntegration["Tool Integration"]
        ToolIntegration --> Application["Complete Application"]
        Application --> Execution["Execution Loop"]
        Execution --> OutputHandling["Output Handling"]
    end
```

Sources: No specific source file available, this is a conceptual diagram.

### Simple Question-Answering Chain

The following table illustrates a basic question-answering chain implementation:

| Component | Description |
|-----------|-------------|
| Model | ChatOpenAI or similar model |
| Prompt | Question-answering template |
| Chain | LLMChain that connects the prompt to the model |
| Input | User question |
| Output | Generated answer |

### Retrieval-Augmented Generation (RAG) Chain

A more advanced chain that incorporates document retrieval:

```mermaid
flowchart TD
    subgraph "RAG Application Architecture"
        direction TB
        Query["User Query"] --> QueryProcessor["Query Processor"]
        Documents["Document Collection"] --> VectorStore["Vector Database"]
        QueryProcessor --> Retriever["Retriever Component"]
        Retriever --> VectorStore
        VectorStore --> RelevantDocs["Retrieved Documents"]
        RelevantDocs --> Prompt["Prompt Construction"]
        Query --> Prompt
        Prompt --> LLM["LLM"]
        LLM --> Answer["Final Answer"]
    end
```

Sources: No specific source file available, this is a conceptual diagram.

### Conversational Applications

Conversational applications require memory to maintain context across multiple interactions:

```mermaid
flowchart TD
    subgraph "Conversational Application"
        direction TB
        UserInput["User Input"] --> MemoryRetrieval["Memory Retrieval"]
        MemoryRetrieval --> ConversationHistory["Conversation History"]
        UserInput --> PromptConstruction["Prompt Construction"]
        ConversationHistory --> PromptConstruction
        PromptConstruction --> LLMCall["LLM Call"]
        LLMCall --> Response["Response Generation"]
        Response --> MemoryStorage["Memory Storage"]
        MemoryStorage --> ConversationHistory
        Response --> UserOutput["User Output"]
    end
```

Sources: No specific source file available, this is a conceptual diagram.

## Advanced Features

### Custom Chains

You can create custom chains by subclassing the `Chain` base class and implementing the required methods:

- `_call`: Executes the chain's logic on the inputs
- `input_keys`: Specifies the expected input keys
- `output_keys`: Specifies the expected output keys

### Callbacks

LangChain provides a callback system to instrument and monitor chains, allowing you to:

- Log intermediate steps
- Track token usage
- Implement custom error handling
- Collect metrics

```mermaid
flowchart LR
    subgraph "Callback System"
        direction TB
        Event["Chain Event"] --> Callbacks["Callback Handler"]
        Callbacks --> Logger["Logging Callback"]
        Callbacks --> Tracer["Tracing Callback"]
        Callbacks --> Custom["Custom Callback"]
        Logger --> LogOutput["Logs"]
        Tracer --> Visualization["Trace Visualization"]
        Custom --> CustomProcessing["Custom Processing"]
    end
```

Sources: No specific source file available, this is a conceptual diagram.

### Debugging Tools

LangChain offers several tools to help debug and understand chain execution:

| Tool | Purpose |
|------|---------|
| Verbose mode | Print details of chain execution |
| Tracing | Visualize chain execution |
| LangSmith | Platform for testing, monitoring, and debugging LLM applications |
| Callbacks | Custom logging and instrumentation |

## Use Cases and Examples

LangChain can be used to build a wide variety of LLM-powered applications:

| Application Type | Description | Key Components |
|------------------|-------------|----------------|
| Question Answering | Answer questions based on specific documents | RetrievalQAChain, Embeddings, Vector Store |
| Chatbots | Interactive conversational agents | ConversationChain, Memory systems |
| Agents | Autonomous systems that use tools | Agent, Tool, Planning chains |
| Summarization | Create summaries of documents | MapReduceChain, StuffDocumentsChain |
| Information Extraction | Extract structured data from text | OutputParsers, StructuredLLMChain |

## Best Practices

When building LangChain applications, consider these best practices:

1. **Start simple**: Begin with basic chains before adding complexity
2. **Test prompts**: Iterate on prompts to ensure they produce the desired outputs
3. **Manage tokens**: Be mindful of token limits, especially with memory and document handling
4. **Error handling**: Implement robust error handling for LLM and tool failures
5. **Evaluation**: Continuously evaluate and refine your application's performance

```mermaid
flowchart LR
    subgraph "LangChain Development Workflow"
        direction TB
        Requirements["Define Requirements"] --> Components["Select Components"]
        Components --> Prototype["Build Prototype"]
        Prototype --> Testing["Test & Evaluate"]
        Testing --> Refinement["Refine Solution"]
        Refinement --> Deployment["Deploy Solution"]
        Deployment --> Monitoring["Monitor & Improve"]
        Monitoring -->|"Feedback Loop"| Refinement
    end
```

Sources: No specific source file available, this is a conceptual diagram.

## Summary

LangChain provides a powerful framework for developing applications powered by Large Language Models. Its modular design allows developers to quickly compose sophisticated applications by leveraging pre-built components while still maintaining the flexibility to customize and extend functionality as needed.

The core strengths of LangChain include:

- Standardized interfaces for working with LLMs
- Rich ecosystem of components for common tasks
- Flexible composition of chains and agents
- Built-in support for memory and state management
- Extensibility for custom use cases

By mastering LangChain, developers can significantly accelerate the development of LLM-powered applications and focus on solving domain-specific problems rather than reinventing common infrastructure.

---

# Page: LangChain Chat with Your Data

# LangChain Chat with Your Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/docs/C4/ChatBot.png](figures/docs/C4/ChatBot.png)
- [figures/docs/C4/document-splitting.png](figures/docs/C4/document-splitting.png)
- [figures/docs/C4/example-splitter.png](figures/docs/C4/example-splitter.png)
- [figures/docs/C4/overview.png](figures/docs/C4/overview.png)
- [figures/docs/C4/types-of-splitters.png](figures/docs/C4/types-of-splitters.png)

</details>



## Purpose and Scope

LangChain Chat with Your Data is a framework that enables the creation of chat applications capable of accessing and utilizing your personal data sources. It combines document processing capabilities with powerful retrieval mechanisms and language models to provide contextually relevant responses grounded in your own information.

This module focuses on the practical application of Retrieval Augmented Generation (RAG) techniques using LangChain. It covers converting various document formats into queryable vector representations, embedding generation, semantic retrieval, and connecting these components to chat interfaces.

For general LangChain application development without document integration, see [LangChain for LLM Application Development](#2.3). For advanced retrieval techniques, see [Advanced Retrieval with Chroma](#3.3).

## System Overview

LangChain Chat with Your Data enables three primary capabilities:
1. Loading and processing documents from various sources
2. Creating a searchable knowledge base using embeddings
3. Retrieving relevant information to ground LLM responses

### High-Level Architecture

```mermaid
graph TD
    subgraph "Document Processing"
        Documents["User Documents"] --> DocLoader["Document Loaders"]
        DocLoader --> TextSplitter["Text Splitters"]
        TextSplitter --> Chunks["Document Chunks"]
        Chunks --> EmbeddingModel["Embedding Models"]
        EmbeddingModel --> VectorStore["Vector Store"]
    end
    
    subgraph "Query Processing"
        UserQuery["User Query"] --> QueryEmbed["Query Embedding"]
        QueryEmbed --> Retriever["Retriever"]
        VectorStore --> Retriever
        Retriever --> RelevantDocs["Relevant Documents"]
    end
    
    subgraph "Response Generation"
        RelevantDocs --> ContextEnriched["Context-Enriched Prompt"]
        UserQuery --> ContextEnriched
        ContextEnriched --> LLM["Language Model"]
        LLM --> Response["Generated Response"]
    end
```

Sources: figures/docs/C4/overview.png

## Document Processing Pipeline

The document processing pipeline converts raw documents into searchable vectors through several steps:

1. **Loading documents** from various sources using appropriate loaders
2. **Splitting documents** into manageable chunks
3. **Generating embeddings** for each chunk
4. **Storing vectors** in a vector database for efficient retrieval

### Document Loaders

LangChain provides loaders for various data formats:

| Loader Type | Description | Common Formats |
|-------------|-------------|----------------|
| Text Loaders | Load plain text documents | .txt, .md, .json |
| PDF Loaders | Extract text from PDFs | .pdf |
| Web Loaders | Fetch and extract content from websites | HTML, URLs |
| Database Loaders | Connect to structured databases | SQL, CSV, Excel |

### Text Splitting Strategies

Document splitting is a critical step that significantly impacts retrieval quality.

```mermaid
graph TD
    Document["Original Document"] --> TextSplitters["Text Splitters"]
    
    TextSplitters --> CharacterSplitter["CharacterTextSplitter"]
    TextSplitters --> RecursiveSplitter["RecursiveCharacterTextSplitter"]
    TextSplitters --> TokenSplitter["TokenTextSplitter"]
    TextSplitters --> SentenceSplitter["SentenceTransformersTextSplitter"]
    
    CharacterSplitter --> Chunks["Document Chunks"]
    RecursiveSplitter --> Chunks
    TokenSplitter --> Chunks
    SentenceSplitter --> Chunks
    
    subgraph "Splitting Logic"
        CharLogic["Splits by character count<br/>Simple but may break context"]
        RecLogic["Splits hierarchically on separators<br/>(paragraphs → sentences → words)<br/>Preserves semantic structure"]
        TokenLogic["Splits based on token count<br/>Aligns with LLM token limits"]
        SentLogic["Uses NLP to identify sentences<br/>Maintains semantic units"]
    end
    
    CharacterSplitter --- CharLogic
    RecursiveSplitter --- RecLogic
    TokenSplitter --- TokenLogic
    SentenceSplitter --- SentLogic
```

Sources: figures/docs/C4/types-of-splitters.png

Different splitters have different characteristics:

- **CharacterTextSplitter**: Simple splitting based on character count, but may break semantic units
- **RecursiveCharacterTextSplitter**: More sophisticated approach that attempts to keep related content together
- **TokenTextSplitter**: Splits based on token count, which aligns with LLM token limits
- **SentenceTransformersTextSplitter**: Uses NLP to identify sentence boundaries

### Example Splitting Process

```mermaid
graph TD
    OriginalDoc["Original Document<br/>'This is a document about LangChain.<br/>It contains multiple sentences.<br/>Each with different information.'"] --> TextSplitter["RecursiveCharacterTextSplitter<br/>(chunk_size=50, chunk_overlap=10)"]
    
    TextSplitter --> Chunk1["Chunk 1:<br/>'This is a document about LangChain.'"]
    TextSplitter --> Chunk2["Chunk 2:<br/>'LangChain. It contains multiple sentences.'"]
    TextSplitter --> Chunk3["Chunk 3:<br/>'sentences. Each with different information.'"]
    
    Chunk1 --> Embedding1["Embedding Vector 1<br/>[0.1, 0.3, -0.2, ...]"]
    Chunk2 --> Embedding2["Embedding Vector 2<br/>[0.2, -0.1, 0.5, ...]"]
    Chunk3 --> Embedding3["Embedding Vector 3<br/>[-0.3, 0.2, 0.1, ...]"]
    
    Embedding1 --> VectorStore["Vector Store"]
    Embedding2 --> VectorStore
    Embedding3 --> VectorStore
```

Sources: figures/docs/C4/example-splitter.png

The splitting settings have significant impact:
- **chunk_size**: Controls the size of each chunk
- **chunk_overlap**: Determines overlap between chunks to prevent context loss
- **separators**: Defines the hierarchy of splitting characters (e.g., "\n\n", "\n", " ", "")

## Retrieval System

Once documents are processed and stored, the retrieval system enables finding relevant information based on user queries.

### Retrieval Process

```mermaid
graph TD
    UserQuery["User Query:<br/>'How does LangChain process documents?'"] --> QueryEmbedding["Query Embedding:<br/>[0.2, -0.1, 0.4, ...]"]
    
    QueryEmbedding --> SimilaritySearch["Similarity Search<br/>(cosine similarity)"]
    
    VectorStore["Vector Store<br/>(Document Chunk Embeddings)"] --> SimilaritySearch
    
    SimilaritySearch --> RetrievedChunks["Retrieved Chunks<br/>(Most Similar to Query)"]
    
    RetrievedChunks --> ContextAugmentation["Context Augmentation"]
    UserQuery --> ContextAugmentation
    
    ContextAugmentation --> EnrichedPrompt["Enriched Prompt:<br/>'Answer based on this context: {...}'"]
    
    EnrichedPrompt --> LLM["Large Language Model"]
    
    LLM --> Response["Generated Response"]
```

### Vector Store Options

LangChain supports multiple vector databases:

| Vector Store | Features | Best For |
|--------------|----------|----------|
| Chroma | Simple, in-memory or persistent | Development, small-scale applications |
| FAISS | High-performance, similarity search | Large document collections |
| Pinecone | Cloud-based, managed service | Production applications |
| Weaviate | Hybrid search (vector + keyword) | Complex search requirements |

## Building a Chat Application

Combining document processing, vector storage, and retrieval with a chat interface creates a complete Chat with Your Data application.

### Application Architecture

```mermaid
graph TD
    subgraph "Document Processing Pipeline"
        Documents["Documents"] --> DocLoaders["DocumentLoaders"]
        DocLoaders --> TextSplitters["TextSplitters"]
        TextSplitters --> Chunks["Document Chunks"]
        Chunks --> EmbeddingModel["OpenAIEmbeddings"]
        EmbeddingModel --> VectorStore["Chroma/FAISS/etc."]
    end
    
    subgraph "Chat Interface"
        UserQuery["User Query"] --> ConversationalRetrievalChain["ConversationalRetrievalChain"]
        ConversationalRetrievalChain --> Memory["ConversationBufferMemory"]
        VectorStore --> Retriever["Retriever"]
        Retriever --> ConversationalRetrievalChain
        ConversationalRetrievalChain --> ChatModel["ChatOpenAI"]
        ChatModel --> Response["Response"]
        Response --> Memory
    end
```

### Key Components

1. **ConversationalRetrievalChain**: Manages conversation history while integrating document retrieval
2. **Memory**: Stores conversation history for maintaining context
3. **Retriever**: Fetches relevant document chunks based on user queries
4. **ChatModel**: Generates responses based on the retrieved context and user query

## Advanced Techniques

### Metadata Filtering

Add metadata to document chunks to enable filtering during retrieval:

```mermaid
graph TD
    Document["Document"] --> DocLoader["DocumentLoader"]
    DocLoader --> Splitter["TextSplitter"]
    Splitter --> Chunks["Document Chunks"]
    
    Metadata["Metadata<br/>(source, date, author, etc.)"] --> EnrichedChunks["Metadata-Enriched Chunks"]
    Chunks --> EnrichedChunks
    
    EnrichedChunks --> EmbeddingModel["Embedding Model"]
    EmbeddingModel --> VectorStore["Vector Store with Metadata"]
    
    UserQuery["User Query"] --> QueryEmbedding["Query Embedding"]
    MetadataFilter["Metadata Filter<br/>(e.g., date > 2023)"] --> FilteredRetrieval["Filtered Retrieval"]
    
    QueryEmbedding --> FilteredRetrieval
    VectorStore --> FilteredRetrieval
    FilteredRetrieval --> RelevantChunks["Relevant Filtered Chunks"]
```

### Improving Retrieval Quality

Several techniques can improve retrieval quality:

1. **Query Transformation**: Expand or rewrite queries to improve matching
2. **Reranking**: Apply a secondary model to rerank initial search results
3. **Hybrid Search**: Combine vector similarity with keyword matching
4. **Maximum Marginal Relevance (MMR)**: Balance relevance with diversity in results

### Configuring Contextual Information

Customize how retrieved information is presented to the LLM:

```mermaid
graph TD
    RetrievedDocs["Retrieved Documents"] --> FormattingLayer["Document Formatting"]
    FormattingLayer --> StructuredContext["Structured Context"]
    
    PromptTemplate["Custom PromptTemplate"] --> FinalPrompt["Final Prompt"]
    StructuredContext --> FinalPrompt
    UserQuery["User Query"] --> FinalPrompt
    
    subgraph "Context Formatting Examples"
        Format1["Document-by-document:<br/>'Document 1: {...}<br/>Document 2: {...}'"]
        Format2["Condensed context:<br/>'Context information: {...}'"]
        Format3["Structured format:<br/>'Sources:<br/>1. Title: X, Content: Y<br/>2. Title: Z, Content: W'"]
    end
    
    FormattingLayer --- Format1
    FormattingLayer --- Format2
    FormattingLayer --- Format3
```

## Conclusion

LangChain Chat with Your Data provides a powerful framework for building applications that can access and reason over your personal data sources. By combining document processing, embedding generation, vector storage, and retrieval with chat interfaces, you can create systems that leverage both the world knowledge of LLMs and the specific information in your documents.

The effectiveness of these systems depends significantly on proper document splitting, embedding quality, and the design of the retrieval pipeline. By understanding and fine-tuning these components, you can build increasingly capable systems that provide accurate, contextually relevant responses grounded in your data.

---

# Page: Elective Courses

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

# Page: Advanced Prompting Techniques

# Advanced Prompting Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details sophisticated prompting strategies that extend beyond basic prompt engineering to enhance Large Language Model (LLM) capabilities. The focus is on advanced techniques like Chain-of-Thought (CoT), self-consistency, emotional prompting, and program-assisted LLM usage. These methods are designed for developers who have already mastered foundational prompt engineering (covered in [Prompt Engineering for Developers](#2.1)) and are seeking to improve LLM performance on complex reasoning tasks, specialized applications, or situations requiring enhanced accuracy.

Sources: [README.md:62-62]()

## Overview of Advanced Prompting Techniques

Advanced prompting techniques help overcome limitations in standard approaches by using specialized strategies to guide LLM behavior. These techniques are particularly important when dealing with complex reasoning tasks, multi-step problems, or situations requiring nuanced responses.

```mermaid
flowchart TD
    A["Advanced Prompting Techniques"] --> B["Chain-of-Thought (CoT)"]
    A --> C["Self-Consistency"]
    A --> D["Emotional Prompting"]
    A --> E["Program-Assisted LLM Usage"]
    A --> F["Other Techniques"]
    
    B --> B1["Step-by-step reasoning"]
    B --> B2["Zero-shot vs Few-shot CoT"]
    
    C --> C1["Multiple reasoning paths"]
    C --> C2["Answer aggregation"]
    
    D --> D1["Emotional priming"]
    D --> D2["Persona-based approaches"]
    
    E --> E1["Tool augmentation"]
    E --> E2["Code generation & execution"]
    
    F --> F1["Tree-of-Thought"]
    F --> F2["Graph-of-Thought"]
```

Sources: [README.md:62-62]()

## Chain-of-Thought (CoT) Prompting

### What is Chain-of-Thought?

Chain-of-Thought (CoT) prompting is a technique that encourages LLMs to break down complex reasoning tasks into a series of intermediate steps. This approach was introduced in research by Wei et al. (2022) and has proven highly effective for problems requiring multi-step reasoning.

### Approaches to CoT Prompting

| Approach | Description | When to Use |
|----------|-------------|------------|
| Zero-Shot CoT | Adding simple instructions like "Think step by step" | Quick implementation, general problems |
| Few-Shot CoT | Providing examples that include step-by-step reasoning | When examples can guide the model effectively |
| Self-Generated CoT | Having the model generate its own reasoning chain | For models that can reliably self-prompt |
| Structured CoT | Specifying a particular format for breaking down the problem | When consistent structure is needed |

### Implementation Example

A typical Chain-of-Thought prompt follows this structure:

```
To solve the problem "If John has 5 apples and gives 2 to Mary, then buys 3 more, how many apples does John have now?", I'll think step by step:

1. Initially, John has 5 apples
2. After giving 2 apples to Mary, John has 5 - 2 = 3 apples
3. After buying 3 more apples, John has 3 + 3 = 6 apples
4. Therefore, John has 6 apples now

Now, solve this problem step by step: [YOUR PROBLEM HERE]
```

### Advantages and Limitations

**Advantages:**
- Significantly improves performance on complex reasoning tasks
- Makes the model's reasoning transparent and interpretable
- Enables easier error detection

**Limitations:**
- Increases token consumption
- May not be necessary for simple tasks
- Quality of reasoning chains can vary based on model capabilities

Sources: [README.md:62-62]()

## Self-Consistency

Self-consistency is an extension of Chain-of-Thought that generates multiple reasoning paths and aggregates their results to improve accuracy.

```mermaid
graph TD
    A["Problem Statement"] --> B1["Reasoning Path 1"]
    A --> B2["Reasoning Path 2"]
    A --> B3["Reasoning Path 3"]
    A --> B4["..."]
    
    B1 --> C1["Answer 1"]
    B2 --> C2["Answer 2"]
    B3 --> C3["Answer 3"]
    B4 --> C4["..."]
    
    C1 --> D["Answer Aggregation"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E["Final Consistent Answer"]
    
    style A fill:white
    style B1 fill:white
    style B2 fill:white
    style B3 fill:white
    style B4 fill:white
    style C1 fill:white
    style C2 fill:white
    style C3 fill:white
    style C4 fill:white
    style D fill:white
    style E fill:white
```

### How Self-Consistency Works

1. Generate multiple reasoning chains for the same problem (typically using temperature settings >0 to ensure diversity)
2. Extract answers from each chain
3. Aggregate results (usually by majority voting)
4. Select the most common answer as the final result

### Implementation Pattern

```python
# Conceptual implementation
responses = []
for i in range(5):  # Generate 5 different reasoning paths
    response = llm.generate(
        prompt="Solve step by step: [PROBLEM]",
        temperature=0.7  # Use temperature to get diverse paths
    )
    responses.append(response)

# Extract final answers
answers = [extract_final_answer(resp) for resp in responses]

# Find the most common answer through voting
from collections import Counter
final_answer = Counter(answers).most_common(1)[0][0]
```

### When to Use Self-Consistency

This technique is most valuable for:
- Problems with multiple valid solution paths
- Tasks where reasoning errors may occur in individual attempts
- Scenarios where accuracy is critical and computation resources allow multiple generations

Sources: [README.md:62-62]()

## Emotional Prompting

Emotional prompting incorporates psychological elements into prompts to elicit responses that better align with human preferences and expectations.

### Types of Emotional Prompting

1. **Emotional Priming**: Setting an emotional tone at the beginning of the prompt
   ```
   As a caring and empathetic assistant who wants to help students succeed...
   ```

2. **Persona-Based Prompting**: Asking the LLM to adopt a specific emotional perspective
   ```
   Imagine you are an excited scientist who just made a breakthrough...
   ```

3. **Motivation-Based Prompting**: Incorporating stakes or purpose
   ```
   This explanation needs to be clear enough for a 10-year-old child who's struggling with math...
   ```

### Benefits and Considerations

**Benefits:**
- Can produce responses that feel more natural and engaging
- Often improves the helpfulness and relevance of responses
- Helps tailor responses to specific audiences

**Considerations:**
- May introduce biases if not carefully designed
- Effectiveness varies across different LLMs
- Should be used ethically and appropriately for the context

Sources: [README.md:62-62]()

## Program-Assisted LLM Usage

This technique combines LLMs with programmatic tools to enhance performance on tasks requiring computational precision or structured information processing.

```mermaid
sequenceDiagram
    participant User
    participant LLM
    participant Program
    participant Tools
    
    User->>LLM: Complex Problem
    
    LLM->>Program: Generate Code to Solve
    Program->>Tools: Use Calculator/API/Database
    Tools->>Program: Return Results
    Program->>LLM: Provide Computational Results
    
    LLM->>User: Final Answer with Reasoning and Computed Results
    
    style User fill:white
    style LLM fill:white
    style Program fill:white
    style Tools fill:white
```

### Common Approaches

1. **Tool Augmentation**: Giving LLMs access to external tools like calculators, databases, or APIs
2. **Code Generation and Execution**: Having LLMs generate code that is then executed to solve a problem
3. **Structured Output Processing**: Using programs to validate, process, or transform LLM outputs
4. **Iterative Refinement**: Programs that iteratively prompt LLMs and refine responses

### Implementation Pattern

```python
def solve_with_program_assistance(problem):
    # Ask LLM to convert problem to executable code
    code_prompt = f"Convert this problem into Python code: '{problem}'"
    python_code = extract_code(llm.generate(code_prompt))
    
    # Execute in safe environment
    try:
        result = safe_execute(python_code)
        return result
    except Exception:
        # Fall back to direct LLM solution
        return llm.generate(f"Solve step by step: {problem}")
```

### Advantages and Limitations

**Advantages:**
- Combines the precision of programming with the flexibility of LLMs
- Handles tasks requiring exact calculations or structured data manipulation
- Provides verification of LLM outputs

**Limitations:**
- Requires programming knowledge to implement
- Increases system complexity
- May introduce security concerns when executing generated code

Sources: [README.md:62-62]()

## Other Advanced Techniques

### Tree-of-Thought (ToT)

Tree-of-Thought extends Chain-of-Thought by exploring multiple reasoning paths simultaneously in a tree structure, allowing for backtracking when one path proves unsuccessful.

```mermaid
graph TD
    A["Problem"] --> B["Initial Thought"]
    
    B --> C["Path 1"]
    B --> D["Path 2"]
    B --> E["Path 3"]
    
    C --> F["Subpath 1.1"]
    C --> G["Subpath 1.2"]
    
    D --> H["Subpath 2.1"]
    
    E --> I["Subpath 3.1"]
    E --> J["Subpath 3.2"]
    
    F --> K["Solution 1"]
    G --> L["Dead End"]
    H --> M["Solution 2"]
    I --> N["Dead End"]
    J --> O["Solution 3"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
    style I fill:white
    style J fill:white
    style K fill:white
    style L fill:white
    style M fill:white
    style N fill:white
    style O fill:white
```

### Graph-of-Thought

This technique organizes reasoning in a graph structure rather than a linear chain or tree, allowing for more complex relationships between reasoning steps.

### Least-to-Most Prompting

Breaks down complex problems into a series of simpler subproblems, solving them from easiest to most difficult, building on previous solutions.

Sources: [README.md:62-62]()

## Best Practices for Implementing Advanced Prompting

### Technique Selection Guide

| Technique | Best For | Example Use Cases |
|-----------|----------|------------------|
| Chain-of-Thought | Complex reasoning tasks | Mathematical problems, logical puzzles |
| Self-Consistency | Tasks with potential reasoning errors | Multi-step calculations, decision making |
| Emotional Prompting | Human-centered interactions | Educational content, customer service |
| Program-Assisted | Tasks requiring precision | Data analysis, exact calculations |
| Tree-of-Thought | Problems with multiple approaches | Game playing, complex planning |

### Combining Techniques

Advanced prompting techniques can be combined for enhanced results:

- Use Chain-of-Thought with Self-Consistency to get multiple reasoning paths and select the most consistent answer
- Combine Emotional Prompting with Chain-of-Thought for reasoning that's both step-by-step and empathetically aligned
- Use Program-Assisted methods to verify outputs from any other prompting technique

### Common Pitfalls

- **Over-engineering**: Using complex techniques when simpler approaches would suffice
- **Token Limitations**: Advanced techniques often consume more tokens, which may hit model limits
- **Overreliance**: Assuming advanced techniques will always outperform basic approaches
- **Lack of Adaptation**: Not adjusting techniques based on task-specific requirements

Sources: [README.md:62-62]()

## Integration with Other LLM Cookbook Components

Advanced prompting techniques can be integrated with other components of the LLM Cookbook:

```mermaid
graph TD
    A["Advanced Prompting Techniques"] --> B["LangChain Integration"]
    A --> C["RAG Systems"]
    A --> D["Agent Development"]
    A --> E["Evaluation Systems"]
    
    B --> F["Functions, Tools and Agents with LangChain"]
    C --> G["LangChain Chat with Your Data"]
    C --> H["Advanced Retrieval with Chroma"]
    D --> I["Building Systems with ChatGPT API"]
    E --> J["Evaluating and Debugging Generative AI"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
    style I fill:white
    style J fill:white
```

For implementation of these techniques in larger systems, consider exploring:
- [Functions, Tools and Agents with LangChain](#3.2) for integrating these techniques with LangChain's agent architecture
- [Evaluating and Debugging Generative AI](#3.4) for measuring the effectiveness of different prompting techniques

Sources: [README.md:62-63]()

## Summary and Conclusions

Advanced prompting techniques represent powerful approaches to enhance LLM capabilities beyond basic prompting. By understanding and applying techniques like Chain-of-Thought, Self-Consistency, Emotional Prompting, and Program-Assisted usage, developers can tackle more complex tasks and achieve higher quality outputs.

These techniques are particularly valuable when working with complex reasoning tasks, situations requiring high accuracy, or applications needing nuanced human-like responses. As the field evolves, we can expect further refinements of these techniques and the development of new approaches.

Sources: [README.md:62-62]()

---

# Page: Functions, Tools and Agents with LangChain

# Functions, Tools and Agents with LangChain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/chat_bot.png](figures/chat_bot.png)

</details>



This page documents how to build intelligent agents that can use tools, execute functions, and maintain conversations using LangChain's architecture. It extends concepts from [LangChain for LLM Application Development](#2.3) by focusing on creating systems that can take actions based on reasoning, rather than just generating text responses.

## Core Concepts

In LangChain, the functions, tools, and agents paradigm enables LLMs to interact with external systems and perform complex tasks through a structured approach:

- **Functions**: Executable code that performs specific operations
- **Tools**: Functions wrapped with metadata that LLMs can understand and use
- **Agents**: LLM-powered decision makers that can select tools to accomplish goals

This architecture allows applications to extend beyond the knowledge boundaries of LLMs and interact with the outside world.

## Agent Framework Architecture

```mermaid
graph TD
    User["User Input"] --> AgentExecutor["AgentExecutor"]
    AgentExecutor --> Agent["Agent (LLM + Prompt)"]
    Agent --> ToolSelection["Tool Selection"]
    ToolSelection --> Tool1["Tool1"]
    ToolSelection --> Tool2["Tool2"]
    ToolSelection --> ToolN["ToolN"]
    Tool1 --> ToolOutput1["Tool1 Output"]
    Tool2 --> ToolOutput2["Tool2 Output"]
    ToolN --> ToolOutputN["ToolN Output"]
    ToolOutput1 --> AgentExecutor
    ToolOutput2 --> AgentExecutor
    ToolOutputN --> AgentExecutor
    AgentExecutor --> Response["Final Response"]
```

The LangChain agent framework follows a "sense-think-act" cycle:

1. **Sense**: Receive user input and current context
2. **Think**: Use an LLM to decide which tool to use
3. **Act**: Execute the chosen tool and get results
4. **Repeat**: Provide results back to the LLM until the task is complete

## Agent Types

LangChain provides several agent implementations for different use cases:

| Agent Type | Description | Best For |
|------------|-------------|----------|
| ReAct | Uses reasoning and acting steps | Complex reasoning tasks |
| OpenAI Functions | Uses OpenAI's function calling | Structured tool usage |
| XML | Uses XML for structured outputs | Clear parsing needs |
| Plan-and-Execute | Separates planning from execution | Multi-step tasks |
| Tool-Calling | General function calling for diverse models | Multi-model support |

## Tools in LangChain

Tools are functions that agents can use to interact with the world. LangChain provides a robust framework for defining and using tools.

```mermaid
classDiagram
    class BaseTool {
        name: str
        description: str
        return_direct: bool
        verbose: bool
        +_run(tool_input: str) → str
        +_arun(tool_input: str) → Coroutine[str]
    }
    
    class Tool {
        func: Callable
        +_run(tool_input: str) → str
    }
    
    class StructuredTool {
        args_schema: Type[BaseModel]
        +_run(tool_input: Dict) → str
    }
    
    BaseTool <|-- Tool
    BaseTool <|-- StructuredTool
```

### Creating Custom Tools

Custom tools can be created using:

1. The `@tool` decorator for simple tools:

```python
from langchain.tools import tool

@tool
def search_tool(query: str) -> str:
    """Search for information about a query."""
    # Implementation here
    return "Search results for " + query
```

2. Subclassing `BaseTool` for more complex tools:

```python
from langchain.tools import BaseTool

class CalculatorTool(BaseTool):
    name = "calculator"
    description = "Useful for performing math calculations"
    
    def _run(self, query: str) -> str:
        # Implementation here
        return f"Result: {eval(query)}"
```

### Built-in Tools

LangChain provides many built-in tools, organized into categories:

```mermaid
graph TD
    subgraph "LangChain Tool Categories"
        Web["Web Tools"]
        API["API Tools"]
        File["File Tools"]
        DB["Database Tools"]
        Shell["Shell Tools"]
        Math["Math Tools"]
        Human["Human Input Tools"]
    end
    
    Web --> Search["SearchAPITool"]
    Web --> Scrape["WebScrapeTool"]
    
    API --> REST["RequestsGetTool"]
    API --> JSON["JsonGetValueTool"]
    
    File --> Reader["ReadFileTool"]
    File --> Writer["WriteFileTool"]
    
    DB --> SQL["QuerySQLDatabaseTool"]
    DB --> Vector["VectorStoreQATool"]
    
    Shell --> Command["ShellTool"]
    
    Math --> Calculator["LLMMathTool"]
    
    Human --> Input["HumanInputTool"]
```

## Function Calling in LangChain

Function calling allows LLMs to reliably call predefined functions by outputting structured data that maps directly to function signatures.

```mermaid
sequenceDiagram
    participant User
    participant AgentExecutor as AgentExecutor
    participant LLM as ChatOpenAI
    participant Tool as BaseTool
    
    User->>AgentExecutor: "What's the weather in New York?"
    AgentExecutor->>LLM: Query + Tools (including WeatherTool)
    LLM-->>AgentExecutor: {name: "weather", arguments: {"location": "New York"}}
    AgentExecutor->>Tool: Execute WeatherTool
    Tool-->>AgentExecutor: "72°F and sunny in New York"
    AgentExecutor->>LLM: Tool result + Context
    LLM-->>AgentExecutor: Final response
    AgentExecutor->>User: "The weather in New York is currently 72°F and sunny."
```

### OpenAI Functions Agent

The `OpenAIFunctionsAgent` is specifically designed to work with OpenAI's function calling capability:

```mermaid
classDiagram
    class AgentExecutor {
        agent: BaseAgent
        tools: List[BaseTool]
        memory: BaseMemory
        +run(input: str) → str
        +arun(input: str) → Coroutine[str]
    }
    
    class OpenAIFunctionsAgent {
        llm: ChatOpenAI
        tools: List[BaseTool]
        prompt: BasePromptTemplate
        +plan(intermediate_steps: List) → AgentAction
    }
    
    class AgentAction {
        tool: str
        tool_input: Union[str, Dict]
        log: str
    }
    
    class AgentFinish {
        return_values: Dict
        log: str
    }
    
    AgentExecutor o-- OpenAIFunctionsAgent
    OpenAIFunctionsAgent --> AgentAction
    OpenAIFunctionsAgent --> AgentFinish
```

## Building Agent Systems

### Agent-Tool Pipeline

```mermaid
graph TD
    Input["User Input"] --> AgentExecutor["AgentExecutor.run()"]
    
    subgraph "Agent Processing"
        AgentExecutor --> Planning["agent.plan()"]
        Planning --> ToolSelection["Create AgentAction"]
        ToolSelection --> Execution["tool._run()"]
        Execution --> Integration["Process result"]
        Integration --> Evaluation["agent.plan() with history"]
        Evaluation -->|"Next step needed"| Planning
        Evaluation -->|"AgentFinish returned"| ResponseFormulation["Format response"]
    end
    
    ResponseFormulation --> Output["Return to user"]
```

### Memory Systems for Agents

LangChain provides memory systems for agents to maintain context across interactions:

```mermaid
classDiagram
    class BaseMemory {
        +load_memory_variables(inputs: Dict) → Dict
        +save_context(inputs: Dict, outputs: Dict) → None
        +clear() → None
    }
    
    class ConversationBufferMemory {
        chat_memory: BaseChatMessageHistory
        return_messages: bool
        +load_memory_variables(inputs: Dict) → Dict
    }
    
    class ConversationSummaryMemory {
        llm: BaseLanguageModel
        max_token_limit: int
        summary: str
        +load_memory_variables(inputs: Dict) → Dict
    }
    
    BaseMemory <|-- ConversationBufferMemory
    BaseMemory <|-- ConversationSummaryMemory
```

## Advanced Agent Patterns

### Multi-Agent Systems

Multi-agent systems involve multiple agents working together on complex tasks:

```mermaid
graph TD
    User["User"] --> Orchestrator["OrchestratorAgent"]
    
    Orchestrator --> ResearchAgent["ResearchAgent"]
    Orchestrator --> WritingAgent["WritingAgent"] 
    Orchestrator --> CriticAgent["CriticAgent"]
    
    ResearchAgent --> Tools1["Research Tools"]
    WritingAgent --> Tools2["Writing Tools"]
    CriticAgent --> Tools3["Evaluation Tools"]
    
    SharedMemory["Shared Memory"] --- ResearchAgent
    SharedMemory --- WritingAgent
    SharedMemory --- CriticAgent
    
    Orchestrator --> FinalOutput["Final Output"]
```

### Agent Supervision

Agent supervision involves monitoring and guiding agent behavior:

```mermaid
graph TD
    Input["User Input"] --> SupervisorAgent["SupervisorAgent"]
    SupervisorAgent --> TaskPlanning["Task Planning"]
    TaskPlanning --> WorkerAgent["WorkerAgent"]
    WorkerAgent --> ToolExecution["Tool Execution"]
    ToolExecution --> ResultVerification["Result Verification"]
    ResultVerification -->|"Acceptable"| ResponseGeneration["Response Generation"]
    ResultVerification -->|"Unacceptable"| TaskRevision["Task Revision"]
    TaskRevision --> WorkerAgent
    ResponseGeneration --> Output["Final Output"]
```

## Practical Applications

### Chat Bot Implementation

A chat bot implementation using LangChain agents might look like this:

```mermaid
graph TD
    UserInput["User Input"] --> ChatInterface["Chat Interface"]
    ChatInterface --> AgentExecutor["AgentExecutor"]
    AgentExecutor --> OpenAIFunctionsAgent["OpenAIFunctionsAgent"]
    OpenAIFunctionsAgent --> ToolSet["Available Tools"]
    ToolSet --> SearchTool["SearchTool"]
    ToolSet --> CalculatorTool["CalculatorTool"]
    ToolSet --> WeatherTool["WeatherTool"]
    ToolSet --> DatabaseTool["DatabaseTool"]
    
    SearchTool --> ToolResults["Tool Results"]
    CalculatorTool --> ToolResults
    WeatherTool --> ToolResults
    DatabaseTool --> ToolResults
    
    ToolResults --> ConversationMemory["ConversationBufferMemory"]
    ConversationMemory --> OpenAIFunctionsAgent
    OpenAIFunctionsAgent --> FinalResponse["Final Response"]
    FinalResponse --> ChatInterface
```

Sources: figures/chat_bot.png

### Implementation Considerations

When implementing agents, consider:

| Consideration | Description |
|---------------|-------------|
| Tool Selection | Choose the right tools for your specific use case |
| Security | Implement proper permissions and safety measures |
| Error Handling | Build graceful recovery from failures |
| Context Management | Efficiently manage conversation history and context |
| Prompt Design | Create clear, effective prompts for the agent |

## Example Implementation

A simple implementation of an agent with tools might look like:

```python
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, Tool, create_openai_functions_agent
from langchain.prompts import ChatPromptTemplate

# Define tools
tools = [
    Tool(
        name="search",
        func=lambda x: "search results for: " + x,
        description="Search for information on the internet"
    ),
    Tool(
        name="calculator", 
        func=lambda x: str(eval(x)),
        description="Useful for performing mathematical calculations"
    )
]

# Create LLM
llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

# Create prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant with access to tools."),
    ("user", "{input}")
])

# Create agent
agent = create_openai_functions_agent(llm, tools, prompt)

# Create agent executor
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# Run agent
result = agent_executor.invoke({"input": "What is the square root of 256?"})
print(result["output"])
```

## Conclusion

Functions, Tools, and Agents in LangChain provide a powerful framework for building intelligent systems that can reason, act, and interact with their environment. By combining the reasoning capabilities of LLMs with specialized tools, developers can create applications that solve complex problems that would be impossible with an LLM alone.

The agent architecture allows for extensibility through custom tools and is adaptable to a wide range of use cases from simple assistants to complex multi-agent systems.

---

# Page: Advanced Retrieval with Chroma

# Advanced Retrieval with Chroma

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document covers advanced retrieval techniques using Chroma, a vector database designed for AI applications. While basic vector similarity search is introduced in [LangChain Chat with Your Data](#2.4), this section explores sophisticated methods to improve retrieval quality, addressing common challenges like semantic mismatches, context limitations, and retrieval accuracy. These techniques form a critical foundation for building high-performance Retrieval Augmented Generation (RAG) systems.

## 1. Vector Database Fundamentals

### 1.1 Basic Retrieval Pipeline

```mermaid
flowchart LR
    D["Documents"] --> P["Preprocessing"]
    P --> C["Chunking"]
    C --> E["Embedding Generation"]
    E --> DB["Chroma DB"]
    
    Q["Query"] --> QE["Query Embedding"]
    QE --> S["Similarity Search"]
    DB --> S
    S --> R["Retrieved Documents"]
```

Sources: content/Advanced Retrieval for AI with Chroma/2. 基于嵌入的检索技术概述 Overview of embeddings-based retrieval.ipynb

### 1.2 Limitations of Basic Vector Retrieval

Standard vector search faces several challenges that limit its effectiveness:

| Limitation | Description | Impact |
|------------|-------------|--------|
| Vocabulary mismatch | Different terminology in query vs. documents | Relevant documents missed |
| Fixed embedding context | Limited context window of embedding models | Loss of information |
| Semantic gap | Inability to capture complex relationships | Lower accuracy |
| Relevance vs. diversity | Retrieving similar but redundant results | Reduced information coverage |

Sources: content/Advanced Retrieval for AI with Chroma/2. 基于嵌入的检索技术概述 Overview of embeddings-based retrieval.ipynb

## 2. Chroma Database Architecture

```mermaid
flowchart TB
    subgraph "Chroma Architecture"
        C["ChromaClient"] --> PC["PersistentClient"]
        C --> IC["InMemoryClient"]
        
        PC --> CS["Collection Store"]
        IC --> CS
        
        CS --> EM["Embedding Models"]
        CS --> EF["Embedding Functions"]
        
        subgraph "Collection"
            D["Documents"]
            E["Embeddings"]
            M["Metadata"]
            ID["IDs"]
        end
        
        CS --> Collection
    end
```

Sources: content/Advanced Retrieval for AI with Chroma/L1-student.ipynb

### 2.1 Setting Up Chroma

Chroma can be initialized in two primary modes:

```python
# In-memory (ephemeral) mode
import chromadb
client = chromadb.Client()

# Persistent mode
client = chromadb.PersistentClient(path="./chroma_db")

# Creating a collection
collection = client.create_collection(
    name="documents",
    embedding_function=embedding_function
)
```

Core operations include:
- `add()`: Insert documents with embeddings and metadata
- `get()`: Retrieve documents by ID
- `query()`: Search for similar documents
- `update()`: Modify existing documents
- `delete()`: Remove documents

Sources: content/Advanced Retrieval for AI with Chroma/L1-student.ipynb

## 3. Advanced Retrieval Techniques

```mermaid
flowchart TD
    Q["Query"] --> Basic["Basic Vector Retrieval"]
    Q --> QE["Query Expansion"]
    QE --> Enhanced["Enhanced Retrieval"]
    
    Basic --> IR["Initial Results"]
    Enhanced --> ER["Expanded Results"]
    
    IR --> RE["Cross-Encoder Reranking"]
    ER --> RE
    
    RE --> FR["Final Results"]
    
    EA["Embedding Adaptors"] --> Basic
    EA --> Enhanced
    
    MMR["Maximum Marginal Relevance"] --> Basic
    MF["Metadata Filtering"] --> Basic
```

Sources: content/Advanced Retrieval for AI with Chroma/L3-student.ipynb, content/Advanced Retrieval for AI with Chroma/L4-Query expansion.ipynb, content/Advanced Retrieval for AI with Chroma/L5-Cross-encoder re-ranking.ipynb

### 3.1 Query Expansion

Query expansion improves retrieval by generating additional queries that capture different aspects of the original user intent.

```mermaid
flowchart LR
    OQ["Original Query"] --> LLM["LLM-based Expansion"]
    OQ --> KE["Keyword Extraction"]
    OQ --> SG["Synonym Generation"]
    
    LLM --> MQ["Multiple Queries"]
    KE --> MQ
    SG --> MQ
    
    MQ --> Retrieval["Parallel Retrieval"]
    Retrieval --> Merge["Result Merging"]
```

**Implementation approaches:**
- LLM-generated alternative phrasings
- Domain-specific terminology expansion
- Keyword extraction and enhancement
- HyDE (Hypothetical Document Embeddings)

Sources: content/Advanced Retrieval for AI with Chroma/L4-Query expansion.ipynb

### 3.2 Maximum Marginal Relevance (MMR)

MMR balances similarity and diversity in retrieved results to avoid redundancy:

```python
# MMR query with Chroma
results = collection.query(
    query_texts=[query],
    n_results=10,
    include=["documents", "metadatas", "distances"],
    where=metadata_filter,
    mmr=True,
    mmr_lambda=0.5  # Balance between relevance and diversity
)
```

The `mmr_lambda` parameter controls the trade-off between relevance (higher values) and diversity (lower values).

Sources: content/Advanced Retrieval for AI with Chroma/L3-student.ipynb

### 3.3 Cross-Encoder Reranking

Cross-encoders evaluate query-document pairs directly, producing more accurate relevance scores:

```mermaid
flowchart LR
    Q["Query"] --> BRet["Bi-encoder Retrieval"]
    BRet --> IC["Initial Candidates"]
    
    subgraph "Reranking"
        Q2["Query"] --> P["Pair Creation"]
        IC --> P
        P --> CE["Cross-Encoder Model"]
        CE --> RS["Relevance Scores"]
        RS --> Sort["Sort by Score"]
    end
    
    Sort --> FR["Final Ranked Results"]
```

**Implementation pattern:**
1. Retrieve candidate documents using efficient bi-encoder (standard embedding)
2. Create query-document pairs for each candidate
3. Pass pairs through cross-encoder model to get relevance scores
4. Sort documents by relevance scores

Cross-encoders capture complex interactions between query and document but are computationally intensive, making them suitable as a second-stage ranker.

Sources: content/Advanced Retrieval for AI with Chroma/L5-Cross-encoder re-ranking.ipynb

### 3.4 Embedding Adaptors

Embedding adaptors customize general embeddings for specific domains or tasks:

```mermaid
flowchart LR
    D["Documents"] --> BE["Base Embeddings"]
    BE --> AT["Adaptation Transformation"]
    AT --> AE["Adapted Embeddings"]
    AE --> CDB["Chroma DB"]
    
    Q["Query"] --> QBE["Query Base Embedding"]
    QBE --> QAT["Query Adaptation"]
    QAT --> QAE["Query Adapted Embedding"]
    QAE --> Retrieval["Similarity Search"]
    CDB --> Retrieval
```

Techniques include:
- Fine-tuning embeddings on domain-specific data
- Dimensionality reduction while preserving semantic relationships
- Embedding combination strategies (ensemble methods)
- Task-specific adaptation layers

Sources: content/Advanced Retrieval for AI with Chroma/L6-Embedding Adaptors.ipynb

## 4. Integration Patterns for LLM Applications

```mermaid
flowchart TD
    subgraph "RAG System Architecture"
        Query["User Query"]
        
        subgraph "Advanced Retrieval Layer"
            QP["Query Processing"]
            QE["Query Expansion"]
            VR["Vector Retrieval"]
            RE["Reranking"]
        end
        
        subgraph "Chroma Components"
            Collection["Collections"]
            EmbFunc["Embedding Functions"]
            MetaFilters["Metadata Filters"]
            SimilarityFuncs["Similarity Functions"]
        end
        
        LLM["Large Language Model"]
        Response["Enhanced Response"]
        
        Query --> QP
        QP --> QE
        QE --> VR
        VR --> RE
        RE --> Context["Retrieved Context"]
        
        Collection --> VR
        EmbFunc --> VR
        MetaFilters --> VR
        SimilarityFuncs --> VR
        
        Context --> LLM
        Query --> LLM
        LLM --> Response
    end
```

Sources: content/Advanced Retrieval for AI with Chroma/L1-student.ipynb, content/Advanced Retrieval for AI with Chroma/L3-student.ipynb

### 4.1 LangChain Integration

Chroma integrates with LangChain through:

```python
# Basic integration
from langchain.vectorstores import Chroma

vector_store = Chroma(
    collection_name="documents",
    embedding_function=embedding_function,
    persist_directory="./chroma_db"
)

# Create retriever
retriever = vector_store.as_retriever(
    search_type="mmr",
    search_kwargs={"k": 10, "lambda_mult": 0.5}
)

# Use in RAG chain
from langchain.chains import RetrievalQA

qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=retriever
)
```

For advanced retrieval, custom retrievers can extend LangChain's base classes:

```python
from langchain.retrievers import BaseRetriever

class AdvancedChromaRetriever(BaseRetriever):
    vectorstore: Chroma
    # Custom implementation with query expansion and reranking
```

Sources: content/Advanced Retrieval for AI with Chroma/L3-student.ipynb

## 5. Optimization and Evaluation

### 5.1 Performance Metrics

Key metrics for evaluating retrieval quality:

| Metric | Description | Use Case |
|--------|-------------|----------|
| Precision@k | Proportion of relevant documents in top k results | When quality matters more than quantity |
| Recall@k | Proportion of total relevant documents found in top k | When finding all relevant items is important |
| MRR | Mean Reciprocal Rank (average of 1/rank of first relevant) | When first relevant result matters most |
| NDCG | Normalized Discounted Cumulative Gain | When ranking order matters |

### 5.2 Common Optimization Strategies

```mermaid
flowchart TD
    subgraph "Optimization Areas"
        Emb["Embedding Selection"]
        Chunk["Chunking Strategy"]
        QProc["Query Processing"]
        Params["Retrieval Parameters"]
    end
    
    Emb --> DomainEmb["Domain-specific Embeddings"]
    Emb --> EmbDim["Embedding Dimensionality"]
    
    Chunk --> Size["Chunk Size"]
    Chunk --> Overlap["Chunk Overlap"]
    Chunk --> Semantic["Semantic Chunking"]
    
    QProc --> Expansion["Query Expansion"]
    QProc --> Hybrid["Hybrid Search"]
    
    Params --> K["k Value Selection"]
    Params --> Lambda["MMR Lambda"]
    Params --> Threshold["Score Thresholds"]
```

Sources: content/Advanced Retrieval for AI with Chroma/L3-student.ipynb, content/Advanced Retrieval for AI with Chroma/L5-Cross-encoder re-ranking.ipynb

### 5.3 Common Pitfalls and Solutions

| Pitfall | Description | Solution |
|---------|-------------|----------|
| Embedding model mismatch | Using different models for indexing vs. query | Ensure consistent embedding functions |
| Chunking too large/small | Sub-optimal document segmentation | Experiment with chunk sizes for your domain |
| Retrieval latency | Slow performance with large collections | Use approximate nearest neighbors, optimize k |
| Over-reliance on similarity | Ignoring metadata and structural info | Combine vector search with metadata filters |
| Cold-start problems | New items have no embedding history | Implement content-based initial recommendations |

Sources: content/Advanced Retrieval for AI with Chroma/L1-student.ipynb, content/Advanced Retrieval for AI with Chroma/L3-student.ipynb

## 6. Conclusion and Advanced Applications

Advanced retrieval with Chroma enables sophisticated information access for LLM applications, forming a critical component in high-quality RAG systems. By combining techniques like query expansion, reranking, and embedding adaptation, developers can significantly improve retrieval quality beyond basic vector search.

For integrating these techniques with agent-based systems, see [Functions, Tools and Agents with LangChain](#3.2).

Sources: content/Advanced Retrieval for AI with Chroma/2. 基于嵌入的检索技术概述 Overview of embeddings-based retrieval.ipynb, content/Advanced Retrieval for AI with Chroma/L1-student.ipynb

---

# Page: Evaluating and Debugging Generative AI

# Evaluating and Debugging Generative AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/E & D-2-1.png](figures/E & D-2-1.png)
- [figures/E & D-2-10.png](figures/E & D-2-10.png)
- [figures/E & D-2-11.png](figures/E & D-2-11.png)
- [figures/E & D-2-12.png](figures/E & D-2-12.png)
- [figures/E & D-2-13.png](figures/E & D-2-13.png)
- [figures/E & D-2-2.png](figures/E & D-2-2.png)
- [figures/E & D-2-3.png](figures/E & D-2-3.png)
- [figures/E & D-2-4.png](figures/E & D-2-4.png)
- [figures/E & D-2-5.png](figures/E & D-2-5.png)
- [figures/charts.png](figures/charts.png)
- [figures/compare-method.png](figures/compare-method.png)
- [figures/loss0.png](figures/loss0.png)
- [figures/loss1.png](figures/loss1.png)
- [figures/tiny-generations.png](figures/tiny-generations.png)

</details>



This page covers methodologies, tools, and best practices for systematically evaluating and debugging generative AI models. It addresses the unique challenges posed by these models, including their non-deterministic nature, complex failure modes, and the difficulty of quantifying "good" outputs. For information about fine-tuning and optimizing model parameters, see [Fine-tuning LLMs](#3.7), and for evaluating retrieval-augmented generation systems specifically, see [Building & Evaluating RAG Apps](#3.10).

## Why Evaluation is Challenging for Generative AI

Unlike traditional machine learning models where evaluation metrics like accuracy, precision, and recall are well-established, generative AI presents unique evaluation challenges:

1. **Non-deterministic outputs**: The same prompt can generate different responses
2. **Subjectivity**: Quality assessment often involves subjective human judgment
3. **Multi-dimensional quality**: Outputs must be evaluated across multiple dimensions (accuracy, helpfulness, safety, etc.)
4. **Context-dependency**: Performance varies dramatically based on prompt phrasing and context
5. **Semantic complexity**: Surface-level metrics fail to capture meaning and nuance

```mermaid
flowchart TD
    subgraph "Evaluation Challenges"
        A["Non-deterministic outputs"] --> F["Difficult to assess consistency"]
        B["Subjective assessment"] --> G["Human judgment varies"]
        C["Multi-dimensional quality"] --> H["Trade-offs between metrics"]
        D["Context-dependency"] --> I["Performance varies by prompt"]
        E["Semantic complexity"] --> J["Surface metrics inadequate"]
    end
```

Sources: figures/E & D-2-5.png, figures/E & D-2-3.png

## Evaluation Framework

An effective evaluation framework for generative AI combines automated metrics with human judgment across multiple quality dimensions and test cases.

```mermaid
flowchart TD
    subgraph "Evaluation Framework"
        direction TB
        A["Specify Use Case & Requirements"] --> B["Define Metrics & Benchmarks"]
        B --> C["Create Evaluation Dataset"]
        C --> D["Run Automated Evaluation"]
        D --> E["Conduct Human Evaluation"]
        E --> F["Analyze Results"]
        F --> G["Identify Improvement Areas"]
        G -.-> B
    end
```

### Defining Evaluation Metrics

Evaluation metrics for generative AI typically fall into several categories:

```mermaid
flowchart TD
    subgraph "Evaluation Metrics"
        direction TB
        A["Generative AI Metrics"]
        
        A --> B["Accuracy Metrics"]
        B --> B1["Factual Correctness"]
        B --> B2["Hallucination Detection"]
        
        A --> C["Relevance Metrics"]
        C --> C1["Context Adherence"]
        C --> C2["Query Satisfaction"]
        
        A --> D["Quality Metrics"]
        D --> D1["Coherence"]
        D --> D2["Fluency"]
        D --> D3["Helpfulness"]
        
        A --> E["Safety Metrics"]
        E --> E1["Toxicity Detection"]
        E --> E2["Bias Measurement"]
        
        A --> F["Efficiency Metrics"]
        F --> F1["Latency/Response Time"]
        F --> F2["Token Efficiency"]
    end
```

Sources: figures/E & D-2-4.png, figures/E & D-2-11.png

### Types of Evaluation Methods

For comprehensive assessment, both automated and human evaluations should be employed:

| Method Type | Description | Pros | Cons |
|------------|-------------|------|------|
| **Automated Metrics** | Algorithmic measurement of output quality | Fast, consistent, scalable | Limited in capturing semantic nuance and subjective quality |
| **Human Evaluation** | Direct assessment by human raters | Can assess subjective dimensions, context-awareness | Slow, expensive, potentially inconsistent |
| **LLM-as-Judge** | Using LLMs to evaluate outputs | Scalable, less expensive than humans | May inherit biases, limited in some evaluations |
| **Comparison-Based** | Pairwise comparisons between models/outputs | More reliable than absolute judgments | Requires more evaluations to be comprehensive |
| **Reference-Based** | Comparing outputs to reference answers | Clear benchmarking | Limited by quality of references |

Sources: figures/compare-method.png, figures/E & D-2-1.png

## Creating Effective Evaluation Datasets

A robust evaluation dataset should:

1. Cover diverse use cases and edge cases
2. Include both common and rare scenarios
3. Represent different user types/demographics
4. Include challenging examples that test model limitations

```mermaid
flowchart TD
    subgraph "Evaluation Dataset Construction"
        A["Define Test Cases"] --> B["Collect Real User Data"]
        A --> C["Create Synthetic Test Cases"]
        B --> D["Sample Stratification"]
        C --> D
        D --> E["Create Ground Truth"]
        E --> F["Validate Dataset"]
        F --> G["Final Evaluation Dataset"]
    end
```

Sources: figures/E & D-2-2.png, figures/E & D-2-3.png

## Debugging Generative AI Models

Debugging generative AI requires a systematic approach to identify root causes of issues:

```mermaid
flowchart TD
    subgraph "Debugging Process"
        A["Observe Failure"] --> B["Reproduce Issue"]
        B --> C["Isolate Variables"]
        C --> D["Formulate Hypothesis"]
        D --> E["Test Hypothesis"]
        E --> F["Implement Fix"]
        F --> G["Verify Resolution"]
        G -.-> B
    end
```

### Common Failure Modes and Debugging Techniques

| Failure Mode | Description | Debugging Techniques |
|--------------|-------------|---------------------|
| **Hallucinations** | Model generates false information | Fact-checking against reliable sources, tracing knowledge cutoffs |
| **Prompt Misinterpretation** | Model misunderstands the prompt intent | Analyze embeddings, test alternative phrasings |
| **Context Truncation** | Model fails to use all relevant context | Check token usage, analyze attention patterns |
| **Repetition Loops** | Output contains repetitive content | Adjust sampling parameters, check for pattern triggers |
| **Incoherence** | Output lacks logical flow or consistency | Analyze generation token-by-token, test with simpler prompts |
| **Safety Violations** | Model produces harmful/unsafe content | Analyze against safety benchmarks, test guardrails |

Sources: figures/E & D-2-12.png, figures/E & D-2-13.png

## Tools for Tracking and Visualization

Weights & Biases (W&B) is a popular tool for tracking generative AI experiments and visualizing results.

```mermaid
flowchart LR
    subgraph "W&B Experiment Tracking Workflow"
        A["Experiment Setup"] --> B["Run Tracking"]
        B --> C["Results Logging"]
        C --> D["Visualization"]
        D --> E["Analysis & Comparison"]
        E -.-> A
    end
```

Key features of W&B for generative AI evaluation:

1. **Experiment Tracking**: Log prompts, model parameters, and generated outputs
2. **Metric Visualization**: Track and compare metrics across runs
3. **Output Comparison**: Compare generations from different models side-by-side
4. **Collaboration**: Share results and insights with team members
5. **Integration**: Connects with popular ML frameworks and LLM APIs

Sources: figures/tiny-generations.png, figures/E & D-2-11.png

### Sample W&B Integration

```python
import wandb
from transformers import AutoModelForCausalLM, AutoTokenizer

# Initialize W&B
wandb.init(project="llm-evaluation", name="gpt2-experiment")

# Load model and tokenizer
model = AutoModelForCausalLM.from_pretrained("gpt2")
tokenizer = AutoTokenizer.from_pretrained("gpt2")

# Test prompts
prompts = ["Write a short story about a robot.", "Explain quantum physics."]

for prompt in prompts:
    # Generate text
    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(inputs.input_ids, max_length=100)
    generated_text = tokenizer.decode(outputs[0])
    
    # Log to W&B
    wandb.log({
        "prompt": prompt,
        "generated_text": generated_text,
        "tokens_generated": len(outputs[0]) - len(inputs.input_ids[0]),
        # Add custom metrics here
    })

wandb.finish()
```

## Advanced Evaluation Techniques

### LLM-as-Judge

Using LLMs to evaluate other LLMs has become a popular approach for scaling evaluation:

```mermaid
flowchart TD
    subgraph "LLM-as-Judge Evaluation"
        A["Prompt Generation"] --> B["Model A Output"]
        A --> C["Model B Output"]
        B --> D["Evaluator LLM"]
        C --> D
        D --> E["Scoring & Reasoning"]
        E --> F["Aggregation & Analysis"]
    end
```

### Comparative Analysis

Visualizing differences between model outputs can help identify strengths and weaknesses:

```mermaid
flowchart TD
    subgraph "Comparative Analysis"
        A["Test Prompt"] --> B["Model A"]
        A --> C["Model B"]
        B --> D["Output A"]
        C --> E["Output B"]
        D --> F["Compare"]
        E --> F
        F --> G["Identify Differences"]
        G --> H["Categorize Issues"]
        H --> I["Prioritize Improvements"]
    end
```

Sources: figures/compare-method.png, figures/E & D-2-5.png

## Setting Up Continuous Evaluation

To maintain model quality over time, implement continuous evaluation pipelines:

```mermaid
flowchart LR
    subgraph "Continuous Evaluation Pipeline"
        A["Code Changes"] --> B["Automated Tests"]
        B --> C["Benchmark Evaluation"]
        C --> D["Performance Comparison"]
        D --> E["Decision: Deploy/Refine"]
        E -.-> A
    end
```

Sources: figures/E & D-2-4.png

## Best Practices for Evaluation and Debugging

1. **Start with clear requirements**: Define what "good" looks like for your specific use case
2. **Use diverse evaluation techniques**: Combine automated metrics, human evaluation, and LLM-as-judge approaches
3. **Develop comprehensive test suites**: Cover common cases, edge cases, and known failure modes
4. **Systematically isolate variables**: When debugging, change one element at a time
5. **Keep humans in the loop**: Automated metrics can't replace human judgment for subjective quality assessment
6. **Track experiments rigorously**: Document all experiments, parameters, and results for reproducibility
7. **Compare against baselines**: Always have reference points for comparison
8. **Monitor performance over time**: Implement continuous evaluation to catch regressions

Sources: figures/E & D-2-11.png, figures/E & D-2-12.png

## Conclusion

Effective evaluation and debugging of generative AI requires a multifaceted approach that combines automated metrics, human judgment, and systematic investigation. By implementing robust evaluation frameworks and debugging methodologies, teams can significantly improve the quality, reliability, and safety of their generative AI applications.

For more specific information about evaluating retrieval-based systems, refer to [Building & Evaluating RAG Apps](#3.10), and for optimizing model parameters through fine-tuning, see [Fine-tuning LLMs](#3.7).

---

# Page: Learning Paths and Recommendations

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

# Page: Setting Up Your Environment

# Setting Up Your Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/docs/C0/Anaconda-file-list.png](figures/docs/C0/Anaconda-file-list.png)
- [figures/docs/C0/openai-choose.png](figures/docs/C0/openai-choose.png)
- [figures/docs/C0/openai-get-key.png](figures/docs/C0/openai-get-key.png)

</details>



This page provides instructions for setting up the necessary Python environment, installing dependencies, and configuring API access required to work with the LLM Cookbook materials. A properly configured environment is essential for following along with both the required and elective courses in this repository.

For information about the specific learning materials available, see [LLM Cookbook Overview](#1).

## Environment Setup Overview

The diagram below illustrates the essential components needed for your LLM Cookbook environment:

```mermaid
flowchart TD
    subgraph "Setup Process"
        PYTHON["Python Environment"] -->|"Step 1"| DEPS["Dependencies Installation"]
        DEPS -->|"Step 2"| API["API Configuration"]
        API -->|"Step 3"| TEST["Environment Testing"]
    end
```

## Python Environment Setup

### Installing Anaconda

For managing Python and packages, we recommend using Anaconda:

1. Download and install Anaconda from the [official website](https://www.anaconda.com/download/)
2. Follow the installation instructions for your operating system
3. Verify installation by running `conda --version` in your terminal

### Creating a Conda Environment

Set up a dedicated environment for the LLM Cookbook:

```bash
# Create a new environment with Python 3.9
conda create -n llm-cookbook python=3.9

# Activate the environment
conda activate llm-cookbook
```

Sources: figures/docs/C0/Anaconda-file-list.png

## Installing Required Dependencies

With your environment activated, install the necessary packages:

```bash
# Core LLM and notebook dependencies
pip install openai langchain langchain-openai jupyter

# Data processing and visualization
pip install numpy pandas matplotlib

# Vector storage and embeddings
pip install chromadb sentence-transformers

# Document processing
pip install unstructured pypdf
```

### Key Dependencies

| Category | Package | Purpose |
|----------|---------|---------|
| LLM APIs | openai | Interface with OpenAI models |
| LLM Framework | langchain, langchain-openai | Build LLM applications |
| Interactive Development | jupyter, notebook | Run interactive notebooks |
| Data Processing | numpy, pandas | Data manipulation |
| Visualization | matplotlib | Create charts and plots |
| Vector Database | chromadb | Store and query embeddings |
| Embeddings | sentence-transformers | Generate text embeddings |
| Document Processing | unstructured, pypdf | Process text documents |

## API Configuration

### Setting Up OpenAI API Access

Most materials in the LLM Cookbook require access to OpenAI's models:

1. Create an account at [OpenAI's platform](https://platform.openai.com/)
2. Navigate to the API keys section
3. Generate a new API key
4. Copy your key for the next step

```mermaid
flowchart LR
    subgraph "OpenAI API Setup"
        CREATE["Create Account"] --> NAVIGATE["API Keys Section"]
        NAVIGATE --> GENERATE["Generate Key"]
        GENERATE --> COPY["Copy Key"]
    end
```

Sources: figures/docs/C0/openai-choose.png

### Storing Your API Key

Set up your OpenAI API key as an environment variable:

**Linux/Mac:**
```bash
export OPENAI_API_KEY="your-api-key-here"
```

**Windows (Command Prompt):**
```cmd
set OPENAI_API_KEY=your-api-key-here
```

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="your-api-key-here"
```

To store the key permanently, you can add it to your shell profile or create a `.env` file in your project directory.

## Environment Architecture

The diagram below shows how your local development environment interfaces with external APIs:

```mermaid
flowchart TD
    subgraph "Local Development Environment"
        CONDA["conda:llm-cookbook"] -->|"contains"| PYTHON["Python 3.9"]
        PYTHON -->|"runs"| NOTEBOOKS["Jupyter Notebooks"]
        NOTEBOOKS -->|"import"| OPENAI_LIB["openai"]
        NOTEBOOKS -->|"import"| LANGCHAIN["langchain"]
        NOTEBOOKS -->|"import"| CHROMADB["chromadb"]
        ENV_VARS["Environment Variables"] -->|"contains"| API_KEY["OPENAI_API_KEY"]
        OPENAI_LIB -->|"uses"| API_KEY
        LANGCHAIN -->|"uses"| API_KEY
    end
    
    subgraph "External Services"
        OPENAI_API["OpenAI API Service"]
    end
    
    API_KEY -->|"authenticates"| OPENAI_API
    OPENAI_LIB -->|"calls"| OPENAI_API
    LANGCHAIN -->|"calls"| OPENAI_API
```

## Verifying Your Setup

Run this code snippet to verify your environment setup:

```python
import os
import openai
from langchain.llms import OpenAI

# Check for API key
if "OPENAI_API_KEY" not in os.environ:
    raise ValueError("OPENAI_API_KEY not found in environment variables")

# Test direct OpenAI API access
client = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"])
try:
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Test: Say hello!"}
        ]
    )
    print("OpenAI API Test:", response.choices[0].message.content)
    
    # Test LangChain integration
    llm = OpenAI(temperature=0)
    result = llm.predict("Say hello!")
    print("LangChain Test:", result)
    
    print("Environment setup successful!")
except Exception as e:
    print(f"Error testing API: {e}")
```

## Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| Missing API key error | Ensure you've set the OPENAI_API_KEY environment variable |
| ImportError | Verify you've activated the conda environment and installed all packages |
| API rate limit errors | Check your OpenAI usage tier and limits |
| SSL certificate errors | Update Python and OpenSSL on your system |
| Version conflicts | Create a fresh conda environment and reinstall packages |

## Next Steps

Now that your environment is set up, you're ready to begin exploring the LLM Cookbook materials:

- Start with [Prompt Engineering for Developers](#2.1) to learn the fundamentals
- Continue to [Building Systems with ChatGPT API](#2.2) for implementation details
- Explore [LangChain for LLM Application Development](#2.3) to build applications

For a complete learning path, see [Learning Paths and Recommendations](#4).

---

# Page: Contributing to the Project

# Contributing to the Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides guidelines for contributors who want to help translate, adapt, or expand the LLM Cookbook materials. For information about how to set up your environment to use the course materials, see [Setting Up Your Environment](#5).

## Table of Contents

- [Overview](#overview)
- [Ways to Contribute](#ways-to-contribute)
- [Contribution Workflow](#contribution-workflow)
- [Content Guidelines](#content-guidelines)
- [Translation Guidelines](#translation-guidelines)
- [Code and Technical Standards](#code-and-technical-standards)
- [Community and Communication](#community-and-communication)

## Overview

The LLM Cookbook project aims to provide a comprehensive set of learning materials for Chinese developers interested in Large Language Models. Contributions help expand the project's scope, improve its quality, and keep content up-to-date with the rapidly evolving field of LLMs.

Sources: [README.md:5-11]()

## Ways to Contribute

There are several ways you can contribute to the LLM Cookbook:

1. **Course translation and adaptation**: Translate and adapt Andrew Ng's LLM courses that aren't yet covered
2. **Content improvement**: Enhance existing materials with better explanations or examples
3. **Code examples**: Provide alternative implementations or fix issues in notebook examples
4. **Documentation**: Improve documentation, fix typos, or clarify instructions
5. **Bug fixes**: Fix issues in the course notebooks or documentation

Sources: [README.md:11-11](), [README.md:19-25]()

## Contribution Workflow

The diagram below illustrates the standard workflow for contributing to the LLM Cookbook project:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone to Local Machine"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Test Changes"]
    E --> F["Commit Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["Address Review Feedback"]
    I --> J["PR Merged"]
    
    style A stroke-width:2px
    style J stroke-width:2px
```

### Detailed Steps:

1. **Fork the repository**: Create your own copy of the repository on GitHub
2. **Clone to local machine**: Download your fork to your local development environment
3. **Create a feature branch**: Create a new branch for your specific contribution
4. **Make changes**: Implement your contribution following the guidelines in this document
5. **Test changes**: Ensure your changes work correctly and do not break existing functionality
6. **Commit and push**: Push your changes to your forked repository
7. **Create a pull request**: Submit your changes for review
8. **Address feedback**: Respond to review comments and make necessary changes
9. **PR merged**: Once approved, your contribution will be merged into the main project

Sources: [README.md:11-11]()

## Project Structure

Understanding the project structure will help you locate where your contributions should be placed:

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["llm-cookbook"]
        Root --> Content["content/"]
        Root --> Docs["docs/"]
        Root --> Figures["figures/"]
        
        Content --> Required["required_courses/"]
        Content --> Elective["elective_courses/"]
        
        Required --> PE["prompt_engineering/"]
        Required --> CS["chatgpt_api_systems/"]
        Required --> LC["langchain_intro/"]
        Required --> LCD["langchain_chat_data/"]
        
        Elective --> AP["advanced_prompting/"]
        Elective --> Agents["agents_tools/"]
        Elective --> RAG["rag_techniques/"]
        Elective --> Other["other_courses/"]
    end
    
    subgraph "File Types"
        NB["Jupyter Notebooks (.ipynb)"]
        MD["Documentation (.md)"]
        IMG["Images (.jpg, .png)"]
    end
```

### Key Directories:

- **content/**: Contains the Jupyter notebooks with executable code examples
  - Most active development happens here
  - Organized by course categories and topics
- **docs/**: Contains Markdown files optimized for online reading
  - Used primarily for required courses
- **figures/**: Contains images and diagrams used in documentation

Sources: [README.md:74-80]()

## Content Guidelines

When contributing new content or adapting existing courses, follow these guidelines:

1. **Follow existing course structure**: Maintain consistency with the existing course format
2. **Bilingual content**: Provide both Chinese and English content where possible
3. **Practical examples**: Include working code examples that run in Jupyter notebooks
4. **Clear explanations**: Explanations should be concise and beginner-friendly
5. **Reference original material**: Properly cite the original source material

For new course contributions, examine the existing courses in the repository to understand the expected format and structure.

Sources: [README.md:36-62]()

## Translation Guidelines

When translating course materials, keep these principles in mind:

1. **Maintain technical accuracy**: Ensure technical terms are correctly translated
2. **Cultural adaptation**: Adapt examples to be relevant to Chinese developers where appropriate
3. **Consistent terminology**: Use consistent translations for technical terms throughout the project
4. **Preserve code examples**: Keep code examples functional after translation
5. **Test all examples**: Verify that translated code examples run correctly

The table below shows examples of consistent terminology translation:

| English Term | Chinese Translation |
|--------------|---------------------|
| Prompt Engineering | 提示工程 |
| Fine-tuning | 微调 |
| Retrieval Augmented Generation | 检索增强生成 |
| Chain-of-Thought | 思维链 |
| Vector Database | 向量数据库 |

Sources: [README.md:25-25](), [README.md:47-62]()

## Code and Technical Standards

When contributing code examples or technical content:

1. **Python compatibility**: Code should be compatible with Python 3.8+
2. **Notebook format**: Use Jupyter Notebooks for interactive examples
3. **Dependencies**: Document all required dependencies
4. **API keys**: Use placeholders for API keys, never commit actual keys
5. **Code comments**: Include bilingual comments for complex code sections
6. **Error handling**: Include proper error handling in code examples

Sources: [README.md:38-44]()

## Community and Communication

### Core Team Structure

The LLM Cookbook is maintained by a team of contributors from Datawhale and the broader community:

```mermaid
graph TD
    subgraph "Project Leadership"
        PL["Project Leads"]
        PF["Project Founders"]
    end
    
    subgraph "Content Creation"
        EC["Education Content Creators"]
        TC["Technical Content Creators"]
        TR["Translators"]
    end
    
    subgraph "Technical Support"
        TechS["Technical Support"]
    end
    
    PL --- EC
    PL --- TC
    PF --- PL
    EC --- TR
    TC --- TechS
```

### Getting Help

If you need assistance with your contribution:

1. **Open an issue**: For questions or problems with the repository
2. **Contact Datawhale**: Through their official channels for broader questions
3. **Review existing PRs**: See examples of successful contributions

Sources: [README.md:84-113](), [README.md:135-140]()

## Recognition for Contributors

All contributors to the LLM Cookbook are recognized in the project's README.md. Your contribution, once merged, will be acknowledged and your GitHub profile will be added to the contributors list.

Sources: [README.md:84-127]()

## License Information

All contributions to the LLM Cookbook must comply with the CC BY-NC-SA 4.0 license. By submitting a contribution, you agree that your work will be released under this license.

Sources: [README.md:142-143]()