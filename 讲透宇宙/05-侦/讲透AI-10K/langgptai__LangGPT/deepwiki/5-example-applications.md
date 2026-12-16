<!-- source: DeepWiki mcp.deepwiki.com · repo langgptai/LangGPT · page 5 Example Applications · fetched 2026-11-19 -->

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

