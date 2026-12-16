<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · extra page Prompt Engineering · fetched 2026-11-19 -->

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L1/Prompt/README.md](docs/L1/Prompt/README.md)
- [docs/L1/Prompt/book.md](docs/L1/Prompt/book.md)
- [docs/L1/Prompt/practice.md](docs/L1/Prompt/practice.md)
- [docs/L1/Prompt/tasks.md](docs/L1/Prompt/tasks.md)

</details>



## Purpose and Scope

This document introduces prompt engineering techniques for large language models (LLMs), with a focus on structured approaches including LangGPT and other frameworks. It covers fundamental prompt design principles, optimization strategies, and practical applications to enhance model responses for various use cases. The content is designed for users looking to craft more effective prompts for AI systems like InternLM.

For practical implementation of these techniques in retrieval-augmented generation systems, see [LlamaIndex RAG Implementation](#2.2.2). For fine-tuning techniques that go beyond prompting, see [XTuner Fine-tuning](#2.2.3).

Sources: [docs/L1/Prompt/README.md:1-16]()

## What is a Prompt?

A prompt is an input used to guide generative AI models (like large language models) in producing desired content, whether text, images, or other formats. Prompts typically include keywords, phrases, or specific instructions that help direct model output toward a particular topic, style, or format.

Prompts can range from simple queries to complex instructions containing context, examples, and detailed requirements. For instance, a simple prompt might be "What is artificial intelligence?", while a more sophisticated one could include role specifications, formatting requirements, and specific constraints for the generated content.

Sources: [docs/L1/Prompt/README.md:9-15]()

## What is Prompt Engineering?

Prompt engineering is the technique of designing and refining inputs to improve model performance or control output results. It's based on the principle of "next token prediction" - how language models process input text features to predict subsequent text.

```mermaid
flowchart LR
    A["User Input"] --> B["Process Text Features"]
    B --> C["Predict Next Token"]
    C --> D["Generate Response"]
    D --> C
```
**Diagram: Basic Next Token Prediction Flow**

The fundamental principles of prompt engineering include:
- Clear instructions
- Providing reference content
- Breaking complex tasks into subtasks
- Giving the model "thinking time" (showing work)
- Using external tools
- Systematic testing of variations

Sources: [docs/L1/Prompt/README.md:19-36]()

## Prompt Design Frameworks

Several frameworks have been developed to standardize prompt creation and improve effectiveness. These structured approaches help ensure prompts contain all necessary elements for optimal AI responses.

### CRISPE Framework

The CRISPE framework consists of five key components:

```mermaid
graph TD
    CRISPE["CRISPE Framework"] --> C["C: Capacity and Role
    Define the AI's role"]
    CRISPE --> R["R: Insight
    Provide context/background"]
    CRISPE --> I["I: Statement
    What you want the AI to do"]
    CRISPE --> S["S: Personality
    Desired style or approach"]
    CRISPE --> E["E: Experiment
    Request multiple answers"]
```
**Diagram: CRISPE Framework Components**

Sources: [docs/L1/Prompt/README.md:79-92]()

### CO-STAR Framework

The CO-STAR framework organizes prompts into six distinct elements:

```mermaid
graph TD
    COSTAR["CO-STAR Framework"] --> C["C: Context
    Task background information"]
    COSTAR --> O["O: Objective
    Define the LLM's task"]
    COSTAR --> S["S: Style
    Desired writing style"]
    COSTAR --> T["T: Tone
    Emotional basis for replies"]
    COSTAR --> A["A: Audience
    Target audience for response"]
    COSTAR --> R["R: Response
    Specify response format"]
```
**Diagram: CO-STAR Framework Components**

Sources: [docs/L1/Prompt/README.md:93-137]()

## LangGPT: Structured Prompt Engineering

LangGPT (Language For GPT-like LLMs) is a methodology for creating high-quality structured prompts. It provides a modular, standardized approach to prompt design based on role-based structure.

### LangGPT Structure

```mermaid
graph TD
    subgraph "LangGPT Framework"
        root["Prompt"] --> modules["Modules"]
        modules --> elements["Internal Elements"]
        
        elements --> valueType["Value-type Elements
        Descriptive information"]
        elements --> methodType["Method-type Elements
        Required actions"]
    end
    
    subgraph "Common Modules"
        modules2["Module Examples"] --> role["Role"]
        modules2 --> profile["Profile"]
        modules2 --> skills["Skills"]
        modules2 --> rules["Rules"]
        modules2 --> workflow["Workflow"]
        modules2 --> initialization["Initialization"]
    end
```
**Diagram: LangGPT Structured Framework**

LangGPT draws inspiration from object-oriented programming design, organizing prompts into a two-tier structure: modules and internal elements. Modules represent aspects like background information, constraints, or guidance for the LLM, while internal elements are the specific components within each module.

Sources: [docs/L1/Prompt/README.md:139-146]() [docs/L1/Prompt/README.md:147-189]()

### Key Writing Techniques

1. **Constructing Global Chain of Thought**: Design your prompt template with logical flow, such as:
   > Role → Profile → Skills → Rules → Workflow → Initialization → Actual use

2. **Maintaining Context Semantic Consistency**: Ensure both format and content consistency throughout the prompt, avoiding mixed use of formatting elements or semantic contradictions.

3. **Integrating Other Prompt Techniques**: LangGPT can incorporate methods like:
   - Detail method (providing clear, specific instructions)
   - Decomposition method (breaking complex tasks into subtasks)
   - Memory method (ensuring the model remembers its task)
   - Explanation method (having the model explain reasoning)
   - Voting method (generating multiple results and choosing the best)
   - Example method (providing input-output examples)

Sources: [docs/L1/Prompt/README.md:151-189]()

### Common LangGPT Modules

LangGPT offers flexibility to use modules based on specific needs. Here are some commonly used modules arranged alphabetically:

| Module | Purpose |
|--------|---------|
| Attention | Key points to emphasize |
| Background | Context and need identification |
| Constraints | Limitations and boundaries |
| Command | Define specific LLM instructions |
| Definition | Define key terms |
| Example | Few-shot examples |
| Goal | Objectives to achieve |
| Output Format | Specify response format |
| Role | Model's character or identity |
| Skills | Abilities the model should demonstrate |
| Tone | Style and approach for responses |
| Workflow | Process steps to follow |

Sources: [docs/L1/Prompt/README.md:191-225]()

## Practical Applications

### Automated LangGPT Prompt Generation

You can use a meta-prompt to guide InternLM in creating structured prompts:

```
You are a prompt expert, designing high-quality (clear and accurate) prompts for large language models based on user input.
- Skills:
- 📊 Analysis, writing, coding
- 🚀 Automation of tasks
- ✍ Following prompt engineering best practices
# Output requirements:
- Structured output
- Provide detailed, accurate, and in-depth content
# 📝 Prompt template:
```

Sources: [docs/L1/Prompt/README.md:237-267]()

### Social Media Content Creator

A practical example of structured prompts is a social media content creator specialized for platforms like Xiaohongshu:

```mermaid
graph TD
    XHS["Xiaohongshu Content Creator Prompt"] --> role["Role Definition:
    Xiaohongshu content expert"]
    
    XHS --> title["Title Creation Skills:
    - Punctuation techniques
    - Challenge/suspense creation
    - Current trends integration
    - Outcome specification
    - Emoji usage"]
    
    XHS --> content["Content Creation Skills: 
    - Opening techniques
    - Authentic friendly tone
    - Logical structure
    - Visual formatting"]
    
    XHS --> output["Output Requirements:
    - Multiple title options
    - Matching content
    - Platform-specific formatting"]
```
**Diagram: Social Media Content Creator Prompt Structure**

Sources: [docs/L1/Prompt/README.md:276-324]()

### Book Writing Application

A more complex application demonstrates how multiple prompts can be chained together in a complete system:

```mermaid
flowchart TD
    A["User Input: Book Theme"] --> B["Title Generator Prompt"]
    B --> C["Book Title & Introduction"]
    C --> D["Outline Generator Prompt"]
    D --> E["Chapter Outline"]
    
    subgraph "Parallel Processing"
        E --> F1["Chapter Writer Prompt (Ch.1)"]
        E --> F2["Chapter Writer Prompt (Ch.2)"]
        E --> F3["Chapter Writer Prompt (Ch.3)"]
        E --> F4["Chapter Writer Prompt (Ch.n)"]
    end
    
    F1 --> G["Final Book Content"]
    F2 --> G
    F3 --> G
    F4 --> G
```
**Diagram: Book Writing System Prompt Chain**

This application breaks down book writing into distinct stages:
1. Title generation
2. Outline creation
3. Chapter writing

Each stage uses a specialized prompt optimized for its specific task, demonstrating the divide-and-conquer approach to complex tasks.

Sources: [docs/L1/Prompt/README.md:331-345]() [docs/L1/Prompt/practice.md:1-188]()

## Implementation Example: Book Writer System

The BookWriter class in the repository shows how to implement prompt-based applications:

```mermaid
classDiagram
    class BookWriter {
        +API_KEY: string
        +BASE_URL: string
        +MODEL_NAME: string
        +assistant: Assistant
        +create_assistant(model_name, api_key, base_url, system_prompt)
        +generate_title_and_intro(book_theme, prompt_file)
        +generate_outline(book_theme, book_title_and_intro, prompt_file)
        +generate_chapter(book_content, chapter_intro, prompt_file)
        +generate_book(custom_theme, save_file)
    }
```
**Diagram: BookWriter Class Structure**

The system uses three key prompt templates:
1. `title_writer.txt` - Generates book title and introduction
2. `outline_writer.txt` - Creates chapter outline
3. `chapter_writer.txt` - Produces detailed chapter content

Each prompt is designed for its specific task within the larger workflow, and the application orchestrates the process through sequential and parallel API calls.

Sources: [docs/L1/Prompt/practice.md:190-404]()

## Practical Exercises

The course provides structured exercises to practice prompt engineering skills:

### Basic Task
- Design a prompt that correctly answers how many 'r' letters are in the word "strawberry"
- This challenges students to overcome LLMs' occasional difficulties with specific letter counting

### Advanced Task
- Create LangGPT-formatted prompts for applications like:
  - Official document assistants
  - Business email communication
  - Character role-playing
  - Personality tests
  - Script writing
  - Science fiction generators

The advanced tasks require demonstrating improved performance over baseline responses, showcasing better creative writing, more accurate answers, or improved process adherence.

Sources: [docs/L1/Prompt/tasks.md:1-37]()

## Conclusion

Prompt engineering is a powerful skill that enables more effective interaction with large language models. By employing structured frameworks like LangGPT, users can design prompts that consistently produce higher quality outputs across a wide range of applications.

The combination of clear principles, modular structure, and practical application makes prompt engineering accessible to users of all technical backgrounds. Whether creating a simple assistant or developing complex applications, these techniques serve as the foundation for successful AI interactions.

Key takeaways:
- Structure your prompts logically with clear roles and instructions
- Maintain semantic consistency throughout your prompts
- Integrate multiple prompt techniques for complex tasks
- Test and refine prompts systematically
- Use the modular approach to create reusable prompt components

Sources: [docs/L1/Prompt/README.md:335-346]()

---

