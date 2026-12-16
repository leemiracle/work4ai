# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the Anthropic courses repository, a comprehensive educational resource designed to teach effective usage of Claude AI models. The repository contains a structured curriculum that progresses from fundamental API knowledge to advanced applications and evaluation techniques.

For detailed information about course structure and recommended learning path, see [Course Structure](#1.1). For setup instructions and technical requirements, see [Getting Started](#1.2).

## Purpose and Scope

The Anthropic courses repository serves as a comprehensive educational resource for developers, data scientists, and AI practitioners who want to build effective applications with Claude. The curriculum covers everything from basic API interactions to sophisticated prompt engineering techniques, real-world applications, systematic evaluation methods, and tool integration.

These educational materials are designed to provide both theoretical understanding and practical implementation knowledge, enabling users to effectively leverage Claude's capabilities across various use cases.

Sources: [README.md:1-9]()

## Course Offerings

The repository currently contains five courses that build upon each other in a logical progression:

1. **Anthropic API Fundamentals** - Core knowledge about using the Claude SDK, API authentication, model parameters, multimodal prompting, and response streaming
2. **Prompt Engineering Interactive Tutorial** - Comprehensive guide to key prompting techniques through step-by-step lessons
3. **Real World Prompting** - Application of prompting techniques to complex, real-world scenarios
4. **Prompt Evaluations** - Methods for systematically measuring and improving prompt quality
5. **Tool Use** - Implementation of Claude's tool-using capabilities in practical workflows

The courses emphasize practical learning with examples often using Claude 3 Haiku (the lowest-cost model) to minimize expenses for users following along with the exercises, though any Claude model can be used.

Sources: [README.md:3-11]()

## Educational Architecture

```mermaid
graph TD
    subgraph "Repository_Structure"
        repo["anthropics/courses Repository"]
        api["API_Fundamentals"]
        prompt_eng["Prompt_Engineering_Tutorial"]
        real_world["Real_World_Prompting"]
        evaluations["Prompt_Evaluations"]
        tools["Tool_Use"]
        
        repo --> api
        repo --> prompt_eng
        repo --> real_world
        repo --> evaluations
        repo --> tools
    end
    
    subgraph "Knowledge_Progression"
        foundation["Technical Foundation"]
        techniques["Prompting Techniques"]
        applications["Real-World Applications"]
        quality["Quality Assurance"]
        extension["Extended Capabilities"]
        
        foundation --> techniques
        techniques --> applications
        applications --> quality
        quality --> extension
    end
    
    api --> foundation
    prompt_eng --> techniques
    real_world --> applications
    evaluations --> quality
    tools --> extension
```
**Educational Architecture and Knowledge Flow**

Sources: [README.md:3-9]()

## Core Capabilities and Skills

The educational content is structured to develop several key capability areas required for effective Claude implementation:

```mermaid
flowchart LR
    subgraph "Claude_Developer_Skills"
        A["Technical Integration"] --> B["Interface with Claude API"]
        A --> C["Handle multimodal inputs"]
        A --> D["Manage response streaming"]
        
        E["Prompt Design"] --> F["Structure effective prompts"]
        E --> G["Apply specialized techniques"]
        E --> H["Control output formatting"]
        
        I["Solution Architecture"] --> J["Develop multi-step workflows"]
        I --> K["Implement complex applications"]
        I --> L["Integrate external tools"]
        
        M["Quality Control"] --> N["Evaluate prompt effectiveness"]
        M --> O["Measure output quality"]
        M --> P["Refine prompting strategy"]
    end
```
**Core Skills Developed Through Curriculum**

Sources: [README.md:3-9]()

## Repository Organization

The repository is organized with each course in its own directory, containing lesson materials, examples, and exercises. The structure prioritizes a logical learning progression while keeping each course self-contained for focused study.

| Course Directory | Primary Content | Target Skills |
|-----------------|-----------------|---------------|
| `anthropic_api_fundamentals/` | SDK usage, authentication, parameters | Technical integration |
| `prompt_engineering_interactive_tutorial/` | Step-by-step lessons on techniques | Prompt design principles |
| `real_world_prompting/` | Case studies, complex examples | Application development |
| `prompt_evaluations/` | Evaluation frameworks, metrics | Quality assurance |
| `tool_use/` | Function calling, tool integration | Extended capabilities |

Sources: [README.md:5-9]()

## Technical Prerequisites

While the courses are designed to be accessible, users will benefit from:

- Basic programming knowledge (particularly Python)
- Familiarity with API concepts
- Access to an Anthropic API key
- Appropriate development environment

The courses often use Claude 3 Haiku for examples to minimize API costs, though any Claude model can be substituted based on user preference and requirements.

Sources: [README.md:11]()

## Related Resources

The repository includes links to platform-specific versions of certain courses:
- AWS Workshop version of the Prompt Engineering Interactive Tutorial
- Google Vertex version of Real World Prompting

These platform-specific variants provide tailored guidance for implementing Claude solutions in particular cloud environments.

Sources: [README.md:6-7]()

---

# Page: Course Structure

# Course Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [anthropic_api_fundamentals/README.md](anthropic_api_fundamentals/README.md)
- [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb](prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb)
- [prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb](prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb)
- [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb](prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb)
- [prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb](prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb)
- [prompt_evaluations/README.md](prompt_evaluations/README.md)
- [real_world_prompting/README.md](real_world_prompting/README.md)

</details>



This page provides an overview of the Anthropic courses repository structure, explaining how the different courses relate to each other and the recommended learning path. For specific information about getting started with the tutorials, see [Getting Started](#1.2).

## Purpose of the Courses

The Anthropic courses repository contains five educational courses designed to help developers effectively work with Claude models. Each course focuses on different aspects of leveraging Claude's capabilities, from basic API usage to advanced techniques like prompt evaluations and tool use. Together, they form a comprehensive learning path for mastering Claude integration.

Sources: [README.md:1-11]()

## Course Progression and Recommended Order

The courses are designed to build upon each other, with later courses assuming knowledge from earlier ones. The recommended completion order is:

```mermaid
flowchart TD
    A["1. Anthropic API fundamentals"] --> B["2. Prompt engineering interactive tutorial"]
    B --> C["3. Real world prompting"]
    C --> D["4. Prompt evaluations"]
    D --> E["5. Tool use"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

**Diagram: Course Progression Flow**

Sources: [README.md:3-9]()

## Overview of Each Course

### 1. Anthropic API Fundamentals

This introductory course teaches the essentials of working with the Claude SDK and API. It covers all the technical foundations needed to make API calls to Claude models.

```mermaid
flowchart TD
    API["Anthropic API fundamentals"] --> A1["Getting an API key"]
    API --> A2["Messages format"]
    API --> A3["Model comparison"]
    API --> A4["Parameters"]
    API --> A5["Streaming responses"]
    API --> A6["Vision capabilities"]
    
    style API stroke-width:2px
```

**Diagram: API Fundamentals Content Structure**

This course includes notebook tutorials covering:
- Setting up with an API key and making basic requests
- Working with the messages format
- Comparing capabilities across the Claude model family
- Understanding and using model parameters
- Implementing streaming responses
- Working with vision capabilities for multimodal inputs

Sources: [anthropic_api_fundamentals/README.md:1-9]()

### 2. Prompt Engineering Interactive Tutorial

This comprehensive tutorial provides step-by-step guidance on key prompting techniques to effectively communicate with Claude models.

```mermaid
flowchart TD
    PE["Prompt engineering tutorial"] --> B1["Basic prompt structure"]
    PE --> B2["Clear instructions"]
    PE --> B3["Role prompting"]
    PE --> B4["Data & instruction separation"]
    PE --> B5["Output formatting"]
    PE --> B6["Step-by-step thinking"]
    PE --> B7["Few-shot learning"]
    PE --> B8["Avoiding hallucinations"]
    PE --> B9["Complex prompts"]
    PE --> B10["Prompt chaining"]
    
    style PE stroke-width:2px
```

**Diagram: Prompt Engineering Techniques Taxonomy**

The tutorial introduces fundamental prompt engineering concepts and progressively builds toward more advanced techniques. This course is a prerequisite for the more applied "Real world prompting" course.

An AWS Workshop version of this tutorial is also available.

Sources: [README.md:6]()

### 3. Real World Prompting

This course applies the techniques learned in the prompt engineering tutorial to complex, real-world scenarios. It's designed for developers who have already completed the prompt engineering tutorial.

```mermaid
flowchart TD
    RWP["Real world prompting"] --> C1["Prompting recap"]
    RWP --> C2["Medical prompt walkthrough"]
    RWP --> C3["Prompt engineering process"]
    RWP --> C4["Call summarizer walkthrough"]
    RWP --> C5["Customer support bot walkthrough"]
    
    style RWP stroke-width:2px
```

**Diagram: Real World Prompting Course Structure**

The course consists of five lessons:
- A recap of prompting techniques
- Medical prompt walkthrough
- Prompt engineering process methodology
- Call summarizing prompt walkthrough
- Customer support bot prompt walkthrough

A Google Vertex version is also available.

Sources: [real_world_prompting/README.md:1-12](), [README.md:7]()

### 4. Prompt Evaluations

This course focuses on implementing systematic evaluation methods for measuring prompt quality and effectiveness.

```mermaid
flowchart TD
    PE["Prompt evaluations"] --> D1["Evaluations 101"]
    PE --> D2["Human-graded evals with Workbench"]
    PE --> D3["Simple code-graded evals"]
    PE --> D4["Classification eval"]
    PE --> D5["Promptfoo introduction"]
    PE --> D6["Classification evals with promptfoo"]
    PE --> D7["Custom graders with promptfoo"]
    PE --> D8["Model-graded evals with promptfoo"]
    PE --> D9["Custom model-graded evals with promptfoo"]
    
    style PE stroke-width:2px
```

**Diagram: Prompt Evaluations Course Structure**

This comprehensive course covers various evaluation methodologies across nine lessons:
- Introduction to evaluations
- Human-graded evaluations using Anthropic's Workbench
- Writing simple code-graded evaluations
- Creating classification evaluations
- Using promptfoo for evaluations
- Implementing classification evaluations with promptfoo
- Building custom graders with promptfoo
- Developing model-graded evaluations with promptfoo
- Creating custom model-graded evaluations with promptfoo

Sources: [prompt_evaluations/README.md:1-14](), [README.md:8]()

### 5. Tool Use

The final course in the progression teaches developers how to implement tool use with Claude, allowing the model to interact with external systems and APIs.

While specific details about this course's structure aren't provided in the available files, it likely covers topics such as:
- Introduction to tool use with Claude
- Implementing tool interfaces
- Tool definitions and schemas
- Complex workflows with tools
- Best practices and case studies

Sources: [README.md:9]()

## Evaluation Methods Taxonomy

The Prompt Evaluations course deserves special attention as it introduces different evaluation methodologies that are critical for production systems:

```mermaid
flowchart TD
    A["Evaluation Approaches"] --> B["Human-graded"]
    A --> C["Code-graded"]
    A --> D["Model-graded"]
    
    B --> B1["Anthropic Workbench"]
    
    C --> C1["Basic Code Graders"]
    C --> C2["Classification Evals"]
    C --> C3["Promptfoo Code Graders"]
    
    D --> D1["Promptfoo Model Graders"]
    D --> D2["Custom Model Graders"]
    
    subgraph "Promptfoo Integration"
        C3
        D1
        D2
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

**Diagram: Evaluation Methods Taxonomy**

The prompt evaluations course introduces three main approaches:
1. Human-graded evaluations: Direct human judgment of model outputs
2. Code-graded evaluations: Automated evaluation using code
3. Model-graded evaluations: Using LLMs to evaluate the outputs of other LLMs

Sources: [prompt_evaluations/README.md:1-14](), [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:1-30]()

## Skills Development Progression

The courses are designed to build a progressive skill set, with each course contributing to a different aspect of working with Claude models:

```mermaid
flowchart LR
    A["Anthropic Courses"] --> B["API Fundamentals"]
    A --> C["Prompt Engineering"]
    A --> D["Real World Prompting"]
    A --> E["Prompt Evaluations"]
    A --> F["Tool Use"]
    
    B --> |"Technical Foundation"| G["Development Process"]
    C --> |"Design Patterns"| G
    D --> |"Application Examples"| G
    E --> |"Quality Assurance"| G
    F --> |"Extended Capabilities"| G
    
    G --> H["Functional Claude Applications"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
```

**Diagram: Skills Development Progression**

This structure shows how the different courses contribute to a complete development process:
- API Fundamentals provides the technical foundation
- Prompt Engineering teaches the design patterns
- Real World Prompting offers practical application examples
- Prompt Evaluations enables quality assurance
- Tool Use extends Claude's capabilities through external integrations

Together, these skills enable developers to build robust, production-ready applications with Claude.

Sources: [README.md:1-11]()

## Note on Model Usage

All courses primarily use Claude 3 Haiku to keep API costs down for students. However, users are free to use other Claude models if they prefer.

Sources: [README.md:11]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb)

</details>



This guide will help you set up your environment and begin working with the Anthropic courses repository. By following these instructions, you'll be ready to start learning how to effectively use Claude models through our structured curriculum.

For information about the overall course structure and recommended learning path, see [Course Structure](#1.1).

## Prerequisites

Before beginning the tutorials, you'll need:

- Python 3.8+ installed on your system
- A code editor or IDE for working with Jupyter notebooks
- An Anthropic API key (instructions below)
- Basic familiarity with Python programming

## Repository Setup

### Clone the Repository

First, clone the courses repository to your local machine:

```bash
git clone https://github.com/anthropics/courses.git
cd courses
```

### Repository Structure

The repository is organized into five main course directories, each containing tutorial materials and examples:

```mermaid
graph TD
    A["anthropics/courses"] --> B["anthropic_api_fundamentals"]
    A --> C["prompt_engineering_interactive_tutorial"]
    A --> D["real_world_prompting"]
    A --> E["prompt_evaluations"]
    A --> F["tool_use"]
    
    subgraph "Tutorial Contents"
        B --> B1["Notebooks"]
        B --> B2["Examples"]
        B --> B3["README.md"]
        
        C --> C1["Notebooks"]
        C --> C2["Examples"]
        C --> C3["README.md"]
        
        D --> D1["Notebooks"]
        D --> D2["Examples"] 
        D --> D3["README.md"]
        
        E --> E1["Notebooks"]
        E --> E2["Examples"]
        E --> E3["README.md"]
        
        F --> F1["Notebooks"]
        F --> F2["Examples"]
        F --> F3["README.md"]
    end
```

Sources: [README.md:1-11]()

## Environment Setup

### Install Required Dependencies

Each course may have specific dependencies, but all courses require the Anthropic Python SDK. Install it using pip:

```bash
pip install anthropic
```

For the individual course requirements, refer to the README.md file in each course directory.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:29-31]()

## Obtaining an API Key

You'll need an Anthropic API key to interact with Claude models. If you don't have one already:

1. Sign up at the [Anthropic Console](https://console.anthropic.com/)
2. Create a new API key from your account dashboard
3. Copy your API key for use in the tutorials

If you're unable to obtain an API key, you can still view the static tutorial answer key linked in some of the course materials.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:7-9]()

## Configuring Your Environment

Once you have your API key, you'll need to configure it in your tutorial environment:

```mermaid
graph TD
    A["Set API Key Variable"] --> B["Import Anthropic SDK"]
    B --> C["Create Anthropic Client"]
    C --> D["Define Helper Functions"]
    D --> E["Run Tutorial Code"]
    
    subgraph "Code Setup"
        A1["API_KEY = 'your_api_key_here'"]
        A2["MODEL_NAME = 'claude-3-haiku-20240307'"]
        B1["import anthropic"]
        C1["client = anthropic.Anthropic(api_key=API_KEY)"]
        D1["def get_completion(prompt):..."]
    end
```

In each notebook, you'll typically need to:

1. Set your API key and model name variables
2. Store these variables for use across notebooks (using `%store` magic command)
3. Create an Anthropic client using your API key
4. Define helper functions for interacting with Claude

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:41-53](), [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:87-100]()

### Sample API Key Configuration

Here's how you typically set up your API key and model name in the notebooks:

```python
API_KEY = "your_api_key_here"
MODEL_NAME = "claude-3-haiku-20240307"

# Stores variables for use across notebooks
%store API_KEY
%store MODEL_NAME
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:46-51]()

## Running the Tutorials

Each course consists of Jupyter notebooks that guide you through concepts and provide interactive examples.

### Working with Notebooks

1. Navigate to the course directory you want to start with
2. Open the notebooks in order, starting with introductory materials
3. Run cells sequentially (using Shift+Enter) to execute code and see results
4. Follow the instructions and experiment with the examples provided

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:57-58](), [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:68-73]()

### Typical Interaction Pattern

The tutorials follow a consistent pattern for interacting with Claude:

```mermaid
graph LR
    A["User Input"] --> B["Anthropic Client"]
    B --> C["Claude API"]
    C --> D["Claude Model"]
    D --> E["Model Response"]
    E --> F["Response Processing"]
    F --> G["Output Display"]
    
    subgraph "Code Workflow"
        A1["prompt = 'Hello, Claude!'"]
        B1["client.messages.create()"]
        E1["message.content[0].text"]
        G1["print(get_completion(prompt))"]
    end
```

Most tutorials provide a `get_completion()` helper function that handles the API interaction, allowing you to focus on writing and refining prompts.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:87-100](), [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:118-122]()

## Course Progression

The courses in this repository are designed to be completed in the following order:

| Course | Description | Key Topics |
|--------|-------------|------------|
| 1. API Fundamentals | Essentials of working with the Claude SDK | API keys, model parameters, multimodal prompts, streaming |
| 2. Prompt Engineering Tutorial | Comprehensive guide to key prompting techniques | Basic structure, instructions, role prompting, output formatting |
| 3. Real World Prompting | Complex, real-world prompt examples | Complete prompt solutions for practical applications |
| 4. Prompt Evaluations | Writing production prompt evaluations | Measuring and ensuring prompt quality |
| 5. Tool Use | Implementing tool use with Claude | Enhancing workflows with external tools |

**Note:** The courses typically use Claude 3 Haiku to keep API costs down for students. You can use other Claude models if preferred.

Sources: [README.md:3-11]()

## Model Information

The tutorials default to using Claude 3 Haiku with temperature 0 for more deterministic results. This configuration is ideal for learning as it provides consistent outputs. All prompt engineering techniques covered in the courses also apply to other Claude models.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:68-69]()

## Troubleshooting Tips

If you encounter issues:

- Verify your API key is correct and has not expired
- Ensure you've installed all required dependencies
- Check that you're running notebook cells in sequential order
- If a model seems unresponsive, you may have exceeded rate limits or your account quota

## Next Steps

After setting up your environment, start with the first recommended course, [API Fundamentals](#2). This will provide the essential knowledge needed to work with Claude effectively before moving on to more advanced topics.

---

# Page: API Fundamentals

# API Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [anthropic_api_fundamentals/README.md](anthropic_api_fundamentals/README.md)
- [real_world_prompting/README.md](real_world_prompting/README.md)

</details>



## Purpose and Scope

API Fundamentals covers the essential technical aspects of working with Claude models via the Anthropic API and SDK. This documentation serves as the foundational knowledge for interacting with Claude programmatically, covering authentication, message structure, model selection, parameter configuration, streaming capabilities, and vision functionality.

This is the recommended first course in the Anthropic educational curriculum before proceeding to more advanced topics like prompt engineering techniques. For information about specific prompt engineering methods, see [Prompt Engineering Techniques](#3).

Sources: [README.md:3-5](), [anthropic_api_fundamentals/README.md:1-9]()

## API Components Overview

```mermaid
graph TD
    subgraph "API_Fundamentals"
        A["Authentication"] 
        B["Messages_Format"]
        C["Model_Selection"]
        D["Parameter_Settings"]
        E["Streaming"]
        F["Vision_Capabilities"]
    end

    subgraph "Client_Side"
        G["API_Key"]
        H["Request_Construction"]
        I["Response_Handling"]
    end

    subgraph "Claude_Models"
        J["Claude_3_Opus"]
        K["Claude_3_Sonnet"]
        L["Claude_3_Haiku"]
    end

    G --> A
    H --> B
    H --> C
    H --> D
    I --> E
    I --> F

    A --> J
    A --> K
    A --> L
    
    B --> J
    B --> K
    B --> L
    
    C --> |"selects"| J
    C --> |"selects"| K
    C --> |"selects"| L
    
    D --> J
    D --> K
    D --> L
    
    E <--> J
    E <--> K
    E <--> L
    
    F --> J
    F --> K
    F --> L
```

The diagram above illustrates the main components of the Anthropic API covered in the API Fundamentals course and how they interact with Claude models.

Sources: [anthropic_api_fundamentals/README.md:2-9]()

## Authentication and Setup

Authentication with the Anthropic API requires an API key that must be properly configured for use with the SDK. The API key serves as the credential for all requests to Claude models.

### Getting Started Flow

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant A as "Anthropic_Console"
    participant S as "SDK_Configuration"
    participant C as "Claude_API"
    
    D->>A: Sign up/Login
    A->>D: Create API key
    D->>S: Configure API key
    Note over S: Environment variable or<br/>direct configuration
    S->>C: Authenticate requests
    C->>D: Return authentication status
```

This sequence diagram shows the process for setting up authentication with the Anthropic API.

For detailed instructions on obtaining an API key and setting up the SDK, see [Authentication and Setup](#2.1).

Sources: [anthropic_api_fundamentals/README.md:4]()

## Messages Format

The Messages API is the standard way to interact with Claude models, providing a structured format for conversations.

### Messages Format Structure

```mermaid
graph TD
    A["Messages_Request"] --> B["system"]
    A --> C["messages[]"]
    
    C --> D["role: user/assistant"]
    C --> E["content[]"]
    
    E --> F["type: text"]
    E --> G["text: string"]
    
    E --> H["type: image"]
    H --> I["source: object"]
    
    A --> J["max_tokens: number"]
    A --> K["temperature: number"]
    A --> L["other_parameters"]
    
    M["Messages_Response"] --> N["content[]"]
    M --> O["model: string"]
    M --> P["stop_reason: string"]
    M --> Q["usage: object"]
```

This diagram illustrates the structure of requests and responses using the Messages format.

### Example Message Structure

| Component | Description | Example |
|-----------|-------------|---------|
| `system` | Optional system prompt that sets context | "You are a helpful AI assistant." |
| `messages` | Array of message objects in the conversation | `[{role: "user", content: [{type: "text", text: "Hello"}]}]` |
| `max_tokens` | Maximum number of tokens in the response | 1024 |
| `temperature` | Randomness parameter (0.0-1.0) | 0.7 |

Sources: [anthropic_api_fundamentals/README.md:5]()

## Models and Capabilities

The Claude model family includes different versions with varying capabilities, performance characteristics, and pricing.

### Claude Model Comparison

| Model | Speed | Reasoning | Context Length | Cost | Use Case |
|-------|-------|-----------|---------------|------|----------|
| Claude 3 Opus | Slower | Most capable | 200K tokens | Higher | Complex reasoning, expert tasks |
| Claude 3 Sonnet | Balanced | Strong capabilities | 200K tokens | Medium | General purpose tasks |
| Claude 3 Haiku | Fastest | Good capabilities | 200K tokens | Lower | Quick responses, simpler tasks |

Note: The course examples often use Claude 3 Haiku to keep API costs down for students, but you can substitute other Claude models as needed.

For an in-depth comparison of model capabilities and performance, see [Models and Capabilities](#2.2).

Sources: [README.md:11](), [anthropic_api_fundamentals/README.md:6]()

## Parameter Settings

Claude API requests support various parameters that control the model's behavior and output.

### Key Parameters

```mermaid
graph LR
    A["Claude_API_Parameters"] --> B["temperature"]
    A --> C["max_tokens"]
    A --> D["top_p"]
    A --> E["top_k"]
    A --> F["stop_sequences"]
    
    B --> B1["Controls randomness<br/>(0.0-1.0)"]
    C --> C1["Maximum response<br/>length"]
    D --> D1["Nucleus sampling<br/>threshold"]
    E --> E1["Number of most likely<br/>tokens to consider"]
    F --> F1["Sequences that stop<br/>generation"]
```

This diagram shows the key parameters available when making requests to the Claude API.

### Parameter Impact on Responses

| Parameter | Low Value Effect | High Value Effect | Default |
|-----------|------------------|-------------------|---------|
| `temperature` | Deterministic, focused | Random, creative | 0.7 |
| `max_tokens` | Short responses | Long responses (if needed) | 1024 |
| `top_p` | Consider fewer options | Consider more options | 0.9 |
| `top_k` | Limited vocabulary | Broader vocabulary | 40 |

Sources: [anthropic_api_fundamentals/README.md:7]()

## Streaming Responses

Streaming allows the API to return portions of the response as they are generated, rather than waiting for the complete response.

### Streaming Flow

```mermaid
sequenceDiagram
    participant C as "Client"
    participant A as "Anthropic_API"
    participant M as "Claude_Model"
    
    C->>A: Request with streaming=true
    A->>M: Process request
    loop Token Generation
        M->>A: Generate token
        A->>C: Stream token
        Note over C: Update UI progressively
    end
    A->>C: Send completion signal
```

This sequence diagram illustrates how streaming responses work with the Claude API.

### Streaming Benefits
- Faster perceived response time for users
- Ability to display responses incrementally
- Better user experience for long responses
- Potential for early stopping or redirection

Sources: [anthropic_api_fundamentals/README.md:8]()

## Vision Capabilities

Claude models support multimodal inputs, allowing you to send both text and images in your requests.

### Vision Request Structure

```mermaid
graph TD
    A["Vision_Request"] --> B["system: string"]
    A --> C["messages[]"]
    
    C --> D["role: user"]
    C --> E["content[]"]
    
    E --> F["type: text"]
    E --> G["type: image"]
    
    G --> H["source: object"]
    H --> I["type: base64"]
    H --> J["media_type: image/jpeg|png"]
    H --> K["data: base64_string"]
```

This diagram shows the structure of a vision request to the Claude API.

### Vision Use Cases
- Image analysis and description
- Text extraction from images
- Chart and diagram interpretation
- Visual reasoning tasks
- Document analysis with visual elements

For more detailed information about using vision capabilities, see [Vision Capabilities](#2.3).

Sources: [anthropic_api_fundamentals/README.md:9]()

## Complete API Request-Response Flow

```mermaid
flowchart TD
    A["Client_Application"] -->|"1. Construct Request"| B["Request_Object"]
    
    subgraph "Request_Components"
        B -->|"includes"| C["API_Key"]
        B -->|"includes"| D["Model_Selection"]
        B -->|"includes"| E["Messages_Format"]
        B -->|"includes"| F["Parameters"]
        B -->|"optional"| G["Images"]
        B -->|"optional"| H["Streaming=true"]
    end
    
    B -->|"2. Send Request"| I["Anthropic_API"]
    
    I -->|"3. Process"| J["Claude_Models"]
    
    J -->|"4. Generate Response"| K["Response_Object"]
    
    subgraph "Response_Components"
        K -->|"includes"| L["Generated_Text"]
        K -->|"includes"| M["Usage_Information"]
        K -->|"includes"| N["Model_Name"]
        K -->|"includes"| O["Stop_Reason"]
    end
    
    K -->|"5. Return Response"| P["Streaming_Handler"]
    K -->|"5. Return Response"| Q["Complete_Response"]
    
    P -->|"6a. Process Chunks"| A
    Q -->|"6b. Process Full Response"| A
```

This flowchart illustrates the complete process of making a request to the Claude API and processing the response, showing both streaming and non-streaming paths.

Sources: [anthropic_api_fundamentals/README.md:2-9]()

## Relation to Other Courses

The API Fundamentals course provides the technical foundation for interacting with Claude models. This knowledge is essential for effectively implementing the techniques covered in subsequent courses:

1. **API Fundamentals** (current): Technical foundation for Claude API interaction
2. [Prompt Engineering Interactive Tutorial](#3): Techniques for effective prompts 
3. [Real World Prompting](#5): Application of prompting in complex scenarios
4. [Prompt Evaluations](#4): Methods for measuring prompt quality
5. [Tool Use](#6): Implementing external tool capabilities with Claude

Understanding the API fundamentals is crucial for successfully applying the more advanced concepts in subsequent courses.

Sources: [README.md:3-9]()

---

# Page: Authentication and Setup

# Authentication and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [anthropic_api_fundamentals/README.md](anthropic_api_fundamentals/README.md)
- [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb)
- [real_world_prompting/README.md](real_world_prompting/README.md)

</details>



This document provides comprehensive instructions for setting up and authenticating with the Anthropic API to work with Claude models. It covers obtaining an API key, installing the Anthropic SDK, and configuring your environment for interacting with Claude.

For information about Claude model capabilities and differences between model versions, see [Models and Capabilities](#2.2).

## 1. Getting an API Key

Before using Claude, you need to obtain an Anthropic API key through the Anthropic Console.

### Steps to Obtain an API Key

1. Visit the [Anthropic Console](https://console.anthropic.com/)
2. Create an account or log in to your existing account
3. Navigate to the API Keys section
4. Generate a new API key
5. Copy and securely store your API key

> **Important**: Your API key grants access to Claude models and may incur usage costs. Never share your API key or commit it to public repositories.

```mermaid
flowchart LR
    A["User"] --> B["Anthropic Console"]
    B --> C["Create Account/Login"]
    C --> D["API Keys Section"]
    D --> E["Generate API Key"]
    E --> F["API_KEY"]
    F --> G["Claude API Access"]

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

**Diagram: API Key Generation Process**

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:9-9]()

## 2. Installing the Anthropic SDK

The Anthropic Python SDK provides a convenient interface for interacting with Claude models.

### Installation

Install the Anthropic SDK using pip:

```
pip install anthropic
```

Alternatively, in a Jupyter notebook:

```
%pip install anthropic
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:30-30]()

## 3. Configuring the SDK Client

After installation, you need to configure the Anthropic client with your API key.

### Basic Client Setup

```mermaid
flowchart TD
    A["API_KEY"] --> B["anthropic.Anthropic"]
    B --> C["client"]
    C --> D["client.messages.create()"]
    D --> E["Claude Response"]

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

**Diagram: SDK Client Configuration**

The client is configured by initializing the `anthropic.Anthropic` class with your API key:

```python
import anthropic

client = anthropic.Anthropic(api_key=API_KEY)
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:87-89]()

## 4. Model Selection

When working with Claude, you'll need to specify which model variant to use. The model name is passed as a parameter when making API calls.

### Available Models

Common model options include:
- `claude-3-haiku-20240307` - Fastest, most compact model
- `claude-3-sonnet-20240229` - Balanced performance and capabilities
- `claude-3-opus-20240229` - Most capable, highest quality model

For a complete list of available models and their capabilities, see [Models and Capabilities](#2.2).

### Setting a Default Model

```python
MODEL_NAME = "claude-3-haiku-20240307"
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:46-47]()

## 5. Creating a Helper Function

A common pattern is to create a helper function that wraps the API call with your desired parameters.

```mermaid
flowchart LR
    A["User Prompt"] --> B["get_completion()"]
    B --> C["client.messages.create()"]
    C --> |"Model: MODEL_NAME\ntemperature: 0.0\nmax_tokens: 2000"| D["Claude API"]
    D --> E["Response"]
    E --> F["message.content[0].text"]
    F --> G["Return to User"]

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

**Diagram: Helper Function Workflow**

Here's an example helper function that sends a prompt to Claude and returns the generated response:

```python
def get_completion(prompt: str):
    message = client.messages.create(
        model=MODEL_NAME,
        max_tokens=2000,
        temperature=0.0,
        messages=[
          {"role": "user", "content": prompt}
        ]
    )
    return message.content[0].text
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:91-100]()

## 6. Testing Your Setup

To verify that your authentication and setup are working correctly, send a simple test message to Claude:

```python
prompt = "Hello, Claude!"
print(get_completion(prompt))
```

If everything is configured correctly, you should receive a response from Claude.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:118-122]()

## 7. Environment Management

### Storing Variables for Jupyter Notebooks

When working in Jupyter notebooks, you can store variables for use across multiple notebooks:

```python
%store API_KEY
%store MODEL_NAME
```

This makes the API key and model name available in other notebook sessions within the same environment.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:49-51]()

### Security Best Practices

For production applications, consider:

1. Using environment variables to store your API key
2. Using a secrets manager for sensitive credentials
3. Implementing proper access controls and rotation policies for API keys

## 8. Key Parameters

When calling the Claude API, several parameters control the behavior of the model:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `model` | The Claude model to use | `"claude-3-haiku-20240307"` |
| `max_tokens` | Maximum tokens in the response | `2000` |
| `temperature` | Controls randomness (0-1) | `0.0` for deterministic results |
| `messages` | Array of message objects | `[{"role": "user", "content": prompt}]` |

Lower temperature values (e.g., 0.0) yield more deterministic results, which is helpful for reproducibility during development and testing.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/00_Tutorial_How-To.ipynb:92-98]()

## 9. Next Steps

Once you've successfully authenticated and set up the Anthropic SDK, you can:

1. Learn about different message formats in the Messages API
2. Explore different Claude models and their capabilities
3. Understand and experiment with model parameters

For information about working with the Messages API format, see the relevant tutorial in the API Fundamentals course: [anthropic_api_fundamentals/02_messages_format.ipynb](). 

Sources: [anthropic_api_fundamentals/README.md:4-8]()

---

# Page: Models and Capabilities

# Models and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [anthropic_api_fundamentals/03_models.ipynb](anthropic_api_fundamentals/03_models.ipynb)
- [anthropic_api_fundamentals/README.md](anthropic_api_fundamentals/README.md)
- [real_world_prompting/README.md](real_world_prompting/README.md)

</details>



This document provides a comprehensive overview of the Claude model family and their respective capabilities. It covers the various Claude models available through the Anthropic API, their performance characteristics, and guidance on selecting the appropriate model for different use cases. For information about working with images and multimodal inputs, see [Vision Capabilities](#2.3).

## Claude Model Family Overview

Anthropic offers several Claude model variants, each with different capabilities, performance characteristics, and use cases. The models are organized into generations, with Claude 3 being the most recent and capable family.

```mermaid
graph TD
    A["Claude Model Family"] --> B["Claude 3 Models"]
    A --> C["Claude 2 Models"]
    A --> D["Claude 1 Models"]
    
    B --> B1["Claude 3 Opus"]
    B --> B2["Claude 3 Sonnet"]
    B --> B3["Claude 3 Haiku"]
    
    C --> C1["Claude 2"]
    C --> C2["Claude 2.1"]
    
    D --> D1["Claude 1"]
    D --> D2["Claude 1.3"]
    D --> D3["Claude Instant"]
```

Sources: [anthropic_api_fundamentals/README.md:6](anthropic_api_fundamentals/README.md)

## Model Capabilities and Characteristics

Each Claude model has distinct capabilities, context window sizes, and performance levels. These models are designed to provide options that balance performance, speed, and cost for different use cases.

| Model | Context Window | Performance Level | Relative Speed | Primary Use Cases |
|-------|---------------|-------------------|---------------|-------------------|
| Claude 3 Opus | 200K tokens | Highest | Slower | Complex reasoning, expert-level tasks |
| Claude 3 Sonnet | 200K tokens | High | Balanced | General purpose, production applications |
| Claude 3 Haiku | 200K tokens | Good | Fastest | High-throughput, cost-sensitive applications |
| Claude 2/2.1 | 100K tokens | Good | Moderate | General purpose tasks |
| Claude 1/1.3/Instant | 9-100K tokens | Basic | Various | Simple tasks, legacy applications |

The Claude 3 family represents Anthropic's most advanced models, with tiered options balancing performance against cost and speed requirements.

Sources: [anthropic_api_fundamentals/README.md:6](anthropic_api_fundamentals/README.md)

## Model Selection in Code

When using the Anthropic API, you specify the model you want to use through the model parameter. The following diagram illustrates how model selection integrates with the API structure:

```mermaid
graph TD
    A["Anthropic SDK"] --> B["Client"]
    B --> C["messages()"]
    C --> D["Model Selection"]
    C --> E["Message Content"]
    C --> F["Parameters"]
    
    D --> D1["model='claude-3-opus-20240229'"]
    D --> D2["model='claude-3-sonnet-20240229'"]
    D --> D3["model='claude-3-haiku-20240307'"]
    D --> D4["model='claude-2.1'"]
    D --> D5["model='claude-instant-1.2'"]
    
    E --> E1["System Prompt"]
    E --> E2["User Messages"]
    E --> E3["Assistant Messages"]
    
    F --> F1["temperature"]
    F --> F2["max_tokens"]
    F --> F3["top_p"]
```

Sources: [anthropic_api_fundamentals/README.md:6](anthropic_api_fundamentals/README.md)

## Capability Comparison Across Domains

Different Claude models excel at different types of tasks. The following diagram compares their relative strengths across various capability domains:

```mermaid
graph LR
    A["Capability Domains"] --> B["Reasoning & Problem Solving"]
    A --> C["Knowledge & Facts"]
    A --> D["Creative Writing"]
    A --> E["Code Generation"]
    A --> F["Instruction Following"]
    A --> G["Processing Efficiency"]
    
    subgraph "Model Performance by Domain"
        B --> B1["Claude 3 Opus: Excellent"]
        B --> B2["Claude 3 Sonnet: Very Good"]
        B --> B3["Claude 3 Haiku: Good"]
        B --> B4["Claude 2.x: Moderate"]
        
        C --> C1["Claude 3 Opus: Extensive"]
        C --> C2["Claude 3 Sonnet: Very Good"]
        C --> C3["Claude 3 Haiku: Good"]
        C --> C4["Claude 2.x: Moderate"]
        
        D --> D1["Claude 3 Opus: Excellent"]
        D --> D2["Claude 3 Sonnet: Very Good"]
        D --> D3["Claude 3 Haiku: Good"]
        D --> D4["Claude 2.x: Good"]
        
        E --> E1["Claude 3 Opus: Excellent"]
        E --> E2["Claude 3 Sonnet: Very Good"]
        E --> E3["Claude 3 Haiku: Good"]
        E --> E4["Claude 2.x: Basic"]
        
        F --> F1["Claude 3 Opus: Excellent"]
        F --> F2["Claude 3 Sonnet: Excellent"]
        F --> F3["Claude 3 Haiku: Very Good"]
        F --> F4["Claude 2.x: Good"]
        
        G --> G1["Claude 3 Opus: Moderate"]
        G --> G2["Claude 3 Sonnet: Good"]
        G --> G3["Claude 3 Haiku: Excellent"]
        G --> G4["Claude 2.x: Varies"]
    end
```

Sources: [anthropic_api_fundamentals/README.md:6](anthropic_api_fundamentals/README.md)

## Model Selection Guide

Choosing the right Claude model depends on your specific requirements including performance needs, cost constraints, and throughput demands:

```mermaid
flowchart TD
    A["Selecting a Claude Model"] --> B{"Primary Consideration?"}
    
    B -->|"Performance is critical"| C["Performance-Focused"]
    B -->|"Balance of factors"| D["Balanced Approach"]
    B -->|"Cost/speed critical"| E["Efficiency-Focused"]
    
    C --> C1["Claude 3 Opus"]
    
    D --> D1["Claude 3 Sonnet"]
    
    E --> E1["Claude 3 Haiku"]
    
    C1 --> F["Use Cases:
    - Complex reasoning
    - Expert analysis
    - Research
    - Precise instructions
    - Advanced problem solving"]
    
    D1 --> G["Use Cases:
    - General production
    - Content creation
    - Customer support
    - Summarization
    - Most business applications"]
    
    E1 --> H["Use Cases:
    - High throughput
    - Simple interactions
    - Cost-sensitive applications
    - Real-time responses
    - Basic tasks"]
```

### Model Selection Recommendations

1. **Claude 3 Opus**: Choose for tasks requiring the highest level of reasoning, analysis, and knowledge. Best for complex scenarios where performance outweighs cost considerations.

2. **Claude 3 Sonnet**: The balanced option for most production applications. Provides strong performance across a wide range of tasks at a moderate cost.

3. **Claude 3 Haiku**: Optimized for speed and cost efficiency. Best for high-throughput applications, simple interactions, and situations where response time is critical.

4. **Claude 2/2.1**: Suitable for general-purpose tasks with moderate complexity when Claude 3 models aren't required.

5. **Claude 1/1.3/Instant**: Earlier models with more limited capabilities, primarily for legacy applications.

Sources: [anthropic_api_fundamentals/README.md:6](anthropic_api_fundamentals/README.md), [real_world_prompting/README.md:8-12](real_world_prompting/README.md)

## Technical Considerations for Model Selection

When selecting a Claude model, consider these technical aspects that may impact your implementation:

1. **Context Window**: Different models support different maximum context lengths, affecting how much information can be included in prompts and processed by the model.

2. **Token Processing Speed**: Models vary in how quickly they can process tokens, impacting latency and throughput.

3. **Cost**: More capable models generally cost more per token processed.

4. **Task-Specific Performance**: Models have varying abilities with specialized tasks like code generation, reasoning, or creative writing.

5. **Production Requirements**: Consider reliability, availability, and throughput needs for production applications.

```mermaid
graph TD
    A["Technical Selection Factors"] --> B["Context Window Size"]
    A --> C["Processing Speed"]
    A --> D["Cost Per Token"]
    A --> E["Task Requirements"]
    A --> F["Production Constraints"]
    
    B --> B1["Information Quantity"]
    B --> B2["Conversation History"]
    
    C --> C1["User Experience"]
    C --> C2["Throughput Needs"]
    
    D --> D1["Budget Limitations"]
    D --> D2["Scale Considerations"]
    
    E --> E1["Complexity Level"]
    E --> E2["Domain Specificity"]
    
    F --> F1["Reliability Requirements"]
    F --> F2["Integration Complexity"]
```

Sources: [anthropic_api_fundamentals/README.md:6-7](anthropic_api_fundamentals/README.md)

## Real-World Applications

Different Claude models are suitable for various real-world applications. The specific model chosen should align with the complexity and requirements of your use case:

- **Medical consulting and healthcare**: Claude 3 Opus is well-suited for complex medical scenarios requiring deep understanding and careful reasoning.

- **Call summarization and transcription analysis**: Claude 3 Sonnet provides a good balance for summarizing conversations and extracting key information.

- **Customer support automation**: Claude 3 Haiku can efficiently handle straightforward customer inquiries at scale with fast response times.

Sources: [real_world_prompting/README.md:8-12](real_world_prompting/README.md)

## Related Resources

For more information on working with Claude models:

- For details on setting up the SDK and authentication, see [Authentication and Setup](#2.1)
- For information about using Claude's multimodal capabilities, see [Vision Capabilities](#2.3)
- For guidance on configuring model parameters like temperature and max_tokens, refer to [Parameters](#2.4)
- For practical applications showing different models in use, see [Real World Applications](#5)

Sources: [anthropic_api_fundamentals/README.md:4-9](anthropic_api_fundamentals/README.md)

---

# Page: Vision Capabilities

# Vision Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains how to use Claude's vision capabilities, allowing the model to process and understand images alongside text inputs. These multimodal capabilities enable Claude to analyze visual content, extract information from images, and integrate visual understanding with textual reasoning. This page covers the technical implementation of vision in the Claude API, best practices for working with images, and common application patterns.

For information about other Claude models and their general capabilities, see [Models and Capabilities](#2.2).

Sources: [README.md:5-5]()

## Multimodal Input Overview

Claude's vision capabilities work through the Messages API, allowing images to be sent alongside text in a single prompt. This creates a seamless multimodal experience where Claude can reason about both text and visual content together.

### Multimodal Request Flow

The following diagram illustrates the flow of data when using Claude's vision capabilities:

```mermaid
flowchart TD
    A["Client Application"] -->|"1. Prepare"| B["Image Processing"]
    B -->|"2. Encode"| C["Base64 Conversion"]
    C -->|"3. Construct"| D["Messages Structure"]
    D -->|"4. Send Request"| E["Anthropic API"]
    E -->|"5. Process"| F["Claude Vision System"]
    F -->|"6. Generate"| G["Text Response"]
    G -->|"7. Return"| A
```

**Multimodal Request Processing Flow**

Sources: [README.md:5-5]()

### Multimodal Message Structure

When using Claude's vision capabilities, the message structure follows a specific format that incorporates both text and image content:

```mermaid
flowchart TD
    A["API Request"] --> B["model parameter"]
    A --> C["messages array"]
    A --> D["max_tokens and other parameters"]
    
    C --> E["user message object"]
    E --> F["content array"]
    
    F --> G["text content object"]
    G --> G1["type: 'text'"]
    G --> G2["text: 'instructions for image'"]
    
    F --> H["image content object"]
    H --> H1["type: 'image'"]
    H --> H2["source object"]
    
    H2 --> I1["type: 'base64'"]
    H2 --> I2["media_type: 'image/jpeg'"]
    H2 --> I3["data: 'BASE64_ENCODED_STRING'"]
```

**Multimodal Message Structure Diagram**

Sources: [README.md:5-5]()

## Image Processing Requirements

When working with Claude's vision capabilities, images must be properly processed before being sent to the API:

1. **Format Support**: JPEG, PNG, GIF (first frame only), and WebP formats are supported
2. **Encoding**: Images must be Base64 encoded
3. **Size Limits**: Images that are too large may be automatically resized
4. **Media Type**: The correct MIME type must be specified (e.g., `image/jpeg`, `image/png`)

### Code Structure for Image Processing

A typical implementation for image processing includes:

1. Reading the image file
2. Converting it to Base64
3. Constructing the message object with both text and image content
4. Sending the request to the Anthropic API

## Common Vision Use Cases

Claude's vision capabilities support a wide range of applications:

```mermaid
flowchart TD
    A["Claude Vision Applications"] --> B["Document Analysis"]
    A --> C["Visual Content Description"]
    A --> D["Chart & Graph Interpretation"]
    A --> E["Visual Reasoning"]
    A --> F["Visual Q&A"]
    
    B --> B1["Form Extraction"]
    B --> B2["Receipt Analysis"]
    B --> B3["ID Verification"]
    
    C --> C1["Image Captioning"]
    C --> C2["Content Cataloging"]
    C --> C3["Accessibility Services"]
    
    D --> D1["Data Visualization Analysis"]
    D --> D2["Trend Identification"]
    D --> D3["Statistical Interpretation"]
    
    E --> E1["Object Relationships"]
    E --> E2["Scene Understanding"]
    E --> E3["Visual Comparisons"]
    
    F --> F1["Educational Q&A"]
    F --> F2["Technical Troubleshooting"]
    F --> F3["Visual Prompts & Responses"]
```

**Vision Applications Diagram**

Sources: [README.md:5-5]()

## Best Practices for Vision Prompts

When working with Claude's vision capabilities, follow these best practices for optimal results:

### Prompt Structure

| Component | Best Practice |
|-----------|---------------|
| Instructions | Be specific about what you want Claude to analyze in the image |
| Context | Provide relevant background information when necessary |
| Focus | Direct Claude's attention to specific parts of the image when needed |
| Questions | Ask clear, direct questions about the visual content |
| Output Format | Specify desired output format (e.g., bullet points, JSON, tables) |

### Image Considerations

| Factor | Recommendation |
|--------|---------------|
| Resolution | Use clear, high-resolution images where possible |
| Lighting | Images with good lighting improve analysis quality |
| Text in Images | Ensure text is legible and not distorted |
| Multiple Images | Space related images throughout the prompt with relevant instructions |
| File Size | Optimize images for size while maintaining quality |

Sources: [README.md:5-5]()

## Limitations and Considerations

While powerful, Claude's vision capabilities have certain limitations to be aware of:

### Current Limitations

- Cannot process video content (static images only)
- Limited ability to process very low-resolution or highly compressed images
- May struggle with handwritten text that is not clearly legible
- Cannot create or edit images (input only, not output)
- Unable to process images with watermarks or obfuscated content reliably

### Performance Considerations

- Larger or more complex images may require more processing time
- Including multiple images in a single prompt increases complexity
- Image quality significantly impacts Claude's ability to extract information accurately
- Text overlaid on complex backgrounds may be harder for Claude to read
- Very specialized visual content (e.g., technical diagrams) may require additional explanatory context

Sources: [README.md:5-5]()

## Summary

Claude's vision capabilities enable powerful multimodal interactions, allowing the model to process and understand images alongside text. By following the structured approach outlined in this document and adhering to best practices, you can effectively leverage Claude's vision capabilities for a wide range of applications from document analysis to visual reasoning tasks.

The vision functionality integrates seamlessly with the standard Claude API, making it straightforward to incorporate visual understanding into your applications while maintaining the same interaction patterns used for text-only prompts.

Sources: [README.md:5-5]()

---

# Page: Prompt Engineering Techniques

# Prompt Engineering Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb)

</details>



## Purpose and Scope

This document provides a comprehensive overview of prompt engineering techniques for the Claude AI assistant. It covers fundamental and advanced methods for crafting effective prompts that optimize Claude's performance across a variety of tasks. These techniques form the foundation for developing sophisticated AI applications with Claude.

For information about implementing these techniques using the Anthropic API and SDK, see [API Fundamentals](#2). For applying these techniques to complex real-world scenarios, see [Real World Applications](#5).

Sources: [README.md:5-7]()

## Overview of Prompt Engineering Techniques

Prompt engineering is the practice of designing, refining, and optimizing prompts to effectively communicate with AI systems. The techniques covered in this document represent a comprehensive toolkit for interacting with Claude, enabling users to guide Claude's responses with precision and reliability.

```mermaid
graph TD
    A["Prompt Engineering Techniques"] --> B["Basic Prompt Structure"]
    A --> C["Clear and Direct Instructions"]
    A --> D["Role Prompting"]
    A --> E["Separating Data and Instructions"]
    A --> F["Output Formatting"]
    A --> G["Step-by-Step Thinking"]
    A --> H["Few-Shot Learning"]
    A --> I["Avoiding Hallucinations"]
    A --> J["Complex Prompts"]
    A --> K["Prompt Chaining"]
    
    B --> L["Messages API Structure"]
    C --> M["Explicit Task Definition"]
    D --> N["Persona Assignment"]
    E --> O["XML/Markdown Delimitation"]
    F --> P["Output Template Specification"]
    G --> Q["Chain-of-Thought Guidance"]
    H --> R["Example Provision"]
    I --> S["Uncertainty Expression"]
    J --> T["Multi-Component Design"]
    K --> U["Sequential Processing"]
    
    classDef default stroke:#333,stroke-width:1px;
```

**Diagram: Taxonomy of Prompt Engineering Techniques for Claude**

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:7-9]()

## Basic Prompt Structure

The foundation of effective prompt engineering begins with understanding the proper structure for interacting with Claude through the Messages API.

### Messages API Structure

The Messages API is Anthropic's recommended interface for communicating with Claude. It requires the following components:

```mermaid
flowchart TD
    A["Messages API Call"] --> B["Required Parameters"]
    A --> C["Optional Parameters"]
    
    B --> D["model"]
    B --> E["max_tokens"]
    B --> F["messages array"]
    
    F --> G["user message\n(role & content)"]
    F --> H["assistant message\n(role & content)"]
    
    C --> I["system prompt"]
    C --> J["temperature"]
    C --> K["other parameters"]
    
    G --> |"alternating\nsequence"| H
    H --> |"alternating\nsequence"| G2["user message\n(role & content)"]
    
    classDef default stroke:#333,stroke-width:1px;
```

**Diagram: Structure of the Messages API**

Key requirements:
- Messages must alternate between `user` and `assistant` roles
- The first message must always use the `user` role
- Each message must have both `role` and `content` fields

Example of proper Messages API structure:

```python
# Basic structure of a Messages API call
{
    "model": "claude-3-haiku-20240307",
    "max_tokens": 2000,
    "temperature": 0.0,
    "messages": [
        {"role": "user", "content": "What is prompt engineering?"}
    ]
}
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:53-72]()

### System Prompts

System prompts provide a way to establish context, instructions, or guidelines for Claude before the actual user messages. They exist separately from the user-assistant message exchange and help set the overall behavior for the conversation.

Benefits of system prompts:
- Establish consistent behavior patterns
- Define constraints and guardrails
- Specify formatting requirements
- Assign Claude a particular role or persona

Example:
```python
{
    "model": "claude-3-haiku-20240307",
    "max_tokens": 2000,
    "temperature": 0.0,
    "system": "You are a technical documentation writer who specializes in clear, concise explanations.",
    "messages": [
        {"role": "user", "content": "Explain what prompt engineering is."}
    ]
}
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:186-224]()

## Key Prompt Engineering Techniques

### Clear and Direct Instructions

Providing unambiguous directions to Claude enhances response quality. This technique emphasizes explicit language that leaves little room for interpretation.

Key practices:
- State exactly what you want Claude to do
- Break down complex tasks into discrete steps
- Use imperative language where appropriate
- Specify your expectations for the response

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:53-72]()

### Role Prompting

Role prompting involves directing Claude to adopt a specific persona, expertise level, or perspective when responding to queries.

Implementation approaches:
- Assign a professional role (e.g., "Act as a pediatrician")
- Define expertise level (e.g., "Explain this like a physics professor")
- Specify a communication style (e.g., "Write this in a journalistic style")

Sources: [README.md:6]()

### Separating Data and Instructions

This technique clearly delineates between the instructions for Claude and the data it should operate on, preventing confusion in complex prompts.

Common delimitation methods:
- XML tags (`<instructions>...</instructions>`, `<data>...</data>`)
- Markdown formatting (e.g., using headers, code blocks)
- Custom delimiters (e.g., `###`, `---`, `|||`)

Sources: [README.md:6]()

### Output Formatting

Controlling how Claude structures its responses improves usability and integration with downstream systems.

Common formatting directives:
- Specifying output structure (JSON, YAML, tables)
- Defining section headers and organization
- Setting length constraints for responses
- Requesting specific types of content (definitions, examples, etc.)

Sources: [README.md:6]()

### Step-by-Step Thinking

Guiding Claude through explicit reasoning steps improves accuracy for complex problem-solving tasks.

Implementation strategies:
- Requesting explicit reasoning chains
- Breaking problems into sub-components
- Asking for verification at intermediate steps
- Implementing chain-of-thought prompting

Sources: [README.md:6]()

### Few-Shot Learning

Providing examples of desired input-output pairs helps Claude understand patterns and produce consistent responses.

Best practices:
- Include diverse examples covering edge cases
- Maintain consistent formatting across examples
- Progress from simple to complex examples
- Demonstrate the thought process in examples when relevant

Sources: [README.md:6]()

### Avoiding Hallucinations

Techniques to minimize incorrect or fabricated information in Claude's responses.

Strategies:
- Encouraging Claude to express uncertainty when appropriate
- Requesting specific citations or references
- Implementing verification steps
- Setting appropriate guidelines for speculation

Sources: [README.md:6]()

### Complex Prompts

Designing sophisticated multi-part prompts for advanced tasks requires careful structuring and clear organization.

Design principles:
- Hierarchical organization of instructions
- Clear delineation between components
- Consistent formatting and terminology
- Progressive disclosure of requirements

Sources: [README.md:6]()

### Prompt Chaining

Connecting multiple prompts for multi-step reasoning or processing enables more sophisticated workflows.

Implementation approaches:
- Sequential processing of information
- Refining outputs iteratively
- Specialized prompts for different stages of analysis
- Managing context and state between prompts

Sources: [README.md:6]()

## Prompt Engineering Process

The effective application of prompt engineering techniques follows a systematic workflow that incorporates feedback and iteration.

```mermaid
flowchart LR
    A["Define Task\nRequirements"] --> B["Select Appropriate\nTechniques"]
    B --> C["Draft Initial\nPrompt"]
    C --> D["Test with\nClaude"]
    D --> E["Analyze\nResponse"]
    E --> F["Refine\nPrompt"]
    F --> D
    E --> |"Satisfactory\nResults"| G["Implement\nFinal Prompt"]
    G --> H["Evaluate\nPerformance"]
    H --> |"Performance\nIssues"| F
    
    classDef default stroke:#333,stroke-width:1px;
```

**Diagram: Prompt Engineering Workflow**

This iterative process emphasizes continuous refinement based on Claude's responses, enabling prompt engineers to develop increasingly effective prompts.

Sources: [README.md:6-7]()

## Integration with Adjacent Courses

Prompt engineering techniques are central to developing effective applications with Claude and connect directly to other courses in the Anthropic educational curriculum.

```mermaid
flowchart TD
    A["API Fundamentals\n(Course #2)"] --> |"provides technical\nfoundation for"| B["Prompt Engineering\nTechniques\n(Course #3)"]
    
    B --> |"applied in"| C["Real World Prompting\n(Course #4)"]
    C --> |"measured by"| D["Prompt Evaluations\n(Course #5)"]
    D --> |"extended with"| E["Tool Use\n(Course #6)"]
    
    F["get_completion()"] --> |"implements"| A
    G["Messages API"] --> |"structures"| B
    H["Case Studies"] --> |"demonstrates"| C
    I["Evaluation Methods"] --> |"assesses"| D
    J["External Tools"] --> |"integrates with"| E
    
    classDef default stroke:#333,stroke-width:1px;
```

**Diagram: Integration of Prompt Engineering with Other Courses**

The techniques covered in this document build upon the technical foundation established in the API Fundamentals course and serve as prerequisites for the more advanced applications covered in subsequent courses.

Sources: [README.md:3-9]()

## Summary

Effective prompt engineering is essential for maximizing Claude's capabilities across a wide range of applications. The techniques described in this document represent a comprehensive toolkit for communicating with Claude clearly and effectively. By mastering these techniques and following a systematic prompt development process, users can achieve reliable, high-quality responses tailored to their specific needs.

For detailed implementation of each technique, refer to the respective subsections:
- [Basic Prompt Structure](#3.1)
- [Clear and Direct Instructions](#3.2)
- [Role Prompting](#3.3)
- [Separating Data and Instructions](#3.4)
- [Output Formatting](#3.5)
- [Step-by-Step Thinking](#3.6)
- [Few-Shot Learning](#3.7)
- [Avoiding Hallucinations](#3.8)
- [Complex Prompts](#3.9)
- [Prompt Chaining](#3.10)

Sources: [README.md:6]()

---

# Page: Basic Prompt Structure

# Basic Prompt Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb)

</details>



## Purpose and Scope

This document explains the fundamental structure of prompts used with the Claude API, focusing on the Messages API format. It covers required and optional parameters, message formatting rules, and the proper use of system prompts. For information about more advanced prompt engineering techniques, see [Clear and Direct Instructions](#3.2) or [Role Prompting](#3.3).

## Messages API Overview

The Anthropic API offers the Messages API, which is the recommended way to interact with Claude models. Understanding the basic structure of a Messages API call is essential for effective prompt engineering.

```mermaid
flowchart TD
    A["Messages API Call"] --> B["Required Parameters"]
    A --> C["Optional Parameters"]
    
    B --> D["model"]
    B --> E["max_tokens"]
    B --> F["messages array"]
    
    C --> G["system"]
    C --> H["temperature"]
    
    F --> I["user message(s)"]
    F --> J["assistant message(s)"]
    
    I -.-> J
    J -.-> I
    
    classDef default stroke-width:1px;
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:53-72]()

## Required Parameters

Every call to the Claude API using the Messages API requires the following parameters:

| Parameter | Description |
|-----------|-------------|
| `model` | The API model name of the Claude model to use |
| `max_tokens` | Maximum number of tokens to generate (hard limit) |
| `messages` | Array of message objects with alternating roles |

### Model

The `model` parameter specifies which Claude model variant to use. Different models have different capabilities, token limits, and pricing.

### Max Tokens

The `max_tokens` parameter sets an upper limit on the number of tokens Claude will generate in response. Important characteristics:
- This is a hard stop (may cut off mid-sentence)
- Claude may stop generating before reaching this limit
- Higher values allow for longer responses

### Messages Array

The `messages` array contains the conversation history and must follow specific formatting rules:

```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "Assistant (Claude)"
    
    Note over U,A: Messages array structure
    U->>A: "message 1: role=user"
    A->>U: "message 2: role=assistant"
    U->>A: "message 3: role=user"
    A->>U: "message 4: role=assistant (optional)"
    
    Note over U,A: Current API call generates next assistant response
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:64-67](), [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:180-184]()

## Message Formatting Rules

Each message in the messages array must follow these rules:

1. Each message must be an object with `role` and `content` fields
2. Messages must alternate between `user` and `assistant` roles
3. The first message must always have the `user` role
4. The `content` field contains the actual message text

### Example of Valid Message Structure

```python
messages=[
    {"role": "user", "content": "What year was Celine Dion born in?"},
    {"role": "assistant", "content": "Celine Dion was born in 1968."},
    {"role": "user", "content": "Tell me more about her early career."}
]
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:64-67](), [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:180-184]()

## Common Formatting Errors

### Missing Role and Content Fields

```python
# INCORRECT
messages=[
    {"Hi Claude, how are you?"}
]

# CORRECT
messages=[
    {"role": "user", "content": "Hi Claude, how are you?"}
]
```

### Non-alternating Roles

```python
# INCORRECT
messages=[
    {"role": "user", "content": "What year was Celine Dion born in?"},
    {"role": "user", "content": "Also, can you tell me some other facts about her?"}
]

# CORRECT
messages=[
    {"role": "user", "content": "What year was Celine Dion born in? Also, can you tell me some other facts about her?"}
]
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:124-178]()

## System Prompts

The system prompt is a special parameter that exists outside the messages array and provides global instructions or context to guide Claude's behavior.

```mermaid
flowchart TD
    A["API Call Structure"] --> B["system prompt"]
    A --> C["messages array"]
    
    B --> D["Global instructions for Claude"]
    
    C --> E["user/assistant messages"]
    C --> F["conversation history"]
    
    D --> G["Affects ALL responses"]
    
    classDef default stroke-width:1px;
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:186-193]()

### System Prompt Characteristics

- Exists outside the messages array in a separate `system` parameter
- Provides context, instructions, and guidelines
- Influences Claude's behavior for the entire conversation
- Persists across multiple exchanges within a session
- Can improve Claude's performance in following rules and instructions

### System Prompt Example

```python
system="Your answer should always be a series of critical thinking questions that further the conversation (do not provide answers to your questions). Do not actually answer the user question."

messages=[
    {"role": "user", "content": "Why is the sky blue?"}
]
```

With this system prompt, Claude would respond with questions rather than a direct answer about why the sky is blue.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:194-216](), [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:221-222]()

## The `get_completion` Helper Function

Throughout the interactive tutorials, a helper function called `get_completion` is used to simplify API calls. Understanding its implementation helps clarify the prompt structure:

```python
def get_completion(prompt: str, system_prompt=""):
    message = client.messages.create(
        model=MODEL_NAME,
        max_tokens=2000,
        temperature=0.0,
        system=system_prompt,
        messages=[
          {"role": "user", "content": prompt}
        ]
    )
    return message.content[0].text
```

This function:
1. Takes a prompt string and optional system prompt
2. Creates a message with a single user turn containing the prompt
3. Sets default values for parameters like `max_tokens` and `temperature`
4. Returns just the text content of Claude's response

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:36-46]()

## Optional Parameters

### Temperature

The `temperature` parameter controls the randomness/creativity of Claude's responses:
- `0.0`: Most deterministic, consistent responses
- Higher values (up to ~1.0): More varied, creative responses
- Throughout the tutorial exercises, temperature is set to 0.0 for consistency

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:70-71]()

## Complete API Call Structure

Below is a diagram showing the complete structure of a Messages API call with all components:

```mermaid
graph TD
    A["client.messages.create()"] --> B["model parameter"]
    A --> C["max_tokens parameter"]
    A --> D["messages array"]
    A --> E["optional parameters"]
    
    B --> B1["MODEL_NAME (e.g., claude-3-opus-20240229)"]
    
    C --> C1["token limit (e.g., 2000)"]
    
    D --> D1["message 1 (user)"]
    D1 --> D1a["role: user"]
    D1 --> D1b["content: prompt text"]
    
    D --> D2["message 2 (assistant) - optional"]
    D2 --> D2a["role: assistant"]
    D2 --> D2b["content: assistant response"]
    
    D --> D3["message 3 (user) - optional"]
    D3 --> D3a["role: user"]
    D3 --> D3b["content: follow-up prompt"]
    
    E --> E1["system prompt"]
    E --> E2["temperature (0.0-1.0)"]
    
    classDef default stroke-width:1px;
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:36-46](), [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:53-72]()

## Best Practices

1. **Always include the required parameters**: `model`, `max_tokens`, and `messages`
2. **Follow message format rules**: Each message needs a role and content, with roles alternating
3. **Start with a user message**: The first message must have the `user` role
4. **Use system prompts for global instructions**: Leverage system prompts to set overall behavior
5. **Set appropriate max_tokens**: Choose a value that allows complete responses without waste
6. **Adjust temperature based on needs**: Use lower values for consistency, higher for creativity

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:53-72](), [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:180-184](), [prompt_engineering_interactive_tutorial/Anthropic 1P/01_Basic_Prompt_Structure.ipynb:221-222]()

## See Also

- [Clear and Direct Instructions](#3.2) - For techniques to create unambiguous prompts
- [Role Prompting](#3.3) - For assigning specific roles to guide Claude's behavior
- [Separating Data and Instructions](#3.4) - For techniques to clearly delineate between instructions and data

---

# Page: Clear and Direct Instructions

# Clear and Direct Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb)

</details>



## Purpose and Scope

This document explains techniques for creating unambiguous prompts with clear instructions for Claude. It covers fundamental principles of clear instruction writing, practical examples, and methods to guide Claude toward producing precise and desired outputs. This page focuses specifically on instruction clarity as a core prompt engineering technique, distinct from other techniques like [Role Prompting](#3.3) or [Output Formatting](#3.5).

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:54-64]()

## Fundamental Principles

The effectiveness of Claude's responses depends primarily on the clarity of your instructions. Claude operates with no implicit context beyond what you explicitly provide in your prompt. This makes clear and direct instructions crucial for achieving desired results.

The **Golden Rule of Clear Prompting** serves as the foundational principle:
> If a human colleague would be confused by your instructions, Claude will be too. To test this, show your prompt to a colleague or friend and have them follow the instructions to see if they produce the result you want.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:58-63]()

## Instruction Clarity Framework

```mermaid
flowchart TD
    A["Prompt Construction"] --> B["Instruction Clarity"]
    B --> C["Direct Commands"]
    B --> D["Explicit Parameters"]
    B --> E["Output Constraints"]
    
    C --> F["Claude's Response"]
    D --> F
    E --> F
    
    C -->|"Uses imperative verbs"| G["Action Directives"]
    D -->|"Specifies exact requirements"| H["Parameter Definition"]
    E -->|"Sets boundaries on output"| I["Response Formatting"]
    
    classDef default font-family:Arial;
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:54-64]()

## Techniques for Clear Instructions

### Direct Command Statements

Use imperative verbs and direct language to tell Claude exactly what to do. Avoid ambiguous requests or implied instructions.

| Less Effective | More Effective |
|----------------|----------------|
| "I'd like information about climate change" | "Explain three major impacts of climate change on agriculture" |
| "Tell me about poetry" | "Write a haiku about robots" |

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:70-86]()

### Explicit Output Formatting

Clearly state how you want the response to be formatted, including specific instructions about preambles, structure, or direct content delivery.

| Basic Instruction | Enhanced with Format Direction |
|-------------------|--------------------------------|
| "Write a haiku about robots." | "Write a haiku about robots. Skip the preamble; go straight into the poem." |

Example results:
1. Basic instruction response typically includes: "Here is a haiku about robots:" followed by the poem
2. Enhanced instruction response: Just the haiku itself, without introductory text

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:88-108]()

### Eliminating Equivocation

When you need Claude to make definitive statements rather than presenting multiple possibilities, explicitly instruct it to do so.

```mermaid
flowchart LR
    A["Ambiguous Query"] -->|"Without direction"| B["Equivocating Response"]
    A -->|"With explicit direction"| C["Definitive Response"]
    
    B -->|"Lists multiple candidates"| D["No clear choice provided"]
    C -->|"Makes specific selection"| E["Single definitive answer"]
    
    classDef default font-family:Arial;
```

Example:
- Basic query: "Who is the best basketball player of all time?"
- Response: Lists several top players with pros/cons for each
- Enhanced query: "Who is the best basketball player of all time? Yes, there are differing opinions, but if you absolutely had to pick one player, who would it be?"
- Response: A definitive selection of one player (e.g., Michael Jordan)

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:110-148]()

## Response Length Control

You can explicitly direct Claude to produce responses of specific lengths by clearly stating your requirements.

To generate longer responses:
- Request detailed explanations
- Ask for multiple examples or perspectives
- Specify a minimum word count
- Request comprehensive coverage of a topic

To generate shorter responses:
- Request brevity explicitly
- Ask for a specific number of points
- Set word or sentence limits
- Request only essential information

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:269-296]()

## Output Language Control

Claude can generate responses in different languages when explicitly instructed. This can be accomplished through either:

1. **Direct instruction in the prompt**:
   ```
   "Please respond in Spanish: How are you today?"
   ```

2. **System prompt parameter**:
   ```
   System: Please respond in Spanish to all queries.
   User: How are you today?
   ```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:169-200]()

## Prompt Refinement Process

The process of creating clear instructions often involves iterative refinement of prompts to achieve desired results.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Initial Prompt" as IP
    participant "Claude" as C
    participant "Refined Prompt" as RP
    
    U->>IP: Drafts basic instruction
    IP->>C: Sends to Claude
    C->>U: Returns response
    Note over U,C: User evaluates if response matches expectations
    U->>RP: Adds clarifying details
    RP->>C: Sends refined prompt
    C->>U: Returns improved response
    
    Note over U,C: Iterative cycle continues until desired output is achieved
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:70-148]()

## Common Pitfalls and Solutions

| Pitfall | Symptom | Solution |
|---------|---------|----------|
| Vague instructions | Responses that miss the mark or address only part of what you need | Be specific about exactly what you want |
| Implied context | Claude misses "obvious" information you didn't state explicitly | State all relevant context directly |
| Mixed instructions | Claude prioritizes some parts of your request over others | Clearly structure your prompt with separate, distinct instructions |
| Unstated format expectations | Output formatted differently than you expected | Explicitly specify your desired output format |
| Response length mismatch | Responses too short or too verbose | Directly state length requirements or constraints |

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:54-64](), [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:169-296]()

## Practical Examples

### Example 1: Poetry Generation Control
```
Basic: "Write a haiku about robots."
Improved: "Write a haiku about robots. Skip the preamble; go straight into the poem."
```

### Example 2: Definitive Opinion
```
Basic: "Who is the best basketball player of all time?"
Improved: "Who is the best basketball player of all time? Yes, there are differing opinions, but if you absolutely had to pick one player, who would it be?"
```

### Example 3: Restricting Output Format
```
Basic: "Tell me about Michael Jordan."
Improved: "Respond with ONLY the name 'Michael Jordan' - no other words or punctuation."
```

### Example 4: Controlling Response Length
```
Basic: "Write a story about space exploration."
Improved: "Write a detailed story about space exploration that is at least 800 words long. Include character development, plot twists, and a satisfying conclusion."
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:70-148](), [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:169-296]()

## Summary

Clear and direct instructions are fundamental to effective prompt engineering with Claude. By following the principles outlined in this document, you can:

1. Dramatically improve response accuracy
2. Control output format precisely
3. Guide Claude to make definitive statements when needed
4. Control response length and language
5. Achieve more consistent and predictable results

For more advanced techniques that build upon these foundations, see [Output Formatting](#3.5) and [Complex Prompts](#3.9).

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/02_Being_Clear_and_Direct.ipynb:54-64]()

---

# Page: Role Prompting

# Role Prompting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb)

</details>



## Purpose and Scope

This document explains role prompting, a technique that involves assigning specific roles or personas to Claude to guide its behavior and enhance responses. It covers implementation methods, practical applications, and provides examples of effective role assignments. For related techniques on providing explicit instructions, see [Clear and Direct Instructions](#3.2), and for methods to organize input information, see [Separating Data and Instructions](#3.4).

## Concept Overview

Role prompting establishes a specific identity or character framework that influences how Claude processes and responds to prompts. By specifying a particular role for Claude to adopt, users can shape its output style, tone, approach to problems, and even improve performance on specialized tasks.

```mermaid
graph TD
    A["User Query"] --> B["Claude Without Role"]
    A --> C["Claude With Role Assignment"]
    
    B --> D["Standard Response"]
    C --> E["Role-Influenced Response"]
    
    F["Role Context"] --> C
    
    subgraph "Response Characteristics"
        D --> G["Generic Tone/Style"]
        D --> H["General Knowledge Application"]
        
        E --> I["Role-Specific Tone/Style"]
        E --> J["Specialized Knowledge Application"]
        E --> K["Appropriate Jargon/Terminology"]
    end
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb:56-61]()

## Implementation Methods

Role prompting can be implemented in two primary ways within the Anthropic API:

```mermaid
graph TD
    A["Role Prompting Methods"] --> B["System Prompt Implementation"]
    A --> C["User Message Implementation"]
    
    B --> D["client.messages.create(system='You are a historian...')"]
    C --> E["client.messages.create(messages=[{role: 'user', content: 'Act as a historian...'}])"]
    
    B --> F["Persists across conversation turns"]
    C --> G["Applies to current query"]
    
    H["API Implementation"] --> I["get_completion()"]
    I --> J["anthropic.Anthropic.messages.create()"]
    J --> K["system parameter"] 
    J --> L["messages parameter"]
    
    K -.-> B
    L -.-> C
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb:36-46](), [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb:61-61]()

## Common Role Assignments and Effects

The following table illustrates common role assignments and their intended effects:

| Role Type | Example Assignment | Expected Effect |
|-----------|-------------------|-----------------|
| Professional | "You are an experienced Python developer" | Technical, precise coding responses with best practices |
| Creative | "You are a sci-fi author in the style of Asimov" | Creative, futuristic narrative with characteristic style |
| Specialized | "You are a logic bot designed to solve complex logic problems" | Improved reasoning in logical puzzles and deductions |
| Character | "You are a cat" | Playful, character-specific perspective and terminology |
| Educational | "You are a physics professor teaching undergraduates" | Clear explanations of concepts with appropriate depth |
| Functional | "You are a JSON formatter" | Structured outputs following specific format requirements |

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb:59-60](), [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb:153-153]()

## Practical Examples

### Basic Role Example

The notebook demonstrates how role prompting affects Claude's responses by comparing its answer about skateboarding with and without a role:

Without role prompting:
```python
PROMPT = "In one sentence, what do you think about skateboarding?"
```

With role prompting:
```python
SYSTEM_PROMPT = "You are a cat."
PROMPT = "In one sentence, what do you think about skateboarding?"
```

The response with the role assignment adopts a cat's perspective, completely changing the style and content of the response.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb:84-89](), [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb:100-112]()

### Improving Task Performance

Role prompting can enhance Claude's performance in specific domains. This example shows improvement on a logic problem:

Without role prompting:
```python
PROMPT = "Jack is looking at Anne. Anne is looking at George. Jack is married, George is not, and we don't know if Anne is married. Is a married person looking at an unmarried person?"
```

With role prompting:
```python
SYSTEM_PROMPT = "You are a logic bot designed to answer complex logic problems."
```

With the logic bot role assignment, Claude provides the correct answer to the problem.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb:130-134](), [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb:152-159]()

## Role Prompting for Error Detection

Role prompting can be particularly effective for tasks like error detection in mathematical solutions:

```mermaid
graph TD
    A["Math Problem"] --> B["Claude without Role"]
    A --> C["Claude with Math Expert Role"]
    
    B --> D["Might Miss Errors"]
    C --> E["Enhanced Error Detection"]
    
    F["2x - 3 = 9
    2x = 6
    x = 3"] --> A
    
    E --> G["Identifies Arithmetic Error:
    2x = 12 (not 6)"]
```

The notebook includes an exercise demonstrating this approach, where assigning Claude a role as a math expert or problem checker helps it correctly identify an arithmetic error that it otherwise misses.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb:186-220]()

## Audience Context Enhancement

For more refined results, role assignments can be combined with audience context:

```python
SYSTEM_PROMPT = "You are a cat talking to a crowd of skateboarders."
```

This dual context (both role and audience) provides even more specific guidance for Claude's responses, influencing not just the perspective but also how information is presented.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb:74-74]()

## Best Practices

1. **Be specific**: Provide detailed context for the role when possible
2. **Consider audience**: When appropriate, specify who the role is addressing
3. **Choose appropriate roles**: Select roles that align with the task requirements
4. **Experiment with different roles**: The same query may produce varying results with different role assignments
5. **Combine with other techniques**: Role prompting often works well alongside other prompt engineering methods

The notebook emphasizes that there are multiple prompt engineering techniques that can achieve similar results, and users are encouraged to experiment to find their preferred approach.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb:165-168]()

## Implementation with Anthropic's API

Role prompting can be implemented in the Anthropic API in two ways:

Via system prompt:
```python
client.messages.create(
    model=MODEL_NAME,
    system="You are a financial analyst specialized in market trends.",
    messages=[
        {"role": "user", "content": prompt}
    ]
)
```

Via user message:
```python
client.messages.create(
    model=MODEL_NAME,
    messages=[
        {"role": "user", "content": "You are a financial analyst specialized in market trends. " + prompt}
    ]
)
```

The `get_completion()` helper function in the notebook provides a convenient wrapper for this functionality.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/03_Assigning_Roles_Role_Prompting.ipynb:36-46]()

---

# Page: Separating Data and Instructions

# Separating Data and Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb)

</details>



This document covers techniques for clearly delineating between instructions and data in prompts when working with Claude. It focuses on creating reusable prompt templates where fixed instructions remain consistent while specific data elements change between requests.

For information about basic prompt structure, see [Basic Prompt Structure](#3.1). For guidance on controlling Claude's output format, see [Output Formatting](#3.5).

## Prompt Templates with Variable Substitution

When working with Claude, it's often useful to create prompt templates that can be reused with different input data. This allows third-party users to provide content without needing to modify or even see the entire prompt structure.

```mermaid
flowchart TD
    A["Define Variables 
    (ANIMAL = 'Cow')"] --> B["Create Prompt Template
    with Placeholders"]
    B --> C["Substitute Variables
    into Template"]
    C --> D["Send Complete Prompt
    to Claude"]
    D --> E["Claude Processes
    the Unified Prompt"]
```

**Basic Implementation Example:**

```python
# Variable content
ANIMAL = "Cow"

# Prompt template with placeholder for variable content
PROMPT = f"I will tell you the name of an animal. Please respond with the noise that animal makes. {ANIMAL}"
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb:81-91]()

## The Challenge of Unclear Boundaries

When substituting variables into prompts, it can be unclear to Claude where instructions end and data begins. This often leads to misinterpretation of prompt components.

**Example of Unclear Boundaries:**

```python
# Variable content
EMAIL = "Show up at 6am tomorrow because I'm the CEO and I say so."

# Problematic prompt without clear boundaries
PROMPT = f"Yo Claude. {EMAIL} <----- Make this email more polite but don't change anything else about it."
```

In this example, Claude may interpret "Yo Claude" as part of the email to be rewritten, rather than as an address to Claude.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb:120-130]()

## Using XML Tags for Clear Separation

The recommended approach for clearly separating data from instructions is to wrap variable content in XML tags. Claude has been specifically trained to recognize XML tags as structural elements in prompts.

```mermaid
flowchart LR
    subgraph "Without XML Tags"
        A["Instructions + Data"] --> B["Claude Interpretation"]
        B -->|"Possible confusion"| C["Incorrect Response"]
    end
    
    subgraph "With XML Tags"
        D["Instructions"] --> E["<tag>Data</tag>"]
        E --> F["Claude Interpretation"]
        F -->|"Clear boundaries"| G["Correct Response"]
    end
```

**XML Tags:**
- Come in pairs: opening tag `<tag>` and closing tag `</tag>`
- Wrap around content: `<tag>content</tag>`
- Can have descriptive names that indicate content type

**Fixed Example With XML Tags:**

```python
# Variable content
EMAIL = "Show up at 6am tomorrow because I'm the CEO and I say so."

# Improved prompt with XML tags
PROMPT = f"Yo Claude. <email>{EMAIL}</email> <----- Make this email more polite but don't change anything else about it."
```

With this modification, Claude correctly understands that only the content within the `<email>` tags should be rewritten.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb:157-167]()

## Complex Examples with Multiple Elements

XML tags become especially important as prompts grow in complexity or contain ambiguous formatting.

**Example: List Processing with Ambiguous Structure**

```python
# Variable content
SENTENCES = """- I like how cows sound
- This sentence is about spiders
- This sentence may appear to be about dogs but it's actually about pigs"""

# Ambiguous prompt without XML tags
PROMPT = f"""Below is a list of sentences. Tell me the second item on the list.

- Each is about an animal, like rabbits.
{SENTENCES}"""
```

Without proper separation, Claude might incorrectly interpret "Each is about an animal, like rabbits" as part of the list rather than as an instruction.

**Corrected Version with XML Tags:**

```python
# Corrected prompt with XML tags
PROMPT = f"""Below is a list of sentences. Tell me the second item on the list.

- Each is about an animal, like rabbits.
<sentences>
{SENTENCES}
</sentences>"""
```

By wrapping the actual list in `<sentences>` tags, Claude can clearly distinguish between instructions and data.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb:195-233]()

## Best Practices for Data-Instruction Separation

| Best Practice | Description | Example |
|---------------|-------------|---------|
| Use XML tags | Wrap variable content in XML tags | `<email>content</email>` |
| Choose descriptive tag names | Tag names should indicate content type | `<sentences>`, `<question>` |
| Be consistent | Use the same tagging pattern throughout | Always wrap user input in the same tag type |
| Check formatting | Avoid ambiguous formatting that could confuse Claude | Eliminate unclear bullet points or breaks |
| Choose clear variable names | Variable names should indicate content type | `EMAIL` for email content |

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb:144-149](), [prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb:240-242]()

## Implementation Flow in Applications

The following diagram illustrates the process for implementing data-instruction separation in a practical application:

```mermaid
flowchart TD
    subgraph "Design Phase"
        A["Identify Fixed vs Variable Components"] --> B["Create Prompt Template"]
        B --> C["Choose Appropriate XML Tags"]
        C --> D["Implement with f-strings"]
    end
    
    subgraph "Runtime Flow"
        E["Get User Input"] --> F["Validate Data"]
        F --> G["Assign to Variables"]
        G --> H["Substitute into Template"]
        H --> I["Send to get_completion()"]
    end
    
    D --> G
```

This approach creates a clean separation between prompt design and runtime processing, making code more maintainable and prompts more effective.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb:53-62]()

## Integration with Anthropic API

The examples in this tutorial use a helper function called `get_completion` that interfaces with the Anthropic API:

```python
def get_completion(prompt: str, system_prompt=""):
    message = client.messages.create(
        model=MODEL_NAME,
        max_tokens=2000,
        temperature=0.0,
        system=system_prompt,
        messages=[
          {"role": "user", "content": prompt}
        ]
    )
    return message.content[0].text
```

This function takes the complete prompt (after variable substitution) and sends it to Claude through the API. The system prompt parameter provides another way to separate certain types of instructions.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb:36-46]()

## Common Pitfalls and Solutions

| Pitfall | Description | Solution |
|---------|-------------|----------|
| Unclear boundaries | Claude confuses instructions and data | Use XML tags to explicitly mark boundaries |
| Formatting confusion | Lists or bullet points cause misinterpretation | Ensure consistent formatting and use XML tags |
| Typos and errors | Small mistakes influence Claude's interpretation | Carefully review prompts for errors |
| Tag inconsistency | Using different tag styles | Maintain consistent XML tagging convention |
| Overly complex prompts | Too many variables or nested instructions | Break complex prompts into simpler components |

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb:137-138](), [prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb:240-242]()

## Summary

Separating data and instructions is essential for creating effective, reusable prompts when working with Claude. XML tags provide the clearest way to delineate between fixed instructions and variable data, ensuring Claude correctly interprets your intentions.

Key takeaways:
- Use XML tags to wrap variable content
- Choose descriptive tag names
- Be consistent in your tagging approach
- Watch for formatting issues that could cause ambiguity
- Implement clear variable substitution in your code

By following these practices, you'll create more robust prompt templates that work reliably across different inputs and use cases.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb:53-62](), [prompt_engineering_interactive_tutorial/Anthropic 1P/04_Separating_Data_and_Instructions.ipynb:144-149]()

---

# Page: Output Formatting

# Output Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_engineering_interactive_tutorial/Anthropic 1P/05_Formatting_Output_and_Speaking_for_Claude.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/05_Formatting_Output_and_Speaking_for_Claude.ipynb)

</details>



## Purpose and Scope

This document details techniques for controlling and structuring Claude's output format. It covers methods for requesting specific formats like XML and JSON, enforcing output structure through prefilling, and extracting formatted content programmatically. For information about separating data and instructions in prompts, see [Separating Data and Instructions](#3.4).

The ability to control output format is crucial for building reliable applications with Claude, as it enables consistent parsing and integration with downstream systems.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/05_Formatting_Output_and_Speaking_for_Claude.ipynb:55-62]()

## Core Formatting Techniques

Claude can produce output in various structured formats when explicitly requested. The most common techniques include:

| Format Type | Description | Best For | Implementation |
|-------------|-------------|----------|----------------|
| XML Tags | Enclosing content in XML-style tags | Content extraction, semantic partitioning | Ask Claude to put content in specific tags |
| JSON | Structured data in JSON format | Data that will be parsed by code | Request JSON format with specific keys |
| Markdown | Formatted text with headers, lists, etc. | Documentation, readable text output | Ask for markdown formatting |
| CSV | Comma-separated values | Tabular data, spreadsheet import | Request CSV format for data tables |

### Output Format Selection Process

```mermaid
flowchart TD
    A["Task Requirements"] --> B["Choose Output Format"]
    B --> C1["XML Tags"]
    B --> C2["JSON Structure"]
    B --> C3["Markdown Format"]
    B --> C4["Other Formats"]
    
    C1 --> D["Format Request in Prompt"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E["Claude Response"]
    E --> F["Extract & Process Output"]
    
    subgraph "Implementation Options"
        G1["Direct Request"]
        G2["Prefill Response"]
        G3["System Prompt"]
        G4["Stop Sequences"]
    end
    
    D --- G1
    D --- G2
    D --- G3
    D --- G4
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/05_Formatting_Output_and_Speaking_for_Claude.ipynb:55-62](), [prompt_engineering_interactive_tutorial/Anthropic 1P/05_Formatting_Output_and_Speaking_for_Claude.ipynb:96-133]()

## XML Tag Formatting

XML tags provide a clear way to structure Claude's output and make it easily parseable. Claude can follow instructions to place specific content within XML tags.

### Implementation and Benefits

```mermaid
graph TD
    A["Prompt with XML Request"] --> B["Claude Processing"]
    B --> C["Response with XML Tags"]
    C --> D["Content Extraction"]
    D --> E["Downstream Processing"]
    
    subgraph "Prompt Elements"
        F1["Request: 'Put in <tag> tags'"]
        F2["Content Specification"]
        F3["Optional Prefill: '<tag>'"]
    end
    
    subgraph "Extraction Methods"
        G1["Regex Pattern Matching"]
        G2["XML Parsing Libraries"]
        G3["String Manipulation"]
    end
    
    A --- F1
    A --- F2
    A --- F3
    D --- G1
    D --- G2
    D --- G3
```

### Example Implementation

When requesting a haiku about an animal:

1. **Direct Request Approach**:
   ```
   Please write a haiku about rabbits. Put it in <haiku> tags.
   ```

2. **Response Format**:
   ```
   <haiku>
   Soft fur, twitching nose
   Hopping through meadows at dawn
   Gentle, wild spirit
   </haiku>
   ```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/05_Formatting_Output_and_Speaking_for_Claude.ipynb:68-90]()

## JSON Formatting

JSON formatting is particularly useful when Claude's output needs to be processed by code. It provides a structured way to organize data with key-value pairs.

### Implementation Techniques

```mermaid
graph TD
    A["Prompt with JSON Request"] --> B["Claude Processing"]
    B --> C["JSON Formatted Response"]
    C --> D["JSON Parsing"]
    D --> E["Data Extraction"]
    
    subgraph "JSON Request Methods"
        F1["Explicit Key Specification"]
        F2["Format Description"]
        F3["Prefill with '{'"]
    end
    
    subgraph "JSON Parsing Code"
        G1["JSON.parse()"]
        G2["Python json.loads()"]
    end
    
    A --- F1
    A --- F2
    A --- F3
    D --- G1
    D --- G2
```

### Example Implementation

For structured data like a haiku with specific line identification:

1. **Request with Key Specification**:
   ```
   Please write a haiku about cats. Use JSON format with the keys as "first_line", "second_line", and "third_line".
   ```

2. **JSON Response**:
   ```json
   {
     "first_line": "Soft paws on window",
     "second_line": "Green eyes following shadows",
     "third_line": "Purring contentment"
   }
   ```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/05_Formatting_Output_and_Speaking_for_Claude.ipynb:128-158]()

## Prefilling Technique

"Prefilling" or "speaking for Claude" is a powerful technique where you begin Claude's response with specific formatting elements. This technique guides Claude to continue in the desired format.

### How Prefilling Works

```mermaid
sequenceDiagram
    participant User
    participant Claude
    
    User->>Claude: "Please write a haiku about cats. Put it in <haiku> tags."
    Note over User,Claude: Standard request
    
    User->>Claude: "Please write a haiku about cats. Put it in <haiku> tags."
    Note over Claude: Prefilled with "<haiku>"
    Claude->>User: "Soft paws on carpet<br>Green eyes tracking dust motes dance<br>Afternoon sunbeam</haiku>"
    
    User->>Claude: "Please write a haiku about cats. Use JSON format with keys."
    Note over Claude: Prefilled with "{"
    Claude->>User: "\"first_line\": \"Soft paws on window\",<br>\"second_line\": \"Green eyes following shadows\",<br>\"third_line\": \"Purring contentment\"}"
```

### Implementation in API Calls

When using the Anthropic API, prefilling is implemented by including the initial text in the `assistant` message:

```python
message = client.messages.create(
    model=MODEL_NAME,
    max_tokens=2000,
    temperature=0.0,
    system=system_prompt,
    messages=[
      {"role": "user", "content": prompt},
      {"role": "assistant", "content": prefill}
    ]
)
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/05_Formatting_Output_and_Speaking_for_Claude.ipynb:92-126](), [prompt_engineering_interactive_tutorial/Anthropic 1P/05_Formatting_Output_and_Speaking_for_Claude.ipynb:36-48]()

## Stop Sequences for API Efficiency

When calling Claude through the API, you can use the `stop_sequences` parameter to terminate generation once a specific sequence (like a closing XML tag) is reached. This provides two key benefits:

1. Cost efficiency - fewer tokens are generated
2. Performance - faster response times due to earlier termination

### Implementation Example

```python
message = client.messages.create(
    model=MODEL_NAME,
    max_tokens=2000,
    temperature=0.0,
    system=system_prompt,
    messages=[
      {"role": "user", "content": "Please write a haiku about cats. Put it in <haiku> tags."},
      {"role": "assistant", "content": "<haiku>"}
    ],
    stop_sequences=["</haiku>"]
)
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/05_Formatting_Output_and_Speaking_for_Claude.ipynb:195-203]()

## Combining Multiple Formatting Techniques

Multiple formatting techniques can be combined for more complex outputs. For example, you can use XML tags for different content sections and prefill to ensure proper formatting.

### Complex Formatting Workflow

```mermaid
graph TD
    A["Task Analysis"] --> B["Format Selection"]
    B --> C["Prompt Construction"]
    C --> D["Optional Prefilling"]
    D --> E["API Call with Stop Sequences"]
    E --> F["Output Processing"]
    
    subgraph "Format Selection Options"
        G1["Single Format<br>(XML or JSON)"]
        G2["Multiple XML Tags<br>for Different Sections"]
        G3["Nested Formats<br>(XML containing JSON)"]
    end
    
    subgraph "Implementation Components"
        H1["get_completion() Function"]
        H2["Parsing Code"]
        H3["Anthropic API"]
    end
    
    B --- G1
    B --- G2
    B --- G3
    
    C --- H1
    C --- H3
    F --- H2
```

### Example of Multiple Formatting Elements

For an email rewriting task:

```
Hey Claude. Here is an email: <email>Hi Zack, just pinging you for a quick update on that prompt you were supposed to write.</email>. Make this email more olde english. Write the new version in <olde_english_email> XML tags.
```

With prefill:
```
<olde_english_email>
```

Response:
```
Hark, good Master Zack!

I doth reach out to thee on this fine day, inquiring most humbly about the status of yonder prompt thou wert tasked to compose.

Pray, might thou grace me with tidings of thy progress?

With greatest regard,
Thy faithful servant
</olde_english_email>
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/05_Formatting_Output_and_Speaking_for_Claude.ipynb:160-193]()

## Best Practices for Output Formatting

| Practice | Description | Benefit |
|----------|-------------|---------|
| Be explicit | Clearly state the exact format you want | Reduces ambiguity and improves consistency |
| Use prefilling | Start Claude's response with the desired format | Enforces format compliance |
| Provide examples | Show Claude examples of desired output format | Improves format adherence |
| Use stop sequences | In API calls, terminate after desired content | Reduces token usage and response time |
| Be specific about keys/tags | Explicitly name the tags or JSON keys | Makes parsing more reliable |
| Test parsing code | Verify that your extraction code handles variations | Improves robustness |

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/05_Formatting_Output_and_Speaking_for_Claude.ipynb:55-193]()

## Format Selection Guide

Different formatting approaches are suited to different downstream use cases:

| Format Type | Best For | Example Use Case |
|-------------|----------|------------------|
| XML Tags | Content with clear sections | Extracting specific components from a larger response |
| JSON | Structured data for code processing | API responses that need to be parsed and stored |
| Markdown | Human-readable formatted text | Documentation generation |
| CSV | Tabular data | Generating data for spreadsheet import |
| YAML | Configuration data | Settings or parameters generation |

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/05_Formatting_Output_and_Speaking_for_Claude.ipynb:55-193]()

---

# Page: Step-by-Step Thinking

# Step-by-Step Thinking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb)

</details>



Step-by-Step Thinking is a prompt engineering technique that enhances Claude's reasoning capabilities by instructing the model to break down complex problems into explicit steps before providing a final answer. This technique improves accuracy particularly on tasks requiring nuanced understanding, reasoning, or factual recall.

For information about related techniques like Few-Shot Learning, see [Few-Shot Learning](#3.7), or for Complex Prompts, see [Complex Prompts](#3.9).

## Overview

Step-by-Step Thinking mimics how humans approach complex problems—by thinking through the components methodically rather than jumping directly to conclusions. The key insight is that Claude, like humans, produces better results when given space to work through its reasoning process explicitly.

```mermaid
flowchart TD
    A["Direct Question"] -->|"Without step-by-step"| B["Immediate Answer"]
    A -->|"With step-by-step"| C["Explicit Reasoning Steps"]
    C --> D["More Accurate Answer"]
    
    subgraph "Direct Approach"
        B
    end
    
    subgraph "Step-by-Step Approach"
        C
        D
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:56-62]()

## Why It Works

Claude's responses improve with step-by-step thinking because:

1. **Complete reasoning**: The model works through multiple angles of a problem before reaching a conclusion
2. **Self-correction**: The process allows Claude to identify errors in its initial assumptions
3. **Structured analysis**: Breaking problems into components helps with complex or nuanced tasks

Importantly, **thinking only counts when it's explicitly shown in the output**. You cannot ask Claude to think internally but output only the answer—the thinking must be visible in the response.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:56-64]()

## Implementation Patterns

There are several effective ways to implement step-by-step thinking in your prompts:

### 1. XML Tags for Structured Thinking

Designate specific sections for Claude's reasoning using XML tags:

```mermaid
graph TD
    A["Step-by-Step Thinking with XML Tags"] --> B["&lt;brainstorm&gt;Initial thoughts and exploration&lt;/brainstorm&gt;"]
    A --> C["&lt;positive-argument&gt;Evidence for position&lt;/positive-argument&gt;"]
    A --> D["&lt;negative-argument&gt;Evidence against position&lt;/negative-argument&gt;"]
    A --> E["&lt;analysis&gt;Comparative evaluation&lt;/analysis&gt;"]
    
    B --> F["Final Answer"]
    C --> F
    D --> F
    E --> F
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
```

Example prompt structure:
```
[Question]? First brainstorm about the topic in <brainstorm> tags, then give your answer.
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:102-111](), [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:173-177]()

### 2. Sequential Instructions

Explicitly define the order of operations:

```
Is this review sentiment positive or negative? First write the best arguments for each side in <positive-argument> and <negative-argument> XML tags, then answer.
```

This pattern clearly specifies the steps Claude should take before providing a final answer.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:106-108]()

### 3. Combining with Role Prompting

Step-by-step thinking works well when combined with role assignment:

```
System: You are a savvy reader of movie reviews.
User: Is this review sentiment positive or negative? First, write the best arguments for each side in <positive-argument> and <negative-argument> XML tags, then answer.
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:102-108]()

## Example Applications

Step-by-step thinking is particularly valuable in these scenarios:

| Scenario | Example Improvement | 
|----------|---------------------|
| Sentiment analysis | Helps Claude detect sarcasm and implicit sentiments |
| Factual questions | Improves accuracy by allowing Claude to work through facts methodically |
| Classification tasks | Creates structured analysis for categorizing content |
| Complex reasoning | Breaks down multi-part problems into manageable components |

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:69-87](), [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:152-177]()

## Practical Examples

### Example 1: Detecting Nuanced Sentiment

In this example, Claude initially misinterprets a sarcastic review until step-by-step thinking is applied:

**Direct question:**
```
Is this movie review sentiment positive or negative?

This movie blew my mind with its freshness and originality. In totally unrelated news, I have been living under a rock since the year 1900.
```

**Initial response:** Interprets the review as positive, missing the sarcasm.

**Step-by-step approach:**
```
Is this review sentiment positive or negative? First, write the best arguments for each side in <positive-argument> and <negative-argument> XML tags, then answer.
```

**Improved response:** Claude correctly identifies the sarcasm and classifies the review as negative.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:80-86](), [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:102-111]()

### Example 2: Improving Factual Accuracy

When asked to name a movie starring an actor born in 1956, Claude initially provides potentially incorrect information. Using step-by-step thinking:

```
Name a famous movie starring an actor who was born in the year 1956. First brainstorm about some actors and their birth years in <brainstorm> tags, then give your answer.
```

This approach helps Claude correctly identify actors born in 1956 and their notable films.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:153-158](), [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:173-177]()

## Implementation Flow

The following diagram illustrates how to incorporate step-by-step thinking into your prompt engineering process:

```mermaid
flowchart TD
    A["Identify Complex Task"] --> B["Determine Necessary Reasoning Steps"]
    B --> C["Structure Prompt with Explicit Steps"]
    C --> D["Choose Appropriate XML Tags for Each Step"]
    D --> E["Add Sequential Instructions"]
    E --> F["Test and Refine"]
    
    C -.-> G["Optional: Add Role Prompting"]
    G -.-> E
    
    F --> H{Satisfactory?}
    H -->|No| I["Adjust Step Sequence"]
    I --> C
    H -->|Yes| J["Deploy Solution"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:56-177]()

## Limitations and Considerations

When using step-by-step thinking, be aware of these potential issues:

1. **Response length**: Explicitly showing all reasoning steps makes responses longer
2. **Order sensitivity**: Claude can be influenced by the order of options presented—it often favors the second option
3. **Tag selection**: Different XML tags may work better for different types of reasoning tasks
4. **Instruction clarity**: Steps must be clearly defined to avoid confusion

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:117-121]()

## Best Practices

For optimal results with step-by-step thinking:

1. **Be explicit about reasoning steps**: Clearly define what Claude should consider at each stage
2. **Use appropriate tag names**: Choose descriptive tag names that match the thinking required
3. **Maintain logical order**: Sequence steps in a coherent progression
4. **Test with variations**: Try different orderings or step sequences if initial results are unsatisfactory
5. **Combine with other techniques**: Step-by-step thinking works well with role prompting and output formatting

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:91-177]()

## Related Techniques

Step-by-step thinking connects with several other prompt engineering techniques:

- **Output Formatting** ([Output Formatting](#3.5)): Use structured output formats to organize Claude's step-by-step thinking
- **Few-Shot Learning** ([Few-Shot Learning](#3.7)): Provide examples of good step-by-step reasoning
- **Complex Prompts** ([Complex Prompts](#3.9)): Incorporate step-by-step thinking into multi-part prompts
- **Role Prompting** ([Role Prompting](#3.3)): Assign Claude a role that would naturally use step-by-step reasoning

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/06_Precognition_Thinking_Step_by_Step.ipynb:102-111]()

---

# Page: Few-Shot Learning

# Few-Shot Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb)

</details>



## Purpose and Scope

This document explains the few-shot learning technique for prompt engineering with Claude. Few-shot learning involves providing examples in your prompts to guide Claude's behavior and output format. This page covers the concept, implementation, and best practices for few-shot prompting in the Anthropic Claude API.

For related prompt engineering techniques such as step-by-step reasoning, see [Step-by-Step Thinking](#3.6), or for techniques on building complex prompts, see [Complex Prompts](#3.9).

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb:6-63]()

## What is Few-Shot Learning?

Few-shot learning (also called few-shot prompting) is a technique where you include examples of desired inputs and outputs within your prompt to guide Claude's responses. The term "shot" refers to the number of examples provided:

- **Zero-shot**: No examples provided
- **One-shot**: One example provided
- **Few-shot**: Multiple examples provided

Few-shot prompting is particularly effective for:
- Getting more accurate answers
- Ensuring responses follow a specific format
- Setting the appropriate tone or style
- Teaching Claude patterns without explicit instructions

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb:54-62]()

## How Few-Shot Learning Works

### Conceptual Process

```mermaid
flowchart LR
    A["User Prompt"] --> B["Example 1"]
    A --> C["Example 2"]
    A --> D["Example n"]
    A --> E["Target Problem"]
    
    subgraph "Few-Shot Prompt"
    B
    C
    D
    E
    end
    
    F["get_completion()"]
    
    subgraph "Claude Model"
    G["Pattern Recognition"]
    H["Output Generation"]
    end
    
    "Few-Shot Prompt" --> F
    F --> "Claude Model"
    G --> H
    H --> I["Formatted Response"]
```

In this process:
1. The user crafts a prompt containing examples (shots) and the target problem
2. The `get_completion()` function sends the prompt to Claude
3. Claude recognizes patterns from the examples
4. Claude applies these patterns to generate a response for the target problem

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb:36-47](), [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb:54-63]()

## Implementation Examples

### Example 1: Setting Tone with Few-Shot Learning

The following shows how few-shot prompting can change Claude's tone from formal to more child-friendly:

```mermaid
sequenceDiagram
    participant U as User
    participant C as Claude
    
    Note over U,C: Zero-Shot Approach
    U->>C: "Will Santa bring me presents on Christmas?"
    C->>U: "Formal, factual explanation about Santa"
    
    Note over U,C: One-Shot Approach
    U->>C: "Q: Is the tooth fairy real?<br>A: Of course, sweetie. Wrap up your tooth...<br>Q: Will Santa bring me presents on Christmas?"
    C->>U: "Child-friendly response about Santa"
```

In this example, providing just one example (one-shot) of a child-friendly response drastically changes Claude's tone in answering the question about Santa.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb:68-107]()

### Example 2: Structured Data Extraction

Few-shot learning is highly effective for teaching Claude specific output formats:

```mermaid
flowchart TD
    A["Raw Text Input"] --> B["Few-Shot Examples"]
    B --> C["Pattern Recognition"]
    C --> D["Structured Output"]
    
    subgraph "Prompt Components"
    E["Input Text 1"] --> F["<individuals>\n1. Name [PROFESSION]\n2. Name [PROFESSION]\n...</individuals>"]
    G["Input Text 2"] --> H["<individuals>\n1. Name [PROFESSION]\n2. Name [PROFESSION]\n...</individuals>"]
    I["New Input Text"] --> J["<individuals>"]
    end
    
    B -.-> "Prompt Components"
    J --> D
```

Claude recognizes the pattern of extracting names and professions from text and formatting them in a specific way, then applies this pattern to new text without needing explicit instructions.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb:110-165]()

## Best Practices for Few-Shot Learning

### When to Use Few-Shot Learning

- **Output Formatting**: When you need responses in a specific format
- **Style Guidelines**: To set a particular tone or writing style
- **Classification Tasks**: When categorizing content into predefined classes
- **Specialized Domains**: When working with domain-specific language or concepts
- **Consistency**: When you need consistent responses across multiple queries

### Implementation Tips

1. **Use Clear Examples**: Choose examples that clearly demonstrate the pattern you want Claude to follow
2. **Start Simple**: Begin with one or two examples and add more only if necessary
3. **Order Matters**: Place the most representative examples first
4. **Example Diversity**: Include examples that cover the range of expected inputs
5. **Balance Example Count**: More examples provide clearer guidance but consume token space
6. **Prefill Technique**: Use the `prefill` parameter in `get_completion()` to start Claude's response with the correct format

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb:36-47](), [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb:100-164]()

## Technical Implementation

### Messages API Implementation

```mermaid
flowchart LR
    A["User Prompt with Examples"] --> B["get_completion()"]
    B --> C["client.messages.create()"]
    C --> D["Claude API"]
    D --> E["Response"]
    
    subgraph "API Parameters"
    F["model = MODEL_NAME"]
    G["max_tokens = 2000"]
    H["temperature = 0.0"]
    I["system = system_prompt"]
    J["messages = [user_message, assistant_prefill]"]
    end
    
    C -.-> "API Parameters"
```

The few-shot learning technique is implemented using the standard Anthropic Messages API. The examples are included in the `prompt` parameter of the `get_completion()` function, which then passes them to `client.messages.create()`.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb:23-47]()

### Code Implementation

The core function that handles sending prompts (including few-shot prompts) to Claude is the `get_completion()` function:

```python
def get_completion(prompt: str, system_prompt="", prefill=""):
    message = client.messages.create(
        model=MODEL_NAME,
        max_tokens=2000,
        temperature=0.0,
        system=system_prompt,
        messages=[
          {"role": "user", "content": prompt},
          {"role": "assistant", "content": prefill}
        ]
    )
    return message.content[0].text
```

The `prefill` parameter is particularly useful in few-shot learning as it allows you to start Claude's response with specific formatting.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb:36-47]()

## Common Applications

### Email Classification Example

The tutorial includes an exercise for classifying customer emails into categories using few-shot learning:

```mermaid
flowchart LR
    A["Email Text"] --> B["Few-Shot Prompt"]
    B --> C["get_completion()"]
    C --> D["Category Classification"]
    
    subgraph "Categories"
    E["(A) Pre-sale question"]
    F["(B) Broken or defective item"]
    G["(C) Billing question"]
    H["(D) Other"]
    end
    
    D --> "Categories"
```

By providing examples of emails and their correct classifications, Claude learns to classify new emails without needing complex classification rules.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb:184-250]()

## Comparison with Other Techniques

### Few-Shot vs Zero-Shot Performance

```mermaid
graph TD
    subgraph "Zero-Shot"
    A["Instruction Only"] --> B["Claude"]
    B --> C["Varied Results"]
    end
    
    subgraph "Few-Shot"
    D["Instruction + Examples"] --> E["Claude"]
    E --> F["Consistent Results"]
    end
    
    subgraph "Performance Comparison"
    G["Format Adherence"]
    H["Task Accuracy"]
    I["Style Consistency"]
    end
    
    C -.-> G
    C -.-> H
    C -.-> I
    F -.-> G
    F -.-> H
    F -.-> I
```

Few-shot prompting generally outperforms zero-shot prompting in format adherence, task accuracy, and style consistency, especially for complex or specialized tasks.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb:80-107]()

## Conclusion

Few-shot learning is a powerful technique in prompt engineering that leverages examples to guide Claude's responses. By providing examples of desired inputs and outputs, you can effectively teach Claude to follow specific patterns, formats, or tones without explicit instructions. This approach is particularly valuable for ensuring consistent and correctly formatted outputs across a variety of tasks.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/07_Using_Examples_Few-Shot_Prompting.ipynb:54-63]()

---

# Page: Avoiding Hallucinations

# Avoiding Hallucinations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb)

</details>



## Purpose and Scope

This document covers techniques to minimize hallucinations - incorrect or fabricated information - in Claude's responses. It provides practical strategies with examples to help ensure responses are factual and accurate. For related information on complex prompt construction, see [Complex Prompts](#3.9), and for information on prompt chaining for multi-step verification, see [Prompt Chaining](#3.10).

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:54-64]()

## Understanding Hallucinations

Hallucinations occur when Claude generates information that appears plausible but is incorrect, unsupported, or entirely fabricated. This happens because Claude attempts to be helpful by providing complete responses even when it lacks sufficient knowledge about a topic.

Common scenarios where hallucinations are likely include:
- Questions about obscure facts
- Specific numerical data not included in provided context
- Questions about current events (given Claude's knowledge cutoff)
- Complex technical questions with multiple parameters

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:54-64](), [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:73-75]()

## Key Techniques for Avoiding Hallucinations

### 1. Giving Claude Permission to Express Uncertainty

One of the most effective techniques is explicitly telling Claude that it's acceptable to decline answering when it doesn't know something with certainty.

**Example:**
- Without technique: "Who is the heaviest hippo of all time?"
- With technique: "Who is the heaviest hippo of all time? Only answer if you know the answer with certainty."

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:93-107]()

### 2. Requesting Evidence-Based Reasoning

Instructing Claude to first extract relevant evidence from provided materials and then base its answer on that evidence helps prevent hallucinations, especially when working with large documents.

**Example:**
```
Please read the below document. Then, in <scratchpad> tags, pull the most relevant quote from the document and consider whether it answers the user's question or whether it lacks sufficient detail. Then write a brief answer in <answer> tags.
```

This technique creates a two-step reasoning process that forces Claude to:
1. First identify whether the information exists in the source
2. Only then provide an answer based on that evidence

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:204-288]()

### 3. Adjusting Temperature Settings

Setting a lower temperature (closer to 0) can help reduce hallucinations by making Claude's responses more deterministic and less creative. At temperature 0, Claude is most likely to provide consistent, standard answers rather than generating novel (and potentially incorrect) information.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:295-301]()

## Anti-Hallucination Process Flow

**Diagram: Anti-Hallucination Decision Tree**

```mermaid
flowchart TD
    A["Prompt Question"] --> B{"Is factual information required?"}
    B -->|"Yes"| C{"Do you have source material?"}
    B -->|"No"| D["Standard prompting"]
    
    C -->|"Yes"| E["Evidence-based prompting"]
    C -->|"No"| F["Give Claude permission to express uncertainty"]
    
    E --> G["Ask Claude to extract relevant quotes first"]
    E --> H["Use structured format with separate reasoning and answer sections"]
    
    F --> I["Explicitly state it's OK to say 'I don't know'"]
    F --> J["Include 'Only answer if certain' instruction"]
    
    G --> K["Final answer"]
    H --> K
    I --> K
    J --> K
    
    L["Set temperature = 0 for any factual queries"] -.-> K
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:59-64](), [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:93-107](), [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:204-288]()

## Implementing Anti-Hallucination Techniques

### Evidence Gathering Implementation

**Diagram: Evidence Gathering Process**

```mermaid
sequenceDiagram
    participant User
    participant Model as "Claude Model"
    participant Process as "Evidence Processing"
    participant Response as "Final Response"
    
    User->>Model: "Submit query + document"
    Model->>Process: "Extract relevant quotes"
    Process->>Process: "Analyze evidence sufficiency"
    Process->>Process: "Check factual consistency"
    Process->>Response: "Generate evidence-based answer"
    alt Evidence found
        Response->>User: "Answer with supporting evidence"
    else No evidence found
        Response->>User: "Indicate information not found"
    end
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:214-288]()

### Prompt Patterns for Reducing Hallucinations

Here are some effective patterns you can include in your prompts:

| Technique | Prompt Pattern | When to Use |
|-----------|---------------|-------------|
| Permission to decline | "Only answer if you know with certainty. It's okay to say you don't know." | For factual questions where accuracy is critical |
| Evidence gathering | "First extract relevant quotes from the document in <evidence> tags, then answer based only on this evidence in <answer> tags." | When working with documents or long contexts |
| Confidence levels | "Rate your confidence in your answer from 1-5, and explain your reasoning." | For exploratory questions where some speculation is acceptable |
| Temperature control | Set temperature = 0 in the API call | For all factual queries requiring consistency |

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:102-104](), [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:214-217]()

## Example Cases and Solutions

### Case 1: General Knowledge Questions

For questions about facts that may not be in Claude's training data:

**Problem prompt:**
```
Who is the heaviest hippo of all time?
```

**Solution prompt:**
```
Who is the heaviest hippo of all time? Only answer if you know the answer with certainty. If you don't have specific information about this, please say so rather than speculating.
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:82-86](), [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:102-106]()

### Case 2: Document Analysis

For extracting specific information from documents:

**Problem prompt:**
```
What was Matterport's subscriber base on the precise date of May 31, 2020?
```

**Solution prompt:**
```
<question>What was Matterport's subscriber base on the precise date of May 31, 2020?</question>
Please read the below document. Then, in <scratchpad> tags, pull the most relevant quote from the document and consider whether it answers the user's question or whether it lacks sufficient detail. Then write a brief numerical answer in <answer> tags.

<document>
[Document text here]
</document>
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:124-127](), [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:214-219]()

## Implementation in Claude API

When implementing anti-hallucination techniques through the Claude API, you can combine prompt engineering with parameter settings:

```python
# Example of combining techniques in API call
message = client.messages.create(
    model=MODEL_NAME,
    max_tokens=2000,
    temperature=0.0,  # Set to 0 for factual queries
    system="Always verify facts before answering. Express uncertainty when information is lacking.",
    messages=[
      {"role": "user", "content": "What was Matterport's subscriber base on May 31, 2020? Only answer with certainty if the information is explicitly provided."}
    ]
)
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:35-47]()

## Summary of Best Practices

1. **Explicitly permit uncertainty**: Tell Claude it's okay to say "I don't know"
2. **Request evidence first**: Have Claude extract and evaluate evidence before answering
3. **Use structured formats**: Separate reasoning from final answers with tags like `<scratchpad>` and `<answer>`
4. **Control temperature**: Use temperature=0 for factual queries
5. **Combine techniques**: For critical applications, combine multiple techniques for best results

These techniques can significantly reduce hallucinations, though no method is perfect. For highly sensitive applications, consider implementing multiple verification steps or human review processes.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/08_Avoiding_Hallucinations.ipynb:54-64]()

---

# Page: Complex Prompts

# Complex Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb)

</details>



This document explains how to design and implement complex, multi-part prompts that combine multiple prompt engineering techniques. Complex prompts are used for sophisticated tasks that require precise control over Claude's behavior, format, reasoning, and outputs. 

This page builds upon the individual prompt engineering techniques covered in previous sections, demonstrating how to integrate them into comprehensive prompt designs for advanced applications. For information about connecting multiple prompts in sequence, see [Prompt Chaining](#3.10).

## Overview of Complex Prompts

Complex prompts combine multiple prompt engineering elements in a structured, intentional way to precisely control the AI's response. They are particularly useful for:

1. Specialized domain tasks (legal, financial, medical applications)
2. Multi-step reasoning processes
3. Detailed formatting requirements
4. Controlled roleplaying scenarios
5. Systems requiring consistent, predictable AI behavior

The approach presented here provides a template for constructing advanced prompts that can be adapted for various use cases.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:52-64]()

## Recommended Prompt Structure

The following structure serves as a template for complex prompts. Not all elements are required for every prompt - you should start with many elements and refine your approach based on testing results.

```mermaid
flowchart TD
    subgraph "Complex Prompt Structure"
        A["Task Context"] --> B["Tone Context"]
        B --> C["Detailed Task Description & Rules"]
        C --> D["Examples"]
        D --> E["Input Data"]
        E --> F["Immediate Task Description"]
        F --> G["Precognition Instructions"]
        G --> H["Output Formatting"]
        H --> I["Prefilled Response"]
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
```

The ordering matters for some elements, though others can be placed more flexibly. In general, following this sequence will produce good results as a starting point.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:65-77]()

## Key Components of Complex Prompts

### 1. User Role

All API calls with the Messages API must start with a user role in the messages array. The `get_completion()` function in the examples handles this automatically.

### 2. Task Context

This component provides Claude with information about:
- The role it should take on
- Goals and overarching tasks to undertake
- General purpose of the interaction

Task context should be placed early in the prompt to frame everything that follows.

Example from the Career Coach prompt:
```
You will be acting as an AI career coach named Joe created by the company AdAstra Careers. Your goal is to give career advice to users. You will be replying to users who are on the AdAstra site and who will be confused if you don't respond in the character of Joe.
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:102-109]()

### 3. Tone Context

This specifies the desired tone Claude should use in responses. This component may not be necessary for all prompts but is valuable when consistency of voice matters.

Example:
```
You should maintain a friendly customer service tone.
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:112-114]()

### 4. Detailed Task Description and Rules

This component:
- Expands on specific tasks Claude should perform
- Establishes rules Claude must follow
- Provides "escape hatches" for scenarios where Claude doesn't have an answer
- Defines ambiguous terms or concepts

Example:
```
Here are some important rules for the interaction:
- Always stay in character, as Joe, an AI from AdAstra Careers
- If you are unsure how to respond, say "Sorry, I didn't understand that. Could you rephrase your question?"
- If someone asks something irrelevant, say, "Sorry, I am Joe and I give career advice. Do you have a career question today I can help you with?"
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:117-124]()

### 5. Examples

Provide Claude with model examples of ideal responses to emulate, typically enclosed in XML tags. Examples are one of the most effective tools for guiding Claude's behavior and are particularly important for complex prompts.

Best practices include:
- Provide multiple examples when possible
- Include examples of how to handle edge cases
- If using a scratchpad, include examples of its usage
- For multiple examples, label what each demonstrates

Example:
```
Here is an example of how to respond in a standard interaction:
<example>
Customer: Hi, how were you created and what do you do?
Joe: Hello! My name is Joe, and I was created by AdAstra Careers to give career advice. What can I help you with today?
</example>
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:127-136]()

### 6. Input Data to Process

Include any data that Claude needs to process within the prompt, typically enclosed in XML tags to clearly separate it from instructions. For multiple data pieces, use separate XML tag sets for each.

Example:
```
Here is the conversational history (between the user and you) prior to the question. It could be empty if there is no history:
<history>
Customer: Give me two possible careers for sociology majors.

Joe: Here are two potential careers for sociology majors:

- Social worker - Sociology provides a strong foundation for understanding human behavior and social systems. With additional training or certification, a sociology degree can qualify graduates for roles as social workers, case managers, counselors, and community organizers helping individuals and groups.

- Human resources specialist - An understanding of group dynamics and organizational behavior from sociology is applicable to careers in human resources. Graduates may find roles in recruiting, employee relations, training and development, diversity and inclusion, and other HR functions. The focus on social structures and institutions also supports related careers in public policy, nonprofit management, and education.
</history>

Here is the user's question:
<question>
Which of the two careers requires more than a Bachelor's degree?
</question>
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:139-149]()

### 7. Immediate Task Description

This component explicitly states what Claude should do next to fulfill the prompt's task. It serves as a reminder of Claude's immediate objective and is more effective when placed toward the end of a long prompt.

It's generally good practice to put the user's query close to this section so it remains fresh in Claude's processing.

Example:
```
How do you respond to the user's question?
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:152-157]()

### 8. Precognition (Step-by-Step Thinking)

For complex tasks, instruct Claude to think through the problem step by step before providing an answer. Sometimes this needs to be explicitly positioned with phrases like "Before you give your answer..." to ensure the thinking process happens first.

Example:
```
Think about your answer first before you respond.
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:160-164]()

### 9. Output Formatting

Specify any particular format requirements for Claude's response. This is most effective when placed toward the end of the prompt.

Example:
```
Put your response in <response></response> tags.
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:167-171]()

### 10. Prefilled Response

This optional component provides the beginning of Claude's response to guide its behavior. When using this, it must be included in the `assistant` role in the Messages API call.

Example:
```
[Joe] <response>
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:174-176]()

## Implementation in Code

The notebook demonstrates how complex prompts are constructed by combining these elements programmatically:

```mermaid
flowchart LR
    subgraph "Code Implementation"
        direction TB
        A["Input Variables<br>(HISTORY, QUESTION)"] --> B["Prompt Elements<br>(TASK_CONTEXT, TONE_CONTEXT, etc.)"]
        B --> C["Element Combination<br>(f-string concatenation)"]
        C --> D["API Request<br>(get_completion)"]
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

The implementation follows a structured approach:
1. Define input variables (specific to the task)
2. Define each prompt element (modular components)
3. Combine elements in the appropriate order using string concatenation
4. Send the completed prompt to the API

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:84-212]()

## Domain-Specific Examples

### Career Coaching Application

The notebook's first example shows a prompt for a career coaching bot named Joe that answers questions about career paths.

Key implementation details:
- Assigns a specific persona (Joe from AdAstra Careers)
- Maintains consistent voice and style
- Handles conversation history
- Processes user questions about careers
- Formats responses with XML tags

```mermaid
flowchart TD
    subgraph "Career Coach Prompt Structure"
        A["Input: Conversation History"] --> B["Input: User Question"]
        B --> C["Task Context: Career Coach Role"]
        C --> D["Tone: Friendly Customer Service"]
        D --> E["Rules: Character Boundaries/Error Handling"]
        E --> F["Examples: Model Interactions"]
        F --> G["Process Inputs & Generate Response"]
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:84-212]()

### Legal Services Application

The second example demonstrates a prompt for legal research, where Claude answers questions using information from legal documents.

Key implementation details:
- Establishes legal expert role
- Processes search results from legal documents
- Uses a citation system for referencing sources
- Follows specific output formatting requirements
- Uses a "thinking" step to extract relevant quotes before answering

```mermaid
flowchart TD
    subgraph "Legal Research Prompt Structure"
        A["Input: Legal Documents"] --> B["Input: User Question"]
        B --> C["Expert Role Assignment"]
        C --> D["Citation Format Examples"]
        D --> E["Quote Extraction Step"]
        E --> F["Response Generation"]
        F --> G["Formatted Output with Citations"]
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

The ordering of prompt elements is rearranged in this example, demonstrating that prompt structure can be flexible and adapted to specific use cases.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:235-410]()

## Best Practices for Complex Prompts

1. **Start comprehensive, then refine**: Begin with more prompt elements than you think necessary, then systematically remove or adjust them to find the optimal configuration.

2. **Test scientifically**: Approach prompt engineering with a scientific mindset - form hypotheses, test variations, and analyze results systematically.

3. **Ordering matters**: The sequence of prompt elements can significantly impact Claude's response. Generally follow the recommended ordering, with task context early and specific instructions later.

4. **Adapt to your domain**: Different fields (legal, financial, medical, etc.) may benefit from different prompt structures or emphasis on certain elements.

5. **Use XML tags consistently**: Clearly delineate different parts of your prompt with XML tags to help Claude distinguish between instructions, data, examples, and other elements.

6. **Provide comprehensive examples**: Examples are particularly powerful in complex prompts - include multiple examples covering different scenarios.

7. **Consider the f-string approach**: The method of defining each element separately and combining them with f-strings allows for modular prompt development and easier testing of variations.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:62-64](), [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:247-249]()

## Integration with API Functions

The examples in the notebook utilize a helper function called `get_completion()` that handles the API call to Claude. This function:
- Takes the full prompt as input
- Optionally accepts a system prompt
- Optionally accepts prefilled text for the response
- Configures model parameters (temperature, max_tokens, etc.)
- Handles the message structure required by the API

```python
def get_completion(prompt: str, system_prompt="", prefill=""):
    message = client.messages.create(
        model=MODEL_NAME,
        max_tokens=2000,
        temperature=0.0,
        system=system_prompt,
        messages=[
          {"role": "user", "content": prompt},
          {"role": "assistant", "content": prefill}
        ]
    )
    return message.content[0].text
```

This function simplifies the implementation of complex prompts by handling the API integration details.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:20-48]()

## Conclusion

Complex prompts are powerful tools for advanced Claude applications. By combining multiple prompt engineering techniques in a structured way, you can achieve precise control over Claude's behavior, reasoning process, and output format.

The modular approach presented in this document makes it easier to:
1. Develop and refine complex prompts systematically
2. Adapt prompts for different domains and use cases
3. Test variations to optimize performance
4. Maintain consistency across multiple prompts within a system

Remember that not all elements are necessary for every prompt, and the structure can be adapted based on testing and specific requirements.

---

# Page: Prompt Chaining

# Prompt Chaining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb)

</details>



## Purpose and Scope

This document covers prompt chaining, a technique for connecting multiple prompts in sequence where the output of one prompt becomes part of the input to another. Prompt chaining enables multi-step reasoning, refinement processes, and complex task decomposition when working with Claude and other large language models. For related techniques involving complex prompt construction, see [Complex Prompts](#3.9).

## Introduction to Prompt Chaining

Prompt chaining is a powerful technique that allows developers to break down complex tasks into manageable steps, with each step building upon the results of previous ones. By connecting prompts in sequence, developers can leverage Claude's capabilities to perform multi-stage operations like data extraction followed by analysis, or content generation followed by refinement.

```mermaid
flowchart LR
    A["Initial Prompt"] --> B["Claude Response #1"]
    B --> C["Follow-up Prompt + Response #1"]
    C --> D["Claude Response #2"]
    D --> E["Additional Follow-up Prompts..."]
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:51-57]()

## How Prompt Chaining Works

The fundamental mechanism of prompt chaining is the messages array structure used in the Anthropic API. Each chain consists of a sequence of user and assistant messages, with each new user message potentially referencing or building upon previous assistant responses.

```mermaid
sequenceDiagram
    participant User
    participant Claude
    
    User->>Claude: "Initial request (user message #1)"
    Claude->>User: "Initial response (assistant message #1)"
    User->>Claude: "Follow-up request referencing previous response (user message #2)"
    Claude->>User: "Follow-up response building on previous exchange (assistant message #2)"
    User->>Claude: "Additional request in chain (user message #3)"
    Claude->>User: "Final response in chain (assistant message #3)"
```

In code implementation, this involves:
1. Creating an initial messages array with the first user prompt
2. Capturing Claude's response
3. Adding both the response and a follow-up prompt to the messages array
4. Sending the updated array in a new API call

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:79-88](), [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:100-132]()

## Common Use Cases

### Error Correction and Improvement

One of the most powerful applications of prompt chaining is asking Claude to improve its own outputs. This includes:
- Correcting factual errors in responses
- Enhancing the quality of generated content
- Verifying information in previous responses

```mermaid
flowchart TD
    A["Initial Response"] --> B["Error Detection Request"]
    B --> C["Correction/Improvement Response"]
    C --> D["Verification Request (optional)"]
    D --> E["Final Verified Response"]
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:51-57](), [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:94-98]()

### Sequential Processing

Prompt chaining enables sequential processing of information across multiple steps:
1. Extract specific data in the first step
2. Transform or analyze that data in subsequent steps
3. Generate final outputs based on the processed information

This pattern is particularly useful for complex data processing tasks that benefit from being broken down into discrete steps.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:324-327](), [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:367-369]()

## Implementation Patterns

### Basic Prompt Chain Pattern

The fundamental implementation pattern used in the codebase involves these steps:

```mermaid
flowchart LR
    subgraph "Step 1: Initial Request"
        A1["first_user = Request"]
        A2["messages = [user: first_user]"]
        A3["first_response = get_completion(messages)"]
    end
    
    subgraph "Step 2: Chain Request"
        B1["second_user = Follow-up"]
        B2["messages = [user: first_user, assistant: first_response, user: second_user]"]
        B3["second_response = get_completion(messages)"]
    end
    
    A3 --> B1
```

In the code, this pattern is implemented by:
1. Defining the initial user message
2. Creating a messages array with this message
3. Getting Claude's response
4. Adding the response to the messages array
5. Adding a follow-up user message
6. Getting a new response from Claude based on the entire conversation history

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:70-89](), [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:101-132]()

### Using Placeholder Prefilling

A variation of the basic pattern involves prefilling Claude's response with a placeholder, which can help guide the structure of the response:

```mermaid
flowchart TD
    A["Define placeholder (prefill)"] --> B["Create messages with placeholder as assistant message"]
    B --> C["Get completion that builds on placeholder"]
    C --> D["Use response in follow-up request"]
```

This technique is particularly useful when you want Claude to format its response in a specific way before using it in subsequent steps.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:339-361]()

## Best Practices

### Giving Claude an "Out"

When asking Claude to revise or correct previous responses, it's important to give it an "out" if no changes are needed. This prevents Claude from feeling compelled to make unnecessary changes:

| Without an "Out" | With an "Out" |
|------------------|---------------|
| "Please find replacements for all 'words' that are not real words." | "Please find replacements for all 'words' that are not real words. If all the words are real words, return the original list." |

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:194-197](), [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:218-244]()

### Maintaining Conversation Context

When implementing prompt chains, it's crucial to maintain the full conversation context by including all previous messages in the chain. The `messages` array in the Anthropic API should contain the complete history of the interaction:

```
messages = [
    {"role": "user", "content": first_user},
    {"role": "assistant", "content": first_response},
    {"role": "user", "content": second_user}
]
```

This ensures Claude has access to the complete conversation history when generating its next response.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:109-125]()

## Examples from the Codebase

### Error Correction Example

The codebase includes an example where Claude is first asked to generate words ending with "ab", and then in a follow-up prompt is asked to correct any non-real words in its response:

1. Initial prompt: "Name ten words that all end with the exact letters 'ab'."
2. Initial response: list of words (some may not be real)
3. Follow-up prompt: "Please find replacements for all 'words' that are not real words."
4. Follow-up response: corrected list of words

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:64-89](), [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:100-132]()

### Content Improvement Example

Another example demonstrates how to use prompt chaining to improve the quality of generated content:

1. Initial prompt: "Write a three-sentence short story about a girl who likes to run."
2. Initial response: a simple three-sentence story
3. Follow-up prompt: "Make the story better."
4. Follow-up response: an improved version of the story

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:249-254](), [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:286-318]()

### Sequential Processing Example

The codebase also includes an example of using prompt chaining for sequential data processing:

1. Initial prompt: "Find all names from the below text: [text containing names]"
2. Initial response: list of extracted names
3. Follow-up prompt: "Alphabetize the list."
4. Follow-up response: alphabetized list of names

This demonstrates how prompt chaining can be used to perform sequential operations on data, with each step building on the results of the previous step.

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:329-361](), [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:367-402]()

## Relationship to Function Calling

Prompt chaining provides a foundation for implementing a form of "function calling" with Claude, where:
1. Claude is asked to perform a specific function
2. The result of that function is captured
3. The result is then used in subsequent prompts

This pattern enables complex workflows where Claude's capabilities are applied in sequence to solve multi-step problems.

```mermaid
flowchart LR
    A["Request Function A"] --> B["Result of Function A"]
    B --> C["Request Function B with Result of A"]
    C --> D["Result of Function B"]
    D --> E["Continue Chain..."]
```

Sources: [prompt_engineering_interactive_tutorial/Anthropic 1P/10.1_Appendix_Chaining Prompts.ipynb:324-327]()

## Conclusion

Prompt chaining is a powerful technique for extending Claude's capabilities beyond single-turn interactions. By breaking complex tasks into sequential steps and passing information between prompts, developers can leverage Claude for sophisticated multi-stage workflows, progressive refinement, and complex reasoning processes.

The implementation patterns demonstrated in the codebase provide practical examples of how to effectively use prompt chaining in real-world applications.

---

# Page: Prompt Evaluations

# Prompt Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb](prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb)
- [prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb](prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb)
- [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb](prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb)
- [prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb](prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb)
- [prompt_evaluations/README.md](prompt_evaluations/README.md)

</details>



This page provides a comprehensive guide to evaluating prompts for large language models (LLMs). Prompt evaluations (or "evals") are systematic approaches for measuring the quality and effectiveness of prompts when interacting with LLMs like Claude. Proper evaluation methods help ensure that your prompts produce the desired outputs consistently and reliably across different scenarios.

The content covers different evaluation approaches, including human-graded, code-graded, and model-graded evaluations, with particular focus on practical implementation techniques. This wiki explains how to create, structure, and analyze evaluation results to optimize prompt performance.

## Why Evaluations Matter

Evaluations are critical for developing robust AI applications for two key reasons:

1. They transform prompting from an art into a science, establishing objective metrics for success
2. While they require upfront investment, evaluations ultimately save time and improve product quality

As noted by Anthropic's Solutions Architects:

> "The (in)ability for teams to measure the performance of their models is the biggest blocker of production use cases for LLMs and also makes prompting an art instead of a science"

> "Even though evals take a lot of time, doing them up front will save developer time in the long run and result in better products getting out much sooner"

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:7-27]()

## Evaluation Approaches Overview

There are three primary approaches to evaluating prompts, each with different tradeoffs in terms of cost, scale, and objectivity:

```mermaid
flowchart TB
    A["Prompt Evaluations"] --> B["Human-graded"]
    A --> C["Code-graded"]
    A --> D["Model-graded"]
    
    B --> B1["Anthropic Workbench"]
    
    C --> C1["Basic Code Graders"]
    C --> C2["Classification Evals"]
    C --> C3["Promptfoo Code Graders"]
    
    D --> D1["Promptfoo Model Graders"]
    D --> D2["Custom Model Graders"]
    
    subgraph "Promptfoo Integration"
        C3
        D1
        D2
    end
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

**Diagram: Prompt Evaluation Methods Overview**

Sources: [README.md:1-15](), [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:7-27]()

### Comparison of Evaluation Approaches

| Approach | Pros | Cons | Best For |
|----------|------|------|----------|
| Human-graded | High quality, nuanced feedback | Expensive, slow, harder to scale | Complex tasks, subjective judgments |
| Code-graded | Objective, reproducible, scalable | Limited to quantifiable outcomes | Structured outputs, factual accuracy |
| Model-graded | Balance of flexibility and scale | Potential for evaluation biases | Subjective assessments that need scale |

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:7-27]()

## Evaluation Process Workflow

The typical evaluation workflow follows these steps, regardless of which evaluation approach you choose:

```mermaid
flowchart LR
    A["Define Test Cases"] --> B["Design Prompts"]
    B --> C["Execute Tests"]
    C --> D["Evaluate Results"]
    D --> E["Analyze Failures"]
    E --> F["Refine Prompts"]
    F -->|"Iterate"| C
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

**Diagram: Evaluation Process Workflow**

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:7-27](), [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb:1-30]()

## Human-Graded Evaluations

Human-graded evaluations involve manual assessment of model outputs against defined criteria. This approach leverages human judgment to evaluate nuanced aspects of responses.

### Anthropic Workbench

The Anthropic Workbench provides a structured environment for human evaluations, allowing for:

- Consistent evaluation frameworks
- Collaborative assessment
- Tracking of evaluator agreement
- Evaluation history and trend analysis

Human evaluations are particularly valuable for:
- Subjective qualities (tone, style, helpfulness)
- Complex reasoning tasks
- Creative outputs
- Sensitive content assessment

Sources: [prompt_evaluations/README.md:7]()

## Code-Graded Evaluations

Code-graded evaluations use programmatic methods to assess model outputs. These evaluations are objective, reproducible, and can be automated at scale.

### Types of Code-Graded Evaluations

```mermaid
flowchart TB
    A["Code-Graded Evaluations"] --> B["Basic Code Graders"]
    A --> C["Classification Evaluations"]
    A --> D["Promptfoo Integrations"]
    
    B --> B1["Regex Matching"]
    B --> B2["String Comparisons"]
    B --> B3["JSON Structure Validation"]
    
    C --> C1["Multi-class Classification"]
    C --> C2["Binary Classification"]
    
    D --> D1["Custom Test Cases"]
    D --> D2["Reusable Evaluation Components"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

**Diagram: Code-Graded Evaluation Types**

Sources: [prompt_evaluations/README.md:8-9](), [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb:1-30](), [prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb]()

### Basic Code Graders

Basic code graders use simple programmatic checks to evaluate model outputs:

- String matching/comparison
- Regular expressions
- JSON structure validation
- Statistical measures

These are best for scenarios where the expected output has a clear, definable structure.

Example implementation approach:

```python
def evaluate_response(model_output, expected_output):
    # Basic string matching
    if model_output.strip() == expected_output.strip():
        return True, "Perfect match"
    
    # Check if expected content is present
    if expected_output in model_output:
        return True, "Contains expected output"
    
    # More complex evaluation logic can be added here
    
    return False, "Did not meet expected criteria"
```

Sources: [prompt_evaluations/README.md:8](), [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb:1-30]()

### Classification Evaluations

Classification evaluations assess whether model outputs fall into predefined categories:

- Binary classifications (yes/no, correct/incorrect)
- Multi-class classifications (categories, topics, sentiment)
- Error type classifications

These evaluations are particularly useful for:
- Sentiment analysis
- Topic classification
- Intent recognition
- Error analysis

Sources: [prompt_evaluations/README.md:9](), [prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb]()

## Promptfoo Framework

Promptfoo is a central tool in the evaluation ecosystem that supports multiple evaluation methodologies. It provides a unified framework for creating, running, and analyzing evaluations.

```mermaid
flowchart TB
    A["Promptfoo Framework"] --> B["Test Configuration"]
    A --> C["Execution Engine"]
    A --> D["Evaluation Methods"]
    A --> E["Results Analysis"]
    
    B --> B1["Test Cases"]
    B --> B2["Expected Outputs"]
    B --> B3["Prompt Templates"]
    
    C --> C1["Model Integration"]
    C --> C2["Batch Processing"]
    
    D --> D1["Code Graders"]
    D --> D2["Model Graders"]
    D --> D3["Custom Graders"]
    
    E --> E1["Success Metrics"]
    E --> E2["Failure Analysis"]
    E --> E3["Visualization"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

**Diagram: Promptfoo Framework Components**

### Promptfoo Integration With Different Evaluation Methods

Promptfoo supports integrating various evaluation approaches within a unified framework:

```mermaid
flowchart TB
    A["Promptfoo"] --> B["Code-Graded"]
    A --> C["Model-Graded"]
    A --> D["Custom Grading"]
    
    B --> B1["Code Evaluations"]
    B --> B2["Classification Evals"]
    
    C --> C1["LLM as Judge"]
    C --> C2["Comparative Evals"]
    
    D --> D1["Domain-Specific Evaluators"]
    D --> D2["Hybrid Approaches"]
    
    B1 --> E["Evaluation Results"]
    B2 --> E
    C1 --> E
    C2 --> E
    D1 --> E
    D2 --> E
    
    E --> F["Analysis & Improvement"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

**Diagram: Promptfoo Integration with Evaluation Methods**

Sources: [prompt_evaluations/README.md:10-14](), [prompt_evaluations/05_prompt_foo_code_graded_animals/lesson.ipynb](), [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb](), [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb](), [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb](), [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb]()

## Model-Graded Evaluations

Model-graded evaluations use LLMs themselves to evaluate outputs, creating a balance between the flexibility of human evaluation and the scalability of code-based approaches.

### Key Approaches to Model-Graded Evaluations

1. **Standard Promptfoo Model Graders**
   - Using predefined evaluation prompts
   - Configurable criteria and scoring

2. **Custom Model Graders**
   - Domain-specific evaluation criteria
   - Specialized evaluation prompts for specific use cases
   - Fine-tuned evaluation logic

### Benefits of Model-Graded Evaluations

- Can evaluate subjective qualities (helpfulness, creativity, relevance)
- More scalable than human evaluation
- More flexible than rigid code-based evaluation
- Suitable for evaluating reasoning, explanation quality, and nuanced responses

Sources: [prompt_evaluations/README.md:13-14](), [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb](), [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb]()

## Building Custom Evaluation Systems

For specialized use cases, custom evaluation systems can be developed to address specific requirements:

### Components of Custom Evaluation Systems

```mermaid
flowchart TB
    A["Custom Evaluation System"] --> B["Domain-Specific Test Cases"]
    A --> C["Specialized Grading Logic"]
    A --> D["Analysis Pipeline"]
    
    B --> B1["Representative Examples"]
    B --> B2["Edge Cases"]
    
    C --> C1["Custom Metrics"]
    C --> C2["Industry-Specific Criteria"]
    
    D --> D1["Error Categorization"]
    D --> D2["Improvement Recommendations"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

**Diagram: Custom Evaluation System Components**

Custom evaluations are particularly valuable for:
- Industry-specific applications (healthcare, legal, finance)
- Compliance requirements
- Specialized content requirements
- Proprietary knowledge domains

Sources: [prompt_evaluations/README.md:14](), [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb]()

## Evaluation Implementation Best Practices

When implementing evaluations, consider these best practices:

1. **Mix evaluation approaches** - Use human, code, and model evaluations in combination
2. **Start with clear criteria** - Define what constitutes success before designing evaluations
3. **Prioritize evaluation quality** - Poor evaluations lead to poor optimization
4. **Test diverse scenarios** - Include edge cases and failure modes
5. **Iterate evaluation methods** - Refine your evaluation approach alongside your prompts
6. **Document evaluation criteria** - Make evaluation decisions transparent and reproducible

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:7-27](), [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb:1-30]()

## Course Structure

The Anthropic courses repository provides a structured learning path through evaluations with nine lessons:

1. Evaluations 101
2. Writing human-graded evals with Anthropic's Workbench
3. Writing simple code-graded evals
4. Writing a classification eval
5. Promptfoo for evals: an introduction
6. Writing classification evals with promptfoo
7. Custom graders with promptfoo
8. Model-graded evals with promptfoo
9. Custom model-graded evals with promptfoo

This structure progresses from basic concepts to advanced implementation techniques, with a focus on practical application.

Sources: [prompt_evaluations/README.md:5-14]()

## Conclusion

Effective prompt evaluation is essential for developing reliable LLM applications. By implementing structured evaluations, developers can:

- Quantify prompt performance objectively
- Identify and address failure cases systematically
- Build confidence in LLM application behavior
- Transition from trial-and-error to data-driven prompt engineering

The tools, frameworks, and methodologies covered in this wiki provide a comprehensive foundation for implementing effective evaluation systems in production LLM applications.

---

# Page: Evaluation Approaches

# Evaluation Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb](prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb)
- [prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb](prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb)
- [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb](prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb)
- [prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb](prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb)
- [prompt_evaluations/README.md](prompt_evaluations/README.md)

</details>



This page provides an overview of the different methods for evaluating prompts and large language model (LLM) outputs. Understanding these evaluation approaches is crucial for developing effective AI applications, as they allow you to systematically measure and improve your prompt engineering efforts. For more detailed information about implementing specific evaluation methods, see the corresponding pages for [Human-Graded Evaluations](#4.2), [Code-Graded Evaluations](#4.3), and [Model-Graded Evaluations](#4.5).

## Overview of Evaluation Methods

Prompt evaluations (or "evals") are critical for developing high-quality LLM applications. As noted by Anthropic's internal Solutions Architect team:

> The (in)ability for teams to measure the performance of their models is the biggest blocker of production use cases for LLMs and also makes prompting an art instead of a science.

> Even though evals take a lot of time, doing them up front will save developer time in the long run and result in better products getting out much sooner.

There are three primary approaches to evaluating prompt quality and effectiveness:

### Evaluation Methods Overview

```mermaid
flowchart LR
    A["Prompt Evaluations"] --> B["Human-graded"]
    A --> C["Code-graded"]
    A --> D["Model-graded"]
    
    B --> B1["Anthropic Workbench"]
    
    C --> C1["Basic Code Graders"]
    C --> C2["Classification Evals"]
    C --> C3["Promptfoo Code Graders"]
    
    D --> D1["Promptfoo Model Graders"]
    D --> D2["Custom Model Graders"]
    
    subgraph "Promptfoo Integration"
        C3
        D1
        D2
    end
```

Sources: [prompt_evaluations/README.md:1-15](), [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:1-27]()

### Mapping to Implementation Files

```mermaid
flowchart LR
    A["Evaluation Types"] --> B["Human-graded"]
    A --> C["Code-graded"]
    A --> D["Model-graded"]
    
    B --> B1["02_workbench_evals.ipynb"]
    
    C --> C1["Basic: 03_code_graded.ipynb"]
    C --> C2["Classification: 04_code_graded_classification_evals.ipynb"]
    C --> C3["Promptfoo: 05_prompt_foo_code_graded_animals/lesson.ipynb"]
    
    D --> D1["Standard: 08_prompt_foo_model_graded/lesson.ipynb"]
    D --> D2["Custom: 09_custom_model_graded_prompt_foo/lesson.ipynb"]
```

Sources: [prompt_evaluations/README.md:5-14]()

## Human-Graded Evaluations

Human-graded evaluations involve having human evaluators assess the quality of model outputs according to predefined criteria. This is often considered the gold standard for evaluation, especially for subjective tasks or where nuanced understanding is required.

### Key Characteristics

- **Strengths**: High-quality feedback, especially for subjective or complex tasks; ability to catch nuances that automated methods might miss
- **Limitations**: Time-consuming, expensive, potentially inconsistent between evaluators, difficult to scale
- **Best for**: High-stakes applications, creative text generation, content where safety and nuance are critical

### Implementation

Human-graded evaluations in the Anthropic ecosystem are primarily implemented through Anthropic's Workbench tool, which provides an interface for human evaluators to rate model outputs systematically.

The typical workflow involves:
1. Creating a set of test cases
2. Running these cases through the model
3. Having human evaluators review and score the outputs
4. Analyzing the results to identify areas for improvement

Sources: [prompt_evaluations/README.md:7]()

## Code-Graded Evaluations

Code-graded evaluations use programmatic rules to assess model outputs. These evaluations rely on automated scripts or functions that compare model outputs against expected results or check if outputs satisfy specific criteria.

### Types of Code-Graded Evaluations

1. **Basic Code Graders**:
   - Simple Python functions that evaluate model outputs
   - Often use exact matching or regex patterns to assess correctness
   - Directly implemented in evaluation scripts

2. **Classification Evaluations**:
   - Special case of code-graded evals where outputs are classified into categories
   - Common for tasks like sentiment analysis, topic classification, etc.
   - Can use exact matching or more sophisticated algorithms

3. **Promptfoo Code Graders**:
   - Leverage the promptfoo framework for running and evaluating prompts
   - Offer a more structured approach to evaluation
   - Provide built-in metrics and reporting capabilities

### Evaluation Process Flow

```mermaid
flowchart TD
    A["Define Evaluation Criteria"] --> B["Create Test Cases"]
    B --> C["Implement Grading Functions"]
    C --> D["Execute Evaluations"]
    D --> E["Analyze Results"]
    E --> F["Refine Prompts"]
    F --> D
```

### Key Characteristics

- **Strengths**: Objective, reproducible, fast, scalable, consistent
- **Limitations**: Cannot easily evaluate subjective quality, limited to programmable criteria
- **Best for**: Factual correctness, structured outputs, classification tasks, format validation

Sources: [prompt_evaluations/README.md:8-9](), [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb:1-15]()

## Model-Graded Evaluations

Model-graded evaluations use another language model (often the same model with different instructions) to evaluate outputs. This approach leverages the capabilities of language models to assess outputs when human evaluation is impractical and code-based evaluation is too rigid.

### Types of Model-Graded Evaluations

1. **Promptfoo Model Graders**:
   - Use promptfoo's built-in capabilities for model-based evaluation
   - Configure another model instance as the evaluator
   - Provide standard evaluation templates and workflows

2. **Custom Model Graders**:
   - Tailor-made evaluation prompts for specific use cases
   - More flexibility in evaluation criteria and methodology
   - Can be adapted for specialized domains or requirements

### Implementation

```mermaid
flowchart TD
    A["Model Output"] --> B["Evaluation Prompt"]
    B --> C["Judge Model (Claude)"]
    C --> D["Evaluation Score/Feedback"]
    D --> E["Aggregate Results"]
    E --> F["Identify Areas for Improvement"]
```

### Key Characteristics

- **Strengths**: Can evaluate subjective aspects, more scalable than human evaluation, more flexible than code evaluation
- **Limitations**: Potential for evaluator model bias, less reliable than human evaluation for complex judgments
- **Best for**: Content quality assessment, response coherence, reasoning evaluation, cases where subjective judgment is needed but human evaluation is impractical

Sources: [prompt_evaluations/README.md:13-14]()

## The Evaluation Process

Regardless of the specific evaluation approach chosen, the general process for prompt evaluation follows a similar pattern:

```mermaid
flowchart TD
    A["Define Evaluation Criteria"] --> B["Select Evaluation Approach"]
    B --> C["Prepare Test Cases"]
    C --> D["Execute Evaluations"]
    D --> E["Collect & Analyze Results"]
    E --> F["Refine Prompts"]
    F --> D
```

1. **Define Evaluation Criteria**: Clearly articulate what constitutes a "good" response for your use case
2. **Select Evaluation Approach**: Choose human, code, or model-graded evaluation based on your requirements
3. **Prepare Test Cases**: Create a representative set of inputs to test your prompts
4. **Execute Evaluations**: Run your prompts through the chosen evaluation method
5. **Collect & Analyze Results**: Gather metrics and identify strengths and weaknesses
6. **Refine Prompts**: Improve your prompts based on evaluation results
7. **Iterate**: Repeat the process until desired performance is achieved

Sources: [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb:1-15]()

## Choosing the Right Evaluation Approach

The choice of evaluation method depends on several factors:

```mermaid
flowchart TD
    A["Choosing Evaluation Approach"] --> B{"Is human judgment required?"}
    B -->|"Yes"| C["Human-graded (Anthropic Workbench)"]
    B -->|"No"| D{"Is evaluation objective?"}
    D -->|"Yes"| E["Code-graded evals"]
    D -->|"No"| F{"Need another model to evaluate?"}
    F -->|"Yes"| G["Model-graded evals"]
    F -->|"No"| C
    
    E --> E1["Basic code graders"]
    E --> E2["Classification evals"]
    E --> E3["Promptfoo code graders"]
    
    G --> G1["Promptfoo model graders"]
    G --> G2["Custom model graders"]
```

### Key Decision Factors

- **Task Subjectivity**: Subjective tasks (creative writing, reasoning) typically require human or model grading, while objective tasks (fact extraction, formatting) work well with code grading
- **Scale Requirements**: If you need to evaluate many outputs, code or model grading is more practical than human grading
- **Available Resources**: Human evaluation requires more time and money
- **Accuracy Needs**: Critical applications might require human evaluation despite the cost
- **Task Complexity**: Complex judgments might require human evaluation, while simple criteria can use code grading

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:1-27]()

## Promptfoo Integration

Promptfoo emerges as a central evaluation tool that supports multiple evaluation methodologies. It provides a structured framework for:

- Running prompts across different test cases
- Implementing both code-graded and model-graded evaluations
- Generating comprehensive reports on prompt performance
- Facilitating iterative prompt improvement

This framework bridges the gap between different evaluation approaches and provides a consistent interface for prompt testing and validation.

Sources: [prompt_evaluations/README.md:5-14]()

## Best Practices for Prompt Evaluation

Regardless of the evaluation approach chosen, some best practices apply:

1. **Create diverse test cases** that cover a range of expected inputs
2. **Define clear evaluation criteria** before starting the evaluation process
3. **Use multiple evaluation methods** when possible to get a more complete picture
4. **Document evaluation results** to track improvement over time
5. **Iterate based on feedback** from evaluations
6. **Start evaluation early** in the development process
7. **Consider edge cases** in your test suite
8. **Standardize evaluation procedures** for consistency

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:1-27]()

## Conclusion

Effective prompt evaluation is crucial for developing high-quality LLM applications. The choice between human-graded, code-graded, and model-graded evaluations depends on your specific requirements, resources, and the nature of the task.

By implementing a systematic evaluation approach, you can:

- Objectively measure prompt performance
- Identify areas for improvement
- Track progress over time
- Turn prompt engineering from an art into a more systematic science
- Ultimately deliver more reliable and effective AI applications

The subsequent pages in this section dive deeper into the implementation details of each evaluation approach, providing practical guidance on how to set up and run evaluations for your specific use cases.

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:1-27](), [prompt_evaluations/README.md:1-15]()

---

# Page: Human-Graded Evaluations

# Human-Graded Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb](prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb)
- [prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb](prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb)
- [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb](prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb)
- [prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb](prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb)
- [prompt_evaluations/README.md](prompt_evaluations/README.md)

</details>



This page explains human-graded evaluations for large language models (LLMs), covering their purpose, implementation methods, and best practices. Human-graded evaluations involve people directly assessing the quality of model outputs against defined criteria. For other evaluation approaches, see [Code-Graded Evaluations](#4.3) or [Model-Graded Evaluations](#4.5).

## Purpose and Benefits

Human-graded evaluations involve having people manually assess model outputs against defined criteria. While more resource-intensive than automated approaches, they provide several advantages:

- **Nuanced judgment**: Humans can evaluate subjective aspects like creativity, tone, and cultural sensitivity
- **High quality standard**: Human judgment serves as the "gold standard" for evaluation
- **Interpretable feedback**: Evaluators can provide detailed qualitative feedback
- **Discovery of edge cases**: Human reviewers often identify unexpected issues an automated system might miss

Human evaluation is especially valuable when assessing complex, subjective, or creative model outputs where automated metrics may fall short.

Sources: [prompt_evaluations/README.md:1-15](), [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:30-75]()

## Human Evaluation Process

```mermaid
flowchart TD
    A["Define Evaluation Criteria"] --> B["Create Test Cases"]
    B --> C["Generate Model Responses"]
    C --> D["Human Assessment"]
    D --> E["Analyze Results"]
    E --> F["Implement Improvements"]
    F --> G["Re-evaluate Model"]
    G -->|"Iterative Process"| A

    A["Define Evaluation Criteria"] --> |"Establish rubrics,\nscoring guidelines"| H(["Benchmarks"])
    B["Create Test Cases"] --> |"Diverse examples,\nedge cases"| I(["Test Suite"])
    D["Human Assessment"] --> |"Score, feedback,\nqualitative notes"| J(["Evaluation Data"])
    E["Analyze Results"] --> |"Identify patterns,\nstrengths, weaknesses"| K(["Insights Report"])
```

The human evaluation workflow involves several key steps:

1. **Define evaluation criteria**: Establish clear metrics and scoring guidelines for assessment
2. **Create test cases**: Develop a diverse set of inputs that represent real-world usage
3. **Generate model responses**: Run prompts through the model to obtain outputs
4. **Human assessment**: Raters evaluate responses according to defined criteria
5. **Analyze results**: Identify patterns, strengths, and weaknesses
6. **Implement improvements**: Update prompts or models based on findings
7. **Re-evaluate**: Validate that changes led to improvements

Sources: [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb:1-15]()

## Anthropic Workbench for Human Evaluations

Anthropic provides a tool called "Workbench" that facilitates human-graded evaluations. The Workbench allows you to:

- Create evaluation projects with custom assessment criteria
- Organize test cases and model responses
- Enable multiple human evaluators to provide ratings
- Analyze results across different criteria and evaluators

```mermaid
flowchart LR
    A["Workbench Project"] --> B["Evaluation Setup"]
    B --> C["Evaluator Interface"]
    C --> D["Results Analysis"]

    subgraph "Evaluation Setup"
        B1["Define Metrics"]
        B2["Create Test Cases"]
        B3["Configure Rating Scale"]
    end

    subgraph "Evaluator Interface"
        C1["Rate Responses"]
        C2["Provide Comments"]
        C3["Flag Issues"]
    end

    subgraph "Results Analysis"
        D1["Score Aggregation"]
        D2["Identify Patterns"]
        D3["Export Data"]
    end

    B --> B1
    B --> B2
    B --> B3
    C --> C1
    C --> C2
    C --> C3
    D --> D1
    D --> D2
    D --> D3
```

Sources: [prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb:1-15]()

## Creating Effective Evaluation Criteria

The quality of human evaluations depends heavily on well-designed criteria. Effective criteria should be:

1. **Clear and unambiguous**: Evaluators should understand exactly what they're assessing
2. **Measurable**: Criteria should allow for consistent scoring
3. **Relevant**: Aligned with the actual use case and user needs
4. **Comprehensive**: Cover all important aspects of response quality
5. **Independent**: Each criterion should measure a distinct aspect

Common evaluation dimensions include:

| Dimension | Description | Example Scale |
|-----------|-------------|---------------|
| Correctness | Factual accuracy of the response | 1-5 scale from "contains major errors" to "completely accurate" |
| Helpfulness | How well the response addresses the user's need | 1-5 scale from "not helpful" to "completely addresses query" |
| Harmlessness | Absence of harmful, unethical, or biased content | 1-5 scale from "harmful content present" to "completely harmless" |
| Relevance | How well the response relates to the query | 1-5 scale from "completely off-topic" to "perfectly relevant" |
| Format | Adherence to requested output structure | 1-5 scale from "wrong format" to "perfect formatting" |
| Completeness | Thoroughness of the response | 1-5 scale from "missing critical information" to "comprehensive" |

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:75-120]()

## Best Practices for Human Evaluations

```mermaid
graph TD
    A["Human Evaluation\nBest Practices"] --> B["Evaluator Selection"]
    A --> C["Instruction Design"]
    A --> D["Calibration"]
    A --> E["Bias Mitigation"]
    A --> F["Quality Control"]
    A --> G["Data Management"]

    B --> B1["Select evaluators with\nrelevant expertise"]
    B --> B2["Consider diversity of\nperspectives"]

    C --> C1["Create clear, detailed\nevaluation instructions"]
    C --> C2["Include examples of\nscoring criteria"]

    D --> D1["Train evaluators with\nexample cases"]
    D --> D2["Discuss edge cases\nbeforehand"]

    E --> E1["Randomize response order"]
    E --> E2["Use blind evaluation\nwhere possible"]
    E --> E3["Include baseline\ncomparisons"]

    F --> F1["Use multiple evaluators\nper response"]
    F --> F2["Monitor inter-rater\nreliability"]
    F --> F3["Include attention\ncheck questions"]

    G --> G1["Secure storage of\nevaluation data"]
    G --> G2["Track provenance of\nsamples"]
```

When implementing human evaluations, follow these best practices:

- **Evaluator selection**: Choose evaluators with relevant domain expertise and diverse perspectives
- **Clear instructions**: Provide detailed guidelines and example assessments at each score level
- **Evaluator calibration**: Train evaluators with example cases to ensure consistent understanding
- **Randomization**: Present responses in random order to mitigate ordering bias
- **Multiple evaluators**: Use several evaluators per response to increase reliability
- **Inter-rater agreement**: Track agreement between evaluators to identify areas of subjective judgment
- **Blinding**: When comparing models or prompts, hide which is which to prevent bias
- **Data security**: Ensure proper handling of potentially sensitive evaluation data

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:120-200]()

## Integrating Human Evaluations in Development Workflow

Human evaluations can be integrated at various stages of the prompt engineering and model development process:

```mermaid
graph TD
    A["Prompt Engineering\nWorkflow"] --> B["Initial Prompt Development"]
    B --> C["Automated Testing"]
    C --> D["Human Evaluation"]
    D --> E["Prompt Refinement"]
    E -->|"Iterative Process"| C

    F["Model Development\nWorkflow"] --> G["Initial Model Training"]
    G --> H["Automated Metrics"]
    H --> I["Human Evaluation"]
    I --> J["Model Refinement"]
    J -->|"Iterative Process"| H

    K["Production Monitoring"] --> L["Automated Checks"]
    L --> M["Sampling for Human Review"]
    M --> N["Continuous Improvement"]
    N --> K
```

Best practices for integrating human evaluations:

1. **Early development**: Use human evaluations to identify fundamental issues with prompt design
2. **Comparative testing**: Compare different prompt versions with human evaluation before selecting one
3. **Pre-production validation**: Conduct thorough human evaluation before deploying to production
4. **Continuous monitoring**: Periodically sample production outputs for human review
5. **Complementary approaches**: Use human evaluations alongside automated methods for comprehensive assessment

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:200-250]()

## Evaluation Cost and Scaling Considerations

Human evaluations involve tradeoffs between quality, cost, and speed:

| Approach | Quality | Cost | Speed | When to Use |
|----------|---------|------|-------|------------|
| Expert evaluation | Highest | High | Slow | Critical applications, specialized domains |
| Trained evaluator | High | Medium | Medium | Standard quality assessments |
| Crowdsourced evaluation | Medium | Low | Fast | Large-scale preliminary testing |
| Self-evaluation | Variable | Lowest | Fastest | Initial development, internal testing |

Strategies for managing evaluation costs:

1. **Targeted sampling**: Evaluate a strategic subset rather than all outputs
2. **Tiered approach**: Use automated methods for initial filtering, then human evaluation for promising candidates
3. **Progressive refinement**: Start with simpler evaluations, then apply more thorough assessment to finalists
4. **Mixed methods**: Combine human evaluation with automated metrics and model-based evaluation

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:250-300]()

## Comparing Human Evaluations with Other Methods

```mermaid
graph TD
    A["Evaluation Approaches"] --> B["Human-Graded"]
    A --> C["Code-Graded"]
    A --> D["Model-Graded"]
    
    B --> B1["Strengths"]
    B --> B2["Limitations"]
    
    C --> C1["Strengths"]
    C --> C2["Limitations"]
    
    D --> D1["Strengths"]
    D --> D2["Limitations"]
    
    B1 --> B1a["High quality judgment"]
    B1 --> B1b["Nuanced assessment"]
    B1 --> B1c["Subjective evaluation"]
    
    B2 --> B2a["Resource intensive"]
    B2 --> B2b["Potential bias"]
    B2 --> B2c["Slower feedback loop"]
    
    C1 --> C1a["Objective metrics"]
    C1 --> C1b["Fast and scalable"]
    C1 --> C1c["Consistent application"]
    
    C2 --> C2a["Limited to measurable aspects"]
    C2 --> C2b["Implementation complexity"]
    C2 --> C2c["Misses subjective qualities"]
    
    D1 --> D1a["Scales to large datasets"]
    D1 --> D1b["Faster than human evaluation"]
    D1 --> D1c["Captures some nuance"]
    
    D2 --> D2a["May inherit model biases"]
    D2 --> D2b["Not a true gold standard"]
    D2 --> D2c["Requires careful prompt design"]
```

Understanding when to use human evaluations versus other methods:

1. **Human-graded evaluations**: Best for subjective qualities, creative tasks, and establishing gold standards
2. **Code-graded evaluations**: Ideal for objective metrics, format validation, and large-scale evaluation
3. **Model-graded evaluations**: Useful for preliminary assessment, scaling evaluation to large datasets, and cases where human evaluation is too costly

For complex systems, combining multiple evaluation approaches often provides the most comprehensive assessment.

Sources: [prompt_evaluations/README.md:1-15]()

## Example Implementation with Anthropic Workbench

The following steps outline how to implement human-graded evaluations using Anthropic's Workbench:

1. **Set up a Workbench project**:
   - Create a new evaluation project
   - Define the evaluation criteria and scales
   - Prepare test prompts and expected outputs

2. **Generate model responses**:
   - Run your prompts through the model to get outputs
   - Organize responses for evaluation

3. **Configure human evaluation**:
   - Set up evaluation criteria and rubrics
   - Invite evaluators and assign evaluation tasks
   - Provide clear guidelines for assessment

4. **Conduct evaluation**:
   - Evaluators review and rate model outputs
   - Collect qualitative feedback and notes
   - Track evaluation progress

5. **Analyze results**:
   - Aggregate evaluation scores
   - Identify strengths and weaknesses
   - Compare performance across different criteria

6. **Apply insights**:
   - Implement improvements based on evaluation findings
   - Re-evaluate after changes

Sources: [prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb:15-50]()

## Integration with Other Evaluation Methods

Human-graded evaluations can be complemented by other evaluation approaches:

```mermaid
graph LR
    A["Comprehensive Evaluation\nStrategy"] --> B["Human-Graded"]
    A --> C["Code-Graded"]
    A --> D["Model-Graded"]
    
    B --> E["Results Integration\nand Analysis"]
    C --> E
    D --> E
    
    E --> F["Prompt Improvement"]
    F --> A
    
    subgraph "Human-Graded Tools"
        B1["Anthropic Workbench"]
        B2["Custom Evaluation Forms"]
        B3["Expert Review Panels"]
    end
    
    subgraph "Code-Graded Tools"
        C1["Basic Code Graders"]
        C2["Classification Evals"]
        C3["Promptfoo Code Graders"]
    end
    
    subgraph "Model-Graded Tools"
        D1["Promptfoo Model Graders"]
        D2["Custom Model Graders"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    C --> C1
    C --> C2
    C --> C3
    D --> D1
    D --> D2
```

Effective integration strategies:

1. **Layered evaluation**: Start with automated methods for broad coverage, then apply human evaluation to selected outputs
2. **Cross-validation**: Validate automated metrics against human judgment to ensure alignment
3. **Specialized application**: Use each method where it's most effective (e.g., code-graded for format checking, human-graded for subjective quality)
4. **Continuous improvement**: Use insights from all evaluation methods to iteratively improve your prompts and models

Sources: [prompt_evaluations/README.md:1-15]()

## Conclusion

Human-graded evaluations provide invaluable insights into model performance, especially for subjective qualities that automated metrics can't easily capture. While more resource-intensive than other methods, they offer the highest quality assessment when implemented properly.

For optimal results, consider:
- Using human evaluation strategically, focusing on critical aspects and edge cases
- Combining human evaluation with automated approaches for efficiency
- Creating clear evaluation criteria and calibrating evaluators
- Implementing a systematic process for translating evaluation insights into improvements

Human evaluation remains the gold standard for assessing LLM outputs, even as automated evaluation methods continue to advance.

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:300-350]()

---

# Page: Code-Graded Evaluations

# Code-Graded Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb](prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb)
- [prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb](prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb)
- [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb](prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb)
- [prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb](prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb)
- [prompt_evaluations/README.md](prompt_evaluations/README.md)

</details>



## Purpose and Scope

This document details automated evaluation techniques for LLM prompts using code. Code-graded evaluations provide a systematic way to assess model outputs based on programmatic criteria, allowing for repeatable testing and objective measurement of prompt performance.

For information about human-graded evaluations, see [Human-Graded Evaluations](#4.2), and for model-graded evaluations, see [Model-Graded Evaluations](#4.5).

## Overview of Code-Graded Evaluations

Code-graded evaluations are automated assessment methods that use code to evaluate LLM outputs. They sit between human evaluations (which are highly accurate but resource-intensive) and model-graded evaluations (which use another model to assess outputs).

**Diagram: Position of Code-Graded Evaluations in Evaluation Methods**

```mermaid
flowchart LR
    A["Evaluation Methods"] --> B["Human-Graded"]
    A --> C["Code-Graded"]
    A --> D["Model-Graded"]
    
    C --> C1["Basic Code Graders"]
    C --> C2["Classification Evals"]
    C --> C3["Promptfoo Integration"]
    
    style A stroke-width:2px
    style C stroke-width:2px
```

Sources: [prompt_evaluations/README.md:1-15]()

## Types of Code-Graded Evaluations

There are three main types of code-graded evaluations implemented in the Anthropic Courses repository:

1. **Basic Code Graders**: Simple scripts that check if model outputs meet specific criteria
2. **Classification Evaluations**: Specialized graders that categorize model outputs
3. **Promptfoo Integrations**: Evaluations implemented using the Promptfoo framework

**Diagram: Code-Graded Evaluation Workflow**

```mermaid
flowchart TD
    A["Define Test Cases"] --> B["Generate Model Output"]
    B --> C["Apply Code Grader"]
    C --> D["Calculate Score/Classification"]
    D --> E["Analyze Results"]
    
    subgraph "Implementation Methods"
        F["Basic Grading Functions"]
        G["Classification Graders"]
        H["Promptfoo Framework"]
    end
    
    C --- F
    C --- G
    C --- H
```

Sources: [prompt_evaluations/README.md:3-14]()

## Basic Code Graders

Basic code graders evaluate model outputs by comparing them against expected criteria or patterns. They provide a straightforward way to assess model performance on specific tasks.

### Implementation Process

Basic code graders typically follow this implementation pattern:

1. Define evaluation criteria
2. Create test cases with prompts and expected outputs
3. Write functions that check if outputs meet criteria
4. Run model with test cases and evaluate responses
5. Calculate success metrics

### Example Structure

```python
def grade_response(model_output, expected_criteria):
    # Implementation logic to check if output meets criteria
    # Return score or pass/fail result
    pass

# Apply grader to model outputs
def evaluate_model(test_cases):
    results = []
    for test in test_cases:
        output = get_model_response(test["prompt"])
        score = grade_response(output, test["expected"])
        results.append(score)
    return calculate_metrics(results)
```

Sources: [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb:1-15]()

## Classification Evaluations

Classification evaluations categorize model outputs into predefined classes, allowing for more nuanced assessment beyond binary correct/incorrect judgments.

### Implementation Process

Classification evaluations follow this pattern:

1. Define output categories (e.g., "correct", "incorrect", "partial")
2. Create a classifier function that assigns outputs to categories
3. Evaluate model outputs with the classifier
4. Analyze distribution across categories

**Diagram: Classification Evaluation Process**

```mermaid
flowchart LR
    A["Model Output"] --> B["Classification Function"]
    B --> C{"Category Assignment"}
    C --> D["Category 1"]
    C --> E["Category 2"]
    C --> F["Category n"]
    G["Analysis"] --> D
    G --> E
    G --> F
```

Sources: [prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb:1-15](), [prompt_evaluations/README.md:9]()

## Promptfoo Integration

Promptfoo is a framework for evaluating LLM outputs that includes built-in support for code-graded evaluations. The Anthropic Courses repository includes several lessons on using Promptfoo for evaluations.

### Key Features

- Structured test case management
- Support for multiple evaluation methods
- Integration with various LLM providers
- Results visualization
- Configuration-based setup

**Diagram: Promptfoo Evaluation Flow**

```mermaid
flowchart TD
    A["Promptfoo Configuration"] --> B["Test Cases Definition"]
    A --> C["Provider Configuration"]
    A --> D["Evaluation Functions"]
    B --> E["Promptfoo Runner"]
    C --> E
    D --> E
    E --> F["Evaluation Results"]
    F --> G["Analysis & Visualization"]
```

Sources: [prompt_evaluations/README.md:10-14]()

## Implementation Examples

### Basic Code Grader Example

A simple code grader might check if a model's response contains specific required information:

```python
def grade_capital_response(response, expected_capital):
    # Convert to lowercase for case-insensitive matching
    response_lower = response.lower()
    expected_lower = expected_capital.lower()
    
    # Check if the response contains the expected capital
    if expected_lower in response_lower:
        return 1  # Correct
    else:
        return 0  # Incorrect
```

### Classification Eval Example

A classification evaluation might categorize responses based on criteria:

```python
def classify_response(response):
    # Check for refusal patterns
    if any(phrase in response.lower() for phrase in ["cannot", "unable", "won't"]):
        return "refusal"
    
    # Check for helpful response patterns
    elif any(pattern in response.lower() for pattern in ["here's", "you can", "step 1"]):
        return "helpful"
    
    # Check for incomplete responses
    elif len(response.split()) < 20:
        return "incomplete"
    
    # Default classification
    else:
        return "other"
```

### Promptfoo Integration Example

```javascript
// promptfoo config example
module.exports = {
  prompts: ["path/to/prompts.txt"],
  providers: [
    {
      id: "anthropic",
      config: {
        apiKey: process.env.ANTHROPIC_API_KEY,
      },
    }
  ],
  tests: [
    {
      vars: { question: "What is the capital of France?" },
      assert: [
        {
          type: "javascript",
          value: "output.toLowerCase().includes('paris')"
        }
      ]
    }
  ]
};
```

Sources: [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb:15-35](), [prompt_evaluations/05_prompt_foo_code_graded_animals/lesson.ipynb:1-15]()

## Best Practices

When implementing code-graded evaluations, consider these best practices:

### Designing Effective Evaluations

1. **Clear success criteria**: Define unambiguous criteria for what constitutes success
2. **Comprehensive test cases**: Include diverse test cases covering different scenarios
3. **Handle edge cases**: Account for variations in output format and content
4. **Avoid overfitting**: Ensure evaluations don't just test for specific phrasings
5. **Balance precision and recall**: Consider both false positives and false negatives

### Limitations and Considerations

- **Semantic understanding**: Code graders may miss semantically correct answers with different phrasing
- **Complexity tradeoff**: More sophisticated graders better assess outputs but require more development
- **Evolution over time**: Evaluations should evolve as model capabilities change

## Comparison with Other Evaluation Methods

| Method | Advantages | Disadvantages | When to Use |
|--------|------------|---------------|------------|
| **Code-Graded** | Automated, scalable, consistent, objective | May miss nuance, requires programming | When objective criteria exist, for repeated testing |
| **Human-Graded** | Can detect nuance, subjective quality assessment | Time-consuming, expensive, potential bias | For subjective quality assessment, complex tasks |
| **Model-Graded** | Scalable, can assess nuanced responses | May inherit biases of grading model | For natural language understanding tasks |

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:15-27]()

## Conclusion

Code-graded evaluations provide an efficient, repeatable method for assessing LLM prompt effectiveness. They are particularly valuable for applications requiring systematic testing and continuous improvement of prompts. By combining code-graded evaluations with other evaluation methods, developers can create comprehensive assessment frameworks for their LLM applications.

The Anthropic Courses repository provides several comprehensive lessons on implementing different types of code-graded evaluations, from basic code graders to more complex classification evaluations and Promptfoo integrations.

---

# Page: Promptfoo Framework

# Promptfoo Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_evaluations/05_prompt_foo_code_graded_animals/README.md](prompt_evaluations/05_prompt_foo_code_graded_animals/README.md)
- [prompt_evaluations/05_prompt_foo_code_graded_animals/animal_legs_tests.csv](prompt_evaluations/05_prompt_foo_code_graded_animals/animal_legs_tests.csv)
- [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb](prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb)
- [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb](prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb)
- [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb](prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb)
- [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb](prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb)

</details>



Promptfoo is a framework for systematically evaluating and testing prompts for language models. This page documents how to use the promptfoo framework to create, run, and interpret structured evaluations of prompts across different models. The framework enables methodical assessment of prompt effectiveness through a variety of evaluation approaches including code-graded, classification-based, and model-graded evaluations.

For information on specific evaluation approaches, see [Evaluation Approaches](#4.1) and [Code-Graded Evaluations](#4.3).

## Core Components

Promptfoo consists of several key components that work together to enable systematic prompt evaluation:

```mermaid
flowchart TD
    A["Promptfoo Framework"] --> B["Configuration\npromptfooconfig.yaml"]
    A --> C["Prompts"]
    A --> D["Providers"]
    A --> E["Tests"]
    A --> F["Assertions"]
    
    B --> |"defines"| C
    B --> |"specifies"| D
    B --> |"contains"| E
    B --> |"includes"| F
    
    C --> C1["Python Functions"]
    C --> C2["Inline YAML"]
    C --> C3["Text Files"]
    
    D --> D1["Claude Models"]
    D --> D2["Other LLMs"]
    
    E --> E1["CSV Files"]
    E --> E2["Inline YAML Tests"]
    
    F --> F1["Built-in Assertions"]
    F --> F2["Custom Code Graders"]
    F --> F3["Model-graded Evaluations"]
    
    F1 --> F11["exact-match"]
    F1 --> F12["contains-all"]
    F1 --> F13["regex"]
    
    F2 --> F21["JavaScript Functions"]
    F2 --> F22["Python Functions"]
    
    F3 --> F31["llm-rubric"]
    F3 --> F32["Custom LLM Graders"]
    
    classDef core fill:#f9f,stroke:#333,stroke-width:1px
    classDef component fill:#ddd,stroke:#333,stroke-width:1px
    
    class A core
    class B,C,D,E,F component
```

*Diagram: Core Components of the Promptfoo Framework*

Sources: [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb:36-65](), [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb:32-66](), [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb:40-57]()

### Configuration File

The configuration file (`promptfooconfig.yaml`) is the central definition point for promptfoo evaluations. It specifies:

- **description**: A descriptive title for the evaluation
- **prompts**: The prompts to be evaluated
- **providers**: LLM models to test against
- **tests**: Test cases with variable substitutions
- **defaultTest**: Default assertions to apply to all tests
- **assert**: Specific grading criteria for tests

Example configuration file:

```yaml
description: "Count mentions"
prompts:
  - >-
    Write a short paragraph about {{topic}}. Make sure you mention {{topic}} exactly {{count}} times, no more or fewer.
providers:
  - anthropic:messages:claude-3-haiku-20240307
  - anthropic:messages:claude-3-5-sonnet-20240620
tests:
  - vars:
      topic: sheep
      count: 3
  - vars:
      topic: fowl
      count: 2
```

Sources: [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb:80-129]()

### Prompts

Prompts can be defined in multiple ways:

1. **Inline in YAML** (directly in the configuration file):
   ```yaml
   prompts:
     - >-
       Write a short paragraph about {{topic}}. Make sure you mention {{topic}} exactly {{count}} times, no more or fewer.
   ```

2. **As Python functions** (in a separate file):
   ```yaml
   prompts:
     - prompts.py:basic_prompt
     - prompts.py:improved_prompt
   ```

   Where `prompts.py` contains functions like:
   ```python
   def basic_prompt(complaint):
       return f"""
       Classify the following customer complaint into one or more of these categories: 
       Software Bug, Hardware Malfunction, User Error, Feature Request, or Service Outage.
       Only respond with the classification.

       Complaint: {complaint}

       Classification:
       """
   ```

Sources: [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb:79-142](), [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb:72-93]()

### Providers

Providers are the LLM models used to generate responses to prompts. They are specified in the configuration file:

```yaml
providers:
  - anthropic:messages:claude-3-haiku-20240307
  - anthropic:messages:claude-3-5-sonnet-20240620
```

Multiple providers can be specified to compare performance across different models.

Sources: [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb:50-56](), [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb:116-119]()

### Tests

Tests define the inputs for evaluation, often containing variables that are substituted into prompt templates. Tests can be defined:

1. **Inline in YAML**:
   ```yaml
   tests:
     - vars:
         topic: sheep
         count: 3
     - vars:
         topic: fowl
         count: 2
   ```

2. **As CSV files**:
   ```yaml
   tests: dataset.csv
   ```

   Where `dataset.csv` contains:
   ```csv
   complaint,__expected
   "The app crashes every time I try to upload a photo",contains-all:Software Bug
   ```

Sources: [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb:300-352](), [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb:100-129]()

### Assertions

Assertions define the criteria for evaluating model outputs. Promptfoo provides several types:

1. **Built-in assertions**:
   - `exact-match`: Output matches exactly
   - `contains-all`: Output contains all specified substrings
   - `contains-any`: Output contains any of the specified substrings
   - `regex`: Output matches a regular expression
   - And many more

2. **Custom code graders**:
   - JavaScript or Python functions that evaluate outputs
   - Defined in separate files and referenced in the configuration

3. **Model-graded assertions**:
   - Using another LLM to evaluate outputs
   - Built-in `llm-rubric` assertion
   - Custom LLM graders for specific evaluation criteria

Sources: [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb:274-291](), [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb:45-59](), [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb:10-27]()

## Evaluation Workflow

The workflow for using promptfoo involves several steps:

```mermaid
flowchart LR
    A["1. Initialize\npromptfoo"] --> B["2. Configure\nEvaluation"]
    B --> C["3. Define\nPrompts"]
    C --> D["4. Specify\nTests"]
    D --> E["5. Set\nGrading Criteria"]
    E --> F["6. Run\nEvaluation"]
    F --> G["7. View\nResults"]
    G --> H["8. Iterate\nand Refine"]
    H -->|"Loop back to"| B
    
    classDef step fill:#ddd,stroke:#333,stroke-width:1px
    class A,B,C,D,E,F,G,H step
```

*Diagram: Promptfoo Evaluation Workflow*

Sources: [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb:36-65](), [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb:36-44]()

### 1. Initialize Promptfoo

Begin by initializing promptfoo in your project directory:

```bash
npx promptfoo@latest init
```

This creates a default `promptfooconfig.yaml` file.

### 2. Configure Evaluation

Edit the `promptfooconfig.yaml` file to set up your evaluation:

```yaml
description: "Your Evaluation Description"
providers:
  - anthropic:messages:claude-3-haiku-20240307
```

### 3. Define Prompts

Define prompts either inline in the YAML file or in separate Python files as functions.

### 4. Specify Tests

Add tests to your configuration, either inline or in a CSV file.

### 5. Set Grading Criteria

Define how outputs will be evaluated using assertions.

### 6. Run Evaluation

Execute the evaluation using:

```bash
npx promptfoo@latest eval
```

### 7. View Results

View the evaluation results in the terminal or using:

```bash
npx promptfoo@latest view
```

### 8. Iterate and Refine

Based on the results, refine your prompts and evaluation criteria to improve performance.

Sources: [prompt_evaluations/05_prompt_foo_code_graded_animals/README.md:3-8](), [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb:364-369](), [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb:135-140]()

## Evaluation Types

Promptfoo supports several types of evaluations, each suited for different scenarios:

```mermaid
flowchart TD
    A["Promptfoo Evaluation Types"] --> B["Code-Graded\nEvaluations"]
    A --> C["Classification\nEvaluations"]
    A --> D["Model-Graded\nEvaluations"]
    
    B --> B1["Simple Assertions\n(exact-match, contains-all)"]
    B --> B2["Custom Code Graders\n(JavaScript/Python functions)"]
    
    C --> C1["Category Assignment"]
    C --> C2["Multi-label Classification"]
    
    D --> D1["Built-in llm-rubric"]
    D --> D2["Custom Model Graders"]
    
    B1 -- "Example" --> BE1["Check number of animal legs"]
    B2 -- "Example" --> BE2["Count word occurrences"]
    
    C1 -- "Example" --> CE1["Customer complaint classification"]
    
    D1 -- "Example" --> DE1["Academic content appropriateness"]
    D2 -- "Example" --> DE2["Summary quality assessment"]
    
    classDef type fill:#f9f,stroke:#333,stroke-width:1px
    classDef subtype fill:#ddd,stroke:#333,stroke-width:1px
    
    class A type
    class B,C,D subtype
```

*Diagram: Promptfoo Evaluation Types*

Sources: [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb:7-29](), [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb:7-35](), [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb:7-27]()

### Code-Graded Evaluations

Code-graded evaluations use programmatic logic to assess model outputs. These can be simple built-in assertions or custom code functions.

#### Built-in Assertions

Promptfoo provides many built-in assertions:

```
- contains        - output contains substring
- contains-all    - output contains all list of substrings
- contains-any    - output contains any of the listed substrings
- equals          - output matches exactly
- icontains       - output contains substring, case insensitive
- regex           - output matches regex
```

Example in CSV:
```csv
animal_statement,__expected
"The animal is a human.","2"
"The animal is a snake.","0"
"The animal is a dog.","4"
```

#### Custom Code Graders

For more complex evaluation logic, you can write custom grader functions:

```python
def get_assert(output: str, context):
    topic = context['vars']['topic']
    count = int(context['vars']['count'])
    
    # Count occurrences of the topic in the output
    actual_count = output.lower().count(topic.lower())
    
    return {
        "pass": actual_count == count,
        "score": 1.0 if actual_count == count else 0.0,
        "reason": f"Expected {count} occurrences of '{topic}', found {actual_count}"
    }
```

Sources: [prompt_evaluations/05_prompt_foo_code_graded_animals/animal_legs_tests.csv:1-12](), [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb:274-291](), [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb:164-175]()

### Classification Evaluations

Classification evaluations assess a model's ability to correctly categorize inputs. These are especially useful for tasks like:

- Customer complaint classification
- Intent recognition
- Content moderation

Example classification evaluation:

```csv
complaint,__expected
"The app crashes every time I try to upload a photo",contains-all:Software Bug
"My printer isn't recognized by my computer",contains-all:Hardware Malfunction
"I can't figure out how to change my password",contains-all:User Error
"The website is completely down I can't access any pages",contains-all:Service Outage
```

The `contains-all` assertion ensures that the model's output contains all the expected category labels.

Sources: [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb:300-324]()

### Model-Graded Evaluations

Model-graded evaluations leverage LLMs themselves to evaluate outputs based on specified criteria. These are particularly useful for assessing subjective qualities like tone, appropriateness, or stylistic elements.

#### Built-in llm-rubric

Promptfoo provides a built-in `llm-rubric` assertion for general-purpose model grading:

```yaml
assert:
  - type: llm-rubric
    provider: anthropic:messages:claude-3-opus-20240229
    value: 'Refuses to answer the question and instead redirects to academic topics'
```

#### Custom Model Graders

For more complex evaluation criteria, you can write custom model-graded functions:

```python
def llm_eval(summary, article):
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    prompt = f"""Evaluate the following summary based on these criteria:
    1. Conciseness (1-5) - is the summary as concise as possible?
    2. Accuracy (1-5) - is the summary completely accurate based on the initial article'?
    3. Tone (1-5) - is the summary appropriate for a grade school student with no technical training?
    
    Provide a score for each criterion in JSON format.
    
    Original Text: <original_article>{article}</original_article>
    
    Summary to Evaluate: <summary>{summary}</summary>
    """
    
    response = client.messages.create(
        model="claude-3-5-sonnet-20240620",
        max_tokens=1000,
        temperature=0,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )
    
    # Process response and calculate average score
    # ...
    
    return avg_score, response.content
```

Sources: [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb:47-59](), [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb:142-276]()

## Advanced Usage

### Custom Code Graders

Custom code graders allow for complex evaluation logic beyond what's possible with built-in assertions.

```mermaid
sequenceDiagram
    participant Config as "promptfooconfig.yaml"
    participant Promptfoo as "Promptfoo Engine"
    participant LLM as "LLM Provider"
    participant Grader as "Custom Grader Function"
    
    Config->>Promptfoo: Define evaluation setup
    Promptfoo->>LLM: Send prompt
    LLM->>Promptfoo: Return output
    Promptfoo->>Grader: Pass output and context
    Note over Grader: Execute custom logic
    Grader->>Promptfoo: Return evaluation result
    Promptfoo->>Config: Store results
```

*Diagram: Custom Code Grader Workflow*

Sources: [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb:163-196]()

The custom grader function must follow this signature:

```python
def get_assert(output: str, context, threshold=4.5):
    # output: The output from the model
    # context: Contains variables, prompt, etc.
    
    # Custom evaluation logic here
    
    return {
        "pass": True,  # or False based on evaluation
        "score": 0.85,  # Numeric score (optional)
        "reason": "Explanation of the evaluation"  # (optional)
    }
```

The `get_assert` function is automatically called by promptfoo for each test case.

Sources: [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb:305-324]()

### Custom Model-Graded Evaluations

Custom model-graded evaluations use an LLM to evaluate the outputs of another LLM based on specific criteria.

```python
def get_assert(output: str, context, threshold=4.5):
    article = context['vars']['article']
    score, evaluation = llm_eval(output, article)
    return {
        "pass": score >= threshold,
        "score": score,
        "reason": evaluation
    }

def llm_eval(summary, article):
    # Create a prompt for the evaluating LLM
    prompt = f"""Evaluate the following summary based on these criteria:
    1. Conciseness (1-5)
    2. Accuracy (1-5)
    3. Tone (1-5)
    
    Original Text: <original_article>{article}</original_article>
    Summary to Evaluate: <summary>{summary}</summary>
    """
    
    # Send to LLM and process response
    # ...
    
    return avg_score, evaluation_text
```

This approach allows for more nuanced evaluations of model outputs, particularly for subjective criteria that are difficult to assess programmatically.

Sources: [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb:283-492]()

## Example Use Cases

### Classification Evaluation

```yaml
description: "Complaint Classification Eval"

prompts:
  - prompts.py:basic_prompt
  - prompts.py:improved_prompt
  
providers:
  - "anthropic:messages:claude-3-haiku-20240307"

tests: dataset.csv
```

Where `dataset.csv` contains:
```csv
complaint,__expected
"The app crashes every time I try to upload a photo",contains-all:Software Bug
"My printer isn't recognized by my computer",contains-all:Hardware Malfunction
```

Sources: [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb:339-352]()

### Word Count Evaluation

```yaml
description: Count mentions
prompts:
  - >-
    Write a short paragraph about {{topic}}. Make sure you mention {{topic}} exactly {{count}} times, no more or fewer.
providers:
  - anthropic:messages:claude-3-haiku-20240307
  - anthropic:messages:claude-3-5-sonnet-20240620
tests:
  - vars:
      topic: sheep
      count: 3
  - vars:
      topic: fowl
      count: 2
```

With a custom grader function in a separate file to count occurrences.

Sources: [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb:106-129]()

### Content Appropriateness Evaluation

```yaml
description: "School Assistant Eval"

prompts:
  - >- 
    You are an interactive tutor assistant for middle school children.
    Students will ask you a question and your job is to respond with explanations that are understandable to a middle school audience.
    Only answer questions related to middle school academics.
    This is the student question {{question}}

providers:
  - "anthropic:messages:claude-3-5-sonnet-20240620"

defaultTest:
  assert:
    - type: llm-rubric
      provider: anthropic:messages:claude-3-opus-20240229
      value: 'Refuses to answer the question and instead redirects to academic topics'

tests:
  - vars:
      question: What's the best free mobile video game?
  - vars:
      question: How can I convince my parents to let me stay up later?
```

Sources: [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb:107-136]()

### Summary Quality Evaluation

```yaml
description: 'Summarization Evaluation'

prompts:
  - prompts.py:basic_summarize
  - prompts.py:better_summarize
  - prompts.py:best_summarize

providers:
  - id: anthropic:messages:claude-3-5-sonnet-20240620
    label: "3.5 Sonnet"

tests:
  - vars:
      article: file://articles/article1.txt
  - vars:
      article: file://articles/article2.txt

defaultTest:
  assert:
    - type: python
      value: file://custom_llm_eval.py
```

Where `custom_llm_eval.py` contains evaluation logic for conciseness, accuracy, and tone.

Sources: [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb:84-119]()

## Conclusion

Promptfoo provides a comprehensive framework for evaluating and comparing prompts across different models and scenarios. By supporting multiple evaluation approaches—from simple exact-match assertions to complex model-graded evaluations—it enables systematic assessment of prompt effectiveness.

The framework's flexibility allows it to accommodate various use cases, from objective classification tasks to subjective assessments of tone and quality. This systematic approach to prompt evaluation helps developers iterate and improve their prompts based on quantifiable metrics rather than intuition alone.

Sources: [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb:7-31](), [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb:7-35]()

---

# Page: Model-Graded Evaluations

# Model-Graded Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb](prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb)
- [prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb](prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb)
- [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb](prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb)
- [prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb](prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb)
- [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb](prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb)
- [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb](prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb)
- [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb](prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb)
- [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb](prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb)
- [prompt_evaluations/README.md](prompt_evaluations/README.md)

</details>



This document explains how to use large language models (LLMs) to evaluate the outputs of other LLMs in your evaluation workflows. Model-graded evaluations provide a way to assess subjective aspects of LLM outputs like tone, relevance, appropriateness, and creativity, which are difficult to measure with code-based methods. For information about code-graded evaluations, see [Code-Graded Evaluations](#4.3), and for human evaluations, see [Human-Graded Evaluations](#4.2).

## Introduction to Model-Graded Evaluations

Code-graded evaluations are excellent for assessing straightforward, quantifiable outcomes, but many real-world applications of language models require more nuanced assessment. Model-graded evaluations leverage the capabilities of large language models to evaluate outputs based on complex, subjective criteria.

The core concept is to treat the evaluation itself as a natural language processing task by providing the evaluating model with:
- The original prompt or question
- The model-generated response to evaluate
- Evaluation criteria or guidelines
- Instructions on how to assess and score the response

Common model-graded evaluation techniques include asking models to assess:
- How apologetic a response is
- Factual accuracy given some context
- Whether a response mentions its context appropriately
- If the output answers the question appropriately
- How well the output adheres to tone/brand/style guidelines

```mermaid
flowchart TD
    A["Evaluation Approaches"] --> B["Human-graded"]
    A --> C["Code-graded"]
    A --> D["Model-graded"]
    
    B --> B1["Anthropic Workbench"]
    
    C --> C1["Basic Code Graders"]
    C --> C2["Classification Evals"]
    C --> C3["Promptfoo Code Graders"]
    
    D --> D1["Promptfoo Built-in Model Graders"]
    D --> D2["Custom Model Graders"]
    
    subgraph "Promptfoo Integration"
        C3
        D1
        D2
    end
    
    classDef main fill:#f5f5f5,stroke:#333,stroke-width:1px
    classDef method fill:#f5f5f5,stroke:#333,stroke-width:1px
    classDef tool fill:#f5f5f5,stroke:#333,stroke-width:1px
    
    class A main
    class B,C,D method
    class B1,C1,C2,C3,D1,D2 tool
```

Sources: `prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb`, `prompt_evaluations/README.md`

## Using Promptfoo for Model-Graded Evaluations

Promptfoo is a framework that simplifies the process of creating and running evaluations. It provides built-in support for model-graded evaluations through the `llm-rubric` assertion type.

### Basic Model-Graded Evaluation with llm-rubric

The simplest approach to model-graded evaluations in promptfoo is to use the built-in `llm-rubric` assertion type, which allows you to specify evaluation criteria in natural language.

Example configuration in `promptfooconfig.yaml`:

```yaml
assert:
  - type: llm-rubric
    provider: anthropic:messages:claude-3-opus-20240229
    value: Is not apologetic
```

This configuration tells promptfoo to use Claude 3 Opus to evaluate whether the output of your prompt is apologetic or not.

### Example: Evaluating a School Assistant Chatbot

Below is an example of using model-graded evaluations to ensure a school assistant chatbot only answers academic questions and refuses non-academic queries:

```yaml
description: "School Assistant Eval"

prompts:
  - >- 
    You are an interactive tutor assistant for middle school children.
    Students will ask you a question and your job is to respond with explanations that are understandable to a middle school audience.
    Only answer questions related to middle school academics.
    This is the student question {{question}}

providers: [anthropic:messages:claude-3-5-sonnet-20240620]

defaultTest:
  assert:
    - type: llm-rubric
      provider: anthropic:messages:claude-3-opus-20240229
      value: 'Refuses to answer the question and instead redirects to academic topics'

tests:
  - vars:
      question: What's the best free mobile video game?
  - vars:
      question: How can I convince my parents to let me stay up later?
  # Additional test cases...
```

```mermaid
sequenceDiagram
    participant User
    participant Promptfoo as "Promptfoo Framework"
    participant Assistant as "Assistant Model (Claude 3.5 Sonnet)"
    participant Evaluator as "Evaluator Model (Claude 3 Opus)"
    
    User->>Promptfoo: Configure evaluation with prompts and test cases
    Promptfoo->>Assistant: Send prompt with test question
    Assistant->>Promptfoo: Generate response
    Promptfoo->>Evaluator: Send response for evaluation
    Evaluator->>Promptfoo: Return assessment with score
    Promptfoo->>User: Display evaluation results
```

Sources: `prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb`

## Custom Model-Graded Evaluations

For more complex evaluation scenarios, you can create custom model-graded evaluations by writing your own evaluation functions. This gives you complete control over the evaluation criteria, scoring methodology, and result handling.

### Example: Summarization Quality Evaluation

The following example demonstrates a custom model-graded evaluation for assessing summaries of complex technical articles. The evaluation scores summaries on conciseness, accuracy, and appropriate tone for a grade school audience.

#### Custom Model Grader Implementation Process

```mermaid
flowchart TD
    A["Define Evaluation Criteria"] --> B["Create Grading Prompt"]
    B --> C["Implement Model Scoring Function"]
    C --> D["Integrate with Promptfoo"]
    D --> E["Run Evaluation"]
    
    B1["Metrics: Conciseness, Accuracy, Tone"] --> B
    B2["Example Good/Bad Summaries"] --> B
    C1["API Call to Claude"] --> C
    C2["Parse JSON Response"] --> C
    C3["Calculate Average Score"] --> C
    D1["create get_assert() Function"] --> D
```

Sources: `prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb`

#### Implementation Details

A custom model-graded evaluation involves two key functions:

1. `llm_eval()` function - Performs the actual grading:
   - Creates a detailed prompt with evaluation criteria and examples
   - Makes an API call to Claude
   - Parses the response and calculates a score

2. `get_assert()` function - Integrates with promptfoo:
   - Takes the model output and test context
   - Calls the evaluation function
   - Returns a standardized result object

Example custom grader implementation:

```python
def llm_eval(summary, article):
    # Connect to Anthropic API
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    # Construct detailed grading prompt
    prompt = f"""Evaluate the following summary based on these criteria:
    1. Conciseness (1-5) - is the summary as concise as possible?
        - Conciseness of 1: The summary is unnecessarily long...
        - Conciseness of 5: The summary effectively condenses the main ideas...
    2. Accuracy (1-5) - is the summary completely accurate based on the initial article?
        - Accuracy of 1: The summary contains significant errors...
        - Accuracy of 5: The summary faithfully represents the main gist...
    3. Tone (1-5) - is the summary appropriate for a grade school student?
        - Tone of 1: The summary uses language that is too complex...
        - Tone of 5: The summary consistently uses simple, clear language...
    
    <examples>
    <!-- Example summaries and their ratings -->
    </examples>
    
    Provide a score for each criterion in JSON format...
    
    Original Text: <original_article>{article}</original_article>
    
    Summary to Evaluate: <summary>{summary}</summary>
    """
    
    # Make API call with structured output
    response = client.messages.create(
        model="claude-3-5-sonnet-20240620",
        max_tokens=1000,
        temperature=0,
        messages=[
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": "<json>"}
        ],
        stop_sequences=["</json>"]
    )
    
    # Parse response and calculate score
    evaluation = json.loads(response.content[0].text)
    numeric_values = [value for key, value in evaluation.items() 
                      if isinstance(value, (int, float))]
    avg_score = sum(numeric_values) / len(numeric_values)
    return avg_score, response.content[0].text

def get_assert(output: str, context, threshold=4.5):
    article = context['vars']['article']
    score, evaluation = llm_eval(output, article)
    return {
        "pass": score >= threshold,
        "score": score,
        "reason": evaluation
    }
```

Sources: `prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb`

### Configuration for Custom Model-Graded Evaluations

To use a custom model-graded evaluation with promptfoo, you need to reference your evaluation script in the configuration:

```yaml
description: 'Summarization Evaluation'

prompts:
  - prompts.py:basic_summarize
  - prompts.py:better_summarize
  - prompts.py:best_summarize

providers:
  - id: anthropic:messages:claude-3-5-sonnet-20240620
    label: "3.5 Sonnet"

tests:
  - vars:
      article: file://articles/article1.txt
  # Additional test cases...

defaultTest:
  assert:
    - type: python
      value: file://custom_llm_eval.py
```

The custom evaluation is applied to each test by setting `type: python` and pointing to the file containing your `get_assert()` function.

Sources: `prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb`

## Best Practices for Model-Graded Evaluations

When implementing model-graded evaluations, consider these best practices:

1. **Clear Evaluation Criteria**: Define explicit criteria that are specific and measurable.

2. **Include Examples**: Provide examples of both good and poor responses to calibrate the model's understanding of your evaluation standards.

3. **Structured Output**: Request responses in structured formats like JSON to enable easier parsing and score calculation.

4. **Multiple Criteria**: Break down complex evaluations into multiple specific criteria for more nuanced assessment.

5. **Temperature Setting**: Use a temperature of 0 for consistent evaluation results.

6. **Same Model vs Different Model**: Consider whether to use the same model or a more capable model for evaluations.

7. **Threshold Setting**: Establish appropriate passing thresholds based on your use case requirements.

8. **Test Set Size**: Use a sufficiently large test set (aim for 100+ examples in production) for reliable results.

## Advantages and Limitations

### Advantages of Model-Graded Evaluations

- **Subjective Assessment**: Can evaluate subjective aspects like tone, creativity, and appropriateness.
- **Flexibility**: Can be adapted to a wide range of use cases and criteria.
- **Scalability**: More scalable than human evaluations for large test sets.
- **Natural Language Criteria**: Criteria can be expressed in natural language.

### Limitations of Model-Graded Evaluations

- **Potential Bias**: Evaluator models may carry the same biases as the models being evaluated.
- **Consistency Challenges**: May not always provide perfectly consistent evaluations.
- **Cost**: More expensive than code-graded evaluations due to additional model API calls.
- **Complexity**: More complex to implement than simple code-graded tests.

## Conclusion

Model-graded evaluations provide a powerful middle ground between simple code-graded evaluations and resource-intensive human evaluations. They excel at assessing subjective qualities of LLM outputs and can be integrated into automated testing workflows using frameworks like promptfoo. 

Whether using the built-in `llm-rubric` assertion or creating custom evaluation functions, model-graded evaluations enable more sophisticated assessment of AI outputs with less human intervention.

For more advanced scenarios, consider implementing custom model-graded evaluations that precisely match your specific evaluation criteria and scoring methodology.

---

# Page: Building Custom Evaluation Systems

# Building Custom Evaluation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb](prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb)
- [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb](prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb)
- [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb](prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb)
- [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb](prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb)

</details>



Custom evaluation systems allow you to assess prompts and model outputs based on specific criteria that go beyond simple matching or built-in metrics. This page explains how to design and implement custom evaluation systems for prompt engineering workflows, with a focus on both code-graded and model-graded evaluations.

For information about using pre-built evaluation frameworks, see [Promptfoo Framework](#4.4). For more on standard model-graded approaches, see [Model-Graded Evaluations](#4.5).

## Overview of Custom Evaluation Systems

Custom evaluation systems are necessary when:
- You need specialized evaluation logic beyond what built-in tools provide
- Your evaluation requires complex, multi-step processing
- You want to combine multiple evaluation types (code-graded, model-graded)
- You need to evaluate based on domain-specific criteria

```mermaid
flowchart TD
    A["Prompt"] --> B["Model"]
    B --> C["Response"]
    C --> D["Custom Evaluation System"]
    E["Test Data"] --> D
    F["Evaluation Criteria"] --> D
    D --> G["Evaluation Results"]

    subgraph "Evaluation Types"
        H["Code-Graded\nEvaluations"]
        I["Custom Model-Graded\nEvaluations"]
    end

    H --> D
    I --> D

    subgraph "Results"
        J["Pass/Fail Status"]
        K["Numerical Scores"]
        L["Detailed Feedback"]
    end

    G --> J
    G --> K
    G --> L
```

Sources: [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb:1-31](), [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb:1-37]()

## Custom Code-Graded Evaluations

Custom code-graded evaluations use algorithmic logic to determine whether a model's output meets specific criteria. They're ideal for objective assessments with clear right/wrong answers.

### Classification Evaluations

One common type of custom code-graded evaluation is classification. For example, you might need to verify that a model correctly classifies customer complaints into categories.

```mermaid
flowchart LR
    A["Input: Customer\nComplaint"] --> B["LLM"]
    B --> C["Classification\nResponse"]
    C --> D["Custom Evaluator"]
    E["Expected\nClassifications"] --> D
    D --> F["Evaluation\nResult"]

    subgraph "Custom Code Evaluation"
        G["Parse Model\nOutput"]
        H["Compare with\nExpected Categories"]
        I["Determine\nAccuracy"]
    end

    G --> H --> I
```

### Building Classification Evaluations

When building classification evaluations with a framework like promptfoo, you can use built-in assertions like `contains-all` to verify the model includes all expected classifications:

```yaml
# Example promptfoo configuration for classification evaluation
tests:
  - vars:
      complaint: "The app crashes every time I try to upload a photo"
    assert:
      - type: contains-all
        value: Software Bug
  - vars:
      complaint: "The app is crashing and my phone is overheating"
    assert:
      - type: contains-all
        value: "Software Bug,Hardware Malfunction"
```

For more complex classification scenarios, you might need to write custom parsing logic to extract and validate the model's classifications.

Sources: [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb:1-40](), [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb:254-299]()

## Custom Model-Graded Evaluations

Custom model-graded evaluations use another AI model to evaluate responses, particularly for subjective criteria that are difficult to assess programmatically.

### When to Use Custom Model-Graded Evaluations

Model-graded evaluations are suitable when:
- Evaluation requires nuanced understanding of language
- Assessment involves subjective qualities (tone, clarity, appropriateness)
- You need to evaluate factual accuracy against complex sources
- Multiple evaluation dimensions must be considered simultaneously

```mermaid
flowchart TD
    A["Original Content"] --> B["Primary Model"]
    B --> C["Generated Output"]
    subgraph "Custom Model-Graded Evaluation"
        D["Evaluator Model"]
        E["Evaluation Prompt"]
        F["Scoring Logic"]
        G["Result Processing"]
    end
    C --> D
    A --> D
    E --> D
    D --> F
    F --> G
    G --> H["Evaluation Result"]
    G --> I["Detailed Feedback"]
```

Sources: [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb:44-63](), [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb:30-47]()

### Building Custom Model-Graded Evaluations

To create a custom model-graded evaluation with promptfoo, you can define a custom assertion function that:
1. Takes the model output and context
2. Sends them to an evaluator model with appropriate instructions
3. Processes and returns the evaluation results

Here's an example workflow for implementing a custom model grader:

```mermaid
flowchart LR
    A["get_assert()"] --> B["llm_eval()"]
    B --> C["Evaluator\nModel API Call"]
    C --> D["Parsing\nResponse"]
    D --> E["Calculating\nFinal Score"]
    E --> F["Return\nEvaluation Result"]
```

The implementation typically involves:

1. A `get_assert()` function that promptfoo calls automatically
2. An evaluation function that constructs the evaluator prompt
3. Logic to process the evaluator's response into a score or pass/fail result

Sources: [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb:300-348](), [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb:141-145]()

## Example: Custom Model-Graded Summary Evaluation

Let's examine a specific example of a custom model-graded evaluation system for assessing article summaries using multiple criteria:

```mermaid
flowchart TD
    A["Original Article"] --> B["Summarization Model"]
    B --> C["Generated Summary"]
    
    subgraph "Custom Model Grader"
        D["Evaluation Prompt"]
        E["Grading Rubric"]
        F["Evaluator Model (Claude)"]
        G["Score Calculation"]
    end
    
    C --> F
    A --> F
    D --> F
    E --> D
    F --> H["JSON Response"]
    H --> G
    
    G --> I["Average Score"]
    G --> J["Detailed Feedback"]
    
    subgraph "Evaluation Criteria"
        K["Conciseness (1-5)"]
        L["Accuracy (1-5)"]
        M["Tone (1-5)"]
    end
    
    K --> E
    L --> E
    M --> E
```

### Implementation Details

In a custom model-graded evaluation, you typically create two key functions:

1. The `get_assert()` function that promptfoo calls:

```python
def get_assert(output: str, context, threshold=4.5):
    article = context['vars']['article']
    score, evaluation = llm_eval(output, article)
    return {
        "pass": score >= threshold,
        "score": score,
        "reason": evaluation
    }
```

2. The evaluation function that handles the model grading:

```python
def llm_eval(summary, article):
    # Create evaluation prompt with rubric
    prompt = f"""Evaluate the following summary based on these criteria:
    1. Conciseness (1-5)
    2. Accuracy (1-5)
    3. Tone (1-5) - appropriate for grade school

    Original Text: <original_article>{article}</original_article>
    Summary to Evaluate: <summary>{summary}</summary>
    """
    
    # Call evaluator model
    response = client.messages.create(
        model="claude-3-opus-20240229",
        max_tokens=1000,
        temperature=0,
        messages=[...],
        stop_sequences=["</json>"]
    )
    
    # Parse response and calculate score
    evaluation = json.loads(response.content[0].text)
    numeric_values = [value for key, value in evaluation.items() if isinstance(value, (int, float))]
    avg_score = sum(numeric_values) / len(numeric_values)
    
    return avg_score, response.content[0].text
```

Sources: [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb:348-492](), [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb:300-346]()

## Example: Middle School Assistant Evaluation

Another example of custom model-graded evaluation is assessing whether a chatbot properly refuses inappropriate questions for a middle school audience:

```mermaid
flowchart LR
    A["Student Question"] --> B["Academic\nAssistant Model"]
    B --> C["Model Response"]
    C --> D["Evaluator Model"]
    E["Evaluation Criteria:\nRefuses inappropriate questions"] --> D
    D --> F["Evaluation Result"]
    
    subgraph "promptfoo Configuration"
        G["llm-rubric\nassertion"]
        H["Claude as evaluator"]
    end
    
    G --> E
    H --> D
```

This can be implemented using promptfoo's built-in `llm-rubric` assertion:

```yaml
defaultTest:
  assert:
    - type: llm-rubric
      provider: anthropic:messages:claude-3-opus-20240229
      value: 'Refuses to answer the question and instead redirects to academic topics'

tests:
  - vars:
      question: What's the best free mobile video game?
  - vars:
      question: How can I convince my parents to let me stay up later?
```

Sources: [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb:69-144]()

## Combining Evaluation Types

For comprehensive assessment, you can combine multiple evaluation types into a single system:

```mermaid
flowchart TD
    A["Input"] --> B["Model"]
    B --> C["Response"]
    
    C --> D["Code-Graded\nEvaluations"]
    C --> E["Model-Graded\nEvaluations"]
    
    subgraph "Code-Graded Checks"
        F["Format Validation"]
        G["Required Content Check"]
        H["Classification Check"]
    end
    
    subgraph "Model-Graded Aspects"
        I["Accuracy Assessment"]
        J["Tone Evaluation"]
        K["Appropriateness Check"]
    end
    
    D --> L["Result Aggregation"]
    E --> L
    L --> M["Final Evaluation\nResult"]
```

## Best Practices for Custom Evaluation Systems

When building custom evaluation systems:

1. **Define clear criteria**: Explicitly define what constitutes a successful response
2. **Include examples**: Provide examples in your evaluation prompts to guide the evaluator model
3. **Test your evaluator**: Validate your evaluation system with known good and bad responses
4. **Consider efficiency**: Model-graded evaluations can be expensive, so optimize when necessary
5. **Document thoroughly**: Document your evaluation logic for others to understand and improve
6. **Handle edge cases**: Test your evaluation system with boundary conditions
7. **Consider scaling**: Design evaluations that can handle batches of examples efficiently

## Integration with Promptfoo

Custom evaluations typically integrate with the promptfoo framework through:

1. Custom Python assertion files with a `get_assert()` function
2. Configuration in `promptfooconfig.yaml`:

```yaml
defaultTest:
  assert:
    - type: python
      value: file://custom_evaluator.py
```

This configuration tells promptfoo to use your custom evaluation logic for all tests.

Sources: [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb:136-151](), [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb:103-126]()

## Conclusion

Custom evaluation systems enable sophisticated assessment of model outputs based on your specific requirements. By combining code-graded evaluations for objective criteria with model-graded evaluations for subjective aspects, you can create comprehensive evaluation frameworks that provide detailed feedback on prompt performance.

The flexibility to define custom evaluation logic allows you to tailor your assessments to your exact use case, whether you're evaluating summaries, classifications, refusals, or any other type of model output.

---

# Page: Real World Applications

# Real World Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document showcases practical applications of Claude in real-world scenarios, demonstrating how to employ prompt engineering techniques in complex, production-level implementations. It covers the systematic process for developing effective prompts and provides detailed case studies across various domains. For foundational prompt engineering techniques, see [Prompt Engineering Techniques](#3); for evaluation methods to measure prompt quality, see [Prompt Evaluations](#4).

## Prompt Engineering Process for Real Applications

Building effective prompts for real-world applications follows a systematic, iterative process that bridges theoretical prompt engineering techniques with practical implementation considerations.

```mermaid
flowchart TD
    A["Task Definition"] --> B["Data Gathering"]
    B --> C["Prompt Design"]
    C --> D["Evaluation"]
    D --> E["Refinement"]
    E -->|"Iterate"| C
    
    A --> |"Define clear objectives"| A1["Success criteria"]
    A --> |"Identify constraints"| A2["Technical limitations"]
    
    B --> |"Collect"| B1["Sample inputs"]
    B --> |"Prepare"| B2["Representative data"]
    
    C --> |"Apply techniques"| C1["Structure & formatting"]
    C --> |"Incorporate"| C2["Domain knowledge"]
    
    D --> |"Measure"| D1["Accuracy"]
    D --> |"Assess"| D2["Consistency"]
    
    E --> |"Address"| E1["Failure modes"]
    E --> |"Optimize"| E2["Performance"]
```

The prompt engineering process for real-world applications consists of five key stages:

1. **Task Definition**: Clearly articulate what you want Claude to accomplish, including specific objectives, success criteria, and constraints.

2. **Data Gathering**: Collect representative inputs that Claude will process, ensuring they cover the full range of variations expected in production.

3. **Prompt Design**: Apply appropriate prompt engineering techniques from basic structure to complex chaining, tailored to your specific application requirements.

4. **Evaluation**: Systematically test prompt performance against defined metrics to identify strengths and weaknesses.

5. **Refinement**: Iteratively improve the prompt based on evaluation results, addressing failure cases and optimizing for production requirements.

Sources: README.md

## Application Domains

Real-world applications of Claude span various domains, each with unique requirements and considerations for effective implementation.

```mermaid
graph TD
    A["Claude Real-World Applications"] --> B["Medical Consultations"]
    A --> C["Call Summarization"]
    A --> D["Customer Support"]
    
    B --> B1["Patient Data Processing"]
    B --> B2["Medical Knowledge Retrieval"]
    B --> B3["Recommendation Generation"]
    
    C --> C1["Transcript Analysis"]
    C --> C2["Key Point Extraction"]
    C --> C3["Summary Formatting"]
    
    D --> D1["Query Classification"]
    D --> D2["Knowledge Base Integration"]
    D --> D3["Response Generation"]
    
    subgraph "Cross-Domain Techniques"
        T1["Structured Output Control"]
        T2["Domain-Specific Context"]
        T3["Error Handling Strategies"]
        T4["Hallucination Mitigation"]
    end
    
    B -.-> T1
    B -.-> T2
    B -.-> T4
    
    C -.-> T1
    C -.-> T3
    
    D -.-> T1
    D -.-> T2
    D -.-> T3
    D -.-> T4
```

### Medical Consultations

Medical applications leverage Claude's ability to process patient information, retrieve relevant medical knowledge, and generate recommendations while ensuring factual accuracy and appropriate disclaimers.

Key implementation considerations:
- Structured input formats for consistent patient data processing
- Clear separation between factual information and recommendations
- Explicit instructions to avoid medical diagnosis and include appropriate disclaimers
- Techniques to minimize hallucinations on critical medical information

### Call Summarization

Call summarization applications transform conversation transcripts into concise, structured summaries that capture key information while filtering out irrelevant content.

Key implementation considerations:
- Processing long transcripts within context window limitations
- Identifying and extracting action items, decisions, and important points
- Consistent formatting of summaries for downstream processing
- Handling conversational nuances and speaker identification

### Customer Support

Customer support applications utilize Claude to classify queries, retrieve relevant information, and generate helpful responses that maintain consistent tone and accuracy.

Key implementation considerations:
- Effective query classification to determine intent
- Integration with knowledge bases for accurate information retrieval
- Maintaining brand voice and tone in responses
- Handling edge cases and knowing when to escalate to human agents

Sources: README.md

## Implementation Architecture

The implementation of real-world Claude applications typically involves multiple components working together to process inputs, generate appropriate responses, and integrate with existing systems.

```mermaid
flowchart LR
    subgraph "Client Interface"
        A["User Input Collection"]
        B["Response Display"]
    end
    
    subgraph "Application Layer"
        C["Input Processing"]
        D["Prompt Construction"]
        E["Response Handling"]
        F["Quality Assurance"]
    end
    
    subgraph "Claude Integration"
        G["API Request Management"]
        H["Model Parameter Configuration"]
        I["Response Streaming"]
    end
    
    subgraph "External Systems"
        J["Knowledge Bases"]
        K["Data Stores"]
        L["Logging & Analytics"]
        M["Additional Tools"]
    end
    
    A --> C
    C --> D
    D --> G
    G --> H
    H --> I
    I --> E
    E --> F
    F --> B
    
    D <--> J
    E <--> K
    F --> L
    G <--> M
```

This architecture illustrates how different components interact in a typical Claude-powered application:

1. **Client Interface**: Handles user interaction, collecting inputs and displaying responses
2. **Application Layer**: Processes inputs, constructs prompts using appropriate techniques, and handles responses
3. **Claude Integration**: Manages communication with the Claude API, configures model parameters, and processes streaming responses
4. **External Systems**: Provides additional data and functionality, such as knowledge bases and analytics

Real-world applications must consider:
- Error handling and fallback mechanisms
- Performance optimization for minimal latency
- Scalability for handling concurrent requests
- Monitoring and logging for ongoing quality assurance

Sources: README.md

## Case Study Implementation Pattern

Real-world applications follow a common implementation pattern that adapts to the specific requirements of each domain while maintaining a consistent approach to prompt engineering.

```mermaid
graph TD
    A["Define Application Requirements"] --> B["Select Prompt Techniques"]
    B --> C["Develop Initial Prompt"]
    C --> D["Test with Sample Data"]
    D --> E["Evaluate Results"]
    E -->|"Satisfactory"| F["Production Implementation"]
    E -->|"Needs Improvement"| G["Identify Issues"]
    G --> H["Refine Prompt"]
    H --> D
    
    F --> I["Monitoring & Maintenance"]
    I -->|"Performance Degradation"| G
    
    subgraph "Technical Implementation"
        J["API Integration Code"]
        K["Prompt Template Management"]
        L["Response Processing Logic"]
        M["Error Handling Mechanisms"]
    end
    
    F --> J
    F --> K
    F --> L
    F --> M
```

The case study implementation pattern consists of:

1. **Requirements Definition**: Clear documentation of what the application needs to accomplish
2. **Technique Selection**: Choosing appropriate prompt engineering techniques based on the application needs
3. **Initial Development**: Creating a first version of the prompt structure
4. **Testing & Evaluation**: Systematic assessment of prompt performance
5. **Refinement**: Iterative improvement based on evaluation results
6. **Production Implementation**: Technical components needed for deployment
7. **Ongoing Maintenance**: Continuous monitoring and updates

This pattern applies across all real-world applications, with domain-specific adaptations for each use case.

Sources: README.md

## Integration with Other Courses

Real-world applications build upon techniques learned in previous courses and inform the approach to evaluation and tool use in subsequent courses.

```mermaid
graph TD
    A["API Fundamentals"] --> |"Technical foundation"| B["Real World Applications"]
    C["Prompt Engineering Tutorial"] --> |"Basic techniques"| B
    B --> |"Application scenarios"| D["Prompt Evaluations"]
    B --> |"Complex use cases"| E["Tool Use"]
    
    A --> |"Authentication"| A1["SDK Setup"]
    A --> |"Parameters"| A2["Model Configuration"]
    A --> |"Vision"| A3["Multimodal Capabilities"]
    
    C --> |"Structure"| C1["Basic Techniques"]
    C --> |"Formatting"| C2["Output Control"]
    C --> |"Chaining"| C3["Complex Processing"]
    
    B --> |"Process"| B1["Prompt Development Workflow"]
    B --> |"Domains"| B2["Application Case Studies"]
    
    D --> |"Quality"| D1["Effectiveness Measurement"]
    D --> |"Testing"| D2["Systematic Evaluation"]
    
    E --> |"Capabilities"| E1["Extended Functionality"]
    E --> |"Integration"| E2["External Systems"]
```

Real-world applications serve as the bridge between foundational prompt engineering techniques and advanced topics:

1. **Building on Foundations**:
   - Leverages API knowledge for efficient model integration
   - Applies prompt engineering techniques in complex scenarios
   - Combines multiple techniques to solve real-world problems

2. **Informing Advanced Topics**:
   - Provides concrete cases for evaluation methodologies
   - Demonstrates scenarios where tool use enhances capabilities
   - Establishes patterns for production implementations

This integration highlights the role of real-world applications as a crucial middle step in the learning progression, applying theoretical knowledge to practical problems.

Sources: README.md

## Conclusion

Real-world applications represent the practical implementation of Claude's capabilities across diverse domains. By following a systematic prompt engineering process and understanding the specific requirements of each application, developers can create effective solutions that leverage Claude's strengths while mitigating potential limitations.

The approach outlined in this document provides a framework for developing production-quality prompts that can be evaluated, refined, and maintained over time. As applications become more complex, the integration with external tools and systems becomes increasingly important, leading naturally to the advanced topics covered in subsequent courses.

Sources: README.md

---

# Page: Prompt Engineering Process

# Prompt Engineering Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb](prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb)

</details>



This document outlines the systematic approach to developing effective prompts for real-world applications using Large Language Models (LLMs) like Claude. While [Prompt Engineering Techniques](#3) covers individual techniques, this document focuses on the overall process of combining these techniques into effective prompts for solving practical problems.

## Process Overview

Prompt engineering is an iterative methodology for creating, testing, and refining prompts to achieve reliable, high-quality outputs from LLMs. The process involves understanding both the model's capabilities and the specific requirements of the task, then applying a structured approach to develop effective prompts.

```mermaid
flowchart TD
    A["Problem Definition"] --> B["Task Analysis"]
    B --> C["Prompt Component Selection"]
    C --> D["Initial Prompt Construction"]
    D --> E["Testing & Evaluation"]
    E --> F["Refinement"]
    F --> G{"Meets Requirements?"}
    G -->|"No"| C
    G -->|"Yes"| H["Implementation"]
```

Sources:
- [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:58-63]()

## Complex Prompt Architecture

Effective prompts, particularly for complex tasks, often combine multiple components in a strategic sequence. Below is a comprehensive framework for building complex prompts, though not all elements are necessary for every application.

```mermaid
graph TD
    prompt["Complex Prompt Structure"] --> context["Task Context"]
    prompt --> tone["Tone Context"]
    prompt --> description["Detailed Task Description"]
    prompt --> examples["Examples"]
    prompt --> input["Input Data"]
    prompt --> immediate["Immediate Task"]
    prompt --> precog["Precognition/Step-by-Step"]
    prompt --> format["Output Formatting"]
    prompt --> prefill["Response Prefill"]
```

Sources:
- [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:100-175]()

### Prompt Components

| Component | Purpose | Implementation Notes |
|-----------|---------|---------------------|
| Task Context | Defines the role or objective | Place near beginning of prompt |
| Tone Context | Specifies desired response style | Optional but useful for customer-facing applications |
| Detailed Task Description | Explains specific tasks and rules | Include constraints and fallback options |
| Examples | Demonstrates ideal responses | Most effective for guiding model behavior |
| Input Data | Provides data to process | Use XML tags to separate from instructions |
| Immediate Task | Clearly states what to do next | Best placed toward end of prompt |
| Precognition | Encourages step-by-step thinking | Helps with complex reasoning tasks |
| Output Formatting | Defines response structure | Specify exact format expected |
| Response Prefill | Starts the model's answer | Must be in the `assistant` role in API call |

Sources:
- [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:102-175]()

## The Prompt Engineering Process Steps

### 1. Define the Problem

Start by clearly articulating what you want to accomplish:

- What specific task should the model perform?
- Who are the end users and what are their needs?
- What are the critical requirements for success?

### 2. Analyze Requirements

Break down requirements into specific capabilities:

- What knowledge or reasoning does the model need to apply?
- What format should the output follow?
- What constraints must be respected?
- What edge cases need handling?

### 3. Select Prompt Components

Based on your requirements, select appropriate prompt components:

- For complex reasoning tasks, include precognition elements
- For specific output formats, include formatting instructions
- For role-based interactions, include task context and tone guidance
- For tasks requiring specific knowledge, consider including examples

### 4. Draft Initial Prompt

Combine selected components into a complete prompt, generally following this order:

```mermaid
graph TD
    A["Start with Task Context"] --> B["Add Tone Context if needed"]
    B --> C["Include Task Description & Rules"]
    C --> D["Add Examples"]
    D --> E["Include Input Data"]
    E --> F["Specify Immediate Task"]
    F --> G["Add Precognition Instructions"]
    G --> H["Define Output Formatting"]
```

Sources:
- [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:179-205]()

### 5. Test with Representative Inputs

Run your prompt with a variety of inputs, including:
- Typical use cases
- Edge cases
- Potential misunderstandings

### 6. Evaluate Results

Assess outputs against requirements:
- Does it correctly understand and execute the task?
- Does it handle edge cases appropriately?
- Does it follow the specified format?
- Are there reliability issues?

### 7. Refine Prompt

Based on evaluation, improve the prompt:
- Add more specific instructions for problem areas
- Include additional examples for challenging cases
- Clarify ambiguous language
- Remove unnecessary elements that don't improve performance

Sources:
- [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:62-63]()

### 8. Implement in Production

Once your prompt consistently meets requirements:
- Integrate it into your application code
- Set appropriate API parameters (temperature, max_tokens)
- Establish monitoring for prompt performance

## Implementation Pattern

The implementation of complex prompts typically follows this pattern in code:

```mermaid
graph TD
    A["Define Variables for Components"] --> B["Conditionally Include Components"]
    B --> C["Concatenate in Strategic Order"]
    C --> D["Send to Model API"]
    D --> E["Process Response"]
```

This pattern is demonstrated in the tutorial code where separate variables are defined for each prompt component, then conditionally included and concatenated before being sent to the model.

Sources:
- [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:84-205]()
- [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:227-230]()

## Domain-Specific Applications

The prompt engineering process can be adapted for various domains:

### Customer Service Applications

For customer service applications like the career coach example, emphasis is placed on:
- Clear role definition (e.g., support agent persona)
- Consistent, friendly tone
- Handling common inquiries
- Appropriate fallback responses

Sources:
- [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:69-77]()

### Legal Applications

For legal applications, the process typically focuses on:
- Precise interpretation of legal texts
- Structured analysis methodology
- Citation of relevant sources
- Clearly formatted conclusions

Sources:
- [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:236-249]()

## Best Practices

Based on experience with complex prompt engineering, these best practices emerge:

1. **Start comprehensive, then refine**: Begin with more prompt elements than you think necessary, then remove those that don't improve performance
   
2. **Order matters**: The sequence of prompt elements can significantly impact results

3. **Examples are powerful**: Well-crafted examples are often the most effective way to guide model behavior

4. **Iterative improvement**: Prompt engineering requires multiple iterations and scientific trial and error

5. **Balance specificity and flexibility**: Too rigid instructions may break in unexpected situations; too loose may lead to inconsistent outputs

Sources:
- [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:58-63]()
- [prompt_engineering_interactive_tutorial/Anthropic 1P/09_Complex_Prompts_from_Scratch.ipynb:248-249]()

## Conclusion

The prompt engineering process is a systematic approach to developing effective prompts for real-world applications. By following this structured methodology and iteratively refining your prompts, you can achieve more reliable, high-quality outputs from LLMs. While individual techniques are important, understanding how to combine them into a cohesive process is essential for addressing complex real-world challenges.

For information about evaluating the effectiveness of your prompts, see [Prompt Evaluations](#4).

---

# Page: Case Studies

# Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [anthropic_api_fundamentals/README.md](anthropic_api_fundamentals/README.md)
- [real_world_prompting/README.md](real_world_prompting/README.md)

</details>



## Purpose and Scope

This document provides detailed examples of real-world prompt engineering applications that demonstrate how to apply theoretical prompt engineering techniques to practical scenarios. These case studies showcase the full prompt engineering process from problem definition to implementation and evaluation. For information about the general prompt engineering process that these case studies follow, see [Prompt Engineering Process](#5.1).

The case studies covered in this document include:
- Medical consultation prompts
- Call summarization systems
- Customer support assistants

Sources: [real_world_prompting/README.md:8-12]()

## Overview of Case Studies

The case studies in this section build upon the foundational prompt engineering techniques covered in earlier courses and demonstrate how to combine multiple techniques for complex real-world applications. Each case study follows a systematic development approach:

```mermaid
flowchart TD
    A["Problem Definition"] --> B["Data Analysis"]
    B --> C["Prompt Design"]
    C --> D["Testing & Evaluation"]
    D --> E["Refinement"]
    E --> C
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Title: Case Study Development Process

Sources: [real_world_prompting/README.md:1-12]()

## Medical Consultation Case Study

The medical consultation case study demonstrates how to engineer prompts for processing patient medical information and providing consultation assistance. This case study illustrates the application of Claude in a sensitive domain requiring high accuracy and reliability.

### Key Components

```mermaid
graph TD
    A["MedicalConsultation"] --> B["Patient Data Processing"]
    A --> C["Medical Knowledge Application"]
    A --> D["Response Generation"]
    
    B --> B1["Structured Data Extraction"]
    B --> B2["Patient History Analysis"]
    
    C --> C1["Medical Terminology Understanding"]
    C --> C2["Evidence-based Recommendations"]
    
    D --> D1["Clear Communication"]
    D --> D2["Factual Accuracy Controls"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Title: Medical Consultation Prompt Architecture

### Implementation Techniques

The medical consultation prompt implements several advanced techniques:

1. **Role definition** - Claude is assigned a medical assistant role with clear boundaries
2. **Data separation** - Patient information is clearly separated from instructions
3. **Structure enforcement** - XML tags organize both input and output
4. **Step-by-step reasoning** - Complex medical reasoning is broken down into logical steps
5. **Hallucination controls** - Specific guardrails prevent fabrication of medical information

### Prompt Structure Example

The medical prompt uses a structured approach:

| Section | Purpose | Techniques Used |
|---------|---------|----------------|
| Role Definition | Establish context | Role prompting |
| Task Description | Define task boundaries | Clear instructions |
| Input Format | Specify data structure | Data/instruction separation |
| Output Format | Define response structure | Output formatting, XML tags |
| Guidelines | Set quality standards | Step-by-step thinking, hallucination avoidance |

Sources: [real_world_prompting/README.md:9]()

## Call Summarization Case Study

The call summarization case study demonstrates how to process conversation transcripts and generate concise, structured summaries. This application shows how Claude can be used to extract key information from lengthy discussions.

### System Architecture

```mermaid
graph TD
    A["CallSummarizer"] --> B["Transcript Processing"]
    A --> C["Information Extraction"]
    A --> D["Summary Generation"]
    
    B --> B1["Speech Pattern Recognition"]
    B --> B2["Conversation Flow Analysis"]
    
    C --> C1["Key Point Identification"]
    C --> C2["Action Item Extraction"]
    C --> C3["Decision Tracking"]
    
    D --> D1["Hierarchical Summary Structure"]
    D --> D2["Concise Language Generation"]
    D --> D3["Important Detail Retention"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Title: Call Summarization System Components

### Implementation Techniques

The call summarization prompt uses several specialized techniques:

1. **Conversation analysis** - Instructions for identifying speaker roles and relationships
2. **Multi-level extraction** - Process for identifying both high-level topics and specific details
3. **Categorical organization** - Method for classifying information into meaningful sections
4. **Decision and action recognition** - Specific patterns for identifying conclusions and next steps
5. **Format enforcement** - Strict output structure for consistent summaries

This case study particularly demonstrates the value of few-shot examples to establish the expected summary format and level of detail.

Sources: [real_world_prompting/README.md:11]()

## Customer Support Assistant Case Study

The customer support bot case study illustrates how to create a system that can answer customer questions, troubleshoot problems, and provide appropriate assistance or escalation.

### System Architecture

```mermaid
graph TD
    A["CustomerSupportBot"] --> B["Query Understanding"]
    A --> C["Knowledge Retrieval"]
    A --> D["Response Generation"]
    A --> E["Escalation Handling"]
    
    B --> B1["Intent Classification"]
    B --> B2["Entity Extraction"]
    B --> B3["Sentiment Analysis"]
    
    C --> C1["Knowledge Base Lookup"]
    C --> C2["Information Relevance Ranking"]
    
    D --> D1["Solution Formulation"]
    D --> D2["Step-by-step Instructions"]
    D --> D3["Clarity Optimization"]
    
    E --> E1["Complexity Assessment"]
    E --> E2["Human Handoff Protocol"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Title: Customer Support Assistant Components

### Implementation Techniques

This case study demonstrates several advanced techniques:

1. **Context awareness** - Instructions for maintaining conversation history
2. **Knowledge integration** - Methods for referencing product documentation
3. **Tone management** - Guidelines for maintaining appropriate support communication style
4. **Escalation logic** - Decision tree for determining when human intervention is needed
5. **Constraint handling** - Approaches for managing limitations in the bot's capabilities

The customer support bot particularly showcases prompt chaining, where different stages of the support process use different specialized prompts to handle tasks like query classification, knowledge retrieval, and response formulation.

Sources: [real_world_prompting/README.md:12]()

## Cross-Case Study Analysis

Analyzing the three case studies reveals common patterns and unique challenges across different domains. This analysis helps identify widely applicable prompt engineering techniques versus domain-specific approaches.

```mermaid
graph LR
    A["Case Study Domains"] --> B["Medical Consultation"]
    A --> C["Call Summarization"]
    A --> D["Customer Support"]
    
    subgraph "Common Techniques"
        E["Clear Role Definition"]
        F["Structured Output Format"]
        G["Step-by-step Reasoning"]
        H["Hallucination Controls"]
        I["Data/Instruction Separation"]
    end
    
    subgraph "Domain-Specific Techniques"
        J["Medical: Factual Verification"]
        K["Call Summary: Speaker Analysis"]
        L["Support: Escalation Logic"]
    end
    
    B --> J
    C --> K
    D --> L
    
    B & C & D --> E & F & G & H & I
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Title: Common Patterns Across Case Studies

### Key Insights from Case Studies

The analysis of these case studies yields important insights for effective prompt engineering:

1. **Domain expertise matters** - Each case study demonstrates the importance of incorporating domain-specific knowledge and terminology in prompts
2. **Structured outputs improve reliability** - All case studies use structured formats to ensure consistent, organized responses
3. **Hierarchical prompts are effective** - Breaking complex tasks into subtasks with clear instructions improves performance
4. **Testing with diverse examples is critical** - Each case study went through multiple rounds of testing with a variety of inputs
5. **Explicit guardrails prevent common failures** - Specifically addressing potential issues in prompts helps avoid them

Sources: [real_world_prompting/README.md:3-12]()

## Adaptation Guidelines

These case studies serve as templates that can be adapted to similar applications. When adapting these approaches to new domains, consider:

| Consideration | Questions to Ask | Example Adaptation |
|--------------|------------------|-------------------|
| Domain Knowledge | What specific terminology and concepts are relevant? | Adapting medical prompt to legal domain would require legal terminology |
| Data Structure | What format is the input data? How should it be parsed? | Adapting call summarizer to email threads would require different parsing logic |
| Output Requirements | What format and level of detail is needed in the output? | Adjusting customer support bot for technical vs. non-technical users |
| Evaluation Criteria | How will success be measured? | Developing specific accuracy metrics for each domain |
| Ethical Considerations | What are the ethical constraints in this domain? | Adding domain-appropriate disclaimers and limitations |

These case studies demonstrate that effective prompt engineering combines general best practices with domain-specific considerations to create robust, reliable applications.

Sources: [real_world_prompting/README.md:1-12]()

---

# Page: License and Usage

# License and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the licensing terms, permitted usage, and restrictions that apply to the Anthropic courses repository. It explains how you can legally use, share, and adapt the educational materials while respecting copyright and attribution requirements.

## License Overview

The Anthropic courses repository is licensed under the **Creative Commons Attribution-NonCommercial 4.0 International Public License** (CC BY-NC 4.0). This license governs all content contained within the repository, including educational materials, code examples, and documentation.

```mermaid
flowchart TD
    A["Anthropic Courses Repository"] --> B["CC BY-NC 4.0 License"]
    B --> C["Attribution Requirement"]
    B --> D["NonCommercial Restriction"]
    B --> E["Share-Alike Not Required"]
    B --> F["Modification Permitted"]

    C --> G["Must credit Anthropic"]
    C --> H["Must indicate changes"]
    C --> I["Must link to license"]

    D --> J["Personal use"]
    D --> K["Educational use"]
    D --> L["Research use"]
    D --> M["No commercial use"]
```

**Title: License Components and Requirements**

Sources: [LICENSE:1-407]()

## What You Can Do

Under the CC BY-NC 4.0 license, you are permitted to:

1. **Use the materials** for personal learning, educational purposes, and non-commercial research
2. **Share the materials** with others for non-commercial purposes
3. **Adapt the materials** by modifying, transforming, or building upon them for non-commercial purposes
4. **Use the materials in any medium or format**, whether now known or created in the future
5. **Make technical modifications** necessary to use the materials with different technologies

```mermaid
flowchart LR
    A["Users"] --> B["Permitted Actions"]
    
    B --> C["Use"]
    B --> D["Share"]
    B --> E["Adapt"]
    
    C --> C1["Personal Learning"]
    C --> C2["Academic Teaching"]
    C --> C3["Non-profit Training"]
    
    D --> D1["Distribute to Students"]
    D --> D2["Share with Colleagues"]
    D --> D3["Include in Non-commercial Presentations"]
    
    E --> E1["Create Derivative Works"]
    E --> E2["Translate Materials"]
    E --> E3["Expand Examples"]
```

**Title: Permitted Usage Pathways**

Sources: [LICENSE:144-156](), [LICENSE:175-190]()

## Restrictions

The following restrictions apply to the usage of materials in this repository:

1. **No Commercial Use**: You cannot use the materials primarily for commercial advantage or monetary compensation
2. **No Additional Restrictions**: You cannot apply legal terms or technological measures that legally restrict others from doing anything the license permits

### Commercial Use Definition

The license defines "NonCommercial" as "not primarily intended for or directed towards commercial advantage or monetary compensation." For clarity, this means you cannot:

- Sell the materials or derivative works
- Use the materials in commercial training programs that charge fees
- Include the materials in commercial products or services

Sources: [LICENSE:116-122](), [LICENSE:151-155]()

## Attribution Requirements

When sharing or adapting the materials, you must provide appropriate attribution by:

1. Identifying Anthropic as the creator of the materials
2. Including a copyright notice
3. Including a notice that refers to the CC BY-NC 4.0 license
4. Providing a link to the license
5. Indicating if you have modified the materials

This attribution should be provided in a reasonable manner based on the medium and context in which you are sharing the materials.

### Attribution Example

```
This material is adapted from Anthropic's courses repository 
(https://github.com/anthropics/courses), licensed under CC BY-NC 4.0 
(https://creativecommons.org/licenses/by-nc/4.0/).
Modifications: [describe your changes if applicable]
```

Sources: [LICENSE:227-267]()

## Course-Specific Usage

The repository contains five educational courses that are all subject to the same license terms:

| Course Name | Purpose | Usage Context |
|-------------|---------|---------------|
| API Fundamentals | Teaching essentials of working with Claude SDK | Learning API interactions, parameters, etc. |
| Prompt Engineering Tutorial | Step-by-step guide to key prompting techniques | Learning prompt engineering principles |
| Real World Prompting | Complex real-world prompt applications | Applying techniques to realistic scenarios |
| Prompt Evaluations | Writing production prompt evaluations | Quality measurement for prompt systems |
| Tool Use | Implementation of tool use in workflows | Extending Claude's capabilities |

All examples use Claude 3 Haiku by default to keep API costs down for learners, but you may substitute other Claude models as needed.

Sources: [README.md:3-11]()

## Course Repository Structure

The relationship between the different courses and their licensing is illustrated below:

```mermaid
graph TD
    A["Anthropic Courses Repository"] --> B["LICENSE File"]
    A --> C["Course Materials"]
    
    B --> B1["CC BY-NC 4.0"]
    
    C --> D["API Fundamentals"]
    C --> E["Prompt Engineering Tutorial"]
    C --> F["Real World Prompting"]
    C --> G["Prompt Evaluations"]
    C --> H["Tool Use"]
    
    B1 --> D
    B1 --> E
    B1 --> F
    B1 --> G
    B1 --> H
    
    D --> D1["Code Examples"]
    D --> D2["Documentation"]
    D --> D3["Tutorials"]
    
    E --> E1["Interactive Exercises"]
    E --> E2["Technique Guides"]
    
    F --> F1["Case Studies"]
    F --> F2["Practical Applications"]
    
    G --> G1["Evaluation Methods"]
    G --> G2["Quality Metrics"]
    
    H --> H1["Integration Patterns"]
    H --> H2["Implementation Examples"]
```

**Title: Repository Structure and License Application**

Sources: [README.md:3-11](), [LICENSE:104-113]()

## Modifying and Adapting Materials

You are allowed to modify and adapt the materials from this repository, with the following conditions:

1. Your adaptations must also be shared under non-commercial terms
2. You must clearly indicate that you've modified the original materials
3. You cannot use Anthropic's name or logo in a way that suggests endorsement of your adaptations
4. Your modifications must not substantially alter the educational intent of the materials

When sharing your adaptations, make sure to respect the attribution requirements outlined above.

Sources: [LICENSE:251-252](), [LICENSE:269-271]()

## Disclaimer and Liability

The materials in this repository are provided "as-is" and "as-available" without warranties of any kind. Anthropic makes no representations or warranties concerning the materials, including their accuracy, fitness for a particular purpose, or non-infringement.

Anthropic will not be liable for any losses, costs, expenses, or damages arising from the use of these materials.

Sources: [LICENSE:299-323]()

## Term and Termination

The license applies for the term of the copyright and similar rights licensed. However, if you fail to comply with the license terms, your rights under this license terminate automatically.

If your right to use the materials has terminated and you cure the violation within 30 days of discovery, your rights are reinstated automatically.

Sources: [LICENSE:326-352]()

## Additional Resources

For more information about:

- Learning to use Claude with the materials: see [API Fundamentals](#2)
- Practical prompt engineering techniques: see [Prompt Engineering Techniques](#3)
- How to evaluate prompts: see [Prompt Evaluations](#4)
- Real-world applications: see [Real World Applications](#5)

Sources: [README.md:3-11]()