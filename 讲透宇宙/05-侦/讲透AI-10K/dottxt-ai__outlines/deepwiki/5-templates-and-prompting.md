<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · page 5 Templates and Prompting · fetched 2026-11-19 -->

# Templates and Prompting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/babyagi.py](examples/babyagi.py)
- [examples/math_generate_code.py](examples/math_generate_code.py)
- [examples/meta_prompting.py](examples/meta_prompting.py)
- [examples/pick_odd_one_out.py](examples/pick_odd_one_out.py)
- [examples/react.py](examples/react.py)
- [examples/self_consistency.py](examples/self_consistency.py)
- [outlines/__init__.py](outlines/__init__.py)
- [outlines/templates.py](outlines/templates.py)
- [tests/test_templates.py](tests/test_templates.py)

</details>



This page provides an overview of Outlines' template system and advanced prompting patterns. The `Template` class enables structured prompt engineering by separating prompt logic from application code using Jinja2 templating. Combined with the `Generator` class, templates support sophisticated prompting workflows including few-shot learning, chain-of-thought reasoning, and multi-step agent patterns.

For detailed documentation of the `Template` class and its filters, see page **5.1: Template System**. For concrete examples of prompting techniques with implementation details, see page **5.2: Advanced Prompting Patterns**.

## Template System Overview

The template system is implemented in [outlines/templates.py:1-202]() and provides Jinja2-based prompt templating with specialized features for LLM workflows:

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| **Template Class** | Dynamic prompt construction with variables and control flow | `Template.from_string()`, `Template.from_file()` |
| **Built-in Filters** | Extract function metadata (name, docstring, source, args, schema) | `name`, `description`, `source`, `signature`, `args`, `schema` filters |
| **File Templates** | Version-controlled prompts with inheritance and includes | `jinja2.FileSystemLoader` with `extends` and `include` directives |
| **Custom Filters** | User-defined filters for domain-specific formatting | `filters` parameter in `from_string()` and `from_file()` |

**Sources:** [outlines/templates.py:59-122](), [outlines/templates.py:156-200]()

## Integration with Generator

Templates integrate with the `Generator` class to enable structured prompting workflows. The typical pattern involves:

1. **Template Creation**: Define prompts using `Template.from_string()` or `Template.from_file()`.
2. **Template Rendering**: Call the template instance with variables to generate a prompt string.
3. **Generation**: Pass the rendered prompt to a `Generator` (for structured output) or a model directly.

#### Template and Generator Integration Pattern

```mermaid
graph LR
    TemplateFile["Template.from_file('prompts/example.txt')"]
    TemplateStr["Template.from_string(content)"]
    TemplateCall["template(var1=value, var2=value)"]
    PromptStr["Rendered Prompt String"]
    Model["outlines.from_openai()"]
    GeneratorClass["Generator(model, output_type)"]
    Generation["generator(prompt)"]
    Result["Structured Output"]
    
    TemplateFile --> TemplateCall
    TemplateStr --> TemplateCall
    TemplateCall --> PromptStr
    PromptStr --> Generation
    Model --> GeneratorClass
    GeneratorClass --> Generation
    Generation --> Result
```

**Sources:** [examples/babyagi.py:20-23](), [examples/react.py:24-43](), [examples/meta_prompting.py:25-29](), [outlines/generator.py:1-20]()

## Basic Template Usage Example

The following example from the codebase demonstrates the template pattern:

```python
# Create template from string
solve_template = Template.from_string(
    """{{question}}
    Rephrase : : as a true or false statement, identify an Object, relationship and subject
    """
)

# Create model
model = outlines.from_openai(client, "gpt-4o-mini")

# Render template and generate
prompt = solve_template(question="What is 2+2?")
answer = model(prompt, max_tokens=500)
```

Templates support Jinja2 features including conditionals, loops, and filters:

```python
# Template with loop and custom variables
few_shot_template = Template.from_string(
    """
    {% for example in examples %}
    QUESTION: {{example.question}}
    CODE: {{example.code}}
    {% endfor %}
    QUESTION: {{question}}
    CODE:"""
)
```

**Sources:** [examples/meta_prompting.py:25-42](), [examples/math_generate_code.py:23-32]()

## File-Based Template Organization

The codebase demonstrates organized prompt management using file-based templates. The BabyAGI example loads multiple prompt templates from files:

```python
# Load prompts from files
perform_task_ppt = Template.from_file("prompts/babyagi_perform_task.txt")
create_tasks_ppt = Template.from_file("prompts/babyagi_create_task.txt")
prioritize_tasks_ppt = Template.from_file("prompts/babyagi_prioritize_task.txt")

# Use templates in workflow
prompt = perform_task_ppt(objective=objective, task=task)
result = complete(prompt)
```

File-based templates support Jinja2's `extends` and `include` directives for template composition and reuse.

**Sources:** [examples/babyagi.py:21-23](), [examples/pick_odd_one_out.py:22](), [tests/test_templates.py:236-297]()

## Advanced Prompting Patterns Overview

The codebase includes several examples demonstrating advanced prompting techniques. These patterns combine templates with structured generation to implement sophisticated LLM workflows:

| Pattern | Example | Purpose | Key Techniques |
|---------|---------|---------|----------------|
| **Chain-of-Thought** | [examples/pick_odd_one_out.py]() | Multi-step reasoning with intermediate outputs | Few-shot examples, structured reasoning, stop sequences |
| **ReAct** | [examples/react.py]() | Reasoning + Acting with tool use | Thought-Action-Observation loop, JSON schema for choices |
| **Meta-Prompting** | [examples/meta_prompting.py]() | Dynamic expert selection and multi-stage prompting | Template composition, context building, expert simulation |
| **BabyAGI** | [examples/babyagi.py]() | Autonomous task management agent | File-based templates, task decomposition |
| **Self-Consistency** | [examples/self_consistency.py]() | Multiple reasoning paths with voting | Sampling `n` outputs, regex extraction, consensus selection |
| **Code Generation** | [examples/math_generate_code.py]() | Few-shot learning for code generation | In-context examples, code execution |

These patterns are explored in detail on page **5.2: Advanced Prompting Patterns**.

**Sources:** [examples/react.py:1-106](), [examples/babyagi.py:1-123](), [examples/meta_prompting.py:1-169](), [examples/pick_odd_one_out.py:1-47](), [examples/self_consistency.py:1-74](), [examples/math_generate_code.py:1-45]()

## Template and Structured Generation Pattern

Templates work seamlessly with structured generation to implement complex workflows. The following pattern is common in the codebase:

#### ReAct Pattern with Templates and JSON Schema

```mermaid
sequenceDiagram
    participant User
    participant Template["Template.from_string()"]
    participant Model["outlines.from_openai()"]
    participant ModeGen["Generator(model, mode_schema)"]
    participant ActionGen["Generator(model, action_schema)"]
    participant TextGen["Generator(model)"]
    participant ExternalAPI["search_wikipedia()"]
    
    User->>Template: Create ReAct prompt template
    User->>Model: Initialize model
    User->>ModeGen: Generator with mode_schema (Tho/Act)
    User->>ActionGen: Generator with action_schema (Search/Finish)
    User->>TextGen: Generator for free text
    
    loop "ReAct Loop"
        User->>ModeGen: Generate mode choice
        ModeGen-->>User: "Tho" or "Act"
        
        alt "Mode is Tho"
            User->>TextGen: Generate thought
            TextGen-->>User: Reasoning text
        else "Mode is Act"
            User->>ActionGen: Generate action choice
            ActionGen-->>User: "Search" or "Finish"
            
            alt "Action is Search"
                User->>TextGen: Generate search query
                TextGen-->>User: Query text
                User->>ExternalAPI: search_wikipedia(query)
                ExternalAPI-->>User: Search results
            else "Action is Finish"
                User->>User: Break loop
            end
        end
    end
```

This pattern demonstrates:
- Templates for multi-turn prompt construction [examples/react.py:38-42]().
- `JsonSchema` constraints for structured choices [examples/react.py:56-75]().
- Multiple `Generator` instances with different output types [examples/react.py:77-79]().
- Integration with external APIs [examples/react.py:45-50]().

**Sources:** [examples/react.py:24-105](), [examples/pick_odd_one_out.py:22-46]()

## Custom Filter System

Templates include a set of custom Jinja2 filters for working with functions and schemas:

| Filter | Implementation | Purpose |
|--------|----------|---------|
| `name` | `get_fn_name` | Extract callable name [outlines/templates.py:203-214]() |
| `description` | `get_fn_description` | Get first line of docstring [outlines/templates.py:228-234]() |
| `source` | `get_fn_source` | Get function source code [outlines/templates.py:245-251]() |
| `signature` | `get_fn_signature` | Extract function signature [outlines/templates.py:262-268]() |
| `args` | `get_fn_args` | Get formatted argument list [outlines/templates.py:216-226]() |
| `schema` | `get_schema` | Render Pydantic/dict schemas [outlines/templates.py:280-286]() |

**Sources:** [outlines/templates.py:188-200](), [tests/test_templates.py:182-234]()

---

