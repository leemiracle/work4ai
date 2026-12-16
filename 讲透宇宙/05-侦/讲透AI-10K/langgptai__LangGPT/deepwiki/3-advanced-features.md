<!-- source: DeepWiki mcp.deepwiki.com · repo langgptai/LangGPT · page 3 Advanced Features · fetched 2026-11-19 -->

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

