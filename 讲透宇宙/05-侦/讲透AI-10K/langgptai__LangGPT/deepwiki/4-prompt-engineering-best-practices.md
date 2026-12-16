<!-- source: DeepWiki mcp.deepwiki.com · repo langgptai/LangGPT · page 4 Prompt Engineering Best Practices · fetched 2026-11-19 -->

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

