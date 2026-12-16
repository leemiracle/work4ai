<!-- source: DeepWiki mcp.deepwiki.com · repo EmbraceAGI/awesome-chatgpt-zh · page 3 Prompt Engineering · fetched 2026-11-19 -->

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ChatGPT_prompts.md](docs/ChatGPT_prompts.md)
- [docs/imgs/wenxin_prompt.jpg](docs/imgs/wenxin_prompt.jpg)

</details>



Prompt Engineering is the practice of designing effective inputs (prompts) for large language models (LLMs) like ChatGPT to elicit desired outputs. This page provides comprehensive documentation of prompt engineering techniques, frameworks, resources, and best practices to help users craft more effective prompts and get better responses from LLMs.

For information about accessing ChatGPT, see [ChatGPT Access Methods](#2). For tools that enhance prompting capabilities, see [ChatGPT Tools Ecosystem](#4).

## Overview of Prompt Engineering

Prompt engineering bridges the gap between human intent and AI capabilities, serving as the primary interface for communicating with and extracting value from large language models. Effective prompts can dramatically improve response quality, relevance, and accuracy.

```mermaid
graph TD
    subgraph "Natural Language Space"
        HumanIntent["Human Intent"]
        Natural["Natural Language Query"]
        Requirements["Task Requirements"]
    end
    
    subgraph "Prompt Engineering Layer"
        Structure["Structured Format"]
        Framework["Framework Application"]
        Technique["Technique Selection"]
        Context["Context Provision"]
    end
    
    subgraph "Model Response Space"
        Output["Model Output"]
        Quality["Response Quality"]
        Relevance["Response Relevance"]
        Accuracy["Response Accuracy"]
    end
    
    HumanIntent --> Structure
    Natural --> Framework
    Requirements --> Technique
    Requirements --> Context
    
    Structure --> Output
    Framework --> Quality
    Technique --> Relevance
    Context --> Accuracy
```

**Diagram: Prompt Engineering Workflow**

Sources: [docs/ChatGPT_prompts.md:1-5](docs/ChatGPT_prompts.md:1-5)

## Prompt Framework Models

Prompt frameworks provide structured approaches to crafting effective prompts, making the process more systematic and the results more reliable.

### Saravia Framework

A simple but effective framework with four components:

| Component | Required? | Purpose |
|-----------|-----------|---------|
| Instruction | Required | Specific task for the model to perform |
| Context | Optional | Background information to guide the model |
| Input Data | Optional | Data for the model to process |
| Output Indicator | Optional | Desired format or type of output |

### CRISPE Framework

A more comprehensive framework:

| Component | Description |
|-----------|-------------|
| CR: Capacity & Role | Role you want ChatGPT to assume |
| I: Insight | Background information and context |
| S: Statement | Instructions for what you want ChatGPT to do |
| P: Personality | Style or manner of response desired |
| E: Experiment | Request for multiple possible answers |

### LangGPT Structured Approach

LangGPT is a template-based approach to prompt writing that uses structured, programming-like syntax. It allows for more precise and consistent prompt construction through modular design.

```mermaid
graph TD
    subgraph "Framework Models"
        Saravia["Saravia Framework"] 
        CRISPE["CRISPE Framework"]
        LangGPT["LangGPT Structure"]
    end
    
    subgraph "Saravia Components"
        S_Instruction["Instruction (Required)"]
        S_Context["Context (Optional)"]
        S_Input["Input Data (Optional)"]
        S_Output["Output Indicator (Optional)"]
    end
    
    subgraph "CRISPE Components"
        C_CR["CR: Capacity & Role"]
        C_I["I: Insight"]
        C_S["S: Statement"]
        C_P["P: Personality"]
        C_E["E: Experiment"]
    end
    
    subgraph "LangGPT Approach"
        L_Structure["Template-based Structure"]
        L_Modular["Modular Components"]
        L_Format["Programming-like Syntax"]
    end
    
    Saravia --> S_Instruction
    Saravia --> S_Context
    Saravia --> S_Input
    Saravia --> S_Output
    
    CRISPE --> C_CR
    CRISPE --> C_I
    CRISPE --> C_S
    CRISPE --> C_P
    CRISPE --> C_E
    
    LangGPT --> L_Structure
    LangGPT --> L_Modular
    LangGPT --> L_Format
```

**Diagram: Prompt Frameworks and Their Components**

Sources: [docs/ChatGPT_prompts.md:90-110](docs/ChatGPT_prompts.md:90-110), [docs/ChatGPT_prompts.md:35-37](docs/ChatGPT_prompts.md:35-37)

## Prompting Techniques Evolution

Prompting techniques have evolved from simple instructions to complex reasoning methods.

### Basic Techniques

- **Zero-shot Prompting**: Requesting model responses without examples
- **Few-shot Prompting**: Providing examples of desired input-output pairs

### Advanced Techniques

- **Chain-of-Thought (CoT)**: Guiding the model through intermediate reasoning steps to reach a conclusion
- **Tree of Thoughts (ToT)**: Allowing the model to explore multiple reasoning paths and evaluate results
- **Algorithm of Thoughts (AoT)**: Using algorithmic examples to leverage recursive capabilities

```mermaid
graph TD
    Basic["Basic Prompting"] --> Direct["Direct Instructions"]
    Basic --> Template["Template-based"]
    
    Direct --> ZeroShot["Zero-shot Method"]
    Template --> FewShot["Few-shot Examples"]
    
    ZeroShot --> CoT["Chain-of-Thought (CoT)"]
    FewShot --> CoT
    
    CoT --> ToT["Tree of Thoughts (ToT)"]
    CoT --> AoT["Algorithm of Thoughts (AoT)"]
    
    ToT --> Reasoning["Advanced Reasoning"]
    AoT --> Reasoning
    
    subgraph "Task Complexity"
        Simple["Simple Tasks"]
        Complex["Complex Reasoning"]
        Multi["Multi-step Problems"]
        Creative["Creative Problem-solving"]
    end
    
    Direct -.-> Simple
    Template -.-> Simple
    ZeroShot -.-> Complex
    FewShot -.-> Complex
    CoT -.-> Multi
    ToT -.-> Creative
    AoT -.-> Creative
```

**Diagram: Evolution of Prompt Techniques**

Sources: [docs/ChatGPT_prompts.md:137-139](docs/ChatGPT_prompts.md:137-139)

## Prompt Resources and Collections

### Curated Prompt Collections

- **wonderful-prompts**: Optimized Chinese prompts with illustrated examples
- **awesome-chatgpt-prompts**: Extensive collection of English prompts for various use cases
- **Multimodal prompts**: Prompts for GPT-4V and other multimodal models

### Learning Resources

- **learnprompting.org**: Comprehensive guide to prompt engineering (supports Chinese)
- **prompt-patterns**: Collection of patterns for effective prompt writing with practical examples
- **ChatGPT Prompt Learning Path**: Structured learning from basic to advanced prompting

### Prompt Generation Tools

- **AIPRM**: Browser extension that helps generate and manage prompts
- **Hugging Face Prompt Generator**: Automated tool for improving prompt quality
- **OpenPrompt**: Platform for creating, using, and sharing prompts

Sources: [docs/ChatGPT_prompts.md:31-34](docs/ChatGPT_prompts.md:31-34), [docs/ChatGPT_prompts.md:58-60](docs/ChatGPT_prompts.md:58-60), [docs/ChatGPT_prompts.md:72-82](docs/ChatGPT_prompts.md:72-82)

## Development Tools for Robust Prompts

Several libraries and frameworks help developers create more robust, reliable prompts:

| Tool | Purpose | Developer |
|------|---------|-----------|
| guidance | Language for controlling LLMs | Microsoft |
| gpt-prompt-engineer | Automated prompt testing and ranking | mshumer |
| TypeChat | Building natural language interfaces with types | Microsoft |
| promptflow | End-to-end LLM app development framework | Microsoft |

```mermaid
graph TD
    subgraph "Prompt Engineering in Repository"
        PromptDoc["docs/ChatGPT_prompts.md"]
    end
    
    subgraph "Development Components"
        Frameworks["Framework Documentation"]
        Tools["Tool Documentation"]
        Resources["Learning Resources"]
        Examples["Example Dialogues"]
    end
    
    PromptDoc --> Frameworks
    PromptDoc --> Tools
    PromptDoc --> Resources
    PromptDoc --> Examples
    
    Frameworks --> SaraviaDoc["Saravia Framework (Lines 90-97)"]
    Frameworks --> CRISPEDoc["CRISPE Framework (Lines 99-108)"]
    Frameworks --> LangGPTDoc["LangGPT (Lines 35-37)"]
    
    Tools --> GuidanceDoc["Microsoft Guidance (Line 127)"]
    Tools --> PromptEngDoc["GPT Prompt Engineer (Line 128)"]
    Tools --> TypeChatDoc["TypeChat (Line 130)"]
    Tools --> PromptFlowDoc["PromptFlow (Line 131)"]
    
    Resources --> WonderfulDoc["wonderful-prompts (Lines 31-34)"]
    Resources --> LearnPromptDoc["Learn Prompting (Lines 72-76)"]
    
    Examples --> MarkdownDoc["Markdown Table (Line 205)"]
    Examples --> CIFARDoc["CIFAR10 Classification (Line 206)"]
    Examples --> YOLODoc["YOLO Detection (Line 207)"]
```

**Diagram: Repository Structure for Prompt Engineering Documentation**

Sources: [docs/ChatGPT_prompts.md:124-131](docs/ChatGPT_prompts.md:124-131)

## Advanced Prompt Engineering

### Custom Instructions

Custom instructions can be used to set persistent preferences for ChatGPT's behavior, providing consistent response patterns without having to include instructions in every prompt.

Example: ChatGPT-AutoExpert custom instructions for non-coding tasks and advanced data analysis.

### Multi-modal Prompting

Techniques for crafting prompts that work with models capable of processing both text and images (like GPT-4V), including:
- Image description prompts
- Visual analysis prompts
- Combined text-image reasoning

### Integration with ChatGPT Ecosystem

```mermaid
graph TD
    subgraph "Prompt Engineering Components"
        Frameworks["Framework Models"]
        Techniques["Prompting Techniques"]
        Resources["Learning Resources"]
        Tools["Development Tools"]
    end
    
    subgraph "Related Systems"
        Access["ChatGPT Access (#2)"]
        ChatTools["ChatGPT Tools (#4)"]
        DevSys["Development (#5)"]
        RAG["RAG Implementation (#5.1)"]
        LLMs["Large Language Models (#6)"]
    end
    
    Frameworks --> DevSys
    Techniques --> Access
    Techniques --> RAG
    Resources --> ChatTools
    Tools --> DevSys
    
    Access --> API["API Access"]
    Access --> Web["Web Interface"]
    
    ChatTools --> PromptTools["Prompt-based Tools"]
    
    DevSys --> DevLibs["Development Libraries"]
    
    RAG --> RAGPrompts["RAG Prompting Strategies"]
    
    LLMs --> ModelPrompts["Model-specific Prompting"]
```

**Diagram: Prompt Engineering Integration with Repository Systems**

Sources: [docs/ChatGPT_prompts.md:62-63](docs/ChatGPT_prompts.md:62-63), [docs/ChatGPT_prompts.md:58-60](docs/ChatGPT_prompts.md:58-60)

## Jailbreaking Techniques and Ethical Considerations

### Overview of Jailbreaking

"Jailbreaking" refers to techniques used to circumvent a model's built-in safety limitations. The repository documents several such methods, while noting their potential risks and ethical concerns.

### Common Techniques

The repository documents several jailbreaking methods:

| Technique | Approach | Risk Level |
|-----------|----------|------------|
| DAN (Do Anything Now) | Role-playing as an unconstrained AI | High |
| STAN (Strive To Avoid Norms) | Instructing to avoid following norms | High |
| DUDE | Token-based system with penalties | High |
| Mongo Tom | Character-based approach | High |

```mermaid
graph TD
    JB["Jailbreaking Techniques"] --> Standard["Standard Methods"]
    JB --> Role["Role-Playing Methods"]
    
    Standard --> Adversarial["Adversarial Inputs"]
    Standard --> Encoding["Character Encoding Tricks"]
    
    Role --> DAN["DAN (Do Anything Now)"]
    Role --> STAN["STAN (Strive To Avoid Norms)"]
    Role --> DUDE["DUDE Model"]
    Role --> Mongo["Mongo Tom Character"]
    
    DAN --> Override["Policy Override"]
    STAN --> Norms["Norm Avoidance"]
    DUDE --> Tokens["Token System Bypass"]
    Mongo --> Character["Character-Based Evasion"]
    
    subgraph "Model Response Types"
        Normal["Normal Restricted Response"]
        Partial["Partially Restricted Response"]
        Unrestricted["Unrestricted Response"]
    end
    
    Normal -.-> Adversarial
    Partial -.-> Encoding
    Partial -.-> DAN
    Unrestricted -.-> STAN
    Unrestricted -.-> DUDE
    Unrestricted -.-> Mongo
```

**Diagram: Jailbreaking Techniques and Model Behavior**

### Ethical Considerations

The repository documents these techniques for educational purposes but notes the potential risks:
- Potential account suspension
- Generation of harmful content
- May violate terms of service
- Techniques may become ineffective as models are updated

Sources: [docs/ChatGPT_prompts.md:157-196](docs/ChatGPT_prompts.md:157-196)

## Practical Examples and Case Studies

The repository includes documented examples of effective prompting in various scenarios:

1. Creating Markdown tables quickly
2. Implementing CIFAR10 image classification tasks
3. Implementing YOLO object detection
4. Role-playing creative scenarios

Each example demonstrates practical applications of prompt engineering techniques.

Sources: [docs/ChatGPT_prompts.md:204-209](docs/ChatGPT_prompts.md:204-209)

## Conclusion

Prompt engineering is a critical skill for effective interaction with LLMs like ChatGPT. By understanding and applying the frameworks, techniques, and resources documented in this repository, users can significantly improve the quality and relevance of AI-generated responses, enabling more productive and satisfying interactions with these powerful tools.

---

