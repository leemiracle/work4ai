<!-- source: DeepWiki mcp.deepwiki.com · repo guidance-ai/guidance · page 2 Architecture · fetched 2026-11-19 -->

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

