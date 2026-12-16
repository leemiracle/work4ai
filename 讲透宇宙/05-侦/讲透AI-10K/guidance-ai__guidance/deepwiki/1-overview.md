<!-- source: DeepWiki mcp.deepwiki.com · repo guidance-ai/guidance · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [guidance/__init__.py](guidance/__init__.py)
- [guidance/_utils.py](guidance/_utils.py)

</details>



Guidance is a programming paradigm for controlling language models through grammar-based constraints and stateful execution. The library provides a `@guidance` decorator that transforms Python functions into programs that can interleave control flow (conditionals, loops, tool calls) with constrained text generation, achieving better performance and reliability than traditional prompting approaches.

## Purpose and Scope

This document introduces the guidance library's core concepts, programming paradigm, and system architecture. It explains how the `guidance()` function, `GrammarNode` classes, and model backends work together to enable precise language model control. For detailed information on specific components like the grammar system, model backends, and generation functions, refer to the respective wiki sections.

Sources: [README.md:8-8](), [guidance/__init__.py:13-20]()

## Core Programming Paradigm

Guidance implements a programming paradigm based on four key concepts:

1. **Grammar-Based Constraints**: Use `GrammarNode` classes (`LiteralNode`, `RegexNode`, `SelectNode`, `JsonNode`) to constrain generation
2. **Stateful Execution**: Maintain model state through `lm` objects that accumulate text and captures
3. **Token Healing**: Process text boundaries correctly by working at the text level rather than token level
4. **Model Backend Abstraction**: Execute programs across different backends (`LlamaCpp`, `Transformers`, `OpenAI`) using the same API

The `@guidance` decorator converts Python functions into guidance programs:

```python
@guidance
def example(lm, input_text):
    lm += f"Input: {input_text}\n"
    lm += f"Output: {gen(max_tokens=50)}"
    return lm
```

The `guidance()` callable function serves as the main entry point, accepting parameters like `stateless`, `cache`, and `model` to control execution behavior.

Sources: [README.md:28-38](), [guidance/__init__.py:13-20](), [guidance/_guidance.py]()

## System Architecture

### Overall System Architecture Diagram

```mermaid
graph TB
    subgraph "User Interface Layer"
        A[guidance_callable/"guidance()"]
        B["Generation Functions<br/>gen, select, json"]
        C["Jupyter Notebooks<br/>& Documentation"]
    end
    
    subgraph "Core Framework"
        D["Grammar Definition System<br/>GrammarNode, AST"]
        E["Parsing Engine<br/>TokenParser, ByteParser"]
        F["Model Abstraction Layer"]
    end
    
    subgraph "Model Backends"
        G["LlamaCpp Models"]
        H["Transformers Models"] 
        I["OpenAI Models"]
        J["Azure OpenAI"]
        K["Other Providers<br/>VertexAI, Anthropic"]
    end
    
    subgraph "Supporting Systems"
        L["Tokenization System<br/>llguidance integration"]
        M["Visualization System<br/>Jupyter Widgets"]
        N["Testing Framework<br/>pytest, model fixtures"]
    end
    
    A --> B
    A --> D
    B --> D
    B --> E
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
    F --> J
    F --> K
    
    F --> L
    A --> M
    B --> M
    N --> A
    N --> B
    N --> F
```

The architecture consists of four main layers:

1. **User Interface Layer**: The `guidance()` callable, generation functions (`gen`, `select`, `json`), and notebook integration
2. **Core Framework**: `GrammarNode` AST classes, parsing engines (`TokenParser`, `ByteParser`), and model abstraction
3. **Model Backends**: Concrete implementations (`LlamaCpp`, `Transformers`, `OpenAI`, `Azure OpenAI`, `VertexAI`)
4. **Supporting Systems**: Tokenization via `llguidance`, Jupyter widgets, and testing infrastructure

Sources: [guidance/__init__.py:6-30](), [guidance/models/](), [guidance/library/]()

## Execution Flow

The execution of a Guidance program follows a sequential flow that mirrors how language models process text token by token:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Program as "Guidance Program"
    participant Grammar as "Grammar System"
    participant Model as "Model Backend"
    
    User->>Program: Call with model and inputs
    Program->>Program: Parse template strings
    
    loop For each template element
        alt Text element
            Program->>Model: Add text to prompt
        else gen() function
            Program->>Grammar: Create generation constraint
            Program->>Model: Generate text with constraint
            Model-->>Program: Return generated text
            Program->>Program: Capture generated text
        else select() function
            Program->>Grammar: Create selection options
            Program->>Model: Generate selection with constraint
            Model-->>Program: Return selection
            Program->>Program: Capture selection
        else Conditional/loop
            Program->>Program: Execute control flow
        end
    end
    
    Program-->>User: Return updated model state
```

The key insight is that Guidance executes the program in a way that matches the token-by-token processing of language models, minimizing latency and enabling precise control.

Sources: [README.md:99-101]()

## Grammar System and Constrained Generation

### Core Grammar and Parsing System Diagram

```mermaid
graph TD
    subgraph "Grammar Definition AST"
        A["GrammarNode"]
        A1["LiteralNode"]
        A2["RegexNode"] 
        A3["SelectNode"]
        A4["JsonNode"]
        A5["RuleNode"]
        A6["RepeatNode"]
        A --> A1
        A --> A2
        A --> A3
        A --> A4
        A --> A5
        A --> A6
    end
    
    subgraph "Parsing Engine"
        B["TokenParser"]
        C["ByteParser"]
        D["llguidance.LLInterpreter"]
    end
    
    subgraph "Model Interface"
        E["Model State Management"]
        F["Token Generation"]
        G["Constraint Enforcement"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    
    B --> F
    C --> G
```

The grammar system uses an AST of `GrammarNode` subclasses to define constraints:

| Node Type | Purpose | Library Function |
|-----------|---------|------------------|
| `LiteralNode` | Fixed text strings | Direct string concatenation |
| `RegexNode` | Regular expression patterns | `gen(regex=...)` |
| `SelectNode` | Choice from options | `select([...])` |
| `JsonNode` | JSON schema constraints | `json({...})` |
| `RuleNode` | Generation rules | `gen(...)` |
| `RepeatNode` | Repetition patterns | `one_or_more`, `zero_or_more` |

These nodes are processed by `TokenParser` and `ByteParser` engines, which integrate with `llguidance.LLInterpreter` for constraint enforcement during generation.

Sources: [guidance/_ast.py](), [guidance/library/_gen.py](), [guidance/library/_select.py](), [guidance/library/_json.py]()

## Model Backend Architecture

### Model Integration Diagram

```mermaid
graph TB
    subgraph "Model Abstraction"
        A["models.Model"]
        B["Interpreter Interface"]  
        C["Engine Interface"]
    end
    
    subgraph "Local Model Backends"
        D["models.LlamaCpp"]
        D1["LlamaCppEngine"]
        D2["LlamaCppTokenizer"]
        E["models.Transformers"] 
        E1["TransformersEngine"]
        E2["TransformersTokenizer"]
    end
    
    subgraph "Remote Model Backends" 
        F["models.OpenAI"]
        F1["OpenAIInterpreter"]
        F2["Streaming & Chat APIs"]
        G["models.AzureOpenAI"]
        H["models.VertexAI"]
        I["Other Providers"]
    end
    
    A --> B
    A --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    
    D --> D1
    D1 --> D2
    E --> E1
    E1 --> E2
    F --> F1
    F1 --> F2
```

The model system provides a unified interface through `models.Model` base class:

| Backend Type | Class Name | Key Features |
|--------------|------------|--------------|
| Local Models | `models.LlamaCpp` | Full grammar support, `LlamaCppEngine` |
| Local Models | `models.Transformers` | HuggingFace integration, `TransformersEngine` |
| Remote APIs | `models.OpenAI` | GPT models, `OpenAIInterpreter` |
| Remote APIs | `models.AzureOpenAI` | Azure-hosted OpenAI |
| Remote APIs | `models.VertexAI` | Google Cloud models |

Local backends provide full constraint enforcement through their engines, while remote backends use "optimistic running" patterns for constraint approximation.

Sources: [guidance/models/__init__.py](), [guidance/models/_model.py](), [guidance/models/_llamacpp.py](), [guidance/models/_transformers.py](), [guidance/models/_openai.py]()

## Stateful Control and Generation

One of the key advantages of Guidance is its ability to interleave control flow with generation:

```python
@guidance
def react_example(lm, question):
    lm += f'Question: {question}\n'
    for i in range(3):
        lm += f'Thought {i+1}: ' + gen(suffix='\n')
        lm += f'Action {i+1}: ' + select(['Search', 'Calculate', 'Finish']) + '\n'
        if lm[f'Action {i+1}'] == 'Finish':
            break
        lm += f'Observation {i+1}: ' + gen(suffix='\n')
    lm += 'Answer: ' + gen()
    return lm
```

This stateful approach offers several benefits:

1. **No Intermediate Parsers**: Access model outputs directly through the Guidance state
2. **Conditional Logic**: Execute different paths based on model outputs
3. **Efficient Execution**: Batch non-generated text for better performance
4. **Tool Integration**: Automatically interleave tool calls during generation

Sources: [README.md:416-431](), [README.md:463-483]()

## Chat and Role-Based Generation

Guidance provides abstractions for chat-based models through role functions:

```python
from guidance import user, system, assistant

with system():
    lm += "You are a helpful assistant."
with user():
    lm += "What is the capital of France?"
with assistant():
    lm += gen(max_tokens=50)
```

These role functions automatically use the correct formatting and special tokens for each supported model.

Sources: [README.md:84-97](), [guidance/library/_role.py:14-60]()

## Tool Integration and Function Calling

### Tool System Architecture Diagram

```mermaid
graph LR
    subgraph "Tool Definition"
        A["Tool Class"]
        B["@guidance decorated function"]
        C["Tool Grammar Pattern"]
        D["capture() for arguments"]
    end
    
    subgraph "Generation Flow"
        E["gen(tools=[...])"]
        F["Pattern Matching"]
        G["Generation Pause"]
        H["Tool Execution"]
        I["Result Injection"]
        J["Generation Resume"]
    end
    
    subgraph "Built-in Tools"
        K["Calculator Tool"]
        L["Function Call Tool"]
        M["Custom Tool"]
    end
    
    A --> C
    B --> A
    C --> D
    
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    
    K --> A
    L --> A
    M --> A
```

The tool system enables automatic interleaving of generation and function calls:

1. **Tool Definition**: Use `Tool` class or `@guidance` decorated functions
2. **Pattern Matching**: Tools define grammars that match invocation patterns
3. **Automatic Execution**: When patterns match, generation pauses and tools execute
4. **State Integration**: Tool results are injected back into the model state

Example tool implementation:
```python
@guidance
def calculator(lm):
    expression = lm['tool_args']
    lm += f' = {eval(expression)}'
    return lm

calculator_tool = Tool(calculator_call(), calculator)
lm += gen(max_tokens=30, tools=[calculator_tool])
```

Sources: [README.md:463-483](), [README.md:522-545](), [guidance/library/_tool.py](), [guidance/library/_capture.py]()

## Advanced Features

### Token Healing

Token healing resolves tokenization boundary issues by processing text at the character level rather than token level. The system automatically handles cases where prompt boundaries would cause incorrect tokenization:

| Scenario | Without Healing | With Healing |
|----------|----------------|--------------|
| URL completion | `"http:" → " //www"` | `"http:" → "://"` |
| Partial words | `"John is a fo" → "ol"` | `"John is a fo" → "otball player"` |

This feature is implemented in the model backends and allows users to work with text boundaries naturally.

Sources: [README.md:548-597]()

### Streaming and Visualization

Guidance provides real-time streaming through:

1. **Console Streaming**: Text output for terminal applications
2. **Jupyter Integration**: Rich HTML widgets via `JupyterComm` class
3. **Debug Visualization**: Widget debug utilities in `guidance.debug`

```python
lm = llama2 + 'Here is a poem about cats:\n'
for i in range(5):
    lm += f"LINE {i+1}: " + gen(temperature=0.8, suffix="\n")
```

Streaming can be disabled with `echo=False` in model constructors for headless environments.

Sources: [README.md:158-170](), [guidance/_utils.py:176-246](), [guidance/debug.py]()

### Multi-Modal Support

Multi-modal capabilities are provided through the `image()` function and multi-modal model backends:

```python
from guidance import image

with user():
    lm = gemini + "What is this a picture of?" + image("example.jpg")
with assistant():
    lm += gen("answer")
```

Multi-modal support requires compatible model backends like `models.VertexAI`.

Sources: [README.md:171-183](), [guidance/library/_image.py]()

## Performance Characteristics

Guidance provides performance advantages through several mechanisms:

### Execution Efficiency

1. **Single Model Call**: Entire guidance program executes as one model session
2. **Text Batching**: Non-generated text (templates, fixed strings) is batched rather than generated
3. **Stateful KV Cache**: Local models maintain key-value cache across generation steps
4. **No Intermediate Parsing**: Direct access to model state eliminates parsing overhead

### Performance Comparison

| Approach | Speed | Example |
|----------|-------|---------|
| Traditional Prompting | Baseline | Multiple API calls for complex flows |
| Guidance (Structured) | ~2x faster | Batched templates, constrained generation |
| Guidance (Tool Use) | Variable | Depends on tool call frequency |

The performance gain is most significant for structured generation tasks where large portions of the output follow fixed templates.

Sources: [README.md:598-647](), [README.md:99-101]()

## Example Use Cases

### Constrained JSON Generation

```python
@guidance
def character_maker(lm, id, description, valid_weapons):
    lm += f"""
    The following is a character profile for an RPG game in JSON format.
    ```json
    {{
        "id": "{id}",
        "description": "{description}",
        "name": "{gen('name', stop='"')}",
        "age": {gen('age', regex='[0-9]+', stop=',')},
        "armor": "{select(options=['leather', 'chainmail', 'plate'], name='armor')}",
        "weapon": "{select(options=valid_weapons, name='weapon')}",
        "class": "{gen('class', stop='"')}"
    }}```"""
    return lm
```

### Chain of Thought Reasoning

```python
@guidance
def anachronism_query(llm, query, examples):
    llm += f'''Given a sentence tell me whether it contains an anachronism:
    Sentence: {query}
    Entities and dates:
    {gen(name="entities", max_tokens=100, stop="Reason")}'''
    llm += "Reasoning:"
    llm += gen(name="reason", max_tokens=100, stop="\n")
    llm += f'''\nAnachronism: {select(["Yes", "No"], name="answer")}'''
    return llm
```

Sources: [README.md:628-630](), [notebooks/anachronism.ipynb:102-126](), [notebooks/proverb.ipynb:50-71]()

## Conclusion

Guidance represents a powerful paradigm for controlling language models with precision and efficiency. By interleaving control flow with generation, it enables complex interactions while maintaining performance. The library's cross-model compatibility and rich feature set make it suitable for a wide range of applications, from simple text generation to complex tool-augmented workflows.

For more detailed information about specific components, please refer to the [Architecture](#2) section.

Sources: [README.md:8-8](), [README.md:599-602]()

---

