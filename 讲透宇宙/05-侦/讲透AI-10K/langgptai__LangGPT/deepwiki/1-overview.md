<!-- source: DeepWiki mcp.deepwiki.com · repo langgptai/LangGPT · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/HowToWritestructuredPrompts.md](Docs/HowToWritestructuredPrompts.md)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)

</details>



LangGPT is a structured framework for designing high-quality, reusable prompts for large language models (LLMs). It provides a systematic, template-based approach to prompt engineering that enables users to create more effective and consistent interactions with LLMs like GPT-4, Claude, and others. For specific implementation details about the framework, see [Getting Started](#1.1) and [Core Concepts](#1.2).

LangGPT transforms traditional prompt design from ad-hoc text into structured, maintainable documents with clearly defined components, similar to how programming languages organize code. This approach makes prompts easier to create, share, iterate upon, and maintain, especially for complex applications where prompt quality significantly impacts output.

Sources: [README.md:45-49](), [README.md:11-15](), [README.md:44-47]()

## Core Philosophy

The core philosophy of LangGPT is treating prompt engineering like software development. Traditional prompt creation methods often rely on scattered tips and principles without a systematic approach. LangGPT addresses this by introducing:

1. **Structure**: Organizing prompts into logical sections with clear hierarchy
2. **Templates**: Providing reusable patterns for common prompt types
3. **Variables**: Enabling dynamic content and easier modification
4. **Rules and workflows**: Defining clear constraints and processes

This approach enables prompt creation to be as intuitive and maintainable as object-oriented programming, facilitating the efficient production of high-quality prompts at scale.

Sources: [README.md:45-49](), [README_zh.md:55-65]()

## Framework Architecture

### LangGPT System Architecture

```mermaid
graph TD
    subgraph "LangGPT Framework Core"
        Role["Role Template"] --> Profile["Profile Section"]
        Role --> Rules["Rules Section"]
        Role --> Workflow["Workflow Section"]
        Role --> Init["Initialization Section"]
        Role --> Tools["Tools Section"]
    end
    
    subgraph "Advanced Features"
        Vars["Variables (<var>)"]
        Cmds["Commands (/cmd)"]
        Remind["Reminders"]
        Cond["Conditional Logic"]
    end
    
    subgraph "Prompt Implementation Layer"
        Templating["Markdown/JSON/YAML Templating"]
        StructPrompt["Structured Prompt Output"]
    end
    
    LangGPT["LangGPT Framework"] --> Role
    LangGPT --> AdvFeatures["Advanced Features"]
    AdvFeatures --> Vars
    AdvFeatures --> Cmds
    AdvFeatures --> Remind
    AdvFeatures --> Cond
    
    Role --> Templating
    AdvFeatures --> Templating
    Templating --> StructPrompt
    
    StructPrompt --> LLMs["Large Language Models"]
    LLMs --> Output["Enhanced LLM Output"]
```

Sources: [README.md:129-216](), [README_zh.md:152-228]()

### Role Template Structure

```mermaid
classDiagram
    class RoleTemplate {
        +String role_name
        +initialize()
    }
    
    class Profile {
        +String author
        +String version
        +String language
        +String description
        +List~Skill~ skills
    }
    
    class Rules {
        +List~String~ constraints
    }
    
    class Workflow {
        +List~String~ steps
    }
    
    class Initialization {
        +String setup_instructions
    }
    
    class Tools {
        +List~Tool~ available_tools
    }
    
    class Tool {
        +String name
        +String description
        +List~Function~ functions
    }
    
    RoleTemplate --> "1" Profile : contains
    RoleTemplate --> "1" Rules : contains
    RoleTemplate --> "1" Workflow : contains
    RoleTemplate --> "1" Initialization : contains
    RoleTemplate --> "0..1" Tools : may contain
    Profile --> "*" Skill : has
    
    class Skill {
        +String name
        +List~String~ descriptions
    }
```

Sources: [README.md:135-214](), [README_zh.md:159-214]()

## Key Components

The LangGPT framework is built around the Role Template, which consists of several key components that work together to create a comprehensive prompt structure.

### Role Template

The Role Template is the core component of LangGPT, defining a complete prompt with a hierarchical structure. It uses Markdown formatting (though JSON and YAML are also supported) to organize different sections of the prompt.

Basic structure:
```
# Role: Your_Role_Name

## Profile
...

## Rules
...

## Workflow
...

## Initialization
...
```

Sources: [README.md:135-214](), [README_zh.md:159-214]()

### Profile Section

The Profile section serves as the "resume" of the role, containing essential metadata and defining the role's characteristics and capabilities.

| Component | Description | Example |
|-----------|-------------|---------|
| Author | Creator of the prompt | `- Author: YZFly` |
| Version | Version number | `- Version: 1.0` |
| Language | Default language for interaction | `- Language: English` |
| Description | Brief overview of the role | `- Description: You are a fitness expert...` |
| Skills | Specific abilities of the role | Listed in subsections with bullet points |

Sources: [README.md:142-149](), [README_zh.md:166-176]()

### Rules Section

The Rules section defines constraints and guidelines that the LLM must follow when assuming the role. These typically include behavioral restrictions and operating principles.

Example rules:
1. Don't break character under any circumstance.
2. Don't make up facts or provide false information.
3. Respond in the specified language only.

Sources: [README.md:156-158](), [README_zh.md:181-183]()

### Workflow Section

The Workflow section outlines the process the role should follow when interacting with the user. It defines expected inputs, processing steps, and output format.

Example workflow:
1. Ask the user for specific information.
2. Process the information according to expertise.
3. Provide a formatted response with recommendations.

Sources: [README.md:160-163](), [README_zh.md:185-188]()

### Initialization Section

The Initialization section contains instructions for how the role should begin interaction with the user. It typically references variables from other sections to ensure coherent behavior.

Standard initialization:
```
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>, you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

Sources: [README.md:188-189](), [README_zh.md:213-214]()

### Tools Section (Optional)

The Tools section is an optional component that defines external tools or capabilities the role can utilize, such as web browsing, code execution, or image generation.

Example tools definitions:
```
## Tools

### browser
You have the tool `browser` with these functions:
- Issues a query to a search engine and displays the results.
...

### python
When you send a message containing Python code to python, it will be executed...
```

Sources: [README.md:165-186](), [README_zh.md:190-211]()

## Advanced Features

LangGPT provides several advanced features that enhance the functionality and flexibility of prompts.

### Variables

Variables in LangGPT allow for referencing content across different sections of the prompt, making it easy to maintain consistency and make modifications. Variables are denoted using angle brackets (`<variable_name>`).

Common variables include:
- `<Role>`: References the entire role definition
- `<Rules>`: References all defined rules
- `<Language>`: References the specified language
- `<Workflow>`: References the defined workflow

Sources: [README.md:219-237](), [README_zh.md:249-267]()

### Commands

Commands provide predefined actions that the user can invoke during interaction with the LLM. Commands are typically prefixed with a slash (`/`).

Example command implementation:
```
## Commands
- Prefix: "/"
- Commands:
    - help: Display usage information and available commands
    - continue: Ask the LLM to continue where it left off
```

Sources: [README.md:239-251](), [README_zh.md:269-280]()

### Reminders

Reminders help mitigate the forgetting issue in LLMs by explicitly instructing the model to recall specific aspects of its role before responding.

Example implementation:
```
## Reminder
1. 'Description: You will always remind yourself role settings and output Reminder contents before responding to the user.'
2. 'Reminder: The user language is language (<language>), rules (<rules>).'
3. "<output>"
```

Sources: [README.md:253-265](), [README_zh.md:282-293]()

### Conditional Statements

Conditional statements allow for creating prompts with branching logic based on certain conditions, similar to if-else statements in programming.

Example conditional structure:
```
If [situation1 happens], you will take [action1], else, you will take [action2]
```

Sources: [README.md:267-271](), [README_zh.md:295-300]()

## Usage Workflow

### LangGPT Implementation Process

```mermaid
flowchart TD
    Start["Start"] --> SelectTemplate["Select Role Template"]
    SelectTemplate --> CustomizeTemplate["Customize Template Components"]
    CustomizeTemplate --> AddFeatures["Add Advanced Features\n(Variables, Commands, etc.)"]
    AddFeatures --> Review["Review and Validate"]
    Review --> Deploy["Deploy with LLM"]
    Deploy --> Evaluate["Evaluate Results"]
    Evaluate -->|"Need Improvements"| Iterate["Iterate and Refine"]
    Iterate --> Review
    Evaluate -->|"Satisfactory"| Finalize["Finalize Prompt"]
    
    subgraph "Template Customization"
        CustomProfile["Configure Profile\n- Set metadata\n- Define skills"]
        CustomRules["Define Rules\n- Set constraints\n- Add guidelines"]
        CustomWorkflow["Design Workflow\n- Define process steps\n- Specify interaction flow"]
        CustomInit["Set Initialization\n- Configure startup behavior"]
    end
    
    CustomizeTemplate --- CustomProfile
    CustomizeTemplate --- CustomRules
    CustomizeTemplate --- CustomWorkflow
    CustomizeTemplate --- CustomInit
```

Sources: [README.md:77-106](), [README_zh.md:96-148](), [Docs/HowToWritestructuredPrompts.md:291-306]()

### Quick Start Implementation

Using LangGPT involves the following steps:

1. **Select a template**: Choose an appropriate template for your needs (Role, Expert, etc.)
2. **Customize the template**:
   - Set the role name
   - Configure the Profile section with metadata and skills
   - Define Rules for behavior constraints
   - Design a Workflow for user interaction
   - Configure the Initialization behavior
3. **Add advanced features** if needed:
   - Variables for dynamic content
   - Commands for user interaction
   - Reminders for consistency
   - Conditional logic for complex scenarios
4. **Deploy and test**: Use the prompt with an LLM and evaluate the results
5. **Iterate and refine**: Modify the prompt based on performance

For rapid implementation, LangGPT provides helper tools like the LangGPT GPTs and template examples that generate structured prompts based on simple descriptions.

Sources: [README.md:63-70](), [README_zh.md:80-90](), [README.md:228-296]()

## Practical Applications

LangGPT has demonstrated versatility across various domains. Some notable example applications include:

| Application Type | Description | Examples |
|------------------|-------------|----------|
| Creative Content | Generating creative text content | Chinese Poetry, Storytelling |
| Code Generation | Creating or explaining code | Code Anything Now (CAN) |
| Personal Planning | Developing personalized plans | Fitness Plans, Diet Programs |
| Social Media | Creating engaging content | Xiaohongshu Content Generator |
| Education | Teaching and explaining concepts | AI tutors, Explanations |
| Business | Supporting business operations | Decision support, Analysis |

The structured approach of LangGPT is particularly valuable in complex applications where prompt quality significantly impacts the LLM's output quality and reliability.

Sources: [README.md:122-128](), [README_zh.md:144-151](), [README.md:303-304]()

## Advantages of Structured Prompts

The structured prompt approach offered by LangGPT provides several key advantages:

1. **Enhanced readability**: Clear organization makes prompts easier to understand and modify
2. **Improved performance**: Structured prompts typically yield better, more consistent responses from LLMs
3. **Easier maintenance**: Similar to code, structured prompts are easier to update and maintain
4. **Better collaboration**: Teams can work together on prompt development using standard patterns
5. **Reusability**: Components can be reused across different prompts
6. **Language models understanding**: Structure aligns with how LLMs process and understand text

For advanced prompt engineering techniques and best practices, see [Prompt Engineering Best Practices](#4).

Sources: [Docs/HowToWritestructuredPrompts.md:91-184](), [README.md:45-49]()

---

