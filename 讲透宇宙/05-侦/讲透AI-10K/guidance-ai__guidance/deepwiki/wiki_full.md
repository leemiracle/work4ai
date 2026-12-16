# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/__init__.py](guidance/__init__.py)
- [guidance/_ast.py](guidance/_ast.py)
- [guidance/_utils.py](guidance/_utils.py)
- [guidance/library/_ebnf.py](guidance/library/_ebnf.py)
- [guidance/models/_base/__init__.py](guidance/models/_base/__init__.py)
- [guidance/models/_base/_state.py](guidance/models/_base/_state.py)
- [guidance/models/_engine/__init__.py](guidance/models/_engine/__init__.py)
- [guidance/models/_engine/_state.py](guidance/models/_engine/_state.py)
- [tests/model_specific/llama_cpp_tests/test_chat_templates.py](tests/model_specific/llama_cpp_tests/test_chat_templates.py)

</details>



This document provides an overview of the Guidance library's core architecture, explaining how its components work together to enable controlled generation from large language models. For details on specific subsystems, see the Grammar System [Grammar System](#2.1) and Execution Flow [Execution Flow](#2.2) pages.

Guidance uses a unique approach to LLM control that combines three key concepts:
1. Grammar-constrained generation
2. Interleaving of control flow and generation
3. A unified model interface for both local and remote LLMs

## Key Components and Their Relationships

The Guidance architecture is composed of several interconnected components that work together to provide controlled text generation:

```mermaid
graph TD
    subgraph "Core Framework"
        GuidanceDecorator["@guidance decorator"]
        GrammarSystem["Grammar System"]
        GuidanceProgram["Guidance Program"]
        LibraryFunctions["Library Functions"]
        GuidanceState["Model State & Captures"]
    end
    
    subgraph "Model Backends"
        Model["Model (Base Class)"]
        LocalModels["Local Models<br>(Transformers, LlamaCpp)"]
        RemoteModels["Remote Models<br>(OpenAI, AzureAI, VertexAI)"]
    end
    
    subgraph "User Interface"
        gen["gen()"]
        select["select()"]
        json["json()"]
        roles["system()/user()/assistant()"]
        tools["Tool()"]
    end
    
    GuidanceDecorator --> GuidanceProgram
    GuidanceProgram --> LibraryFunctions
    GuidanceProgram --> GrammarSystem
    GuidanceProgram --> GuidanceState
    
    Model --> LocalModels
    Model --> RemoteModels
    
    GuidanceProgram --> Model
    
    gen --> GrammarSystem
    select --> GrammarSystem
    json --> GrammarSystem
    roles --> GuidanceProgram
    tools --> GuidanceProgram
```

Sources: [guidance/__init__.py:7-22](), [README.md:1-150]()

### Core Components Detailed View

The central architecture of Guidance revolves around immutable model objects, grammar nodes, and the execution flow between them:

```mermaid
classDiagram
    class guidance {
        +__call__(f, stateless, cache, dedent, model)
    }
    
    class Model {
        +_interpreter: Interpreter
        +_active_blocks: dict
        +token_count: int
        +__add__(other)
        +_apply_node(node)
        +copy()
        +set(key, value)
        +get(key)
    }
    
    class GrammarNode {
        +name: str
    }
    
    class Interpreter {
        +state: State
        +run(node)
    }
    
    class TokenParser {
        +tokenizer: Tokenizer
        +ll_interpreter: LLInterpreter
        +advance(engine_output)
        +compute_mask()
    }
    
    guidance --> Model: decorates functions that use
    Model --> Interpreter: contains
    Interpreter --> TokenParser: uses for parsing
    TokenParser --> GrammarNode: constrains using
```

Sources: [guidance/_guidance.py](), [guidance/models/_base/_model.py:61-306](), [guidance/_parser.py:28-166]()

## Grammar and Generation System

The grammar system enables precise control over LLM outputs through a hierarchy of grammar node types:

```mermaid
graph LR
    subgraph "Grammar Definition"
        GrammarNode["GrammarNode (Base)"]
        LiteralNode["LiteralNode"]
        RegexNode["RegexNode"]
        SelectNode["SelectNode"]
        RuleNode["RuleNode"]
        JsonNode["JsonNode"]
        
        GrammarNode --> LiteralNode
        GrammarNode --> RegexNode
        GrammarNode --> SelectNode
        GrammarNode --> RuleNode
        GrammarNode --> JsonNode
    end

    subgraph "Parsing & Generation"
        TokenParser["TokenParser"]
        ByteParser["ByteParser"]
        LLInterpreter["LLInterpreter"]
        
        TokenParser --> ByteParser
        TokenParser --> LLInterpreter
    end

    subgraph "Library Functions"
        gen["gen()"]
        select["select()"]
        regex["regex()"]
        repeat["repeat functions"]
        json["json()"]
    end
    
    gen --> RuleNode
    select --> SelectNode
    regex --> RegexNode
    repeat --> RuleNode
    json --> JsonNode
```

Sources: [guidance/_grammar.py:1-191](), [guidance/_ast.py](), [guidance/library/_gen.py:10-184]()

The grammar system processes constraints through a pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Model
    participant Grammar
    participant TokenParser
    participant Engine
    
    User->>Model: model + "text" + gen()
    Model->>Grammar: Build grammar tree
    Model->>TokenParser: Initialize with grammar
    loop Token Generation
        TokenParser->>TokenParser: compute_mask()
        TokenParser-->>Engine: Return mask & constraints
        Engine->>Engine: get_logits(tokens)
        Engine->>Engine: Sample next token
        Engine->>TokenParser: Submit token
        TokenParser->>TokenParser: commit_token()
        alt token valid
            TokenParser-->>Engine: Accept & continue
        else token invalid
            TokenParser-->>Engine: Backtrack & retry
        end
    end
    TokenParser-->>Model: Return captures
    Model-->>User: Return new model instance
```

Sources: [guidance/_parser.py:92-166](), [guidance/models/_engine/_engine.py:131-166]()

## Model Backend Integration

Guidance provides a uniform interface to various model backends through a layered architecture:

```mermaid
graph TD
    subgraph "Model Layer"
        Model["Model (Base Class)"]
        
        TransformersModel["Transformers"]
        LlamaCppModel["LlamaCpp"]
        OpenAIModel["OpenAI"]
        AzureOpenAIModel["AzureOpenAI"]
        VertexAIModel["VertexAI"]
        MockModel["Mock"]
        
        Model --> TransformersModel
        Model --> LlamaCppModel
        Model --> OpenAIModel
        Model --> AzureOpenAIModel
        Model --> VertexAIModel
        Model --> MockModel
    end
    
    subgraph "Engine Layer"
        Engine["Engine"]
        
        TransformersEngine["TransformersEngine"]
        LlamaCppEngine["LlamaCppEngine"]
        OpenAIInterpreter["OpenAIInterpreter"]
        VertexAIEngine["VertexAIEngine"]
        MockEngine["MockEngine"]
        
        Engine --> TransformersEngine
        Engine --> LlamaCppEngine
        Engine --> OpenAIInterpreter
        Engine --> VertexAIEngine
        Engine --> MockEngine
    end
    
    subgraph "External Services"
        HuggingFace["Hugging Face Models"]
        LLamaCpp["llama.cpp"]
        OpenAIAPI["OpenAI API"]
        AzureAPI["Azure API"]
        VertexAIAPI["VertexAI API"]
    end

    TransformersModel --> TransformersEngine
    LlamaCppModel --> LlamaCppEngine
    OpenAIModel --> OpenAIInterpreter
    AzureOpenAIModel --> OpenAIInterpreter
    VertexAIModel --> VertexAIEngine
    MockModel --> MockEngine
    
    TransformersEngine --> HuggingFace
    LlamaCppEngine --> LLamaCpp
    OpenAIInterpreter --> OpenAIAPI
    OpenAIInterpreter --> AzureAPI
    VertexAIEngine --> VertexAIAPI
```

Sources: [guidance/models/_base/_model.py:61-306](), [guidance/models/_engine/_engine.py:70-131]()

## Execution Flow for Guidance Programs

The execution flow of a guidance program combines typical programming patterns with LLM generation:

```mermaid
flowchart TB
    A["User code with @guidance"]
    B["Guidance program execution"]
    C["Grammar construction"]
    D["Model execution"]
    E["Token parsing and generation"]
    F["Results & state capture"]
    G["Control flow decisions"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G -->|Conditional logic| C
    
    subgraph "Natural Language Space"
        D
        E
    end
    
    subgraph "Code Entity Space"
        A
        B
        C
        F
        G
    end
```

Sources: [guidance/__init__.py:17-20](), [guidance/_guidance.py](), [guidance/models/_base/_model.py:95-106]()

## Communication and Monitoring

Guidance includes a system for tracking execution and monitoring model performance:

```mermaid
graph LR
    subgraph "Messaging System"
        TopicExchange["TopicExchange"]
        Exchange["get_exchange()"]
        Monitor["get_monitor()"]
        Renderer["get_renderer()"]
    end
    
    subgraph "Message Types"
        TraceMessage["TraceMessage"]
        MetricMessage["MetricMessage"]
        ExecutionMessage["ExecutionMessage"]
        TokensMessage["TokensMessage"]
    end
    
    subgraph "Components"
        Model["Model"]
        Engine["Engine"]
        TraceHandler["TraceHandler"]
    end
    
    Exchange --> TopicExchange
    Model --> Exchange: publishes
    Engine --> Exchange: publishes
    Exchange --> Monitor: subscribes
    Exchange --> Renderer: subscribes
    
    TraceMessage --> TopicExchange
    MetricMessage --> TopicExchange
    ExecutionMessage --> TopicExchange
    TokensMessage --> TopicExchange
```

Sources: [guidance/visual/_exchange.py:15-68](), [guidance/registry/__init__.py:1-4](), [guidance/metrics/__init__.py:1-4]()

## Core State Management

Guidance's immutable model design maintains state throughout the execution flow:

```mermaid
classDiagram
    class Model {
        +_interpreter: Interpreter
        +_active_blocks: dict
        +token_count: int
        +__add__(other): Model
        +copy(): Model
        +set(key, value): Model
        +get(key): Any
    }
    
    class State {
        +captures: dict
        +prompt: str
        +images: list
        +audio: list
        +videos: list
    }
    
    class Block {
        +name: str
        +opener: Union[str,Function,ASTNode]
        +closer: Union[str,Function,ASTNode]
    }
    
    class RoleBlock {
        +role: str
    }
    
    Model --> State: contains
    Model --> Block: tracks active
    Block <|-- RoleBlock
```

Sources: [guidance/models/_base/_model.py:61-306](), [guidance/library/_block.py:7-24](), [guidance/library/_role.py:6-60]()

## Tool Integration System

Guidance includes a system for tools that can be called during generation:

```mermaid
graph TD
    subgraph "Tool System"
        Tool["Tool Class"]
        ToolDefinition["Tool Definition"]
        ToolGrammar["Tool Grammar"]
        ToolCall["Tool Call"]
        Function["Python Function"]
    end
    
    subgraph "Generation Flow"
        Prompt["User Prompt"]
        Generation["Text Generation"]
        Pattern["Tool Pattern Match"]
        Execution["Tool Execution"]
        Result["Tool Result"]
        Response["Final Response"]
    end
    
    Tool --> ToolDefinition
    ToolDefinition --> ToolGrammar
    ToolDefinition --> ToolCall
    Function --> Tool
    
    Prompt --> Generation
    Generation --> Pattern
    Pattern --> Execution
    Execution --> Result
    Result --> Response
    
    ToolGrammar --> Pattern
    ToolCall --> Execution
```

Sources: [guidance/library/_gen.py:99-176](), [guidance/library/_tool.py]()

## Performance Considerations

Guidance's architecture offers performance advantages over traditional prompting:

1. **Token Healing**: Deals with tokenization boundary issues automatically
2. **Batched Non-Generated Text**: Text that isn't generated is batched for efficiency
3. **Model Cache Reuse**: For local models, the KV cache is preserved during tool calls
4. **Minimal Parsing Overhead**: Grammar-based approach avoids intermediate parsing steps

Sources: [README.md:99-105](), [README.md:598-606]()

## Practical Example Execution

To illustrate how these components work together, here's a typical execution flow for a guidance program:

```mermaid
sequenceDiagram
    participant User
    participant GuidanceFunction
    participant Model
    participant Engine
    participant TokenParser
    
    User->>GuidanceFunction: Call with arguments
    GuidanceFunction->>Model: model + "text" + gen()
    Model->>Engine: Create TokenParser and run grammar
    Engine->>TokenParser: Initialize with grammar
    
    loop Token Generation
        Engine->>TokenParser: advance()
        TokenParser-->>Engine: Get constraints mask
        Engine->>Engine: Apply sampling
        Engine->>TokenParser: Submit token
        TokenParser->>TokenParser: Parse and validate
        alt Valid generation
            TokenParser-->>Engine: Accept token
        else Invalid generation
            TokenParser-->>Engine: Request different token
        end
    end
    
    TokenParser-->>Engine: Return captures
    Engine-->>Model: Update state with captures
    Model-->>GuidanceFunction: Return new model instance
    GuidanceFunction-->>User: Return result
```

Sources: [notebooks/anachronism.ipynb:102-126](), [notebooks/proverb.ipynb:51-70]()

---

# Page: Grammar System

# Grammar System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/_ast.py](guidance/_ast.py)
- [guidance/_grammar.py](guidance/_grammar.py)
- [guidance/_parser.py](guidance/_parser.py)
- [guidance/library/_ebnf.py](guidance/library/_ebnf.py)
- [guidance/models/_base/__init__.py](guidance/models/_base/__init__.py)
- [guidance/models/_base/_state.py](guidance/models/_base/_state.py)
- [guidance/models/_engine/__init__.py](guidance/models/_engine/__init__.py)
- [guidance/models/_engine/_state.py](guidance/models/_engine/_state.py)
- [tests/model_specific/llama_cpp_tests/test_chat_templates.py](tests/model_specific/llama_cpp_tests/test_chat_templates.py)

</details>



## Purpose and Scope

The Grammar System is the core component of guidance that enables constrained text generation. It provides a structured way to define generation constraints through grammar nodes and parses model output to ensure it conforms to specified patterns. This system bridges user-friendly APIs with low-level parsing engines to enforce structural constraints on language model outputs.

For information about how grammars execute with language models, see [Execution Flow](#2.2). For details about JSON schema-based generation, see [JSON and Structured Output](#5).

## Grammar Node Architecture

The grammar system is built around an Abstract Syntax Tree (AST) where each node represents a constraint or generation pattern. All grammar nodes inherit from the base `GrammarNode` class.

### Core Node Hierarchy

```mermaid
graph TB
    GrammarNode["GrammarNode (Base)"]
    
    GrammarNode --> LiteralNode["LiteralNode"]
    GrammarNode --> RegexNode["RegexNode"] 
    GrammarNode --> SelectNode["SelectNode"]
    GrammarNode --> JoinNode["JoinNode"]
    GrammarNode --> RepeatNode["RepeatNode"]
    GrammarNode --> RuleNode["RuleNode"]
    GrammarNode --> SubgrammarNode["SubgrammarNode"]
    GrammarNode --> JsonNode["JsonNode"]
    GrammarNode --> SpecialToken["SpecialToken"]
    GrammarNode --> SubstringNode["SubstringNode"]
    GrammarNode --> RuleRefNode["RuleRefNode"]
    
    LiteralNode --> |"Fixed text"| Example1["'Hello World'"]
    RegexNode --> |"Pattern matching"| Example2["r'[0-9]+'"]
    SelectNode --> |"Choose from options"| Example3["['yes', 'no', 'maybe']"]
    RuleNode --> |"Named capture with attributes"| Example4["gen(name='output')"]
```

**Sources:** [guidance/_ast.py:215-600]()

### Node Properties and Behaviors

Each `GrammarNode` has key properties that determine how it can be used in grammar compilation:

| Property | Purpose | Impact on Compilation |
|----------|---------|----------------------|
| `is_null` | Returns true for empty-string-only matches | Optimization during simplification |
| `is_allowed_in_lark_terminal` | Can be compiled to regex | Determines terminal vs rule generation |
| `is_allowed_in_lark_rule_with_attrs` | Can have capture/temperature attributes | Enables advanced rule features |

**Sources:** [guidance/_ast.py:218-241]()

## Grammar Construction API

The user-facing API in `guidance/_grammar.py` provides functions that create grammar nodes with a clean, intuitive interface.

### Core Construction Functions

```mermaid
graph LR
    UserAPI["User API Functions"]
    ASTNodes["Grammar Nodes"]
    
    UserAPI --> string["string()"] --> LiteralNode
    UserAPI --> regex["regex()"] --> RegexNode  
    UserAPI --> gen["gen()"] --> RuleNode1["RuleNode(RegexNode)"]
    UserAPI --> select["select()"] --> RuleNode2["RuleNode(SelectNode)"]
    UserAPI --> repeat["repeat()"] --> RuleNode3["RuleNode(RepeatNode)"]
    
    string --> |"Fixed text literals"| LiteralNode
    regex --> |"Pattern constraints"| RegexNode
    gen --> |"Generation with constraints"| RuleNode1
    select --> |"Multiple choice selection"| RuleNode2
    repeat --> |"Repetition patterns"| RuleNode3
```

**Sources:** [guidance/_grammar.py:17-142]()

### Advanced Construction Functions

The API also provides functions for advanced grammar composition:

- `token_limit()` - Sets token limits for grammar portions [guidance/_grammar.py:145-156]()
- `with_temperature()` - Controls sampling temperature [guidance/_grammar.py:158-173]()
- `capture()` - Named capture of generated content [guidance/_grammar.py:175-180]()
- `subgrammar()` - Embedded sub-grammars with optional skip patterns [guidance/_grammar.py:182-196]()

## Parser Implementation

The parsing system consists of two main components that handle different execution contexts.

### Parser Architecture

```mermaid
graph TB
    Grammar["Grammar String (EBNF)"] --> TokenParser
    Grammar --> ByteParser
    
    subgraph "TokenParser Flow"
        TokenParser --> llguidance["llguidance.LLInterpreter"]
        llguidance --> Tokenizer["Model Tokenizer"]
        llguidance --> Mask["Token Mask Generation"]
        Mask --> ModelEngine["Model Engine"]
    end
    
    subgraph "ByteParser Flow"  
        ByteParser --> ByteTokenizer["ByteTokenizer"]
        ByteParser --> ByteMask["Byte Mask Generation"]
        ByteMask --> Validation["Byte-level Validation"]
    end
    
    TokenParser --> |"Model Integration"| Results["Constrained Generation"]
    ByteParser --> |"String Matching"| Results
```

**Sources:** [guidance/_parser.py:27-191](), [guidance/_parser.py:200-359]()

### TokenParser Implementation

The `TokenParser` class handles integration with language models through the `llguidance` library:

- **Initialization**: Creates `llguidance.LLInterpreter` with tokenizer and grammar [guidance/_parser.py:29-48]()
- **Processing**: Manages prompt processing and token advancement [guidance/_parser.py:56-66]()
- **Masking**: Generates valid token masks for constrained generation [guidance/_parser.py:116-119]()
- **State Management**: Tracks completion and backtracking [guidance/_parser.py:50-54]()

### ByteParser Implementation  

The `ByteParser` class provides byte-level parsing for string matching and testing:

- **Byte Consumption**: Validates input byte-by-byte against grammar [guidance/_parser.py:268-313]()
- **State Tracking**: Maintains position and generation data [guidance/_parser.py:217-221]()
- **Capture Management**: Handles variable capture during parsing [guidance/_parser.py:325-358]()

## Grammar Compilation and Serialization

Grammars are compiled into EBNF format compatible with the `llguidance` parsing backend.

### Compilation Process

```mermaid
graph LR
    GrammarNodes["Grammar AST"] --> LarkSerializer
    LarkSerializer --> EBNFGrammar["EBNF Grammar String"]
    EBNFGrammar --> llguidance["llguidance.LLInterpreter"]
    
    subgraph "Serialization Details"
        LarkSerializer --> RuleGeneration["Rule Generation"]
        LarkSerializer --> NameNormalization["Name Normalization"] 
        LarkSerializer --> AttributeHandling["Attribute Serialization"]
        LarkSerializer --> SpecialNodes["Special Node Handling"]
    end
    
    RuleGeneration --> |"Terminal vs Non-terminal"| EBNFGrammar
    NameNormalization --> |"snake_case/UPPER_CASE"| EBNFGrammar
    AttributeHandling --> |"capture, temperature, max_tokens"| EBNFGrammar
    SpecialNodes --> |"JSON, Lark, Subgrammars"| EBNFGrammar
```

**Sources:** [guidance/_ast.py:608-757]()

### LarkSerializer Implementation

The `LarkSerializer` class converts the grammar AST into EBNF format:

- **Rule Management**: Tracks rule names and prevents conflicts [guidance/_ast.py:612-614]()
- **Node Visiting**: Recursive traversal of grammar tree [guidance/_ast.py:638-742]()
- **Attribute Serialization**: Handles capture, temperature, and token limits [guidance/_ast.py:654-673]()
- **Special Node Handling**: JSON schemas, Lark grammars, and subgrammars [guidance/_ast.py:677-687]()

### JSON Schema Integration

The `JsonNode` class provides seamless JSON schema support:

```mermaid
graph LR
    JSONSchema["JSON Schema"] --> JsonNode
    JsonNode --> llguidance_json["_llguidance_json"]
    llguidance_json --> LLMatcher["LLMatcher.grammar_from_json_schema"]
    LLMatcher --> ValidationWarnings["Schema Validation"]
    LLMatcher --> EBNFOutput["EBNF Grammar"]
```

**Sources:** [guidance/_ast.py:565-600]()

## Integration with Language Models

The grammar system integrates with language models through the interpreter pattern, where different model backends implement grammar support differently.

### Model Integration Points

- **Local Models**: Full grammar support with token-level constraints via `TokenParser`
- **Remote APIs**: "Optimistic running" with grammar validation via `ByteParser`  
- **Tokenizer Interface**: Unified tokenization through model-specific tokenizer adapters

For detailed information about model integration, see [Model Backends](#3).

**Sources:** [guidance/_parser.py:27-48](), [guidance/models/_engine/_tokenizer.py:1]()

---

# Page: Execution Flow

# Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/__init__.py](guidance/__init__.py)
- [guidance/_grammar.py](guidance/_grammar.py)
- [guidance/_parser.py](guidance/_parser.py)
- [guidance/_utils.py](guidance/_utils.py)

</details>



This document explains how guidance programs execute and interact with language models, covering the complete flow from user-defined guidance functions to constrained token generation. This includes the transformation of grammar definitions into parser constraints, the token generation loop, and state management across different model backends.

For information about the grammar system itself, see [Grammar System](#2.1). For details about specific model backends, see [Model Backends](#3).

## Overview

The guidance execution flow transforms user-defined functions decorated with `@guidance` into constrained language model generation. The process involves several key stages: grammar compilation, parser initialization, token generation loops, and result capture.

## High-Level Execution Flow

The execution flow can be understood as a pipeline that transforms high-level guidance constructs into low-level token constraints:

### Execution Pipeline Diagram

```mermaid
graph TD
    A["User Function"] --> B["@guidance decorator"]
    B --> C["Grammar AST Creation"]
    C --> D["Parser Initialization"]
    D --> E["Token Generation Loop"]
    E --> F["Constraint Enforcement"]
    F --> G["Result Capture"]
    G --> H["Model State Update"]
    
    subgraph "Grammar Layer"
        C
        I["gen(), select(), etc."]
        I --> C
    end
    
    subgraph "Parser Layer"
        D
        J["TokenParser"]
        K["ByteParser"]
        L["llguidance.LLInterpreter"]
        D --> J
        D --> K
        J --> L
        K --> L
    end
    
    subgraph "Model Layer"
        E
        F
        M["Model Backend"]
        N["Token Sampling"]
        E --> M
        M --> N
        N --> F
    end
```

Sources: [guidance/__init__.py:14-23](), [guidance/_grammar.py:25-56](), [guidance/_parser.py:27-49]()

## Grammar Compilation

When a guidance function is called, it first compiles the function body into a grammar specification that can be interpreted by the parsing engine.

### Grammar Node Creation

The grammar compilation process transforms guidance function calls into AST nodes:

```mermaid
graph LR
    A["gen(regex='[0-9]+')"] --> B["RuleNode"]
    C["select(['a', 'b', 'c'])"] --> D["RuleNode with SelectNode"]
    E["'literal text'"] --> F["LiteralNode"]
    
    subgraph "AST Nodes"
        B
        D
        F
        G["RegexNode"]
        H["RepeatNode"]
    end
    
    B --> I["Grammar String"]
    D --> I
    F --> I
    G --> I
    H --> I
```

The core grammar functions create specific AST node types:

- `gen()` creates `RuleNode` with optional regex constraints [guidance/_grammar.py:25-56]()
- `select()` creates `RuleNode` containing `SelectNode` [guidance/_grammar.py:59-114]()
- `repeat()` creates `RuleNode` with `RepeatNode` [guidance/_grammar.py:117-142]()
- String literals become `LiteralNode` instances [guidance/_grammar.py:17-18]()

Sources: [guidance/_grammar.py:25-142](), [guidance/_ast.py]()

## Parser Initialization

Once the grammar is compiled, the system initializes the appropriate parser based on the model backend and execution mode.

### Parser Selection and Initialization

```mermaid
graph TD
    A["Grammar String"] --> B{"Model Backend Type"}
    B -->|"Local Models"| C["TokenParser"]
    B -->|"Remote APIs"| D["ByteParser"]
    
    C --> E["llguidance.LLInterpreter"]
    D --> F["ByteTokenizer"]
    F --> G["TokenParser"]
    G --> E
    
    E --> H["Parser Ready"]
    
    subgraph "TokenParser Components"
        I["Tokenizer"]
        J["ThreadPoolExecutor"]
        K["Generator State"]
        C --> I
        C --> J
        C --> K
    end
```

The `TokenParser` is initialized with several key components [guidance/_parser.py:29-49]():

- Grammar string from compiled AST
- Model-specific tokenizer 
- `llguidance.LLInterpreter` for constraint enforcement
- ThreadPoolExecutor for async mask computation
- Generator for managing parse state

The `ByteParser` provides a higher-level interface for scenarios where token-level control isn't available [guidance/_parser.py:200-216]().

Sources: [guidance/_parser.py:27-49](), [guidance/_parser.py:200-216]()

## Token Generation Loop

The core execution happens in the token generation loop, where the parser alternates between computing constraints and processing tokens.

### Token Generation State Machine

```mermaid
stateDiagram-v2
    [*] --> ProcessPrompt: "Initial prompt"
    ProcessPrompt --> ComputeMask: "Prompt processed"
    ComputeMask --> WaitToken: "Mask ready"
    WaitToken --> ValidateToken: "Token received"
    ValidateToken --> CommitToken: "Token valid"
    ValidateToken --> Error: "Invalid token"
    CommitToken --> ComputeMask: "Continue generation"
    ComputeMask --> Stop: "Grammar complete"
    Stop --> [*]
    
    note right of ComputeMask: "llguidance.LLInterpreter\ncomputes valid tokens"
    note right of ValidateToken: "Check token against\ncomputed mask"
    note right of CommitToken: "Update parser state,\ncompute backtrack/ff_tokens"
```

The token generation loop in `TokenParser._parse()` implements this state machine [guidance/_parser.py:121-174]():

1. **Compute Mask**: Uses `llguidance.LLInterpreter.compute_mask()` to determine valid next tokens
2. **Wait for Token**: Yields control to caller with mask and response data
3. **Validate Token**: Checks received token against computed mask
4. **Commit Token**: Updates parser state and computes any required backtracking or fast-forward tokens
5. **Continue or Stop**: Either loops back to compute next mask or terminates if grammar is complete

Sources: [guidance/_parser.py:121-174](), [guidance/_parser.py:116-119]()

## State Management and Captures

During execution, the system maintains state for both the parsing process and captured variables from the guidance program.

### Capture Processing

```mermaid
graph TD
    A["LLInterpreterResponse"] --> B["Extract capture_groups"]
    B --> C{"List append mode?"}
    C -->|"Yes"| D["Append to list"]
    C -->|"No"| E["Direct assignment"]
    D --> F["Update _variables"]
    E --> F
    F --> G["Update _variables_log_probs"]
    
    subgraph "Capture Types"
        H["String captures"]
        I["Byte captures"]
        J["List captures"]
    end
    
    B --> H
    B --> I  
    B --> J
```

The capture system processes variables defined in guidance programs [guidance/_parser.py:328-358]():

- Extracts capture groups from `LLInterpreterResponse`
- Handles both single values and list append mode
- Converts bytes to UTF-8 strings when possible
- Maintains log probabilities for captured content
- Updates model state with captured variables

Sources: [guidance/_parser.py:328-358](), [guidance/_parser.py:325-326]()

## Execution Modes

The guidance system supports different execution modes depending on the model backend and constraints.

### Local vs Remote Execution

```mermaid
graph TB
    subgraph "Local Model Execution"
        A["TokenParser"] --> B["Direct Token Control"]
        B --> C["Full Grammar Enforcement"]
        C --> D["Immediate Validation"]
    end
    
    subgraph "Remote API Execution"
        E["ByteParser"] --> F["Byte-level Parsing"]
        F --> G["Optimistic Generation"]
        G --> H["Post-hoc Validation"]
    end
    
    subgraph "Shared Components"
        I["llguidance.LLInterpreter"]
        J["Grammar Constraints"]
        K["Capture Processing"]
    end
    
    A --> I
    E --> I
    C --> J
    G --> J
    D --> K
    H --> K
```

**Local Model Execution** (TokenParser):
- Direct control over token generation
- Real-time constraint enforcement
- Immediate invalid token detection
- Full backtracking and fast-forward support

**Remote API Execution** (ByteParser):
- Byte-level constraint checking
- Optimistic generation with validation
- Limited backtracking capabilities
- Fallback error handling

Sources: [guidance/_parser.py:27-191](), [guidance/_parser.py:200-324]()

## Error Handling and Recovery

The execution flow includes comprehensive error handling for various failure modes.

### Error Types and Recovery

```mermaid
graph TD
    A["Execution Errors"] --> B["TokenParserException"]
    A --> C["ByteParserException"]
    A --> D["InvalidTokenException"]
    
    B --> E["Parser state errors"]
    B --> F["Stop reason validation"]
    
    C --> G["Byte validation errors"]
    C --> H["State mismatch errors"]
    
    D --> I["Token constraint violations"]
    D --> J["Valid token suggestions"]
    
    subgraph "Recovery Actions"
        K["Cleanup parser state"]
        L["Provide error context"]
        M["Suggest valid alternatives"]
    end
    
    E --> K
    F --> K
    G --> L
    H --> L
    I --> M
    J --> M
```

The error handling system provides several exception types [guidance/_parser.py:14-25](), [guidance/_parser.py:192-198]():

- `TokenParserException`: General parser state errors
- `InvalidTokenException`: Token constraint violations with valid alternatives
- `ByteParserException`: Byte-level parsing errors with context

Each exception type includes relevant context to help diagnose and recover from errors.

Sources: [guidance/_parser.py:14-25](), [guidance/_parser.py:163-190](), [guidance/_parser.py:192-324]()

---

# Page: Model Backends

# Model Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/_schema.py](guidance/_schema.py)
- [guidance/models/__init__.py](guidance/models/__init__.py)
- [guidance/models/_base/_interpreter.py](guidance/models/_base/_interpreter.py)
- [guidance/models/_base/_model.py](guidance/models/_base/_model.py)
- [guidance/models/_engine/_engine.py](guidance/models/_engine/_engine.py)
- [guidance/models/_engine/_interpreter.py](guidance/models/_engine/_interpreter.py)
- [guidance/models/_llama_cpp.py](guidance/models/_llama_cpp.py)
- [guidance/models/_mock.py](guidance/models/_mock.py)
- [guidance/models/_transformers.py](guidance/models/_transformers.py)

</details>



## Purpose and Scope

This document explains the model backend system in the Guidance framework, which provides a unified interface to various language models. Model backends handle the integration with both local (Transformers, LlamaCpp) and remote (OpenAI) language models, allowing the core Guidance grammar system to work consistently across different model types. For information about how these backends are utilized in the execution flow, see [Execution Flow](#2.2).

## Overview

The model backend system is designed with a layered architecture that abstracts away the implementation details of specific language models, providing a consistent interface for the Guidance framework. This enables users to easily switch between different model implementations while maintaining the same code structure.

```mermaid
graph TB
    subgraph "User Interface Layer"
        Model["Model (_base/_model.py)"]
    end
    
    subgraph "Interpreter Layer"
        EngineInterpreter["EngineInterpreter"]
        Llama3VisionInterpreter["Llama3VisionInterpreter"]
        Phi3VisionInterpreter["Phi3VisionInterpreter"]
        OpenAIInterpreter["OpenAIInterpreter"]
    end
    
    subgraph "Local Model Backends"
        LlamaCpp["LlamaCpp (_llama_cpp.py)"]
        Transformers["Transformers (_transformers.py)"]
        Mock["Mock (_mock.py)"]
        
        LlamaCppEngine["LlamaCppEngine"]
        TransformersEngine["TransformersEngine"]
        MockEngine["MockEngine"]
        
        LlamaCppTokenizer["LlamaCppTokenizer"]
        TransformersTokenizer["TransformersTokenizer"]
        MockTokenizer["MockTokenizer"]
    end
    
    subgraph "Remote Model Backends"
        OpenAI["OpenAI (_openai.py)"]
    end
    
    subgraph "External Dependencies"
        llama_cpp_lib["llama-cpp-python"]
        transformers_lib["transformers"]
        openai_api["OpenAI API"]
    end

    Model --> EngineInterpreter
    Model --> Llama3VisionInterpreter
    Model --> Phi3VisionInterpreter
    Model --> OpenAIInterpreter
    
    LlamaCpp --> LlamaCppEngine
    Transformers --> TransformersEngine
    Mock --> MockEngine
    OpenAI --> OpenAIInterpreter
    
    LlamaCppEngine --> LlamaCppTokenizer
    TransformersEngine --> TransformersTokenizer
    MockEngine --> MockTokenizer
    
    LlamaCppEngine --> llama_cpp_lib
    TransformersEngine --> transformers_lib
    OpenAIInterpreter --> openai_api
```

Sources:
- [guidance/models/_base/_model.py:63-309]()
- [guidance/models/_engine/_engine.py:70-481]()
- [guidance/models/__init__.py:1-33]()
- [guidance/models/_llama_cpp.py:224-251]()
- [guidance/models/_transformers.py:646-691]()
- [guidance/models/_mock.py:162-187]()

## Core Architecture

The model backend system consists of four main layers:

1. **Model Class**: The high-level interface that users interact with
2. **Interpreter Layer**: Handles AST node processing and state management  
3. **Engine Class**: Handles the actual inference computation for local models
4. **Tokenizer**: Manages conversion between text and token IDs

### Model Class

The `Model` class in [guidance/models/_base/_model.py]() serves as the base class for all model implementations. It provides a unified interface for interacting with language models.

```mermaid
classDiagram
    class Model {
        +echo: bool
        +_interpreter: Interpreter
        +token_count: int
        +_id: int
        +_parent: Optional[Model]
        +__add__(other): Model
        +copy(): Model
        +set(key, value): Model
        +get(key, default): Any
        +stream(): ModelStream
        +_apply_node(node): Model
    }
    
    class Interpreter {
        +state: State
        +default_sampling_params: SamplingParams
        +run(node): Iterator[OutputAttr]
    }
    
    class State {
        +captures: dict
        +prompt: str
        +active_role: Optional[str]
    }
    
    Model --> Interpreter: uses
    Interpreter --> State: maintains
```

The `Model` class provides methods for:
- Adding content via `__add__()` which processes AST nodes through the interpreter
- Managing captured variables through `get()`, `set()`, and `remove()` methods  
- Creating immutable copies with `copy()`
- Streaming results with `stream()` which returns a `ModelStream`
- Tracing execution for visualization and debugging

Sources:
- [guidance/models/_base/_model.py:63-309]()
- [guidance/models/_base/_interpreter.py:33-36]()
- [guidance/models/_base/_state.py]()

### Interpreter Layer

The interpreter layer processes AST nodes and manages model state. The base `Interpreter` class is extended by specific implementations like `EngineInterpreter` for local models.

```mermaid
classDiagram
    class Interpreter {
        +state: State
        +default_sampling_params: SamplingParams
        +run(node): Iterator[OutputAttr]
        +text(node): Iterator[OutputAttr]
        +grammar(node): Iterator[OutputAttr]
        +role_start(node): Iterator[OutputAttr]
        +role_end(node): Iterator[OutputAttr]
    }
    
    class EngineInterpreter {
        +engine: Engine
        +chat_template: ChatTemplate
        +__deepcopy__(memo): EngineInterpreter
        +get_role_start(role): str
        +get_role_end(role): str
    }
    
    class Llama3VisionInterpreter {
        +image_blob(node): Iterator[OutputAttr]
    }
    
    class Phi3VisionInterpreter {
        +image_blob(node): Iterator[OutputAttr]
    }
    
    Interpreter <|-- EngineInterpreter
    EngineInterpreter <|-- Llama3VisionInterpreter
    EngineInterpreter <|-- Phi3VisionInterpreter
```

### Engine Class

The `Engine` class is responsible for the actual inference computation for local models. It implements the core generation loop with grammar constraints.

```mermaid
classDiagram
    class Engine {
        +tokenizer: Tokenizer
        +metrics: GuidanceEngineMetrics
        +enable_backtrack: bool
        +enable_ff_tokens: bool
        +enable_monitoring: bool
        +__call__(state, grammar, ensure_bos_token, echo): Iterator[EngineResponse]
        +get_logits(token_ids, include_all_uncached_tokens): np.ndarray
        +get_next_token_with_top_k(logits, token_ids, mask, temperature): EngineOutput
    }
    
    class LlamaCppEngine {
        +model_obj: llama_cpp.Llama
        +_context: _LlamaBatchContext
        +_cached_token_ids: list[int]
        +_cached_logits: np.ndarray
        +get_logits(token_ids): np.ndarray
    }
    
    class TransformersEngine {
        +model_obj: PreTrainedModel
        +device: torch.device
        +_past_key_values: transformers.Cache
        +_cached_token_ids: list[int]
        +_cached_logits: np.ndarray
        +get_logits(token_ids): np.ndarray
    }
    
    class MockEngine {
        +byte_patterns: list[bytes]
        +force: bool
        +called_temperatures: list[float]
        +get_logits(token_ids): np.ndarray
    }
    
    Engine <|-- LlamaCppEngine
    Engine <|-- TransformersEngine  
    Engine <|-- MockEngine
    Engine --> Tokenizer: uses
```

The `Engine` class handles:
- Grammar-constrained token generation using the TokenParser
- Computing logits from the underlying model
- Sampling tokens with temperature and top-k/top-p filtering
- Tracking generation metrics and performance

Sources:
- [guidance/models/_engine/_engine.py:70-481]()
- [guidance/models/_engine/_interpreter.py:16-137]()
- [guidance/models/_llama_cpp.py:87-222]()
- [guidance/models/_transformers.py:363-644]()
- [guidance/models/_mock.py:72-160]()

## Supported Model Backends

Guidance currently supports the following model backends:

### Local Models

#### Transformers

The `Transformers` model backend integrates with Hugging Face's Transformers library, allowing the use of a wide range of locally hosted models. It supports both slow and fast tokenizers and handles various model architectures.

```python
import guidance
model = guidance.models.Transformers("microsoft/DialoGPT-medium")
```

Key features:
- Supports any `AutoModelForCausalLM` compatible model
- Automatic tokenizer detection with fallback to fast tokenizers
- Vision model support with `Llama3VisionInterpreter` and `Phi3VisionInterpreter`
- KV-cache management for efficient inference
- Byte-level token handling for precise grammar constraints

Sources:
- [guidance/models/__init__.py:6]()
- [guidance/models/_transformers.py:646-691]()
- [guidance/models/_transformers.py:363-450]()

#### LlamaCpp

The `LlamaCpp` model backend provides bindings to the `llama-cpp-python` library, which offers efficient CPU and GPU inference for GGUF-format models.

```python
import guidance
model = guidance.models.LlamaCpp("path/to/model.gguf", n_ctx=4096, n_gpu_layers=32)
```

Key features:
- Direct integration with `llama_cpp.Llama` objects
- Efficient batch processing with `_LlamaBatchContext`
- KV-cache management for context reuse
- Model path resolution from environment variables or config files
- GPU acceleration support via `n_gpu_layers` parameter

Sources:
- [guidance/models/__init__.py:7]()
- [guidance/models/_llama_cpp.py:224-251]()
- [guidance/models/_llama_cpp.py:87-222]()

#### Mock

The `Mock` model backend is used for testing purposes. It simulates model behavior with configurable byte patterns and can force specific generation patterns.

```python
import guidance
model = guidance.models.Mock(byte_patterns=["hello world", "test pattern"], force=True)
```

Key features:
- Configurable byte patterns that influence token generation
- `ByteTrie` implementation for efficient pattern matching  
- Greedy tokenization with all single bytes and lowercase letter pairs
- Temperature tracking for testing sampling behavior
- Deterministic generation for reproducible tests

Sources:
- [guidance/models/__init__.py:8]()
- [guidance/models/_mock.py:162-187]()
- [guidance/models/_mock.py:189-247]()

### Remote Models

#### OpenAI

The `OpenAI` model backend connects to OpenAI's API, allowing the use of models like GPT-3.5 and GPT-4. Unlike local models, it uses "optimistic running" where the grammar is speculatively executed.

```python
import guidance
model = guidance.models.OpenAI("gpt-4", api_key="your-api-key")
```

Key features:
- Chat and completion API support
- Streaming response handling
- Function calling and tool integration
- Optimistic grammar execution for faster response times
- Built-in retry logic and error handling

Sources:
- [guidance/models/__init__.py:20]()
- [guidance/models/_openai.py]()

## Implementation Details

### Model Instantiation

Model instantiation follows a consistent pattern across different backends, where the concrete model class creates the appropriate engine, tokenizer, and interpreter.

#### Local Model Instantiation Flow

```mermaid
sequenceDiagram
    participant User
    participant LlamaCpp
    participant LlamaCppEngine
    participant LlamaCppTokenizer
    participant EngineInterpreter
    participant llama_cpp_lib["llama-cpp-python"]

    User->>LlamaCpp: "LlamaCpp(model_path, **kwargs)"
    LlamaCpp->>LlamaCppEngine: "LlamaCppEngine(model, **kwargs)"
    LlamaCppEngine->>llama_cpp_lib: "llama_cpp.Llama(model_path, logits_all=True)"
    llama_cpp_lib-->>LlamaCppEngine: "model_obj"
    LlamaCppEngine->>LlamaCppTokenizer: "LlamaCppTokenizer(model_obj, chat_template)"
    LlamaCppTokenizer->>llama_cpp_lib: "llama_model_get_vocab(model_obj.model)"
    llama_cpp_lib-->>LlamaCppTokenizer: "vocab"
    LlamaCppTokenizer-->>LlamaCppEngine: "tokenizer"
    LlamaCppEngine-->>LlamaCpp: "engine"
    LlamaCpp->>EngineInterpreter: "EngineInterpreter(engine, default_sampling_params)"
    EngineInterpreter-->>LlamaCpp: "interpreter"
    LlamaCpp-->>User: "model"
```

#### Transformers Model Instantiation Flow

```mermaid
sequenceDiagram
    participant User
    participant Transformers
    participant TransformersEngine
    participant TransformersTokenizer
    participant transformers_lib["transformers"]

    User->>Transformers: "Transformers(model_name, **kwargs)"
    Transformers->>TransformersEngine: "TransformersEngine(model, tokenizer, **kwargs)"
    TransformersEngine->>transformers_lib: "AutoModelForCausalLM.from_pretrained(model)"
    transformers_lib-->>TransformersEngine: "model_obj"
    TransformersEngine->>transformers_lib: "AutoTokenizer.from_pretrained(model)"
    transformers_lib-->>TransformersEngine: "hf_tokenizer"
    TransformersEngine->>TransformersTokenizer: "TransformersTokenizer(hf_tokenizer, chat_template)"
    TransformersTokenizer-->>TransformersEngine: "tokenizer"
    TransformersEngine-->>Transformers: "engine"
    Transformers-->>User: "model"
```

Sources:
- [guidance/models/_llama_cpp.py:224-251]()
- [guidance/models/_transformers.py:646-691]()
- [guidance/models/_llama_cpp.py:90-149]()
- [guidance/models/_transformers.py:364-450]()

### Tokenization Implementation

Each model backend implements tokenization differently based on the underlying library's capabilities. All tokenizers integrate with `llguidance` for efficient grammar parsing.

#### LlamaCpp Tokenization

The `LlamaCppTokenizer` directly uses the vocab from the loaded model:

```mermaid
flowchart TD
    A["LlamaCppTokenizer.__init__()"] --> B["llama_model_get_vocab(model_obj.model)"]
    B --> C["llguidance.llamacpp.lltokenizer_from_vocab(vocab)"]
    C --> D["Extract chat_template from model metadata"]
    D --> E["super().__init__(ll_tokenizer, chat_template, bos_token_id)"]
```

#### Transformers Tokenization

The `TransformersTokenizer` handles both fast and slow tokenizers with fallback strategies:

```mermaid
flowchart TD
    A["TransformersTokenizer.__init__()"] --> B{"Is PreTrainedTokenizerFast?"}
    B -->|Yes| C["llguidance.hf.from_tokenizer(hf_tokenizer)"]
    B -->|No| D["_byte_tokens(hf_tokenizer)"]
    D --> E["TokenizerWrappable(...).as_ll_tokenizer()"]
    C --> F["Extract chat_template"]
    E --> F
    F --> G["super().__init__(ll_tokenizer, chat_template, bos_token_id)"]
```

The byte token extraction process handles various tokenizer types:

| Tokenizer Type | Method | Description |
|----------------|--------|-------------|
| With `byte_decoder` | `_byte_tokens_from_byte_decoder()` | Uses existing byte mapping |
| With `sp_model` | `_byte_tokens_from_sp_model()` | SentencePiece models |
| Generic | `_byte_tokens_by_encoding_token_strings()` | String-based approach |
| Fallback | `_fallback_byte_decoder()` | Uses GPT-2 byte mapping |

Sources:
- [guidance/models/_llama_cpp.py:63-85]()
- [guidance/models/_transformers.py:56-184]()
- [guidance/models/_transformers.py:186-284]()

### Token Generation

The core functionality of local model backends is grammar-constrained token generation. The `Engine.__call__()` method implements the main generation loop with the `TokenParser`.

#### Generation Loop Flow

```mermaid
flowchart TD
    A["Engine.__call__(state, grammar)"] --> B["tokenizer.encode(state.prompt)"]
    B --> C["TokenParser(grammar, tokenizer, enable_backtrack, enable_ff_tokens)"]
    C --> D["parser.process_prompt(tokens, ensure_bos_token)"]
    D --> E["get_logits(tokens, include_all_uncached_tokens=True)"]
    E --> F["mask_fut.result()"]
    F --> G{"parser.has_pending_stop()"}
    G -->|Yes| H["yield EngineResponse"]
    G -->|No| I["get_next_token_with_top_k(logits, mask, temperature)"]
    I --> J["parser.advance(token_id)"]
    J --> K["Handle backtrack/ff_tokens"]
    K --> L["Update tokens list"]
    L --> E
    H --> M["parser.cleanup()"]

    style A fill:#e1f5fe
    style E fill:#f3e5f5
    style I fill:#e8f5e8
```

#### LlamaCpp Logits Computation

The `LlamaCppEngine.get_logits()` method handles efficient batch processing:

```mermaid
flowchart TD
    A["get_logits(token_ids)"] --> B["Check cached tokens"]
    B --> C["llama_kv_cache_seq_rm(ctx, -1, num_cached, -1)"]
    C --> D["Batch process new tokens"]
    D --> E["llama_decode(ctx, batch)"]
    E --> F["llama_get_logits(ctx)"]
    F --> G["Update metrics and cache"]
    G --> H["Return logits"]

    style D fill:#fff3e0
    style E fill:#e8f5e8
```

#### Transformers Logits Computation

The `TransformersEngine.get_logits()` method manages KV-cache and attention:

```mermaid
flowchart TD
    A["get_logits(token_ids)"] --> B["Check cached tokens and KV-cache"]
    B --> C["Crop obsolete cache entries"]
    C --> D["model_obj(input_ids, past_key_values, position_ids, attention_mask)"]
    D --> E["Extract logits[:, :vocab_size]"]
    E --> F["Update cache and metrics"]
    F --> G["Return logits"]

    style D fill:#fff3e0
    style E fill:#e8f5e8
```

Sources:
- [guidance/models/_engine/_engine.py:130-347]()
- [guidance/models/_llama_cpp.py:151-222]()
- [guidance/models/_transformers.py:464-644]()

## Advanced Features

### Streaming

Model backends support streaming generation, which allows for incremental results to be yielded as they are generated. This is especially useful for long generations where you want to show progress to the user.

```python
import guidance
model = guidance.models.OpenAI("gpt-3.5-turbo")
for partial_result in model.stream() + "Tell me about the solar system":
    print(partial_result)  # Shows incremental results
```

Sources:
- [guidance/models/_base/_model.py:153-378]()

### State Management

Model backends maintain a state that includes the generated text and any captured variables. This state can be manipulated using methods like `set()`, `get()`, and `remove()`.

```python
import guidance
model = guidance.models.OpenAI("gpt-3.5-turbo")
model = model + "The capital of France is {{capital}}"
model = model.set("capital", "Paris")
print(model["capital"])  # Outputs: Paris
```

Sources:
- [guidance/models/_base/_model.py:236-278]()

## Using Model Backends

### Model Selection

When choosing a model backend, consider the following factors:

1. **Deployment Environment**: Local models like Transformers and LlamaCpp can run without internet access, while remote models like OpenAI require an API connection.
2. **Resource Requirements**: Local models require CPU/GPU resources, while remote models offload computation to the cloud.
3. **Capabilities**: Different models have different capabilities in terms of context length, supported features, and quality of generations.
4. **Cost**: Remote models typically incur API costs, while local models have upfront hardware costs but no per-token charges.

### Configuration Options

Model backends support common configuration options and backend-specific parameters:

#### Common Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `echo` | bool | True | Whether to display generated text in notebooks |
| `compute_log_probs` | bool | False | Whether to compute and store log probabilities |
| `chat_template` | str/ChatTemplate | None | Chat template for role-based conversations |
| `enable_backtrack` | bool | True | Allow parser to backtrack on invalid sequences |
| `enable_ff_tokens` | bool | True | Enable fast-forward token optimization |
| `enable_monitoring` | bool | True | Enable performance monitoring |
| `default_sampling_params` | SamplingParams | None | Default sampling parameters (top_k, top_p) |

#### LlamaCpp-Specific Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `n_ctx` | int | Maximum context length |
| `n_batch` | int | Batch size for processing |
| `n_gpu_layers` | int | Number of layers to offload to GPU |
| `verbose` | bool | Enable verbose logging |
| `logits_all` | bool | Compute logits for all tokens (required for guidance) |

#### Transformers-Specific Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `device_map` | str/dict | Device mapping for model layers |
| `trust_remote_code` | bool | Allow execution of remote code |
| `torch_dtype` | torch.dtype | Model precision (float16, bfloat16, etc.) |
| `cache_dir` | str | Directory for caching downloaded models |
| `use_fast` | bool | Use fast tokenizer if available |

#### OpenAI-Specific Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `api_key` | str | OpenAI API key |
| `organization` | str | OpenAI organization ID |
| `base_url` | str | Custom API base URL |
| `timeout` | float | Request timeout in seconds |

Sources:
- [guidance/models/_llama_cpp.py:225-250]()
- [guidance/models/_transformers.py:647-690]()
- [guidance/models/_base/_model.py:64-69]()
- [guidance/models/_engine/_engine.py:79-87]()

## Summary

Model backends in Guidance provide a unified interface to a variety of language models, both local and remote. The layered architecture of model, engine, and tokenizer abstracts away the implementation details of specific models, allowing the core Guidance framework to work consistently across different model types.

The currently supported model backends include Transformers and LlamaCpp for local models, and OpenAI for remote models, with additional backends in development. Each backend has its own strengths and trade-offs in terms of deployment, resource requirements, capabilities, and cost.

---

# Page: Local Models

# Local Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/_schema.py](guidance/_schema.py)
- [guidance/models/_base/_interpreter.py](guidance/models/_base/_interpreter.py)
- [guidance/models/_base/_model.py](guidance/models/_base/_model.py)
- [guidance/models/_engine/_engine.py](guidance/models/_engine/_engine.py)
- [guidance/models/_engine/_interpreter.py](guidance/models/_engine/_interpreter.py)
- [guidance/models/_llama_cpp.py](guidance/models/_llama_cpp.py)
- [guidance/models/_mock.py](guidance/models/_mock.py)
- [guidance/models/_transformers.py](guidance/models/_transformers.py)

</details>



This document covers the local model backends in the guidance library that provide full grammar-based constrained generation capabilities. Local models run inference directly on the host machine and have complete control over the token generation process, enabling precise grammar enforcement and structured output generation.

For information about remote API models (OpenAI, Azure OpenAI, etc.), see [Remote API Models](#3.2). For the overall model architecture, see [Model Backends](#3).

## Overview

Local model backends in guidance provide direct access to language model inference through locally-hosted models. Unlike remote API models that use optimistic parsing patterns, local models implement true constrained generation where the grammar directly controls which tokens are allowed at each generation step.

The guidance library supports three primary local model backends:

| Backend | Purpose | Key Features |
|---------|---------|--------------|
| **LlamaCpp** | Production inference with llama.cpp | Full grammar support, efficient KV caching, batched inference |
| **Transformers** | HuggingFace models integration | Wide model compatibility, GPU support, vision model support |
| **Mock** | Testing and development | Deterministic behavior, pattern matching, lightweight |

Sources: [guidance/models/_llama_cpp.py:1-251](), [guidance/models/_transformers.py:1-691](), [guidance/models/_mock.py:1-248]()

## Architecture Overview

Local models in guidance follow a layered architecture where high-level `Model` classes delegate to `Engine` implementations for inference computation:

```mermaid
graph TD
    subgraph "User Interface"
        LlamaCpp["LlamaCpp"]
        Transformers["Transformers"] 
        Mock["Mock"]
    end
    
    subgraph "Engine Layer"
        LlamaCppEngine["LlamaCppEngine"]
        TransformersEngine["TransformersEngine"]
        MockEngine["MockEngine"]
    end
    
    subgraph "Tokenization Layer"
        LlamaCppTokenizer["LlamaCppTokenizer"]
        TransformersTokenizer["TransformersTokenizer"]
        MockTokenizer["MockTokenizer"]
    end
    
    subgraph "Interpreter Layer"
        EngineInterpreter["EngineInterpreter"]
        Llama3VisionInterpreter["Llama3VisionInterpreter"]
        Phi3VisionInterpreter["Phi3VisionInterpreter"]
    end
    
    subgraph "Base Classes"
        Model["Model"]
        Engine["Engine"]
        Tokenizer["Tokenizer"]
    end
    
    LlamaCpp --> LlamaCppEngine
    Transformers --> TransformersEngine
    Mock --> MockEngine
    
    LlamaCppEngine --> LlamaCppTokenizer
    TransformersEngine --> TransformersTokenizer
    MockEngine --> MockTokenizer
    
    LlamaCppEngine --> EngineInterpreter
    TransformersEngine --> EngineInterpreter
    TransformersEngine --> Llama3VisionInterpreter
    TransformersEngine --> Phi3VisionInterpreter
    MockEngine --> EngineInterpreter
    
    LlamaCpp -.-> Model
    Transformers -.-> Model
    Mock -.-> Model
    
    LlamaCppEngine -.-> Engine
    TransformersEngine -.-> Engine
    MockEngine -.-> Engine
    
    LlamaCppTokenizer -.-> Tokenizer
    TransformersTokenizer -.-> Tokenizer
    MockTokenizer -.-> Tokenizer
```

Sources: [guidance/models/_llama_cpp.py:224-251](), [guidance/models/_transformers.py:646-691](), [guidance/models/_mock.py:162-187](), [guidance/models/_engine/_engine.py:70-128]()

## LlamaCpp Backend

The `LlamaCpp` backend provides integration with the llama.cpp inference engine, offering high-performance local inference with full grammar support.

### Key Components

```mermaid
graph LR
    subgraph "LlamaCpp Implementation"
        LlamaCpp["LlamaCpp"]
        LlamaCppEngine["LlamaCppEngine"]
        LlamaCppTokenizer["LlamaCppTokenizer"]
        LlamaBatchContext["_LlamaBatchContext"]
    end
    
    subgraph "External Dependencies"
        llama_cpp_lib["llama_cpp library"]
        llguidance_llamacpp["llguidance.llamacpp"]
    end
    
    LlamaCpp --> LlamaCppEngine
    LlamaCppEngine --> LlamaCppTokenizer
    LlamaCppEngine --> LlamaBatchContext
    
    LlamaCppEngine --> llama_cpp_lib
    LlamaCppTokenizer --> llguidance_llamacpp
```

### LlamaCppEngine Implementation

The `LlamaCppEngine` class handles model loading, batch processing, and logit computation:

- **Model Loading**: Supports both file paths and pre-initialized `llama_cpp.Llama` objects
- **Batch Processing**: Uses `_LlamaBatchContext` for efficient batched inference
- **KV Cache Management**: Implements sophisticated key-value cache management with sequence-based operations
- **Context Management**: Enforces context length limits and manages token caching

Key methods:
- `get_logits()`: Computes logits for token sequences with caching optimization
- Batch processing through `llama_cpp.llama_batch_init()` and `llama_cpp.llama_decode()`

Sources: [guidance/models/_llama_cpp.py:87-222](), [guidance/models/_llama_cpp.py:46-61]()

### LlamaCppTokenizer Integration

The `LlamaCppTokenizer` wraps llama.cpp's tokenization functionality and integrates with the `llguidance` library for grammar-aware tokenization:

- **Vocab Extraction**: Extracts vocabulary from llama.cpp model using `llama_model_get_vocab()`
- **Grammar Integration**: Creates `llguidance.llamacpp.lltokenizer_from_vocab()` for grammar parsing
- **Chat Template Support**: Automatically extracts chat templates from model metadata

Sources: [guidance/models/_llama_cpp.py:63-85]()

## Transformers Backend

The `Transformers` backend provides integration with HuggingFace transformers, supporting a wide range of models including vision-enabled models.

### Architecture

```mermaid
graph TD
    subgraph "Transformers Implementation"
        Transformers["Transformers"]
        TransformersEngine["TransformersEngine"]
        TransformersTokenizer["TransformersTokenizer"]
    end
    
    subgraph "Vision Support"
        Llama3VisionInterpreter["Llama3VisionInterpreter"]
        Phi3VisionInterpreter["Phi3VisionInterpreter"]
    end
    
    subgraph "Tokenization Strategies"
        FastTokenizer["PreTrainedTokenizerFast\n(via llguidance.hf)"]
        SlowTokenizer["PreTrainedTokenizer\n(via TokenizerWrappable)"]
    end
    
    subgraph "External Dependencies"
        HFTransformers["transformers library"]
        llguidance_hf["llguidance.hf"]
        torch["torch"]
    end
    
    Transformers --> TransformersEngine
    TransformersEngine --> TransformersTokenizer
    
    TransformersEngine --> Llama3VisionInterpreter
    TransformersEngine --> Phi3VisionInterpreter
    
    TransformersTokenizer --> FastTokenizer
    TransformersTokenizer --> SlowTokenizer
    
    TransformersEngine --> HFTransformers
    TransformersTokenizer --> llguidance_hf
    TransformersEngine --> torch
```

### TransformersEngine Features

The `TransformersEngine` provides comprehensive model support with advanced caching:

- **Model Loading**: Automatic model instantiation from HuggingFace Hub or local paths
- **Cache Management**: Supports multiple cache types (`StaticCache`, `HybridCache`, tuple-based caches)
- **Batch Processing**: Handles both batched and individual token processing
- **GPU Support**: Automatic device detection and tensor placement
- **Context Management**: Dynamic context window management with cache resizing

Key features:
- `get_logits()`: Implements sophisticated KV cache management with fallback strategies
- Automatic handling of different transformer architectures
- Support for models with non-standard tokenizer/model vocabulary size mismatches

Sources: [guidance/models/_transformers.py:363-645]()

### Tokenization Strategies

The `TransformersTokenizer` implements multiple tokenization strategies to handle the diversity of HuggingFace tokenizers:

| Strategy | Condition | Implementation |
|----------|-----------|----------------|
| **Fast Tokenizer** | `PreTrainedTokenizerFast` | Uses `llguidance.hf.from_tokenizer()` |
| **Byte Decoder** | Has `byte_decoder` attribute | Uses `_byte_tokens_from_byte_decoder()` |
| **SentencePiece** | Has `sp_model` attribute | Uses `_byte_tokens_from_sp_model()` |
| **Token Encoding** | General fallback | Uses `_byte_tokens_by_encoding_token_strings()` |
| **Fallback Decoder** | Last resort | Uses GPT-2 byte decoder mapping |

Sources: [guidance/models/_transformers.py:56-184]()

### Vision Model Support

The Transformers backend includes specialized interpreters for vision-enabled models:

- **Llama3VisionInterpreter**: Handles `<|image|>` tokens for Llama-3 vision models
- **Phi3VisionInterpreter**: Handles `<|image_N|>` tokens for Phi-3 vision models

Both interpreters convert base64-encoded image data to PIL images and manage image-text interleaving.

Sources: [guidance/models/_engine/_interpreter.py:139-176]()

## Mock Backend

The `Mock` backend provides a lightweight testing implementation that enables deterministic behavior for unit testing and development.

### MockEngine Behavior

```mermaid
graph LR
    subgraph "Mock Architecture"
        Mock["Mock"]
        MockEngine["MockEngine"]
        MockTokenizer["MockTokenizer"]
        ByteTrie["ByteTrie"]
    end
    
    subgraph "Token Generation"
        PatternMatching["Pattern Matching"]
        RandomGeneration["Random Generation"]
        BiasedLogits["Biased Logits"]
    end
    
    Mock --> MockEngine
    MockEngine --> MockTokenizer
    MockTokenizer --> ByteTrie
    
    MockEngine --> PatternMatching
    MockEngine --> RandomGeneration
    MockEngine --> BiasedLogits
```

### Key Features

- **Deterministic Generation**: Uses seeded random number generator for reproducible results
- **Pattern Matching**: Forces generation of predefined byte patterns when `force=True`
- **Vocabulary**: Combines single bytes and lowercase letter pairs for comprehensive coverage
- **Greedy Tokenization**: Implements greedy byte-level tokenization using `ByteTrie`

The `MockEngine` generates logits by:
1. Matching current byte string against predefined patterns
2. Applying exponentially decreasing bias to matching tokens
3. Falling back to random valid Unicode generation

Sources: [guidance/models/_mock.py:72-161](), [guidance/models/_mock.py:189-248]()

## Engine and Interpreter Integration

Local models integrate with the guidance execution system through the `Engine` and `EngineInterpreter` classes.

### Engine Execution Flow

```mermaid
graph TD
    subgraph "Engine Call Flow"
        EngineCall["engine.__call__()"]
        StatePrep["Prepare EngineState"]
        TokenParser["Create TokenParser"]
        InferenceLoop["Inference Loop"]
        GetLogits["get_logits()"]
        NextToken["get_next_token_with_top_k()"]
        ParserAdvance["parser.advance()"]
    end
    
    subgraph "Parser Integration"
        GrammarNode["GrammarNode.ll_grammar()"]
        Mask["Grammar Mask"]
        FFTokens["Force-Forward Tokens"]
        Backtrack["Backtrack Handling"]
    end
    
    EngineCall --> StatePrep
    StatePrep --> TokenParser
    TokenParser --> InferenceLoop
    InferenceLoop --> GetLogits
    GetLogits --> NextToken
    NextToken --> ParserAdvance
    ParserAdvance --> InferenceLoop
    
    TokenParser --> GrammarNode
    GrammarNode --> Mask
    ParserAdvance --> FFTokens
    ParserAdvance --> Backtrack
```

### EngineInterpreter Responsibilities

The `EngineInterpreter` serves as the bridge between the AST nodes and the engine execution:

- **Grammar Compilation**: Converts `GrammarNode` instances to `ll_grammar()` format
- **Token Management**: Handles force-forwarded tokens, backtracking, and special tokens
- **State Management**: Maintains prompt state and capture groups
- **Output Processing**: Converts engine responses to trace events

Key methods:
- `grammar()`: Main entry point for grammar-based generation
- `role_start()`/`role_end()`: Chat template integration
- `text()`: Literal text processing

Sources: [guidance/models/_engine/_interpreter.py:16-137](), [guidance/models/_engine/_engine.py:130-481]()

## Key Features and Capabilities

Local models provide several advanced capabilities not available with remote API models:

### Grammar-Based Constraints

- **True Constrained Generation**: Grammar directly controls token selection at each step
- **Backtracking Support**: Parser can backtrack when grammar constraints are violated
- **Force-Forward Tokens**: Parser can force specific token sequences when required by grammar

### Performance Optimizations

- **KV Cache Management**: Sophisticated caching strategies to minimize recomputation
- **Batch Processing**: Efficient handling of multiple tokens per inference call
- **Token Healing**: Automatic correction of tokenization boundaries through `recode()` methods

### Monitoring and Metrics

- **Engine Metrics**: Tracking of input/output tokens and backtrack operations
- **Latency Measurement**: Per-token latency tracking for performance analysis
- **Visual Integration**: Integration with Jupyter widget visualization system

### Configuration Options

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `enable_backtrack` | Allow parser backtracking | `True` |
| `enable_ff_tokens` | Enable force-forward tokens | `True` |
| `enable_monitoring` | Enable performance monitoring | `True` |
| `compute_log_probs` | Compute token log probabilities | `False` |

Sources: [guidance/models/_engine/_engine.py:79-105](), [guidance/models/_llama_cpp.py:224-251](), [guidance/models/_transformers.py:646-691]()

---

# Page: Remote API Models

# Remote API Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/models/_azureai.py](guidance/models/_azureai.py)
- [guidance/models/_openai.py](guidance/models/_openai.py)
- [guidance/models/_openai_base.py](guidance/models/_openai_base.py)
- [guidance/models/broken_models/_vertexai.py](guidance/models/broken_models/_vertexai.py)
- [guidance/models/experimental/_litellm.py](guidance/models/experimental/_litellm.py)
- [guidance/models/experimental/_vllm.py](guidance/models/experimental/_vllm.py)

</details>



## Purpose and Scope

This page documents the remote API model implementations in the guidance library. Remote API models allow users to interact with externally hosted language models like OpenAI, Azure OpenAI, and Google's VertexAI through their respective APIs. These implementations handle authentication, request formatting, response streaming, and integration with guidance's grammar system.

For information about models that run locally on your machine, see [Local Models](#3.1).

Sources: [guidance/models/_openai.py:410-443]()

## Architecture Overview

Remote API models in guidance follow a layered architecture that separates the model interface from the implementation details of specific API providers. The system uses a mixin-based approach to compose different capabilities.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Model Layer"
        Model["Model"]
        
        OpenAI["OpenAI"]
        AzureModels["Azure Models"]
        ExperimentalModels["Experimental Models"]
        
        Model --> OpenAI
        Model --> AzureModels
        Model --> ExperimentalModels
    end
    
    subgraph "Interpreter Layer"
        BaseOpenAIInterpreter["BaseOpenAIInterpreter"]
        
        OpenAIInterpreter["OpenAIInterpreter"]
        AzureOpenAIInterpreter["AzureOpenAIInterpreter"]
        VLLMInterpreter["VLLMInterpreter"]
        LiteLLMInterpreter["LiteLLMInterpreter"]
        
        BaseOpenAIInterpreter --> OpenAIInterpreter
        BaseOpenAIInterpreter --> AzureOpenAIInterpreter
        BaseOpenAIInterpreter --> VLLMInterpreter
        BaseOpenAIInterpreter --> LiteLLMInterpreter
    end
    
    subgraph "Mixin System"
        OpenAIRuleMixin["OpenAIRuleMixin"]
        OpenAIJSONMixin["OpenAIJSONMixin"]
        OpenAIRegexMixin["OpenAIRegexMixin"]
        OpenAIImageMixin["OpenAIImageMixin"]
        OpenAIAudioMixin["OpenAIAudioMixin"]
        
        OpenAIRuleMixin --> OpenAIInterpreter
        OpenAIJSONMixin --> OpenAIInterpreter
        OpenAIRegexMixin --> OpenAIInterpreter
        OpenAIImageMixin --> OpenAIInterpreter
        OpenAIAudioMixin --> OpenAIInterpreter
    end
    
    subgraph "State Management"
        OpenAIState["OpenAIState"]
        
        BaseOpenAIInterpreter --> OpenAIState
    end
```

### Client Wrapper System

```mermaid
graph TD
    subgraph "Client Abstraction"
        BaseOpenAIClientWrapper["BaseOpenAIClientWrapper"]
        
        OpenAIClientWrapper["OpenAIClientWrapper"]
        AzureAIClientWrapper["AzureAIClientWrapper"]
        LiteLLMOpenAIClientWrapper["LiteLLMOpenAIClientWrapper"]
        
        BaseOpenAIClientWrapper --> OpenAIClientWrapper
        BaseOpenAIClientWrapper --> AzureAIClientWrapper
        BaseOpenAIClientWrapper --> LiteLLMOpenAIClientWrapper
    end
    
    subgraph "External Clients"
        openai_client["openai.OpenAI"]
        azure_client["azure.ai.inference.ChatCompletionsClient"]
        litellm_router["litellm.Router"]
        
        OpenAIClientWrapper --> openai_client
        AzureAIClientWrapper --> azure_client
        LiteLLMOpenAIClientWrapper --> litellm_router
    end
    
    BaseOpenAIInterpreter --> BaseOpenAIClientWrapper
```

Sources: [guidance/models/_openai_base.py:164-196](), [guidance/models/_openai.py:18-74](), [guidance/models/_azureai.py:156-183](), [guidance/models/experimental/_litellm.py:18-61]()

## OpenAI Implementation

The OpenAI implementation consists of several key components:

### OpenAI Model Class

The `OpenAI` class serves as the main entry point for users interacting with OpenAI models. It dynamically creates interpreter classes with appropriate mixins based on the model name:

| Model Type | Condition | Interpreter Class |
|------------|-----------|------------------|
| Audio Models | `"audio-preview" in model` | `OpenAIAudioInterpreter` (with `OpenAIAudioMixin`) |
| Vision Models | `model.startswith("gpt-4o") or model.startswith("o1")` | `OpenAIImageInterpreter` (with `OpenAIImageMixin`) |
| Text Models | Default case | `OpenAIInterpreter` |

The implementation uses dynamic class creation to compose mixins:

```mermaid
graph LR
    subgraph "OpenAI Model Factory"
        OpenAI_init["OpenAI.__init__()"]
        model_check["Model Name Check"]
        interpreter_creation["Interpreter Creation"]
        
        OpenAI_init --> model_check
        model_check --> interpreter_creation
    end
    
    subgraph "Dynamic Class Creation"
        audio_check["audio-preview in model?"]
        vision_check["gpt-4o or o1 prefix?"]
        default_case["Default text model"]
        
        model_check --> audio_check
        model_check --> vision_check  
        model_check --> default_case
        
        audio_check --> OpenAIAudioMixin
        vision_check --> OpenAIImageMixin
        default_case --> OpenAIInterpreter
    end
```

Sources: [guidance/models/_openai.py:37-74]()

### OpenAI State Management

OpenAI models use a specialized state management class `OpenAIState` that tracks conversation messages and content in OpenAI Chat API format:

```mermaid
classDiagram
    class OpenAIState {
        +messages: list[Message]
        +content: list[Content]
        +audio: Optional[AssistantAudio]
        +apply_text(text: str): None
        +get_active_message(): Optional[Message]
        +__str__(): str
    }
    
    class Message {
        <<union>>
    }
    
    class ContentMessage {
        +role: Literal["system", "user", "assistant"]
        +content: list[Content]
    }
    
    class AssistantAudioMessage {
        +role: Literal["assistant"]
        +audio: AssistantAudio
    }
    
    class Content {
        <<union>>
    }
    
    class TextContent {
        +type: Literal["text"]
        +text: str
    }
    
    class ImageUrlContent {
        +type: Literal["image_url"]
        +image_url: ImageUrlContentInner
    }
    
    class AudioContent {
        +type: Literal["input_audio"]
        +input_audio: InputAudio
    }
    
    OpenAIState --> Message
    Message <|-- ContentMessage
    Message <|-- AssistantAudioMessage
    ContentMessage --> Content
    Content <|-- TextContent
    Content <|-- ImageUrlContent
    Content <|-- AudioContent
```

The `OpenAIState` maintains:
- `messages`: List of completed conversation messages
- `content`: Current content being built for the active message
- `audio`: Audio data for audio-capable models
- `apply_text()`: Appends text to the current content
- `get_active_message()`: Constructs message from current content and role

Sources: [guidance/models/_openai_base.py:95-161]()

### OpenAI Interpreter

The `OpenAIInterpreter` handles the conversion between guidance grammar nodes and OpenAI API calls:

```mermaid
sequenceDiagram
    participant Program as "Guidance Program"
    participant Interpreter as "OpenAIInterpreter"
    participant State as "OpenAIState"
    participant API as "OpenAI API"
    
    Program->>Interpreter: Process node (e.g., LiteralNode, RuleNode)
    
    alt LiteralNode (Text)
        Interpreter->>State: apply_text(node.value)
        State-->>Interpreter: State updated
        Interpreter-->>Program: TextOutput
    else RoleStart
        Interpreter->>State: Set active_role
        State-->>Interpreter: State updated
        Interpreter-->>Program: TextOutput
    else RoleEnd
        Interpreter->>State: Append message and clear active role
        State-->>Interpreter: State updated
        Interpreter-->>Program: (No output)
    else RuleNode/RegexNode/JsonNode (Generation)
        Interpreter->>API: chat.completions.create(messages, stream=True)
        API-->>Interpreter: Stream of response chunks
        loop For each response chunk
            Interpreter->>State: Update state with generated content
            Interpreter-->>Program: TextOutput with generated content
        end
    end
```

Key interpreter methods:
- `role_start`: Sets the active role in the state
- `role_end`: Finalizes the current message and appends it to the message list
- `text`: Adds text to the current message
- `rule`, `regex`, `json`: Makes API calls for text generation

Sources: [guidance/models/_openai.py:151-350]()

## Azure Implementation

Guidance provides two Azure integrations with different underlying clients and capabilities:

### Azure OpenAI Service

The `create_azure_openai_model()` function creates models that use the standard OpenAI client configured for Azure endpoints:

```mermaid
graph TD
    subgraph "Azure OpenAI Service"
        factory["create_azure_openai_model()"]
        interpreter_selection["Interpreter Selection"]
        
        AzureOpenAIInterpreter["AzureOpenAIInterpreter"]
        AzureOpenAIAudioInterpreter["AzureOpenAIAudioInterpreter"]
        AzureOpenAIImageInterpreter["AzureOpenAIImageInterpreter"]
        
        factory --> interpreter_selection
        interpreter_selection --> AzureOpenAIInterpreter
        interpreter_selection --> AzureOpenAIAudioInterpreter
        interpreter_selection --> AzureOpenAIImageInterpreter
    end
    
    subgraph "Client Configuration"
        openai_AzureOpenAI["openai.AzureOpenAI"]
        OpenAIClientWrapper["OpenAIClientWrapper"]
        
        AzureOpenAIInterpreter --> OpenAIClientWrapper
        OpenAIClientWrapper --> openai_AzureOpenAI
    end
```

### Azure AI Foundry

The `create_azure_aifoundry_model()` function creates models that use the Azure AI Inference client:

```mermaid
graph TD
    subgraph "Azure AI Foundry"
        aifoundry_factory["create_azure_aifoundry_model()"]
        AzureInferenceInterpreter["AzureInferenceInterpreter"]
        
        aifoundry_factory --> AzureInferenceInterpreter
    end
    
    subgraph "Client Configuration"
        azure_client["azure.ai.inference.ChatCompletionsClient"]
        AzureAIClientWrapper["AzureAIClientWrapper"]
        
        AzureInferenceInterpreter --> AzureAIClientWrapper
        AzureAIClientWrapper --> azure_client
    end
```

### Authentication Options

| Method | Azure OpenAI Service | Azure AI Foundry |
|--------|---------------------|-------------------|
| API Key | `api_key` parameter | `api_key` parameter (via `AzureKeyCredential`) |
| Azure AD Token | `azure_ad_token` parameter | Not supported |
| Token Provider | `azure_ad_token_provider` parameter | `token_credential` parameter |

### Configuration Parameters

**Azure OpenAI Service:**
- `azure_endpoint`: Azure OpenAI resource endpoint
- `azure_deployment`: Deployment name
- `api_version`: API version (optional)

**Azure AI Foundry:**
- `azure_endpoint`: AI Foundry model endpoint
- `model_name`: Actual deployed model name

Sources: [guidance/models/_azureai.py:79-153](), [guidance/models/_azureai.py:219-268]()

## Mixin System and Capabilities

Remote API models use a mixin-based architecture to compose different capabilities. Each mixin handles specific AST node types:

### Core Mixins

| Mixin | AST Nodes Handled | Capabilities |
|-------|------------------|-------------|
| `OpenAIRuleMixin` | `RuleNode` | Text generation with temperature, max_tokens |
| `OpenAIJSONMixin` | `JsonNode` | JSON schema-based structured output |
| `OpenAIRegexMixin` | `RegexNode` | Unconstrained generation (regex not supported) |
| `OpenAIImageMixin` | `ImageBlob`, `ImageUrl` | Image input processing |
| `OpenAIAudioMixin` | `AudioBlob`, `GenAudio` | Audio input/output processing |

### Capability Matrix

| Feature | OpenAI Text | OpenAI Vision | OpenAI Audio | Azure OpenAI | VLLM | LiteLLM |
|---------|------------|---------------|--------------|--------------|------|---------|
| Text generation | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| JSON structured output | ✓ | ✓ | ✓ | ✓ | ✗ | Provider-dependent |
| Image input | ✗ | ✓ | ✗ | Model-dependent | ✗ | Provider-dependent |
| Audio input/output | ✗ | ✗ | ✓ | Model-dependent | ✗ | ✗ |
| Grammar constraints | ✗ | ✗ | ✗ | ✗ | ✓ | VLLM only |
| Regex constraints | ✗ | ✗ | ✗ | ✗ | ✓ | VLLM only |

### Image Support Implementation

The `OpenAIImageMixin` handles image inputs by converting them to OpenAI's content format:

```mermaid
sequenceDiagram
    participant Program as "Guidance Program"
    participant Mixin as "OpenAIImageMixin"
    participant State as "OpenAIState"
    participant PIL as "PIL.Image"
    
    Program->>Mixin: image_blob(ImageBlob)
    Mixin->>PIL: Open image to infer format
    PIL-->>Mixin: Image format
    Mixin->>State: Append ImageUrlContent
    State-->>Mixin: State updated
    Mixin-->>Program: ImageOutput
```

### Audio Support Implementation

The `OpenAIAudioMixin` disables log probabilities and handles audio I/O:

```mermaid
sequenceDiagram
    participant Program as "Guidance Program"
    participant Mixin as "OpenAIAudioMixin"
    participant State as "OpenAIState"
    participant API as "OpenAI API"
    
    alt Audio Input
        Program->>Mixin: audio_blob(AudioBlob)
        Mixin->>State: Append AudioContent
        State-->>Mixin: State updated
        Mixin-->>Program: AudioOutput
    else Audio Generation
        Program->>Mixin: gen_audio(GenAudio)
        Mixin->>API: Chat completion with audio modality
        API-->>Mixin: Audio stream chunks
        Mixin->>State: Update with AssistantAudio
        Mixin-->>Program: AudioOutput (WAV format)
    end
```

Sources: [guidance/models/_openai_base.py:392-451](), [guidance/models/_openai_base.py:453-487](), [guidance/models/_openai_base.py:490-514]()

## Experimental Implementations

### VLLM Integration

The `VLLMModel` provides OpenAI-compatible API access to VLLM deployments with grammar support:

```mermaid
graph TD
    subgraph "VLLM Implementation"
        VLLMModel["VLLMModel"]
        VLLMInterpreter["VLLMInterpreter"]
        OpenAIClientWrapper["OpenAIClientWrapper"]
        openai_client["openai.OpenAI"]
        
        VLLMModel --> VLLMInterpreter
        VLLMInterpreter --> OpenAIClientWrapper
        OpenAIClientWrapper --> openai_client
    end
    
    subgraph "Grammar Support"
        grammar_method["grammar() method"]
        extra_body["extra_body parameters"]
        
        VLLMInterpreter --> grammar_method
        grammar_method --> extra_body
    end
    
    openai_client --> VLLM_Server["VLLM Server"]
```

Key features:
- Inherits from `BaseOpenAIInterpreter`
- Adds `grammar()` method for constrained generation
- Uses `guided_decoding_backend: "guidance"` in `extra_body`
- Processes `top_k` parameter in `extra_body`

### LiteLLM Integration

The `LiteLLM` model provides unified access to multiple API providers:

```mermaid
graph TD
    subgraph "LiteLLM Implementation"
        LiteLLM["LiteLLM"]
        LiteLLMInterpreter["LiteLLMInterpreter"]
        LiteLLMOpenAIClientWrapper["LiteLLMOpenAIClientWrapper"]
        litellm_router["litellm.Router"]
        
        LiteLLM --> LiteLLMInterpreter
        LiteLLMInterpreter --> LiteLLMOpenAIClientWrapper
        LiteLLMOpenAIClientWrapper --> litellm_router
    end
    
    subgraph "Supported Endpoints"
        openai_ep["openai/*"]
        azure_ai_ep["azure_ai/*"]
        azure_ep["azure/*"]
        gemini_ep["gemini/*"]
        anthropic_ep["anthropic/*"]
        xai_ep["xai/*"]
        hosted_vllm_ep["hosted_vllm/*"]
        
        litellm_router --> openai_ep
        litellm_router --> azure_ai_ep
        litellm_router --> azure_ep
        litellm_router --> gemini_ep
        litellm_router --> anthropic_ep
        litellm_router --> xai_ep
        litellm_router --> hosted_vllm_ep
    end
```

Supported endpoint types:
- `openai/*`: OpenAI models
- `azure_ai/*`, `azure/*`: Azure OpenAI
- `gemini/*`: Google Gemini
- `anthropic/*`: Anthropic Claude
- `xai/*`: xAI models
- `hosted_vllm/*`: VLLM deployments with grammar support

Sources: [guidance/models/experimental/_vllm.py:14-91](), [guidance/models/experimental/_litellm.py:63-255]()

## Usage Examples

### Basic OpenAI Usage

```python
from guidance import models, gen, assistant

# Initialize with model name and API key
model = models.OpenAI(
    model="gpt-4o-mini",
    api_key="your-api-key"
)

# Simple generation with chat roles
with assistant():
    result = model + "What is the capital of France?" + gen(max_tokens=50, name="answer")

print(result["answer"])
```

### Azure OpenAI Service

```python
from guidance import models, gen, assistant, system, user

# Initialize Azure OpenAI
model = models.create_azure_openai_model(
    azure_endpoint="https://your-resource.openai.azure.com",
    azure_deployment="gpt-4",
    model_name="gpt-4",  
    api_key="your-api-key"
)

# Using chat roles
with system():
    result = model + "You are a helpful assistant."

with user():
    result += "What is the capital of France?"

with assistant():
    result += gen(name="answer", max_tokens=50)
```

### VLLM with Grammar Constraints

```python
from guidance import models, select

# Initialize VLLM model
model = models.experimental.VLLMModel(
    model="microsoft/DialoGPT-medium",
    base_url="http://localhost:8000/v1"
)

# Use grammar constraints
with assistant():
    result = model + "Choose a color: " + select(["red", "blue", "green"], name="color")
```

### LiteLLM Multi-Provider

```python
from guidance import models, gen, assistant

# Configure model through LiteLLM
model_config = {
    "model_name": "gpt-3.5-turbo",
    "litellm_params": {
        "model": "openai/gpt-3.5-turbo",  # endpoint_type/model_name format
        "api_key": "your-openai-key"
    }
}

model = models.experimental.LiteLLM(model_description=model_config)

with assistant():
    result = model + "Hello!" + gen(max_tokens=50, name="response")
```

Sources: [guidance/models/_openai.py:37-74](), [guidance/models/_azureai.py:79-153]()

## Execution Flow and Stream Processing

The execution flow of remote API models follows this pattern with streaming response handling:

### Core Execution Flow

```mermaid
sequenceDiagram
    participant Model as "Model"
    participant Interpreter as "BaseOpenAIInterpreter"
    participant State as "OpenAIState"
    participant ClientWrapper as "ClientWrapper"
    participant API as "External API"
    
    Model->>Interpreter: run(ASTNode)
    
    alt Text/Role Nodes
        Interpreter->>State: Update state (apply_text, role changes)
        State-->>Interpreter: State updated
        Interpreter-->>Model: TextOutput
    else Generation Nodes (RuleNode, JsonNode)
        Interpreter->>State: Get current messages
        State-->>Interpreter: messages list
        Interpreter->>ClientWrapper: streaming_chat_completions()
        ClientWrapper->>API: Chat completion request (stream=True)
        
        loop Response Stream
            API-->>ClientWrapper: ChatCompletionChunk
            ClientWrapper-->>Interpreter: Stream chunk
            Interpreter->>State: apply_text(chunk.content)
            
            alt With LogProbs
                Interpreter-->>Model: TokenOutput (with probabilities)
            else Without LogProbs  
                Interpreter-->>Model: TextOutput
            end
        end
        
        Interpreter->>State: Finalize message if needed
    end
```

### Stream Processing Details

The `_handle_stream()` method in `BaseOpenAIInterpreter` processes different chunk types:

```mermaid
graph TD
    subgraph "Stream Chunk Processing"
        chunk["ChatCompletionChunk"]
        delta_check["delta.content?"]
        audio_check["delta.audio?"]
        logprobs_check["choice.logprobs?"]
        
        chunk --> delta_check
        chunk --> audio_check
        
        delta_check --> logprobs_check
        logprobs_check --> TokenOutput["TokenOutput (with Token data)"]
        logprobs_check --> TextOutput["TextOutput (simple text)"]
        
        audio_check --> AudioProcessing["Audio Stream Processing"]
        AudioProcessing --> WAVOutput["AudioOutput (WAV format)"]
    end
```

### JSON Schema Integration

For structured output, the JSON mixin configures the response format:

| API Provider | JSON Object | JSON Schema | Strict Mode |
|-------------|-------------|-------------|-------------|
| OpenAI | ✓ | ✓ | ✓ |
| Azure OpenAI | ✓ | ✓ | ✓ |
| Azure AI Foundry | Different format | ✓ | ✓ |
| LiteLLM | Provider-dependent | Some providers | Provider-dependent |

Sources: [guidance/models/_openai_base.py:271-376](), [guidance/models/_openai_base.py:434-450](), [guidance/models/_azureai.py:208-216]()

## Limitations and Considerations

### Dependencies and Requirements

| Implementation | Required Packages | Version Requirements |
|----------------|------------------|---------------------|
| OpenAI | `openai` | >= 1.0 |
| Azure OpenAI | `openai` | >= 1.0 |
| Azure AI Foundry | `azure-ai-inference`, `azure-core` | Latest |
| VLLM | `openai` | >= 1.0 |
| LiteLLM | `litellm` | >= 1.71.0 |

### Constraint Support Limitations

Remote API models have limited constraint support compared to local models:

| Constraint Type | OpenAI/Azure | VLLM | LiteLLM |
|----------------|--------------|------|---------|
| Grammar | ✗ | ✓ | VLLM endpoints only |
| Regex | ✗ | ✓ | VLLM endpoints only |
| Stop sequences | ✓ | ✓ | Provider-dependent |
| JSON schema | ✓ | ✗ | Provider-dependent |

### Operational Considerations

- **Authentication**: Requires valid API keys or token providers
- **Rate Limits**: Subject to provider-imposed rate limits
- **Costs**: Pay-per-token pricing models
- **Network Dependency**: Requires stable internet connection
- **Latency**: Network round-trip time affects response speed
- **Model Availability**: Provider-dependent model access
- **Capability Variations**: Feature support varies by model and provider

### Error Handling

Remote API models handle various error conditions:
- Connection timeouts and network errors
- API rate limit exceeded (HTTP 429)
- Authentication failures (HTTP 401)
- Model refusals and content policy violations
- Malformed requests and parameter validation

Sources: [guidance/models/_openai.py:26-30](), [guidance/models/experimental/_litellm.py:67-71](), [guidance/models/_openai_base.py:356-358]()

## Comparison with Local Models

| Aspect | Remote API Models | Local Models |
|--------|------------------|-------------|
| Setup | API key/credentials required | Model weights must be downloaded |
| Hardware Requirements | Minimal (API calls only) | Significant (GPU for optimal performance) |
| Latency | Network-dependent | No network dependency |
| Cost | Pay-per-token | Free after initial download |
| Available Models | Limited to provider offerings | Any compatible model |
| Integration | Managed by provider | Manual management |
| Multimodal Support | Provider-dependent | Implementation-dependent |

Sources: [guidance/models/_openai.py:410-443](), [guidance/models/_base/__init__.py:1-14]()

---

# Page: Core Functions

# Core Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/library/__init__.py](guidance/library/__init__.py)
- [guidance/library/_gen.py](guidance/library/_gen.py)

</details>



This page documents the primary functions provided by the Guidance library for controlling language model generation. These core functions are the building blocks that enable precise control over language model output, allowing you to create structured prompts, constrain generation, capture values, and handle complex generation flows.

For information about chat-specific functions and templates, see [Chat Roles and Templates](#4.2). For structured output like JSON, see [JSON and Structured Output](#5).

## Generation Functions

Generation functions are the primary mechanisms for producing text from language models and controlling their output.

### gen()

The `gen()` function is the cornerstone of Guidance, generating tokens until a specified stop condition is met. It's the primary way to produce unconstrained or lightly constrained text from a language model.

```python
gen(
    name=None,
    *,
    max_tokens=None,
    list_append=False,
    regex=None,
    tools=None,
    hide_tool_call=False,
    stop=None,
    stop_regex=None,
    suffix=None,
    temperature=None,
    top_p=1.0,
    save_stop_text=False,
)
```

Key parameters:
- `name`: Optional name to save the generated text for later reference 
- `max_tokens`: Maximum number of tokens to generate
- `regex`: Regular expression to constrain generation
- `tools`: Tools that can be called during generation
- `stop`: String or list of strings that terminate generation
- `stop_regex`: Regular expression that terminates generation when matched
- `temperature`: Controls randomness of generation

Example:
```python
# Generate text and save it under the name "answer"
lm += "What is the capital of France? " + gen(name="answer", stop=".")
print(lm["answer"])  # Access the generated content
```

```mermaid
graph TD
    subgraph "Generation Flow"
        gen_function["gen()"]
        grammar_gen["grammar_gen()"]
        token_parser["TokenParser"]
        model["Model"]
    end

    gen_function --> grammar_gen
    grammar_gen --> RuleNode["RuleNode"]
    RuleNode --> token_parser
    token_parser --> model
    model --> "Generated Text"
```

Sources: [guidance/library/_gen.py:10-169](), [guidance/_grammar.py:25-56]()

### select()

The `select()` function constrains generation to one of a set of predefined options. This forces the model to choose from specific alternatives rather than generating freely.

```python
select(
    options,
    name=None,
    list_append=False
)
```

Key parameters:
- `options`: List of strings or grammar nodes the model can choose from
- `name`: Optional name to save the selected option
- `list_append`: If True, append to a list instead of overwriting variable

Example:
```python
# Force the model to choose between "joke" and "poem"
lm += "Do you want a joke or a poem? " + select(["joke", "poem"], name="choice")
```

The `select()` function creates a grammar constraint that only allows the model to generate one of the provided options, making it useful for multiple-choice questions or controlled responses.

```mermaid
graph TD
    subgraph "Selection Process"
        select_function["select()"]
        SelectNode["SelectNode"]
        RuleNode["RuleNode"]
        model["Model"]
    end

    select_function --> "Create alternatives array"
    "Create alternatives array" --> SelectNode
    SelectNode --> RuleNode
    RuleNode --> "Generate constrained text"
    "Generate constrained text" --> model
    model --> "Selected option"
```

Sources: [guidance/_grammar.py:59-114]()

## Constraint Functions

Constraint functions provide ways to limit what the model can generate, ensuring the output follows specific patterns or formats.

### regex()

The `regex()` function constrains model generation to text that matches a specified regular expression pattern.

```python
regex(pattern, *, name=None)
```

Parameters:
- `pattern`: Regular expression pattern to constrain generation
- `name`: Optional name to save the generated text

Example:
```python
# Force the model to generate only digits
lm += "Answer with a number: " + regex("[0-9]+", name="number")
```

### string(), token_limit(), and with_temperature()

These utility functions modify how generation works:

- `string(s)`: Creates a literal string node (model must generate exactly this)
- `token_limit(value, max_tokens)`: Sets a token limit for a portion of grammar
- `with_temperature(value, temperature)`: Sets temperature for a portion of grammar

```mermaid
graph TD
    subgraph "Constraint System"
        regex_function["regex()"]
        string_function["string()"]
        token_limit_function["token_limit()"]
        with_temperature_function["with_temperature()"]
    end

    subgraph "Grammar Nodes"
        RegexNode["RegexNode"]
        LiteralNode["LiteralNode"]
        modified_rule["RuleNode with constraints"]
    end

    regex_function --> RegexNode
    string_function --> LiteralNode
    token_limit_function --> modified_rule
    with_temperature_function --> modified_rule
    
    RegexNode --> "Generation constraint"
    LiteralNode --> "Exact text matching"
    modified_rule --> "Modified generation behavior"
```

Sources: [guidance/library/_gen.py:179-184](), [guidance/_grammar.py:17-19](), [guidance/_grammar.py:143-166]()

## Capture Functions

Capture functions allow you to save generated content for later reference or to make decisions based on model output.

### capture()

The `capture()` function wraps another grammar element and saves its output under a specific name.

```python
capture(value, name, list_append=False)
```

Parameters:
- `value`: Grammar node whose output to capture
- `name`: Name to save the captured value under
- `list_append`: If True, append to a list instead of overwriting

Example:
```python
# Capture a sequence of closing brackets
lm += "Complete these brackets [[ with " + capture(regex("]+"), "brackets")
print(lm["brackets"])  # Access the captured text
```

### State Management in Guidance Programs

Guidance maintains state that can be accessed through dictionary-like syntax:

```python
# Make a choice based on previous model selection
lm = model + f"Do you want a joke or a poem? A {select(['joke', 'poem'], name='choice')}.\n"

if lm["choice"] == "joke":
    lm += "Here's a joke: " + gen(name="content", stop="\n")
else:
    lm += "Here's a poem:\n" + gen(name="content", stop="\n\n")
```

```mermaid
graph TD
    subgraph "Capture System"
        capture_function["capture()"]
        RuleNode["RuleNode with capture"]
        model_state["Model State"]
    end

    subgraph "Program Flow"
        conditional["if/else based on captures"]
        variable_access["lm['variable_name']"]
    end

    capture_function --> RuleNode
    RuleNode --> model_state
    model_state --> variable_access
    variable_access --> conditional
    conditional --> "Dynamic program behavior"
```

Sources: [guidance/_grammar.py:169-173](), [README.md:118-126]()

## Tool Functions

Tool functions allow the model to call external tools during generation, enabling capabilities beyond text generation.

### Tool Class and call_tool()

The `Tool` class represents a callable tool that can be used during generation, while `call_tool()` explicitly calls a tool in a guidance program.

```python
# Define a Tool
calculator_tool = Tool(callable=calculator_function)

# Use tools during generation
lm += gen(tools=[calculator_tool])

# Or call the tool explicitly
lm += call_tool(calculator_tool)
```

Example tool usage pattern:
```python
@guidance
def calculator(lm, input1, input2):
    lm += f" = {int(input1) + int(input2)}"
    return lm

calculator_tool = Tool(callable=calculator)
lm += "2 + 2" + gen(tools=[calculator_tool])
# Output: 2 + 2 = 4
```

```mermaid
graph TD
    subgraph "Tool System"
        Tool["Tool Class"]
        call_tool["call_tool()"]
        gen_with_tools["gen() with tools parameter"]
    end

    subgraph "Tool Components"
        call_grammar["call_grammar"]
        tool_callable["Python function"]
        tool_call["tool_call() method"]
    end

    Tool --> call_grammar
    Tool --> tool_callable
    
    call_tool --> tool_call
    gen_with_tools --> "Detect tool call pattern"
    "Detect tool call pattern" --> "Stop generation"
    "Stop generation" --> tool_call
    tool_call --> "Continue generation"
```

Sources: [guidance/library/_gen.py:172-176](), [guidance/library/__init__.py:24](), [README.md:52-78]()

## Sequence and Grammar Functions

These functions help compose complex grammars by combining simpler ones.

### Sequence Functions

- `one_or_more(value)`: Matches one or more repetitions
- `zero_or_more(value)`: Matches zero or more repetitions
- `at_most_n_repeats(value, n)`: Matches up to n repetitions
- `exactly_n_repeats(value, n)`: Matches exactly n repetitions
- `sequence(values)`: Matches a sequence of values in order

### Other Grammar Functions

- `optional(value)`: Makes a grammar element optional
- `substring(text)`: Constrains generation to an exact substring of text

Example:
```python
# Match a variable name: letter followed by letters, numbers, underscores
variable_pattern = sequence([
    select(["a-z", "A-Z", "_"]),
    zero_or_more(select(["a-z", "A-Z", "0-9", "_"]))
])
```

```mermaid
graph TD
    subgraph "Grammar Composition Functions"
        one_or_more["one_or_more()"]
        zero_or_more["zero_or_more()"]
        sequence["sequence()"]
        optional["optional()"]
        substring["substring()"]
    end

    subgraph "Grammar Nodes"
        RepeatNode["RepeatNode"]
        SequenceNode["Sequence of nodes"]
        SelectNode["SelectNode"]
        SubstringNode["Substring constraint"]
    end

    subgraph "Grammar Usage"
        CFG["Context-Free Grammar"]
    end

    one_or_more --> RepeatNode
    zero_or_more --> RepeatNode
    sequence --> SequenceNode
    optional --> SelectNode
    substring --> SubstringNode
    
    RepeatNode --> CFG
    SequenceNode --> CFG
    SelectNode --> CFG
    SubstringNode --> CFG
```

Sources: [guidance/library/__init__.py:21-23]()

## Role and Block Functions

These functions help structure chat-like interactions with language models.

### Role Functions

- `system()`: System message in a chat
- `user()`: User message in a chat
- `assistant()`: Assistant (model) message in a chat
- `role(name)`: Custom role in a chat

### block()

Creates a named block of content.

Example:
```python
# Structured chat interaction
with system():
    lm += "You are a helpful assistant."
with user():
    lm += "What is the capital of France?"
with assistant():
    lm += gen(stop="\n\n")
```

```mermaid
graph TD
    subgraph "Role and Block Functions"
        block_function["block()"]
        system["system()"]
        user["user()"]
        assistant["assistant()"]
        role["role()"]
    end

    subgraph "Chat Structure"
        ChatTemplate["Chat Template"]
        SpecialTokens["Special Tokens"]
        RolePrefix["Role Prefixes"]
    end

    subgraph "Model Types"
        ChatModels["Chat Models"]
        CompletionModels["Completion Models"]
    end

    block_function --> "Content grouping"
    system --> ChatTemplate
    user --> ChatTemplate
    assistant --> ChatTemplate
    role --> ChatTemplate
    
    ChatTemplate --> SpecialTokens
    ChatTemplate --> RolePrefix
    
    ChatTemplate --> ChatModels
    ChatTemplate --> CompletionModels
```

Sources: [guidance/library/__init__.py:15-16]()

## Core Function Integration with Grammar System

All core functions are built on a unified grammar system that transforms high-level constraints into token-level guidance for language models.

```mermaid
graph LR
    subgraph "User Interface Layer"
        gen["gen()"]
        select["select()"]
        regex["regex()"]
        capture["capture()"]
        tools["Tools"]
    end

    subgraph "Grammar System Layer"
        GrammarNode["GrammarNode"]
        RuleNode["RuleNode"]
        SelectNode["SelectNode"]
        RegexNode["RegexNode"]
        LiteralNode["LiteralNode"]
    end

    subgraph "Parsing Layer"
        TokenParser["TokenParser"]
        ByteParser["ByteParser"]
        LLInterpreter["LLInterpreter"]
    end

    subgraph "Model Layer"
        Engine["Engine"]
        Model["Model"]
    end

    gen --> RuleNode
    select --> SelectNode
    regex --> RegexNode
    capture --> RuleNode
    tools --> RuleNode
    
    RuleNode --> GrammarNode
    SelectNode --> GrammarNode
    RegexNode --> GrammarNode
    LiteralNode --> GrammarNode
    
    GrammarNode --> TokenParser
    TokenParser --> ByteParser
    TokenParser --> LLInterpreter
    LLInterpreter --> Engine
    Engine --> Model
    
    Model --> "Generated Text"
```

Sources: [guidance/_grammar.py:1-191](), [guidance/_parser.py:28-342]()

## Data Flow in Core Functions

This diagram illustrates how data flows through the core functions:

```mermaid
flowchart TD
    subgraph "User Code"
        program["Guidance Program"]
        function["@guidance function"]
    end
    
    subgraph "Core Functions"
        gen["gen()"]
        select["select()"]
        regex["regex()"]
        capture["capture()"]
    end
    
    subgraph "Grammar System"
        grammar["Grammar Definition"]
        nodes["Grammar Nodes"]
        tokenParser["TokenParser"]
    end
    
    subgraph "Model Interaction"
        engine["Engine"]
        model["Model"]
        promptTokens["Prompt Tokens"]
        tokenMask["Token Mask"]
        generatedTokens["Generated Tokens"]
    end
    
    program --> function
    function --> gen
    function --> select
    function --> regex
    function --> capture
    
    gen --> grammar
    select --> grammar
    regex --> grammar
    capture --> grammar
    
    grammar --> nodes
    nodes --> tokenParser
    
    tokenParser --> tokenMask
    promptTokens --> model
    tokenMask --> model
    model --> generatedTokens
    generatedTokens --> tokenParser
    
    tokenParser --> "Captured Variables"
    "Captured Variables" --> function
```

Sources: [guidance/library/_gen.py:1-185](), [guidance/_grammar.py:1-191](), [guidance/_parser.py:1-342]()

## Summary

Core Functions in Guidance provide a flexible interface for controlling language model generation. By combining generation, constraint, capture, and structure functions, users can create precise, interactive programs that control language model output with minimal code.

Key points:
- `gen()` and `select()` are the primary generation functions
- Constraint functions like `regex()` control output format
- Capture functions save generated content for later reference
- Tool functions extend model capabilities beyond text generation
- All functions integrate with a unified grammar system

These core functions are designed to work together seamlessly, allowing you to interleave generation and control flow in a natural and efficient way.

Sources: [guidance/library/__init__.py:1-27]()

---

# Page: gen() and select()

# gen() and select()

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/library/__init__.py](guidance/library/__init__.py)
- [guidance/library/_gen.py](guidance/library/_gen.py)
- [tests/model_integration/library/test_gen.py](tests/model_integration/library/test_gen.py)
- [tests/model_integration/test_model.py](tests/model_integration/test_model.py)
- [tests/model_specific/llama_cpp_tests/test_llama_cpp.py](tests/model_specific/llama_cpp_tests/test_llama_cpp.py)
- [tests/model_specific/test_transformers.py](tests/model_specific/test_transformers.py)

</details>



This document covers the two primary generation functions in the guidance library: `gen()` for text generation and `select()` for constrained choice selection. These functions serve as the main user-facing APIs for controlling language model output through the grammar system.

For information about structured JSON output, see [JSON and Structured Output](#5). For chat role management, see [Chat Roles and Templates](#4.2).

## Core Functions Overview

The `gen()` and `select()` functions operate as the primary interface between user code and the underlying grammar system, providing different approaches to controlled text generation.

```mermaid
graph TD
    subgraph "User API Layer"
        A[gen] --> B["guidance/library/_gen.py:gen()"]
        C[select] --> D["guidance._grammar.select()"]
    end
    
    subgraph "Grammar System Integration"
        B --> E["grammar_gen()"]
        D --> F["SelectNode"]
        E --> G["RegexNode"]
        E --> H["CaptureNode"]
    end
    
    subgraph "Model Backend Integration"
        G --> I["LLInterpreter"]
        F --> I
        H --> I
        I --> J["TokenParser/ByteParser"]
    end
    
    subgraph "Execution Context"
        J --> K["Model.engine"]
        K --> L["get_logits()"]
        L --> M["constrained_generation"]
    end
```

**Sources:** [guidance/library/_gen.py:1-187](), [guidance/library/__init__.py:2-13]()

## gen() Function Architecture

The `gen()` function provides flexible text generation with multiple constraint options including regex patterns, stop sequences, and tool integration.

### Core Parameters and Flow

```mermaid
graph LR
    subgraph "gen() Parameters"
        A["name"] 
        B["max_tokens"]
        C["regex"] 
        D["stop/stop_regex"]
        E["tools"]
        F["temperature"]
    end
    
    subgraph "Internal Processing"
        G["Parameter Validation"]
        H["Stop Processing"]
        I["Tool Integration Check"]
        J["Grammar Construction"]
    end
    
    subgraph "Grammar Nodes"
        K["grammar_gen()"]
        L["with_temperature()"]
        M["select() for tools"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> H
    E --> I
    F --> L
    
    G --> J
    H --> J
    I --> J
    
    J --> K
    J --> L
    J --> M
```

**Sources:** [guidance/library/_gen.py:10-96](), [guidance/library/_gen.py:161-171]()

### Parameter Processing Logic

The `gen()` function performs several preprocessing steps before delegating to the grammar system:

| Parameter | Processing | Code Reference |
|-----------|------------|----------------|
| `stop` vs `stop_regex` | Converts string stops to regex using `quote_regex()` | [guidance/library/_gen.py:101-108]() |
| `save_stop_text` | Creates capture name for stop sequences | [guidance/library/_gen.py:109-115]() |
| `tools` | Wraps callables in `Tool` objects | [guidance/library/_gen.py:118]() |
| `list_append` | Modifies variable name with `__LIST_APPEND:` prefix | [guidance/library/_gen.py:137]() |

**Sources:** [guidance/library/_gen.py:89-118]()

## Tool Integration System

When `tools` parameter is provided, `gen()` creates a complex selection grammar that allows the model to choose between normal generation and tool invocation.

```mermaid
graph TD
    subgraph "Tool Generation Flow"
        A["gen(tools=[...])"] --> B["tool_gen() function"]
        B --> C["Create options list"]
        C --> D["Option 1: Normal generation"]
        C --> E["Option 2-N: Tool prefixes"]
    end
    
    subgraph "Tool Selection Grammar"
        D --> F["grammar_gen(regex, stop_regex, ...)"]
        E --> G["grammar_gen(stop=tool_prefix, ...)"]
        F --> H["select([normal, tool1, tool2, ...])"]
        G --> H
    end
    
    subgraph "Execution Loop"
        H --> I["Check tool variables"]
        I --> J["Tool called?"]
        J --> K["Execute tool.call_grammar"]
        J --> L["Continue generation"]
        K --> M["tool.tool_call()"]
        M --> I
        L --> N["Add suffix if specified"]
    end
```

**Sources:** [guidance/library/_gen.py:117-159](), [guidance/library/_gen.py:124-134]()

## select() Function Integration

The `select()` function is imported from the grammar system and creates `SelectNode` objects for deterministic choice selection.

### Grammar Node Relationship

```mermaid
graph LR
    subgraph "Grammar Import Layer"
        A["from guidance._grammar import select"]
        A --> B["select()"]
    end
    
    subgraph "Grammar Node System"  
        B --> C["SelectNode"]
        C --> D["options: list"]
        C --> E["name: Optional[str]"]
    end
    
    subgraph "Parser Integration"
        D --> F["TokenParser"]
        E --> F
        F --> G["constraint_mask"]
        G --> H["logits_processor"]
    end
```

**Sources:** [guidance/library/__init__.py:9](), [tests/model_specific/llama_cpp_tests/test_llama_cpp.py:40-48]()

## Usage Patterns and Examples

### Basic Generation Patterns

The test files demonstrate common usage patterns for both functions:

| Pattern | Example | Source |
|---------|---------|--------|
| Simple generation | `gen("test", max_tokens=10)` | [tests/model_specific/llama_cpp_tests/test_llama_cpp.py:17]() |
| Constrained generation | `gen("test", regex=r"\d+", max_tokens=10)` | [tests/model_specific/llama_cpp_tests/test_llama_cpp.py:119]() |
| Multiple selections | `select(["item1", "item2"])` | [tests/model_specific/llama_cpp_tests/test_llama_cpp.py:42]() |
| List append | `gen("steps", list_append=True, stop=[...])` | [tests/model_integration/library/test_gen.py:18-24]() |

**Sources:** [tests/model_specific/llama_cpp_tests/test_llama_cpp.py:15-48](), [tests/model_integration/library/test_gen.py:8-42]()

### Advanced Constraint Combinations

```mermaid
graph TD
    subgraph "Constraint Types"
        A["regex"] --> D["RegexNode"]
        B["stop/stop_regex"] --> E["Stop processing"]
        C["max_tokens"] --> F["Token limit"]
    end
    
    subgraph "Grammar Construction"
        D --> G["Combined constraint"]
        E --> G
        F --> G
        G --> H["grammar_gen()"]
    end
    
    subgraph "Execution"
        H --> I["LLInterpreter"]
        I --> J["Constrained sampling"]
        J --> K["Token selection"]
    end
```

**Sources:** [tests/model_integration/library/test_gen.py:164-168](), [guidance/library/_gen.py:161-171]()

## Temperature and Sampling Control

Both functions support temperature control, with special handling for ambiguous grammars:

### Temperature Resolution

The grammar system uses the highest temperature when multiple conflicting temperatures exist in the same parse path, as documented in the comments.

**Sources:** [guidance/library/_gen.py:69-73]()

## Integration with Model Backends

The functions work consistently across different model backends through the abstraction layer:

| Backend Type | Integration Method | Constraints Supported |
|--------------|-------------------|----------------------|
| Local models (LlamaCpp, Transformers) | Full grammar enforcement | All regex, stop, tools |
| Remote APIs (OpenAI, Azure) | Optimistic running | Stop sequences, limited regex |

**Sources:** [tests/model_specific/llama_cpp_tests/test_llama_cpp.py](), [tests/model_specific/test_transformers.py]()

## Error Handling and Validation

The `gen()` function includes several validation checks:

- Tools require `max_tokens` specification
- Tools cannot be combined with `regex` constraints  
- `n > 1` and `top_p != 1` are not yet implemented

**Sources:** [guidance/library/_gen.py:89-97]()

---

# Page: Chat Roles and Templates

# Chat Roles and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/_bg/__init__.py](guidance/_bg/__init__.py)
- [guidance/_guidance.pyi](guidance/_guidance.pyi)
- [guidance/chat.py](guidance/chat.py)
- [guidance/library/_block.py](guidance/library/_block.py)
- [guidance/library/_role.py](guidance/library/_role.py)
- [guidance/library/_subgrammar.py](guidance/library/_subgrammar.py)
- [guidance/library/_substring.py](guidance/library/_substring.py)
- [tests/need_credentials/test_chat_templates.py](tests/need_credentials/test_chat_templates.py)
- [tests/need_credentials/test_tokenizers.py](tests/need_credentials/test_tokenizers.py)

</details>



This document covers the chat role system and chat template infrastructure in guidance. The role system provides context managers (`system()`, `user()`, `assistant()`) for structuring conversational prompts, while the chat template system handles model-specific formatting of these roles. For information about text generation functions, see [gen() and select()](#4.1). For structured output generation, see [JSON and Structured Output](#5).

## Role System Architecture

The role system is built on top of the block system and provides three primary context managers for chat-based interactions. Each role creates a block with specific opener and closer AST nodes.

### Role Context Managers

```mermaid
graph TD
    A[system] --> D["role('system')"]
    B[user] --> E["role('user')"]
    C[assistant] --> F["role('assistant')"]
    
    D --> G["block(name=None, opener=RoleStart, closer=RoleEnd)"]
    E --> G
    F --> G
    
    G --> H["Block(name, opener, closer)"]
    H --> I["_active_blocks context var"]
    
    J["RoleStart AST Node"] --> K["Grammar System"]
    L["RoleEnd AST Node"] --> K
```

**Role System Integration with Block Management**

Sources: [guidance/library/_role.py:1-62](), [guidance/library/_block.py:1-25]()

### Block Management System

The underlying block system manages role context through a context variable stack:

```mermaid
graph LR
    A["@contextmanager block()"] --> B["_active_blocks.get()"]
    B --> C["Block(name, opener, closer)"]
    C --> D["_active_blocks.set()"]
    D --> E["yield context"]
    E --> F["_active_blocks.reset()"]
    
    G["_in_stateless_context check"] --> H["RuntimeError if stateless=True"]
```

**Block Context Management Flow**

Sources: [guidance/library/_block.py:14-24]()

## Chat Template System

The chat template system provides model-specific formatting for role-based conversations. It consists of an abstract base class, a caching system, and concrete implementations for various language models.

### Template Class Hierarchy

```mermaid
graph TD
    A["ChatTemplate (Abstract)"] --> B["get_role_start(role_name, **kwargs)"]
    A --> C["get_role_end(role_name=None)"]
    A --> D["template_str (class attribute)"]
    
    A --> E["ChatMLTemplate (Default)"]
    A --> F["Llama2ChatTemplate"]
    A --> G["Llama3ChatTemplate"]
    A --> H["Phi3MiniChatTemplate"]
    A --> I["Mistral7BInstructChatTemplate"]
    A --> J["Gemma29BInstructChatTemplate"]
    A --> K["Qwen2dot5ChatTemplate"]
    A --> L["Other Model Templates"]
    
    M["CHAT_TEMPLATE_CACHE"] --> N["ChatTemplateCache.__getitem__"]
    N --> O["Template Instance Lookup"]
```

**Chat Template Class Structure**

Sources: [guidance/chat.py:7-19](), [guidance/chat.py:21-41]()

### Template Resolution Process

```mermaid
graph TD
    A["load_template_class(chat_template)"] --> B{"Is ChatTemplate subclass?"}
    B -->|Yes| C["Use directly"]
    B -->|No| D{"Is string?"}
    
    D -->|Yes| E["Check CHAT_TEMPLATE_CACHE"]
    E --> F{"Found in cache?"}
    F -->|Yes| G["Return cached template"]
    F -->|No| H["Try dynamic creation"]
    
    D -->|No| I["Issue warning"]
    H --> I
    I --> J["Default to ChatMLTemplate"]
    
    K["UnsupportedRoleException"] --> L["Role validation failure"]
```

**Template Resolution and Fallback Logic**

Sources: [guidance/chat.py:53-88]()

## Model-Specific Template Implementations

The system includes comprehensive support for popular language models, each with their own formatting requirements:

| Template Class | Model Examples | Supported Roles | Special Features |
|----------------|----------------|-----------------|------------------|
| `ChatMLTemplate` | Default/OpenAI | system, user, assistant | `<\|im_start\|>` format |
| `Llama2ChatTemplate` | meta-llama/Llama-2-* | system, user, assistant | System in first user message |
| `Llama3ChatTemplate` | meta-llama/Meta-Llama-3-* | system, user, assistant | Header-based format |
| `Phi3MiniChatTemplate` | microsoft/Phi-3-mini-* | system, user, assistant | `<\|role\|>` format |
| `Mistral7BInstructChatTemplate` | mistralai/Mistral-7B-* | user, assistant | No system role support |
| `Gemma29BInstructChatTemplate` | google/gemma-2-* | user, assistant | `<start_of_turn>` format |
| `Qwen2dot5ChatTemplate` | Qwen/Qwen2.5-* | system, user, assistant | `<\|im_start\|>` format |

Sources: [guidance/chat.py:105-376]()

### Example Template Format Comparison

```mermaid
graph LR
    A["User Input: 'Hello'"] --> B["ChatMLTemplate"]
    A --> C["Llama3ChatTemplate"]
    A --> D["Phi3MiniChatTemplate"]
    
    B --> E["<|im_start|>user\nHello<|im_end|>\n"]
    C --> F["<|start_header_id|>user<|end_header_id|>\n\nHello<|eot_id|>"]
    D --> G["<|user|>\nHello<|end|>\n"]
```

**Template Output Format Differences**

Sources: [guidance/chat.py:108-112](), [guidance/chat.py:164-175](), [guidance/chat.py:192-203]()

## Integration with Grammar System

Role blocks integrate with the broader grammar system through AST nodes that represent role boundaries:

```mermaid
graph TD
    A["role() context manager"] --> B["RoleStart AST Node"]
    A --> C["RoleEnd AST Node"]
    
    B --> D["Grammar Parser"]
    C --> D
    
    D --> E["ChatTemplate.get_role_start()"]
    D --> F["ChatTemplate.get_role_end()"]
    
    E --> G["Model-specific role formatting"]
    F --> G
    
    G --> H["Final prompt text"]
    
    I["_active_blocks context"] --> J["Block state management"]
    J --> K["Nested role validation"]
```

**Role Integration with Grammar Processing**

Sources: [guidance/library/_role.py:7-12](), [guidance/library/_block.py:18-24]()

## Usage Patterns and Error Handling

### Stateless Context Restrictions

The role system cannot be used in stateless contexts:

```mermaid
graph TD
    A["block() called"] --> B["_in_stateless_context.get()"]
    B --> C{"stateless=True?"}
    C -->|Yes| D["RuntimeError: Cannot use roles when stateless=True"]
    C -->|No| E["Proceed with block creation"]
```

**Stateless Context Validation**

Sources: [guidance/library/_block.py:16-17]()

### Role Validation and Error Handling

```mermaid
graph TD
    A["get_role_start(role_name)"] --> B{"Role supported?"}
    B -->|No| C["UnsupportedRoleException"]
    B -->|Yes| D["Return role start format"]
    
    C --> E["Error message with role and template class"]
    
    F["ChatTemplate instance"] --> G["Available roles check"]
    G --> H["Model-specific validation"]
```

**Role Support Validation Process**

Sources: [guidance/chat.py:43-51](), [guidance/chat.py:136-137]()

## Template Cache Management

The `CHAT_TEMPLATE_CACHE` provides efficient template lookup and storage:

```mermaid
graph LR
    A["ChatTemplateCache"] --> B["__getitem__(key)"]
    A --> C["__setitem__(key, value)"]
    A --> D["__contains__(key)"]
    
    B --> E["key.replace(' ', '')"]
    C --> E
    D --> E
    
    E --> F["Normalized key lookup"]
    F --> G["Template instance"]
    
    H["Template string"] --> I["Cache key"]
    I --> J["Template class instance"]
```

**Template Caching Architecture**

Sources: [guidance/chat.py:21-41](), [guidance/chat.py:115](), [guidance/chat.py:150]()

---

# Page: JSON and Structured Output

# JSON and Structured Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/library/_json.py](guidance/library/_json.py)
- [guidance/library/_pydantic.py](guidance/library/_pydantic.py)
- [guidance/library/_sequences.py](guidance/library/_sequences.py)
- [tests/unit/library/test_pydantic.py](tests/unit/library/test_pydantic.py)
- [tests/unit/library/test_sequences.py](tests/unit/library/test_sequences.py)

</details>



## Purpose and Scope

This document explains how to use the Guidance library to generate structured data, specifically JSON output, from language models. The Guidance framework provides mechanisms to constrain language model generation to ensure valid syntax and structure, which is critical for downstream processing of model outputs.

While traditional prompting approaches may result in malformed JSON, Guidance guarantees syntactically valid output by using grammar-based constraints. This page covers the core `json()` function, integration with JSON schemas and Pydantic models, and best practices for generating structured outputs.

Sources: [guidance/library/_json.py:1-146]()

## JSON Generation Overview

JSON and Structured Output Generation Flow

```mermaid
graph TD
    subgraph "Schema Input"
        jsonSchema["JSON Schema Object"]
        pydanticModel["pydantic.BaseModel"]
        typeAdapter["pydantic.TypeAdapter"]
    end
    
    subgraph "Schema Processing"
        jsonFunc["json() function"]
        pydanticToJson["pydantic_to_json_schema()"]
        llgOptions["LLGJsonCompileOptions"]
    end
    
    subgraph "Grammar Generation"
        jsonNode["JsonNode"]
        ruleNode["RuleNode"]
        astGeneration["AST Generation"]
    end
    
    subgraph "Execution"
        parsingEngine["TokenParser/ByteParser"]
        llguidance["llguidance.LLInterpreter"]
        modelGeneration["Model Generation"]
        validJson["Valid JSON Output"]
    end
    
    jsonSchema --> jsonFunc
    pydanticModel --> pydanticToJson
    typeAdapter --> pydanticToJson
    pydanticToJson --> jsonFunc
    jsonFunc --> llgOptions
    jsonFunc --> jsonNode
    jsonNode --> ruleNode
    ruleNode --> astGeneration
    astGeneration --> parsingEngine
    parsingEngine --> llguidance
    llguidance --> modelGeneration
    modelGeneration --> validJson
```

The `json()` function at [guidance/library/_json.py:13-140]() translates JSON schemas or Pydantic models into `JsonNode` AST elements with `LLGJsonCompileOptions` configuration. These nodes become part of the grammar system that constrains language model generation to produce syntactically valid JSON through the llguidance parsing engine.

Sources: [guidance/library/_json.py:13-140](), [guidance/library/_pydantic.py:28-35](), [guidance/_ast.py]()

## Core Components

JSON Generation System Architecture

```mermaid
classDiagram
    class json_function {
        +name: Optional[str]
        +schema: Union[None, str, JSONSchema, Type[BaseModel], TypeAdapter]
        +temperature: Optional[float]
        +max_tokens: Optional[int]
        +separators: Optional[tuple[str, str]]
        +whitespace_flexible: bool
        +whitespace_pattern: Optional[str]
        +lenient: bool
        +Returns RuleNode
    }
    
    class JsonNode {
        +schema: dict
        +llg_options: LLGJsonCompileOptions
        +_llguidance_validate()
        +match()
    }
    
    class LLGJsonCompileOptions {
        +whitespace_flexible: bool
        +whitespace_pattern: Optional[str]
        +item_separator: str
        +key_separator: str
        +coerce_one_of: bool
        +lenient: bool
    }
    
    class RuleNode {
        +name: str
        +value: GrammarNode
        +capture()
        +with_temperature()
        +token_limit()
    }
    
    class pydantic_to_json_schema {
        +GenerateJsonSchemaSafe
        +model_json_schema()
        +json_schema()
    }
    
    class GenerateJsonSchemaSafe {
        +generate_inner()
        +validates non-string keys
    }
    
    json_function --> JsonNode: creates
    json_function --> LLGJsonCompileOptions: configures
    json_function --> RuleNode: wraps in
    json_function --> pydantic_to_json_schema: uses for conversion
    JsonNode --> LLGJsonCompileOptions: configured by
    pydantic_to_json_schema --> GenerateJsonSchemaSafe: uses
```

### The `json()` Function

The `json()` function at [guidance/library/_json.py:13-140]() is the primary interface for generating structured JSON output. It processes input schemas and creates a `JsonNode` wrapped in a `RuleNode` with optional constraints:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `name` | `Optional[str]` | Variable name for capturing output | `None` |
| `schema` | `Union[None, str, JSONSchema, Type[BaseModel], TypeAdapter]` | Structure definition | `None` |
| `temperature` | `Optional[float]` | Generation randomness control | `None` |
| `max_tokens` | `Optional[int]` | Token limit constraint | `None` |
| `separators` | `Optional[tuple[str, str]]` | JSON formatting separators | `(", ", ": ")` |
| `whitespace_flexible` | `bool` | Allow flexible whitespace | `False` |
| `whitespace_pattern` | `Optional[str]` | Custom whitespace regex | `None` |
| `lenient` | `bool` | Lenient parsing mode | `False` |

The function returns a `RuleNode` containing a `JsonNode` configured with `LLGJsonCompileOptions` at [guidance/library/_json.py:101-108]().

Sources: [guidance/library/_json.py:13-29](), [guidance/library/_json.py:101-108](), [guidance/library/_json.py:129-140]()

### JSON Schema Support

JSON schemas define the structure, types, and constraints for the generated JSON. The function supports:

- Type constraints (string, number, boolean, object, array)
- Enum values for specific options
- Object properties and required fields
- Array item definitions

Sources: [guidance/library/_json.py:35-74](), [notebooks/guaranteeing_valid_syntax.ipynb:182-195]()

### Pydantic Integration

Pydantic models offer a Python-native way to define JSON structures with type annotations. Guidance converts Pydantic models to JSON schemas internally.

- Supports standard Pydantic models
- Works with `TypeAdapter` for typing primitives
- Handles nested models and complex structures

Sources: [guidance/library/_json.py:84-92](), [guidance/library/_pydantic.py:1-36]()

## Basic Usage

### JSON Generation Process

The `json()` function at [guidance/library/_json.py:13-140]() creates structured output through the following process:

1. **Schema Processing**: Input schemas (JSON schema objects, Pydantic models, or TypeAdapters) are normalized
2. **Options Configuration**: `LLGJsonCompileOptions` are set based on function parameters
3. **Node Creation**: A `JsonNode` is created with the schema and options
4. **Rule Wrapping**: The `JsonNode` is wrapped in a `RuleNode` with optional constraints
5. **Generation**: The model generates JSON conforming to the grammar constraints

### Schema Input Types

The function accepts multiple schema input formats as defined at [guidance/library/_json.py:16-22]():

| Input Type | Processing Method | Example Usage |
|------------|-------------------|---------------|
| `None` | Any valid JSON | `json(name="any_json")` |
| `dict` | Direct JSON schema | `json(schema={"type": "object"})` |
| `str` | Parsed JSON schema | `json(schema='{"type": "string"}')` |
| `pydantic.BaseModel` | Converted via `pydantic_to_json_schema()` | `json(schema=MyModel)` |
| `pydantic.TypeAdapter` | Converted via `pydantic_to_json_schema()` | `json(schema=TypeAdapter(list[int]))` |

### Boolean Schema Handling

Special handling for boolean schemas at [guidance/library/_json.py:73-77]():
- `schema=False`: Raises `ValueError` (unsatisfiable)
- `schema=True`: Equivalent to `schema={}` (any valid JSON)

Sources: [guidance/library/_json.py:13-22](), [guidance/library/_json.py:73-86]()

## Schema-Based Generation

```mermaid
graph TD
    subgraph "Schema Definition"
        jsonSchema["JSON Schema"]
        pydanticModel["Pydantic Model"]
    end
    
    subgraph "Intermediate Representation"
        internalSchema["Grammar Structure"]
        constraints["Type & Format Constraints"]
    end
    
    subgraph "Generation Enforcement"
        tokenConstraints["Token-level Constraints"]
        structureValidation["Structure Validation"]
    end
    
    jsonSchema --> internalSchema
    pydanticModel --> internalSchema
    internalSchema --> constraints
    constraints --> tokenConstraints
    constraints --> structureValidation
```

### Schema Components

| Schema Property | Description | Example |
|-----------------|-------------|---------|
| `type` | Defines the data type | `"type": "string"` |
| `properties` | Object property definitions | `"properties": {"name": {"type": "string"}}` |
| `items` | Array item definitions | `"items": {"type": "integer"}` |
| `enum` | Restricted value set | `"enum": ["red", "green", "blue"]` |
| `required` | Required object properties | `"required": ["id", "name"]` |

Sources: [notebooks/guaranteeing_valid_syntax.ipynb:182-199]()

### Schema Conversion

The `pydantic_to_json_schema()` function at [guidance/library/_pydantic.py:28-35]() handles conversion from Pydantic models to JSON schemas:

| Input Type | Conversion Method | Implementation |
|------------|-------------------|----------------|
| `pydantic.BaseModel` | `model_json_schema()` | Uses `GenerateJsonSchemaSafe` |
| `pydantic.TypeAdapter` | `json_schema()` | Uses `GenerateJsonSchemaSafe` |

The `GenerateJsonSchemaSafe` class at [guidance/library/_pydantic.py:7-25]() extends Pydantic's schema generation to catch unsupported features:

- **Non-string keys**: Raises `TypeError` for dictionary keys that aren't strings, since JSON only supports string keys
- **Type validation**: Ensures generated schemas are compatible with JSON generation constraints

The conversion process at [guidance/library/_json.py:78-86]() handles multiple input formats:
- JSON schema strings are parsed with `json.loads()`
- Pydantic models/adapters are converted via `pydantic_to_json_schema()`
- Schema objects are used directly after validation

Sources: [guidance/library/_pydantic.py:7-25](), [guidance/library/_pydantic.py:28-35](), [guidance/library/_json.py:78-86]()

### Schema Validation

The validation process at [guidance/library/_json.py:122-127]() uses the llguidance backend to verify schema compatibility:

- **Pre-generation validation**: The `JsonNode._llguidance_validate()` method checks if the schema can be properly compiled
- **Error catching**: Identifies unsupported schema features or invalid constraints before generation starts
- **Backend compatibility**: Ensures the schema works with the llguidance parsing engine

The validation flag `VALIDATE = True` at [guidance/library/_json.py:122]() enables this checking, though it's noted that this may not always match the actual backend being used.

Sources: [guidance/library/_json.py:122-127]()

## Pydantic Integration

Pydantic Model to JSON Schema Conversion Flow

```mermaid
graph TD
    subgraph "Pydantic Input Types"
        baseModel["pydantic.BaseModel subclass"]
        typeAdapter["pydantic.TypeAdapter instance"]
    end
    
    subgraph "Schema Generation"
        pydanticToJsonSchema["pydantic_to_json_schema()"]
        generateJsonSchemaSafe["GenerateJsonSchemaSafe"]
        modelJsonSchema["model_json_schema()"]
        adapterJsonSchema["json_schema()"]
    end
    
    subgraph "Validation & Safety"
        keyTypeCheck["Non-string key detection"]
        typeError["TypeError for invalid keys"]
        validatedSchema["Validated JSON Schema"]
    end
    
    subgraph "JSON Generation"
        jsonFunction["json() function"]
        jsonNode["JsonNode with schema"]
        generatedOutput["Valid JSON output"]
    end
    
    baseModel --> pydanticToJsonSchema
    typeAdapter --> pydanticToJsonSchema
    pydanticToJsonSchema --> generateJsonSchemaSafe
    generateJsonSchemaSafe --> modelJsonSchema
    generateJsonSchemaSafe --> adapterJsonSchema
    modelJsonSchema --> keyTypeCheck
    adapterJsonSchema --> keyTypeCheck
    keyTypeCheck --> typeError
    keyTypeCheck --> validatedSchema
    validatedSchema --> jsonFunction
    jsonFunction --> jsonNode
    jsonNode --> generatedOutput
```

### Schema Generation Process

The `pydantic_to_json_schema()` function at [guidance/library/_pydantic.py:28-35]() handles two input types:

1. **BaseModel classes**: Uses `schema.model_json_schema(schema_generator=GenerateJsonSchemaSafe)`
2. **TypeAdapter instances**: Uses `schema.json_schema(schema_generator=GenerateJsonSchemaSafe)`

### Safety Validation

The `GenerateJsonSchemaSafe` class at [guidance/library/_pydantic.py:7-25]() extends Pydantic's `GenerateJsonSchema` to catch incompatible schemas:

- **Dictionary key validation**: Checks `schema["keys_schema"]["type"]` for non-string keys
- **JSON compatibility**: Raises `TypeError` with message "JSON does not support non-string keys, got type {key_type}"
- **Schema structure preservation**: Calls `super().generate_inner(schema)` for valid schemas

This prevents runtime errors during JSON generation by catching type incompatibilities at schema conversion time.

Sources: [guidance/library/_pydantic.py:7-25](), [guidance/library/_pydantic.py:28-35](), [tests/unit/library/test_pydantic.py:173-183]()

### Complex Model Features

Guidance supports advanced Pydantic features as demonstrated in the test suite:

#### Nested Models
Test cases at [tests/unit/library/test_pydantic.py:103-116]() show support for deeply nested `BaseModel` structures with default factories and field customization.

#### Discriminated Unions
The `TestDiscriminatedUnion` class at [tests/unit/library/test_pydantic.py:255-294]() validates support for:
- Multiple discriminated union types with `Literal` type fields
- `Field(..., discriminator="type")` configuration
- Proper validation of required discriminator fields

#### Generic Models
The `TestGeneric` class at [tests/unit/library/test_pydantic.py:215-253]() demonstrates:
- `Generic[T]` type variable support
- Parameterized generic types like `SimpleGeneric[int]`
- Type validation for generic constraints

#### Container Types
Test coverage includes:
- **Tuples**: Variadic (`Tuple[int, ...]`), homogeneous, and heterogeneous at [tests/unit/library/test_pydantic.py:142-165]()
- **Lists**: Nested object lists at [tests/unit/library/test_pydantic.py:186-200]()
- **Dictionaries**: String-keyed dictionaries with object values at [tests/unit/library/test_pydantic.py:168-183]()

#### Literal Types
Support for `Literal` values with multiple types (string, int, bool) as shown at [tests/unit/library/test_pydantic.py:136-139]().

Sources: [tests/unit/library/test_pydantic.py:103-116](), [tests/unit/library/test_pydantic.py:136-165](), [tests/unit/library/test_pydantic.py:186-213](), [tests/unit/library/test_pydantic.py:215-253](), [tests/unit/library/test_pydantic.py:255-294]()

## Advanced Features

### Customizing Output Format

The `LLGJsonCompileOptions` configuration at [guidance/library/_json.py:101-108]() controls JSON formatting:

| Parameter | Type | Description | Default Logic |
|-----------|------|-------------|---------------|
| `separators` | `tuple[str, str]` | (item_separator, key_separator) | `(", ", ": ")` or `(",", ":")` if flexible |
| `whitespace_flexible` | `bool` | Allow flexible whitespace | `False`, set to `True` if `whitespace_pattern` provided |
| `whitespace_pattern` | `Optional[str]` | Custom whitespace regex | `None` |
| `lenient` | `bool` | Lenient parsing mode | `False` |
| `coerce_one_of` | `bool` | Coerce oneOf schemas | `True` (hardcoded) |

#### Separator Logic

The separator selection at [guidance/library/_json.py:91-99]() follows this logic:
- If `whitespace_flexible` or `whitespace_pattern` is set: use compact separators `(",", ":")`
- Otherwise: use spaced separators `(", ", ": ")`
- Custom separators must be a tuple of exactly 2 strings

#### Options Object Creation

The `LLGJsonCompileOptions` object is created at [guidance/library/_json.py:101-108]() with all formatting parameters and passed to the `JsonNode` constructor at [guidance/library/_json.py:117-120]().

Sources: [guidance/library/_json.py:88-99](), [guidance/library/_json.py:101-108](), [guidance/library/_json.py:117-120]()

### Generation Control

The `json()` function applies generation constraints through the `RuleNode` wrapper at [guidance/library/_json.py:134-140]():

| Control Parameter | Implementation | Function Used |
|-------------------|----------------|---------------|
| `temperature` | `with_temperature(rule, temperature)` | Controls randomness in generation |
| `max_tokens` | `token_limit(rule, max_tokens)` | Sets maximum token generation limit |
| `name` | `capture(rule, name)` | Captures output in named variable |

#### Application Order

The constraint application follows this sequence at [guidance/library/_json.py:134-140]():
1. **Temperature**: Applied first if specified
2. **Token limit**: Applied second if specified  
3. **Capture**: Applied last if name is provided

This creates a layered `RuleNode` structure where each constraint wraps the previous one, ensuring proper precedence and execution order.

Sources: [guidance/library/_json.py:134-140](), [guidance/_grammar.py]()

## Sequence Operations for Arrays

The sequence operations in [guidance/library/_sequences.py:1-31]() provide fine-grained control over array-like structures:

| Function | Implementation | Use Case |
|----------|----------------|----------|
| `sequence()` | `repeat(value, min=min_length, max=max_length)` | Variable-length sequences |
| `exactly_n_repeats()` | `repeat(value, min=n_repeats, max=n_repeats)` | Fixed-length sequences |
| `at_most_n_repeats()` | `repeat(value, min=0, max=n_repeats)` | Bounded sequences |
| `one_or_more()` | `repeat(value, min=1)` | Non-empty sequences |
| `zero_or_more()` | `repeat(value, min=0)` | Optional sequences |

### Testing Coverage

The test suite at [tests/unit/library/test_sequences.py:9-257]() validates:

- **Exact repetition**: `TestExactlynRepeats` class tests fixed-count generation
- **Bounded repetition**: `TestAtMostnRepeats` class tests upper-bound constraints  
- **Flexible sequences**: `TestSequence` class tests min/max length combinations
- **Selection integration**: Tests with `select()` function for constrained choices
- **Failure modes**: Validation of constraint violations and error boundaries

These operations work with JSON schemas by providing array length constraints beyond basic JSON schema capabilities.

Sources: [guidance/library/_sequences.py:7-30](), [tests/unit/library/test_sequences.py:9-40](), [tests/unit/library/test_sequences.py:42-76](), [tests/unit/library/test_sequences.py:79-257]()

## Best Practices

### Ensuring Valid Output

1. **Provide Clear Schemas**: The more specific your schema, the better the output
2. **Use Enums for Constrained Values**: Limit choices to valid options
3. **Test with Schema Validation**: Validate generated output against your schema
4. **Handle Optional Fields Explicitly**: Use `Optional[Type]` in Pydantic models

### Performance Considerations

1. **Schema Complexity**: More complex schemas may slow down generation
2. **Token Limits**: Set appropriate `max_tokens` to prevent excessive generation
3. **Temperature**: Lower temperature (0.0-0.3) generally produces more consistent structured output

### Error Handling

1. **Schema Validation**: Guidance validates schemas before generation
2. **Warnings**: Pay attention to warnings about unsupported features
3. **Lenient Mode**: Use `lenient=True` for more permissive generation, but be cautious

Sources: [guidance/library/_json.py:121-133](), [notebooks/guaranteeing_valid_syntax.ipynb:214-217]()

## Complete Example Workflow

```mermaid
graph TD
    subgraph "Schema Definition"
        defineSchema["Define Schema\n(JSON or Pydantic)"]
    end
    
    subgraph "Model Setup"
        initModel["Initialize Language Model"]
    end
    
    subgraph "Generation"
        setupPrompt["Setup Context/Prompt"]
        addJsonGen["Add json() Generation"]
        execute["Execute Generation"]
    end
    
    subgraph "Result Processing"
        accessResult["Access Result via Name"]
        parseJSON["Parse JSON String"]
        validateOutput["Validate Output"]
        useData["Use Structured Data"]
    end
    
    defineSchema --> addJsonGen
    initModel --> setupPrompt
    setupPrompt --> addJsonGen
    addJsonGen --> execute
    execute --> accessResult
    accessResult --> parseJSON
    parseJSON --> validateOutput
    validateOutput --> useData
```

This workflow illustrates the complete process from schema definition to using the structured output in downstream applications, ensuring valid JSON throughout.

Sources: [notebooks/guaranteeing_valid_syntax.ipynb:39-166]()

---

# Page: Tools and Function Calling

# Tools and Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/library/__init__.py](guidance/library/__init__.py)
- [guidance/library/_gen.py](guidance/library/_gen.py)

</details>



This document covers the tools and function calling capabilities in guidance, which enable language models to interact with external functions and APIs during generation. This system allows models to dynamically call Python functions based on structured patterns, enabling complex workflows that combine text generation with programmatic actions.

For information about general text generation functions, see [Core Functions](#4). For structured output without function calling, see [JSON and Structured Output](#5).

## Overview

The guidance library provides a sophisticated tool calling system that integrates seamlessly with the constrained generation engine. Tools are defined as callable functions that can be invoked by the language model during generation, with automatic parsing of function call syntax and execution of the corresponding Python code.

The tool calling system operates through two main components:
- **Tool Definition**: Functions wrapped in the `Tool` class that define callable operations
- **Tool Integration**: Integration with the `gen()` function that enables models to choose between continuing generation or calling tools

```mermaid
graph TB
    subgraph "Tool Calling Architecture"
        A["gen() with tools parameter"]
        B["Tool objects"]
        C["call_grammar"]
        D["tool_call() method"]
        E["Model generation"]
        F["Tool execution"]
        G["Result integration"]
    end
    
    A --> B
    B --> C
    B --> D
    E --> C
    C --> F
    D --> F
    F --> G
    G --> E
```

Sources: [guidance/library/_gen.py:10-88](), [guidance/library/__init__.py:2](), [guidance/library/__init__.py:24]()

## Tool Definition and Usage

Tools in guidance can be created from regular Python functions or explicitly defined using the `Tool` class. The system automatically converts Python functions to `Tool` objects when passed to the `gen()` function.

### Basic Tool Usage

```python
def my_function(param1, param2):
    """A tool that performs some operation."""
    return f"Result: {param1} + {param2}"

# Tools can be used with gen()
lm += gen("result", tools=[my_function], max_tokens=100)
```

### Tool Object Structure

Each `Tool` object contains several key components:

| Component | Purpose |
|-----------|---------|
| `call_grammar` | Grammar that defines how the model should format function calls |
| `tool_call()` | Method that executes the actual function |
| `name` | Identifier for the tool |
| `forced_prefix()` | Method to get unambiguous call prefix |

```mermaid
graph LR
    subgraph "Tool Object Components"
        A["Tool"]
        B["call_grammar"]
        C["tool_call()"]
        D["name"]
        E["forced_prefix()"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
```

Sources: [guidance/library/_gen.py:118](), [guidance/library/_gen.py:126](), [guidance/library/_gen.py:149]()

## Integration with gen() Function

The `gen()` function provides native support for tools through several parameters:

### Tool Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `tools` | `Tool` or `list` or `None` | List of Tool objects or Python functions |
| `hide_tool_call` | `bool` | Controls visibility of tool call text in model context |
| `max_tokens` | `int` | Required when using tools |

### Constraints and Requirements

When using tools with `gen()`, several constraints apply:

- `max_tokens` must be specified (required for tool usage)
- `regex` cannot be used simultaneously with `tools`
- Tool call prefixes must be at least 4 characters for disambiguation

```mermaid
graph TD
    subgraph "Tool Usage Constraints"
        A["gen() with tools"]
        B["max_tokens required"]
        C["regex forbidden"]
        D["prefix >= 4 chars"]
        E["Tool objects created"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
```

Sources: [guidance/library/_gen.py:89-92](), [guidance/library/_gen.py:127-130]()

## Tool Calling Execution Flow

The tool calling system implements a sophisticated execution loop that alternates between model generation and tool execution:

### Execution Algorithm

1. **Option Generation**: Creates selection options including regular generation and tool call prefixes
2. **Model Selection**: Model chooses between continuing generation or calling a tool
3. **Tool Detection**: System detects which tool (if any) was called
4. **Tool Execution**: Executes the called tool and integrates results
5. **Loop Continuation**: Process repeats until max_tokens reached or generation complete

```mermaid
flowchart TD
    A["Start gen() with tools"] --> B["Create selection options"]
    B --> C["Regular generation option"]
    B --> D["Tool call prefix options"]
    C --> E["Model selects option"]
    D --> E
    E --> F{"Tool called?"}
    F -->|Yes| G["Execute tool"]
    F -->|No| H["Continue generation"]
    G --> I["Integrate tool result"]
    I --> J{"Max tokens reached?"}
    H --> J
    J -->|No| E
    J -->|Yes| K["End generation"]
```

Sources: [guidance/library/_gen.py:119-159]()

### Tool Call Detection

The system uses a prefix-based detection mechanism to identify tool calls:

```python
# From the gen() function tool handling logic
for i, tool in enumerate(tools):
    tool_call_prefix = tool.call_grammar.forced_prefix()
    if len(tool_call_prefix) < 4:
        raise ValueError(f"Could not infer unambiguous tool call prefix for tool {tool.name}")
    options.append(
        grammar_gen(regex=regex, stop=tool_call_prefix, temperature=temperature, max_tokens=max_tokens, name=f"tool{i}")
    )
```

Sources: [guidance/library/_gen.py:125-133]()

## Advanced Features

### Hidden Tool Calls

The `hide_tool_call` parameter allows control over whether tool call text appears in the model's context:

```python
# Tool call text hidden from model context
lm += gen("result", tools=[my_tool], hide_tool_call=True, max_tokens=100)
```

When `hide_tool_call=True`, the system uses temporary model states to execute tools without permanently adding the call syntax to the model's context.

```mermaid
graph LR
    subgraph "Hidden Tool Call Flow"
        A["Model generates prefix"]
        B["Temporary model state"]
        C["Tool execution"]
        D["Result integration"]
        E["Original context preserved"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [guidance/library/_gen.py:146-150]()

### Direct Tool Calling

The `call_tool()` function provides direct tool invocation without the generation loop:

```python
@guidance
def call_tool(lm, tool):
    lm += tool.call_grammar
    lm += tool.tool_call()
    return lm
```

This function bypasses the selection mechanism and directly executes a specific tool.

Sources: [guidance/library/_gen.py:174-178]()

### Tool State Management

The system manages tool state through variable removal and context blocks:

- Tool detection variables (e.g., `tool0`, `tool1`) are removed after processing
- Tool calls can be wrapped in context blocks for organization
- Results are integrated back into the main generation flow

Sources: [guidance/library/_gen.py:144-153]()

---

# Page: Visualization and Debugging

# Visualization and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/graphpaper-inline/src/App.svelte](client/graphpaper-inline/src/App.svelte)
- [client/graphpaper-inline/src/TokenGrid.svelte](client/graphpaper-inline/src/TokenGrid.svelte)
- [client/graphpaper-inline/src/stitch.ts](client/graphpaper-inline/src/stitch.ts)
- [guidance/resources/graphpaper-inline.html](guidance/resources/graphpaper-inline.html)
- [guidance/trace/_trace.py](guidance/trace/_trace.py)
- [guidance/visual/__init__.py](guidance/visual/__init__.py)
- [guidance/visual/_renderer.py](guidance/visual/_renderer.py)

</details>



This document covers the visualization and debugging system in guidance, which provides real-time interactive visualization of guidance program execution primarily within Jupyter notebooks. The system renders token-by-token generation, displays metrics, supports multimodal content, and offers debugging capabilities through interactive tooltips and trace inspection.

For information about the core execution flow that generates the data being visualized, see [Execution Flow](#2.2). For details about model backends that provide the underlying token generation, see [Model Backends](#3).

## System Architecture

The visualization system bridges Python execution in the Jupyter kernel with a JavaScript frontend running in the browser. It uses a message-passing architecture to stream real-time updates during guidance program execution.

### Overall Architecture

```mermaid
graph TB
    subgraph "Python Kernel"
        TH["TraceHandler"]
        AR["AutoRenderer"]
        JWR["JupyterWidgetRenderer"]
        SW["StitchWidget"]
    end
    
    subgraph "Message Layer"
        SQ["send_queue"]
        RQ["recv_queue"]
        EX["Exchange"]
    end
    
    subgraph "Browser Frontend"
        IH["graphpaper-inline.html"]
        AS["App.svelte"]
        TG["TokenGrid.svelte"]
        CA["CustomAudio.svelte"]
    end
    
    TH --> AR
    AR --> JWR
    JWR --> SW
    JWR --> SQ
    JWR <-- RQ
    SQ --> EX
    RQ <-- EX
    EX <--> IH
    IH --> AS
    AS --> TG
    AS --> CA
```

Sources: [guidance/visual/_renderer.py:206-550](), [client/graphpaper-inline/src/App.svelte:1-253]()

### Message Communication Flow

The system uses asynchronous message queues to communicate between Python and JavaScript:

```mermaid
sequenceDiagram
    participant GE as "Guidance Engine"
    participant TH as "TraceHandler"
    participant R as "Renderer"
    participant SQ as "send_queue"
    participant FE as "Frontend"
    
    GE->>TH: "create TraceNode"
    TH->>R: "TraceMessage"
    R->>SQ: "serialize message"
    SQ->>FE: "kernelmsg"
    FE->>R: "clientmsg (ready)"
    R->>SQ: "ClientReadyAckMessage"
    SQ->>FE: "acknowledgment"
```

Sources: [guidance/visual/_renderer.py:130-204](), [client/graphpaper-inline/src/stitch.ts:115-203]()

## Renderer System

The renderer system automatically detects the execution environment and provides appropriate visualization capabilities.

### Renderer Class Hierarchy

```mermaid
classDiagram
    class Renderer {
        <<abstract>>
        +update(message, topic)
    }
    
    class AutoRenderer {
        -_renderer: Renderer
        -_env: Environment
        +renderer_type()
    }
    
    class JupyterWidgetRenderer {
        -stitch_widget: StitchWidget
        -send_queue: Queue
        -recv_queue: Queue
        -_messages: list[GuidanceMessage]
        +has_divergence()
        +enable_debug()
        +get_debug_data()
    }
    
    class DoNothingRenderer {
    }
    
    Renderer <|-- AutoRenderer
    Renderer <|-- JupyterWidgetRenderer  
    Renderer <|-- DoNothingRenderer
    AutoRenderer --> Renderer
```

Sources: [guidance/visual/_renderer.py:50-550]()

### Environment Detection

The `AutoRenderer` automatically selects the appropriate renderer based on environment detection:

| Environment | Renderer Used | Capabilities |
|-------------|---------------|--------------|
| Jupyter Notebook (with stitch) | `JupyterWidgetRenderer` | Full interactive visualization |
| Jupyter Notebook (no stitch) | `DoNothingRenderer` | No visualization |
| Terminal/CLI | `DoNothingRenderer` | No visualization (planned) |

Sources: [guidance/visual/_renderer.py:512-550]()

## Message Types and Communication

The system uses a strongly-typed message system for communication between Python and JavaScript components.

### Core Message Types

```mermaid
classDiagram
    class GuidanceMessage {
        +message_id: number
        +class_name: string
    }
    
    class TraceMessage {
        +trace_id: number
        +parent_trace_id: number
        +node_attr: NodeAttr
    }
    
    class MetricMessage {
        +name: string
        +value: number|string|Array
        +scalar: boolean
    }
    
    class ExecutionStartedMessage {
    }
    
    class ExecutionCompletedMessage {
        +last_trace_id: number
        +is_err: boolean
    }
    
    GuidanceMessage <|-- TraceMessage
    GuidanceMessage <|-- MetricMessage
    GuidanceMessage <|-- ExecutionStartedMessage
    GuidanceMessage <|-- ExecutionCompletedMessage
```

Sources: [client/graphpaper-inline/src/stitch.ts:71-114]()

### Node Attribute Types

Node attributes represent different types of content that can be visualized:

```mermaid
classDiagram
    class NodeAttr {
        +class_name: string
    }
    
    class TextOutput {
        +value: string
        +is_input: boolean
        +is_generated: boolean
        +is_force_forwarded: boolean
        +latency_ms: number
    }
    
    class TokenOutput {
        +token: Token
        +top_k: Array~Token~
    }
    
    class ImageOutput {
        +value: string
        +format: string
        +is_input: boolean
    }
    
    class AudioOutput {
        +value: string
        +format: string
        +is_input: boolean
    }
    
    class RoleOpenerInput {
        +name: string
        +text: string
        +closer_text: string
    }
    
    NodeAttr <|-- TextOutput
    TextOutput <|-- TokenOutput
    NodeAttr <|-- ImageOutput
    NodeAttr <|-- AudioOutput
    NodeAttr <|-- RoleOpenerInput
```

Sources: [client/graphpaper-inline/src/stitch.ts:6-69](), [guidance/trace/_trace.py:14-200]()

## Frontend Visualization Components

The frontend is built using Svelte and provides interactive token-level visualization with real-time updates.

### Component Architecture

```mermaid
graph TB
    subgraph "Frontend Components"
        AS["App.svelte"]
        TG["TokenGrid.svelte"]
        TGI["TokenGridItem.svelte"]
        CA["CustomAudio.svelte"]
        CV["CustomVideo.svelte"]
        MR["MetricRecord.svelte"]
        SH["StitchHandler.svelte"]
    end
    
    AS --> TG
    AS --> MR
    AS --> SH
    TG --> TGI
    TG --> CA
    TG --> CV
```

Sources: [client/graphpaper-inline/src/App.svelte:1-253](), [client/graphpaper-inline/src/TokenGrid.svelte:1-680]()

### Token Visualization Features

The `TokenGrid` component provides rich token-level visualization:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Token Coloring | Background colors based on probability, latency, or type | `bgStyle()` function using d3 color scales |
| Token Underlining | Underline intensity based on probability/latency | `underlineStyle()` with CSS borders |
| Interactive Tooltips | Hover tooltips showing token details and top-k candidates | `longhover` custom action |
| Role Visualization | Visual grouping of tokens by conversation roles | Role tracking in component state |
| Multimodal Support | Embedded audio, video, and image content | Specialized components for each media type |

Sources: [client/graphpaper-inline/src/TokenGrid.svelte:79-508]()

### Real-time Metrics Display

The system displays real-time metrics during execution:

```mermaid
graph LR
    subgraph "Execution Metrics"
        S["status"]
        WT["wall time"]
        C["consumed"]
        TR["token reduction"]
        AL["avg latency"]
    end
    
    subgraph "Resource Metrics"
        CPU["cpu"]
        RAM["ram"]
        GPU["gpu"]
        VRAM["vram"]
    end
```

Sources: [client/graphpaper-inline/src/App.svelte:51-70]()

## Debug Capabilities

The visualization system provides comprehensive debugging capabilities for guidance program development.

### Debug Mode

The `JupyterWidgetRenderer` includes a debug mode that captures detailed message history:

```python
# Enable debug mode to capture message history
renderer.enable_debug()

# Get debug data as JSON string
debug_data = renderer.get_debug_data()

# Clear debug history
renderer.clear_debug_data()
```

Sources: [guidance/visual/_renderer.py:436-494]()

### Trace Divergence Detection

The renderer detects when execution diverges from previous paths and handles visualization updates accordingly:

```mermaid
flowchart TD
    TM["TraceMessage received"]
    HD{"has_divergence()"}
    SA["Find shared ancestor"]
    RD["Send ResetDisplayMessage"]
    RP["Replay from ancestor"]
    AM["Add message"]
    
    TM --> HD
    HD -->|true| SA
    SA --> RD
    RD --> RP
    RP --> AM
    HD -->|false| AM
```

Sources: [guidance/visual/_renderer.py:259-328]()

### Interactive Token Inspection

The frontend provides detailed token inspection through hover tooltips:

| Information | Description |
|-------------|-------------|
| Token Text | The actual token text with special character rendering |
| Probability | Token generation probability |
| Latency | Time taken to generate the token |
| Type | Input, Generated, or Force-forwarded |
| Top-k Candidates | Alternative tokens with probabilities |
| Masking Status | Whether candidates were masked during generation |

Sources: [client/graphpaper-inline/src/TokenGrid.svelte:390-508]()

## Integration with Jupyter

The system integrates deeply with Jupyter notebooks through the `stitch` widget framework and IPython event handling.

### Widget Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> Creating
    Creating --> Displayed: display(widget)
    Displayed --> Observing: observe clientmsg
    Observing --> Communicating: send/receive messages
    Communicating --> Cleanup: cell completion
    Cleanup --> [*]
```

The renderer manages widget lifecycle and handles cell execution events:

Sources: [guidance/visual/_renderer.py:114-128](), [guidance/visual/_renderer.py:366-418]()

### Stitch Widget Integration

The system uses the `stitch` package to embed the frontend application:

```python
def _create_stitch_widget() -> "StitchWidget":
    from stitch import StitchWidget
    
    w = StitchWidget()
    w.initial_width = "100%"
    w.initial_height = "auto"
    w.srcdoc = _get_src_doc_template()  # Loads bundled HTML
    return w
```

Sources: [guidance/visual/_renderer.py:76-86]()

### Message Serialization

Messages are serialized for transmission between Python and JavaScript:

| Direction | Format | Handler |
|-----------|--------|---------|
| Python → JS | JSON via `kernelmsg` | `serialize_message()` |
| JS → Python | JSON via `clientmsg` | `deserialize_message()` |

Sources: [guidance/visual/_renderer.py:190-198](), [client/graphpaper-inline/src/App.svelte:174-177]()

The visualization and debugging system provides a comprehensive development experience for guidance programs, enabling real-time inspection of token generation, metrics monitoring, and interactive debugging capabilities within the familiar Jupyter notebook environment.

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [guidance/metrics/_metrics.py](guidance/metrics/_metrics.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/model_integration/library/test_gen.py](tests/model_integration/library/test_gen.py)
- [tests/model_integration/test_model.py](tests/model_integration/test_model.py)
- [tests/model_specific/llama_cpp_tests/test_llama_cpp.py](tests/model_specific/llama_cpp_tests/test_llama_cpp.py)
- [tests/model_specific/test_transformers.py](tests/model_specific/test_transformers.py)
- [tests/utils.py](tests/utils.py)

</details>



This page documents the testing and evaluation infrastructure for the Guidance framework. It covers the utilities and methods for testing Guidance programs, evaluating language models, and ensuring code quality. For information about the development infrastructure and contribution guidelines, see page 9.

## Overview of Testing in Guidance

The Guidance framework includes a comprehensive testing infrastructure designed to validate grammar behavior, model interactions, and output quality. Testing in Guidance involves several key components:

1. **Testing utilities** - Helper functions in `tests/utils.py` for testing models and grammars
2. **Model selection fixtures** - Pytest fixtures in `tests/conftest.py` for easily using different models in tests
3. **Mock models** - `models.Mock` class for deterministic testing
4. **Grammar validation** - Tools for testing grammar correctness using `check_match_success_with_guards()` and related functions
5. **Model evaluation** - Methods for comparing and evaluating model outputs using `guidance.metrics`

### Testing Architecture

```mermaid
graph TD
    subgraph "Core Testing Infrastructure"
        conftest["tests/conftest.py<br/>pytest_addoption()<br/>selected_model fixture"]
        utils["tests/utils.py<br/>get_model()<br/>check_match_success_with_guards()<br/>generate_and_check()"]
        mockmodels["models.Mock<br/>deterministic testing"]
        grammarvalidation["Grammar Validation<br/>check_match_failure()<br/>ByteParserException"]
    end
    
    subgraph "Model-Specific Tests"
        llamacpp_tests["tests/model_specific/llama_cpp_tests/<br/>test_llama_cpp.py"]
        transformers_tests["tests/model_specific/test_transformers.py<br/>phi3_model fixture<br/>llama3_model fixture"]
        integration_tests["tests/model_integration/<br/>test_model.py<br/>test_gen.py"]
    end
    
    subgraph "Evaluation Framework"
        metrics["guidance.metrics._metrics.py<br/>Monitor class<br/>GuidanceEngineMetrics"]
        evaluation["Model Output Evaluation<br/>engine.metrics properties"]
    end
    
    conftest --> llamacpp_tests
    conftest --> transformers_tests
    conftest --> integration_tests
    utils --> grammarvalidation
    utils --> mockmodels
    metrics --> evaluation
    integration_tests --> metrics
```

Sources: [tests/conftest.py:1-218](), [tests/utils.py:1-218](), [guidance/metrics/_metrics.py:1-291]()

## Testing Utilities

Guidance provides various utilities for testing, primarily located in `tests/utils.py`. These utilities help with model selection, grammar testing, and output validation.

### Model Testing Utilities

The core model testing utilities include:

- `get_model(model_name, caching=False, **kwargs)` - Gets a model by name prefix (openai, transformers, llama_cpp)
- `get_openai_model(model_name, caching=False, **kwargs)` - Gets an OpenAI model with caching for efficient test execution
- `get_transformers_model(model_name, caching=False, **kwargs)` - Gets a Transformers model with caching
- `get_llama_cpp_model(model_name, caching=False, **kwargs)` - Gets a LlamaCpp model with caching

### Model Utility Implementation Details

```mermaid
graph TD
    subgraph "tests/utils.py Model Functions"
        get_model["get_model(model_name, caching, **kwargs)<br/>Line 47-56"]
        get_openai_model["get_openai_model(model_name, caching, **kwargs)<br/>Line 59-71<br/>opanai_model_cache dict"]
        get_transformers_model["get_transformers_model(model_name, caching, **kwargs)<br/>Line 77-88<br/>transformers_model_cache dict"]
        get_llama_cpp_model["get_llama_cpp_model(model_name, caching, **kwargs)<br/>Line 95-118<br/>llama_cpp_model_cache dict"]
    end
    
    subgraph "Model Backends"
        guidance_models_OpenAI["guidance.models.OpenAI"]
        guidance_models_Transformers["guidance.models.Transformers"]
        guidance_models_LlamaCpp["guidance.models.LlamaCpp"]
    end
    
    get_model -->|"'openai:' prefix"| get_openai_model
    get_model -->|"'transformers:' prefix"| get_transformers_model
    get_model -->|"'llama_cpp:' prefix"| get_llama_cpp_model
    
    get_openai_model --> guidance_models_OpenAI
    get_transformers_model --> guidance_models_Transformers
    get_llama_cpp_model --> guidance_models_LlamaCpp
```

Other useful model testing utilities:

- `slowdown()` - Adds a random delay (10-30 seconds) to limit test execution rate for API-calling tests
- `env_or_fail(var_name)` - Gets an environment variable or fails the test with assertion
- `env_or_skip(var_name)` - Gets an environment variable or skips the test using `pytest.skip()`
- `check_run_with_temperature(lm, desired_temperature)` - Verifies model temperature settings by checking `lm.engine.called_temperatures`
- `remote_image_url()` - Returns a test image URL for multimodal testing

Sources: [tests/utils.py:47-56](), [tests/utils.py:59-118](), [tests/utils.py:16-44](), [tests/utils.py:200-218]()

### Grammar Testing Utilities

Guidance provides powerful utilities for testing grammar behavior:

- `check_match_success_with_guards(grammar, test_string)` - Tests if a grammar successfully matches a string with prefix/suffix guards
- `check_match_failure(bad_string, grammar, **kwargs)` - Tests if a grammar correctly fails to match a string and validates the `ByteParserException`
- `generate_and_check(grammar_callable, test_string, capture_key="my_capture", eos_token="<s>")` - Tests generation with a grammar using `models.Mock` and checks the result

### Grammar Testing Implementation

```mermaid
graph TD
    subgraph "Grammar Testing Functions"
        check_match_success_with_guards["check_match_success_with_guards(grammar, test_string)<br/>Line 121-130<br/>Uses PREFIX/SUFFIX guards"]
        check_match_failure["check_match_failure(bad_string, grammar, **kwargs)<br/>Line 132-154<br/>Validates ByteParserException"]
        generate_and_check["generate_and_check(grammar_callable, test_string)<br/>Line 165-197<br/>Uses models.Mock"]
    end
    
    subgraph "Core Grammar Components"
        GrammarNode["guidance._ast.GrammarNode<br/>match() method"]
        ByteParserException["guidance._parser.ByteParserException<br/>consumed_bytes<br/>current_byte<br/>allowed_bytes"]
        models_Mock["guidance.models.Mock<br/>Deterministic testing"]
    end
    
    check_match_success_with_guards --> GrammarNode
    check_match_failure --> ByteParserException
    generate_and_check --> models_Mock
    generate_and_check --> GrammarNode
```

Example usage of the grammar testing utilities:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `check_match_success_with_guards()` | Verify grammar accepts valid input | `grammar`, `test_string` |
| `check_match_failure()` | Verify grammar rejects invalid input | `bad_string`, `grammar`, `good_bytes`, `failure_byte`, `allowed_bytes` |
| `generate_and_check()` | Test grammar generation with mock model | `grammar_callable`, `test_string`, `capture_key`, `eos_token` |

Sources: [tests/utils.py:121-130](), [tests/utils.py:132-154](), [tests/utils.py:165-197](), [tests/utils.py:156-163]()

## Model Selection for Testing

Guidance provides a flexible way to select models for testing through pytest fixtures defined in `tests/conftest.py`.

### The `selected_model` Fixture

The `selected_model` fixture is the main entry point for test cases that need a model:

```python
@pytest.fixture(scope="session")
def selected_model(selected_model_name: str) -> models.Model:
    """Get a concrete model for tests
    
    This fixture is for tests which are supposed
    to run against any LLM supported by guidance.
    Rather than loading a model themselves, each test
    can just use this fixture, and get a 'live'
    model.
    """
```

The fixture uses a naming convention: `<loader>_<model>_<host>` where loader is `transformers` or `llamacpp`, model contains relevant information, and host is `cpu` or `gpu`.

### Model Selection Architecture

```mermaid
graph TD
    subgraph "tests/conftest.py Fixtures"
        pytest_addoption["pytest_addoption(parser)<br/>Line 7-16<br/>GUIDANCE_SELECTED_MODEL env var"]
        selected_model_name["selected_model_name fixture<br/>Line 19-21<br/>pytestconfig.getoption()"]
        selected_model["selected_model fixture<br/>Line 24-199<br/>Session scope"]
        llamacpp_model["llamacpp_model fixture<br/>Line 202-208<br/>isinstance(models.LlamaCpp)"]
        transformers_model["transformers_model fixture<br/>Line 211-217<br/>isinstance(models.Transformers)"]
    end
    
    subgraph "Model Backends"
        models_LlamaCpp["models.LlamaCpp<br/>hf_hub_download integration"]
        models_Transformers["models.Transformers<br/>BitsAndBytesConfig integration"]
    end
    
    pytest_addoption --> selected_model_name
    selected_model_name --> selected_model
    selected_model --> llamacpp_model
    selected_model --> transformers_model
    selected_model --> models_LlamaCpp
    selected_model --> models_Transformers
```

### Command Line Integration

The model selection system integrates with pytest's command line interface:

- `--selected_model` CLI argument to specify which model to use
- `GUIDANCE_SELECTED_MODEL` environment variable as default
- Default value: `"transformers_gpt2_cpu"`

Sources: [tests/conftest.py:7-16](), [tests/conftest.py:19-21](), [tests/conftest.py:24-199](), [tests/conftest.py:202-217]()

### Available Test Models

The `selected_model` fixture supports a variety of models with specific configurations:

| Model Family | CPU Variants | GPU Variants | Special Features |
|--------------|--------------|--------------|------------------|
| **GPT-2** | `transformers_gpt2_cpu` (default) | `transformers_gpt2_gpu` | Fast testing |
| **Gemma 2** | `transformers_gemma2_9b_cpu`, `llamacpp_gemma2_9b_cpu` | `transformers_gemma2_9b_gpu` | Requires `HF_TOKEN` |
| **Llama 2** | `llamacpp_llama2_7b_cpu` | `llamacpp_llama2_7b_gpu` | Uses `TheBloke/Llama-2-7B-GGUF` |
| **Llama 3** | `transformers_llama3_8b_cpu`, `llamacpp_llama3.2_3b_cpu` | `transformers_llama3_8b_gpu` | Requires `HF_TOKEN` |
| **Phi Models** | `transformers_phi2_cpu`, `transformers_phi3_mini_4k_instruct_cpu`, `transformers_phi4_mini_cpu` | `transformers_phi2_gpu`, `transformers_phi3_small_8k_instruct_gpu`, `transformers_phi4_mini_gpu` | Various context lengths |
| **Mistral** | `transformers_mistral_7b_cpu`, `llamacpp_mistral_7b_cpu` | - | 7B parameter model |
| **Qwen 2.5** | `transformers_qwen2dot5_0dot5b_cpu`, `transformers_qwen2dot5_0dot5b_instruct_cpu` | `transformers_qwen2dot5_0dot5b_gpu`, `transformers_qwen2dot5_0dot5b_instruct_gpu` | Small 0.5B model |

### Model Configuration Details

The fixture handles specific model configurations:
- **Quantization**: Uses `BitsAndBytesConfig` for memory-efficient loading
- **Device mapping**: Automatically configures `device_map` for GPU variants
- **Context windows**: Sets appropriate `n_ctx` values for LlamaCpp models
- **Trust remote code**: Enables for models requiring it (Phi, etc.)

Example usage in a test:

```python
def test_simple_generation(selected_model):
    lm = selected_model
    lm += "2 + 2 = " + gen("answer", max_tokens=5)
    assert len(lm["answer"]) > 0
```

Sources: [tests/conftest.py:44-196](), [tests/conftest.py:197-199]()

## Writing Tests for Guidance Programs

This section covers how to write effective tests for Guidance programs, including testing grammars, models, and generation properties.

### Testing Grammars

Grammar testing verifies that the grammar parsers and generators work correctly. Guidance provides utilities for testing both grammar matches and failures. The key functions are in `tests/utils.py`:

```python
def test_email_grammar():
    from guidance import gen
    from tests.utils import check_match_success_with_guards, check_match_failure
    
    # Create a grammar that matches email addresses
    email_grammar = gen(regex=r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
    
    # Test successful matches
    check_match_success_with_guards(email_grammar, "test@example.com")
    
    # Test failures - this will raise ByteParserException
    check_match_failure(
        bad_string="not_an_email",
        grammar=email_grammar
    )
```

### Testing with Mock Models

The `models.Mock` class is useful for deterministic testing. It returns predetermined byte sequences, allowing for reproducible tests:

```python
from guidance import models, gen

def test_with_mock():
    # Create a mock model that returns "World" when prompted
    lm = models.Mock("World".encode())
    
    # Run the model with a grammar
    lm += "Hello " + gen('name', max_tokens=5)
    
    # Assert the result
    assert lm["name"] == "World"
```

The `generate_and_check` utility uses a `models.Mock` internally with EOS token guards:

```python
def test_number_generation():
    from tests.utils import generate_and_check
    from guidance import gen
    
    # This function will create a Mock model and test the round trip
    model = generate_and_check(
        lambda name: gen(regex="[0-9]+", name=name),
        "42"
    )
    assert model["my_capture"] == "42"
```

### Model-Specific Testing Patterns

Real-world tests often need to handle model-specific behaviors. The test suite includes patterns for handling these cases:

#### LlamaCpp-Specific Testing
```python
def test_llama_cpp_batch_handling(llamacpp_model):
    # Test batch size handling
    batch_size = llamacpp_model.engine.model_obj.n_batch
    long_str = llamacpp_model.engine.tokenizer.bos_token.decode("utf-8") * batch_size
    llamacpp_model += text_to_grammar(llamacpp_model.engine.tokenizer, long_str)
    llamacpp_model += gen(max_tokens=10, regex=r".+")
```

#### Transformers-Specific Testing
```python
def test_transformers_chat_format(transformers_model):
    # Test chat template integration
    if transformers_model.engine.tokenizer._orig_tokenizer.chat_template:
        with user():
            transformers_model += "Hello!"
        with assistant():
            transformers_model += "Hi there!"
```

Sources: [tests/utils.py:121-154](), [tests/utils.py:165-197](), [tests/model_specific/llama_cpp_tests/test_llama_cpp.py:150-196](), [tests/model_specific/test_transformers.py:204-252]()

## Model Evaluation and Metrics

Guidance provides a comprehensive metrics system for evaluating and monitoring language model performance. The evaluation infrastructure is built around the `guidance.metrics` module and engine-level metrics collection.

### Metrics Architecture

The metrics system consists of several key components:

```mermaid
graph TD
    subgraph "guidance.metrics._metrics.py"
        Monitor["Monitor class<br/>Line 154-291<br/>Collects system metrics"]
        GuidanceEngineMetrics["GuidanceEngineMetrics schema<br/>Token counting"]
        MonitoringMetric["MonitoringMetric enum<br/>Line 125-137<br/>CPU_USAGE, GPU_USAGE, etc."]
        PeriodicMetricsGenerator["PeriodicMetricsGenerator<br/>Line 20-98<br/>Background monitoring"]
    end
    
    subgraph "Engine Integration"
        engine_metrics["engine.metrics property<br/>engine_input_tokens<br/>engine_output_tokens<br/>engine_backtrack_tokens"]
        model_token_count["model.token_count<br/>Total token count"]
        engine_called_temperatures["engine.called_temperatures<br/>Temperature tracking"]
    end
    
    subgraph "Evaluation Methods"
        metrics_smoke_test["Smoke tests<br/>test_metrics_smoke()<br/>test_metrics_select()"]
        temperature_verification["Temperature verification<br/>check_run_with_temperature()"]
        token_reduction["Token reduction calculation<br/>1 - (output_tokens / total_tokens)"]
    end
    
    Monitor --> engine_metrics
    GuidanceEngineMetrics --> engine_metrics
    engine_metrics --> metrics_smoke_test
    engine_called_temperatures --> temperature_verification
    engine_metrics --> token_reduction
```

### Core Metrics Types

The `MonitoringMetric` enum defines the available metrics:

| Metric Type | Purpose | Source |
|-------------|---------|--------|
| `CPU_USAGE` | System CPU utilization | `psutil.cpu_percent()` |
| `MEM_USAGE` | System memory usage | `psutil.virtual_memory()` |
| `GPU_USAGE` | GPU utilization | `gpustat` library |
| `GPU_USED_MEM` | GPU memory usage | `gpustat` library |
| `INPUT_TOKENS` | Tokens sent to model | `engine.metrics.engine_input_tokens` |
| `OUTPUT_TOKENS` | Tokens generated by model | `engine.metrics.engine_output_tokens` |
| `BACKTRACK_TOKENS` | Tokens backtracked during generation | `engine.metrics.engine_backtrack_tokens` |
| `TOKEN_COUNT` | Total tokens in model state | `model.token_count` |
| `TOKEN_REDUCTION` | Efficiency metric | `1 - (output_tokens / total_tokens)` |
| `AVG_LATENCY` | Average generation latency | Calculated from timing data |

### Practical Evaluation Examples

#### Basic Metrics Collection
```python
def test_metrics_smoke(selected_model):
    lm = selected_model
    lm.engine.reset_metrics()  # Reset counters
    
    lm += "Generate the next letter: a b c d "
    lm += gen("first", max_tokens=1)
    
    # Check metrics are populated
    assert lm.engine.metrics.engine_output_tokens >= 1
    assert lm.engine.metrics.engine_input_tokens >= 1
```

#### Temperature Verification
```python
def test_temperature_usage(selected_model):
    from tests.utils import check_run_with_temperature
    
    lm = selected_model
    lm += "Count: 1, 2, 3, " + gen("next", temperature=0.8, max_tokens=1)
    
    # Verify the temperature was actually used
    check_run_with_temperature(lm, 0.8)
```

#### Generation Efficiency Analysis
```python
def test_generation_efficiency(selected_model):
    lm = selected_model
    lm.engine.reset_metrics()
    
    # Test with constrained generation
    lm += "I will " + select([
        "ride a bicycle down the road",
        "row in a boat along the river", 
        "go for a swim in the ocean"
    ])
    
    # Verify efficient generation (few output tokens needed)
    input_tokens = lm.engine.metrics.engine_input_tokens
    output_tokens = lm.engine.metrics.engine_output_tokens
    assert input_tokens > output_tokens  # Guidance should be efficient
```

Sources: [guidance/metrics/_metrics.py:125-137](), [guidance/metrics/_metrics.py:154-291](), [tests/model_integration/library/test_gen.py:50-99](), [tests/utils.py:200-218]()

## CI/CD and Test Configuration

Guidance uses pytest with specific configuration for continuous integration and testing. The testing infrastructure is configured through `pyproject.toml` and organized into several test categories.

### Pytest Configuration

The test configuration is defined in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
addopts = "--strict-markers"
markers = [
    "resource_intensive: Tests which readily exceed resources such as memory",
    "asyncio: Make async tests to run"
]
```

### Test Structure and Organization

Tests are organized in a structured hierarchy:

```mermaid
graph TD
    subgraph "Test Directory Structure"
        tests_root["tests/"]
        conftest["tests/conftest.py<br/>Global fixtures"]
        utils["tests/utils.py<br/>Testing utilities"]
        
        subgraph "Model-Specific Tests"
            model_specific["tests/model_specific/"]
            llama_cpp_tests["tests/model_specific/llama_cpp_tests/<br/>test_llama_cpp.py"]
            transformers_tests["tests/model_specific/test_transformers.py"]
        end
        
        subgraph "Integration Tests"
            model_integration["tests/model_integration/"]
            test_model["tests/model_integration/test_model.py<br/>Cross-model behavior"]
            test_gen["tests/model_integration/library/test_gen.py<br/>Generation functions"]
        end
        
        subgraph "Specialized Tests"
            unit_tests["Unit tests for components"]
            notebook_tests["Notebook validation tests"]
            resource_intensive["Tests with @pytest.mark.resource_intensive"]
        end
    end
    
    tests_root --> conftest
    tests_root --> utils
    tests_root --> model_specific
    tests_root --> model_integration
    tests_root --> unit_tests
    llama_cpp_tests --> conftest
    transformers_tests --> conftest
    test_model --> conftest
    test_gen --> conftest
```

### Test Markers and Categories

The framework uses pytest markers to categorize tests:

- `@pytest.mark.resource_intensive` - Tests that consume significant memory or compute resources
- `@pytest.mark.asyncio` - Tests that require async execution
- `@pytest.mark.parametrize` - Tests that run with multiple parameter combinations
- `@pytest.mark.skip` or `@pytest.mark.xfail` - Tests that are conditionally skipped

### Platform and Model Compatibility Testing

The test suite handles platform-specific and model-specific behavior:

#### Conditional Test Execution
```python
def test_repeat_calls(llamacpp_model, selected_model_name):
    # Platform-specific failure handling
    fail_combinations = [
        # ("llamacpp_llama2_7b_cpu", "3.9", "Windows", "AMD64"),
        # ... more combinations
    ]
    
    expect_failure = False
    python_maj_min = f"{sys.version_info[0]}.{sys.version_info[1]}"
    for f_c in fail_combinations:
        if (selected_model_name == f_c[0] and 
            python_maj_min == f_c[1] and 
            platform.system() == f_c[2]):
            expect_failure = True
```

#### Model-Specific Fixtures
```python
@pytest.fixture(scope="module")
def phi3_model(selected_model, selected_model_name):
    if selected_model_name in ["transformers_phi3_mini_4k_instruct_cpu"]:
        return selected_model
    else:
        pytest.skip("Requires Phi3 model")
```

Sources: [pyproject.toml:9-14](), [tests/model_specific/llama_cpp_tests/test_llama_cpp.py:51-135](), [tests/model_specific/test_transformers.py:9-23]()

## Summary

The Guidance testing and evaluation infrastructure provides a comprehensive set of tools for validating grammar behavior, model interactions, and output quality. The key components include:

1. Model testing utilities for selecting and configuring models
2. Grammar testing utilities for validating grammar behavior
3. The `selected_model` fixture for flexible model selection
4. Mock models for deterministic testing
5. Evaluation methods for comparing model outputs

These tools allow developers to write effective tests for Guidance programs and evaluate language models on various tasks.

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/call_cpu_tests.yml](.github/workflows/call_cpu_tests.yml)
- [.github/workflows/call_gpu_tests.yml](.github/workflows/call_gpu_tests.yml)
- [.github/workflows/notebook_tests.yml](.github/workflows/notebook_tests.yml)
- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.github/workflows/pypi_upload.yml](.github/workflows/pypi_upload.yml)
- [guidance/models/_byte_tokenizer.py](guidance/models/_byte_tokenizer.py)
- [guidance/models/_engine/_tokenizer.py](guidance/models/_engine/_tokenizer.py)
- [setup.py](setup.py)
- [tests/model_integration/test_tokenizers.py](tests/model_integration/test_tokenizers.py)
- [tests/tokenizer_common.py](tests/tokenizer_common.py)
- [tests/unit/test_ll.py](tests/unit/test_ll.py)

</details>



This page documents the development and CI/CD infrastructure for the Guidance project. It covers the development environment setup, testing framework, build pipeline, and deployment processes used to maintain and improve the codebase. For information about the architecture and components of the Guidance library itself, see [Architecture](#2).

## Development Setup

### Installation for Development

To set up the Guidance repository for local development:

```bash
# Clone the repository
git clone https://github.com/guidance-ai/guidance
cd guidance

# Install in development mode
pip install -e .

# Install with additional dependencies for testing
pip install -e .[test]
```

### Dependencies

The project organizes dependencies into purpose-specific groups:

| Dependency Group | Purpose | Installation Command |
|-----------------|---------|---------------------|
| Base | Core functionality | `pip install -e .` |
| Test | Testing infrastructure | `pip install -e .[test]` |
| Unittest | Minimal testing dependencies | `pip install -e .[unittest]` |
| LlamaCpp | LlamaCpp integration | `pip install -e .[llamacpp]` |
| Transformers | Transformers integration | `pip install -e .[transformers]` |
| Docs | Documentation building | `pip install -e .[docs]` |
| Bench | Benchmarking tools | `pip install -e .[bench]` |
| All | All dependencies | `pip install -e .[all]` |

Sources: [setup.py:25-129]()

## CI/CD Pipeline

Guidance uses GitHub Actions for continuous integration and deployment. The CI/CD system automatically tests code changes, builds packages, and publishes releases.

### CI Workflow Architecture

```mermaid
flowchart TB
    subgraph "CI Workflow Types"
        PR["Pull Request (PR) Workflow"]
        CI["CI Tests Workflow"]
        NB["Notebook Tests"]
        PyPI["PyPI Upload"]
    end
    
    subgraph "Test Categories"
        UnitTests["Unit Tests"]
        CPUTests["CPU Tests"]
        GPUTests["GPU Tests"]
        CredTests["Credentialed Tests"]
        NotebookTests["Notebook Tests"]
    end
    
    subgraph "Test Matrix"
        OS["Operating Systems<br>Linux, Windows, macOS"]
        Python["Python Versions<br>3.9, 3.10, 3.11, 3.12"]
        Models["Model Types<br>GPT2, Llama, Phi3, etc."]
    end
    
    PR --> UnitTests
    PR --> CPUTests
    
    CI --> CredTests
    CI --> CPUTests
    CI --> GPUTests
    
    NB --> NotebookTests
    
    UnitTests --> OS
    UnitTests --> Python
    
    CPUTests --> OS
    CPUTests --> Python
    CPUTests --> Models
    
    GPUTests --> Python
    GPUTests --> Models
    
    CredTests --> Python
    NotebookTests --> Python
```

Sources: [.github/workflows/pull_request.yml:1-76](), [.github/workflows/ci_tests.yml:1-129](), [.github/workflows/notebook_tests.yml:1-80]()

### Workflow Types

The project uses several specialized GitHub Actions workflows:

1. **Pull Request Workflow** (`.github/workflows/pull_request.yml`):
   - Triggered by pull requests and push events
   - Runs unit tests on all supported platforms and Python versions
   - Runs a minimal set of model tests on CPU

2. **CI Tests Workflow** (`.github/workflows/ci_tests.yml`):
   - Runs on schedule or manual dispatch
   - Comprehensive test suite with:
     - Tests requiring API credentials
     - CPU tests with various models
     - GPU tests with various models

3. **Notebook Tests Workflow** (`.github/workflows/notebook_tests.yml`):
   - Tests Jupyter notebooks with papermill
   - Runs on schedule or manual dispatch

4. **PyPI Upload Workflow** (`.github/workflows/pypi_upload.yml`):
   - Builds and publishes packages to PyPI
   - Triggered by releases or manual dispatch

Sources: [.github/workflows/pull_request.yml:1-76](), [.github/workflows/ci_tests.yml:1-129](), [.github/workflows/notebook_tests.yml:1-80](), [.github/workflows/pypi_upload.yml:1-177]()

## Testing Framework

The testing infrastructure thoroughly tests all aspects of the library across different environments and model configurations.

### Test Organization

```mermaid
flowchart LR
    subgraph "Test Directory Structure"
        Tests["tests/"]
        Unit["tests/unit/"]
        Models["tests/model_specific/"]
        Integration["tests/model_integration/"]
        Notebooks["tests/notebooks/"]
        Need["tests/need_credentials/"]
        Utils["tests/utils.py"]
    end
    
    subgraph "Test Types"
        BasicTests["Basic Unit Tests"]
        TokenizerTests["Tokenizer Tests"]
        ModelTests["Model-Specific Tests"]
        LibraryTests["Library Function Tests"]
        NotebookExamples["Notebook Examples"]
        APITests["API Service Tests"]
    end
    
    Tests --> Unit
    Tests --> Models
    Tests --> Integration
    Tests --> Notebooks
    Tests --> Need
    Tests --> Utils
    
    Unit --> BasicTests
    Integration --> TokenizerTests
    Integration --> LibraryTests
    Models --> ModelTests
    Notebooks --> NotebookExamples
    Need --> APITests
    
    Utils --> ModelTests
    Utils --> LibraryTests
```

Sources: [tests/model_specific/test_transformers.py:1-200](), [tests/model_integration/test_tokenizers.py:1-36](), [tests/model_integration/library/test_gen.py:1-282]()

### Test Categories and Fixtures

1. **Unit Tests**: Basic functionality tests that don't require model loading
2. **Model Integration Tests**: Generic tests applied to different model backends
3. **Model-Specific Tests**: Tests targeting specific model implementations
4. **Notebook Tests**: Ensures notebook examples work correctly
5. **Credentialed Tests**: Tests requiring API access to remote services

Tests use pytest fixtures to dynamically select model backends based on environment:

```python
@pytest.fixture(scope="module")
def phi3_model(selected_model, selected_model_name):
    if selected_model_name in ["transformers_phi3_mini_4k_instruct_cpu"]:
        return selected_model
    else:
        pytest.skip("Requires Phi3 model")
```

Sources: [tests/model_specific/test_transformers.py:8-21]()

### Pytest Configuration

Pytest configuration in `pyproject.toml` defines special test markers:

```toml
[tool.pytest.ini_options]
addopts = "--strict-markers"
markers = [
    "resource_intensive: Tests which readily exceed resources such as memory",
    "asyncio: Make async tests to run"
]
```

Sources: [pyproject.toml:9-14]()

## Build and Distribution System

The project uses a comprehensive build system to create and publish packages for multiple platforms and Python versions.

### Build and Release Pipeline

```mermaid
flowchart TB
    subgraph "Release Workflow"
        Trigger["Release Trigger<br>(Tag or Manual)"]
        GenerateMatrix["Generate Build Matrix"]
        BuildWheels["Build Wheels"]
        BuildSDist["Build Source Distribution"]
        Assemble["Assemble Artifacts"]
        Test["Test Wheels"]
        Publish["Publish to PyPI"]
    end
    
    subgraph "Build Matrix"
        direction TB
        OS1["Linux x86_64"]
        OS2["Windows x86_64"]
        OS3["macOS arm64"]
        
        PY1["Python 3.9"]
        PY2["Python 3.10"]
        PY3["Python 3.11"]
        PY4["Python 3.12"]
    end
    
    Trigger --> GenerateMatrix
    GenerateMatrix --> BuildWheels
    Trigger --> BuildSDist
    
    BuildWheels --> OS1
    BuildWheels --> OS2
    BuildWheels --> OS3
    
    OS1 --> Assemble
    OS2 --> Assemble
    OS3 --> Assemble
    BuildSDist --> Assemble
    
    Assemble --> Test
    Test --> Publish
```

Sources: [.github/workflows/pypi_upload.yml:1-177]()

### Build Components

1. **Matrix Generation**: Dynamically generates a build matrix for all platform/version combinations
2. **Wheel Building**: Uses cibuildwheel to create binary wheels for each combination
3. **Source Distribution**: Creates an sdist package
4. **Testing**: Tests the built wheels on various platforms
5. **Publishing**: Uploads verified packages to PyPI

The build process handles platform-specific considerations like QEMU for cross-platform builds and specialized tooling for GPU support.

Sources: [.github/workflows/pypi_upload.yml:14-172]()

## Development Tools

### Code Quality Tools

The project uses several tools to maintain code quality:

| Tool | Purpose | Configuration |
|------|---------|--------------|
| Black | Code formatting | Line length: 99 |
| isort | Import sorting | Matched to Black profile |
| mypy | Type checking | Configured with exceptions for external dependencies |

Sources: [pyproject.toml:16-62]()

### Performance Monitoring

The project includes a built-in performance monitoring system in the `guidance.metrics` module:

```mermaid
flowchart TB
    subgraph "Metrics System"
        Monitor["Monitor"]
        PeriodicGen["PeriodicMetricsGenerator"]
        PostExec["PostExecMetrics"]
    end
    
    subgraph "Tracked Metrics"
        CPU["CPU Usage"]
        Memory["Memory Usage"]
        GPU["GPU Usage"]
        VRAM["GPU Memory"]
        Tokens["Token Statistics"]
        Latency["Processing Latency"]
    end
    
    subgraph "Metric Collection"
        Engine["GuidanceEngineMetrics"]
        psutil["psutil Library"]
        gpustat["gpustat Library"]
    end
    
    Monitor --> CPU
    Monitor --> Memory
    Monitor --> GPU
    Monitor --> VRAM
    Monitor --> Tokens
    Monitor --> Latency
    
    PeriodicGen --> Monitor
    PostExec --> Monitor
    
    Monitor --> Engine
    Monitor --> psutil
    Monitor --> gpustat
```

This monitoring system tracks:

- System resources (CPU, memory, GPU utilization)
- Token statistics (input, output, backtracking)
- Processing performance metrics

Sources: [guidance/metrics/_metrics.py:1-296]()

## Version Control and Ignored Files

The project's `.gitignore` file excludes:

- Build artifacts (`/build`, `/dist`, `*.egg-info`)
- Cache files (`__pycache__/`, `.ipynb_checkpoints`, `*.diskcache`)
- Environment files (`.env`, `venv/`)
- IDE-specific files (`.vscode`, `.vs`, `.idea/`)
- Compiled native libraries (`*.so`, `*.pyd`)

Sources: [.gitignore:1-28]()

## Package Structure

The `setup.py` script defines the package structure and dependencies:

```python
setup(
    name="guidance",
    version=find_version("guidance", "__init__.py"),
    url="https://github.com/guidance-ai/guidance",
    author="Guidance Maintainers",
    author_email="maintainers@guidance-ai.org",
    description="A guidance language for controlling large language models.",
    packages=find_packages(exclude=["notebooks", "client", "tests", "tests.*"]),
    package_data={"guidance": ["resources/*"]},
    python_requires=">=3.9",
    install_requires=install_requires,
    extras_require={
        "all": all_requires,
        "unittest": unittest_requires,
        "llamacpp": llamacpp_requires,
        "transformers": transformers_requires,
        "test": test_requires,
        "docs": doc_requires,
        "bench": bench_requires,
        **extras_requires,
    },
)
```

Sources: [setup.py:108-130]()

## Contributing

When contributing to the Guidance project, the development infrastructure facilitates testing and quality assurance:

1. **Fork and Pull Request Model**: Contributions are made through pull requests
2. **Automated Testing**: All PRs are automatically tested via the CI pipeline
3. **Test Coverage**: New features should include appropriate tests
4. **Code Style**: Formatting is enforced by Black and isort

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api_examples.rst](docs/api_examples.rst)
- [notebooks/api_examples/models/AzureOpenAI.ipynb](notebooks/api_examples/models/AzureOpenAI.ipynb)
- [notebooks/art_of_prompt_design/react.ipynb](notebooks/art_of_prompt_design/react.ipynb)
- [notebooks/art_of_prompt_design/use_clear_syntax.ipynb](notebooks/art_of_prompt_design/use_clear_syntax.ipynb)
- [notebooks/chatgpt_vs_open_source_on_harder_tasks.ipynb](notebooks/chatgpt_vs_open_source_on_harder_tasks.ipynb)
- [notebooks/guaranteeing_valid_syntax.ipynb](notebooks/guaranteeing_valid_syntax.ipynb)
- [notebooks/testing_lms.ipynb](notebooks/testing_lms.ipynb)
- [notebooks/tutorials/chat.ipynb](notebooks/tutorials/chat.ipynb)
- [notebooks/tutorials/regex_constraints.ipynb](notebooks/tutorials/regex_constraints.ipynb)
- [notebooks/tutorials/token_healing.ipynb](notebooks/tutorials/token_healing.ipynb)
- [tests/notebooks/test_notebooks.py](tests/notebooks/test_notebooks.py)

</details>



This page provides a comprehensive guide to the examples and tutorials available in the guidance library. These materials demonstrate core concepts, advanced patterns, and practical applications through hands-on Jupyter notebooks and code examples.

The examples are organized into several categories ranging from basic usage to advanced techniques like structured generation, tool integration, and model evaluation. For core API documentation, see [Core Functions](#4). For model backend configuration details, see [Model Backends](#3).

## Tutorial Categories and Organization

The guidance repository contains examples organized into distinct categories based on complexity and use case:

```mermaid
graph TD
    Examples["Examples and Tutorials"] --> BasicTutorials["notebooks/tutorials/"]
    Examples --> ArtOfPrompt["notebooks/art_of_prompt_design/"]
    Examples --> APIExamples["notebooks/api_examples/"]
    Examples --> CoreExamples["notebooks/ (root level)"]
    
    BasicTutorials --> ChatTutorial["chat.ipynb"]
    BasicTutorials --> TokenHealing["token_healing.ipynb"]
    BasicTutorials --> RegexConstraints["regex_constraints.ipynb"]
    
    ArtOfPrompt --> UseClearSyntax["use_clear_syntax.ipynb"]
    ArtOfPrompt --> ReactPattern["react.ipynb"]
    
    APIExamples --> ModelsAPI["models/"]
    ModelsAPI --> AzureOpenAI["AzureOpenAI.ipynb"]
    
    CoreExamples --> ValidSyntax["guaranteeing_valid_syntax.ipynb"]
    CoreExamples --> TestingLMs["testing_lms.ipynb"]
    CoreExamples --> ModelComparison["chatgpt_vs_open_source_on_harder_tasks.ipynb"]
```

Sources: [notebooks/tutorials/chat.ipynb](), [notebooks/art_of_prompt_design/use_clear_syntax.ipynb](), [notebooks/api_examples/models/AzureOpenAI.ipynb](), [notebooks/guaranteeing_valid_syntax.ipynb]()

## Getting Started Examples

### Basic Chat and Role Management

The foundational tutorial for chat-based interactions demonstrates role tag usage and conversation management:

| Tutorial | Key Concepts | Code Entities |
|----------|--------------|---------------|
| `chat.ipynb` | Role tags, multi-turn conversations, hidden blocks | `system()`, `user()`, `assistant()`, `@guidance`, `plan_for_goal()` |
| `token_healing.ipynb` | Tokenization optimization, boundary effects | `models.Transformers()`, `models.LlamaCpp()`, `gen()` |

**Core Chat Pattern:**
```python
@guidance
def plan_for_goal(lm, goal: str):
    with system():
        lm += "You are a helpful assistant."
    with user():
        lm += f"I want to {goal}"
    with assistant():
        lm += gen(name='plan', max_tokens=500)
```

Sources: [notebooks/tutorials/chat.ipynb:105-169](), [notebooks/tutorials/token_healing.ipynb:88-94]()

### Structured Output Generation

The structured generation examples show how to guarantee valid JSON and constrained formats:

```mermaid
graph LR
    UserInput["User Intent"] --> GuidanceFunction["@guidance function"]
    GuidanceFunction --> StructuredGen["gen() with constraints"]
    StructuredGen --> ValidJSON["Valid JSON Output"]
    
    GuidanceFunction --> SelectFunction["select() from options"]
    GuidanceFunction --> JsonSchema["json() with schema"]
    
    ValidJSON --> ParsedOutput["Parsed Python Object"]
```

The `generate_character()` function in [notebooks/guaranteeing_valid_syntax.ipynb:100-120]() demonstrates this pattern using `gen()`, `select()`, and schema validation.

Sources: [notebooks/guaranteeing_valid_syntax.ipynb:84-123](), [notebooks/guaranteeing_valid_syntax.ipynb:277-281]()

## Advanced Patterns and Techniques

### The Art of Prompt Design Series

This series demonstrates sophisticated prompting techniques and best practices:

**Clear Syntax Enforcement:**
The `use_clear_syntax.ipynb` notebook shows how to structure prompts for consistent, parseable output using guidance templates rather than traditional prompting.

**ReAct Pattern Implementation:**
The `react.ipynb` notebook provides two approaches to implementing the ReAct (Reasoning + Acting) pattern:

| Approach | Implementation | Key Functions |
|----------|----------------|---------------|
| Tools API | `gen()` with tools parameter | `sqrt()`, `age()`, `log()` tool functions |
| Stateful Control | Custom guidance function with loops | `react_prompt_example()`, `select()` for tool choice |

```mermaid
graph TD
    Question["User Question"] --> ThoughtAction["Thought/Action Loop"]
    ThoughtAction --> ToolSelection["select(tool_names)"]
    ToolSelection --> ToolExecution["Tool Function Call"]
    ToolExecution --> Observation["Observation Result"]
    Observation --> NextThought["Next Thought"]
    NextThought --> FinalAnswer["Final Answer"]
    
    ToolSelection --> sqrt["sqrt()"]
    ToolSelection --> age["age()"] 
    ToolSelection --> log["log()"]
```

Sources: [notebooks/art_of_prompt_design/react.ipynb:196-211](), [notebooks/art_of_prompt_design/use_clear_syntax.ipynb:156-171]()

### Model Comparison and Evaluation

The `chatgpt_vs_open_source_on_harder_tasks.ipynb` notebook demonstrates systematic model comparison using guidance's unified chat syntax:

**Unified Chat Format:**
```python
find_roots = guidance('''
{{~#system~}}
{{llm.default_system_prompt}}
{{~/system}}
{{#user~}}
Please find the roots of the following equation: {{equation}}
{{~/user}}
{{#assistant~}}
{{gen 'answer' temperature=0}}
{{~/assistant~}}''')
```

This approach enables testing across `Vicuna`, `MPT`, and `ChatGPT` models using identical prompts.

Sources: [notebooks/chatgpt_vs_open_source_on_harder_tasks.ipynb:156-171](), [notebooks/chatgpt_vs_open_source_on_harder_tasks.ipynb:114-117]()

## Model Integration Examples

### API Model Configuration

The API examples demonstrate integration with various model backends:

```mermaid
graph TD
    ModelTypes["Model Integration"] --> Local["Local Models"]
    ModelTypes --> Remote["Remote APIs"]
    
    Local --> LlamaCpp["models.LlamaCpp()"]
    Local --> Transformers["models.Transformers()"]
    
    Remote --> OpenAI["models.OpenAI()"]
    Remote --> AzureOpenAI["create_azure_openai_model()"]
    
    AzureOpenAI --> AzureConfig["azure_endpoint, azure_deployment"]
    AzureOpenAI --> AuthMethods["API key or DefaultAzureCredential"]
```

**Azure OpenAI Configuration:**
The `AzureOpenAI.ipynb` example shows the configuration pattern using `create_azure_openai_model()` with parameters like `azure_endpoint`, `azure_deployment`, and authentication via `azure_ad_token_provider`.

Sources: [notebooks/api_examples/models/AzureOpenAI.ipynb:97-106](), [notebooks/api_examples/models/AzureOpenAI.ipynb:58-61]()

## Testing and Evaluation Framework

### Systematic LLM Testing

The `testing_lms.ipynb` notebook introduces systematic testing approaches for LLM applications:

**Email Assistant Testing Pattern:**
```python
email_format = guidance('''
{{#user~}}
INSTRUCTION: {{instruction}}
HIGHLIGHTED TEXT: {{input}}
SOURCE: {{source}}
{{~/user}}
{{#assistant~}}
{{gen 'answer' temperature=0 max_tokens=1000}}
{{~/assistant~}}''')
```

This demonstrates how to create reproducible test cases for LLM-powered applications using guidance's template system.

**Test Infrastructure:**
The automated testing uses `papermill` to execute notebooks programmatically:

| Test Class | Purpose | Key Methods |
|------------|---------|-------------|
| `TestTutorials` | Basic tutorial validation | `test_regex_constraints()`, `test_token_healing()` |
| `TestModels` | Model integration tests | `test_azure_openai()` |
| `TestArtOfPromptDesign` | Advanced pattern tests | `test_use_clear_syntax()`, `test_react()` |

Sources: [notebooks/testing_lms.ipynb:131-162](), [tests/notebooks/test_notebooks.py:35-57](), [tests/notebooks/test_notebooks.py:15-24]()

## Running the Examples

### Local Setup Requirements

Most examples require model setup. Local models use:
- `models.LlamaCpp()` with GGUF files from Hugging Face
- `models.Transformers()` with model identifiers like `"microsoft/Phi-3-mini-4k-instruct"`

### Testing Infrastructure

The notebook testing system at [tests/notebooks/test_notebooks.py]() uses `papermill` to execute notebooks with parameterization:

```python
def run_notebook(notebook_path: pathlib.Path, params: Optional[Dict[str, Any]] = None):
    pm.execute_notebook(
        input_path=notebook_path, 
        output_path=output_path, 
        parameters=params
    )
```

This enables automated validation of all tutorial content during CI/CD.

### Environment Configuration

Examples requiring API access use environment variables:
- `AZUREAI_OPENAI_CHAT_ENDPOINT` for Azure OpenAI
- `AZUREAI_OPENAI_CHAT_DEPLOYMENT_NAME` for deployment names
- Authentication via API keys or `DefaultAzureCredential`

Sources: [tests/notebooks/test_notebooks.py:15-24](), [notebooks/api_examples/models/AzureOpenAI.ipynb:42-52](), [docs/api_examples.rst:8-10]()