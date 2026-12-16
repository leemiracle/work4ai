<!-- source: DeepWiki mcp.deepwiki.com · repo langgptai/LangGPT · page 2 Role Template Structure · fetched 2026-11-19 -->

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

