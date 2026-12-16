<!-- source: DeepWiki mcp.deepwiki.com · repo guidance-ai/guidance · page 4 Core Functions · fetched 2026-11-19 -->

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

