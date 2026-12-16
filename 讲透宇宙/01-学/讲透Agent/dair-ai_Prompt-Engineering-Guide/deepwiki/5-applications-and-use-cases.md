<!-- source: DeepWiki mcp.deepwiki.com · repo dair-ai/Prompt-Engineering-Guide · page 5 Applications and Use Cases · fetched 2026-11-13 -->

# Applications and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guides/prompts-chatgpt.md](guides/prompts-chatgpt.md)
- [img/chatgpt-1.png](img/chatgpt-1.png)
- [img/chatgpt-classic.png](img/chatgpt-classic.png)
- [img/pal.png](img/pal.png)
- [img/react.png](img/react.png)
- [lecture/Prompt-Engineering-Lecture-Elvis.pdf](lecture/Prompt-Engineering-Lecture-Elvis.pdf)
- [notebooks/gemini-context-caching.ipynb](notebooks/gemini-context-caching.ipynb)
- [notebooks/pe-chatgpt-intro.ipynb](notebooks/pe-chatgpt-intro.ipynb)
- [notebooks/pe-chatgpt-langchain.ipynb](notebooks/pe-chatgpt-langchain.ipynb)
- [notebooks/pe-function-calling.ipynb](notebooks/pe-function-calling.ipynb)
- [notebooks/pe-lecture.ipynb](notebooks/pe-lecture.ipynb)
- [notebooks/pe-rag.ipynb](notebooks/pe-rag.ipynb)
- [pages/applications.en.mdx](pages/applications.en.mdx)
- [pages/applications/_meta.en.json](pages/applications/_meta.en.json)
- [pages/applications/context-caching.en.mdx](pages/applications/context-caching.en.mdx)
- [pages/applications/finetuning-gpt4o.en.mdx](pages/applications/finetuning-gpt4o.en.mdx)
- [pages/applications/function_calling.en.mdx](pages/applications/function_calling.en.mdx)
- [pages/applications/generating_textbooks.en.mdx](pages/applications/generating_textbooks.en.mdx)
- [pages/applications/workplace_casestudy.en.mdx](pages/applications/workplace_casestudy.en.mdx)
- [pages/risks.en.mdx](pages/risks.en.mdx)
- [pages/techniques.en.mdx](pages/techniques.en.mdx)

</details>



## Overview

This section documents practical applications of prompt engineering techniques across various domains and use cases. The content demonstrates how to implement LLM-powered solutions using conversation interfaces, tool integration, context optimization, model customization, and synthetic data generation.

The material covers both conceptual approaches and concrete implementations using OpenAI APIs, LangChain, and other frameworks. For foundational prompting techniques such as zero-shot, few-shot, and chain-of-thought prompting, see [Prompting Techniques](#4). For model-specific documentation, see [LLM Models Documentation](#6).

**Key Application Categories:**
- Conversational AI systems with message role management
- Function calling for external tool integration
- Context caching for efficient long-context processing
- Model fine-tuning for domain-specific tasks
- Synthetic dataset generation for training data augmentation
- Code generation and mathematical reasoning
- Production optimization case studies

Sources: [pages/applications.en.mdx:1-10](), [pages/applications/_meta.en.json:1-12]()

## Conversational Applications Architecture

### Message Role System

ChatGPT and similar chat-completion models use a role-based message system to structure conversations. The architecture distinguishes between three message types:

| Role | Purpose | Usage Pattern |
|------|---------|---------------|
| `system` | Sets behavior and context | Single message at conversation start |
| `user` | User input/queries | Multiple throughout conversation |
| `assistant` | Model responses | Generated or provided as examples |

The system role provides persistent instructions that influence all subsequent interactions, while user and assistant roles alternate to create conversation flow.

Sources: [guides/prompts-chatgpt.md:52-86](), [notebooks/pe-chatgpt-intro.ipynb:70-86]()

### ChatGPT API Implementation Pattern

```mermaid
graph TB
    subgraph "API Call Structure"
        Messages["messages array"]
        System["system message<br/>role: 'system'"]
        User1["user message<br/>role: 'user'"]
        Assistant1["assistant message<br/>role: 'assistant'"]
        User2["user message<br/>role: 'user'"]
    end
    
    subgraph "OpenAI Client"
        CreateCall["openai.chat.completions.create()"]
        ModelParam["model: 'gpt-3.5-turbo'"]
        TempParam["temperature: 0-2"]
        MaxTokens["max_tokens: int"]
    end
    
    subgraph "Response Object"
        Choices["response.choices"]
        Message["choices[0].message"]
        Content["message.content"]
    end
    
    Messages --> System
    System --> User1
    User1 --> Assistant1
    Assistant1 --> User2
    
    User2 --> CreateCall
    ModelParam --> CreateCall
    TempParam --> CreateCall
    MaxTokens --> CreateCall
    
    CreateCall --> Choices
    Choices --> Message
    Message --> Content
```

**Multi-turn Conversation Implementation:**

The `get_completion()` function demonstrates the standard pattern for chat completions:

- **Input:** Messages list with role-content pairs
- **Processing:** API call with model parameters
- **Output:** Extracted message content from response

Sources: [notebooks/pe-lecture.ipynb:102-135](), [notebooks/pe-chatgpt-intro.ipynb:40-50]()

### Single-turn Task Pattern

While the chat format enables multi-turn conversations, it also supports single-turn tasks by passing a single user message. This approach works for:

- Question answering with context
- Text classification
- Summarization
- Code generation

The key difference is simplifying the messages array to contain only the task instruction without conversational history.

Sources: [guides/prompts-chatgpt.md:88-132](), [notebooks/pe-chatgpt-intro.ipynb:170-201]()

## Function Calling System

### Architecture Overview

Function calling enables LLMs to generate structured outputs that trigger external tool execution. The system operates in two phases:

**Phase 1: Function Selection**
- Model receives function definitions in `tools` parameter
- Model analyzes user query and function descriptions
- Model outputs JSON with function name and arguments

**Phase 2: Function Execution**
- Application executes the selected function with provided arguments
- Results are returned to model in `tool` role message
- Model synthesizes final response incorporating function results

```mermaid
graph LR
    subgraph "Function Definition"
        ToolsParam["tools parameter"]
        FunctionType["type: 'function'"]
        FunctionObj["function object"]
        NameField["name: 'get_current_weather'"]
        DescField["description: string"]
        ParamsField["parameters: JSON Schema"]
    end
    
    subgraph "API Flow"
        UserQuery["user: 'What is weather in London?'"]
        FirstCall["openai.chat.completions.create()"]
        ToolCall["response.tool_calls[0]"]
        Arguments["function.arguments JSON"]
        ExecuteFunc["get_current_weather(**args)"]
        ToolMessage["role: 'tool'<br/>content: result"]
        SecondCall["second API call"]
        FinalResponse["final natural language response"]
    end
    
    ToolsParam --> FunctionType
    FunctionType --> FunctionObj
    FunctionObj --> NameField
    FunctionObj --> DescField
    FunctionObj --> ParamsField
    
    UserQuery --> FirstCall
    ToolsParam --> FirstCall
    FirstCall --> ToolCall
    ToolCall --> Arguments
    Arguments --> ExecuteFunc
    ExecuteFunc --> ToolMessage
    ToolMessage --> SecondCall
    SecondCall --> FinalResponse
```

Sources: [pages/applications/function_calling.en.mdx:15-28](), [pages/applications/function_calling.en.mdx:44-111]()

### Function Definition Structure

The `tools` parameter accepts an array of function definitions following this schema:

```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "Get the current weather in a given location",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "The city and state, e.g. San Francisco, CA"
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"]
                    }
                },
                "required": ["location"]
            }
        }
    }
]
```

The `description` fields are critical as they guide the model's function selection decisions.

Sources: [notebooks/pe-function-calling.ipynb:89-116]()

### Tool Choice Control

The `tool_choice` parameter controls function calling behavior:

| Value | Behavior |
|-------|----------|
| `"auto"` (default) | Model decides whether to call functions |
| `"none"` | Model never calls functions |
| `{"type": "function", "function": {"name": "func_name"}}` | Forces specific function call |

This enables fine-grained control over when external tools should be invoked versus when the model should respond directly.

Sources: [notebooks/pe-function-calling.ipynb:200-355]()

### Multi-Function Calling

The OpenAI API supports parallel function calling, allowing multiple tool invocations in a single turn:

When a query requires multiple operations (e.g., "What's the weather in London and Belmopan?"), the response contains multiple `tool_calls` entries that can be processed concurrently.

Sources: [notebooks/pe-function-calling.ipynb:365-388]()

## Context Optimization Techniques

### Gemini Context Caching

Context caching enables efficient reuse of long context content across multiple queries by storing processed context in a cache with configurable time-to-live (TTL).

**Implementation Pattern:**

```mermaid
graph TB
    subgraph "File Upload"
        LocalFile["local file<br/>weekly-ai-papers.txt"]
        Upload["genai.upload_file()"]
        FileObject["file object<br/>state: PROCESSING"]
        WaitLoop["wait for state == ACTIVE"]
    end
    
    subgraph "Cache Creation"
        CacheCreate["caching.CachedContent.create()"]
        ModelSpec["model: 'gemini-1.5-flash-001'"]
        SysInstruction["system_instruction"]
        Contents["contents: [file]"]
        TTL["ttl: timedelta(minutes=15)"]
        CacheObj["cache object"]
    end
    
    subgraph "Model Usage"
        CreateModel["genai.GenerativeModel.from_cached_content()"]
        Query1["generate_content(query1)"]
        Query2["generate_content(query2)"]
        QueryN["generate_content(queryN)"]
    end
    
    LocalFile --> Upload
    Upload --> FileObject
    FileObject --> WaitLoop
    WaitLoop --> CacheCreate
    
    ModelSpec --> CacheCreate
    SysInstruction --> CacheCreate
    Contents --> CacheCreate
    TTL --> CacheCreate
    CacheCreate --> CacheObj
    
    CacheObj --> CreateModel
    CreateModel --> Query1
    CreateModel --> Query2
    CreateModel --> QueryN
```

**Key Parameters:**
- `model`: Specify `gemini-1.5-flash-001` or `gemini-1.5-pro`
- `display_name`: Identifier for cache management
- `system_instruction`: Persistent role definition
- `contents`: List of cached content (files, text)
- `ttl`: Cache lifetime (e.g., `datetime.timedelta(minutes=15)`)

The cached content is reused across all queries without re-sending, significantly reducing token costs and latency for scenarios involving repeated queries against the same large context.

Sources: [pages/applications/context-caching.en.mdx:22-36](), [notebooks/gemini-context-caching.ipynb:73-89]()

### Cache Usage Pattern

After cache creation, queries execute against the cached context:

```python
# Create model from cache
model = genai.GenerativeModel.from_cached_content(cached_content=cache)

# Multiple queries reuse cached context
response1 = model.generate_content(["Can you please tell me the latest AI papers?"])
response2 = model.generate_content(["List papers mentioning Mamba"])
response3 = model.generate_content(["What innovations in long-context LLMs?"])
```

Each query avoids re-transmitting the cached file content, enabling efficient multi-query workflows against large documents.

Sources: [notebooks/gemini-context-caching.ipynb:92-244]()

## Model Fine-tuning Applications

### GPT-4o Fine-tuning

Fine-tuning customizes GPT-4o for specific tasks by training on domain-specific datasets. The process involves:

**Cost Structure:**

| Phase | Cost |
|-------|------|
| Training | $25 per 1M tokens |
| Input inference | $3.75 per 1M tokens |
| Output inference | $15 per 1M tokens |

**Fine-tuning Process:**
1. Prepare JSONL dataset with training examples
2. Upload dataset via OpenAI dashboard or API
3. Initiate fine-tuning job specifying checkpoint `gpt-4o-2024-08-06`
4. Monitor training progress
5. Deploy fine-tuned model for inference

The fine-tuned model identifier becomes available for use in API calls, maintaining the same interface as base models but with customized behavior.

Sources: [pages/applications/finetuning-gpt4o.en.mdx:8-12]()

### Emotion Classification Example

Fine-tuning demonstrates significant improvements on specialized tasks. For emotion classification:

**Dataset Format:**
```jsonl
{"messages": [{"role": "user", "content": "text sample"}, {"role": "assistant", "content": "emotion_label"}]}
```

The fine-tuned model learns to classify emotional tone more accurately than the base model through exposure to labeled training examples following this format.

Sources: [pages/applications/finetuning-gpt4o.en.mdx:17-28]()

## Synthetic Dataset Generation

### Diversity Injection Strategy

Synthetic data generation addresses the challenge of dataset diversity by parameterizing generation prompts with randomly selected entities:

```mermaid
graph TB
    subgraph "Entity Collections"
        Verbs["verbs_list<br/>['decorate', 'explore', ...]"]
        Nouns["nouns_list<br/>['thunder', 'mountain', ...]"]
        Adjectives["adjectives_list<br/>['ancient', 'bright', ...]"]
        Features["features_list<br/>['dialogue', 'plot twist', ...]"]
    end
    
    subgraph "Prompt Assembly"
        RandomSelect["random.choice() for each entity"]
        PromptTemplate["prompt template with placeholders"]
        FilledPrompt["Write a story using verb X, noun Y, adjective Z with features A, B"]
    end
    
    subgraph "Generation Loop"
        APICall["openai.chat.completions.create()"]
        Temperature["temperature > default"]
        Response["diverse synthetic sample"]
        Iteration["repeat N times"]
    end
    
    Verbs --> RandomSelect
    Nouns --> RandomSelect
    Adjectives --> RandomSelect
    Features --> RandomSelect
    
    RandomSelect --> PromptTemplate
    PromptTemplate --> FilledPrompt
    
    FilledPrompt --> APICall
    Temperature --> APICall
    APICall --> Response
    Response --> Iteration
    Iteration --> RandomSelect
```

**Core Technique:**
1. Identify variable parameters (words, features, audience level)
2. Create entity lists for each parameter type
3. Randomly sample entities for each generation
4. Insert sampled entities into prompt template
5. Generate with elevated temperature for variation

This approach ensures each generated sample differs in multiple dimensions, preventing repetitive patterns that degrade model training quality.

Sources: [pages/applications/generating_textbooks.en.mdx:16-44]()

### Hierarchical Generation

For increased complexity, generation can occur in multiple stages:

**Stage 1: Generate Intermediate Data**
```
Summary: {LLM-generated summary}
Features: {selected features}
Sentence: {LLM-generated required sentence}
Words: {selected words}
```

**Stage 2: Generate Final Content**
Use Stage 1 outputs as additional constraints in the final generation prompt.

This hierarchical approach creates more structured and coherent synthetic data while maintaining diversity through randomization at each stage.

Sources: [pages/applications/generating_textbooks.en.mdx:48-76]()

### Textbook-Quality Data Generation

For code generation tasks, synthetic data should resemble high-quality educational material:

**Diversity Dimensions:**
- **Topic variation:** Different programming concepts, algorithms, data structures
- **Audience level:** High school, undergraduate, PhD candidate
- **Format constraints:** Extract length, code snippet count, explanation style

**Example Prompt Structure:**
```
Write an extract from a Computer Science textbook for a {audience_level}.
Topic: {topic}
Extract format: {format_specification}
Code language: {language}
Length constraint: {max_paragraphs}
```

Random selection across these dimensions produces varied training data that exposes models to diverse explanatory styles and technical levels.

Sources: [pages/applications/generating_textbooks.en.mdx:79-144]()

## Code Generation Applications

### Program-Aided Language Models (PAL)

PAL delegates complex reasoning to code execution by generating Python programs that compute answers:

**Implementation Pattern:**

```mermaid
graph LR
    subgraph "Input"
        Question["Natural language question<br/>e.g. date understanding"]
    end
    
    subgraph "LLM Generation"
        Prompt["Prompt: Generate Python to solve"]
        Model["LLM generates code"]
        CodeOutput["Python function definition"]
    end
    
    subgraph "Execution"
        Parser["Extract code from response"]
        Execute["exec() or eval()"]
        Result["Computed answer"]
    end
    
    subgraph "Response"
        Format["Format result for user"]
        FinalAnswer["Natural language answer"]
    end
    
    Question --> Prompt
    Prompt --> Model
    Model --> CodeOutput
    CodeOutput --> Parser
    Parser --> Execute
    Execute --> Result
    Result --> Format
    Format --> FinalAnswer
```

**Key Advantages:**
- Offloads computation to Python interpreter for accuracy
- Handles mathematical operations without LLM arithmetic errors
- Enables complex multi-step calculations
- Provides deterministic execution

The generated code acts as an intermediate reasoning layer that leverages programming language semantics for reliable computation.

Sources: [pages/applications/function_calling.en.mdx:140]()

### Code Generation Use Cases

Common code generation applications include:

| Task | Description | Evaluation |
|------|-------------|------------|
| Function generation | Create functions from docstrings | HumanEval benchmark |
| SQL queries | Generate database queries from descriptions | Functional correctness |
| Algorithm implementation | Implement data structures/algorithms | Test case passing |
| API integration | Generate API client code | Execution success |

Sources: [notebooks/pe-lecture.ipynb:455-490]()

## Production Case Studies

### Graduate Job Classification

A workplace case study demonstrates systematic prompt optimization for text classification:

**Task:** Classify whether job postings are suitable entry-level positions for recent graduates.

**Model:** `gpt-3.5-turbo`

**Optimization Process:**

| Modification | Precision | Recall | F1 | Template Adherence |
|--------------|-----------|--------|----|--------------------|
| Baseline | 61.2 | 70.6 | 65.6 | 79% |
| +Zero-CoT | 75.5 | 88.3 | 81.4 | 65% |
| +rawinst | 80.0 | 92.4 | 85.8 | 68% |
| +bothinst | 81.9 | 93.9 | 87.5 | 71% |
| +bothinst+mock | 83.3 | 95.1 | 88.8 | 74% |
| +bothinst+mock+reit | 83.8 | 95.5 | 89.3 | 75% |
| +bothinst+mock+reit+right | 84.0 | 95.9 | 89.6 | 77% |
| +bothinst+mock+reit+right+info | 84.9 | 96.5 | 90.3 | 77% |
| +bothinst+mock+reit+right+info+name | 85.7 | 96.8 | 90.9 | 79% |
| +bothinst+mock+reit+right+info+name+pos | **86.9** | **97.0** | **91.7** | 81% |

**Key Findings:**
1. Zero-shot CoT performed worse than zero-shot for this task (no expert knowledge required)
2. Proper instruction placement (system + user messages) improved performance
3. Instruction repetition reinforced key points
4. Giving the model a name and positive feedback increased F1 by 0.6 points
5. Template forcing reduced performance; loose constraints worked better

The final prompt achieved a 26-point F1 improvement over baseline through iterative modifications.

Sources: [pages/applications/workplace_casestudy.en.mdx:3-55]()

### Prompt Modification Categories

The case study tested modifications across several categories:

**Instruction Methods:**
- `rawinst`: Instructions in user message
- `sysinst`: Instructions in system message  
- `bothinst`: Split instructions across system and user messages

**Enhancement Techniques:**
- `mock`: Mock conversation where model acknowledges instructions
- `reit`: Repeat key instructions for reinforcement
- `right`: Explicitly ask model to reach correct conclusion
- `info`: Provide additional context to address failure modes
- `name`: Give model a human name for personalization
- `pos`: Provide positive feedback before task

**Template Control:**
- `strict`: Enforce strict template adherence
- `loose`: Request final answer in template format only

These modifications demonstrate that small prompt engineering changes can have outsized impacts on production system performance.

Sources: [pages/applications/workplace_casestudy.en.mdx:17-35]()

## Implementation Notebooks

The repository includes executable Jupyter notebooks demonstrating application implementations:

| Notebook | Content | Key Functions |
|----------|---------|---------------|
| `pe-lecture.ipynb` | Prompt engineering basics and advanced techniques | `set_open_params()`, `get_completion()` |
| `pe-chatgpt-intro.ipynb` | ChatGPT API introduction | `openai.chat.completions.create()` |
| `pe-function-calling.ipynb` | Function calling examples | `get_completion()` with `tools` parameter |
| `pe-rag.ipynb` | Retrieval-augmented generation | Vector store integration patterns |
| `gemini-context-caching.ipynb` | Context caching with Gemini | `caching.CachedContent.create()` |

These notebooks provide runnable code examples that can be adapted for production applications.

Sources: [notebooks/pe-lecture.ipynb:1-15](), [notebooks/pe-chatgpt-intro.ipynb:1-10](), [notebooks/pe-function-calling.ipynb:1-10](), [notebooks/gemini-context-caching.ipynb:1-30]()

---

