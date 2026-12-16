<!-- source: DeepWiki mcp.deepwiki.com · repo dair-ai/Prompt-Engineering-Guide · page 3 Prompt Engineering Basics · fetched 2026-11-19 -->

# Prompt Engineering Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [guides/README.md](guides/README.md)
- [guides/prompts-advanced-usage.md](guides/prompts-advanced-usage.md)
- [guides/prompts-adversarial.md](guides/prompts-adversarial.md)
- [guides/prompts-applications.md](guides/prompts-applications.md)
- [guides/prompts-basic-usage.md](guides/prompts-basic-usage.md)
- [guides/prompts-intro.md](guides/prompts-intro.md)
- [guides/prompts-reliability.md](guides/prompts-reliability.md)
- [img/active-prompt.png](img/active-prompt.png)
- [img/ape-zero-shot-cot.png](img/ape-zero-shot-cot.png)
- [img/dsp.jpeg](img/dsp.jpeg)
- [notebooks/pe-chatgpt-adversarial.ipynb](notebooks/pe-chatgpt-adversarial.ipynb)
- [notebooks/pe-pal.ipynb](notebooks/pe-pal.ipynb)
- [pages/index.en.mdx](pages/index.en.mdx)
- [pages/introduction/basics.en.mdx](pages/introduction/basics.en.mdx)
- [pages/introduction/elements.en.mdx](pages/introduction/elements.en.mdx)
- [pages/introduction/settings.en.mdx](pages/introduction/settings.en.mdx)
- [pages/introduction/tips.en.mdx](pages/introduction/tips.en.mdx)
- [pages/techniques/cot.en.mdx](pages/techniques/cot.en.mdx)
- [pages/techniques/fewshot.en.mdx](pages/techniques/fewshot.en.mdx)
- [pages/techniques/prompt_chaining.en.mdx](pages/techniques/prompt_chaining.en.mdx)
- [pages/techniques/rag.en.mdx](pages/techniques/rag.en.mdx)
- [pages/techniques/react.en.mdx](pages/techniques/react.en.mdx)
- [pages/techniques/zeroshot.en.mdx](pages/techniques/zeroshot.en.mdx)

</details>



## Purpose and Scope

This page covers the foundational concepts of prompt engineering: what prompts are, their structural elements, configurable LLM parameters, formatting patterns, and general design principles. This material serves as prerequisite knowledge for understanding advanced prompting techniques.

For advanced techniques like Chain-of-Thought, ReAct, and RAG, see [Prompting Techniques](#4). For specific model guides (GPT-4, ChatGPT, LLaMA), see [LLM Models Documentation](#6). For practical applications and use cases, see [Applications and Use Cases](#5).

---

## What is a Prompt?

A prompt is the input text provided to a language model to elicit a desired response. The quality and structure of the prompt directly influence the model's output quality. Modern LLMs like `gpt-3.5-turbo` and `gpt-4` are trained on large datasets and instruction-tuned to follow natural language directives.

### Basic Prompting Flow

```mermaid
graph LR
    UserInput["User Input<br/>(Question/Task)"]
    PromptConstruction["Prompt Construction<br/>Elements + Formatting"]
    LLMProcessing["LLM Processing<br/>Model: gpt-3.5-turbo<br/>Settings Applied"]
    ModelOutput["Model Output<br/>Generated Response"]
    
    UserInput --> PromptConstruction
    PromptConstruction --> LLMProcessing
    LLMProcessing --> ModelOutput
```

**Sources:** [pages/introduction/basics.en.mdx:8-40](), [guides/prompts-intro.md:18-58]()

---

## Prompt Elements

Every prompt can contain up to four distinct components, though not all are required for every task:

| Element | Purpose | Required |
|---------|---------|----------|
| **Instruction** | Specific task or command for the model | Optional |
| **Context** | External information to guide better responses | Optional |
| **Input Data** | The actual question or data to process | Usually Required |
| **Output Indicator** | Expected format or type of output | Optional |

### Prompt Anatomy Diagram

```mermaid
graph TB
    Prompt["Complete Prompt"]
    
    Instruction["Instruction<br/>'Classify the text into<br/>neutral, negative, or positive'"]
    Context["Context<br/>(examples, background info)"]
    InputData["Input Data<br/>'I think the food was okay.'"]
    OutputIndicator["Output Indicator<br/>'Sentiment:'"]
    
    Prompt --> Instruction
    Prompt --> Context
    Prompt --> InputData
    Prompt --> OutputIndicator
    
    style Instruction fill:#f9f9f9
    style Context fill:#f9f9f9
    style InputData fill:#f9f9f9
    style OutputIndicator fill:#f9f9f9
```

### Example: Text Classification Prompt

```
Classify the text into neutral, negative, or positive

Text: I think the food was okay.

Sentiment:
```

In this example:
- **Instruction**: "Classify the text into neutral, negative, or positive"
- **Input Data**: "I think the food was okay."
- **Output Indicator**: "Sentiment:"
- **Context**: None (could add examples here)

**Sources:** [pages/introduction/elements.en.mdx:8-36](), [guides/prompts-intro.md:139-154]()

---

## LLM Settings and Parameters

When interacting with LLMs via APIs, configurable parameters control output characteristics. These settings are typically passed when calling model endpoints like `openai.ChatCompletion.create()` or `openai.Completion.create()`.

### Core Parameters

| Parameter | Type | Effect | Typical Range |
|-----------|------|--------|---------------|
| `temperature` | float | Controls randomness/determinism | 0.0 - 2.0 |
| `top_p` | float | Nucleus sampling threshold | 0.0 - 1.0 |
| `max_length` | int | Maximum tokens to generate | Model-dependent |
| `stop_sequences` | list[str] | Strings that halt generation | N/A |
| `frequency_penalty` | float | Penalizes token repetition by frequency | -2.0 - 2.0 |
| `presence_penalty` | float | Penalizes token repetition uniformly | -2.0 - 2.0 |

### Temperature Behavior

```mermaid
graph LR
    subgraph Low["temperature=0.0"]
        L1["Deterministic<br/>Always picks highest<br/>probability token"]
    end
    
    subgraph Medium["temperature=0.7"]
        M1["Balanced<br/>Some randomness<br/>while staying coherent"]
    end
    
    subgraph High["temperature=1.5+"]
        H1["Creative/Random<br/>Explores lower<br/>probability options"]
    end
    
    Low -->|"Fact-based QA<br/>Code generation"| UseCase1["Use Cases"]
    Medium -->|"General conversation<br/>Content writing"| UseCase1
    High -->|"Creative writing<br/>Brainstorming"| UseCase1
```

### Top P (Nucleus Sampling)

- `top_p=0.1`: Only consider tokens in top 10% probability mass → Focused outputs
- `top_p=0.9`: Consider tokens in top 90% probability mass → Diverse outputs
- **Recommendation**: Alter `temperature` OR `top_p`, not both simultaneously

### Penalty Parameters

**Frequency Penalty**: Reduces likelihood of tokens proportional to their frequency in the response.
- Higher values (e.g., 2.0) → Stronger avoidance of repetition
- Use for avoiding word/phrase repetition

**Presence Penalty**: Applies uniform penalty to any token that has appeared.
- Higher values → Model more likely to introduce new topics/concepts
- Use for encouraging topical diversity

**Sources:** [pages/introduction/settings.en.mdx:12-28](), [guides/prompts-intro.md:60-70]()

---

## Prompt Formatting Patterns

### Zero-Shot Prompting

The model receives no examples, only instructions. Modern LLMs like `gpt-3.5-turbo` and `gpt-4` are trained to handle zero-shot tasks effectively.

**Format:**
```
<Question>?
```

or

```
Q: <Question>?
A: 
```

**Example:**
```
Classify the text into neutral, negative or positive.

Text: I think the vacation is okay.
Sentiment:
```

**Output:** `Neutral`

### Few-Shot Prompting

Provides demonstrations (exemplars) to guide the model toward desired behavior through in-context learning.

**Format:**
```
<Question>?
<Answer>

<Question>?
<Answer>

<Question>?
<Answer>

<Question>?
```

**Example:**
```
A "whatpu" is a small, furry animal native to Tanzania. An example of a sentence that uses
the word whatpu is:
We were traveling in Africa and we saw these very cute whatpus.

To do a "farduddle" means to jump up and down really fast. An example of a sentence that uses
the word farduddle is:
```

**Output:** `When we won the game, we all started to farduddle in celebration.`

### Prompting Pattern Decision Flow

```mermaid
graph TD
    Task["New Task"]
    ZeroShot["Try Zero-Shot<br/>No examples needed"]
    Works{"Works<br/>Well?"}
    FewShot["Add Few-Shot Examples<br/>2-5 demonstrations"]
    StillWorks{"Works<br/>Well?"}
    Advanced["Use Advanced Techniques<br/>CoT, ReAct, RAG"]
    Done["Done"]
    
    Task --> ZeroShot
    ZeroShot --> Works
    Works -->|Yes| Done
    Works -->|No| FewShot
    FewShot --> StillWorks
    StillWorks -->|Yes| Done
    StillWorks -->|No| Advanced
    Advanced --> Done
```

**Key Findings from Research:**

According to [Min et al. (2022)](https://arxiv.org/abs/2202.12837):
- Label space and input text distribution in demonstrations matter significantly
- Format consistency is crucial, even with random labels
- Random labels from true distribution outperform uniform distribution

**Sources:** [pages/introduction/basics.en.mdx:62-146](), [pages/techniques/zeroshot.en.mdx:12-32](), [pages/techniques/fewshot.en.mdx:11-37]()

---

## General Design Principles

### 1. Start Simple and Iterate

Begin with minimal prompts and incrementally add elements:

```
Initial: "The sky is"
Improved: "Complete the sentence: The sky is"
```

For complex tasks, decompose into simpler subtasks before building up complexity.

### 2. Be Specific and Detailed

**Vague:**
```
Explain the concept of prompt engineering. Keep the explanation short, only a few sentences, 
and don't be too descriptive.
```

**Specific:**
```
Use 2-3 sentences to explain the concept of prompt engineering to a high school student.
```

### 3. Use Clear Instructions and Separators

Place instructions at the beginning, use clear separators like `###`:

```
### Instruction ###
Translate the text below to Spanish:

Text: "hello!"
```

### 4. Focus on What TO Do (Not What NOT To Do)

**Problematic:**
```
The following is an agent that recommends movies to a customer. DO NOT ASK FOR INTERESTS. 
DO NOT ASK FOR PERSONAL INFORMATION.

Customer: Please recommend a movie based on my interests.
Agent:
```

**Better:**
```
The following is an agent that recommends movies to a customer. The agent is responsible to 
recommend a movie from the top global trending movies. It should refrain from asking users 
for their preferences and avoid asking for personal information. If the agent doesn't have 
a movie to recommend, it should respond "Sorry, couldn't find a movie to recommend today.".

Customer: Please recommend a movie based on my interests.
Agent:
```

### 5. Provide Desired Output Format

When extracting information, specify the exact format:

```
Extract the name of places in the following text.

Desired format:
Place: <comma_separated_list_of_places>

Input: "Although these developments are encouraging to researchers..."
```

**Output:** `Place: Champalimaud Centre for the Unknown, Lisbon`

**Sources:** [pages/introduction/tips.en.mdx:14-116](), [guides/prompts-intro.md:156-263]()

---

## Common Task Patterns

### Task-Specific Prompting Patterns

```mermaid
graph TB
    Tasks["Common Tasks"]
    
    Classification["Text Classification<br/>examples/*.mdx"]
    Summarization["Summarization<br/>guides/prompts-basic-usage.md:21-53"]
    Extraction["Information Extraction<br/>guides/prompts-basic-usage.md:55-78"]
    QA["Question Answering<br/>guides/prompts-basic-usage.md:80-101"]
    Code["Code Generation<br/>guides/prompts-basic-usage.md:200-239"]
    Reasoning["Reasoning Tasks<br/>guides/prompts-basic-usage.md:242-288"]
    
    Tasks --> Classification
    Tasks --> Summarization
    Tasks --> Extraction
    Tasks --> QA
    Tasks --> Code
    Tasks --> Reasoning
    
    Classification --> ClassFormat["Format: Input + Label<br/>Few-shot works well"]
    Summarization --> SumFormat["Format: Text + Instruction<br/>'Explain in one sentence'"]
    Extraction --> ExtFormat["Format: Text + Extraction Target<br/>Specify output format"]
    QA --> QAFormat["Format: Context + Question<br/>'Answer based on context'"]
    Code --> CodeFormat["Format: Comment or Natural Language<br/>Model infers language"]
    Reasoning --> ReasonFormat["May need CoT or examples<br/>Break down steps"]
```

### Example: Information Extraction

```
Author-contribution statements and acknowledgements in research papers should state clearly 
and specifically whether, and to what extent, the authors used AI technologies such as ChatGPT 
in the preparation of their manuscript and analysis.

Mention the large language model based product mentioned in the paragraph above:
```

**Output:** `The large language model based product mentioned in the paragraph above is ChatGPT.`

### Example: Code Generation

```
/*
Ask the user for their name and say "Hello"
*/
```

**Output:**
```javascript
let name = prompt("What is your name?");
console.log(`Hello, ${name}!`);
```

**Sources:** [guides/prompts-basic-usage.md:21-288](), [pages/introduction/basics.en.mdx:131-145]()

---

## Message Roles in Chat Models

For chat-based models (`gpt-3.5-turbo`, `gpt-4`), prompts are structured with roles:

| Role | Purpose | Usage |
|------|---------|-------|
| `system` | Sets overall assistant behavior | Optional but recommended |
| `user` | User messages and queries | Required |
| `assistant` | Model responses or example responses | For demonstrations |

### API Structure

The `openai.ChatCompletion.create()` method expects messages in this format:

```python
messages=[
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What is prompt engineering?"}
]
```

This structure differs from completion models like `text-davinci-003`, which accept a single prompt string via `openai.Completion.create()`.

**Sources:** [pages/introduction/basics.en.mdx:38](), [notebooks/pe-chatgpt-adversarial.ipynb:182-190]()

---

## Implementation in the Codebase

### Content Organization

The basics content is organized across MDX files in the repository:

```mermaid
graph TB
    Introduction["Introduction Section<br/>pages/introduction/"]
    
    Basics["basics.en.mdx<br/>Core prompting concepts"]
    Settings["settings.en.mdx<br/>LLM parameters"]
    Elements["elements.en.mdx<br/>Prompt components"]
    Tips["tips.en.mdx<br/>Design principles"]
    
    Introduction --> Basics
    Introduction --> Settings
    Introduction --> Elements
    Introduction --> Tips
    
    Basics -.links to.-> Settings
    Basics -.links to.-> Elements
    Basics -.links to.-> Tips
    
    Components["Custom Components<br/>components/CourseCard.tsx"]
    Basics -.uses.-> Components
```

### Internationalization

Each basics page has localized versions following the pattern `*.{lang}.mdx`:
- English: `basics.en.mdx`
- Chinese: `basics.zh.mdx`
- Korean: `basics.kr.mdx`
- Japanese: `basics.jp.mdx`
- (11 languages total)

### Related Notebooks

Jupyter notebooks demonstrate practical implementation:

- [notebooks/pe-lecture.ipynb](): Comprehensive prompt engineering lecture with `openai` and `LangChain` examples
- [notebooks/pe-chatgpt-intro.ipynb](): ChatGPT-specific prompting patterns
- [notebooks/pe-chatgpt-adversarial.ipynb:74-90](): Defense mechanisms using instruction-based protection

**Sources:** [pages/introduction/basics.en.mdx:1-176](), [pages/introduction/settings.en.mdx:1-60](), [pages/introduction/elements.en.mdx:1-68](), [guides/prompts-basic-usage.md:294-299]()

---

## Key Takeaways

1. **Prompts contain four optional elements**: instruction, context, input data, output indicator
2. **Parameters control output characteristics**: `temperature` for randomness, `top_p` for diversity, penalties for repetition
3. **Formatting patterns matter**: Zero-shot for capable models, few-shot for complex tasks
4. **Design principles**: Be specific, start simple, iterate, focus on desired behavior
5. **Modern LLMs** like `gpt-3.5-turbo` are instruction-tuned and handle diverse tasks zero-shot

For complex reasoning tasks that require step-by-step thinking, proceed to [Chain-of-Thought Prompting](#4.2). For tasks requiring external knowledge, see [RAG](#4.7). For interactive tool use, see [ReAct Framework](#4.5).

**Sources:** [README.md:7-8](), [pages/index.en.mdx:5-10](), [guides/prompts-intro.md:1-5]()

---

