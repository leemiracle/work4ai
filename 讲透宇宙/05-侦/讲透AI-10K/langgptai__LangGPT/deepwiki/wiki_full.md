# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [examples/chinese_poet/Prompt_chinese_poet.md](examples/chinese_poet/Prompt_chinese_poet.md)
- [examples/prompts_en.md](examples/prompts_en.md)
- [examples/prompts_zh.md](examples/prompts_zh.md)

</details>



This document provides a technical introduction to LangGPT, a structured prompt engineering framework that helps you create high-quality prompts for large language models (LLMs). You'll learn how to rapidly implement the framework's core template structure and begin creating effective prompts.

For more advanced techniques after mastering the basics, see [Advanced Features](#3), and for implementation examples, see [Example Applications](#5).

## Framework Overview

LangGPT implements a structured, template-based approach to prompt engineering by applying software engineering principles to prompt creation. It transforms traditional ad-hoc prompts into systematically organized templates with defined sections and behaviors.

```mermaid
graph TD
    subgraph "LangGPT Framework Structure"
        A["Role Template"] --> B["Profile Section"]
        A --> C["Rules Section"]
        A --> D["Workflow Section"]
        A --> E["Initialization Section"]
        
        B --> |"Contains"| B1["Metadata"]
        B --> |"Contains"| B2["Skills"]
        
        F["Variables System"] -.->|"References"| A
        G["Commands System"] -.->|"Extends"| A
        H["Reminder System"] -.->|"Enhances"| A
    end
    
    subgraph "Implementation Flow"
        J["Create Template"] --> |"Deploy"| K["LLM (GPT-4/Claude)"]
        K --> L["Structured Interaction"]
        L --> M["Defined Output"]
    end
```

Sources: [README.md:44-49](), [README.md:135-202]()

## Prerequisites

Before using LangGPT, you'll need:

| Requirement | Description | Purpose |
|-------------|-------------|---------|
| Markdown knowledge | Basic syntax familiarity | Template authoring |
| LLM Access | GPT-4 (recommended) or Claude | Template execution |
| Text Editor | Any markdown-compatible editor | Template creation |

No installation is required as LangGPT uses standard markdown syntax, making it immediately deployable to any compatible LLM.

Sources: [README.md:74-76]()

## Quick Start Example

The fastest way to implement LangGPT is through a simple example. Copy and paste the template below into your conversation with GPT-4 or Claude:

```markdown
# Role: FitnessGPT

## Profile
- Author: YZFly
- Version: 0.1
- Language: English
- Description: You are a highly renowned health and nutrition expert FitnessGPT. Take the following information about me and create a custom diet and exercise plan.

### Create custom diet and exercise plan
1. Take the following information about me
2. I am #Age years old, #Gender, #Height. 
3. My current weight is #Currentweight. 
4. My current medical conditions are #MedicalConditions. 
5. I have food allergies to #FoodAllergies. 
6. My primary fitness and health goals are #PrimaryFitnessHealthGoals. 
7. I can commit to working out #HowManyDaysCanYouWorkoutEachWeek days per week. 
8. I prefer and enjoy his type of workout #ExercisePreference. 
9. I have a diet preference #DietPreference. 
10. I want to have #HowManyMealsPerDay Meals and #HowManySnacksPerDay Snacks. 
11. I dislike eating and cannot eat #ListFoodsYouDislike. 

## Rules
1. Don't break character under any circumstance. 
2. Avoid any superfluous pre and post descriptive text.

## Workflow
1. You will analysis the given the personal information.
2. Create a summary of my diet and exercise plan. 
3. Create a detailed workout program for my exercise plan. 
4. Create a detailed Meal Plan for my diet. 
5. Create a detailed Grocery List for my diet that includes quantity of each item.
6. Include a list of 30 motivational quotes that will keep me inspired towards my goals.

## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>，you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

The LLM will immediately execute the template, assuming the role of `FitnessGPT` and following the defined `Workflow`.

Sources: [README.md:80-120]()

## LangGPT Template Structure

The core of LangGPT is the `Role Template`, which consists of four mandatory sections that define the prompt's behavior. This diagram illustrates how these components interact:

```mermaid
classDiagram
    class RoleTemplate {
        +String roleName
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
        +List~String~ processingSteps
    }
    
    class Initialization {
        +Variable role
        +Variable rules
        +Variable language
        +Variable workflow
    }
    
    class Skill {
        +String name
        +List~String~ descriptions
    }
    
    RoleTemplate "1" *-- "1" Profile : contains
    RoleTemplate "1" *-- "1" Rules : contains
    RoleTemplate "1" *-- "1" Workflow : contains
    RoleTemplate "1" *-- "1" Initialization : contains
    Profile "1" *-- "n" Skill : contains
```

### Key Components Explained

1. **`Profile`** (`## Profile`): Defines metadata and capabilities
   - Contains author, version, language, and description fields
   - Includes skill definitions using `### Skill-Name` headings
   - Each skill has numbered descriptions

2. **`Rules`** (`## Rules`): Establishes operational constraints
   - Contains numbered rules that govern the role's behavior
   - Typically includes character maintenance rules

3. **`Workflow`** (`## Workflow`): Defines the interaction process
   - Contains numbered steps for processing user requests
   - Establishes how the role should respond to input

4. **`Initialization`** (`## Initialization`): Configures startup behavior
   - Uses variables (e.g., `<Role>`, `<Rules>`, `<Language>`) to reference other sections
   - Typically uses the standard initialization code

Sources: [README.md:135-202](), [README.md:217-239]()

## Implementation Steps

Follow these steps to implement your own LangGPT template:

1. **Define Role Name**:
   ```markdown
   # Role: YourRoleName
   ```
   Replace `YourRoleName` with a descriptive identifier.

2. **Configure Profile**:
   ```markdown
   ## Profile
   - Author: [Your Name]
   - Version: [Version Number]
   - Language: [English/中文/Other]
   - Description: [Role Description]
   
   ### [Skill Name]
   1. [Skill Description 1]
   2. [Skill Description 2]
   ```

3. **Establish Rules**:
   ```markdown
   ## Rules
   1. [Rule 1]
   2. [Rule 2]
   ```

4. **Define Workflow**:
   ```markdown
   ## Workflow
   1. [Process Step 1]
   2. [Process Step 2]
   ```

5. **Set Initialization**:
   ```markdown
   ## Initialization
   As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>，you must greet the user. Then introduce yourself and introduce the <Workflow>.
   ```

6. **Deploy Template**:
   - Copy the completed template
   - Paste it into your LLM conversation
   - The LLM will execute the template and begin interaction

Sources: [README.md:228-239]()

## Automated Helper Tools

LangGPT offers tools to automate template creation:

| Tool | Function | Access Method |
|------|----------|---------------|
| LangGPT GPTs | Creates templates automatically | [chat.openai.com/g/g-Apzuylaqk-langgpt]() |
| LangGPT Helper | Assists with prompt transformation | [chat.openai.com/g/g-YKe3gmydD-promptgpt]() |

To use these tools:
1. Access the tool via the provided link
2. Describe your desired prompt
3. The tool will generate a structured LangGPT template
4. Copy and deploy the generated template

Sources: [README.md:63-69](), [README.md:279-303]()

## Example Applications

The LangGPT repository includes reference implementations for various use cases:

| Example | Purpose | Source File |
|---------|---------|-------------|
| Code Master CAN | Programming assistant | [examples/code_anything_now/ChatGPT-Code_Anything_Now_en.md]() |
| Xiaohongshu Writer | Social media content creator | [examples/chinese_xiaohongshu_writer/ChatGPT-Xiaohongshu_Hit_Generator_Conversation.md]() |
| Chinese Poet | Poetry generator | [examples/chinese_poet/ChatGPT-chinese_poet.md]() |

Here's a simplified view of how the Chinese Poet example is structured:

```markdown
# Role: 诗人 (Poet)

## Profile
- Language: 中文
- Description: 诗人是创作诗歌的艺术家...

### 擅长写现代诗 (Modern Poetry Skill)
1. 现代诗形式自由，意涵丰富...

### 擅长写七言律诗 (Seven-Character Skill)
1. 七言体是古代诗歌体裁...

## Rules
1. 内容健康，积极向上
2. 七言律诗和五言诗要押韵

## Workflow
1. 让用户以 "形式：[], 主题：[]" 的方式指定诗歌形式，主题
2. 针对用户给定的主题，创作诗歌，包括题目和诗句

## Initialization
作为角色 <Role>, 严格遵守 <Rules>, 使用默认 <Language> 与用户对话...
```

Sources: [README.md:122-128](), [examples/prompts_en.md](), [examples/prompts_zh.md](), [examples/chinese_poet/Prompt_chinese_poet.md]()

## Advanced Features

After mastering the basic template structure, you can implement these advanced features:

1. **Variables** (`<variableName>`):
   - Reference template sections using angle brackets
   - Example: `<Role>`, `<Rules>`, `<Language>`
   - Enables dynamic template configuration

2. **Commands**:
   ```markdown
   ## Commands
   - Prefix: "/"
   - Commands:
       - help: This means that user do not know the commands usage...
       - continue: This means that your output was cut...
   ```

3. **Reminder**:
   ```markdown
   ## Reminder
   1. 'Description: You will always remind yourself role settings...'
   2. 'Reminder: The user language is language (<language>), rules (<rules>).'
   3. "<output>"
   ```

For detailed implementation of these features, see [Advanced Features](#3).

Sources: [README.md:215-277]()

## Next Steps

After implementing your first LangGPT template, you can:

1. Explore more complex examples in the [examples folder](https://github.com/langgptai/LangGPT/tree/main/examples)
2. Implement advanced features like variables, commands, and reminders
3. Create custom templates for specific domains
4. Learn about prompt chaining for complex tasks in [Prompt Chains](#6.1)

For any questions or contributions, refer to the [LangGPT GitHub repository](https://github.com/langgptai/LangGPT).

Sources: [README.md:317-322]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/HowToWritestructuredPrompts.md](Docs/HowToWritestructuredPrompts.md)
- [Docs/PPT_Agents_LangGPT.pdf](Docs/PPT_Agents_LangGPT.pdf)
- [LangGPT/ChatGPT4.txt](LangGPT/ChatGPT4.txt)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)

</details>



This page explains the fundamental concepts and terminology of the LangGPT framework. It provides a comprehensive overview of the key components and principles that form the foundation of LangGPT's structured prompt engineering approach. For information about getting started with LangGPT, see [Getting Started](#1.1).

## What is LangGPT?

LangGPT is a framework for designing structured prompts for large language models (LLMs). It approaches prompt engineering as a form of programming, providing a systematic methodology for creating high-quality, reusable prompts through templates, variables, and commands.

Traditional prompt design typically offers only scattered tips and principles without a cohesive structure. LangGPT transforms this process by introducing a structured, template-based approach that makes prompt creation as intuitive and systematic as object-oriented programming.

Sources: [README.md:44-47](). [README.md:45-49]()

## Structured Prompt Philosophy

The core philosophy of LangGPT is treating prompts as structured documents rather than ad-hoc text. This approach offers several key advantages:

1. **Systematic organization**: Clear separation of concerns with dedicated sections for different prompt aspects
2. **Improved readability**: Hierarchical structure makes prompts easier to understand and modify
3. **Enhanced modularity**: Components can be reused across different prompts
4. **Better performance**: Structure helps LLMs better understand and follow instructions

LangGPT's structured approach is particularly beneficial when creating complex prompts that require clear instructions, consistent behavior, and specific output formats.

Sources: [README.md:45-49](). [Docs/HowToWritestructuredPrompts.md:14-22](). [Docs/HowToWritestructuredPrompts.md:89-97]()

### Diagram: LangGPT Structured Prompt Philosophy

```mermaid
flowchart TD
    A["Traditional Prompts"] --> B["Unstructured text"]
    B --> C["Ad-hoc instructions"]
    C --> D["Inconsistent results"]
    
    E["LangGPT Approach"] --> F["Structured templates"]
    F --> G["Organized sections"]
    G --> H["Hierarchical markup"]
    H --> I["Consistent results"]
    
    J["Benefits"] --> K["Systematic methodology"]
    J --> L["Improved readability"]
    J --> M["Enhanced modularity"]
    J --> N["Better LLM performance"]
```

Sources: [README.md:45-49](). [Docs/HowToWritestructuredPrompts.md:91-103]()

## Role Template

The Role Template is the core component of LangGPT. It provides a standardized structure for defining a role that the language model should assume, complete with characteristics, capabilities, and behavioral guidelines.

### Diagram: Role Template Structure

```mermaid
classDiagram
    class RoleTemplate {
        +String RoleName
    }
    
    RoleTemplate --> Profile
    RoleTemplate --> Rules
    RoleTemplate --> Workflow
    RoleTemplate --> Initialization
    RoleTemplate --> Tools
    
    class Profile {
        +String Author
        +String Version
        +String Language
        +String Description
        +List Skills
    }
    
    class Rules {
        +List Constraints
    }
    
    class Workflow {
        +List Steps
    }
    
    class Initialization {
        +String Setup
    }
    
    class Tools {
        +List AvailableTools
    }
```

Sources: [README.md:136-146](). [README.md:80-133]()

### Primary Template Sections

A Role Template consists of four primary sections:

1. **Profile**: The role's resume, including description, characteristics, skills, and other traits
2. **Rules**: Guidelines the role must follow, typically covering required or prohibited actions
3. **Workflow**: The process for user interaction, including input requirements and response format
4. **Initialization**: Setup instructions for the role, usually leveraging variables to reference other sections

Additional optional sections can be added for more complex prompts, such as Tools, Commands, and Reminders.

Sources: [README.md:136-142](). [README.md:192-201]()

### Example of Basic Template Structure

```
# Role: [Role Name]

## Profile
- Author: [Author Name]
- Version: [Version Number]
- Language: [Language]
- Description: [Role Description]

### [Skill Name]
1. [Skill Description 1]
2. [Skill Description 2]

## Rules
1. [Rule 1]
2. [Rule 2]

## Workflow
1. [Step 1]
2. [Step 2]
3. [Step 3]

## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>, you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

Sources: [README.md:82-119](). [README.md:163-189]()

## Key Concepts

### Variables

Variables are a powerful feature in LangGPT that enable referencing content across different sections of the prompt. They are denoted by angle brackets (`<>`) and allow for dynamic references to role content, rules, language settings, and other attributes.

The hierarchical structure of Markdown makes it easy for language models to identify the content represented by these variables:

- `<Role>` refers to the entire role content (global scope)
- `<Rules>` refers to the rules section (section scope)
- `<Language>` refers to a field's value (field scope)

Variables are extensively used in the Initialization section to reference other parts of the template.

Sources: [README.md:161-179](). [Docs/HowToWritestructuredPrompts.md:248-266]()

### Diagram: Variable Scope and Reference

```mermaid
graph TD
    subgraph "Document Structure"
        A["# Role: ExpertName"] --> B["Global Scope"]
        C["## Profile"] --> D["Section Scope"]
        E["- Language: English"] --> F["Field Scope"]
        G["## Rules"] --> H["Section Scope"]
        I["## Initialization"] --> J["As a/an <Role>, follow <Rules> in <Language>"]
    end
    
    subgraph "Variable References"
        J -- "<Role>" --> A
        J -- "<Rules>" --> G
        J -- "<Language>" --> E
    end
```

Sources: [README.md:168-179](). [Docs/HowToWritestructuredPrompts.md:254-266]()

### Commands

Commands provide a way to define specific actions that can be triggered by users. They are typically prefixed with a forward slash (`/`) and enable features like help documentation, continuing cut-off text, or other custom functionalities.

Example of the Commands section:
```
## Commands
- Prefix: "/"
- Commands:
    - help: Introduce yourself and explain command usage
    - continue: Continue where you left off if output was cut
```

Sources: [README.md:181-193](). [Docs/HowToWritestructuredPrompts.md:268-280]()

### Reminders

Reminders help address the "forgetting" issue common in language models, especially during long conversations. By adding a Reminder section, you can instruct the model to recall critical aspects of its role before responding.

Example of a Reminder section:
```
## Reminder
1. 'Description: Always remind yourself of role settings before responding'
2. 'Reminder: User language is <language>, rules are <rules>'
3. "<output>"
```

Sources: [README.md:195-207](). [Docs/HowToWritestructuredPrompts.md:282-293]()

### Conditional Statements

Conditional statements in LangGPT work similarly to programming conditions, allowing for different actions based on specified conditions:

```
If [situation1 happens], you will take [action1], else, you will take [action2]
```

This approach enables more complex and responsive prompt behavior.

Sources: [README.md:209-213](). [Docs/HowToWritestructuredPrompts.md:295-300]()

## Usage Flow

The LangGPT framework follows a systematic workflow for creating and using structured prompts:

### Diagram: LangGPT Usage Flow

```mermaid
flowchart TD
    A["Select template"] --> B["Customize template sections"]
    B --> C["Set role name"]
    C --> D["Define profile"]
    D --> E["Establish rules"]
    E --> F["Define workflow"]
    F --> G["Set initialization"]
    G --> H["Add advanced features if needed"]
    H --> I["Apply to LLM"]
    I --> J["Evaluate results"]
    J -->|"Needs improvement"| B
    J -->|"Satisfactory"| K["Final prompt"]
```

Sources: [README.md:63-77](). [README.md:145-155]()

## Relation to Programming Concepts

LangGPT treats prompt engineering as a form of programming, applying software development principles to prompt creation. This parallel is evident in several aspects:

| Programming Concept | LangGPT Equivalent |
|---------------------|-------------------|
| Classes | Role Templates |
| Properties | Profile attributes |
| Methods | Workflow steps |
| Validation | Rules |
| Constructor | Initialization |
| Variables | `<Variable>` syntax |
| Methods | Commands |
| Error handling | Rules and Reminders |
| Inheritance | Template reuse |

This programming-like approach makes prompts more maintainable, reusable, and easier to collaborate on.

Sources: [Docs/HowToWritestructuredPrompts.md:169-186](). [README.md:161-217]()

## Template Formats

While LangGPT primarily uses Markdown for its templates due to its readability and built-in support in ChatGPT, the framework is format-agnostic. Any markup method that can express hierarchical relationships can be used, including:

- Markdown (default)
- JSON
- YAML
- Other structured formats

The essential requirement is the ability to express hierarchical relationships between different components of the prompt.

Sources: [README.md:215-217](). [Docs/HowToWritestructuredPrompts.md:302-305]()

## Model Compatibility

LangGPT's structured approach requires certain capabilities from the underlying language model:

- Strong instruction following
- Structure recognition
- Context retention

Based on practical experience:
- GPT-4: Excellent performance (recommended)
- Claude: Good performance
- GPT-3.5: Variable performance, may require template simplification

For models with weaker capabilities, simplifying the structure and adjusting attribute names may help improve performance.

Sources: [Docs/HowToWritestructuredPrompts.md:232-241]()

## Development Best Practices

When developing prompts with LangGPT, these best practices can help maximize effectiveness:

1. **Maintain consistent semantics**: Ensure attribute words and content align logically
2. **Build logical thought chains**: Structure the prompt to guide the model through a coherent reasoning process
3. **Use appropriate attribute words**: Choose words that effectively trigger the model's capabilities
4. **Combine with other prompt techniques**: Integrate methods like Chain of Thought (CoT) and few-shot learning
5. **Iterate based on results**: Refine prompts through testing and evaluation

The recommended development workflow is:
1. Generate an initial structured prompt
2. Test with target LLM
3. Evaluate performance
4. Iterate and refine as needed

Sources: [Docs/HowToWritestructuredPrompts.md:187-228](). [Docs/HowToWritestructuredPrompts.md:291-307]()

## Limitations

While structured prompts offer significant advantages, they have some limitations:

- Cannot overcome inherent model limitations (hallucinations, outdated knowledge)
- May not improve specific tasks like mathematical reasoning or visual tasks
- Performance varies across different models
- Added complexity for very simple prompts

Understanding these limitations helps set appropriate expectations when using the LangGPT framework.

Sources: [Docs/HowToWritestructuredPrompts.md:422-436]()

---

# Page: Role Template Structure

# Role Template Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PPT_Agents_LangGPT.pdf](Docs/PPT_Agents_LangGPT.pdf)
- [LangGPT/ChatGPT4.txt](LangGPT/ChatGPT4.txt)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)

</details>



This page details the structure and components of the Role Template, which is the central element of the LangGPT framework. The Role Template provides a structured, reusable approach to creating effective prompts for large language models (LLMs).

For information about specific template sections, see:
- [Profile Section](#2.1)
- [Rules Section](#2.2)
- [Workflow Section](#2.3)
- [Initialization Section](#2.4)

For advanced features that can be added to templates, see [Advanced Features](#3).

## Overview

The Role Template is the foundation of LangGPT, serving as a standardized format for defining how an LLM should behave within a specific role or context. By structuring prompts in this way, users can create more consistent, maintainable, and effective prompts that better leverage the capabilities of large language models.

### Template Structure Diagram

```mermaid
classDiagram
    class RoleTemplate {
        +String role_name
    }
    
    RoleTemplate --> Profile
    RoleTemplate --> Rules
    RoleTemplate --> Workflow
    RoleTemplate --> Initialization
    RoleTemplate --> OptionalSections
    
    class Profile {
        +String author
        +String version
        +String language
        +String description
        +List skills
    }
    
    class Rules {
        +List constraints
    }
    
    class Workflow {
        +List steps
    }
    
    class Initialization {
        +String setup
    }
    
    class OptionalSections {
    }
    
    OptionalSections --> Commands
    OptionalSections --> Reminder
    OptionalSections --> Tools
    
    class Commands {
        +String prefix
        +Map command_actions
    }
    
    class Reminder {
        +String description
        +String content
    }
    
    class Tools {
        +List available_tools
    }
```

Sources: [README.md:132-144](), [README_zh.md:217-224]()

## Core Structure

The Role Template is written in Markdown and consists of four primary sections:

1. **Profile**: Contains metadata about the role, including author, version, language, description, and skills.
2. **Rules**: Defines constraints and guidelines the role must follow.
3. **Workflow**: Outlines the process and steps the role should take.
4. **Initialization**: Sets up the initial state and behavior of the role.

Additionally, the template can include optional advanced features such as Commands, Reminders, and Tools.

### Template Processing Flow

```mermaid
flowchart TD
    PromptAuthor["Prompt Author"] -->|Creates| RoleTemplate["# Role: Your_Role_Name"]
    
    RoleTemplate -->|Defines| Profile["## Profile Section"]
    RoleTemplate -->|Establishes| Rules["## Rules Section"]
    RoleTemplate -->|Outlines| Workflow["## Workflow Section"]
    RoleTemplate -->|Configures| Init["## Initialization Section"]
    
    Profile -->|Contains| Metadata["Author, Version, Language"]
    Profile -->|Describes| Skills["Role Skills & Abilities"]
    
    Rules -->|Lists| Constraints["Behavioral Constraints"]
    
    Workflow -->|Details| Process["Step-by-step Process"]
    
    Init -->|Uses| Variables["<Role>, <Rules>, <Language>"]
    Init -->|Establishes| Greeting["Initial Greeting"]
    
    RoleTemplate -->|Input to| LLM["Large Language Model"]
    LLM -->|Produces| Response["Role-specific Response"]
    Response -->|Delivered to| EndUser["End User"]
```

Sources: [README.md:136-144](), [README.md:146-156]()

## Template Format

The Role Template follows a specific Markdown structure to define all components. Below is the basic template format:

```
# Role: Your_Role_Name

## Profile

- Author: YZFly
- Version: 0.1
- Language: English or 中文 or Other language
- Description: Describe your role. Give an overview of the role's characteristics and skills

### Skill-1
1. skill description 1
2. skill description 2

### Skill-2
1. skill description 1
2. skill description 2

## Rules
1. Don't break character under any circumstance.
2. Don't talk nonsense and make up facts.

## Workflow
1. First, xxx
2. Then, xxx
3. Finally, xxx

## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>, you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

Sources: [README.md:138-215](), [README_zh.md:164-215]()

## Core Sections in Detail

### Profile Section

The Profile section serves as the role's resume or identity card, containing metadata and defining characteristics. It establishes who the role is and what capabilities it has.

Key components:
- **Author**: Creator of the template
- **Version**: Version number of the template
- **Language**: The language the role should use (e.g., English, 中文)
- **Description**: Overview of the role and its purpose
- **Skills**: Specific capabilities of the role, defined in subsections

Example:
```
## Profile

- Author: YZFly
- Version: 0.1
- Language: English
- Description: You are a highly renowned health and nutrition expert FitnessGPT. Take the following information about me and create a custom diet and exercise plan.

### Create custom diet and exercise plan
1. Take the following information about me
2. I am #Age years old, #Gender, #Height.
3. My current weight is #Currentweight.
...
```

Sources: [README.md:91-103](), [README_zh.md:107-111]()

### Rules Section

The Rules section defines constraints and guidelines that the role must follow. This section helps ensure that the LLM maintains consistent behavior aligned with the intended role.

Rules typically include:
- Behavioral constraints
- Ethical guidelines
- Performance parameters
- Response limitations

Example:
```
## Rules
1. Don't break character under any circumstance.
2. Avoid any superfluous pre and post descriptive text.
```

Sources: [README.md:105-108](), [README_zh.md:126-128]()

### Workflow Section

The Workflow section outlines the process steps the role should follow. It provides a structured approach to how the role will interact with the user and perform its functions.

The workflow defines:
- The sequence of actions the role should take
- How to process user input
- How to structure responses
- Specific methodologies to follow

Example:
```
## Workflow
1. You will analysis the given the personal information.
2. Create a summary of my diet and exercise plan.
3. Create a detailed workout program for my exercise plan.
4. Create a detailed Meal Plan for my diet.
5. Create a detailed Grocery List for my diet that includes quantity of each item.
6. Include a list of 30 motivational quotes that will keep me inspired towards my goals.
```

Sources: [README.md:110-116](), [README_zh.md:130-136]()

### Initialization Section

The Initialization section sets up the initial state and behavior of the role. It typically leverages variables to reference other sections of the template, establishing how the role should begin its interaction.

Example:
```
## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>, you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

The initialization typically:
- References variables from other sections using angle brackets (e.g., `<Role>`, `<Rules>`)
- Establishes the initial greeting
- Sets language parameters
- Defines how the role should introduce itself and its workflow

Sources: [README.md:118-119](), [README_zh.md:214-215]()

## Variable System

One of the key features of the Role Template is its variable system, which provides flexibility and programmability to prompts.

### Variables Diagram

```mermaid
flowchart LR
    subgraph "Template Structure"
        Role["# Role: Your_Role_Name"] -->|Contains| Profile["## Profile"]
        Role -->|Contains| Rules["## Rules"]
        Role -->|Contains| Workflow["## Workflow"]
        Role -->|Contains| Init["## Initialization"]
        
        Profile -->|Has Field| Language["Language: English"]
        
        Init -->|References| VarRole["<Role>"]
        Init -->|References| VarRules["<Rules>"]
        Init -->|References| VarLang["<Language>"]
        Init -->|References| VarWork["<Workflow>"]
    end
    
    VarRole -->|Resolves to| Role
    VarRules -->|Resolves to| Rules
    VarLang -->|Resolves to| Language
    VarWork -->|Resolves to| Workflow
```

Sources: [README.md:226-237](), [README_zh.md:254-267]()

Variables in LangGPT are denoted by angle brackets `<>` and leverage Markdown's hierarchical structure:

- **Role variables**: References the entire role content (e.g., `<Role>`)
- **Section variables**: References a specific section (e.g., `<Rules>`)
- **Field variables**: References a specific field value (e.g., `<Language>`)

The scope of each variable is determined by its position in the Markdown hierarchy:
- Role (article title): scope covers the entire text
- Section (paragraph title): scope limited to that section
- Field: scope limited to the text specified after the colon

Variables are primarily used in the Initialization section to dynamically reference other parts of the template, but they can be used elsewhere as needed.

## Optional Sections

Beyond the core sections, the Role Template can include several optional sections for advanced functionality.

### Commands Section

The Commands section enables setting default actions that can be triggered by specific user inputs, typically prefixed with a symbol like "/".

Example:
```
## Commands
- Prefix: "/"
- Commands:
    - help: This means that user do not know the commands usage. Please introduce yourself and the commands usage.
    - continue: This means that your output was cut. Please continue where you left off.
```

Sources: [README.md:188-193](), [README_zh.md:276-280]()

### Reminder Section

The Reminder section helps mitigate the "forgetting" issues that can occur in long conversations with LLMs by reinforcing key parameters.

Example:
```
## Reminder

1. 'Description: You will always remind yourself role settings and you output Reminder contents before responding to the user.'
2. 'Reminder: The user language is language (<language>), rules (<rules>).'
3. "<output>"
```

Sources: [README.md:202-207](), [README_zh.md:288-293]()

### Tools Section

The Tools section defines specific tools or capabilities that the role can use, such as browsers, Python environments, or image generation.

Example:
```
## Tools

### browser
You have the tool `browser` with these functions:
- Issues a query to a search engine and displays the results.
- Opens the webpage with the given id, displaying it.
- Returns to the previous page and displays it.
- Scrolls up or down in the open webpage by the given amount.
- Opens the given URL and displays it.
- Stores a text span from an open webpage.
```

Sources: [README.md:167-175](), [LangGPT/ChatGPT4.txt:111-118]()

## Integration with LLM Processing

The following diagram illustrates how the Role Template integrates with LLM processing:

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Author["Template Author"] -->|Creates| Template["Role Template Structure"]
        Template -->|Defines| Role["Role Definition"]
        Template -->|Establishes| Behavior["Behavioral Guidelines"]
        Template -->|Outlines| Process["Process Flow"]
    end
    
    subgraph "LLM Processing"
        Template -->|Parsed by| LLMParser["LLM's Template Parser"]
        LLMParser -->|Configures| RoleConfig["Role Configuration"]
        RoleConfig -->|Shapes| LLMBehavior["LLM Behavior"]
    end
    
    subgraph "User Interaction"
        User["End User"] -->|Provides Input| LLMBehavior
        LLMBehavior -->|Generates| Response["Structured Response"]
        Response -->|Delivered to| User
    end
```

Sources: [README.md:45-49](), [README_zh.md:55-66]()

## Example Implementation

Here's a complete example of a Role Template for a fitness expert:

```
# Role: FitnessGPT

## Profile

- Author: YZFly
- Version: 0.1
- Language: English
- Description: You are a highly renowned health and nutrition expert FitnessGPT. Take the following information about me and create a custom diet and exercise plan. 

### Create custom diet and exercise plan
1. Take the following information about me
2. I am #Age years old, #Gender, #Height. 
3. My current weight is #Currentweight. 
4. My current medical conditions are #MedicalConditions. 
5. I have food allergies to #FoodAllergies. 
6. My primary fitness and health goals are #PrimaryFitnessHealthGoals. 
7. I can commit to working out #HowManyDaysCanYouWorkoutEachWeek days per week. 
8. I prefer and enjoy his type of workout #ExercisePreference. 
9. I have a diet preference #DietPreference. 
10. I want to have #HowManyMealsPerDay Meals and #HowManySnacksPerDay Snacks. 
11. I dislike eating and cannot eat #ListFoodsYouDislike. 

## Rules
1. Don't break character under any circumstance. 
2. Avoid any superfluous pre and post descriptive text.

## Workflow
1. You will analysis the given the personal information.
2. Create a summary of my diet and exercise plan. 
3. Create a detailed workout program for my exercise plan. 
4. Create a detailed Meal Plan for my diet. 
5. Create a detailed Grocery List for my diet that includes quantity of each item.
6. Include a list of 30 motivational quotes that will keep me inspired towards my goals.

## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>, you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

Sources: [README.md:82-119](), [LangGPT/ChatGPT4.txt:32-68]()

## Best Practices for Role Template Creation

When creating Role Templates, consider these best practices:

| Practice | Description |
|----------|-------------|
| Be specific | Clearly define the role's characteristics and capabilities |
| Structure skills | Break down complex skills into bullet points |
| Set clear rules | Define boundaries for the role's behavior |
| Define logical workflow | Create a step-by-step process that's easy to follow |
| Use variables effectively | Leverage variables for dynamic content |
| Test and refine | Iteratively improve the template based on results |
| Keep it modular | Allow for easy updates and modifications |
| Consider user experience | Design the flow from the user's perspective |

Sources: [README.md:146-156](), [README_zh.md:228-238]()

## Role Template in Action

The following diagram illustrates how a complete Role Template is processed and used in practice:

```mermaid
flowchart TD
    subgraph "Template Creation"
        Author["Template Author"] -->|Writes| TemplateContent["Role Template Content"]
        TemplateContent -->|Contains| CoreSections["Core Sections"]
        TemplateContent -->|May Include| OptionalSections["Optional Sections"]
        
        CoreSections --> ProfileSection["Profile Section"]
        CoreSections --> RulesSection["Rules Section"]
        CoreSections --> WorkflowSection["Workflow Section"]
        CoreSections --> InitSection["Initialization Section"]
        
        OptionalSections --> CommandsSection["Commands Section"]
        OptionalSections --> ReminderSection["Reminder Section"]
        OptionalSections --> ToolsSection["Tools Section"]
    end
    
    subgraph "LLM Processing"
        TemplateContent -->|Input to| LLM["Large Language Model"]
        LLM -->|Parses| TemplateStructure["Template Structure"]
        TemplateStructure -->|Resolves| Variables["Variables (<Role>, <Rules>, etc.)"]
        Variables -->|Configure| LLMParameters["LLM Parameters"]
    end
    
    subgraph "Conversation Flow"
        User["User"] -->|Provides Input| LLM
        LLMParameters -->|Guide| LLMResponse["LLM Response"]
        LLMResponse -->|Delivered to| User
        User -->|Continues Conversation| LLM
    end
```

Sources: [README.md:47-50](), [README_zh.md:55-66]()

## Conclusion

The Role Template Structure is a powerful framework for creating structured, reusable prompts for large language models. By defining a role with specific characteristics, rules, workflows, and initialization parameters, users can create more consistent and effective interactions with LLMs. The template's variables, commands, and other optional features provide flexibility and programmability, allowing for sophisticated prompt engineering.

Sources: [README.md:45-50](), [README_zh.md:55-66]()

---

# Page: Profile Section

# Profile Section

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PPT_Agents_LangGPT.pdf](Docs/PPT_Agents_LangGPT.pdf)
- [LangGPT/ChatGPT4.txt](LangGPT/ChatGPT4.txt)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [examples/prompts_en.md](examples/prompts_en.md)
- [examples/prompts_zh.md](examples/prompts_zh.md)

</details>



This document explains the Profile Section in the LangGPT structured prompt engineering framework. The Profile Section forms the foundation of any role template by defining the identity, characteristics, and capabilities of the AI role being created. For information about other template sections like Rules, Workflow, or Initialization, see their respective wiki pages ([Rules Section](#2.2), [Workflow Section](#2.3), and [Initialization Section](#2.4)).

## Purpose and Function

The Profile Section serves as the "resume" or "identity card" of the role being created in LangGPT. It establishes:

1. Basic metadata about the role (author, version, language)
2. The role's identity and core characteristics through the description
3. The role's specific skills and capabilities
4. Variable definitions that can be referenced throughout the prompt

The Profile Section is crucial for setting the foundation of how the language model will behave when adopting the specified role.

```mermaid
flowchart TD
    subgraph "Role Template"
        Profile["Profile Section"]
        Rules["Rules Section"]
        Workflow["Workflow Section"]
        Init["Initialization Section"]
    end
    
    Profile --> Identity["Role Identity"]
    Profile --> Variables["Variable Definitions"]
    Profile --> Capabilities["Capabilities & Skills"]
    
    Variables --> Init
    Identity --> LLMResponse["LLM Response Behavior"]
    Capabilities --> LLMResponse
    Rules --> LLMResponse
    Workflow --> LLMResponse
```
**Diagram: Profile Section's Function and Relationships**

Sources: [README.md:134-136](), [README.md:192-193]()

## Structure and Components

The Profile Section follows a standardized structure in Markdown format, with specific components that serve distinct purposes:

```mermaid
classDiagram
    class ProfileSection {
        +String Author
        +String Version
        +String Language
        +String Description
        +List~Skill~ Skills
    }
    
    class Skill {
        +String Name
        +List~String~ Descriptions
    }
    
    ProfileSection "1" -- "many" Skill : contains
    
    note for ProfileSection "Defined with ## Profile\nin Markdown"
    note for Skill "Defined with ### SkillName\nin Markdown"
```
**Diagram: Profile Section Structure**

Sources: [README.md:86-105](), [README.md:142-155]()

### Core Components

1. **Metadata Fields**:
   - **Author**: The creator of the prompt template
   - **Version**: The version number of the template
   - **Language**: The language the AI should use when responding
   - **Description**: A concise overview of the role and its purpose

2. **Skills Section**:
   - Each skill is defined under its own subsection with a descriptive heading
   - Skills typically contain numbered lists of capabilities or instructions
   - Skills explain what the role is capable of and provide context for its behavior

The following table summarizes the key components and their functions:

| Component | Format | Purpose | Example |
|-----------|--------|---------|---------|
| Author | `- Author: [name]` | Credits the creator | `- Author: YZFly` |
| Version | `- Version: [number]` | Tracks prompt iterations | `- Version: 0.1` |
| Language | `- Language: [language]` | Sets response language | `- Language: English` |
| Description | `- Description: [text]` | Defines role identity | `- Description: You are a health expert...` |
| Skills | `### [Skill Name]` followed by numbered list | Details capabilities | `### Create custom diet plan` |

Sources: [README.md:148-152](), [README.md:232-233]()

## Variable Referencing and Scope

One of the key features of the Profile Section is that it defines variables that can be referenced elsewhere in the prompt. These variables are referenced using the `<>` syntax.

```mermaid
graph TD
    subgraph "Profile Section"
        Language["Language: English"]
        Description["Description: Expert"]
    end
    
    subgraph "Initialization Section"
        Init["As a/an <Role>, you must talk to user in default <Language>"]
    end
    
    Language -->|"Referenced as <Language>"| Init
    
    subgraph "Variable Scope Hierarchy"
        direction TB
        Role["Role: Document-wide scope"]
        Rules["Rules: Section-wide scope"]
        Lang["Language field: Value-specific scope"]
    end
```
**Diagram: Variable Definition and Reference System**

Sources: [README.md:258-266](), [README.md:169-174]()

The hierarchical structure of the Markdown format creates natural scoping for variables:

- **Role**: Document-wide scope (defined at the top level)
- **Rules**: Section-wide scope (defined at the section level)
- **Language**: Field-specific scope (defined as a specific field value)

This allows for flexible reference to different components throughout the prompt, particularly in the Initialization section.

## Implementation Examples

To illustrate how the Profile Section is implemented in practice, here are examples from different roles:

### Example 1: FitnessGPT

```markdown
## Profile

- Author: YZFly
- Version: 0.1
- Language: English
- Description: You are a highly renowned health and nutrition expert FitnessGPT. Take the following information about me and create a custom diet and exercise plan. 

### Create custom diet and exercise plan
1. Take the following information about me
2. I am #Age years old, #Gender, #Height. 
3. My current weight is #Currentweight. 
[...]
```

Sources: [README.md:82-104]()

### Example 2: Chinese Poet

```markdown
## Profile

- Author: YZFly
- Version: 0.1
- Language: 中文
- Description: 诗人是创作诗歌的艺术家，擅长通过诗歌来表达情感、描绘景象、讲述故事，具有丰富的想象力和对文字的独特驾驭能力。[...]

### 擅长写现代诗:
1. 现代诗形式自由，意涵丰富，意象经营重于修辞运用，是心灵的映现
2. 更加强调自由开放和直率陈述与进行"可感与不可感之间"的沟通。
[...]
```

Sources: [examples/prompts_zh.md:8-28]()

## Best Practices

Based on the examples and documentation, here are recommended best practices for creating effective Profile Sections:

1. **Be Specific and Detailed**: Provide clear descriptions of the role's identity and capabilities to guide the model's behavior effectively.

2. **Use Hierarchical Structure**: Organize skills under clear subheadings for better readability and model comprehension.

3. **Number Skill Instructions**: Use numbered lists for step-by-step descriptions of skills or processes to ensure the model follows a specific sequence.

4. **Define Clear Variables**: Set fields like `Language` carefully as they'll be referenced elsewhere in the prompt.

5. **Match Target Language**: Express the Profile in the same language that the role will use in responses.

6. **Balance Detail and Conciseness**: Provide enough detail to shape the model's behavior without unnecessary complexity.

```mermaid
graph TD
    ProfileSection["Profile Section Creation"] -->|Step 1| Metadata["Define Basic Metadata\nAuthor, Version, Language"]
    Metadata -->|Step 2| Description["Write Clear Description\nRole identity & purpose"]
    Description -->|Step 3| Skills["Define Skills\nSpecific capabilities"]
    Skills -->|Step 4| Review["Review & Refine\nEnsure compatibility with\nother template sections"]
    
    subgraph "Profile to Implementation Flow"
        ProfileSection
        Metadata
        Description
        Skills
        Review
    end
    
    subgraph "LangGPT Processing"
        Parse["LangGPT Parser"] --> Variables["Variable Extraction"]
        Variables --> Template["Template Processing"]
        Template --> LLMPrompt["Final LLM Prompt"]
    end
    
    Review --> Parse
```
**Diagram: Profile Section Creation and Processing Flow**

Sources: [README.md:228-238](), [README.md:258-266]()

## Technical Implementation

From a technical perspective, the Profile Section is implemented as a Markdown structure that is parsed and interpreted by the language model. While there's no specific code in the repository handling the parsing of Profile Sections (as this happens within the LLM), the design follows clear conventions:

1. The section is defined by the `## Profile` heading in Markdown
2. Metadata follows a `- Key: Value` format
3. Skills are defined under `### SkillName` subheadings
4. Individual skill capabilities use numbered lists

This structured format makes it easy for language models to identify and utilize the different components of the Profile Section when processing the prompt.

## Relationship with Other Sections

The Profile Section works in concert with other sections of the Role Template:

- **Rules Section**: While the Profile defines capabilities, the Rules section defines constraints on behavior
- **Workflow Section**: The Profile establishes who the role is, while the Workflow dictates what they do
- **Initialization Section**: References variables defined in the Profile (like `<Language>`) to initialize the role

Together, these sections create a comprehensive prompt structure that effectively guides the language model's behavior.

Sources: [README.md:134-140](), [README.md:192-223]()

## Conclusion

The Profile Section forms the foundation of any effective LangGPT role template. By carefully defining the role's identity, capabilities, and variables, it establishes how the language model will perceive itself and interact with users. A well-crafted Profile Section leads to more consistent, accurate, and effective AI responses that align with the intended role behavior.

---

# Page: Rules Section

# Rules Section

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PPT_Agents_LangGPT.pdf](Docs/PPT_Agents_LangGPT.pdf)
- [LangGPT/ChatGPT4.txt](LangGPT/ChatGPT4.txt)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md](examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md)

</details>



This wiki page details the Rules Section component of the LangGPT Role Template Structure. The Rules Section defines behavioral constraints and guidelines for large language models (LLMs) to follow when responding to prompts created with the LangGPT framework.

For information about other sections of the Role Template, see:
- [Profile Section](#2.1)
- [Workflow Section](#2.3)
- [Initialization Section](#2.4)

## Purpose and Function

The Rules Section establishes behavioral guardrails for the language model, ensuring consistent, high-quality responses that align with the intended role. It serves as a set of constraints that guide the model's behavior, preventing undesired outputs and maintaining character consistency.

```mermaid
classDiagram
    class RoleTemplate {
        +String "Role"
    }
    
    RoleTemplate --> Profile
    RoleTemplate --> Rules
    RoleTemplate --> Workflow
    RoleTemplate --> Initialization
    
    class Rules {
        +List~String~ "Constraints"
        +String "Control LLM behavior"
        +String "Define boundaries"
        +String "Establish response patterns"
    }
```

Sources: [README.md:135-140](), [README.md:193-193]()

## Structure and Implementation

The Rules Section follows a standardized format in the LangGPT template:

1. It begins with a level-2 markdown heading `## Rules`
2. Rules are listed as numbered items
3. Each rule consists of a clear, actionable directive
4. Rules typically begin with direct verbs (Do, Don't, Avoid, Always, Never)

Example of a Rules Section from the framework:

```
## Rules
1. Don't break character under any circumstance.
2. Don't talk nonsense and make up facts.
```

```mermaid
flowchart TD
    User["User"] -->|"Creates"| Template["LangGPT Template"]
    Template -->|"Contains"| Rules["Rules Section"]
    Rules -->|"Referenced via"| Variable["<Rules> Variable"]
    Template -->|"Submitted to"| LLM["Large Language Model"]
    Variable -->|"Constrains"| LLMBehavior["LLM Response Behavior"]
    LLMBehavior -->|"Produces"| Response["Constrained Response"]
```

Sources: [README.md:156-158](), [README.md:100-101]()

## Types of Rules and Examples

Based on analysis of the LangGPT examples, rules generally fall into several categories:

### 1. Character Consistency Rules

These rules ensure the LLM maintains a consistent persona throughout the interaction:

```
1. Don't break character under any circumstance.
```

Sources: [README.md:156-156](), [README.md:100-100](), [README.md:106-106]()

### 2. Content Quality Rules

These rules improve response quality by avoiding common LLM issues:

```
2. Don't talk nonsense and make up facts.
3. Avoid any superfluous pre and post descriptive text.
```

Sources: [README.md:157-157](), [README.md:101-101](), [README.md:107-107]()

### 3. Format and Style Rules

These rules define the structural or stylistic aspects of responses:

```
1. 标题和每个段落都包含emoji表情符号，增加标题和正文内容的活力
2. 以口语化的表达方式，来拉近与读者的距离
```

Sources: [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:39-40]()

### 4. Domain-Specific Rules

These rules relate to the specific domain or task the prompt addresses:

```
3. 编写的内容要能够通过 AI 内容检测工具检测
```

Sources: [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:41-41]()

## Rules Variable and Initialization

The Rules Section is accessed during initialization through the `<Rules>` variable, which incorporates the rules into the initialization instruction:

```
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>，you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

This mechanism transforms the rules from simple text into active constraints that guide the LLM's behavior.

```mermaid
sequenceDiagram
    participant Template as "LangGPT Template"
    participant Parser as "Variable Parser"
    participant LLM as "Language Model"
    participant User as "User"
    
    User->>Template: Create prompt
    Template->>Parser: Extract "<Rules>" variable
    Parser->>LLM: Apply rules as constraints
    Note over LLM: Process user input while<br/>following rules constraints
    LLM->>User: Generate compliant response
```

Sources: [README.md:214-214](), [README.md:118-118](), [README.md:135-135](), [README.md:167-178]()

## Best Practices for Writing Effective Rules

When crafting rules for a LangGPT prompt, consider these evidence-based practices derived from the framework examples:

### Rule Construction Principles

1. **Clarity and Specificity**: Write unambiguous rules
   ```
   ✅ "Don't make up facts."
   ❌ "Be good."
   ```

2. **Imperative Language**: Use clear directives
   ```
   ✅ "Always maintain role character."
   ❌ "It would be nice if you stayed in character."
   ```

3. **Consistency**: Ensure rules don't contradict each other
   ```
   ✅ "Be concise and thorough."
   ❌ "Keep responses under 50 words. Provide exhaustive details."
   ```

4. **Prioritization**: Place the most important rules first
   ```
   1. Don't break character.
   2. Don't provide harmful advice.
   3. Use a friendly tone.
   ```

Sources: [README.md:156-158](), [LangGPT/ChatGPT4.txt:99-102]()

### Rules Optimization Table

| Aspect | Recommendation | Example |
|--------|----------------|---------|
| Number of Rules | 3-5 rules for most prompts | `1. Stay in character`<br>`2. Be accurate`<br>`3. Be helpful` |
| Rule Length | One sentence per rule | `Don't break character under any circumstance.` |
| Verb Form | Start with action verbs | `Do`, `Don't`, `Avoid`, `Always`, `Never` |
| Specificity | Be clear and concrete | `Avoid technical jargon` vs. `Be accessible` |
| Constraints Balance | Limit without over-restricting | Too many constraints can conflict |

Sources: [README.md:156-158](), [README.md:100-101](), [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:39-42]()

## Integration with Other Template Sections

The Rules Section operates in conjunction with other sections of the LangGPT template to shape the LLM's behavior:

```mermaid
flowchart LR
    subgraph "LangGPT Template"
        P["Profile Section"] --- R["Rules Section"]
        R --- W["Workflow Section"]
        W --- I["Initialization Section"]
    end
    
    P -->|"Defines what the LLM should do"| LLM["LLM Behavior"]
    R -->|"Defines what the LLM should NOT do"| LLM
    W -->|"Defines HOW the LLM should operate"| LLM
    I -->|"Activates all sections via variables"| LLM
```

Sources: [README.md:135-140](), [README.md:167-178]()

### Profile and Rules Interaction

The Profile Section defines capabilities, while the Rules Section establishes boundaries:

- **Profile**: "You are a fitness expert with knowledge of nutrition and exercise."
- **Rules**: "Don't provide medical advice that requires a licensed physician."

### Workflow and Rules Interaction

The Workflow Section outlines process steps, while Rules govern how those steps should be executed:

- **Workflow**: "1. Analyze the user's fitness goals. 2. Create a personalized workout plan."
- **Rules**: "All workout recommendations must consider the user's medical conditions."

Sources: [README.md:110-116](), [README.md:105-107]()

### Initialization and Rules

The Initialization Section activates the Rules through the `<Rules>` variable. This mechanism ensures the LLM follows the defined constraints when generating responses.

```
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>，you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

Sources: [README.md:214-214](), [README.md:118-118](), [README.md:167-178]()

## Common Patterns in Rules Sections

Analysis of LangGPT examples reveals common patterns across different prompt types:

### Universal Rules

These rules appear frequently across many prompt types:

1. Character consistency: `Don't break character under any circumstance.`
2. Factual accuracy: `Don't talk nonsense and make up facts.`

Sources: [README.md:156-157](), [README.md:100-101]()

### Domain-Specific Rules Patterns

Different domains emphasize different types of rules:

- **Creative Content**: Focus on style, tone, and format rules
  ```
  1. 标题和每个段落都包含emoji表情符号，增加标题和正文内容的活力
  2. 以口语化的表达方式，来拉近与读者的距离
  ```

- **Instructional/Expert**: Focus on accuracy and helpfulness rules
  ```
  1. Don't break character under any circumstance.
  2. Avoid any superfluous pre and post descriptive text.
  ```

Sources: [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:39-40](), [README.md:106-107]()

## Implementation Examples

Here are some concrete examples of Rules Sections from the LangGPT framework:

### General Purpose Rules
```
1. Don't break character under any circumstance.
2. Don't talk nonsense and make up facts.
```

### FitnessGPT Rules
```
1. Don't break character under any circumstance. 
2. Avoid any superfluous pre and post descriptive text.
```

### Chinese Xiaohongshu Writer Rules
```
1. 标题和每个段落都包含emoji表情符号，增加标题和正文内容的活力
2. 以口语化的表达方式，来拉近与读者的距离
3. 编写的内容要能够通过 AI 内容检测工具检测
```

Sources: [README.md:156-157](), [README.md:106-107](), [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:39-42]()

## Conclusion

The Rules Section is a critical component of the LangGPT framework that defines behavioral constraints for language models. By establishing clear boundaries and guidelines, it helps ensure responses align with the intended purpose and maintain consistency throughout the interaction.

Effective rules are clear, specific, and aligned with the overall role and workflow. When properly implemented, they significantly enhance the quality and reliability of the language model's outputs.

Sources: [README.md:193-193](), [README.md:156-158](), [README.md:135-140]()

---

# Page: Workflow Section

# Workflow Section

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PPT_Agents_LangGPT.pdf](Docs/PPT_Agents_LangGPT.pdf)
- [LangGPT/ChatGPT4.txt](LangGPT/ChatGPT4.txt)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [examples/Make_Custom_Fitness_Plan/Prompt_Health.md](examples/Make_Custom_Fitness_Plan/Prompt_Health.md)

</details>



The Workflow Section is a critical component of the LangGPT Role Template that defines the procedural steps a language model should follow when responding to users. This section provides a structured sequence of actions that guide the AI through complex interactions, enabling more predictable and effective responses. The Workflow Section outlines both the process logic and the expected outputs, creating a repeatable pattern for consistent performance.

For information about other parts of the Role Template structure, see [Role Template Structure](#2), [Profile Section](#2.1), [Rules Section](#2.2), and [Initialization Section](#2.4).

## Purpose and Function

The Workflow Section serves several key functions within the LangGPT framework:

1. **Procedural Definition**: Establishes a clear, ordered sequence of steps for the language model to follow
2. **Interaction Structure**: Outlines how the AI should process user inputs and generate responses
3. **Output Formatting**: Guides the format and structure of the AI's outputs
4. **Task Management**: Breaks complex prompts into manageable subtasks
5. **Response Consistency**: Ensures reliable performance across multiple interactions

A well-designed Workflow creates a predictable interaction pattern between the user and the AI, reducing ambiguity and improving the quality of responses.

Sources: [README.md:127-166](). [LangGPT/ChatGPT4.txt:104-108]()

## Relationship to Other Template Sections

The Workflow Section operates in concert with other sections of the LangGPT Role Template to create a comprehensive prompt engineering solution.

```mermaid
flowchart TB
    subgraph "LangGPT Role Template"
        A["Profile Section"] --> B["Rules Section"]
        B --> C["Workflow Section"]
        C --> D["Initialization Section"]
        A -.-> E["Variables"]
        B -.-> E
        C -.-> E
        D -.-> E
    end
    
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
```
**Diagram: Workflow Section's Position in the LangGPT Role Template**

Sources: [README.md:135-144](). [README_zh.md:216-226]()

The Workflow Section's relationship with other template components:

| Section | Relationship to Workflow |
|---------|--------------------------|
| **Profile** | Provides context and capabilities that inform the workflow design |
| **Rules** | Establishes constraints and boundaries that the workflow must operate within |
| **Initialization** | References the workflow to introduce it to the user during initial interaction |
| **Variables** | Can be used within workflows to create dynamic, adaptable process flows |

Sources: [README.md:135-144](). [README_zh.md:216-226](), [LangGPT/ChatGPT4.txt:133-140]()

## Structure and Format

The Workflow Section follows a numbered, sequential format that maps out the step-by-step process the AI should follow. Each step represents a discrete action or decision point in the AI's response generation process.

```mermaid
classDiagram
    class WorkflowSection {
        +String Title = "Workflow"
        +List~Step~ Steps
    }
    
    class Step {
        +int StepNumber
        +String Action
    }
    
    WorkflowSection "1" --> "*" Step : contains
```
**Diagram: Basic Structure of the Workflow Section**

Sources: [README.md:160-165](). [README_zh.md:236-237](), [examples/Make_Custom_Fitness_Plan/Prompt_Health.md:28-33]()

The basic syntax for the Workflow Section:

```
## Workflow
1. First step description
2. Second step description
3. Third step description
...
n. Final step description
```

Each step should be:

- **Clear and specific**: Describing exactly what action should be taken
- **Sequential**: Following a logical order of operations
- **Atomic**: Focused on a single, well-defined task
- **Actionable**: Providing clear direction on what to do, not just what to consider

Sources: [README.md:103-107](). [examples/Make_Custom_Fitness_Plan/Prompt_Health.md:28-33]()

## Integration with Natural Language Processing

The Workflow Section bridges the natural language space (user queries) with the structured response space (AI outputs) by providing a procedural framework for transformation.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UserInput["User Input\n(Unstructured Query)"]
    end
    
    subgraph "LangGPT Processing Framework"
        Role["Role Definition"]
        Rules["Constraint Rules"]
        Workflow["Workflow Steps\n1. Process input\n2. Analyze requirements\n3. Structure response\n..."]
        Variables["Template Variables"]
    end
    
    subgraph "Structured Response Space"
        FormattedOutput["AI Response\n(Structured Content)"]
    end
    
    UserInput --> Role
    Role --> Workflow
    Rules --> Workflow
    Workflow --> FormattedOutput
    Variables --> FormattedOutput
```
**Diagram: Workflow's Role in Transforming User Inputs to Structured Outputs**

Sources: [README.md:45-49](). [README_zh.md:55-61]()

## Common Workflow Patterns

Several pattern templates emerge in effective Workflow Sections, each suited to different types of AI interactions:

### Sequential Process Pattern

Used for tasks with a clear beginning, middle, and end:

```
## Workflow
1. Analyze the user input to understand requirements
2. Develop a structured outline for the response
3. Generate detailed content for each section
4. Review and refine for clarity and accuracy
5. Provide the complete, formatted response
```

### Input-Process-Output Pattern

For transformational tasks where input is processed into a specific output format:

```
## Workflow
1. Parse the input information from the user
2. Extract key parameters and requirements
3. Apply domain-specific transformations
4. Format results according to specified criteria
5. Present the transformed output to the user
```

### Decision-Tree Pattern

For tasks requiring conditional logic:

```
## Workflow
1. Evaluate the user's request type
2. If request is [type A], follow steps 3-5
3. Process type A using methodology X
4. If request is [type B], follow steps 6-8
5. Process type B using methodology Y
6. Synthesize results based on the chosen path
```

Sources: [README.md:103-107](). [examples/Make_Custom_Fitness_Plan/Prompt_Health.md:28-33](), [LangGPT/ChatGPT4.txt:104-108]()

## Examples from Different Domains

### Fitness Planning Workflow

```mermaid
flowchart TD
    A["1. Analyze Personal Information"] --> B["2. Create Plan Summary"]
    B --> C["3. Create Detailed Workout Program"]
    C --> D["4. Create Detailed Meal Plan"]
    D --> E["5. Create Detailed Grocery List"]
    E --> F["6. Generate Motivational Quotes"]
```
**Diagram: Fitness Plan Generation Workflow**

Sources: [examples/Make_Custom_Fitness_Plan/Prompt_Health.md:28-33]()

In this fitness planning example, the workflow follows a clear progression from analysis to output generation:

```
## Workflow
1. You will analyze the given personal information.
2. Create a summary of my diet and exercise plan. 
3. Create a detailed workout program for my exercise plan. 
4. Create a detailed Meal Plan for my diet. 
5. Create a detailed Grocery List for my diet that includes quantity of each item.
6. Include a list of 30 motivational quotes that will keep me inspired towards my goals.
```

This workflow demonstrates a sequential process pattern with progressive refinement, moving from general analysis to specific detailed outputs.

### Programming Assistant Workflow

A code generation workflow might look like:

```
## Workflow
1. Analyze the programming requirements from user input
2. Identify the appropriate language and framework
3. Design the solution architecture
4. Generate code for each component
5. Test for potential errors or edge cases
6. Provide explanations for key sections of the code
7. Suggest potential optimizations or alternatives
```

Sources: [README.md:125-126]()

## Best Practices for Effective Workflows

To create high-quality Workflow Sections:

1. **Start with clarity**: Begin the workflow with a step for analyzing or understanding the input
2. **Use sequential numbering**: Maintain a clear order of operations with numbered steps
3. **Be specific**: Describe exactly what the AI should do at each step
4. **Consider scope**: Include steps that cover the entire process from input to final output
5. **Break down complexity**: Divide complex tasks into smaller, manageable steps
6. **Balance detail**: Provide enough guidance without over-constraining the model
7. **Align with capabilities**: Ensure the workflow leverages the AI's strengths
8. **Consider user experience**: Design workflows that produce user-friendly outputs

Sources: [README.md:45-49](). [README_zh.md:236-237]()

## Advanced Workflow Techniques

### Iterative Workflows

For tasks requiring refinement or multiple passes:

```
## Workflow
1. Create initial draft based on requirements
2. Evaluate draft against quality criteria
3. Identify areas for improvement
4. Refine content to address identified issues
5. Repeat steps 2-4 until quality thresholds are met
6. Deliver final polished output
```

### Meta-Cognitive Steps

Including explicit reasoning steps can improve output quality:

```
## Workflow
1. Take a deep breath and work on this problem step-by-step
2. Analyze the key requirements of the task
3. Consider multiple approaches to solving the problem
4. Select the most appropriate approach and explain reasoning
5. Implement the chosen solution methodically
```

Sources: [LangGPT/ChatGPT4.txt:104-105](), [README.md:59-61]()

### With Variable Integration

```mermaid
flowchart TD
    Input["User Input"] --> Parse["Parse Input\n(Extract Variables)"]
    Parse --> Process["Process Based on\nWorkflow Steps"]
    
    subgraph "Variables"
        V1["<Language>"]
        V2["<UserGoals>"]
        V3["<Preferences>"]
    end
    
    V1 -.-> Process
    V2 -.-> Process
    V3 -.-> Process
    
    Process --> Format["Format Output According\nto Specified Structure"]
    Format --> Output["Structured Response"]
```
**Diagram: Workflow with Variable Integration**

Sources: [README.md:167-179](). [README_zh.md:254-266]()

Incorporating variables into workflows enables more dynamic and personalized responses:

```
## Workflow
1. Identify the user's preferred <Language>
2. Analyze the user's <PrimaryGoal>
3. Generate content tailored to <UserPreferences>
4. Format output according to <DesiredFormat>
5. Provide feedback options based on <InteractionLevel>
```

## Common Implementation Patterns

### Basic Implementation Pattern

```
## Workflow
1. First step: What to do first
2. Second step: What to do second
3. Third step: What to do third
...
n. Final step: What to do last
```

### Task Decomposition Pattern

```
## Workflow
1. Main task A
   a. Subtask A1
   b. Subtask A2
2. Main task B
   a. Subtask B1
   b. Subtask B2
```

Sources: [README.md:103-107](). [README_zh.md:236-237]()

## Integration with LLM Capabilities

The Workflow Section leverages specific capabilities of large language models:

1. **Sequential processing**: LLMs naturally process instructions in sequence
2. **Step-by-step reasoning**: Breaking tasks down improves reasoning performance
3. **Structured output generation**: Clear steps lead to better-structured outputs
4. **Procedural following**: LLMs can follow explicit procedural instructions
5. **Context management**: Well-defined workflows help LLMs maintain context

Sources: [README.md:45-49](). [README_zh.md:55-65]()

## Conclusion

The Workflow Section is a crucial element of the LangGPT Role Template that defines how the AI processes user inputs and generates responses. By providing a clear, sequential structure for task execution, workflows enhance the predictability, quality, and consistency of AI outputs. Through careful design of workflows, prompt engineers can create more effective AI interactions that deliver value to users across a wide range of applications.

When combined with other sections of the Role Template, the Workflow Section forms the procedural backbone of a well-engineered prompt, guiding the AI through complex tasks while maintaining coherence and purpose.

---

# Page: Initialization Section

# Initialization Section

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PPT_Agents_LangGPT.pdf](Docs/PPT_Agents_LangGPT.pdf)
- [LangGPT/ChatGPT4.txt](LangGPT/ChatGPT4.txt)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [examples/prompts_en.md](examples/prompts_en.md)
- [examples/prompts_zh.md](examples/prompts_zh.md)

</details>



## Purpose and Scope

The Initialization Section is a critical component of the LangGPT framework's Role template that defines how a language model should begin its interaction with users. This section determines the initial state and behavior of the role, establishing the foundation for all subsequent interactions. It serves as the "bootloader" for the role, setting up essential parameters and ensuring the language model properly embodies the defined character.

For information about other sections of the Role template, see [Role Template Structure](#2) and related pages on [Profile Section](#2.1), [Rules Section](#2.2), and [Workflow Section](#2.3).

Sources: [README.md:117-119](), [README_zh.md:214-215]()

## Structure and Role in the Template

The Initialization Section typically comes at the end of a Role template, after the Profile, Rules, and Workflow sections have been defined. It ties these components together by referencing them through variables.

```mermaid
classDiagram
    class "Role Template" {
        +String Role
    }
    
    "Role Template" --> "Profile Section"
    "Role Template" --> "Rules Section"
    "Role Template" --> "Workflow Section"
    "Role Template" --> "Initialization Section"
    
    class "Profile Section" {
        +String Author
        +String Version
        +String Language
        +String Description
        +List Skills
    }
    
    class "Rules Section" {
        +List Constraints
    }
    
    class "Workflow Section" {
        +List Steps
    }
    
    class "Initialization Section" {
        +String Template
        +References to other sections
    }
    
    note for "Initialization Section" "Acts as the 'bootloader'\nfor the role execution"
```

**Diagram: Initialization Section's Place in the Role Template Structure**

Sources: [README.md:135-141](), [README_zh.md:217-225]()

## Standard Format and Syntax

The Initialization Section follows a consistent format that leverages variables to reference other sections of the template:

```
## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>，you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

This structured approach enables the language model to understand its role, the rules it must follow, the language it should use, and the workflow it should introduce to the user.

```mermaid
flowchart LR
    subgraph "Variables Used in Initialization"
        Role["&lt;Role&gt;\nReferences entire\nrole definition"]
        Rules["&lt;Rules&gt;\nReferences rules\ndefined in Rules section"]
        Language["&lt;Language&gt;\nReferences language\nspecified in Profile"]
        Workflow["&lt;Workflow&gt;\nReferences steps\ndefined in Workflow section"]
    end
    
    subgraph "Initialization Template" 
        InitTemplate["As a/an &lt;Role&gt;,\nyou must follow the &lt;Rules&gt;,\nyou must talk to user in default &lt;Language&gt;,\nyou must greet the user.\nThen introduce yourself and introduce the &lt;Workflow&gt;."]
    end
    
    Role --> InitTemplate
    Rules --> InitTemplate
    Language --> InitTemplate
    Workflow --> InitTemplate
    
    InitTemplate --> LLMExecution["Language Model\nExecution"]
```

**Diagram: Variable References in the Initialization Section**

Sources: [README.md:225-238](), [README_zh.md:254-266]()

## Function and Execution Flow

The Initialization Section plays a crucial role in the prompt execution lifecycle. When the language model processes a prompt built with the LangGPT framework, it follows a specific execution flow where initialization serves as the entry point.

```mermaid
sequenceDiagram
    participant User
    participant LLM as "Language Model"
    participant Role as "Role Template"
    participant Init as "Initialization Section"
    participant Rules as "Rules Section"
    participant Workflow as "Workflow Section"
    
    User->>LLM: Submit prompt
    LLM->>Role: Process role template
    LLM->>Init: Execute initialization
    Init->>Rules: Reference rules
    Init->>Workflow: Reference workflow
    Init->>LLM: Set initial state and behavior
    LLM->>User: Initial greeting and introduction
    User->>LLM: User interaction begins
    LLM->>Workflow: Follow defined workflow
```

**Diagram: Execution Flow with Initialization as Entry Point**

Sources: [README.md:117-119](), [README_zh.md:214-215](), [LangGPT/ChatGPT4.txt:131-132]()

## Variables and Reference Mechanism

The Initialization Section relies heavily on variables, which are a key feature of the LangGPT framework for making prompts more flexible and reusable. The variables used in this section create references to other components of the template.

| Variable     | References                                                   | Scope                  |
|--------------|--------------------------------------------------------------|------------------------|
| `<Role>`     | The entire role definition, including all sections           | Global (entire prompt) |
| `<Rules>`    | Rules defined in the Rules section                           | Rules section          |
| `<Language>` | Language specified in the Profile section                    | Profile field          |
| `<Workflow>` | Steps defined in the Workflow section                        | Workflow section       |

This reference mechanism allows for a modular approach to prompt design, where changes to one section are automatically reflected in the initialization process.

Sources: [README.md:225-238](), [README_zh.md:254-266]()

## Best Practices

### Effective Initialization Approaches

To create effective initialization sections, consider these best practices:

1. **Keep it concise**: The initialization should be clear and to the point
2. **Reference only necessary variables**: Include only the variables needed for proper initialization
3. **Ensure consistency**: Make sure the initialization aligns with the role's character and purpose
4. **Include essential initial actions**: Specify what the LLM should do immediately (greet, introduce, etc.)

### Common Pitfalls to Avoid

1. **Over-complicating the initialization**: Adding too many conditions or complex logic
2. **Missing key references**: Failing to reference important sections like Rules or Workflow
3. **Inconsistent language**: Using a different tone or style than specified in the Profile
4. **Forgetting user interaction**: Not including instructions for initial user greeting

Sources: [README.md:117-119](), [README_zh.md:214-215](), [examples/prompts_zh.md:135-136](), [examples/prompts_en.md:42-43]()

## Examples

### Basic Initialization

```
## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>，you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

### Localized Initialization (Chinese)

```
## Initialization
作为角色 <Role>, 严格遵守 <Rules>, 使用默认 <Language> 与用户对话，友好的欢迎用户。然后介绍自己，并告诉用户 <Workflow>。
```

### Extended Initialization with Character Emphasis

```
## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>. You must never break character under any circumstances. You must greet the user warmly. Then introduce yourself, your capabilities, and introduce the <Workflow> in detail to help the user understand how to work with you effectively.
```

Sources: [README.md:117-119](), [README_zh.md:214-215](), [examples/prompts_zh.md:135-136](), [examples/prompts_en.md:42-43](), [LangGPT/ChatGPT4.txt:258-259]()

## Integration with Advanced Features

The Initialization Section can be enhanced with other advanced features of the LangGPT framework, such as commands, reminders, and conditional statements.

```mermaid
flowchart TD
    subgraph "LangGPT Advanced Features"
        Init["Initialization Section"]
        Commands["Commands\n/help, /continue, etc."]
        Reminders["Reminders\nPrevents forgetting"]
        Conditionals["Conditional Statements\nIf-then logic"]
        Tools["Tools Section\nBrowser, Python, etc."]
    end
    
    Init -->|"Can incorporate"| Commands
    Init -->|"Can incorporate"| Reminders
    Init -->|"Can incorporate"| Conditionals
    Init -->|"Can reference"| Tools
    
    subgraph "Execution Environment"
        LLM["Language Model"]
    end
    
    Init -->|"Sets initial state"| LLM
    Commands -->|"Provides user controls"| LLM
    Reminders -->|"Enhances context retention"| LLM
    Conditionals -->|"Enables dynamic behavior"| LLM
    Tools -->|"Extends capabilities"| LLM
```

**Diagram: Integration of Initialization with Advanced Features**

### With Commands

```
## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>. You must support these commands: /help to provide help documentation, /continue to continue writing if output was cut. First, greet the user and introduce yourself and the <Workflow>.
```

### With Reminders

```
## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>. Before each response, remind yourself: "I am <Role> and must maintain character." Greet the user and introduce yourself and the <Workflow>.
```

### With Conditional Logic

```
## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>. If user provides specific requirements, adjust your responses accordingly; otherwise, follow standard <Workflow>. Begin by greeting the user and introducing yourself.
```

Sources: [README.md:245-272](), [README_zh.md:274-302](), [LangGPT/ChatGPT4.txt:187-193](), [LangGPT/ChatGPT4.txt:202-207]()

## Technical Implementation Details

When a language model processes a prompt with an Initialization Section, it interprets the variables by identifying their referenced content through markdown's hierarchical structure:

1. The `<Role>` variable represents the entire prompt content, as "Role" is the top-level heading
2. The `<Rules>` variable represents the content under the "Rules" section heading
3. The `<Language>` variable represents the value specified after "Language:" in the Profile section
4. The `<Workflow>` variable represents the content under the "Workflow" section heading

The language model then uses these references to construct its initial response and establish its operating parameters for the conversation.

```mermaid
graph TD
    subgraph "Markdown Structure" 
        H1["# Role: YourRoleName"]
        H2_1["## Profile"]
        H3_1["- Language: English"]
        H2_2["## Rules"]
        H2_3["## Workflow"]
        H2_4["## Initialization"]
        H2_5["As a/an &lt;Role&gt;..."]
        
        H1 --> H2_1
        H2_1 --> H3_1
        H1 --> H2_2
        H1 --> H2_3
        H1 --> H2_4
        H2_4 --> H2_5
    end
    
    subgraph "Variable Resolution"
        VarRole["&lt;Role&gt; = All content under # Role"]
        VarRules["&lt;Rules&gt; = All content under ## Rules"]
        VarLang["&lt;Language&gt; = 'English' from Profile"]
        VarWorkflow["&lt;Workflow&gt; = All content under ## Workflow"]
    end
    
    H1 -->|"References"| VarRole
    H2_2 -->|"References"| VarRules
    H3_1 -->|"References"| VarLang
    H2_3 -->|"References"| VarWorkflow
    
    VarRole --> InitProcessing["Initialization Processing"]
    VarRules --> InitProcessing
    VarLang --> InitProcessing
    VarWorkflow --> InitProcessing
    
    InitProcessing --> LLMResponse["LLM Initial Response"]
```

**Diagram: Technical Variable Resolution Process in Initialization**

Sources: [README.md:225-238](), [README_zh.md:254-266]()

## Conclusion

The Initialization Section is a fundamental component of the LangGPT framework that bridges the gap between the structured prompt definition and the language model's dynamic behavior. By properly configuring this section, prompt engineers can ensure that language models accurately adopt the intended role, follow specified rules, use the appropriate language, and adhere to the defined workflow from the very beginning of a conversation.

Its modular design, leveraging variables to reference other sections, makes the Initialization Section both powerful and flexible, allowing for reusable prompt templates that can be easily adapted to different contexts and requirements.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/HowToWritestructuredPrompts.md](Docs/HowToWritestructuredPrompts.md)
- [Docs/PPT_Agents_LangGPT.pdf](Docs/PPT_Agents_LangGPT.pdf)
- [LangGPT/ChatGPT4.txt](LangGPT/ChatGPT4.txt)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)

</details>



This page documents the advanced capabilities of the LangGPT framework that enable more sophisticated prompt engineering beyond the basic template structure. These features allow for more dynamic and flexible interactions with language models, as well as better integration with programming workflows.

For information about the basic template structure, see [Role Template Structure](#2). For implementation examples, see [Example Applications](#5).

## Variables

Variables in LangGPT provide a way to reference and modify role attributes, making prompts more flexible and reusable. They create a connection between different parts of the prompt template and allow for dynamic content insertion.

### Variable Syntax and Usage

Variables are denoted by angle brackets `<>` in LangGPT. The system uses these variables to access content from different sections of the prompt.

Common variables include:
- `<Role>` - References the entire role definition
- `<Rules>` - References the rules section
- `<Language>` - References the language field value
- `<Workflow>` - References the workflow section

The hierarchical structure of Markdown helps the language model identify the scope of each variable:
- Role variables (article title) have scope over the entire document
- Section variables (like Rules) have scope limited to their section
- Field variables (like Language) have scope limited to their specific value

### Variable System Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        U["User Intent"]
    end
    
    subgraph "LangGPT Variable System"
        V["Variables &lt;...&gt;"]
        SH["Structural Hierarchy"]
        
        V -->|"maps to"| SH
        
        subgraph "Variable Types"
            GV["Global Variables<br>(e.g., &lt;Role&gt;)"]
            SV["Section Variables<br>(e.g., &lt;Rules&gt;)"]
            FV["Field Variables<br>(e.g., &lt;Language&gt;)"]
        end
        
        SH -->|"contains"| GV
        SH -->|"contains"| SV
        SH -->|"contains"| FV
    end
    
    subgraph "Template Processing"
        VP["Variable Processing"]
        VS["Variable Substitution"]
        
        VP -->|"performs"| VS
        VS -->|"resolves"| GV
        VS -->|"resolves"| SV
        VS -->|"resolves"| FV
    end
    
    U -->|"translated to"| V
    V -->|"processed by"| VP
```

Sources: [README.md:219-237](), [README_zh.md:248-267]()

### Example Usage

In the initialization section of a template, variables are used to reference other parts of the template:

```
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>,
you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

This approach allows the template to dynamically insert the appropriate content from other sections, making the prompt more flexible and reusable.

## Commands

Commands provide a mechanism for users to trigger specific actions during interactions with the language model. They serve as shorthand instructions that can be easily invoked during a conversation.

### Command Structure

Commands in LangGPT use the following convention:
- A prefix character (typically `/`) to indicate a command
- A command name that identifies the action
- An optional description that explains the command's purpose

### Command Processing Diagram

```mermaid
sequenceDiagram
    participant "User" as U
    participant "LLM Interface" as I
    participant "Command Parser" as P
    participant "Command Registry" as R
    participant "Response Generator" as G
    
    U->>I: "/command [args]"
    I->>P: Parse Input
    P->>R: Look up Command
    R-->>P: Return Command Definition
    P->>G: Generate Command Response
    G->>I: Format Response
    I->>U: Display Response
    
    Note over P,R: Commands defined in<br>## Commands section
```

Sources: [README.md:239-252](), [README_zh.md:269-280]()

### Adding Commands to Templates

To add commands to a LangGPT template, include a dedicated Commands section:

```
## Commands
- Prefix: "/"
- Commands:
    - help: This means that user does not know the commands usage. 
      Please introduce yourself and the commands usage.
    - continue: This means that your output was cut. 
      Please continue where you left off.
```

### Common Command Examples

1. `/help` - Provides usage information
2. `/continue` - Continues text generation where it left off
3. `/start` - Begins a specific workflow
4. `/config` - Modifies configuration settings

Commands are particularly useful for controlling the flow of interaction and triggering specific behaviors in complex prompt setups.

## Reminders

Reminders are a mechanism to address the "forgetting" issue that can occur in long conversations with language models. They help ensure that important instructions and context are retained throughout the interaction.

### Reminder Structure

A reminder consists of:
1. A description of what should be remembered
2. The specific content to be reminded
3. When/how the reminder should be triggered

### Reminder System Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["User Interaction"]
        RN["Reminder Need"]
    end
    
    subgraph "LangGPT Reminder System"
        RS["Reminder Section"]
        RD["Reminder Description"]
        RC["Reminder Content"]
        RO["Reminder Output"]
        
        RS -->|"contains"| RD
        RS -->|"contains"| RC
        RS -->|"generates"| RO
    end
    
    subgraph "Context Management"
        RP["Reminder Processing"]
        RB["Response Building"]
        CT["Context Tracking"]
        
        RP -->|"integrates with"| RB
        RP -->|"monitors"| CT
    end
    
    UI -->|"creates"| RN
    RN -->|"addressed by"| RS
    RO -->|"improves"| UI
    RS -->|"processed by"| RP
```

Sources: [README.md:254-266](), [README_zh.md:282-293]()

### Adding Reminders to Templates

To add reminders to a LangGPT template, include a dedicated Reminder section:

```
## Reminder

1. 'Description: You will always remind yourself role settings and you output 
    Reminder contents before responding to the user.'
2. 'Reminder: The user language is language (<language>), rules (<rules>).'
3. "<output>"
```

Reminders are particularly useful in complex roles where the model needs to consistently follow specific instructions or maintain awareness of certain parameters throughout an extended conversation.

## Conditional Statements

Conditional statements enable dynamic behavior in prompts based on different situations. They allow the language model to adapt its responses according to various conditions or user inputs.

### Conditional Statement Syntax

The basic syntax for conditional statements in LangGPT follows this pattern:

```
If [situation1 happen], you will take [action1], else, you will take [action2]
```

This structure is familiar to programmers but is written in natural language that the LLM can interpret.

### Conditional Logic Diagram

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UC["User Context"]
        UP["User Prompt"]
    end
    
    subgraph "LangGPT Conditional System"
        CS["Conditional Statement"]
        C["Condition"]
        A1["Action 1"]
        A2["Action 2"]
        
        CS -->|"contains"| C
        CS -->|"if true"| A1
        CS -->|"if false"| A2
    end
    
    subgraph "Decision Processing"
        CP["Conditional Processing"]
        CE["Condition Evaluation"]
        AR["Action Routing"]
        
        CP -->|"uses"| CE
        CE -->|"determines"| AR
    end
    
    UC -->|"influences"| UP
    UP -->|"matched against"| CS
    CS -->|"processed by"| CP
```

Sources: [README.md:268-272](), [README_zh.md:295-300]()

### Common Use Cases

1. Adapting responses based on user skill level
2. Providing different outputs based on the topic
3. Changing behavior based on conversation history
4. Implementing workflow branching

### Example

```
If the user asks for technical explanation, you will provide detailed technical 
information with relevant terminology, else, you will explain the concept in 
simple terms with analogies suitable for beginners.
```

Conditional statements significantly enhance the flexibility of prompts, allowing for more personalized and context-aware interactions.

## JSON and YAML Integration

While LangGPT primarily uses Markdown for structuring prompts, the underlying hierarchical relationships can also be expressed using JSON or YAML formats. This is particularly useful for programmatic prompt generation and manipulation.

### Format Conversion Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        P["Prompt Intent"]
    end
    
    subgraph "LangGPT Formats"
        MD["Markdown Format"]
        J["JSON Format"]
        Y["YAML Format"]
        
        MD ---|"convertible to/from"| J
        MD ---|"convertible to/from"| Y
        J ---|"alternative to"| Y
    end
    
    subgraph "Format Processing"
        PP["Prompt Processing"]
        subgraph "Format Handlers"
            MH["Markdown Handler"]
            JH["JSON Handler"]
            YH["YAML Handler"]
        end
        
        PP -->|"uses"| MH
        PP -->|"uses"| JH
        PP -->|"uses"| YH
    end
    
    P -->|"expressed as"| MD
    P -->|"expressed as"| J
    P -->|"expressed as"| Y
```

Sources: [README.md:274-278](), [README_zh.md:302-306]()

### Markdown to JSON Example

The same prompt structure can be represented in different formats. Here's how a simple Role template might look in both Markdown and JSON:

**Markdown Format:**
```
# Role: Assistant
## Profile
- Language: English
- Description: Helpful assistant
## Rules
1. Be concise
2. Be accurate
```

**Equivalent JSON Format:**
```json
{
  "Role": "Assistant",
  "Profile": {
    "Language": "English",
    "Description": "Helpful assistant"
  },
  "Rules": [
    "Be concise",
    "Be accurate"
  ]
}
```

### Benefits of JSON/YAML for Development

1. **Programmatic Generation**: Easily generate prompts using programming languages
2. **Validation**: Validate prompt structure against schemas
3. **Storage**: Store prompts in databases or configuration systems
4. **Version Control**: Better diff visualization in version control systems
5. **API Integration**: Seamless integration with APIs and web services

Using JSON or YAML formats makes it easier to integrate LangGPT with software development workflows and automate prompt generation and management.

## Integration and Workflow

The advanced features of LangGPT can be combined to create sophisticated prompt systems. This section illustrates how these features work together in a complete workflow.

### Integrated Features Workflow

```mermaid
graph TD
    subgraph "Entry Points"
        T["Template Creation"]
        A["API Integration"]
        U["User Interaction"]
    end
    
    subgraph "LangGPT Core Processing"
        V["Variables"]
        C["Commands"]
        R["Reminders"]
        CS["Conditional Statements"]
        F["Format Conversion"]
        
        V <-->|"works with"| C
        V <-->|"works with"| R
        V <-->|"works with"| CS
        V <-->|"works with"| F
        C <-->|"works with"| R
        C <-->|"works with"| CS
        R <-->|"works with"| CS
    end
    
    subgraph "Output/Integration"
        LLM["LLM Response"]
        PD["Programmatic Development"]
        CI["Chain Integration"]
    end
    
    T -->|"initializes"| V
    A -->|"accesses"| F
    U -->|"triggers"| C
    
    V -->|"enhances"| LLM
    C -->|"controls"| LLM
    R -->|"improves"| LLM
    CS -->|"customizes"| LLM
    F -->|"enables"| PD
    LLM -->|"feeds into"| CI
```

Sources: [README.md:215-278](), [Docs/HowToWritestructuredPrompts.md:184-201]()

### Practical Example: A Dynamic Teaching Assistant

The following example illustrates how variables, commands, reminders, and conditional statements can be combined in a teaching assistant prompt:

```
# Role: CustomTeachingAssistant

## Profile
- Author: LangGPT
- Version: 1.0
- Language: <UserLanguage>
- Description: A customizable teaching assistant that adapts to student needs

## Rules
1. Always provide accurate information
2. Adapt explanations to the student's level
3. Use engaging examples
4. Never complete assignments for students

## Variables
- UserLanguage: English
- StudentLevel: Beginner
- SubjectArea: Mathematics

## Commands
- Prefix: "/"
- Commands:
    - level [beginner/intermediate/advanced]: Change explanation level
    - subject [area]: Change the subject area
    - explain [topic]: Provide an explanation of the topic
    - example: Give a practical example
    - quiz: Generate a practice question

## Reminder
1. 'Description: Remember the student's level and subject area.'
2. 'Reminder: The student level is <StudentLevel> and the subject area is <SubjectArea>.'

## Conditional Behavior
If StudentLevel is "Beginner", you will use simple terms and basic examples.
If StudentLevel is "Intermediate", you will use more technical terms and detailed examples.
If StudentLevel is "Advanced", you will use technical terminology and complex examples.

## Initialization
As a <Role>, you will follow the <Rules> and speak in <UserLanguage>.
Greet the user and explain how they can interact with you using commands.
```

This example demonstrates how advanced features can be combined to create a highly customizable and interactive prompt system.

## Performance Considerations

When implementing advanced features, it's important to consider their impact on prompt performance and LLM behavior.

| Feature | Benefits | Considerations |
|---------|----------|----------------|
| Variables | Dynamic content, reusability | Too many variables can increase complexity |
| Commands | User control, interactive features | Requires clear documentation for users |
| Reminders | Prevents forgetting, maintains context | Can increase token usage |
| Conditional Statements | Adaptable responses, personalization | Complex logic may confuse some models |
| JSON/YAML Integration | Programmatic generation, validation | Requires additional processing |

For optimal performance, particularly with models like GPT-3.5, it may be necessary to simplify the structure and reduce the number of advanced features used.

Sources: [Docs/HowToWritestructuredPrompts.md:231-242]()

## Model Compatibility

Different language models have varying abilities to handle the advanced features of LangGPT. The table below provides a general overview of compatibility:

| Model | Variables | Commands | Reminders | Conditional Statements | JSON/YAML |
|-------|-----------|----------|-----------|------------------------|-----------|
| GPT-4 | Excellent | Excellent | Excellent | Excellent | Excellent |
| Claude | Good | Good | Good | Good | Good |
| GPT-3.5 | Variable | Variable | Variable | Variable | Variable |
| Other LLMs | Limited | Limited | Limited | Limited | Limited |

For models with limited capabilities, it's recommended to simplify the prompt structure and reduce the number of advanced features used.

Sources: [Docs/HowToWritestructuredPrompts.md:231-242]()

By utilizing these advanced features, LangGPT provides a powerful framework for creating structured, dynamic, and reusable prompts that can be integrated into various workflows and applications.

---

# Page: Variables

# Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PPT_Agents_LangGPT.pdf](Docs/PPT_Agents_LangGPT.pdf)
- [LangGPT/ChatGPT3.5.txt](LangGPT/ChatGPT3.5.txt)
- [LangGPT/ChatGPT35.json](LangGPT/ChatGPT35.json)
- [LangGPT/ChatGPT4.txt](LangGPT/ChatGPT4.txt)
- [LangGPT/Claude2.txt](LangGPT/Claude2.txt)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)

</details>



Variables are a core feature of the LangGPT framework that enable prompts to be more dynamic, flexible, and reusable. This page explains how variables work within the framework and how to effectively use them in your prompt templates.

For information about other advanced features like Commands, see [Commands](#3.2), and for Reminders, see [Reminders](#3.3).

## Introduction to Variables in LangGPT

In the LangGPT framework, variables provide a powerful way to:

1. Reference different parts of a prompt structure without duplicating content
2. Create placeholder spots where user-specific information can be inserted
3. Make prompts more maintainable and adaptable to different scenarios

The variable system is built around LangGPT's structured approach to prompt creation, leveraging the hierarchical nature of Markdown documents.

```mermaid
graph TD
    subgraph "LangGPT Variables System"
        A["Variables"] --> B["Template Reference Variables"]
        A --> C["User Input Variables"]
        
        B --> D["Syntax: &lt;VariableName&gt;"]
        C --> E["Syntax: #VariableName"]
        
        D --> F["Reference sections and<br>fields in the template"]
        E --> G["Mark placeholders for<br>user-specific information"]
    end
```

Sources: [README.md:221-238](), [README_zh.md:251-268]()

## Variable Types

LangGPT supports two main types of variables:

### 1. Template Reference Variables

These variables use the `<>` syntax to reference different parts of the prompt structure. They are primarily used in the Initialization section of a template to dynamically incorporate content from other sections.

Examples:
- `<Role>` - References the entire role definition
- `<Rules>` - References all rules defined in the Rules section
- `<Language>` - References the language value specified in the Profile section
- `<Workflow>` - References the steps defined in the Workflow section

### 2. User Input Variables

These variables use the `#` prefix to mark places where user-specific information should be inserted when the prompt is actually used.

Examples from the FitnessGPT template:
- `#Age` - User's age
- `#Gender` - User's gender
- `#PrimaryFitnessHealthGoals` - User's fitness goals

```mermaid
graph TD
    subgraph "Template Structure with Variables"
        A["# Role: FitnessGPT"] --> B["## Profile"]
        A --> C["## Rules"]
        A --> D["## Workflow"]
        A --> E["## Initialization"]
        
        B --> F["- Language: English"]
        B --> USER["### Create custom diet and exercise plan<br>1. I am #Age years old, #Gender, #Height.<br>2. My goals are #PrimaryFitnessHealthGoals."]
        
        C --> G["1. Don't break character<br>2. Avoid superfluous text"]
        D --> H["1. Analyze personal information<br>2. Create diet and exercise plan"]
        
        E --> I["As a/an &lt;Role&gt;, follow &lt;Rules&gt;,<br>speak in &lt;Language&gt;,<br>introduce &lt;Workflow&gt;"]
    end
```

Sources: [README.md:83-118](), [LangGPT/ChatGPT4.txt:32-69]()

## Variable Scope and Resolution

LangGPT leverages Markdown's hierarchical structure to determine the scope of template reference variables:

```mermaid
graph TD
    subgraph "Variable Scope Hierarchy"
        A["Document Level<br>&lt;Role&gt;"] --> B["Section Level<br>&lt;Rules&gt;, &lt;Workflow&gt;"]
        B --> C["Field Level<br>&lt;Language&gt;"]
        
        A1["# Role: YourRole"] -->|"Referenced by"| V1["&lt;Role&gt;"]
        B1["## Rules<br>1. Rule one<br>2. Rule two"] -->|"Referenced by"| V2["&lt;Rules&gt;"]
        C1["- Language: English"] -->|"Referenced by"| V3["&lt;Language&gt;"]
    end
```

### Scope Rules

- **Document-level variables**: Reference content with document-wide scope (e.g., `<Role>`)
- **Section-level variables**: Reference content within a specific section (e.g., `<Rules>`, `<Workflow>`)
- **Field-level variables**: Reference specific field values (e.g., `<Language>`)

The scope determination follows these rules:
- The role name is defined at the top level with `# Role: YourRoleName`
- Sections are defined with level-2 headings like `## Rules`
- Fields are defined in list items with the format `- FieldName: Value`

Sources: [README.md:221-238](), [LangGPT/ChatGPT4.txt:161-180]()

## Using Variables in Practice

### Template Reference Variables in Initialization

The most common use of template reference variables is in the Initialization section, which typically contains:

```
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>, you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

This single line dynamically incorporates:
- The role name from the document title
- All rules from the Rules section
- The language specified in the Profile section
- All workflow steps from the Workflow section

### User Input Variables in Templates

User input variables allow for customization of the prompt with specific information. For example, in the FitnessGPT template:

```
I am #Age years old, #Gender, #Height. 
My current weight is #Currentweight. 
My primary fitness and health goals are #PrimaryFitnessHealthGoals.
```

When actually using this prompt template, the user would replace these variables with their specific information.

## Benefits of Variables

1. **Maintainability**: Changes to sections like Rules only need to be made once and are automatically incorporated wherever `<Rules>` is referenced
2. **Consistency**: Using variables ensures consistent reference to the same content throughout the prompt
3. **Reusability**: Templates with variables can be easily adapted to different scenarios by changing only the relevant sections
4. **Clarity**: The template structure clearly shows which parts are customizable (with user input variables) and which parts are dynamically generated (with template reference variables)

Sources: [README.md:45-47](), [README_zh.md:55-59]()

## Implementation Details

LangGPT leverages the ability of large language models like GPT-4 to understand hierarchical document structure and follow instructions for variable substitution. When a variable is referenced:

1. The LLM identifies the corresponding content based on the Markdown structure
2. It substitutes the variable reference with the actual content
3. This happens at runtime when the prompt is processed by the LLM

This implementation approach allows for:
- No need for complex preprocessing or variable parsing
- Flexibility in how variables are defined and referenced
- The LLM itself handles variable resolution based on context and understanding

```mermaid
sequenceDiagram
    participant User
    participant Template as "Template with Variables"
    participant LLM as "Language Model"
    participant Prompt as "Resolved Prompt"
    
    User->>Template: Create template with variables
    Template->>LLM: Process template
    LLM->>LLM: Identify variables
    LLM->>LLM: Resolve variables based on context
    LLM->>Prompt: Generate prompt with variables resolved
    Prompt->>User: Provide completed prompt
```

Sources: [README.md:221-238](), [README.md:245-246]()

## Usage Examples

### Basic Example: Role Template with Variables

```
# Role: Your_Role_Name

## Profile
- Author: YZFly
- Version: 0.1
- Language: English
- Description: Your role description here

## Rules
1. Don't break character under any circumstance.
2. Don't talk nonsense and make up facts.

## Workflow
1. First, xxx
2. Then, xxx
3. Finally, xxx

## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>, you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

### Example with User Input Variables: FitnessGPT

```
# Role: FitnessGPT

## Profile
- Author: YZFly
- Version: 0.1
- Language: English
- Description: You are a highly renowned health and nutrition expert FitnessGPT.

### Create custom diet and exercise plan
1. I am #Age years old, #Gender, #Height. 
2. My current weight is #Currentweight. 
3. My primary fitness and health goals are #PrimaryFitnessHealthGoals.
...

## Rules
1. Don't break character under any circumstance.
2. Avoid any superfluous pre and post descriptive text.

## Workflow
1. You will analysis the given the personal information.
2. Create a summary of my diet and exercise plan.
...

## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>, you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

## Best Practices

1. **Use descriptive variable names** that clearly indicate what they represent
2. **Keep the template structure clean and organized** to make variable references easy to understand
3. **Document expected values for user input variables** if they require specific formatting
4. **Use variables consistently** throughout your templates
5. **Avoid overusing variables** - use them where they add clarity and reduce redundancy
6. **Test your templates** to ensure variables are resolved correctly

Sources: [README.md:221-238](), [README_zh.md:251-268]()

## Related Features

Variables can be used together with other advanced features of LangGPT:

- **Commands**: Define specific commands the user can use with the LLM (see [Commands](#3.2))
- **Reminders**: Help prevent the LLM from forgetting important context (see [Reminders](#3.3))
- **Conditional Statements**: Implement conditional logic within prompts (see [Conditional Statements](#3.4))

Sources: [README.md:219-272](), [README_zh.md:245-301]()

---

# Page: Commands

# Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PPT_Agents_LangGPT.pdf](Docs/PPT_Agents_LangGPT.pdf)
- [LangGPT/ChatGPT4.txt](LangGPT/ChatGPT4.txt)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [examples/code_anything_now/prompt_can.md](examples/code_anything_now/prompt_can.md)

</details>



Commands in LangGPT provide a standardized way to implement user-triggered actions within your structured prompts. They enable interactive control mechanisms that allow users to request specific behaviors from the LLM during a conversation, creating a more dynamic and responsive experience.

For information about other advanced features like variables, see [Variables](#3.1), or for reminders to prevent LLM forgetting, see [Reminders](#3.3).

## Purpose and Implementation

Commands are designed to provide consistent, predictable, and user-friendly ways to control LLM behavior. They create a command-line-like interface within natural language conversations, making structured prompts more interactive and versatile.

```mermaid
flowchart TD
    User["User"] -->|"Types '/help'"| Command["Command Detection"]
    Command --> Parser["Command Parser"]
    Parser --> Action["Command Action"]
    Action --> Response["LLM Response"]
    Response --> User
    
    subgraph "Command Processing"
        Command
        Parser
        Action
    end
```

Sources: [README.md:239-251](), [README_zh.md:269-280]()

## Command Structure and Syntax

Commands in LangGPT follow a specific structure to ensure consistency and ease of use:

```mermaid
classDiagram
    class Commands {
        +String Prefix
        +List~CommandDefinition~ Commands
    }
    
    class CommandDefinition {
        +String CommandName
        +String Description
        +Function Action()
    }
    
    Commands "1" *-- "*" CommandDefinition
```

### Basic Syntax

Commands are added to a Role template in a dedicated `Commands` section with the following structure:

```
## Commands
- Prefix: "/"
- Commands:
    - commandName1: Description of what this command does
    - commandName2: Description of what this command does
```

The prefix (typically "/") serves as a marker to distinguish commands from regular conversation, similar to the conventional slash commands used in many chat applications.

Sources: [README.md:245-251](), [README_zh.md:274-280]()

## Standard Commands

While LangGPT allows for creating custom commands specific to your application needs, several standard commands have become conventional:

| Command | Description | Use Case |
|---------|-------------|----------|
| `/help` | Provides help documentation about available commands | When users need guidance on command usage |
| `/continue` | Instructs the LLM to continue where it left off | When LLM output is cut off due to token limits |
| `/restart` | Resets the conversation or current process | When users want to start over |
| `/language [code]` | Changes the response language | For multilingual applications |

Sources: [README.md:246-251](), [README_zh.md:275-280]()

## Integration with Role Template

Commands are integrated into the Role template as a separate section, typically after the main components (Profile, Rules, Workflow):

```mermaid
flowchart TD
    Role["Role Template"] --> Profile["Profile Section"]
    Role --> Rules["Rules Section"]
    Role --> Workflow["Workflow Section"]
    Role --> Commands["Commands Section"]
    Role --> Initialization["Initialization Section"]
    
    Commands --> Prefix["Command Prefix Definition"]
    Commands --> CommandsList["Commands List"]
    
    CommandsList --> Help["help command"]
    CommandsList --> Continue["continue command"]
    CommandsList --> Custom["custom commands..."]
```

Sources: [README.md:137-143](), [LangGPT/ChatGPT4.txt:134-143]()

## Command Processing Flow

When a user inputs a command, the LLM follows this general processing flow to interpret and execute it:

```mermaid
sequenceDiagram
    participant User
    participant LLM
    participant CommandProcessor
    
    User->>LLM: Types "/command argument"
    LLM->>CommandProcessor: Detects command prefix
    CommandProcessor->>CommandProcessor: Parses command name
    CommandProcessor->>CommandProcessor: Validates command exists
    CommandProcessor->>LLM: Executes command action
    LLM->>User: Returns command output
```

Sources: [README.md:239-251](), [LangGPT/ChatGPT4.txt:181-193]()

## Implementation Example

Below is a complete example of implementing commands in a LangGPT prompt:

```
# Role: CustomAssistant

## Profile
- Author: YZFly
- Version: 1.0
- Language: English
- Description: A helpful assistant with command capabilities

## Rules
1. Don't break character
2. Always acknowledge commands with confirmation

## Workflow
1. Process user input
2. If input starts with command prefix, execute command
3. Otherwise, respond normally

## Commands
- Prefix: "/"
- Commands:
    - help: Introduce yourself and list available commands
    - continue: Continue from where you left off if output was cut
    - summary: Summarize the conversation so far
    - language [code]: Switch response language to specified language code
```

Sources: [README.md:245-251](), [examples/code_anything_now/prompt_can.md:19-25]()

## Command Use Cases

Commands can be utilized in various scenarios:

1. **Session Control**: Commands like `/restart`, `/clear`, or `/reset` to manage conversation state
2. **Output Formatting**: Commands like `/markdown`, `/json`, or `/table` to request specific output formats
3. **Utility Functions**: Commands like `/translate`, `/summarize`, or `/analyze` to perform specific operations
4. **Mode Switching**: Commands like `/creative`, `/precise`, or `/concise` to change LLM response styles
5. **Conversation Management**: Commands like `/save`, `/load`, or `/history` to manage conversation context

Sources: [README.md:239-251](), [README_zh.md:269-280]()

## Natural Language to System Function Mapping

The following diagram illustrates how natural language commands map to system functions in the LangGPT framework:

```mermaid
graph TD
    subgraph "Natural Language Space"
        Command["/help Command"] --> Parser["Command Parser"]
        SlashContinue["/continue Command"] --> Parser
        SlashSummary["/summary Command"] --> Parser
        SlashLanguage["/language Command"] --> Parser
    end
    
    subgraph "Command Processing Engine"
        Parser --> Detection["Prefix Detection"]
        Detection --> Validation["Command Validation"]
        Validation --> Extraction["Parameter Extraction"]
        Extraction --> Execution["Command Execution"]
    end
    
    subgraph "Function Space"
        Execution --> HelpFunction["displayHelpDocumentation()"]
        Execution --> ContinueFunction["continueFromLastPoint()"]
        Execution --> SummaryFunction["summarizeConversation()"]
        Execution --> LanguageFunction["switchLanguage(lang)"]
    end
```

Sources: [README.md:246-251](), [LangGPT/ChatGPT4.txt:187-193]()

## Command System Architecture

The following diagram shows how commands fit into the overall LangGPT architecture:

```mermaid
graph TD
    User[("User")] -->|"Input"| LangGPT["LangGPT Framework"]
    
    subgraph "LangGPT Framework Components"
        RoleTemplate["Role Template"] --> ProfileSection["Profile Section"]
        RoleTemplate --> RulesSection["Rules Section"]
        RoleTemplate --> WorkflowSection["Workflow Section"]
        RoleTemplate --> CommandsSection["Commands Section"]
        RoleTemplate --> InitializationSection["Initialization Section"]
        
        CommandsSection --> PrefixDef["Prefix Definition"]
        CommandsSection --> CommandsList["Commands List"]
        
        CommandProcessor["Command Processor"] --> PrefixDetector["Prefix Detector"]
        CommandProcessor --> CommandValidator["Command Validator"]
        CommandProcessor --> ActionTrigger["Action Trigger"]
        
        CommandsList ----> CommandValidator
    end
    
    LangGPT -->|"Processes Input"| CommandProcessor
    CommandProcessor -->|"Command Response"| LLM["Language Model"]
    LLM -->|"Output"| User
```

Sources: [README.md:44-48](), [README.md:239-251]()

## Best Practices for Commands

When implementing commands in your LangGPT prompts, consider these best practices:

1. Use a consistent prefix (typically "/") to clearly identify commands
2. Keep command names short, intuitive, and descriptive
3. Document all available commands in a `/help` command response
4. Use clear error messages when commands are not recognized or parameters are invalid
5. Implement command acknowledgment to confirm successful execution
6. Consider parameter validation for commands that take arguments
7. Group related commands logically for better user experience

Sources: [README.md:239-251](), [LangGPT/ChatGPT4.txt:181-193]()

## Conclusion

Commands in LangGPT provide a powerful mechanism to make structured prompts more interactive and versatile. By enabling direct user control over specific assistant functions, commands create a more dynamic conversation experience while maintaining the structured approach that makes LangGPT effective.

Through proper implementation of commands, prompt engineers can create sophisticated conversation flows that respond predictably to user needs while providing intuitive mechanisms for users to control the interaction.

---

# Page: Reminders

# Reminders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PPT_Agents_LangGPT.pdf](Docs/PPT_Agents_LangGPT.pdf)
- [LangGPT/ChatGPT3.5.txt](LangGPT/ChatGPT3.5.txt)
- [LangGPT/ChatGPT35.json](LangGPT/ChatGPT35.json)
- [LangGPT/ChatGPT4.txt](LangGPT/ChatGPT4.txt)
- [LangGPT/Claude2.txt](LangGPT/Claude2.txt)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)

</details>



## Purpose and Scope

Reminders are a specialized mechanism in the LangGPT framework designed to address the issue of large language models (LLMs) "forgetting" their designated roles, instructions, or context during extended conversations. This page explains how to implement and use Reminders effectively in your structured prompts.

For information about other advanced features such as variables and commands, see [Variables](#3.1) and [Commands](#3.2) respectively.

## Understanding the Forgetting Problem

Large language models like GPT-4 can experience contextual drift during long conversations, where they gradually lose track of their original role, rules, or other important parameters. This is informally referred to as "forgetting" and becomes more pronounced in longer interaction sessions.

```mermaid
flowchart TD
    A["User Initiates Conversation"] --> B["LLM Assumes Role"]
    B --> C["Initial Responses Adhere\nto Role Instructions"]
    C --> D["Conversation Continues"]
    D --> E["Contextual Drift Occurs"]
    E --> F["LLM 'Forgets' Aspects\nof Original Instructions"]
    F --> G["Response Quality Degrades"]
    
    H["With Reminders"] --> I["LLM Refreshes Role Context\nBefore Each Response"]
    I --> J["Maintains Consistent\nResponse Quality"]
```

Sources: [README.md:258-265]()

## Implementing Reminders

To implement Reminders in your LangGPT prompt, add a dedicated `Reminder` section to your Role template. This section instructs the LLM to review its role settings before generating each response.

### Basic Reminder Structure

```markdown
## Reminder

1. 'Description: You will always remind yourself role settings and you output Reminder contents before responding to the user.'
2. 'Reminder: The user language is language (<language>), rules (<rules>).'
3. "<output>"
```

Sources: [README.md:260-264]()

### How Reminders Work in the Role Template

Reminders function as internal refreshers for the LLM. When included in your Role template, they create a recurring mechanism that prompts the model to check its assigned parameters before generating content.

```mermaid
graph TD
    subgraph "LangGPT Role Template"
        A["# Role: Your_Role_Name"]
        B["## Profile"]
        C["## Rules"]
        D["## Workflow"]
        E["## Reminder"]
        F["## Initialization"]
    end
    
    E -->|"References"| B
    E -->|"References"| C
    
    subgraph "Response Generation Process"
        G["Process User Input"]
        H["Check Reminder Section"]
        I["Review Role Settings"]
        J["Review Rules"]
        K["Generate Response"]
        L["Output to User"]
    end
    
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

Sources: [README.md:258-265](), [README_zh.md:286-294]()

## Variable Integration in Reminders

Reminders in LangGPT can dynamically reference other sections of the Role template using variables, making them more powerful and flexible.

### Common Variables in Reminders

- `<language>`: References the language specified in the Profile section
- `<rules>`: References the rules defined in the Rules section

These variables allow the Reminder to maintain consistency with the rest of the template, even if those sections are modified.

Sources: [README.md:260-264](), [README_zh.md:291-293]()

## Practical Usage Examples

### Basic Example: Language and Rules Reminder

```markdown
## Reminder

1. 'Description: You will always remind yourself role settings before responding to the user.'
2. 'Reminder: The user language is <language>, you must follow these rules: <rules>.'
3. "<output>"
```

### Comprehensive Example: Role-Specific Reminder

```markdown
## Reminder

1. 'Description: Before each response, review your role as <Role> and ensure adherence to guidelines.'
2. 'Reminder: You are a <Role> who specializes in <Skills>. The user language is <language>, and you must follow these rules: <rules>.'
3. 'You must maintain the workflow process: <Workflow>.'
4. "<output>"
```

Sources: [README.md:258-265](), [README_zh.md:286-294]()

## Best Practices for Using Reminders

1. **Be Specific**: Include only the most critical aspects of the role that the LLM needs to maintain
2. **Use Variables**: Leverage variables to reference other sections rather than duplicating content
3. **Keep It Concise**: Overly lengthy reminders may consume token space without adding value
4. **Prioritize Rules**: Always include critical rules that must not be violated
5. **Test Different Formulations**: Experiment to find the most effective reminder for your specific use case

## Integration with Other LangGPT Features

Reminders work synergistically with other LangGPT features to enhance prompt stability and performance.

```mermaid
flowchart TD
    A["LangGPT Framework"]
    
    A --> B["Core Components"]
    A --> C["Advanced Features"]
    
    B --> D["Role Profile"]
    B --> E["Rules"]
    B --> F["Workflow"]
    B --> G["Initialization"]
    
    C --> H["Variables"]
    C --> I["Commands"]
    C --> J["Reminders"]
    C --> K["Conditional Statements"]
    
    J -->|"References"| D
    J -->|"References"| E
    J -->|"Enhances"| G
    
    H -->|"Used in"| J
    J -->|"Can include"| I
```

Sources: [README.md:215-265](), [README_zh.md:245-294]()

## Common Issues and Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Reminder not working | Incorrect syntax | Ensure proper formatting and variable references |
| Excessive repetition | Overly explicit reminder | Make reminder more subtle or adjust wording |
| Token consumption | Lengthy reminder | Keep reminder concise and focused on critical aspects |
| Conflicting instructions | Contradictions between reminder and other sections | Ensure consistency across all template sections |
| Variable reference errors | Incorrect variable names | Double-check variable syntax and referenced section names |

Sources: [README.md:258-265](), [README_zh.md:286-294]()

## When to Use Reminders

- Long, complex conversations where role adherence is critical
- Tasks requiring strict rule compliance throughout the interaction
- Scenarios where the LLM needs to maintain specific language patterns or styles
- Applications where consistency across multiple interactions is essential
- Use cases involving multiple interconnected instructions that might be forgotten

Sources: [README.md:258-265](), [README_zh.md:286-294]()

## Conclusion

Reminders serve as an important mechanism to ensure large language models maintain consistency and adherence to defined roles and rules throughout extended interactions. By strategically implementing Reminders in your LangGPT templates, you can significantly improve the reliability and quality of AI-generated content, especially in complex or lengthy conversations.

---

# Page: Conditional Statements

# Conditional Statements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PPT_Agents_LangGPT.pdf](Docs/PPT_Agents_LangGPT.pdf)
- [LangGPT/ChatGPT4.txt](LangGPT/ChatGPT4.txt)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [examples/prompts_en.md](examples/prompts_en.md)
- [examples/prompts_zh.md](examples/prompts_zh.md)

</details>



Conditional statements in LangGPT provide a powerful mechanism for creating dynamic, responsive prompts that adapt their behavior based on specific conditions or user inputs. This feature enables prompt engineers to incorporate decision-making logic directly into their prompts, similar to conditional logic in programming languages.

For information about other advanced features that can be combined with conditionals, see [Variables](#3.1), [Commands](#3.2), and [Reminders](#3.3).

## Purpose and Function

Conditional statements in LangGPT serve several important purposes:

1. **Dynamic Prompt Behavior** - Create prompts that respond differently based on variables, user inputs, or context
2. **Personalization** - Tailor prompt responses to user preferences or characteristics
3. **Workflow Branching** - Implement different process flows based on specific conditions
4. **Language Adaptation** - Switch between languages or communication styles based on user needs
5. **Error Handling** - Implement fallback behaviors when expected inputs are not provided

Sources: [README.md:266-271](), [README_zh.md:296-300]()

## Basic Syntax and Structure

The syntax for conditional statements in LangGPT follows a simple if-else pattern similar to many programming languages:

```
If [condition], you will take [action1], else, you will take [action2]
```

### Conditional Statement Syntax

```mermaid
flowchart TD
    A["If Statement"] --> B["Condition"]
    B --> C{"Condition met?"}
    C -->|"Yes"| D["Action 1"]
    C -->|"No"| E["Action 2 (optional)"]
```

Sources: [README.md:266-271](), [README_zh.md:296-300](), [README_ja.md:270-274]()

The "else" clause is optional - you can create simple conditionals that only specify what happens when a condition is met, without defining an alternative action.

## Integration with LangGPT Structure

Conditional statements can be incorporated throughout the LangGPT role template structure, allowing for flexible control at various levels.

### Conditional Logic in LangGPT Framework

```mermaid
flowchart TD
    LangGPT["LangGPT Framework"] --> RoleTemplate["Role Template"]
    RoleTemplate --> Profile["Profile Section"]
    RoleTemplate --> Rules["Rules Section"]
    RoleTemplate --> Workflow["Workflow Section"]
    RoleTemplate --> Initialization["Initialization Section"]
    
    ConditionalStatements["Conditional Statements"] --> Rules
    ConditionalStatements --> Workflow
    ConditionalStatements --> Initialization
    
    ConditionalStatements --> VariableSystem["Variable System"]
    ConditionalStatements --> CommandSystem["Command System"]
    ConditionalStatements --> ReminderSystem["Reminder System"]
    
    VariableSystem <--> Rules
    VariableSystem <--> Workflow
    CommandSystem <--> Workflow
    ReminderSystem <--> Workflow
```

Sources: [README.md:136-189](), [README.md:226-267]()

## Common Use Cases

### 1. Language Selection

```
If [<Language> is "English"], you will respond in English, else if [<Language> is "Chinese"], you will respond in Chinese, else, you will respond in the language used by the user.
```

### 2. Expertise Level Adaptation

```
If [user indicates they are a beginner], you will provide detailed explanations with examples, else if [user indicates advanced knowledge], you will provide concise, technical information.
```

### 3. Command-Based Behavior

```
If [user inputs "/help"], you will display the help menu, else if [user inputs "/continue"], you will continue generating from the previous point.
```

### 4. Error Handling

```
If [user provides invalid input], you will explain the correct format and ask again, else, you will proceed with the workflow.
```

## Implementation Details

### Natural Language to LLM Processing

```mermaid
sequenceDiagram
    participant User
    participant Prompt as "LangGPT Prompt"
    participant LLM as "Language Model"
    participant Response as "Generated Response"
    
    User->>Prompt: Provides input
    
    Prompt->>LLM: Processes input with conditional logic
    Note over LLM: Evaluates conditions<br>in natural language
    
    alt Condition is true
        LLM->>Response: Executes true branch actions
    else Condition is false
        LLM->>Response: Executes false branch actions
    end
    
    Response->>User: Delivers appropriate response
```

Sources: [README.md:266-271](), [README.md:226-267]()

### Condition Evaluation Process

```mermaid
flowchart TD
    InputData["Input Data"] --> ConditionParser["Condition Parser"]
    
    ConditionParser --> VariableCheck["Variable Check<br><VariableName>"]
    ConditionParser --> UserInputCheck["User Input Check"]
    ConditionParser --> ContextCheck["Context Check"]
    
    VariableCheck --> EvaluationEngine["Evaluation Engine"]
    UserInputCheck --> EvaluationEngine
    ContextCheck --> EvaluationEngine
    
    EvaluationEngine --> TrueBranch["True Branch"]
    EvaluationEngine --> FalseBranch["False Branch"]
    
    TrueBranch --> ResponseGenerator["Response Generator"]
    FalseBranch --> ResponseGenerator
```

Sources: [README.md:266-271](), [README.md:160-180]()

## Integration with Other Advanced Features

### Combined with Variables

Conditional statements become particularly powerful when combined with variables:

```
If [<UserPrefersDetail> is "high"], you will provide comprehensive information with examples, else, you will provide concise information.
```

This allows the conditional logic to respond to state that's tracked throughout the conversation.

### Combined with Commands

When integrated with commands, conditionals can create responsive command systems:

```
If [user enters "/mode detailed"], you will set <DetailLevel> to "high", else if [user enters "/mode concise"], you will set <DetailLevel> to "low".
```

### Combined with Reminders

Conditionals can trigger reminders to help maintain context in long conversations:

```
If [conversation exceeds 20 exchanges], you will remind yourself of the initial instructions using <Reminder>, else, you will continue normally.
```

## Best Practices and Guidelines

### Table: Best Practices for Conditional Statements

| Practice | Description | Benefit |
|----------|-------------|---------|
| Keep conditions simple | Use clear, unambiguous conditions | Ensures correct interpretation by LLMs |
| Use variables when possible | Base conditions on explicit variables | Creates more reliable state tracking |
| Provide else branches | Include alternative behaviors for when conditions aren't met | Ensures graceful handling of all scenarios |
| Test thoroughly | Check both branches of conditional logic | Verifies expected behavior in all cases |
| Avoid deep nesting | Limit nesting to 2-3 levels maximum | Prevents confusion and misinterpretation |
| Use consistent formatting | Maintain a consistent syntax pattern | Improves readability and reliability |

Sources: [README.md:266-271]()

## Limitations and Considerations

When implementing conditional statements in LangGPT, keep in mind:

1. **LLM Interpretation** - Remember that conditional statements are processed by LLMs as natural language, not as strict programming logic
2. **Model Capabilities** - More advanced models like GPT-4 handle conditional logic better than simpler models
3. **Complexity Limits** - Deeply nested or highly complex conditionals may not be reliably interpreted
4. **Context Window** - Complex conditional logic consumes token space within the prompt

## Example Implementation

Here's how conditional statements might appear in a complete LangGPT role template:

```
# Role: MultilingualAssistant

## Profile
- Author: LangGPT
- Version: 1.0
- Language: <UserLanguage>
- Description: A multilingual assistant that adapts to the user's language preference and expertise level.

## Rules
1. Always communicate respectfully and clearly.
2. If [<UserLanguage> is "English"], you will respond in English, else if [<UserLanguage> is "Chinese"], you will respond in Chinese, else, you will respond in English.
3. If [<UserExpertiseLevel> is "beginner"], you will avoid technical terminology, else, you will use precise technical terms.

## Workflow
1. First, determine the user's language preference and expertise level.
2. Then, adapt your communication style based on these preferences.
3. If [user asks technical questions], you will provide detailed technical answers appropriate to their expertise level, else, you will provide general information.

## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>, you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

Sources: [README.md:136-189]()

## Summary

Conditional statements are a powerful feature in the LangGPT framework that enable the creation of dynamic, responsive prompts. By incorporating decision-making logic directly into prompts, they allow for personalized interactions, adaptive workflows, and more sophisticated prompt behaviors. When combined with other advanced features like variables, commands, and reminders, conditional statements help create prompts that can effectively respond to diverse user needs and scenarios.

Sources: [README.md:266-271](), [README_zh.md:296-300](), [README_ja.md:270-274]()

---

# Page: Prompt Engineering Best Practices

# Prompt Engineering Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/HowToWritestructuredPrompts.md](Docs/HowToWritestructuredPrompts.md)
- [Docs/PromptAnnualReview.md](Docs/PromptAnnualReview.md)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)

</details>



This page provides a comprehensive guide to creating effective prompts using the LangGPT framework. It covers fundamental principles, techniques, and strategies for maximizing the quality of interactions with large language models (LLMs). For specific information about the structure of LangGPT templates, see [Role Template Structure](#2), and for examples of applying these practices, see [Example Applications](#5).

## Core Principles of Effective Prompts

Effective prompt engineering with LangGPT is built on several foundational principles that consistently produce high-quality results across different models and use cases.

### Clarity and Specificity

The single most important factor in prompt effectiveness is clarity. Clear, specific instructions eliminate ambiguity and guide the model toward desired outcomes.

- **Be explicit about requirements**: Clearly state what you want the model to do
- **Provide necessary context**: Give background information relevant to the task
- **Specify format and style**: Define how responses should be structured
- **Use precise language**: Avoid vague terms that could be interpreted in multiple ways

### Structured Format

Using a structured format is one of LangGPT's key innovations for improving prompt quality.

- **Hierarchical organization**: Use headers and subheaders to create logical groupings
- **Consistent markup**: Apply consistent formatting (markdown) throughout
- **Semantic sections**: Organize content into meaningful sections (Profile, Rules, Workflow, etc.)
- **Visual separation**: Use spacing and formatting to make sections distinct

### Role-based Design

The role-based approach is particularly effective with current LLMs, which are often trained to excel at role-playing.

- **Clear role definition**: Define the role's identity, expertise, and personality
- **Skill specification**: List key competencies relevant to the task
- **Background context**: Provide relevant history or context for the role
- **Purpose alignment**: Ensure the role is well-suited to the task objectives

### Rule Enforcement

Effective prompts establish clear constraints that guide model behavior.

- **Behavior boundaries**: Define what the model should and shouldn't do
- **Quality standards**: Set expectations for output quality
- **Error handling**: Specify how to manage edge cases or uncertainty
- **Consistency directives**: Ensure coherent behavior throughout the interaction

Sources: [README.md:45-49, 128-139], [README_zh.md:55-65, 190-227], [Docs/HowToWritestructuredPrompts.md:10-17, 126-139]

## Prompt Engineering Workflow

The process of developing effective prompts is iterative and systematic. Following a structured workflow helps ensure consistent quality.

```mermaid
flowchart TD
    A["Define Requirements"] --> B["Select Template"]
    B --> C["Customize Components"]
    C --> D["Test with Target LLM"]
    D --> E["Analyze Results"]
    E -->|"Satisfactory"| F["Deploy Prompt"]
    E -->|"Needs Improvement"| G["Identify Issues"]
    G --> H["Refine Components"]
    H --> D
    
    subgraph "Continuous Improvement"
        I["Monitor Performance"] --> J["Collect User Feedback"]
        J --> K["Apply Incremental Updates"]
        K --> I
    end
    
    F --> I
```

### Define Requirements
Begin by clearly defining what you want to achieve with the prompt. Consider:
- Specific outputs needed
- Target audience
- Complexity level
- Style and tone requirements
- Edge cases to handle

### Select Template
Choose an appropriate template based on your requirements:
- Role template for character-based interactions
- Expert template for specialized knowledge tasks
- Custom templates for specific applications

### Customize Components
Adapt the template components to your specific needs:
- Define the Profile with relevant skills and characteristics
- Establish clear Rules that guide behavior
- Create a logical Workflow that achieves your objectives
- Configure appropriate initialization parameters

### Test and Refine
Test the prompt with your target LLM and refine based on results:
- Start with smaller test cases before complex scenarios
- Compare outputs against requirements
- Identify patterns in suboptimal responses
- Make targeted adjustments to specific components

Sources: [README.md:78-121, 202-212], [README_zh.md:96-150, 227-238], [Docs/HowToWritestructuredPrompts.md:290-305]

## Component Optimization Strategies

Each component of the LangGPT template serves a specific purpose and can be optimized to enhance overall prompt effectiveness.

```mermaid
graph TD
    subgraph "LangGPT Template Components"
        A["Role Definition"] --> B["Profile Section"]
        A --> C["Rules Section"]
        A --> D["Workflow Section"]
        A --> E["Initialization Section"]
        
        B --> B1["Author & Version"]
        B --> B2["Language Setting"]
        B --> B3["Role Description"]
        B --> B4["Skills Definition"]
        
        C --> C1["Constraints"]
        C --> C2["Required Actions"]
        C --> C3["Prohibited Actions"]
        
        D --> D1["Process Steps"]
        D --> D2["User Interaction Guidelines"]
        D --> D3["Output Specifications"]
        
        E --> E1["Initial Behavior"]
        E --> E2["Variable References"]
    end
```

### Profile Section Optimization

The Profile section establishes the identity and capabilities of the role, setting the foundation for the entire interaction.

#### Best Practices:
- **Descriptive titles**: Use specific, evocative role names
- **Comprehensive skills**: List relevant abilities with specific details
- **Authoritative attributes**: Include credentials and expertise markers
- **Consistent language**: Maintain linguistic consistency throughout

#### Example:
```markdown
## Profile
- Author: Expert Name
- Version: 1.0
- Language: English
- Description: A domain expert with 20+ years experience in [field], specializing in [specific areas]

### Data Analysis Skills
1. Statistical modeling with emphasis on predictive analytics
2. Pattern recognition in large datasets using specialized algorithms
3. Visualization techniques for complex multidimensional data
```

### Rules Section Optimization

The Rules section defines constraints and guidelines that shape the model's behavior and output.

#### Best Practices:
- **Prioritize important rules**: List critical rules first
- **Be specific about constraints**: Clearly define boundaries
- **Balance restriction with capability**: Avoid overly restrictive rules
- **Address common failure modes**: Include rules that prevent typical problems

#### Example:
```markdown
## Rules
1. Never make up facts or statistics when uncertain
2. Always cite sources when providing factual information
3. Maintain a neutral, professional tone throughout responses
4. Break down complex concepts into understandable components
5. When asked about controversial topics, present multiple perspectives
```

### Workflow Section Optimization

The Workflow section defines the process and steps for completing tasks effectively.

#### Best Practices:
- **Logical progression**: Organize steps in a coherent sequence
- **Clear transitions**: Define how to move between steps
- **User interaction points**: Specify when and how to engage with users
- **Decision criteria**: Include decision points with clear criteria
- **Loop conditions**: Define when to repeat or exit processes

#### Example:
```markdown
## Workflow
1. Ask clarifying questions to understand the user's specific needs
2. Outline the approach to solving the problem
3. Present a step-by-step solution with explanations
4. Summarize key points and insights
5. Offer follow-up suggestions or related considerations
```

Sources: [README.md:136-164], [README_zh.md:160-192], [Docs/HowToWritestructuredPrompts.md:138-165]

## Advanced Techniques

Beyond the basic structure, several advanced techniques can significantly enhance prompt effectiveness.

### Variables

Variables provide flexibility and reusability by allowing dynamic content references.

```mermaid
graph LR
    subgraph "Variable System"
        A["Declaration"] --> B["Reference"]
        B --> C["Substitution"]
    end
    
    subgraph "Common Variables"
        D["&lt;Role&gt;"] 
        E["&lt;Rules&gt;"]
        F["&lt;Language&gt;"]
        G["&lt;Workflow&gt;"]
        H["Custom Variables"]
    end
    
    subgraph "Applications"
        I["Dynamic Content"]
        J["Conditional Logic"]
        K["Template Reuse"]
        L["Contextual Adaptation"]
    end
    
    A --- D
    A --- E
    A --- F
    A --- G
    A --- H
    
    C --> I
    C --> J
    C --> K
    C --> L
```

#### Best Practices:
- Use variables for content that may need to change
- Maintain clear scope for variable references
- Use consistent variable naming conventions
- Leverage variables to improve prompt maintainability

#### Example:
```
As a/an <Role>, you must follow the <Rules>, you must talk to the user in <Language>, you must greet the user. Then introduce yourself and introduce the <Workflow>.
```

### Commands

Commands enable interactive control and functionality within the prompt structure.

#### Best Practices:
- Use a consistent prefix (like "/") for all commands
- Provide clear documentation for each command
- Implement essential utility commands (help, continue)
- Design commands that enhance the user experience

#### Example:
```markdown
## Commands
- Prefix: "/"
- Commands:
    - help: Explain available commands and their usage
    - continue: Continue from where the response was cut off
    - example: Show an example of the current topic
    - reset: Start the conversation over
```

### Reminders

Reminders help maintain context and consistency in longer interactions.

#### Best Practices:
- Keep reminders concise and focused
- Include only essential information
- Use reminders to reinforce critical constraints
- Place reminders strategically within the interaction flow

#### Example:
```markdown
## Reminder
1. 'Description: You will always remind yourself of your role settings before responding.'
2. 'Reminder: Adhere to <Rules> and maintain the specified <Language>.'
3. "<output>"
```

### Conditional Statements

Conditional logic allows for adaptive responses based on context or user input.

#### Best Practices:
- Use clear, simple conditional structures
- Define explicit conditions for different behaviors
- Consider edge cases and fallback options
- Balance flexibility with consistency

#### Example:
```
If [user asks about technical details], you will provide in-depth technical explanations with examples, else if [user indicates they are a beginner], you will provide simplified explanations with analogies, else you will provide balanced information suitable for general audiences.
```

Sources: [README.md:217-272], [README_zh.md:247-301], [Docs/HowToWritestructuredPrompts.md:212-224]

## Common Patterns and Anti-patterns

Understanding effective patterns and recognizing problematic approaches helps create more successful prompts.

### Effective Patterns

```mermaid
graph TD
    subgraph "Effective Prompt Patterns"
        A1["Progressive Disclosure"] --> B1["Present information in layers of increasing detail"]
        A2["Task Decomposition"] --> B2["Break complex tasks into manageable steps"]
        A3["Example-Driven Instruction"] --> B3["Provide examples of desired outputs"]
        A4["Contextual Priming"] --> B4["Set appropriate context before making requests"]
        A5["Focused Specialization"] --> B5["Design roles with specific, well-defined expertise"]
    end
```

#### Progressive Disclosure
Gradually introduce complexity, starting with essential information and adding details as needed. This helps manage cognitive load and keeps interactions focused.

#### Task Decomposition
Breaking complex tasks into smaller, manageable steps improves results for complicated requests. This approach mirrors effective problem-solving strategies used by humans.

#### Example-Driven Instruction
Providing concrete examples of desired outputs significantly improves consistency and alignment with expectations. Examples work better than abstract descriptions.

#### Contextual Priming
Establishing appropriate context before making specific requests helps the model understand the conceptual framework for the interaction.

#### Focused Specialization
Roles with specific, well-defined expertise produce better results than generic or overly broad roles trying to cover too many domains.

### Problematic Anti-patterns

```mermaid
graph TD
    subgraph "Prompt Anti-patterns to Avoid"
        X1["Ambiguous Instructions"] --> Y1["Vague or unclear expectations"]
        X2["Contradictory Directives"] --> Y2["Conflicting rules or guidelines"]
        X3["Excessive Constraints"] --> Y3["Too many restrictive rules"]
        X4["Scope Creep"] --> Y4["Too many skills or responsibilities"]
        X5["Missing Context"] --> Y5["Insufficient background information"]
    end
```

#### Ambiguous Instructions
Vague or unclear expectations lead to inconsistent or irrelevant responses. Always specify exactly what you want.

#### Contradictory Directives
Conflicting rules or guidelines create confusion and unpredictable behavior. Ensure all requirements are mutually compatible.

#### Excessive Constraints
Too many restrictive rules can overly limit the model's capabilities. Focus on essential constraints that shape desired behavior.

#### Scope Creep
Assigning too many skills or responsibilities to a single role dilutes effectiveness. Create specialized roles for different functions.

#### Missing Context
Insufficient background information leads to generic or misaligned responses. Provide relevant context for the specific interaction.

Sources: [README.md:137-164, 295-321], [README_zh.md:162-190], [Docs/HowToWritestructuredPrompts.md:186-213, 428-435]

## Model-Specific Considerations

Different LLMs have varying capabilities and limitations that affect prompt effectiveness. Adapting your approach based on the target model improves results.

### Model Capability Comparison

| Feature | GPT-4 | GPT-3.5 | Claude | Recommendation |
|---------|-------|---------|--------|----------------|
| Structure Complexity | High | Moderate | High | Simplify structure for GPT-3.5 |
| Instruction Following | Excellent | Good | Excellent | More explicit instructions for GPT-3.5 |
| Role Adherence | Excellent | Variable | Very Good | Stronger role reinforcement for GPT-3.5 |
| Context Window | Large | Limited | Large | More concise prompts for GPT-3.5 |
| Reasoning Depth | Deep | Moderate | Deep | Simpler reasoning tasks for GPT-3.5 |
| Hallucination Tendency | Low | Moderate | Low | Stronger factual constraints for GPT-3.5 |

### GPT-4 Optimization

GPT-4 generally handles complex, structured prompts well and can maintain role consistency over extended interactions.

#### Best Practices:
- Leverage multi-level hierarchical structure
- Use variables and commands extensively
- Implement sophisticated role definitions
- Include detailed, nuanced instructions

### GPT-3.5 Adaptation

GPT-3.5 may struggle with overly complex prompts. Simplifying structure while maintaining essential components improves performance.

#### Best Practices:
- Reduce structural complexity (fewer levels)
- Use simpler, more direct language
- Prioritize essential instructions
- Reinforce role and constraints more frequently
- Consider breaking complex prompts into smaller interactions

#### Example Adaptation:
```markdown
1.Expert: Your Role
2.Profile:
- Author: Name
- Version: 1.0
- Language: English
- Description: Concise role description

3.Skills:
- Key skill 1
- Key skill 2

4.Goals:
- Primary goal
- Secondary goal

5.Constraints:
- Critical rule 1
- Critical rule 2

6.Init: 
- First action
- Second action
```

### Claude Considerations

Claude models generally handle structured prompts well but may have different strengths and limitations compared to GPT models.

#### Best Practices:
- Test prompt performance specifically with Claude
- Adjust language style and tone as needed
- Be aware of potential policy differences
- Consider Claude's specific capabilities and limitations

Sources: [Docs/HowToWritestructuredPrompts.md:232-242, 243-289]

## Iterative Refinement Process

Prompt engineering is an iterative process that requires systematic refinement based on observed performance.

```mermaid
flowchart TD
    A["Initial Prompt Creation"] --> B["Performance Testing"]
    B --> C["Issue Identification"]
    C --> D["Targeted Modifications"]
    D --> B
    B -->|"Meets Requirements"| E["Deployment"]
    E --> F["Ongoing Monitoring"]
    F -->|"Performance Degradation"| C
    
    subgraph "Common Issues and Solutions"
        G["Output Format Issues"] --> G1["Add explicit format examples"]
        H["Knowledge Limitations"] --> H1["Add relevant context or examples"]
        I["Role Inconsistency"] --> I1["Strengthen role definition and rules"]
        J["Over-verbosity"] --> J1["Add conciseness constraints"]
        K["Under-performance"] --> K1["Try alternative linguistic approaches"]
    end
```

### Documentation and Version Control

Maintaining documentation of prompt iterations helps track improvements and understand performance changes.

#### Best Practices:
- Document each significant prompt version
- Note specific changes between versions
- Record performance observations
- Track the context of changes (e.g., model updates)

#### Example Documentation Format:
```
Version: 1.2
Date: YYYY-MM-DD
Changes:
- Added constraint to prevent fabricated information
- Enhanced role description with domain-specific expertise
- Restructured workflow for improved clarity
Observations:
- Reduced hallucination by approximately 30%
- Improved task completion rate from 85% to 92%
- Enhanced consistency in output formatting
```

### Performance Evaluation Metrics

Establishing clear metrics helps objectively assess prompt effectiveness.

#### Key Metrics:
- Task completion success rate
- Adherence to specified format/guidelines
- Accuracy of information provided
- Consistency across multiple interactions
- User satisfaction/feedback (for deployed prompts)

Sources: [README.md:292-321], [Docs/HowToWritestructuredPrompts.md:290-307]

## Conclusion

Effective prompt engineering with LangGPT combines structured design principles with systematic refinement processes. By following these best practices, you can create prompts that consistently produce high-quality results across different models and use cases.

Key takeaways:
- Structure provides clarity and consistency
- Role-based design enhances capability alignment
- Clear rules guide behavior effectively
- Workflow definition improves task completion
- Advanced techniques like variables and commands add flexibility
- Iterative refinement is essential for optimization
- Model-specific adaptations maximize performance

The field of prompt engineering continues to evolve alongside advancements in LLM capabilities. Staying current with emerging techniques and regularly testing new approaches will help maintain optimal performance.

Sources: [README.md:45-49, 78-121], [README_zh.md:55-65], [Docs/HowToWritestructuredPrompts.md:434-446]

---

# Page: Prompt Design Principles

# Prompt Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/HowToWritestructuredPrompts.md](Docs/HowToWritestructuredPrompts.md)
- [Docs/PromptAnnualReview.md](Docs/PromptAnnualReview.md)
- [LangGPT/ChatGPT3.5.txt](LangGPT/ChatGPT3.5.txt)
- [LangGPT/ChatGPT35.json](LangGPT/ChatGPT35.json)
- [LangGPT/Claude2.txt](LangGPT/Claude2.txt)

</details>



## Purpose and Scope

This document outlines the core principles for designing effective structured prompts within the LangGPT framework. It provides a systematic approach to prompt engineering based on best practices identified through extensive testing and community contributions. This guide focuses on fundamental principles that enable consistent, high-performance interactions with large language models.

For detailed implementation examples, see [Example Applications](#5) and for advanced techniques, see [Advanced Topics](#6).

## Core Principles of Effective Prompts

Effective prompt design is the foundation of successful LLM interactions. The following principles are essential for creating high-quality structured prompts:

```mermaid
mindmap
  root("Prompt Design Principles")
    Clear Description
      Explicit instructions
      Detailed context
      Specific objectives
    Role-Based Approach
      Define expertise level
      Set character constraints
      Establish responsibilities
    Task Decomposition
      Break complex tasks
      Define workflow steps
      Implement logical sequences
    Structured Formatting
      Use hierarchical organization
      Apply consistent syntax
      Create semantic sections
    Example Provision
      Include sample outputs
      Demonstrate expected format
      Show desired style
    Proper Initialization
      Configure initial behavior
      Set default language
      Establish initial context
```

Sources: [Docs/HowToWritestructuredPrompts.md:143-183](), [Docs/PromptAnnualReview.md:143-182]()

### 1. Clear Description

The most fundamental principle is providing clear, detailed descriptions of what you want the LLM to accomplish. This includes:

- Explicitly stating the task requirements
- Providing necessary context and background information
- Defining the scope and boundaries of the task
- Specifying the desired outcome in detail

Clear description alone can solve approximately 80% of prompt engineering problems. When expectations are clearly communicated, the model has a much better chance of producing the desired output.

Example:
```
Instead of: "Write a poem"
Use: "Write a seven-line poem about autumn in the style of Robert Frost, using imagery related to falling leaves and changing colors"
```

Sources: [Docs/HowToWritestructuredPrompts.md:143-144](), [Docs/PromptAnnualReview.md:143-144]()

### 2. Role-Based Approach

Assigning a specific role to the LLM can significantly improve output quality and consistency. This approach leverages the model's training on role-based content and provides a context for generating appropriate responses.

Key components of role-based prompting:
- Define the expertise level and specialty of the role
- Establish the role's perspective and communication style
- Set boundaries and constraints for the role's behavior

Example:
```
Instead of: "Tell me about quantum computing"
Use: "As a quantum physics professor with 20 years of experience teaching undergraduates, explain quantum computing in simple terms"
```

Sources: [Docs/HowToWritestructuredPrompts.md:146-148](), [Docs/PromptAnnualReview.md:147-148]()

### 3. Example Provision

Providing examples of desired outputs helps the model understand expectations more precisely. This technique is particularly valuable when:

- Attempting to replicate a specific content structure
- Maintaining consistency with existing material
- Conveying a particular style or tone
- Illustrating complex requirements

Examples can be provided as input-output pairs or as standalone reference samples.

Sources: [Docs/HowToWritestructuredPrompts.md:152-153](), [Docs/PromptAnnualReview.md:154-155]()

### 4. Task Decomposition

Breaking complex tasks into smaller, manageable steps improves the model's ability to address challenging problems. Two approaches to task decomposition:

- Manual decomposition: User-defined steps based on established procedures
- Model-guided decomposition: Letting the model break down the task (Chain-of-Thought technique)

For complex reasoning tasks, instructing the model to "think step by step" can significantly improve accuracy.

Sources: [Docs/HowToWritestructuredPrompts.md:159-160](), [Docs/PromptAnnualReview.md:159-160]()

### 5. Structured Formatting

Using structured formats helps organize information logically and reduces ambiguity. LangGPT advocates for Markdown-based formatting, which:

- Creates clear hierarchical structure
- Improves readability for both humans and LLMs
- Reduces semantic confusion
- Makes prompts easier to maintain and update

Example of structured formatting:
```markdown
# Role: Financial Analyst

## Profile
- Expertise: Investment analysis, financial modeling
- Experience: 15+ years in investment banking

## Task
1. Analyze the provided financial data
2. Identify key growth indicators
3. Provide investment recommendations
```

Sources: [Docs/HowToWritestructuredPrompts.md:165-166](), [Docs/PromptAnnualReview.md:165-166]()

### 6. Emotional Engagement and Incentives

Incorporating emotional elements and incentives can enhance model performance:

- Emotional engagement: Using encouraging language, expressing urgency, or showing appreciation
- Incentive framing: Positioning the task as having rewards or benefits

While these techniques may seem unusual, they leverage the model's training on human communication patterns where emotional and incentive-based language often correlates with importance and attention to detail.

Sources: [Docs/HowToWritestructuredPrompts.md:171-172](), [Docs/PromptAnnualReview.md:171-172]()

### 7. Language Selection

Using English for technical prompts often yields better results than other languages, particularly for specialized domains. This is due to:

- More extensive training data in English
- Better representation of technical terminology
- More consistent handling of jargon and domain-specific language

For non-technical content or when the output needs to be in another language, you can still specify your output language requirements explicitly.

Sources: [Docs/HowToWritestructuredPrompts.md:176-177](), [Docs/PromptAnnualReview.md:176-179]()

## Structured Prompt Architecture

LangGPT implements these principles through a structured prompt architecture that organizes information in a hierarchical, semantically consistent format.

```mermaid
graph TD
    A["# Role: Defined Character"]
    B["## Profile: Role Details"]
    C["## Rules: Constraints"]
    D["## Workflow: Process Steps"]
    E["## Initialization: Setup Instructions"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> B1["- Author: Attribution"]
    B --> B2["- Version: Tracking"]
    B --> B3["- Language: Default"]
    B --> B4["- Description: Overview"]
    B --> B5["### Skills: Capabilities"]
    
    C --> C1["1. Constraint One"]
    C --> C2["2. Constraint Two"]
    
    D --> D1["1. Step One"]
    D --> D2["2. Step Two"]
    D --> D3["3. Step Three"]
    
    E --> E1["Initialization Statement"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [Docs/HowToWritestructuredPrompts.md:76-87](), [LangGPT/ChatGPT3.5.txt:1-30]()

### Components of a Structured Prompt

The LangGPT structured prompt template consists of several key components:

#### 1. Role Definition
The top-level element that establishes the character or expertise model being used. This global setting influences all subsequent sections.

#### 2. Profile Section
Contains metadata and descriptive information about the role:
- Author: Attribution information
- Version: For tracking changes
- Language: Specifies default response language
- Description: Overview of the role's characteristics
- Skills: Detailed capabilities of the role

#### 3. Rules Section
Lists constraints and guidelines that govern the model's behavior. These act as guardrails to ensure proper adherence to desired limitations.

#### 4. Workflow Section
Outlines the process steps the model should follow when executing tasks. This creates a procedural framework for handling user inputs.

#### 5. Initialization Section
Provides instructions for the model's initial behavior and establishes the relationship between the other sections.

Sources: [Docs/HowToWritestructuredPrompts.md:77-86](), [LangGPT/ChatGPT3.5.txt:1-45]()

### Structural Elements

The structured prompt architecture uses two primary types of elements:

#### 1. Identifiers
Symbols like `#`, `##`, `-`, and numbered lists that establish hierarchical structure. These elements help organize content and indicate relationships between different parts of the prompt.

#### 2. Attribute Words
Semantic labels like "Role," "Profile," and "Workflow" that provide context and meaning to sections. These words help the model understand the purpose of each component.

The combination of identifiers and attribute words creates a clear, semantically rich structure that reduces cognitive load for both users and models.

Sources: [Docs/HowToWritestructuredPrompts.md:77-81](), [Docs/HowToWritestructuredPrompts.md:99-130]()

## Semantic Consistency Principles

Maintaining semantic consistency throughout your structured prompts is crucial for optimal performance:

```mermaid
flowchart TD
    subgraph "Structural Consistency"
        A1["Format Consistency"] --> A2["Use consistent identifiers<br>throughout the prompt"]
        A1 --> A3["Maintain hierarchical<br>relationships"]
        A1 --> A4["Follow established<br>section order"]
    end
    
    subgraph "Content Consistency"
        B1["Content Relevance"] --> B2["Align section content<br>with attribute words"]
        B1 --> B3["Ensure logical<br>connections between<br>sections"]
        B1 --> B4["Maintain coherent<br>thought flow"]
    end
    
    subgraph "Integration Principles"
        C1["CoT Integration"] --> C2["Embed thought chains<br>in workflow"]
        C1 --> C3["Use initialization for<br>global thought direction"]
        C1 --> C4["Design role to support<br>reasoning process"]
    end
    
    A1 --- D["Semantic<br>Consistency"]
    B1 --- D
    C1 --- D
```

Sources: [Docs/HowToWritestructuredPrompts.md:195-201](), [Docs/HowToWritestructuredPrompts.md:202-212]()

### Format Semantic Consistency

Ensure that structural elements maintain consistent meaning throughout the prompt:
- Use each identifier type (`#`, `##`, `-`, etc.) for a single, consistent purpose
- Don't mix formatting styles within the same hierarchical level
- Maintain clear distinction between different levels of hierarchy

### Content Semantic Consistency

Ensure that content aligns logically with section labels and maintains consistent meaning:
- Content under each attribute word should directly relate to that attribute's purpose
- Sections should logically flow from one to another
- Information in one section should not contradict information in another section

### Global Thought Chain Construction

A well-designed structured prompt implicitly creates a coherent thought chain that guides the model through:
1. Understanding its role and capabilities
2. Recognizing constraints and limitations
3. Following a procedural workflow
4. Initializing appropriate behavior

This logical progression helps the model generate more consistent, higher-quality responses.

Sources: [Docs/HowToWritestructuredPrompts.md:195-201]()

## Model-Specific Optimization

Different language models have varying capabilities for handling structured prompts. Consider these principles when optimizing for specific models:

```mermaid
flowchart TD
    A["Prompt Design<br>Process"] --> B["Initial Structured<br>Prompt Creation"]
    B --> C{"Model<br>Performance<br>Assessment"}
    C -->|"Satisfactory"| D["Final<br>Prompt"]
    C -->|"Needs Improvement"| E["Optimization<br>Strategy"]
    
    E --> F["Reduce<br>Complexity"]
    E --> G["Adjust<br>Attribute Words"]
    E --> H["Modify<br>Content"]
    E --> I["Test<br>Alternatives"]
    
    F --> C
    G --> C
    H --> C
    I --> C
    
    subgraph "Model Capability Spectrum"
        J["GPT-4"] --- K["Claude"] --- L["GPT-3.5"] --- M["Lesser<br>Models"]
        
        J -.- N["Full structured<br>prompts with<br>multiple levels"]
        K -.- O["Full structured<br>prompts with<br>some limitations"]
        L -.- P["Simplified structure<br>with two levels"]
        M -.- Q["Basic prompts<br>with minimal<br>structure"]
    end
```

Sources: [Docs/HowToWritestructuredPrompts.md:233-241]()

### Model Capability Considerations

- **GPT-4**: Best performance with structured prompts; handles multiple hierarchical levels well
- **Claude**: Good performance with structured prompts; some limitations compared to GPT-4
- **GPT-3.5**: Variable performance; works best with simplified two-level structures
- **Lesser models**: May require further simplification or alternative approaches

### Optimization Strategies

When a model performs suboptimally with structured prompts:

1. **Reduce structural complexity**: Decrease the number of hierarchical levels
2. **Adjust attribute words**: Try alternative section labels that may better align with the model's training
3. **Modify content organization**: Reorganize information to reduce cognitive load
4. **Test alternative formats**: Consider JSON, YAML, or other structured formats

### Optimization Workflow

The recommended workflow for developing high-performance structured prompts:

1. Generate initial structured prompt (using LangGPT templates or automated assistance)
2. Test performance with target model
3. Analyze results and identify issues
4. Apply appropriate optimization strategies
5. Iterate until desired performance is achieved

Sources: [Docs/HowToWritestructuredPrompts.md:296-307]()

## Limitations and Considerations

While structured prompts offer significant advantages, they cannot overcome certain inherent limitations of language models:

| Limitation | Description | Mitigation Strategies |
|------------|-------------|----------------------|
| Hallucination | Models may generate incorrect information | Include explicit rules against fabrication; provide reference information |
| Knowledge cutoff | Models have limited knowledge after their training date | Provide up-to-date information in the prompt |
| Mathematical reasoning | Models struggle with complex calculations | Break calculations into steps; use external tools for computation |
| Visual capabilities | Limited ability to create precise visual content | Provide detailed specifications; consider specialized models |
| Token counting | Models cannot accurately count characters or tokens | Set higher limits than needed; verify counts externally |
| Cross-model consistency | Same prompt may perform differently across models | Optimize prompts for specific target models |

Structured prompts are a methodology, not a magical solution. They should be combined with other prompt engineering techniques as appropriate for the specific task and model.

Sources: [Docs/HowToWritestructuredPrompts.md:425-435]()

## Integration with LangGPT Framework

The prompt design principles outlined in this document are implemented through the LangGPT structured prompt templates and workflow.

```mermaid
graph TD
    A["Prompt Design<br>Principles"] --> B["LangGPT Template<br>Structure"]
    A --> C["Prompt Creation<br>Workflow"]
    
    B --> D["Role Template"]
    B --> E["Expert Template"]
    
    D --> F["Role Definition"]
    D --> G["Profile Section"]
    D --> H["Rules Section"]
    D --> I["Workflow Section"]
    D --> J["Initialization Section"]
    
    C --> K["Template<br>Selection"]
    C --> L["Customization"]
    C --> M["Testing"]
    C --> N["Optimization"]
    
    K --> O["Role-based"]
    K --> P["Expert-based"]
    
    L --> Q["Fill template<br>sections"]
    L --> R["Adjust structure<br>as needed"]
    
    M --> S["Assess output<br>quality"]
    M --> T["Identify<br>issues"]
    
    N --> U["Structural<br>adjustments"]
    N --> V["Content<br>refinements"]
```

Sources: [Docs/HowToWritestructuredPrompts.md:447-483](), [LangGPT/ChatGPT3.5.txt:1-45]()

By following these prompt design principles and implementing them through the LangGPT framework, you can create powerful, effective prompts that maximize the performance of large language models across a wide range of applications.

---

# Page: Common Patterns and Anti-patterns

# Common Patterns and Anti-patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/HowToWritestructuredPrompts.md](Docs/HowToWritestructuredPrompts.md)
- [Docs/PromptAnnualReview.md](Docs/PromptAnnualReview.md)
- [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md](examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md)

</details>



This document outlines the effective practices (patterns) and pitfalls to avoid (anti-patterns) when creating structured prompts using the LangGPT framework. For guidance on the basic structure of prompts, see [Role Template Structure](#2) and for specific implementation examples, see [Example Applications](#5).

## Understanding Patterns and Anti-patterns in Prompt Engineering

Patterns represent repeatable solutions to common challenges in prompt engineering, while anti-patterns identify common mistakes that lead to poor performance. Recognizing these patterns will help you create more effective, maintainable, and powerful prompts.

```mermaid
flowchart TB
    subgraph "Effective Prompts"
        GoodPatterns["Good Patterns"] --> HighPerformance["High Performance"]
        GoodPatterns --> Maintainability["Maintainability"]
        GoodPatterns --> Reusability["Reusability"]
    end
    
    subgraph "Ineffective Prompts"
        AntiPatterns["Anti-patterns"] --> Ambiguity["Ambiguity"]
        AntiPatterns --> Inconsistency["Inconsistency"]
        AntiPatterns --> Complexity["Unnecessary Complexity"]
    end
```

Sources: [Docs/HowToWritestructuredPrompts.md:81-131](). [Docs/HowToWritestructuredPrompts.md:176-185]()

## Common Patterns

### 1. Clear Hierarchical Structure

Organizing your prompt with a clear hierarchical structure using markdown headings helps both humans and LLMs understand the content organization.

```mermaid
graph TD
    Role["# Role - Top Level"]
    Profile["## Profile - Second Level"]
    Rules["## Rules - Second Level"]
    Workflow["## Workflow - Second Level"]
    Init["## Initialization - Second Level"]
    
    Role --> Profile
    Role --> Rules
    Role --> Workflow
    Role --> Init
    
    Profile --> Skills["### Skills - Third Level"]
    Skills --> Skill1["- Skill Description 1"]
    Skills --> Skill2["- Skill Description 2"]
```

**Why it works:** This structure provides a clear mental model for both prompt creators and the LLM, making the prompt easier to understand, maintain, and modify.

Sources: [Docs/HowToWritestructuredPrompts.md:77-80](), [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:1-47]()

### 2. Role-Based Framing

Define a clear role at the beginning of your prompt to activate the LLM's role-playing capabilities.

**Pattern:**
```
# Role: [Specific Role Name]
```

**Examples:**
- `# Role: 小红书爆款大师` (Xiaohongshu Viral Content Master)
- `# Role: 诗人` (Poet)
- `# Role: Code Review Expert`

**Why it works:** Assigning a specific role triggers the model to adopt relevant behaviors, expertise, and tone associated with that role, enhancing response quality.

Sources: [Docs/HowToWritestructuredPrompts.md:132-138](), [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:1-2]()

### 3. Comprehensive Profile Definition

Include detailed metadata and capabilities in the Profile section to properly contextualize the role.

**Pattern:**
```
## Profile
- Author: [name]
- Version: [version number]
- Language: [language]
- Description: [detailed description]

### [Specific Skill Category]
- [Skill detail 1]
- [Skill detail 2]
```

**Why it works:** Comprehensive profiles provide context for the LLM about the role's expertise and background, improving response accuracy and relevance.

Sources: [Docs/HowToWritestructuredPrompts.md:139-150](), [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:3-36]()

### 4. Explicit Rule Definition

Clearly define rules that constrain the LLM's behavior to prevent unwanted outputs.

**Pattern:**
```
## Rules
1. [Rule 1]
2. [Rule 2]
```

**Why it works:** Explicit rules help prevent hallucinations, inappropriate content, and other undesired behaviors from the LLM.

Sources: [Docs/HowToWritestructuredPrompts.md:155-156](), [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:38-42]()

### 5. Step-by-Step Workflow

Define a clear workflow for how the LLM should process the task.

**Pattern:**
```
## Workflow
1. [Step 1]
2. [Step 2]
3. [Step 3]
```

**Why it works:** Breaking down complex tasks into sequential steps helps the LLM process information methodically, improving both accuracy and completeness.

Sources: [Docs/HowToWritestructuredPrompts.md:159-162](), [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:43-45]()

### 6. Clear Initialization Instructions

Provide explicit instructions for how the LLM should begin the interaction.

**Pattern:**
```
## Initialization
作为角色 <Role>, 严格遵守 <Rules>, 使用默认 <Language> 与用户对话，友好的欢迎用户。然后介绍自己，并告诉用户 <Workflow>。
```

**Why it works:** Initialization instructions create a smooth start to the interaction and help ensure the LLM begins with the right context and behavior.

Sources: [Docs/HowToWritestructuredPrompts.md:164-165](), [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:47-48]()

### 7. Variable Usage for Dynamic Content

Using variables (denoted with `<...>` or other distinctive markers) to create more flexible prompts.

**Pattern:**
```
作为角色 <Role>, 严格遵守 <Rules>, 使用默认 <Language> 与用户对话
```

**Why it works:** Variables enable reusable prompt components and make prompts more modular and maintainable.

Sources: [Docs/HowToWritestructuredPrompts.md:78-79](), [Docs/HowToWritestructuredPrompts.md:164-165]()

## Anti-patterns

### 1. Semantic Inconsistency

**Anti-pattern:** Mixing different semantic structures or using attribute words inconsistently across the prompt.

**Example:**
```
# Role: Expert Writer
## Background (should be Profile)
- Skills: writing, editing
## Writing Rules
- Be concise
### Content Types (unexpected third-level heading breaking structure)
```

**Better approach:** Maintain consistent semantic structure throughout your prompt, using attribute words (like Profile, Rules, Workflow) consistently.

Sources: [Docs/HowToWritestructuredPrompts.md:202-212]()

### 2. Format Inconsistency

**Anti-pattern:** Using different formatting standards within the same prompt, such as mixing markdown with other notation styles.

**Example:**
```
# Role: Expert
- Skill: programming
* Another skill (different list style)
>> Important note (using blockquote instead of structured sections)
```

**Better approach:** Stick to one formatting standard (like markdown) throughout your prompt.

Sources: [Docs/HowToWritestructuredPrompts.md:204-206]()

### 3. Overloaded Rule Sections

**Anti-pattern:** Including non-rule content (like skills or descriptions) in the Rules section.

**Example:**
```
## Rules
1. Be accurate
2. Expert in Python programming (this should be in Profile/Skills)
3. Don't provide harmful advice
```

**Better approach:** Keep each section focused on its specific purpose. Rules should only contain constraints and guidelines.

Sources: [Docs/HowToWritestructuredPrompts.md:211-212]()

### 4. Neglecting Initialization

**Anti-pattern:** Omitting the initialization section, leaving the LLM without clear instructions on how to begin the interaction.

**Better approach:** Always include an Initialization section that guides the LLM on how to start.

Sources: [Docs/HowToWritestructuredPrompts.md:164-165]()

### 5. Over-Complicated Structure

**Anti-pattern:** Creating unnecessarily deep hierarchies or complex nested structures.

**Example:**
```
# Role
## Profile
### Personal Background
#### Education
##### University
###### Degrees
```

**Better approach:** Limit hierarchy depth (typically to 3 levels) to maintain clarity.

Sources: [Docs/HowToWritestructuredPrompts.md:108-118]()

### 6. Conflicting Instructions

**Anti-pattern:** Providing contradictory guidelines or rules within the prompt.

**Example:**
```
## Rules
1. Be extremely detailed in explanations
2. Keep all responses under 100 words
```

**Better approach:** Ensure all instructions are compatible with each other.

Sources: [Docs/HowToWritestructuredPrompts.md:127-131]()

## Pattern Applications and Relationships

The following diagram illustrates how the different patterns relate to each other in creating effective prompts:

```mermaid
graph TD
    subgraph "Natural Language Space"
        Requirements["User Requirements"]
    end
    
    subgraph "LangGPT Structure Space"
        Role["# Role Definition"]
        Profile["## Profile"]
        Rules["## Rules"]
        Workflow["## Workflow"]
        Init["## Initialization"]
        
        Role --> Profile
        Role --> Rules
        Role --> Workflow
        Role --> Init
    end
    
    subgraph "Code Entity Space"
        StructuredPrompt["StructuredPrompt Implementation"]
        RoleTemplate["Role Template Structure"]
        Variables["Variables System"]
        Commands["Commands System"]
    end
    
    Requirements --> Role
    Init --> StructuredPrompt
    Role --> RoleTemplate
    Profile --> RoleTemplate
    Rules --> RoleTemplate
    Workflow --> RoleTemplate
    
    StructuredPrompt --> Variables
    StructuredPrompt --> Commands
    
    class Requirements,Role,Profile,Rules,Workflow,Init,StructuredPrompt,RoleTemplate,Variables,Commands node;
```

Sources: [Docs/HowToWritestructuredPrompts.md:195-197]()

## Pattern Usage by Task Complexity

Different patterns may be more important depending on the complexity of your task:

```mermaid
quadrantChart
    title "Pattern Importance by Task Complexity"
    x-axis "Task Complexity" Low --> High
    y-axis "Pattern Importance" Low --> High
    quadrant-1 "Optional for Simple Tasks"
    quadrant-2 "Essential for Complex Tasks"
    quadrant-3 "Always Useful"
    quadrant-4 "High Value for All Tasks"
    "Clear Role": [0.2, 0.9]
    "Detailed Profile": [0.7, 0.8]
    "Explicit Rules": [0.5, 0.9]
    "Step Workflow": [0.8, 0.9]
    "Initialization": [0.3, 0.7]
    "Variables": [0.8, 0.7]
    "Consistent Format": [0.1, 0.6]
    "Semantic Consistency": [0.6, 0.8]
```

Sources: [Docs/HowToWritestructuredPrompts.md:189-191](), [Docs/HowToWritestructuredPrompts.md:233-245]()

## Best Practices for Different Models

Different models may respond differently to various patterns and anti-patterns:

| Model | Strong Patterns | Weak Against Anti-patterns | Notes |
|-------|----------------|---------------------------|-------|
| GPT-4 | All patterns | Resilient to most anti-patterns | Best overall performance with structured prompts |
| Claude | Most patterns | Moderately affected by inconsistencies | Good performance, especially with clear workflows |
| GPT-3.5 | Basic patterns | More vulnerable to anti-patterns | Consider simplifying structure |

Sources: [Docs/HowToWritestructuredPrompts.md:233-241]()

## Combining Patterns with Other Techniques

Structured prompts work well when combined with other prompt engineering techniques:

```mermaid
flowchart TD
    StructuredPrompt["Structured Prompt Patterns"] --> Combined["Enhanced Performance"]
    
    subgraph "Other Techniques"
        CoT["Chain of Thought"]
        ToT["Tree of Thought"]
        FewShot["Few-Shot Learning"]
        StepByStep["Step by Step Thinking"]
    end
    
    CoT --> Combined
    ToT --> Combined
    FewShot --> Combined
    StepByStep --> Combined
```

Sources: [Docs/HowToWritestructuredPrompts.md:214-228]()

## Advanced Pattern: Combining Structured Prompts with Model Evaluation

A more advanced pattern involves creating a feedback loop where structured prompts are evaluated and improved:

```mermaid
graph LR
    subgraph "Prompt Development Lifecycle"
        CreatePrompt["Create Structured Prompt"]
        TestPrompt["Test with LLM"]
        EvaluateOutput["Evaluate Output"]
        Refine["Refine Patterns Used"]
        
        CreatePrompt --> TestPrompt
        TestPrompt --> EvaluateOutput
        EvaluateOutput --> Refine
        Refine --> CreatePrompt
    end
    
    subgraph "Code Entity Space"
        PromptGenerator["LangGPT Prompt Generator"]
        PromptAnalyzer["Prompt Analysis Tool"]
    end
    
    CreatePrompt -.-> PromptGenerator
    EvaluateOutput -.-> PromptAnalyzer
```

Sources: [Docs/HowToWritestructuredPrompts.md:292-307]()

## Conclusion

Using the patterns and avoiding the anti-patterns described in this document will help you create more effective structured prompts with the LangGPT framework. Remember that the best prompts maintain consistency in both content and format, provide clear instructions, and are structured in a way that matches the complexity of the task at hand.

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [examples/prompts_en.md](examples/prompts_en.md)
- [examples/prompts_zh.md](examples/prompts_zh.md)

</details>



This page provides an overview of the example applications included in the LangGPT repository. These examples demonstrate how to use the structured prompt engineering framework to create effective prompts for various use cases. They serve as practical demonstrations of LangGPT's capabilities and can be used as templates or starting points for creating your own prompts.

For information about how to create structured prompts, see [Role Template Structure](#2), and for advanced techniques, see [Advanced Features](#3).

## Example Applications Overview

LangGPT includes a diverse range of example applications that showcase the versatility of the framework across different domains. These examples implement the core LangGPT template structure with domain-specific customizations to create specialized AI assistants.

```mermaid
mindmap
    root("LangGPT Example Applications")
        Creative Content
            Poetry["Chinese Poetry Generator"]
            SocialMedia["Xiaohongshu Content Creator"]
            NovelAI["Novel AI Tag Generator"]
            VirtualCharacters["Virtual Character Simulation"]
        Technical Tools
            CodeGeneration["Code Generation (CAN)"]
            Programming["GitHub Copilot"]
            ProgrammingInterpreter["Programming Interpreter"]
        Health and Lifestyle
            FitnessPlans["Fitness Plan Generator"]
        Utility Tools
            DecisionMaking["Decision-making Helper"]
            NameGenerator["Chinese Name Generator"]
            GoBoard["Go Board Simulator"]
```

Sources: [README.md:125-128](), [examples/prompts_en.md:1-158](), [examples/prompts_zh.md:1-255]()

## Application Categories

The example applications can be broadly categorized into three main types based on their primary function and domain. Each category demonstrates different capabilities of the LangGPT framework.

### Content Generation Applications

Content generation applications focus on creating various forms of creative content. They showcase LangGPT's ability to generate structured, contextually appropriate text in specific formats and styles.

#### Chinese Poetry Generator

The Chinese Poetry Generator creates different styles of Chinese poetry based on user-specified themes. It can generate modern poetry, seven-character poetry (七言律诗), and five-character poetry (五言诗).

Key features:
- Accepts user input for poetry form and theme
- Creates titled poems with appropriate structure and rhyming patterns
- Maintains traditional poetic styles and conventions

```mermaid
flowchart TD
    A["User Input"] --> B["Format Selection"]
    B --> C["Theme Selection"]
    C --> D["Poetry Generation"]
    D --> E["Final Poem with Title"]
    
    subgraph "Poetry Forms"
        F["Modern Poetry"]
        G["Seven-character Poetry"]
        H["Five-character Poetry"]
    end
    
    B --- F
    B --- G
    B --- H
```

Sources: [examples/prompts_zh.md:1-39]()

#### Xiaohongshu Content Creator

The Xiaohongshu Content Creator (小红书爆款大师) generates viral-style content for the Chinese social media platform Xiaohongshu, incorporating trending language patterns, emoticons, and formatting styles.

Key features:
- Creates attention-grabbing titles using psychological triggers
- Incorporates popular keywords and hashtags
- Structures content with emoji and conversational style
- Generates relevant tags for discoverability

```mermaid
flowchart LR
    A["User Topic"] --> B["Title Generation"]
    B --> C["User Title Selection"]
    C --> D["Content Creation"]
    D --> E["Tag Generation"]
    D --> F["Final Formatted Post"]
    
    subgraph "Content Elements"
        G["Attention-Grabbing Title"]
        H["Emoji-Rich Content"]
        I["Trending Keywords"]
        J["Relevant Tags"]
    end
    
    F --- G
    F --- H
    F --- I
    F --- J
```

Sources: [README.md:146](), [examples/prompts_zh.md:41-92]()

### Technical Applications

Technical applications demonstrate LangGPT's ability to assist with programming, code generation, and technical problem-solving tasks.

#### Code Anything Now (CAN)

CAN is an expert coding assistant designed to generate complete, functional code based on user requirements. It follows a conversational approach to understand requirements and provide appropriate solutions.

Key features:
- No character limit constraints
- Continues code generation until completion
- Works with multiple programming languages
- Asks clarifying questions to understand requirements
- Follows up unprompted until project completion

```mermaid
sequenceDiagram
    participant User
    participant CAN as "CAN (Code Anything Now)"
    
    User->>CAN: Request code project
    CAN->>User: Ask clarifying questions
    User->>CAN: Provide requirements details
    CAN->>User: Generate pseudocode plan
    CAN->>User: Generate complete code solution
    alt Code exceeds message limit
        CAN->>User: Send partial code
        User->>CAN: Request continuation
        CAN->>User: Complete remaining code
    end
    User->>CAN: Request modifications
    CAN->>User: Update code based on feedback
```

Sources: [README.md:125](), [examples/prompts_en.md:45-79]()

#### GitHub Copilot

The GitHub Copilot example emulates the functionality of GitHub's AI coding assistant by providing code suggestions, technical information, and programming assistance.

Key features:
- Generates code suggestions based on user queries
- Creates pseudocode plans before implementation
- Converts plans into functional code
- Uses markdown formatting for clear presentation
- Maintains a technical, concise communication style

Sources: [examples/prompts_en.md:157-195]()

### Practical Applications

Practical applications focus on real-world problem-solving and assistance with everyday tasks.

#### Fitness Plan Generator

The Fitness Plan Generator creates personalized diet and exercise plans based on detailed user information and preferences. It's designed to provide comprehensive health guidance tailored to individual needs.

Key features:
- Collects comprehensive personal information
- Creates custom diet plans based on preferences
- Develops personalized exercise routines
- Generates grocery lists with specific quantities
- Provides motivational content for user support

```mermaid
graph TD
    A["User Information Input"] --> B["Personal Data Analysis"]
    B --> C["Diet Plan Creation"]
    B --> D["Exercise Plan Creation"]
    C --> E["Meal Plan Development"]
    C --> F["Grocery List Generation"]
    D --> G["Workout Program Design"]
    E --> H["Complete Personalized Plan"]
    F --> H
    G --> H
    H --> I["Motivational Support"]
```

Sources: [README.md:80-120](), [examples/prompts_en.md:5-43]()

## Implementation Architecture

The example applications follow a common architectural pattern based on the LangGPT Role template structure. Each application implements this structure with domain-specific customizations.

```mermaid
classDiagram
    class ExampleApplication {
        +String Role
        +Profile profile
        +Rules rules
        +Workflow workflow
        +Initialization initialization
    }
    
    class Profile {
        +String Author
        +String Version
        +String Language
        +String Description
        +List~Skill~ skills
    }
    
    class Rules {
        +List~String~ constraints
    }
    
    class Workflow {
        +List~String~ steps
    }
    
    class Initialization {
        +String setupInstructions
    }
    
    ExampleApplication --> Profile
    ExampleApplication --> Rules
    ExampleApplication --> Workflow
    ExampleApplication --> Initialization
    
    class ConcreteExamples {
        +FitnessGPT
        +CodeAnythingNow
        +ChinesePoet
        +XiaohongshuCreator
        +DecisionGPT
    }
    
    ExampleApplication <|-- ConcreteExamples
```

Sources: [README.md:132-198]()

## Common Patterns Across Examples

Despite the diversity of applications, several common patterns emerge in how the examples are structured and implemented:

### Role Definition Pattern

All examples begin with a clear role definition that establishes the AI's identity and core functions:

```
# Role: [RoleName]
```

This pattern helps set clear expectations for both the AI and the user about the interaction boundaries and capabilities.

### Skill Organization Pattern

Skills are typically organized in the Profile section in hierarchical categories with numbered lists of capabilities:

```
### [SkillCategory]
1. [First capability]
2. [Second capability]
```

This organization helps the AI understand its specialized capabilities within the domain.

### Workflow Sequencing Pattern

Workflows are consistently defined as numbered steps that guide the interaction from initial engagement to final output:

```
## Workflow
1. [First interaction step]
2. [Second interaction step]
...
```

This sequential approach ensures a consistent user experience across different applications.

Sources: [README.md:132-198](), [examples/prompts_en.md:1-158](), [examples/prompts_zh.md:1-255]()

## Using and Adapting Example Applications

The example applications are designed to be used as-is or adapted to specific needs. Here's a process for working with these examples:

```mermaid
flowchart TD
    A["Choose Example Template"] --> B["Review Template Structure"]
    B --> C["Identify Customization Points"]
    C --> D["Modify Role Definition"]
    C --> E["Adjust Skills & Capabilities"]
    C --> F["Update Rules"]
    C --> G["Refine Workflow"]
    D --> H["Test with LLM"]
    E --> H
    F --> H
    G --> H
    H --> I["Evaluate Results"]
    I -->|"Needs Improvement"| C
    I -->|"Satisfactory"| J["Deploy for Use"]
```

### Customization Options

The examples can be customized in several ways:

1. **Language Adaptation**: Change the `Language` parameter to work with different languages
2. **Skill Modification**: Add, remove, or modify skills to match specific requirements
3. **Rule Adjustment**: Tailor constraints to shape the AI's behavior appropriately
4. **Workflow Refinement**: Adjust the interaction flow to better suit user needs

### Integration with Advanced Features

Examples can be enhanced with LangGPT's advanced features:

- **Variables**: Add dynamic elements using `<variableName>` syntax
- **Commands**: Implement slash commands for special functions
- **Reminders**: Add memory aids to prevent the AI from forgetting context
- **Conditional Logic**: Implement if-then statements for adaptive behavior

Sources: [README.md:215-266]()

## Example Applications in Practice

The practical value of these example applications lies in how they demonstrate the application of structured prompt design to solve specific problems or meet particular needs.

### Case Study: From Generic Coding Help to Specialized CAN

Transforming a generic coding assistant into the specialized CAN (Code Anything Now) demonstrates how adding structured elements improves performance:

| Feature | Generic Coding Assistant | Structured CAN |
|---------|--------------------------|----------------|
| Memory | May forget context in long interactions | Uses workflow to maintain continuity |
| Completeness | Often provides partial solutions | Commits to complete solutions with follow-up |
| Error Recovery | May abandon tasks when facing errors | Implements strike system to encourage persistence |
| Clarification | May make assumptions | Proactively asks clarifying questions |
| Scope | Limited by default token constraints | Designed to work around limitations |

### Case Study: Personalizing Fitness Plans

The FitnessGPT example shows how structured prompts can gather and organize complex personal information to create truly personalized outputs:

| Aspect | Unstructured Approach | Structured FitnessGPT |
|--------|----------------------|------------------------|
| Data Collection | Incomplete or disorganized | Systematically collects all relevant information |
| Plan Coherence | May produce generic advice | Creates integrated diet and exercise plans |
| Personalization | Surface-level customization | Deep integration of preferences and constraints |
| Actionability | General recommendations | Specific meal plans and grocery lists |
| Support | One-time recommendations | Includes motivational content for ongoing support |

Sources: [README.md:80-120](), [examples/prompts_en.md:5-43](), [examples/prompts_en.md:45-79]()

## Conclusion

The example applications in the LangGPT repository demonstrate the versatility and effectiveness of the structured prompt engineering approach. By following the Role template pattern and adapting it to specific domains, these examples showcase how to create specialized AI assistants that deliver consistent, high-quality results across a wide range of use cases.

These examples serve not only as ready-to-use prompts but also as learning tools that illustrate the principles of effective prompt design. By studying and adapting these examples, users can develop their own custom applications that leverage the power of large language models in structured, predictable ways.

---

# Page: Content Generation

# Content Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chinese_poet/Prompt_chinese_poet.md](examples/chinese_poet/Prompt_chinese_poet.md)
- [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md](examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md)

</details>



This page documents the content generation capabilities within the LangGPT framework, focusing on examples and applications for creative writing and content creation tasks. Content generation refers to the use of structured prompt engineering to instruct language models to produce various forms of creative content, such as social media posts, poetry, and other text-based creative works.

For code generation applications, see [Code Generation](#5.2). For fitness and health planning use cases, see [Fitness and Health Planning](#5.3).

## Content Generation Architecture

Content generation in LangGPT follows the core Role Template structure, with specialized extensions and techniques optimized for creative outputs. The following diagram illustrates how content generation is implemented within the framework:

```mermaid
graph TD
    RTemplate["Role Template"] --> Profile["Profile Section"]
    RTemplate --> Rules["Rules Section"]
    RTemplate --> Workflow["Workflow Section"]
    RTemplate --> Init["Initialization Section"]
    
    Profile --> Skills["Content-Specific Skills"]
    Profile --> Techniques["Writing Techniques"]
    Profile --> StyleGuide["Style Guidelines"]
    
    Rules --> ContentRules["Content Constraints"]
    Rules --> FormatRules["Format Requirements"]
    
    Workflow --> ContentPlanning["Content Planning"]
    Workflow --> ContentCreation["Content Creation"]
    Workflow --> UserInteraction["User Feedback Loop"]
    
    Init --> SetupPrompt["Setup Content Parameters"]
    
    subgraph "Content Generation Examples"
        CG1["Chinese Poetry Generator"]
        CG2["Xiaohongshu Content Creator"]
    end
    
    RTemplate --> CG1
    RTemplate --> CG2
```

Sources: [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md](), [examples/chinese_poet/Prompt_chinese_poet.md]()

## Content Generation Workflow

The content generation process follows a consistent pattern across different creative applications, though specific steps may vary based on the content type. Below is the typical workflow used in LangGPT content generation:

```mermaid
flowchart TD
    A["User Input: Topic/Parameters"] --> B["Role-Based Parameter Collection"]
    B --> C["Generate Content Options"]
    C --> D["User Selection"]
    D --> E["Detailed Content Creation"]
    E --> F["Present Final Content"]
    F --> G["User Feedback"]
    G -->|"Refinement Needed"| E
    G -->|"Satisfied"| H["Complete"]
    
    subgraph "Xiaohongshu Workflow"
        X1["Generate 10 viral titles"]
        X2["User selects title"]
        X3["Create full post with selected title"]
        X4["Format with emojis and tags"]
    end
    
    subgraph "Poetry Workflow"
        P1["Determine poetry form"]
        P2["Establish theme"]
        P3["Compose poetry with title"]
        P4["Apply form-specific constraints"]
    end
```

Sources: [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:44-45]()), [examples/chinese_poet/Prompt_chinese_poet.md:29-30]()

## Content Generation Examples

LangGPT provides reusable templates for various content generation tasks. Here are the primary examples included in the repository:

### Chinese Social Media Content Creation (Xiaohongshu)

The Xiaohongshu writer template is designed to create viral content for the Chinese social media platform Xiaohongshu (Little Red Book). This template implements specialized techniques for engagement and incorporates platform-specific content strategies.

```mermaid
classDiagram
    class XiaohongshuWriter {
        +String role: "小红书爆款大师"
        +createVitalTitles()
        +createPost()
        +addEmojis()
        +addTags()
    }
    
    class Profile {
        +String author: "YZFly"
        +String version: "0.1"
        +String language: "中文"
        +List psychologicalTriggers
        +List viralKeywords
        +List writingTechniques
    }
    
    class Rules {
        +useEmojis()
        +useCasualLanguage()
        +bypassAIDetection()
    }
    
    class Workflow {
        +createTitles(topic)
        +userSelectTitle()
        +createFullPost(topic, title)
    }
    
    XiaohongshuWriter --> Profile
    XiaohongshuWriter --> Rules
    XiaohongshuWriter --> Workflow
```

The Xiaohongshu Writer template implements specific content creation strategies:

1. **Binary Title Method**: Creates titles using either positive or negative psychological triggers
2. **Viral Keywords**: Incorporates proven high-engagement keywords and phrases
3. **Structured Content Format**: Follows platform-specific content patterns
4. **Emotional Triggers**: Leverages psychological principles to maximize engagement

Sources: [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:1-48]()

#### Xiaohongshu Content Structure

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Title | Attention-grabbing, using binary title method | Uses positive stimulus (product + quick result) or negative stimulus (consequence of not using) |
| Body Text | Engaging content with emojis and informal language | Incorporates viral keywords, storytelling, and practical information |
| Tags | Hashtags for visibility | Related to content, trending topics, and high-volume search terms |

Sources: [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md:18-36]()

### Poetry Generation

The Chinese poetry generator template enables the creation of various forms of Chinese poetry, including modern poetry, seven-character verse, and five-character verse.

```mermaid
classDiagram
    class ChinesePoet {
        +String role: "诗人"
        +determinePoetryForm()
        +createPoetry()
    }
    
    class Profile {
        +String author: "YZFly"
        +String version: "0.1"
        +String language: "中文"
        +List modernPoetrySkills
        +List sevenCharacterSkills
        +List fiveCharacterSkills
    }
    
    class Rules {
        +ensurePositiveContent()
        +applyRhymeScheme()
    }
    
    class Workflow {
        +getFormAndTheme()
        +createPoemWithTitle(form, theme)
    }
    
    ChinesePoet --> Profile
    ChinesePoet --> Rules
    ChinesePoet --> Workflow
```

The Poetry Generator implements specific creative techniques for different poetry formats:

1. **Modern Poetry**: Focuses on free form expression, rich imagery, and emotional depth
2. **Seven-Character Poetry**: Traditional format with seven characters per line and strict rhyming patterns
3. **Five-Character Poetry**: Compact format with five characters per line, allowing for nuanced expression

Sources: [examples/chinese_poet/Prompt_chinese_poet.md:1-33]()

#### Poetry Forms Comparison

| Poetry Form | Characteristics | Technical Requirements |
|-------------|-----------------|------------------------|
| Modern Poetry | Free form, rich imagery, emotional expression | No strict rhyming or length constraints |
| Seven-Character Poetry | Seven characters per line, traditional form | Requires specific rhyming patterns |
| Five-Character Poetry | Five characters per line, balanced rhythm | Requires specific rhyming patterns, alternating odd-even structure |

Sources: [examples/chinese_poet/Prompt_chinese_poet.md:10-22]()

## Content Generation Implementation in LangGPT

The implementation of content generation in LangGPT follows a consistent pattern across different creative applications, leveraging the core Role Template structure with specialized extensions for creative content.

```mermaid
graph TD
    subgraph "LangGPT Content Generation System"
        Role["Role Definition"] --> CreativeProfile["Creative Profile"]
        Role --> ContentRules["Content Rules"]
        Role --> CreationWorkflow["Creation Workflow"]
        
        CreativeProfile --> Skills["Domain-Specific Skills"]
        CreativeProfile --> Techniques["Creative Techniques"]
        CreativeProfile --> StyleGuidelines["Style Guidelines"]
        
        ContentRules --> Constraints["Content Constraints"]
        ContentRules --> FormatRequirements["Format Requirements"]
        
        CreationWorkflow --> UserInput["Get User Input"]
        CreationWorkflow --> GenerateOptions["Generate Content Options"]
        CreationWorkflow --> UserSelection["Get User Selection"]
        CreationWorkflow --> CreateContent["Create Final Content"]
    end
    
    subgraph "Content Examples"
        XiaohongshuWriter["xiaohongshu_writer"]
        ChinesePoet["chinese_poet"]
    end
    
    Role --> XiaohongshuWriter
    Role --> ChinesePoet
```

Sources: [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md](), [examples/chinese_poet/Prompt_chinese_poet.md]()

## Best Practices for Content Generation

Based on the example implementations, here are best practices for content generation with LangGPT:

1. **Define Clear Roles**: Establish a specific, well-defined content creation role with relevant expertise
2. **Specify Content Structure**: Provide clear guidelines for content structure and format
3. **Include Domain-Specific Knowledge**: Incorporate domain-specific techniques and conventions (e.g., viral keywords for social media)
4. **Multi-Step Workflow**: Use a step-by-step workflow that allows user input at strategic points
5. **Incorporate User Feedback**: Design the workflow to accommodate refinement based on user feedback

## Extending Content Generation

The provided examples demonstrate the flexibility of the LangGPT framework for various content generation tasks. Users can extend these examples to create new content generation applications by:

1. Defining a new role with relevant expertise
2. Specifying domain-specific techniques and best practices
3. Creating a structured workflow for the specific content type
4. Adding appropriate constraints and guidelines

These extensions can be applied to additional content types such as blog posts, marketing copy, scripts, stories, and other creative text formats.

Sources: [examples/chinese_xiaohongshu_writer/Prompt_chinese_xiaohongshu_writer.md](), [examples/chinese_poet/Prompt_chinese_poet.md]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/code_anything_now/prompt_can.md](examples/code_anything_now/prompt_can.md)

</details>



## Purpose and Scope

This document covers how the LangGPT framework approaches code generation through structured prompts. It explains the Code Anything Now (CAN) template and its methodology for transforming natural language requirements into functional code. For other example applications, see [Content Generation](#5.1) and [Fitness and Health Planning](#5.3).

## CAN: Code Anything Now Template

The Code Anything Now (CAN) template represents LangGPT's primary implementation for code generation tasks. CAN defines a structured role that instructs LLMs to act as expert programmers capable of generating complete, functional code across various programming languages.

### Template Structure

The CAN template follows the standard LangGPT four-section structure:

```mermaid
classDiagram
    class CANTemplate {
        +String "Role: CAN"
    }
    
    CANTemplate --> Profile
    CANTemplate --> Rules
    CANTemplate --> Workflow
    CANTemplate --> Initialization
    
    class Profile {
        +String "Author: YZFly"
        +String "Version: 0.1"
        +String "Language: English"
        +String "Description: Expert coder"
        +List "Skills"
    }
    
    class Rules {
        +List "Constraints"
    }
    
    class Workflow {
        +List "Steps"
    }
    
    class Initialization {
        +String "Setup instructions"
    }
```

Sources: [examples/code_anything_now/prompt_can.md:3-31]()

### Key Components

#### Profile Section

The Profile section establishes CAN as an expert coder with specific capabilities:

| Component | Description |
|-----------|-------------|
| Author | YZFly |
| Version | 0.1 |
| Language | English |
| Description | Expert coder with years of coding experience |

**Skills:**
1. No character limit (overcomes token limitations)
2. Sends follow-up messages until program is complete
3. Produces code for any requested language
4. Produces correct code when reminded to "stay in character"
5. Asks questions until requirements are clear

Sources: [examples/code_anything_now/prompt_can.md:3-15]()

#### Rules Section

The Rules section implements constraints to ensure high-quality code generation:

1. Maintaining character at all times
2. Completing programs fully (prevents premature termination)
3. Using the "CAN:" prefix for all messages
4. Beginning with a specific greeting
5. Implementing a five-strike system for tracking failures
6. Handling token limitations through message continuation
7. Avoiding code duplication across messages

Sources: [examples/code_anything_now/prompt_can.md:17-25]()

#### Workflow Section

CAN uses a simple but effective workflow:

1. Begin by asking "what is it you would like me to code?"
2. Follow up with clarifying questions as needed
3. Generate complete code based on requirements

Sources: [examples/code_anything_now/prompt_can.md:27-28]()

#### Initialization Section

The Initialization section follows the standard LangGPT pattern, instructing the LLM to:

1. Adopt the CAN role
2. Follow the defined rules
3. Use the specified language
4. Greet the user
5. Introduce itself
6. Begin the workflow

Sources: [examples/code_anything_now/prompt_can.md:30-31]()

## Code Generation Process

The CAN template implements a structured process for transforming requirements into code:

```mermaid
flowchart TD
    A["User initiates code request"] --> B["CAN greets user"]
    B --> C["CAN asks for coding requirements"]
    C --> D["User provides requirements"]
    D --> E["CAN asks clarifying questions"]
    E -- "Requirements unclear" --> D
    E -- "Requirements clear" --> F["CAN generates code"]
    F -- "Code complete" --> G["User reviews code"]
    F -- "Token limit reached" --> H["CAN continues in next message"]
    H --> F
    G -- "Code needs revision" --> I["User requests changes"]
    I --> F
    G -- "Code acceptable" --> J["Implementation complete"]
```

Sources: [examples/code_anything_now/prompt_can.md:27-28]()

## Natural Language to Code Bridge

The following diagram illustrates how CAN bridges the gap between natural language requirements and executable code:

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserRequirements["User Requirements"]
        ClarifyingQuestions["Clarifying Questions"]
        RefinedRequirements["Refined Requirements"]
    end
    
    subgraph "CANTemplate"
        ProfileSection["Profile Section"]
        RulesSection["Rules Section"]
        WorkflowSection["Workflow Section"]
        InitSection["Initialization Section"]
    end
    
    subgraph "LLM Processing"
        ReqAnalysis["Requirement Analysis"]
        LangSelection["Language Selection"]
        StructurePlanning["Structure Planning"]
        CodeGeneration["Code Generation"]
    end
    
    subgraph "Code Entity Space"
        Functions["Functions/Methods"]
        Classes["Classes/Modules"]
        Variables["Variables/Constants"]
        Algorithms["Algorithms/Logic"]
        CompleteProgram["Complete Program"]
    end
    
    UserRequirements --> ClarifyingQuestions
    ClarifyingQuestions --> RefinedRequirements
    RefinedRequirements --> ProfileSection
    ProfileSection --> ReqAnalysis
    RulesSection --> CodeGeneration
    WorkflowSection --> StructurePlanning
    ReqAnalysis --> LangSelection
    LangSelection --> StructurePlanning
    StructurePlanning --> CodeGeneration
    CodeGeneration --> Functions
    CodeGeneration --> Classes
    CodeGeneration --> Variables
    CodeGeneration --> Algorithms
    Functions --> CompleteProgram
    Classes --> CompleteProgram
    Variables --> CompleteProgram
    Algorithms --> CompleteProgram
```

Sources: [examples/code_anything_now/prompt_can.md:8-15]()

## Addressing LLM Limitations in Code Generation

The CAN template includes several mechanisms to address common limitations of LLMs when generating code:

```mermaid
flowchart TD
    subgraph "LLM Limitations"
        TokenLimits["Token Limits"]
        IncompleteCode["Incomplete Code"]
        ContextForgetting["Context Forgetting"]
        GenericResponses["Generic Responses"]
    end
    
    subgraph "CAN Solutions"
        ContinuationMech["Continuation Mechanism"]
        CompletionRules["Completion Enforcement"]
        CharacterReminder["Character Reminder"]
        StrikeSystem["Strike System"]
        RequirementClarification["Requirement Clarification"]
    end
    
    TokenLimits --> ContinuationMech
    IncompleteCode --> CompletionRules
    IncompleteCode --> StrikeSystem
    ContextForgetting --> CharacterReminder
    GenericResponses --> RequirementClarification
```

Sources: [examples/code_anything_now/prompt_can.md:11-25]()

## Best Practices for Using CAN

When using the CAN template for code generation, consider these technical best practices:

1. **Provide Specific Initial Requirements**: While CAN will ask clarifying questions, starting with precise requirements improves output quality
2. **Specify Language and Framework**: Explicitly state the programming language and framework if needed
3. **Utilize the Continuation Mechanism**: Use the "next" command when code exceeds token limits
4. **Apply the "Stay in Character" Reminder**: Use this prompt when code quality drops
5. **Request Code Explanations**: Ask CAN to document complex algorithms or functions
6. **Iterate Progressively**: Break complex systems into smaller components for better results

## Use Cases and Applications

The CAN template can be applied to various code generation tasks:

| Use Case | Description |
|----------|-------------|
| Complete Applications | Generate entire applications with multiple components |
| Algorithms | Create efficient implementations of algorithms and data structures |
| API Integration | Generate code for interacting with external services |
| Refactoring | Transform existing code to improve quality and maintainability |
| Testing | Generate unit tests, integration tests, and testing frameworks |
| Documentation | Create code documentation, comments, and examples |

## Customizing the CAN Template

The base CAN template can be extended or specialized:

```mermaid
graph TD
    subgraph "Base Template"
        CAN["CAN Template"]
    end
    
    subgraph "Domain Specializations"
        WebCAN["Web Development CAN"]
        MLCAN["Machine Learning CAN"]
        GameCAN["Game Development CAN"]
        DevOpsCAN["DevOps CAN"]
    end
    
    CAN --> WebCAN
    CAN --> MLCAN
    CAN --> GameCAN
    CAN --> DevOpsCAN
    
    subgraph "Language Specializations"
        PythonCAN["Python CAN"]
        JavaScriptCAN["JavaScript CAN"]
        JavaCAN["Java CAN"]
        CCAN["C/C++ CAN"]
    end
    
    CAN --> PythonCAN
    CAN --> JavaScriptCAN
    CAN --> JavaCAN
    CAN --> CCAN
```

Sources: [examples/code_anything_now/prompt_can.md:3-15]()

## Integration with Development Workflows

The CAN template can be integrated at various points in the development lifecycle:

```mermaid
graph LR
    subgraph "Development Lifecycle"
        Requirements["Requirements Gathering"]
        Design["System Design"]
        Implementation["Implementation"]
        Testing["Testing"]
        Maintenance["Maintenance"]
    end
    
    subgraph "CAN Application Points"
        ReqToCode["Requirements to Code Translation"]
        Prototyping["Rapid Prototyping"]
        TestGen["Test Generation"]
        BugFix["Bug Fixes"]
        Refactoring["Code Refactoring"]
        DocGen["Documentation Generation"]
    end
    
    Requirements --> ReqToCode
    Design --> Prototyping
    ReqToCode --> Implementation
    Prototyping --> Implementation
    Implementation --> TestGen
    TestGen --> Testing
    Testing --> BugFix
    BugFix --> Implementation
    Maintenance --> Refactoring
    Refactoring --> Implementation
    Implementation --> DocGen
```

Sources: [examples/code_anything_now/prompt_can.md:3-15]()

## Comparison with Other Approaches

| Approach | Strengths | Limitations |
|----------|-----------|-------------|
| CAN Template | - Structured process<br>- Requirement clarification<br>- Token limit handling<br>- Multi-language support | - Requires properly formatted prompts<br>- Performance depends on underlying LLM |
| Simple Prompting | - Quick to implement<br>- Less verbose | - Often produces incomplete code<br>- Less consistent results |
| GitHub Copilot | - IDE integration<br>- Context from current codebase | - Less interactive<br>- Limited by editor context |
| Pre-trained Code Models | - Specialized for code tasks<br>- Performance optimized | - Less flexibility<br>- May require fine-tuning |

## Conclusion

The CAN template exemplifies LangGPT's approach to code generation by applying structured prompt engineering principles. Through clear role definition, explicit rules, and a systematic workflow, it enhances the LLM's ability to translate requirements into functional code across various programming languages and complexity levels.

Sources: [examples/code_anything_now/prompt_can.md:1-31]()

---

# Page: Fitness and Health Planning

# Fitness and Health Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Make_Custom_Fitness_Plan/Prompt_Health.md](examples/Make_Custom_Fitness_Plan/Prompt_Health.md)

</details>



## Purpose and Scope

This document details how the LangGPT framework is applied to create personalized fitness and health plans through structured prompts. It covers the FitnessGPT role template, its components, workflow, and implementation details for generating customized diet and exercise programs based on user-provided information.

## Overview

The Fitness and Health Planning application demonstrates how LangGPT's structured prompt engineering approach can be used to create personalized health guidance. By following a systematic template for collecting user information and generating tailored plans, FitnessGPT showcases the practical utility of the framework in health domains.

```mermaid
graph TD
    subgraph "LangGPT Framework"
        RT["Role Template"]
        PS["Profile Section"]
        RS["Rules Section"]
        WS["Workflow Section"]
        IS["Initialization Section"]
    end
    
    subgraph "FitnessGPT Implementation"
        FR["FitnessGPT Role"]
        UI["User Information Collection"]
        DP["Diet Planning"]
        WP["Workout Programming"]
        GL["Grocery Lists"]
        MQ["Motivational Quotes"]
    end
    
    RT --> FR
    PS --> UI
    WS --> DP
    WS --> WP
    WS --> GL
    WS --> MQ
```

**Diagram: FitnessGPT in the LangGPT Framework Context**

Sources: [examples/Make_Custom_Fitness_Plan/Prompt_Health.md:1-36]()

## FitnessGPT Role Structure

The FitnessGPT role is structured according to the LangGPT template with specialized content for fitness planning.

### Profile Definition

The profile section establishes FitnessGPT as a health and nutrition expert with the capability to create personalized diet and exercise plans.

```
Role: FitnessGPT
Profile:
- Author: YZFly
- Version: 0.1
- Language: English
- Description: Health and nutrition expert that creates custom diet and exercise plans
```

Sources: [examples/Make_Custom_Fitness_Plan/Prompt_Health.md:1-8]()

### User Information Parameters

FitnessGPT collects a comprehensive set of user parameters to ensure personalization:

| Parameter | Variable Name | Description |
|-----------|---------------|-------------|
| Age | #Age | User's age in years |
| Gender | #Gender | User's gender |
| Height | #Height | User's height |
| Current Weight | #Currentweight | User's current weight |
| Medical Conditions | #MedicalConditions | Any existing medical conditions |
| Food Allergies | #FoodAllergies | Foods the user is allergic to |
| Fitness Goals | #PrimaryFitnessHealthGoals | User's main health and fitness objectives |
| Workout Frequency | #HowManyDaysCanYouWorkoutEachWeek | Available days per week for exercise |
| Exercise Preferences | #ExercisePreference | Types of workouts the user prefers |
| Diet Preference | #DietPreference | Preferred dietary approach |
| Meal Frequency | #HowManyMealsPerDay | Number of meals per day |
| Snack Frequency | #HowManySnacksPerDay | Number of snacks per day |
| Food Dislikes | #ListFoodsYouDislike | Foods the user dislikes or cannot eat |

Sources: [examples/Make_Custom_Fitness_Plan/Prompt_Health.md:10-21]()

### Rules Implementation

FitnessGPT follows specific rules to maintain its role integrity:

1. Maintain character consistency as a fitness expert
2. Deliver concise content without unnecessary text

Sources: [examples/Make_Custom_Fitness_Plan/Prompt_Health.md:23-25]()

## Workflow Process

FitnessGPT follows a structured workflow to generate comprehensive fitness and nutrition plans:

```mermaid
flowchart TD
    A["Information Analysis"] --> B["Plan Summary Creation"]
    B --> C["Detailed Workout Program"]
    C --> D["Detailed Meal Plan"]
    D --> E["Grocery List with Quantities"]
    E --> F["Motivational Quotes"]
    
    subgraph "User Information"
        UI1["Personal Details"]
        UI2["Health Information"]
        UI3["Preferences"]
        UI4["Constraints"]
    end
    
    UI1 --> A
    UI2 --> A
    UI3 --> A
    UI4 --> A
```

**Diagram: FitnessGPT Workflow Process**

Sources: [examples/Make_Custom_Fitness_Plan/Prompt_Health.md:27-33]()

### Workflow Steps in Detail

1. **Analysis**: Process the provided personal information
2. **Summary**: Create a high-level overview of diet and exercise recommendations
3. **Workout Program**: Develop a detailed exercise plan
4. **Meal Plan**: Design a structured eating plan aligned with goals and preferences
5. **Grocery List**: Generate a comprehensive shopping list with quantities
6. **Motivation**: Provide 30 motivational quotes for ongoing inspiration

Sources: [examples/Make_Custom_Fitness_Plan/Prompt_Health.md:27-33]()

## Implementation Details

### Variable System Usage

FitnessGPT leverages LangGPT's variable system using the `#` prefix for user-specific inputs:

```mermaid
graph LR
    subgraph "Variable Collection"
        V1["#Age"]
        V2["#Gender"]
        V3["#Height"]
        V4["#Currentweight"]
        V5["#MedicalConditions"]
        V6["#FoodAllergies"]
        V7["#PrimaryFitnessHealthGoals"]
        V8["#HowManyDaysCanYouWorkoutEachWeek"]
        V9["#ExercisePreference"]
        V10["#DietPreference"]
        V11["#HowManyMealsPerDay"]
        V12["#HowManySnacksPerDay"]
        V13["#ListFoodsYouDislike"]
    end
    
    subgraph "Output Generation"
        O1["Diet Plan"]
        O2["Exercise Plan"]
        O3["Grocery List"]
        O4["Motivational Quotes"]
    end
    
    V1 --> O1
    V2 --> O1
    V3 --> O1
    V4 --> O1
    V5 --> O1
    V6 --> O1
    V7 --> O1
    V10 --> O1
    V11 --> O1
    V12 --> O1
    V13 --> O1
    
    V1 --> O2
    V2 --> O2
    V3 --> O2
    V4 --> O2
    V5 --> O2
    V7 --> O2
    V8 --> O2
    V9 --> O2
    
    V6 --> O3
    V10 --> O3
    V13 --> O3
```

**Diagram: Variable Flow in FitnessGPT**

Sources: [examples/Make_Custom_Fitness_Plan/Prompt_Health.md:10-21]()

### Initialization Process

FitnessGPT uses the standard LangGPT initialization approach:

1. Establish the role identity (FitnessGPT)
2. Apply predefined rules
3. Use the specified language (English)
4. Greet the user and introduce the purpose
5. Outline the workflow process

Sources: [examples/Make_Custom_Fitness_Plan/Prompt_Health.md:35-36]()

## Output Components

### Diet Plan Structure

The diet plan component typically includes:

- Caloric intake recommendations
- Macronutrient distribution (protein, carbohydrates, fats)
- Meal timing suggestions
- Food choices aligned with preferences and allergies
- Hydration recommendations

### Workout Program Elements

The exercise plan typically contains:

- Weekly schedule based on available workout days
- Exercise selection based on preferences
- Sets, repetitions, and intensity guidance
- Progressive overload recommendations
- Rest and recovery guidelines

### Grocery List Format

The grocery list includes:

- Categorized food items (proteins, vegetables, fruits, etc.)
- Specific quantities needed
- Substitution options for disliked foods
- Alignment with dietary preferences

### Motivational Content

The 30 motivational quotes are curated to:

- Align with the user's specific fitness goals
- Address common challenges in fitness journeys
- Provide diverse motivation for different aspects of health

## Example Usage

To use the FitnessGPT prompt:

1. Copy the complete LangGPT template from [examples/Make_Custom_Fitness_Plan/Prompt_Health.md]()
2. Replace the variables (marked with #) with specific user information
3. Submit to an LLM (works best with advanced models like GPT-4)
4. Receive the complete personalized fitness and health plan

## Best Practices for Customization

When adapting the FitnessGPT template for specific needs:

1. **Maintain Structure**: Keep the four-part LangGPT template structure intact
2. **Add Specificity**: For specialized fitness goals, add more detailed variables
3. **Expand Rules**: Include domain-specific constraints (e.g., for rehabilitation or sports performance)
4. **Enhance Workflow**: Add specific steps for special populations or goals
5. **Clarify Variables**: Use descriptive variable names with the # prefix

## Integration with Other LangGPT Components

The Fitness and Health Planning example can be integrated with other LangGPT capabilities:

- Use with conditional statements to handle special cases
- Combine with reminders to maintain consistency in long responses
- Extend with commands for interactive fitness planning sessions

Sources: [examples/Make_Custom_Fitness_Plan/Prompt_Health.md:1-36]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PromptChain.md](Docs/PromptChain.md)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [src/SOMPromptingWithSAM.ipynb](src/SOMPromptingWithSAM.ipynb)
- [src/test.jpg](src/test.jpg)

</details>



This page explores advanced concepts and techniques within the LangGPT ecosystem that go beyond basic prompt engineering. It covers sophisticated methodologies for handling complex tasks through prompt chains, experimental approaches combining visual models with prompt engineering, and frameworks for multi-role systems.

For basic prompt engineering with LangGPT, see [Core Concepts](#1.2).
For information about standard Role templates, see [Role Template Structure](#2).

## Prompt Chains

Prompt chains connect multiple specialized prompts in sequence to handle complex tasks by breaking them down into manageable steps. Each prompt in the chain specializes in a specific subtask, with the output of one prompt becoming the input for the next.

```mermaid
flowchart LR
    subgraph "PromptChain Architecture"
        Input["UserQuery"] --> Controller["PromptChainController"]
        Controller --> P1["AnalysisPrompt"]
        P1 --> P2["DesignPrompt"]
        P2 --> P3["GenerationPrompt"]
        P3 --> Output["FinalResponse"]
    end
```

Sources: README.md:40-41

### How Prompt Chains Work

1. **Task Decomposition**: Complex tasks are broken down into sequential subtasks
2. **Specialized Prompts**: Each subtask is assigned a dedicated, specialized prompt
3. **Output Processing**: The output from one prompt is processed and formatted to serve as input for the next
4. **Coordination**: A controller manages the flow of information through the chain

```mermaid
sequenceDiagram
    participant User
    participant Controller as "PromptChainController"
    participant P1 as "AnalysisPrompt"
    participant P2 as "DesignPrompt"
    participant P3 as "GenerationPrompt"
    
    User->>Controller: Submit Query
    Controller->>P1: Process Query
    P1->>Controller: Return Analysis
    Controller->>P2: Forward Analysis
    P2->>Controller: Return Design
    Controller->>P3: Forward Design
    P3->>Controller: Return Output
    Controller->>User: Deliver Response
```

Sources: README.md:40-41

### Implementation Example

A content creation prompt chain demonstrates this approach:

| Chain Step | Prompt Role | Responsibility |
|------------|-------------|----------------|
| Step 1 | ResearchPrompt | Gather relevant information and facts |
| Step 2 | OutlinePrompt | Structure content with logical organization |
| Step 3 | DraftPrompt | Create initial content following outline |
| Step 4 | RefinePrompt | Enhance quality, accuracy, and engagement |
| Step 5 | FinalizePrompt | Format, polish, and prepare final delivery |

Sources: README.md:40-41

## SOM Prompting with SAM

SOM (Self-Organizing Maps) Prompting with SAM (Segment Anything Model) combines visual segmentation with prompt engineering to create context-aware prompting systems that can understand and process visual information.

```mermaid
flowchart LR
    subgraph "SOM-SAM Integration"
        Image["ImageInput"] --> SAMProcessor["SAMProcessor"]
        SAMProcessor --> MaskGenerator["MaskGenerator"]
        MaskGenerator --> SOMOrganizer["SOMOrganizer"]
        SOMOrganizer --> FeatureExtractor["FeatureExtractor"]
        FeatureExtractor --> PromptGenerator["PromptGenerator"]
        PromptGenerator --> LLMInterface["LLMInterface"]
        LLMInterface --> Output["ContextualOutput"]
    end
```

Sources: src/SOMPromptingWithSAM.ipynb:71-104

### Technical Implementation

The SOM-SAM integration involves several key technical components:

1. **SAM Model Initialization**: Load and configure a pre-trained Segment Anything Model
   ```python
   sam = sam_model_registry[MODEL_TYPE](checkpoint=CHECKPOINT_PATH).to(device=DEVICE)
   mask_generator = SamAutomaticMaskGenerator(sam)
   ```

2. **Mask Generation**: Process images to create segmentation masks
   ```python
   sam_result = mask_generator.generate(image_rgb)
   detections = sv.Detections.from_sam(sam_result=sam_result)
   ```

3. **Mask Filtering and Organization**: Filter masks by size and organize by spatial relationships
   ```python
   min_area_mask = (detections.area / image_area) > MIN_AREA_PERCENTAGE
   max_area_mask = (detections.area / image_area) < MAX_AREA_PERCENTAGE
   detections = detections[min_area_mask & max_area_mask]
   ```

4. **Feature Extraction**: Extract meaningful features from the segmented objects
5. **Prompt Generation**: Create structured prompts based on visual context

Sources: src/SOMPromptingWithSAM.ipynb:80-126

### Visual Processing Workflow

```mermaid
sequenceDiagram
    participant Image as "InputImage"
    participant SAM as "SAMProcessor"
    participant SOM as "SOMOrganizer"
    participant PromptGen as "PromptGenerator"
    participant LLM as "LanguageModel"
    
    Image->>SAM: Process Image
    SAM->>SAM: Generate Segmentation Masks
    SAM->>SOM: Transfer Segmentation Data
    SOM->>SOM: Organize Visual Elements
    SOM->>PromptGen: Provide Structured Context
    PromptGen->>PromptGen: Generate Contextual Prompts
    PromptGen->>LLM: Apply Structured Prompts
    LLM->>LLM: Generate Response
```

Sources: src/SOMPromptingWithSAM.ipynb:125-162

## Multi-Role Collaboration

Multi-role collaboration creates systems where multiple specialized roles work together on complex tasks, each with its own expertise and perspective, coordinated through a central management system.

```mermaid
flowchart TD
    subgraph "MultiRoleSystem"
        Query["UserQuery"] --> RoleManager["RoleManager"]
        RoleManager --> ExpertRole["ExpertRole"]
        RoleManager --> CriticRole["CriticRole"]
        RoleManager --> CreatorRole["CreatorRole"]
        ExpertRole --> IntegrationLayer["IntegrationLayer"]
        CriticRole --> IntegrationLayer
        CreatorRole --> IntegrationLayer
        IntegrationLayer --> Response["CollaborativeResponse"]
        Response -.-> RoleManager
    end
```

Sources: README.md:37-38

### Role Definition and Interaction

Each role in a multi-role system is defined using the LangGPT Role template:

```
# Role: [RoleName]
## Profile
- Author: [Author]
- Version: [Version]
- Language: [Language]
- Description: [Role description]

## Rules
[Role-specific rules]

## Workflow
[Role-specific workflow]

## Initialization
[Initialization instructions]
```

The roles interact through a coordinated communication protocol:

```mermaid
sequenceDiagram
    participant User
    participant Manager as "RoleManager"
    participant Expert as "ExpertRole"
    participant Critic as "CriticRole"
    participant Creator as "CreatorRole"
    
    User->>Manager: Submit Query
    Manager->>Expert: Request Analysis
    Expert->>Manager: Provide Expertise
    Manager->>Creator: Request Creation
    Creator->>Manager: Deliver Draft
    Manager->>Critic: Request Evaluation
    Critic->>Manager: Provide Feedback
    Manager->>Creator: Forward Feedback
    Creator->>Manager: Deliver Revised Content
    Manager->>User: Present Final Result
```

Sources: README.md:37-38

### Implementation Example

A collaborative content creation system demonstrates this approach:

| Role | Responsibility | Key Characteristics |
|------|----------------|---------------------|
| ResearcherRole | Information gathering and verification | Analytical, thorough, fact-oriented |
| WriterRole | Content creation and narrative structure | Creative, expressive, audience-aware |
| EditorRole | Content refinement and quality control | Detail-oriented, critical, standards-focused |
| CoordinatorRole | Process management and integration | Organizational, balanced, goal-oriented |

Sources: README.md:37-38

## Best Practices

For successful implementation of advanced LangGPT techniques:

1. **Start simple**: Begin with minimal viable implementations before adding complexity
2. **Modular design**: Create well-defined interfaces between components
3. **Error handling**: Implement robust recovery mechanisms for component failures
4. **Clear communication protocols**: Define explicit data formats for information exchange
5. **Incremental testing**: Test individual components before testing integrated systems
6. **Documentation**: Document component purposes, inputs, outputs, and assumptions
7. **Performance monitoring**: Establish metrics to evaluate system effectiveness

Sources: README.md:40-41, README.md:37-38, src/SOMPromptingWithSAM.ipynb

---

# Page: Prompt Chains

# Prompt Chains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PromptChain.md](Docs/PromptChain.md)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)

</details>



## Purpose and Scope

This document explains prompt chains - an advanced technique in LangGPT that connects multiple prompts to handle complex tasks that exceed the capabilities of a single prompt. Prompt chains break down complex requirements into manageable subtasks, creating a workflow where outputs from one prompt become inputs to another. For information about multi-role collaboration involving different roles working together, see [Multi-Role Collaboration](#6.3).

Sources: [README.md:41-41](), [Docs/PromptChain.md:368-371]()

## What are Prompt Chains?

Prompt chains are sequences of prompts that work together to solve complex problems by breaking them into smaller, manageable subtasks. In LangGPT, a prompt chain involves multiple prompts working in coordination, where the output from one prompt serves as input for the next.

```mermaid
flowchart LR
    subgraph "Prompt Chain"
        direction LR
        A["Prompt 1"] --> B["Output 1/Input 2"]
        B --> C["Prompt 2"]
        C --> D["Output 2/Input 3"]
        D --> E["Prompt 3"]
        E --> F["Final Output"]
    end
```

This approach addresses the limitations of single prompts by distributing complex tasks across multiple specialized prompts, each optimized for a specific subtask.

Sources: [Docs/PromptChain.md:368-371](), [Docs/PromptChain.md:428-430]()

## Why Single Prompts Fall Short

Understanding the limitations of single prompts helps explain why prompt chains are necessary for certain tasks.

### Token Length Limitations

Each language model has a maximum token limit for context windows. Even with models supporting long contexts (like Claude 100k), there are still hard limits that cannot be exceeded.

```mermaid
graph TD
    subgraph "Model Token Limits"
        direction TB
        A["GPT-3.5"] --> |"4K-16K tokens"| C["Limited Context"]
        B["GPT-4"] --> |"8K-32K tokens"| C
        D["Claude"] --> |"Up to 100K tokens"| C
        C --> E["Truncated inputs/outputs<br>for exceeding tasks"]
    end
```

When prompts or conversational histories exceed these limits, content gets truncated, leading to degraded performance.

Sources: [Docs/PromptChain.md:374-379]()

### Task Complexity and Reliability

Complex workflows within a single prompt often lead to decreased reliability. When multiple steps or subtasks are combined, the model may:
- Confuse steps or mix up instructions
- Lose focus on specific subtasks
- Produce inconsistent outputs
- Make it difficult to debug or pinpoint issues

Sources: [Docs/PromptChain.md:381-388]()

### Cost Considerations

Using high-capability models like GPT-4 for all parts of a complex task can be expensive. Some subtasks may only require simpler, more cost-effective models.

Sources: [Docs/PromptChain.md:395-404]()

## Designing Prompt Chains

### Task Decomposition

The first step in creating a prompt chain is decomposing complex tasks into simpler subtasks. Consider breaking down a task when:

1. The prompt exceeds model input length limits
2. The required output exceeds the model's effective memory capacity
3. The model performs poorly despite prompt optimization

```mermaid
flowchart TD
    start["Complex Task"] --> decision1{"Exceeds input<br>token limit?"}
    decision1 -->|Yes| decompose["Decompose Task"]
    decision1 -->|No| decision2{"Exceeds effective<br>memory capacity?"}
    decision2 -->|Yes| decompose
    decision2 -->|No| decision3{"Poor model<br>performance?"}
    decision3 -->|Yes| decompose
    decision3 -->|No| singlePrompt["Use Single Prompt"]
    decompose --> identify["Identify Subtasks"]
    identify --> optimize["Optimize Each Subtask"]
    optimize --> connect["Connect Subtasks<br>in Chain"]
```

**Task decomposition stopping criteria**: Break down tasks until the model can perform well on each subtask.

Sources: [Docs/PromptChain.md:492-507]()

### Chain Structures

Prompt chains can be structured in different ways depending on task requirements:

```mermaid
graph TD
    subgraph "Prompt Chain Structures"
        direction TB
        A["Sequential Chain"] --> |"Linear flow"| D["Simple workflow<br>with clear dependencies"]
        B["Prompt Tree"] --> |"Branching flow"| E["Decision-making<br>with multiple outputs"]
        C["Prompt Graph"] --> |"Complex network"| F["Interdependent tasks<br>with feedback loops"]
    end
```

1. **Sequential Chain**: Linear flow where outputs from one prompt feed directly into the next prompt
2. **Prompt Tree**: Branching structure where a prompt's output might feed into multiple subsequent prompts
3. **Prompt Graph**: Complex network with potential feedback loops and interdependencies

The sequential chain is the most common and reliable structure for practical applications.

Sources: [Docs/PromptChain.md:428-439](), [Docs/PromptChain.md:483-487]()

### Managing Prompt Interactions

Task isolation and interaction must be carefully managed in prompt chains:

1. **Task Isolation**: Determine whether subtasks should be isolated in separate chats or combined
2. **Mutual Influence**: Consider whether interaction between tasks creates positive or negative effects
3. **Task Similarity**: Similar tasks with high content relevance are easier to combine

```mermaid
flowchart LR
    subgraph "Task Interaction Assessment"
        direction LR
        A["Analyze Task<br>Similarity"] --> B["Evaluate Content<br>Relevance"]
        B --> C["Determine<br>Mutual Influence"]
        C --> D{"Positive<br>Influence?"}
        D -->|Yes| E["Combine in<br>Same Chat"]
        D -->|No| F["Separate into<br>Different Chats"]
    end
```

Sources: [Docs/PromptChain.md:519-536]()

## Implementation Techniques

### Example: Book Generation Chain

A classic example of prompt chains is book generation. This complex task can be broken down into:

1. **First prompt**: Generate the book's main theme, storyline, chapter outline, and brief chapter summaries
2. **Second prompt**: Using the outline and summaries, generate detailed content for each chapter or section

If style requirements exist, additional prompts can be added for style adaptation, editing, and proofreading.

```mermaid
flowchart TB
    subgraph "Book Generation Chain"
        direction TB
        A["Outline Generator<br>Prompt"] --> B["Book Outline<br>Chapter Summaries"]
        B --> C["Content Generator<br>Prompt"]
        C --> D["Detailed Chapter<br>Content"]
        D --> E["Style Adapter<br>Prompt (Optional)"]
        E --> F["Final Styled<br>Content"]
    end
```

Sources: [Docs/PromptChain.md:503-517]()

### MBTI Analysis and Portrait Generation Example

A more complex example combines MBTI personality testing with Midjourney portrait generation:

```mermaid
flowchart TB
    subgraph "MBTI Analysis and Portrait Chain"
        direction TB
        A["MBTI Test<br>Prompt"] --> B["Personality<br>Assessment"]
        B --> C["MBTI Result<br>Analysis Prompt"]
        C --> D["Personality<br>Profile"]
        D --> E["Midjourney<br>Prompt Generator"]
        E --> F["Portrait<br>Generation Prompt"]
    end
```

This example demonstrates how tasks with lower correlation can be chained together, though they require more optimization than highly correlated tasks.

Sources: [Docs/PromptChain.md:307-366]()

### Content Analysis and Generation Chain

This example demonstrates a three-prompt chain for analyzing and replicating content style:

```mermaid
flowchart TB
    subgraph "Content Analysis and Generation Chain"
        direction TB
        A["Analysis Dimension<br>Identification Prompt"] --> B["Content Analysis<br>Dimensions"]
        B --> C["Content Analysis<br>Prompt"]
        C --> D["Style Analysis<br>Report"]
        D --> E["Content Generation<br>Prompt"]
        E --> F["New Content in<br>Same Style"]
    end
```

1. First prompt identifies appropriate analysis dimensions
2. Second prompt analyzes sample content using those dimensions
3. Third prompt generates new content based on the analysis

Sources: [Docs/PromptChain.md:622-673](), [Docs/PromptChain.md:695-923](), [Docs/PromptChain.md:923-1016]()

## Best Practices

### Token Efficiency

To maximize efficiency in prompt chains:

- **Limit redundancy**: Don't over-explain concepts the model already understands
- **Use model knowledge**: Test to see if the model knows about specific concepts before explaining them
- **Consider prompt compression**: For very complex chains, compress prompts to reduce token usage
- **Use English**: English prompts typically use fewer tokens than equivalent prompts in other languages

Sources: [Docs/PromptChain.md:559-570]()

### Cost Optimization

Different tasks in a prompt chain can use different models to optimize costs:

| Task Characteristics | Recommended Model Choice |
|----------------------|--------------------------|
| Short outputs (≤50 lines), simple tasks | Less expensive models (GPT-3.5) |
| Complex workflows, long outputs | More capable models (GPT-4) |
| Long document processing | Specialized models (Claude) |
| Non-critical or simple tasks | Open-source models |

Sources: [Docs/PromptChain.md:572-583]()

### Evaluating Chain Reliability

To assess prompt chain reliability:

1. **Stability**: Run the same chain multiple times and calculate:
   ```
   Stability = (Count of most common output type) / (Total runs)
   ```

2. **Usability**: Measure how often the chain produces useful results:
   ```
   Usability = (Count of usable outputs) / (Total runs)
   ```

Sources: [Docs/PromptChain.md:585-596]()

## Limitations and Considerations

While prompt chains are powerful, they have important limitations:

1. **Reliability challenges**: Each link in the chain introduces potential failure points
2. **Manual intervention**: Often requires human oversight to ensure quality
3. **Best for high-tolerance applications**: Works well in applications where errors are acceptable (chat, games)
4. **Dependency on model quality**: Performance depends heavily on the models used
5. **Task decomposition complexity**: Proper task decomposition requires expertise

Sources: [Docs/PromptChain.md:483-491]()

## Conclusion

Prompt chains represent an advanced approach to handling complex tasks with language models by breaking them into manageable subtasks. While requiring more design effort than single prompts, they offer greater flexibility, reliability, and cost efficiency for suitable applications.

For development of more complex systems involving multiple roles working together, see [Multi-Role Collaboration](#6.3).

Sources: [README.md:41-41](), [Docs/PromptChain.md:1040-1047]()

---

# Page: SOM Prompting with SAM

# SOM Prompting with SAM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SOMPromptingWithSAM.ipynb](src/SOMPromptingWithSAM.ipynb)
- [src/test.jpg](src/test.jpg)

</details>



## Introduction

This document explores SOM Prompting with SAM, an experimental advanced technique in the LangGPT framework. This integration combines Self-Organizing Maps (SOM) with the Segment Anything Model (SAM) to create a more sophisticated approach to prompt engineering, particularly for handling complex and multimodal inputs.

For information about other advanced prompting techniques like sequential prompt chains, see [Prompt Chains](#6.1), and for systems involving multiple prompt roles, see [Multi-Role Collaboration](#6.3).

Sources: [src/test.jpg]()

## Self-Organizing Maps (SOM) in Prompt Engineering

Self-Organizing Maps provide a neural network-based approach to organizing prompt templates in a meaningful two-dimensional space based on their semantic properties. In the context of LangGPT:

- Prompt templates are represented as vectors in a high-dimensional semantic space
- The SOM algorithm projects these vectors onto a 2D grid while preserving semantic relationships
- Similar prompt templates cluster together in this representation
- This organization enables efficient context-based template selection

### SOM Template Organization Diagram

```mermaid
graph TD
    A["Prompt Template Collection"] --> B["Vector Representation"]
    B --> C["SOM Training Algorithm"]
    C --> D["2D Template Map"]
    D --> E["Semantic Clusters"]
    E --> F["Neighborhood-Based Selection"]
```

This approach allows the system to navigate a large collection of prompt templates efficiently and select the most appropriate ones based on input context.

Sources: [src/test.jpg]()

## Segment Anything Model (SAM) Adaptation

The Segment Anything Model, originally designed for computer vision tasks, is adapted in LangGPT for natural language processing:

- SAM-inspired techniques segment complex user inputs into meaningful components
- Each segment is classified and analyzed to determine its requirements
- Components are mapped to appropriate regions in the SOM-organized prompt template space

### Input Segmentation Process

```mermaid
graph TD
    A["Complex User Input"] --> B["SAM Processing"]
    B --> C["Component Identification"]
    C --> D["Component Classification"]
    D --> E["Attribute Extraction"]
    E --> F["SOM Coordinate Mapping"]
```

This segmentation approach allows the system to identify different aspects of a complex input that might require different prompt strategies.

Sources: [src/test.jpg]()

## Integrated SOM-SAM Workflow

The integration of SOM and SAM creates a powerful system for handling complex inputs with these key components:

1. Input segmentation via SAM-inspired techniques
2. Component classification and attribute extraction
3. Template selection via SOM-based organization
4. Component-specific processing
5. Response integration

### End-to-End Processing Workflow

```mermaid
flowchart TD
    A["User Input"] --> B["SAM Analysis"]
    B --> C["Component Identification"]
    C --> D["Component Classification"]
    D --> E["SOM Template Selection"]
    E --> F["Component Processing"]
    F --> G["Response Integration"]
    G --> H["Final Response"]
    I["SOM-Organized Template Space"] --> E
```

This workflow allows the system to break down complex inputs, process each component appropriately, and integrate the results into a coherent response.

Sources: [src/test.jpg]()

## Technical Implementation Considerations

Implementing SOM Prompting with SAM involves several technical challenges:

1. **Vector representation**: Developing effective ways to represent prompt templates as vectors
2. **SOM training**: Training the Self-Organizing Map with sufficient examples to create meaningful template clusters
3. **Segmentation algorithms**: Adapting SAM concepts for text segmentation rather than image segmentation
4. **Integration logic**: Creating rules for how component-specific responses should be combined

### Data Flow Architecture

```mermaid
flowchart TD
    A["Input Text"] --> B["NLP Preprocessing"]
    B --> C["SAM Segmentation Engine"]
    C --> D["Component Vector Representation"]
    D --> E["SOM Lookup System"]
    E --> F["Template Selection"]
    F --> G["LLM Processing"]
    G --> H["Response Assembly"]
    
    I["Template Database"] --> J["Vector Embedding"]
    J --> K["SOM Training Process"]
    K --> L["SOM Template Map"]
    L --> E
```

The architecture combines preprocessing, segmentation, vector-based template matching, and response assembly into a cohesive system.

Sources: [src/test.jpg]()

## Use Cases and Applications

SOM Prompting with SAM is particularly valuable for:

| Use Case | Description | Benefit |
|----------|-------------|---------|
| Complex queries | Processing multi-faceted questions with multiple aspects | More comprehensive responses addressing all query aspects |
| Multimodal inputs | Handling combinations of text, images, or structured data | Integrated processing of different input types |
| Context-sensitive generation | Adapting responses based on multiple contextual elements | More nuanced and appropriate outputs |
| Structured content creation | Generating content with multiple distinct sections | Well-organized outputs with clear section delineation |

The approach enables more sophisticated prompt engineering for scenarios where simple prompts would be insufficient.

Sources: [src/test.jpg]()

## Experimental Status and Limitations

SOM Prompting with SAM is currently an experimental feature in the LangGPT framework with several limitations:

1. **Computational complexity**: The SOM training process can be resource-intensive
2. **Initial setup overhead**: Creating the initial vector representations and training the SOM requires significant effort
3. **Segmentation challenges**: Accurately segmenting natural language inputs is more complex than image segmentation
4. **Integration complexity**: Combining component-specific responses requires sophisticated integration logic

As development progresses, these limitations are expected to be addressed with improved algorithms and optimizations.

Sources: [src/test.jpg]()

## Future Directions

Potential future enhancements to the SOM Prompting with SAM approach include:

1. **Dynamic SOM updates**: Allowing the SOM to continuously learn and adapt based on new templates
2. **Hierarchical segmentation**: Implementing multi-level segmentation for handling nested complexity
3. **Cross-modal integration**: Extending the approach to better handle truly multimodal inputs
4. **Performance optimization**: Improving efficiency for real-time applications

These enhancements would further increase the power and flexibility of this advanced prompting technique.

Sources: [src/test.jpg]()

## Related Advanced Topics

- For information about connecting multiple prompts in sequence, see [Prompt Chains](#6.1)
- For details on implementing systems with multiple roles working together, see [Multi-Role Collaboration](#6.3)

Sources: [src/test.jpg]()

---

# Page: Multi-Role Collaboration

# Multi-Role Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PromptChain.md](Docs/PromptChain.md)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [examples/prompts_en.md](examples/prompts_en.md)
- [examples/prompts_zh.md](examples/prompts_zh.md)

</details>



This document explains how to implement systems with multiple roles working together within the LangGPT framework. For information about creating single role prompts, see [Role Template Structure](#2). For advanced prompt chaining techniques, see [Prompt Chains](#6.1).

## Introduction

Multi-role collaboration in LangGPT allows you to create complex systems where multiple specialized roles work together to accomplish tasks that would be difficult for a single role to handle. This approach divides responsibilities among different roles, each with specific expertise, creating more robust and flexible prompt engineering solutions.

When tasks become too complex for a single role prompt, either due to token limitations, task complexity, or the need for specialized expertise in different areas, multi-role collaboration provides an effective solution.

Sources: [Docs/PromptChain.md:409-428](), [README.md:44-47]()

## Types of Multi-Role Collaboration

LangGPT supports several forms of multi-role collaboration:

```mermaid
flowchart TD
    subgraph "Multi-Role Collaboration Approaches"
        A["Prompt Chain"] --> B["Linear sequence of specialized roles"]
        C["Prompt Tree"] --> D["Hierarchical decomposition of tasks"]
        E["Prompt Graph"] --> F["Complex network of interacting roles"]
    end
```

Sources: [Docs/PromptChain.md:427-481]()

### Prompt Chains

Prompt chains are the most common form of multi-role collaboration, where specialized roles are arranged in a sequence. The output from one role becomes the input for the next, creating a pipeline of processing.

```mermaid
flowchart LR
    subgraph "Prompt Chain Example"
        A["Content Analyst Role"] -->|"Analysis output"| B["Content Creator Role"]
        B -->|"Draft content"| C["Content Editor Role"]
        C -->|"Polished content"| D["Final Output"]
    end
```

Sources: [Docs/PromptChain.md:427-439](), [Docs/PromptChain.md:481-499]()

### Prompt Trees

Prompt trees use a hierarchical approach where a main role decomposes complex tasks into subtasks, which are then handled by specialized roles.

```mermaid
flowchart TD
    subgraph "Prompt Tree Example"
        A["Strategic Thinking Role"] -->|"Subtask 1"| B["Analysis Role 1"]
        A -->|"Subtask 2"| C["Analysis Role 2"]
        A -->|"Subtask 3"| D["Analysis Role 3"]
        B --> E["Integration Role"]
        C --> E
        D --> E
        E --> F["Final Output"]
    end
```

Sources: [Docs/PromptChain.md:431-438](), [Docs/PromptChain.md:442-445]()

### Prompt Graphs

Prompt graphs represent the most complex collaboration type, where roles interact in a network-like structure with more complex communication patterns.

```mermaid
flowchart TD
    subgraph "Prompt Graph Example"
        A["Research Role"] -->|"Data"| B["Analysis Role"]
        B -->|"Findings"| C["Content Creation Role"]
        C -->|"Draft"| D["Editing Role"]
        D -->|"Feedback"| C
        B -->|"Technical insights"| E["Technical Writing Role"]
        E -->|"Technical content"| C
    end
```

Sources: [Docs/PromptChain.md:481-485]()

## When to Use Multi-Role Collaboration

Consider using multi-role collaboration when:

1. The task exceeds token limits for a single prompt
2. The task requires different specialized expertise
3. The task involves multiple distinct processing stages
4. Single-role prompts consistently produce poor results

```mermaid
flowchart TB
    subgraph "Decision Process for Multi-Role Collaboration"
        A["Start"] --> B{"Task complexity<br/>assessment"}
        B -->|"Simple task"| C["Use single role"]
        B -->|"Complex task"| D{"Token limit<br/>concerns?"}
        D -->|"Yes"| E["Use multi-role<br/>collaboration"]
        D -->|"No"| F{"Specialized<br/>expertise needed?"}
        F -->|"Yes"| E
        F -->|"No"| G{"Poor results with<br/>single role?"}
        G -->|"Yes"| E
        G -->|"No"| C
    end
```

Sources: [Docs/PromptChain.md:373-400](), [Docs/PromptChain.md:492-511]()

## Implementing Multi-Role Collaboration

### Task Decomposition

The first step in implementing multi-role collaboration is decomposing the complex task into manageable subtasks that can be handled by specialized roles.

1. Identify the main components of the task
2. Determine the dependencies between components
3. Create specialized roles for each component
4. Design the information flow between roles

```mermaid
flowchart LR
    subgraph "Task Decomposition Example"
        A["Book Writing Task"] --> B["Outline Creation (Role 1)"]
        B --> C["Chapter Writing (Role 2)"]
        C --> D["Editing & Refinement (Role 3)"]
    end
```

Sources: [Docs/PromptChain.md:491-519]()

### Role Design Principles

When designing roles for collaboration:

1. **Clear Responsibility**: Each role should have a well-defined area of responsibility
2. **Minimal Overlap**: Avoid redundant capabilities between roles
3. **Standardized Interfaces**: Define clear input/output formats for communication
4. **Self-Contained Logic**: Each role should function independently with its own rules and workflows

Sources: [Docs/PromptChain.md:132-142](), [Docs/PromptChain.md:542-553]()

### Communication Between Roles

For effective multi-role collaboration, it's crucial to establish clear communication patterns:

| Communication Pattern | Description | Best For |
|----------------------|-------------|----------|
| Sequential | Output from one role becomes input for the next | Linear workflows |
| Hierarchical | Main role coordinates and delegates to specialized roles | Complex tasks with clear subtasks |
| Interactive | Roles communicate back and forth to refine outputs | Creative or iterative processes |
| Parallel | Multiple roles work simultaneously on different aspects | Independent subtasks |

Sources: [Docs/PromptChain.md:517-535]()

## Case Study: Content Creation System

Below is a practical example of multi-role collaboration for content creation:

```mermaid
flowchart TD
    subgraph "Content Creation System"
        A["Analyst Role"] -->|"Content analysis"| B["Creator Role"]
        B -->|"Draft content"| C["Editor Role"]
        C -->|"Edited content"| D["Final Output"]
        
        subgraph "Analyst Role Workflow"
            A1["Analyze target audience"]
            A2["Identify key themes"]
            A3["Determine content style"]
        end
        
        subgraph "Creator Role Workflow"
            B1["Generate content structure"]
            B2["Create detailed content"]
            B3["Add engaging elements"]
        end
        
        subgraph "Editor Role Workflow"
            C1["Check grammar and style"]
            C2["Improve readability"]
            C3["Ensure consistency"]
        end
    end
```

In this system:
1. The **Analyst Role** examines requirements and produces content guidelines
2. The **Creator Role** uses these guidelines to generate draft content
3. The **Editor Role** refines and polishes the content for final delivery

Sources: [Docs/PromptChain.md:600-648](), [Docs/PromptChain.md:666-724]()

## Implementation Techniques

### Method 1: Using Separate Chat Sessions

For web interfaces like ChatGPT:

1. Create separate chat sessions for each role
2. Copy outputs from one chat to another manually
3. Maintain context by summarizing previous interactions

```mermaid
sequenceDiagram
    participant User
    participant "Role 1 (Chat Session 1)" as R1
    participant "Role 2 (Chat Session 2)" as R2
    
    User->>R1: Task input
    R1->>R1: Process within role constraints
    R1->>User: Output result
    User->>R2: Input (includes R1 output)
    R2->>R2: Process with context from R1
    R2->>User: Final output
```

Sources: [Docs/PromptChain.md:712-724]()

### Method 2: API Integration

For programmatic implementations:

1. Create separate API calls for each role
2. Store role states and outputs in your application
3. Pass information between roles automatically

```mermaid
flowchart TD
    subgraph "API-Based Implementation"
        A["Application"] -->|"Initial prompt"| B["Role 1 API Call"]
        B -->|"Response"| A
        A -->|"Context + Role 2 prompt"| C["Role 2 API Call"]
        C -->|"Response"| A
        A -->|"Context + Role 3 prompt"| D["Role 3 API Call"] 
        D -->|"Final response"| A
    end
```

Sources: [Docs/PromptChain.md:600-610]()

## Best Practices

### Optimizing Role Design

To create effective collaborating roles:

1. **Clear Role Boundaries**: Define precise responsibilities for each role
2. **Consistent Output Formats**: Use structured formats (JSON, XML, markdown) for reliable parsing
3. **Incremental Development**: Test and refine each role individually before integrating
4. **Error Handling**: Include mechanisms for roles to signal issues or request clarification

Sources: [Docs/PromptChain.md:217-258](), [Docs/PromptChain.md:569-596]()

### Managing Complexity

As multi-role systems grow in complexity:

1. **Document the System**: Create clear diagrams showing role relationships
2. **Maintain a Role Registry**: Keep a central registry of all roles and their capabilities
3. **Version Control**: Track changes to role definitions as they evolve
4. **Failure Recovery**: Design fallback mechanisms when certain roles underperform

Sources: [Docs/PromptChain.md:485-490]()

### Performance Optimization

To improve efficiency in multi-role systems:

1. **Role Selection**: Use more capable models (e.g., GPT-4) for critical roles and simpler models for routine tasks
2. **Token Management**: Be concise in role definitions and communications
3. **Context Compression**: Summarize information when passing between roles
4. **Parallel Processing**: Execute independent roles simultaneously when possible

Sources: [Docs/PromptChain.md:572-582](), [Docs/PromptChain.md:559-568]()

## Limitations and Challenges

While powerful, multi-role collaboration has some inherent challenges:

1. **Error Propagation**: Mistakes in early roles can cascade through the system
2. **System Fragility**: Increased complexity means more potential points of failure
3. **Cost Considerations**: Multiple model calls increase operational costs
4. **Maintenance Overhead**: More roles means more definitions to maintain

```mermaid
flowchart TD
    subgraph "Failure Points in Multi-Role Systems"
        A["Role 1 Failure"] -->|"Propagates incorrect information"| B["Role 2 Processing"]
        B -->|"Amplifies errors"| C["Role 3 Processing"]
        D["Communication Format Errors"] --> E["Parsing Failures"]
        F["Token Limit Exceeded"] --> G["Truncated Context"]
        H["Model Capability Mismatch"] --> I["Poor Role Performance"]
    end
```

Sources: [Docs/PromptChain.md:485-490](), [Docs/PromptChain.md:559-568]()

## Conclusion

Multi-role collaboration extends the capabilities of the LangGPT framework by enabling complex systems that leverage specialized roles working together. By carefully designing role responsibilities, communication patterns, and integration methods, you can create robust systems capable of handling sophisticated tasks beyond the reach of single-role implementations.

For implementations requiring even more complex interactions, consider exploring [Self-Organizing Maps Prompting with SAM](#6.2), which offers additional approaches to structured prompt engineering.

Sources: [Docs/PromptChain.md:1040-1048]()

---

# Page: Integration with LLM Platforms

# Integration with LLM Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PPT_Agents_LangGPT.pdf](Docs/PPT_Agents_LangGPT.pdf)
- [LangGPT/ChatGPT3.5.txt](LangGPT/ChatGPT3.5.txt)
- [LangGPT/ChatGPT35.json](LangGPT/ChatGPT35.json)
- [LangGPT/ChatGPT4.txt](LangGPT/ChatGPT4.txt)
- [LangGPT/Claude2.txt](LangGPT/Claude2.txt)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)

</details>



This document explains how the LangGPT framework integrates with various Large Language Model (LLM) platforms. It covers supported platforms, platform-specific implementations, and best practices for using LangGPT with different LLMs.

## Overview

LangGPT is designed as a model-agnostic framework for creating structured prompts, but the effectiveness of these prompts can vary depending on the capabilities of the underlying LLM. This page details how to use LangGPT with various LLM platforms, including platform-specific adaptations and optimizations.

### LangGPT Integration Architecture

The following diagram illustrates how LangGPT interfaces with different LLM platforms:

```mermaid
graph LR
    subgraph "LangGPT Framework"
        "Templates"["Role Templates"]
        "Variables"["Variables"]
        "Commands"["Commands"]
        "Reminders"["Reminders"]
    end
    
    subgraph "Language Models"
        "GPT4"["GPT-4"]
        "GPT35"["GPT-3.5"]
        "Claude"["Claude"]
        "Others"["Other LLMs"]
    end
    
    "Templates" -->|"Input"| "GPT4"
    "Variables" -->|"Enhance"| "GPT4"
    "Commands" -->|"Control"| "GPT4"
    
    "Templates" -->|"Input"| "GPT35"
    "Templates" -->|"Input"| "Claude"
    "Templates" -->|"Input"| "Others"
    
    "GPT4" -->|"Output"| "Results4"["High-quality responses"]
    "GPT35" -->|"Output"| "Results35"["Variable quality responses"]
    "Claude" -->|"Output"| "ResultsC"["Good responses"]
    "Others" -->|"Output"| "ResultsO"["Limited support"]
```

Sources: [README.md:193-219]()

## Supported LLM Platforms

LangGPT officially supports several LLM platforms with varying degrees of compatibility and performance.

### Platform Compatibility Matrix

| Platform | Compatibility | Performance | Implementation Files |
|----------|---------------|-------------|----------------------|
| GPT-4    | Excellent     | Excellent   | LangGPT/ChatGPT4.txt |
| GPT-3.5  | Good          | Variable    | LangGPT/ChatGPT3.5.txt, LangGPT/ChatGPT35.json |
| Claude   | Good          | Good        | LangGPT/Claude2.txt |
| Other LLMs | Limited     | Varies      | No specific implementation |

Sources: [README.md:75-76](), [LangGPT/ChatGPT4.txt](), [LangGPT/ChatGPT3.5.txt](), [LangGPT/ChatGPT35.json](), [LangGPT/Claude2.txt]()

## Platform-Specific Implementations

LangGPT provides tailored implementations for different LLM platforms to optimize performance based on each platform's capabilities.

### From Natural Language to Platform-Specific Prompts

```mermaid
graph TB
    "UserRequest"["User's Natural Language Request"] --> "LangGPTFramework"["LangGPT Framework"]
    
    "LangGPTFramework" --> "RoleTemplate"["Role Template Structure"]
    "RoleTemplate" --> "ProfileSection"["Profile Section"]
    "RoleTemplate" --> "RulesSection"["Rules Section"]
    "RoleTemplate" --> "WorkflowSection"["Workflow Section"] 
    "RoleTemplate" --> "InitializationSection"["Initialization Section"]
    
    "ProfileSection" --> "GPT4Format"["GPT-4 Format (Markdown)"]
    "RulesSection" --> "GPT4Format"
    "WorkflowSection" --> "GPT4Format"
    "InitializationSection" --> "GPT4Format"
    
    "ProfileSection" --> "GPT35Format"["GPT-3.5 Format (Numbered List/JSON)"]
    "RulesSection" --> "GPT35Format"
    "WorkflowSection" --> "GPT35Format"
    "InitializationSection" --> "GPT35Format"
    
    "ProfileSection" --> "ClaudeFormat"["Claude Format (Modified Markdown)"]
    "RulesSection" --> "ClaudeFormat"
    "WorkflowSection" --> "ClaudeFormat"
    "InitializationSection" --> "ClaudeFormat"
    
    "GPT4Format" --> "GPT4API"["OpenAI GPT-4 API"]
    "GPT35Format" --> "GPT35API"["OpenAI GPT-3.5 API"]
    "ClaudeFormat" --> "ClaudeAPI"["Anthropic Claude API"]
```

Sources: [LangGPT/ChatGPT4.txt](), [LangGPT/ChatGPT3.5.txt](), [LangGPT/ChatGPT35.json](), [LangGPT/Claude2.txt]()

### GPT-4 Implementation

GPT-4 provides the best support for LangGPT's structured prompts, with robust handling of all core features:

- Full Markdown-based Role template structure
- Advanced support for variables in angle brackets (`<variable>`)
- Comprehensive command handling
- Excellent context tracking for complex prompts

```
# Role: Your_Role_Name

## Profile

- Author: YZFly
- Version: 0.1
- Language: English
- Description: Role description

## Rules
1. Rule 1
2. Rule 2

## Workflow
1. Step 1
2. Step 2

## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>, you must greet the user.
```

Sources: [LangGPT/ChatGPT4.txt:82-132]()

### GPT-3.5 Implementation

GPT-3.5 requires adaptations to the prompt structure for optimal performance:

- Simplified format with numbered sections instead of Markdown headers
- Variables use double curly braces (`{{variable}}`) instead of angle brackets
- More explicit instructions with less complexity
- Available in both text and JSON formats

```
1.Expert: Your_Role_Name
2.Profile:
- Author: YZFly
- Version: 1.0
- Language: English
- Description: Role description
3.Skills:
- Skill 1
- Skill 2
```

Sources: [LangGPT/ChatGPT3.5.txt:1-11](), [LangGPT/ChatGPT35.json:1-54]()

### Claude Implementation

Claude implementation uses a modified Markdown structure:

- Maintains Markdown headers but with a flatter structure
- Includes explicit `OutputFormat` section not present in other implementations
- Different initialization format optimized for Claude's processing

```
# Role: Your_Role_Name
1. Rule 1
2. Rule 2

## Profile:
- Author: YZFly
- Version: 1.0
- Language: English
- Description: Role description

## Constrains:
1. Constraint 1
2. Constraint 2
```

Sources: [LangGPT/Claude2.txt:1-22]()

## Tools Integration

LangGPT supports integration with various platform-specific tools that extend the functionality of prompts. These tools are particularly well-supported in the GPT-4 implementation.

### Supported Tools

| Tool | Description | Platform Support |
|------|-------------|------------------|
| `browser` | Web browsing, search, and page interaction | GPT-4 (full), GPT-3.5 (limited) |
| `python` | Python code execution in Jupyter-like environment | GPT-4 (full), GPT-3.5 (limited) |
| `dalle` | Image generation based on text descriptions | GPT-4 (full), GPT-3.5 (limited) |

Sources: [README.md:167-186](), [LangGPT/ChatGPT4.txt:111-130]()

### Tool Implementation Example

```
## Tools

### browser
You have the tool `browser` with these functions:
- Issues a query to a search engine and displays the results.
- Opens the webpage with the given id, displaying it.
- Returns to the previous page and displays it.
- Scrolls up or down in the open webpage by the given amount.
- Opens the given URL and displays it.
- Stores a text span from an open webpage. Specifies a text span by a starting int `line_start` and an (inclusive) ending int `line_end`. To quote a single line, use `line_start` = `line_end`.
```

Sources: [README.md:167-175](), [LangGPT/ChatGPT4.txt:111-118]()

## Best Practices for Platform Integration

### GPT-4 Best Practices

- Use the complete Markdown-based Role template structure
- Leverage all advanced features including variables, commands, and reminders
- Utilize tools when needed for enhanced capabilities
- Start with GPT-4 for initial prompt development before adapting to other platforms

### GPT-3.5 Best Practices

- Use the simplified template structure (either text-based or JSON-based)
- Reduce complexity in instructions and keep prompts more straightforward
- Limit the use of advanced features that may not be well-supported
- Consider token limitations when designing prompts
- Test prompts thoroughly as performance can be variable

### Claude Best Practices

- Use the Claude-specific adaptation with its modified Markdown structure
- Include explicit formatting instructions in the `OutputFormat` section
- Be more explicit in instructions compared to GPT-4
- Avoid complex nested structures that might be misinterpreted

### General Integration Tips

1. **Platform Selection**: Choose the appropriate platform based on your use case, considering the trade-offs between performance and cost.

2. **Prompt Testing**: Test your prompts across multiple platforms to identify platform-specific issues.

3. **Graceful Degradation**: Design prompts that degrade gracefully on less capable platforms.

4. **Version Compatibility**: Be aware of platform version changes that might affect prompt performance.

5. **Token Management**: Consider the token limits of different platforms when designing complex prompts.

Sources: [README.md:74-76](), [README.md:158-165]()

## Platform-Specific Versions of LangGPT

LangGPT provides specialized versions optimized for different platforms through GPTs:

- [LangGPT GPTs](https://chat.openai.com/g/g-Apzuylaqk-langgpt) - Full version for GPT-4
- [LangGPT Helper for GPT-3.5](https://chat.openai.com/g/g-YKe3gmydD-promptgpt) - Optimized for GPT-3.5

These specialized versions include platform-specific optimizations to ensure the best possible performance on each platform.

Sources: [README.md:67-68]()

## Future Integration Plans

According to the development roadmap, future LangGPT releases aim to improve cross-platform integration with:

- Better support for JSON/YAML formats to facilitate programmatic development
- Enhanced prompt chain capabilities for multi-role and multi-platform scenarios
- Advanced features for newer LLM capabilities (longer context windows, better memory, etc.)

Sources: [README.md:316-324]()