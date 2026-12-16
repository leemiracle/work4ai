<!-- source: DeepWiki mcp.deepwiki.com · repo guidance-ai/guidance · page 10 Examples and Tutorials · fetched 2026-11-19 -->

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