<!-- source: DeepWiki mcp.deepwiki.com · repo vibrantlabsai/ragas · page 5 Prompt Management System · fetched 2026-11-19 -->

# Prompt Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ragas/exceptions.py](src/ragas/exceptions.py)
- [src/ragas/prompt/__init__.py](src/ragas/prompt/__init__.py)
- [src/ragas/prompt/base.py](src/ragas/prompt/base.py)
- [src/ragas/prompt/mixin.py](src/ragas/prompt/mixin.py)
- [src/ragas/prompt/pydantic_prompt.py](src/ragas/prompt/pydantic_prompt.py)
- [src/ragas/prompt/utils.py](src/ragas/prompt/utils.py)
- [tests/unit/prompt/test_base_prompt.py](tests/unit/prompt/test_base_prompt.py)
- [tests/unit/prompt/test_prompt_utils.py](tests/unit/prompt/test_prompt_utils.py)
- [tests/unit/test_import.py](tests/unit/test_import.py)
- [tests/unit/test_prompt.py](tests/unit/test_prompt.py)

</details>



This page covers how Ragas structures, manages, and executes LLM prompts using the `PydanticPrompt` and related classes. It describes the class hierarchy, prompt lifecycle (construction → generation → parsing → adaptation), and the `PromptMixin` interface used by metrics and synthesizers.

For details on how the LLM interfaces that receive these prompts are implemented, see [LLM and Embedding Integration](#6). For how metrics consume prompts through `PromptMixin`, see [Metric Base Classes](#4.1). For testset synthesizer prompt usage, see [Query Synthesizers](#7.3).

---

## Class Hierarchy

All prompt types in Ragas extend `BasePrompt`. The primary production class is `PydanticPrompt`, which provides type-safe input/output using Pydantic models.

**Prompt class hierarchy**

```mermaid
classDiagram
    class BasePrompt {
        +name: str
        +language: str
        +original_hash: Optional[str]
        +generate(llm, data)*
        +generate_multiple(llm, data, n)*
        +save(file_path)
        +load(file_path)$
    }

    class PydanticPrompt {
        +input_model: Type[InputModel]
        +output_model: Type[OutputModel]
        +instruction: str
        +examples: List[Tuple[InputModel, OutputModel]]
        +to_string(data) str
        +generate(llm, data, ...) OutputModel
        +generate_multiple(llm, data, n, ...) List[OutputModel]
        +adapt(target_language, llm) PydanticPrompt
        +process_input(input) InputModel
        +process_output(output, input) OutputModel
        +save(file_path)
        +load(file_path)$
    }

    class StringPrompt {
        +generate(llm, data) str
        +generate_multiple(llm, data, n) List[str]
    }

    class FewShotPydanticPrompt {
        +example_store: ExampleStore
    }

    class DynamicFewShotPrompt {
        +example_store: SimpleExampleStore
    }

    class ImageTextPrompt {
    }

    BasePrompt <|-- PydanticPrompt
    BasePrompt <|-- StringPrompt
    PydanticPrompt <|-- FewShotPydanticPrompt
    PydanticPrompt <|-- DynamicFewShotPrompt
    PydanticPrompt <|-- ImageTextPrompt
```

Sources: [src/ragas/prompt/base.py:1-228](), [src/ragas/prompt/pydantic_prompt.py:82-508](), [src/ragas/prompt/__init__.py:1-35]()

---

## BasePrompt

`BasePrompt` (in [src/ragas/prompt/base.py:23-105]()) is the abstract base class for all prompts. It defines:

| Attribute / Method | Description |
|---|---|
| `name` | Auto-derived from the class name via `camel_to_snake()` if not provided |
| `language` | Target language string, defaults to `"english"` |
| `original_hash` | Optional hash used to detect prompt drift after loading |
| `generate(llm, data, ...)` | Abstract — generate one output |
| `generate_multiple(llm, data, n, ...)` | Abstract — generate `n` outputs |
| `save(file_path)` | Serialize to JSON; raises `FileExistsError` if file already exists |
| `load(file_path)` | Class method — deserialize from JSON with version mismatch warning |

Two simple I/O Pydantic models are also defined here for reuse across the system:

- `StringIO` — `BaseModel` with a single `text: str` field
- `BoolIO` — `BaseModel` with a single `value: bool` field

Sources: [src/ragas/prompt/base.py:23-120]()

---

## PydanticPrompt

`PydanticPrompt[InputModel, OutputModel]` (in [src/ragas/prompt/pydantic_prompt.py:82-507]()) is the primary prompt class used throughout Ragas. It is generic over two Pydantic `BaseModel` subclasses: one for input and one for output.

### Defining a PydanticPrompt

A prompt is defined as a class with class-level attributes:

```
class MyPrompt(PydanticPrompt[MyInput, MyOutput]):
    instruction = "Classify the input text."
    input_model = MyInput
    output_model = MyOutput
    examples = [
        (MyInput(text="hello"), MyOutput(label="greeting")),
    ]
```

| Class Attribute | Type | Required | Description |
|---|---|---|---|
| `instruction` | `str` | Yes | The task instruction sent to the LLM |
| `input_model` | `Type[InputModel]` | Yes | Pydantic model class for structured input |
| `output_model` | `Type[OutputModel]` | Yes | Pydantic model class for structured output |
| `examples` | `List[Tuple[InputModel, OutputModel]]` | No | Few-shot examples included in the prompt text |
| `language` | `str` | No | Defaults to `"english"` |

### Prompt Text Assembly

The `to_string(data)` method assembles the final prompt string sent to the LLM:

```
{instruction}
{output_signature (JSON schema)}
{examples if any}
-----------------------------
Now perform the same with the following input
input: {data.model_dump_json()}
Output:
```

The output signature is generated by `_generate_output_signature()`, which dumps `output_model.model_json_schema()` as a JSON Schema block, instructing the LLM to return valid JSON.

Sources: [src/ragas/prompt/pydantic_prompt.py:89-134]()

---

## Generation Flow

**PydanticPrompt.generate_multiple() execution path**

```mermaid
flowchart TD
    A["caller: generate(llm, data)"] --> B["generate_multiple(llm, data, n=1)"]
    B --> C["process_input(data)"]
    C --> D["to_string(data) → PromptValue"]
    D --> E{"LLM type?"}

    E -->|"is_langchain_llm()" | F["llm.agenerate_prompt(prompts)"]
    E -->|"isinstance InstructorBaseRagasLLM"| G["llm.agenerate(prompt, response_model)"]
    E -->|"BaseRagasLLM"| H["llm.generate(prompt_value, n, ...)"]

    F --> I["resp: LLMResult"]
    G --> I
    H --> I

    I --> J["for i in range(actual_n)"]
    J --> K{"LangChain or Instructor?"}
    K -->|"yes"| L["output_model.model_validate_json(text)"]
    K -->|"no"| M["RagasOutputParser.parse_output_string(text)"]

    M --> N{"parse success?"}
    N -->|"yes"| O["process_output(answer, data)"]
    N -->|"no, retries_left > 0"| P["fix_output_format_prompt.generate(...)"]
    P --> M
    N -->|"no, retries_left == 0"| Q["raise RagasOutputParserException"]

    L --> O
    O --> R["output_models.append(result)"]
    R --> S["track(PromptUsageEvent)"]
    S --> T["return output_models"]
```

Sources: [src/ragas/prompt/pydantic_prompt.py:136-349]()

### LLM Dispatch

The `generate_multiple` method dispatches to different LLM call patterns depending on the LLM type. The helper `is_langchain_llm()` detects whether the LLM is a LangChain `BaseLanguageModel` (deprecated path) versus a Ragas-native interface.

| LLM Type | Detection | Call Method |
|---|---|---|
| `BaseLanguageModel` (LangChain) | `is_langchain_llm()` returns `True` | `agenerate_prompt(prompts, stop, callbacks)` |
| `InstructorBaseRagasLLM` | `isinstance` check | `agenerate(prompt, response_model)` or sync `generate(...)` |
| `BaseRagasLLM` (default) | fallback | `generate(prompt_value, n, temperature, stop, callbacks)` |

> **Note:** Direct use of LangChain LLMs is deprecated. `is_langchain_llm()` emits a `DeprecationWarning` when a LangChain LLM is detected.

Sources: [src/ragas/prompt/pydantic_prompt.py:30-72](), [src/ragas/prompt/pydantic_prompt.py:239-284]()

---

## Output Parsing and Error Recovery

### RagasOutputParser

`RagasOutputParser` extends LangChain's `PydanticOutputParser` and is used only with `BaseRagasLLM` instances. Its `parse_output_string()` method:

1. Calls `extract_json(output_string)` to strip surrounding prose and find the JSON block.
2. Calls `super().parse(jsonstr)` (the Pydantic parser).
3. On `OutputParserException`, if `retries_left > 0`, invokes `fix_output_format_prompt` to ask the LLM to correct the malformed output and retries.
4. After all retries are exhausted, raises `RagasOutputParserException`.

### FixOutputFormat

`FixOutputFormat` is a built-in `PydanticPrompt` subclass used as the retry mechanism:

```
class FixOutputFormat(PydanticPrompt[OutputStringAndPrompt, StringIO]):
    instruction = "The output string did not satisfy the constraints given in the prompt. Fix the output string and return it."
    input_model = OutputStringAndPrompt
    output_model = StringIO
```

It receives the bad output and the original prompt text, and asks the LLM to correct the JSON.

Sources: [src/ragas/prompt/pydantic_prompt.py:510-558]()

### extract_json Utility

`extract_json(text)` in [src/ragas/prompt/utils.py:69-106]() locates the first complete JSON structure (`{}` or `[]`) in a text blob by bracket matching. It also handles markdown-fenced JSON blocks (` ```json ... ``` `). If no valid JSON is found, it returns the original text.

---

## Prompt Adaptation (Translation)

`PydanticPrompt.adapt(target_language, llm, adapt_instruction=False)` translates the prompt's few-shot examples — and optionally the instruction — to another language.

**adapt() execution path**

```mermaid
flowchart LR
    A["adapt(target_language, llm)"] --> B["get_all_strings(self.examples)"]
    B --> C["translate_statements_prompt.generate(llm, ToTranslate(...))"]
    C --> D["update_strings(self.examples, old, new)"]
    D --> E["copy.deepcopy(self)"]
    E --> F["new_prompt.examples = translated"]
    F --> G["new_prompt.language = target_language"]
    G --> H{"adapt_instruction?"}
    H -->|"yes"| I["translate_statements_prompt.generate(llm, instruction)"]
    I --> J["new_prompt.instruction = translated"]
    J --> K["return new_prompt"]
    H -->|"no"| K
```

The internal `TranslateStatements` prompt (`translate_statements_prompt`) uses a specific instruction that prevents the LLM from executing embedded instructions during translation. It validates that the output has the same number of statements as the input.

Utility functions supporting this:

| Function | Location | Purpose |
|---|---|---|
| `get_all_strings(obj)` | [src/ragas/prompt/utils.py:7-25]() | Recursively extract all string values from a Pydantic model, list, dict, or primitive |
| `update_strings(obj, old, new)` | [src/ragas/prompt/utils.py:28-66]() | Deep-copy an object, replacing matched strings positionally |

Sources: [src/ragas/prompt/pydantic_prompt.py:357-394](), [src/ragas/prompt/pydantic_prompt.py:561-627](), [src/ragas/prompt/utils.py:1-66]()

---

## Prompt Persistence

`PydanticPrompt` supports saving to and loading from JSON files.

### save(file_path)

Writes a JSON file containing:

```json
{
  "ragas_version": "<current version>",
  "original_hash": <integer hash>,
  "language": "english",
  "instruction": "...",
  "examples": [
    {"input": {...}, "output": {...}}
  ]
}
```

Raises `FileExistsError` if the file already exists.

### load(file_path)

Class method that reconstructs a prompt instance. Emits a warning if the saved `ragas_version` differs from the installed version. Also warns if the loaded prompt's computed hash differs from the stored `original_hash` (indicating drift).

### Hashing

`PydanticPrompt.__hash__()` computes a SHA-256 hash over:
- `name`
- `input_model.__name__`
- `output_model.__name__`
- `instruction`
- Serialized examples (JSON)
- `language`

This hash is used for equality comparison and drift detection after save/load.

Sources: [src/ragas/prompt/pydantic_prompt.py:414-507]()

---

## PromptMixin

`PromptMixin` (in [src/ragas/prompt/mixin.py:17-131]()) is a mixin applied to any class that owns one or more `PydanticPrompt` instances — primarily `MetricWithLLM` and `BaseSynthesizer`.

**PromptMixin method map**

```mermaid
flowchart TD
    PM["PromptMixin"]

    PM --> GP["get_prompts() → Dict[str, PydanticPrompt]"]
    PM --> SP["set_prompts(**prompts)"]
    PM --> AP["adapt_prompts(language, llm) → Dict"]
    PM --> SVP["save_prompts(path)"]
    PM --> LP["load_prompts(path, language)"]

    GP --> IGP["_get_prompts(): inspect.getmembers() for PydanticPrompt instances"]
    SP --> VAL["validates isinstance(value, PydanticPrompt)"]
    AP --> ADP["calls prompt.adapt(language, llm) for each"]
    SVP --> SAVE["calls prompt.save(path/name_lang.json)"]
    LP --> LOAD["calls prompt_class.load(path/name_lang.json)"]
```

### Method Summary

| Method | Description |
|---|---|
| `_get_prompts()` | Uses `inspect.getmembers()` to find all `PydanticPrompt` attributes by instance check |
| `get_prompts()` | Returns `{prompt.name: prompt}` dict — keyed by prompt name, not attribute name |
| `set_prompts(**prompts)` | Replaces prompts by name; raises `ValueError` if name unknown or value is not `PydanticPrompt` |
| `adapt_prompts(language, llm)` | Calls `adapt()` on each prompt and returns the adapted dict |
| `save_prompts(path)` | Saves all prompts to files named `{metric_name}_{prompt_name}_{language}.json` |
| `load_prompts(path, language)` | Loads all prompts from the expected filenames; defaults to `"english"` |

The filename convention for `save_prompts` / `load_prompts` is:
- If `self.name == ""`: `{prompt_name}_{language}.json`
- Otherwise: `{self.name}_{prompt_name}_{language}.json`

Sources: [src/ragas/prompt/mixin.py:17-131]()

---

## StringPrompt

`StringPrompt` (in [src/ragas/prompt/base.py:122-227]()) is a lightweight alternative to `PydanticPrompt` for unstructured text output. It takes a raw string as `data` and returns a raw string.

- `generate(llm, data)` → `str` — calls `llm.agenerate_text()` and returns the first generation
- `generate_multiple(llm, data, n)` → `List[str]` — calls `llm.agenerate_text()` with `n` and flattens results

This class is suitable for cases where structured output and Pydantic parsing are not needed.

Sources: [src/ragas/prompt/base.py:122-227]()

---

## Available Prompt Classes (Public API)

The following are exported from `ragas.prompt`:

| Export | Source Class | Description |
|---|---|---|
| `PydanticPrompt` | `pydantic_prompt.PydanticPrompt` | Generic structured prompt |
| `StringPrompt` | `base.StringPrompt` | Unstructured text prompt |
| `BasePrompt` | `base.BasePrompt` | Abstract base |
| `StringIO` | `base.StringIO` | `{text: str}` Pydantic model |
| `BoolIO` | `base.BoolIO` | `{value: bool}` Pydantic model |
| `FewShotPydanticPrompt` | `few_shot_pydantic_prompt` | Prompt with external example store |
| `InMemoryExampleStore` | `few_shot_pydantic_prompt` | In-memory store for few-shot examples |
| `ExampleStore` | `few_shot_pydantic_prompt` | Abstract example store interface |
| `DynamicFewShotPrompt` | `dynamic_few_shot` | Prompt with dynamic example retrieval |
| `SimpleExampleStore` | `dynamic_few_shot` | Simple store for `DynamicFewShotPrompt` |
| `SimpleInMemoryExampleStore` | `dynamic_few_shot` | In-memory variant |
| `PromptMixin` | `mixin.PromptMixin` | Mixin for classes that own prompts |
| `ImageTextPrompt` | `multi_modal_prompt` | Prompt supporting image+text input |
| `InputModel` | `pydantic_prompt` | TypeVar for generic input |
| `OutputModel` | `pydantic_prompt` | TypeVar for generic output |

Sources: [src/ragas/prompt/__init__.py:1-35]()

---

## Exceptions

| Exception | Raised When |
|---|---|
| `RagasOutputParserException` | `parse_output_string()` exhausts all retries without successfully parsing the LLM output |

Sources: [src/ragas/exceptions.py:24-31]()

---

## How Metrics Use the Prompt System

The relationship between metrics, `PromptMixin`, and `PydanticPrompt` is central to how scoring works in Ragas.

**Metric ↔ Prompt interaction**

```mermaid
flowchart LR
    ML["MetricWithLLM\n(inherits PromptMixin)"] -- "owns" --> P1["my_prompt: PydanticPrompt[A, B]"]
    ML -- "owns" --> P2["other_prompt: PydanticPrompt[C, D]"]

    ML -- "get_prompts()" --> DICT["Dict[str, PydanticPrompt]"]
    ML -- "set_prompts(name=...)" --> P1
    ML -- "adapt_prompts(lang, llm)" --> ADAPT["calls prompt.adapt() on each"]

    P1 -- "generate(llm, data)" --> LLM["BaseRagasLLM / InstructorBaseRagasLLM"]
    LLM -- "LLMResult" --> PARSER["RagasOutputParser"]
    PARSER -- "OutputModel" --> SCORE["metric score"]
```

For the detailed metric base class documentation, see [Metric Base Classes](#4.1). For how `adapt_prompts` is used at evaluation time, see [Prompt Adaptation and Translation](#5.4).

Sources: [src/ragas/prompt/mixin.py:17-131](), [src/ragas/prompt/pydantic_prompt.py:136-349]()

---

