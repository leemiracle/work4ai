<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 7 DSL Components · fetched 2026-11-19 -->

# DSL Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instructor/dsl/__init__.py](instructor/dsl/__init__.py)
- [instructor/dsl/citation.py](instructor/dsl/citation.py)
- [instructor/dsl/maybe.py](instructor/dsl/maybe.py)
- [instructor/dsl/parallel.py](instructor/dsl/parallel.py)
- [instructor/dsl/validators.py](instructor/dsl/validators.py)

</details>



The Instructor library provides a set of Domain-Specific Language (DSL) components that enable advanced interaction patterns with Large Language Models (LLMs). These components extend the core structured output extraction capabilities with specialized functionality for handling different response formats, validation requirements, and usage patterns.

For information about the core concepts that make Instructor work, see [Core Concepts](#2).

## Overview of DSL Components

```mermaid
flowchart TB
    subgraph "DSL Components"
        A["Partial[Model]"] --> |"Streaming responses"| Z["LLM Response Processing"]
        B["IterableModel"] --> |"Multiple objects"| Z
        C["Maybe(Model)"] --> |"Optional results"| Z
        D["Validators"] --> |"Data validation"| Z
        E["CitationMixin"] --> |"Source validation"| Z
        F["ParallelModel"] --> |"Concurrent extraction"| Z
        G["Simple Types"] --> |"Primitive values"| Z
    end
    Z --> Y["Structured Data"]
```

Sources: [instructor/dsl/__init__.py:1-17]()

## Partial Responses

The `Partial` component enables processing of streaming responses from LLMs, allowing you to receive and validate partial model data as it's being generated. This is particularly useful for long-form content where you want to show incremental progress to users.

```mermaid
sequenceDiagram
    participant "User Code" as UC
    participant "Instructor" as I
    participant "Partial[Model]" as P
    participant "LLM API" as L
    UC->>I: create_partial(response_model=Partial[Model])
    I->>L: Stream request
    L-->>I: Token stream
    loop For each chunk
        I->>P: process_chunk
        P->>P: Validate partial data
        P-->>UC: Updated partial model
    end
```

Sources: [instructor/dsl/partial.py:403-496](), [instructor/dsl/partial.py:130-180]()

### Key Capabilities

1. **Streaming Processing**: Handles chunks of JSON data as they arrive from the LLM.
2. **Optional Fields**: All fields become optional during streaming to allow for partial validation.
3. **Provider Compatibility**: Supports all major LLM providers with provider-specific stream handling.
4. **Async Support**: Works with both synchronous and asynchronous code.

### Usage Example

The `Partial` component is typically used by wrapping a Pydantic model:

```python
from pydantic import BaseModel
from instructor import Partial

class UserProfile(BaseModel):
    name: str
    bio: str
    interests: list[str]

# Used with streaming responses
stream = client.chat.completions.create_partial(
    model="gpt-4",
    response_model=Partial[UserProfile],
    messages=[...],
    stream=True
)

for partial_profile in stream:
    # Update UI with partial_profile as it's generated
    display_progress(partial_profile)
```

Sources: [tests/dsl/test_partial.py:146-163]()

### PartialLiteralMixin

For even more precise control over streaming updates, you can use `PartialLiteralMixin`:

```python
class Summary(BaseModel, PartialLiteralMixin):
    summary: str

# With PartialLiteralMixin, you only get updates when an entire field is complete
```

This mixin adjusts the partial update behavior to reduce the number of updates, making it more suitable for certain use cases like summarization.

Sources: [tests/dsl/test_partial.py:141-143](), [tests/llm/test_openai/test_stream.py:88-143]()

## Iterables and Lists

The `IterableModel` component provides a way to extract multiple objects of the same type from LLM responses, allowing you to process lists of structured data.

```mermaid
flowchart LR
    A["Input Text"] --> B["Instructor + IterableModel"]
    B --> C1["Item 1"]
    B --> C2["Item 2"]
    B --> C3["Item 3"]
    B --> C4["..."]
    subgraph "IterableModel Internals"
        D["extract_json()"] --> E["tasks_from_chunks()"]
        E --> F["model_validate()"]
    end
```

Sources: [instructor/dsl/iterable.py:11-254]()

### Key Capabilities

1. **List Processing**: Extracts a list of objects that follow the same schema.
2. **Streaming Support**: Can process objects one by one as they're generated.
3. **Provider Agnostic**: Works with all supported LLM providers.
4. **Dynamic Model Generation**: Creates a wrapper model that handles the collection logic.

### Usage Example

```python
from pydantic import BaseModel
from instructor import IterableModel

class Person(BaseModel):
    name: str
    age: int

# Create a model for handling multiple Person objects
PeopleList = IterableModel(Person)

# Extract multiple people from text
people = client.chat.completions.create(
    model="gpt-4",
    response_model=PeopleList,
    messages=[{"role": "user", "content": "Extract all people: John is 25, Mary is 30"}]
)

for person in people.tasks:
    print(f"{person.name} is {person.age} years old")
```

Sources: [instructor/dsl/iterable.py:256-343](), [tests/llm/test_openai/test_multitask.py:10-82]()

## Parallel Execution

The `ParallelModel` component enables parallel function calling, allowing the LLM to determine which model(s) to use for a given task and potentially return multiple different model types.

```mermaid
graph TD
    subgraph "ParallelModel Flow"
        A["Input"] --> B["ParallelModel(Iterable[Type1, Type2, ...])"]
        B --> C["LLM decides which models to use"]
        C --> D1["Type1 Response"]
        C --> D2["Type2 Response"]
        C --> D3["..."]
    end
```

Sources: [instructor/dsl/parallel.py:21-123]()

### Key Capabilities

1. **Multi-Model Support**: Can process responses with multiple model types.
2. **LLM Choice**: The LLM decides which model(s) to use based on the context.
3. **Dynamic Dispatching**: Routes outputs to the appropriate model validators.
4. **Provider-Specific Versions**: Has specialized implementations for different providers.

### Usage Example

```python
from typing import Iterable
from instructor import ParallelModel

# Define multiple response types
class Article(BaseModel):
    title: str
    content: str

class Code(BaseModel):
    language: str
    snippet: str

# Use with parallel processing
result = client.chat.completions.create(
    model="gpt-4",
    response_model=ParallelModel(Iterable[Article, Code]),
    messages=[{"role": "user", "content": "Write about Python with an example"}]
)

# Get multiple response types
for item in result:
    if isinstance(item, Article):
        display_article(item)
    elif isinstance(item, Code):
        run_code(item)
```

Sources: [instructor/dsl/parallel.py:93-118]()

## Maybe Pattern

The `Maybe` component provides a way to handle optional data and errors elegantly. It wraps a model with additional fields to track error states and messages.

```mermaid
graph TD
    subgraph "Maybe[Model] Structure"
        A["`Maybe[Model]`"] --> B["`result: Optional[Model]`"]
        A --> C["`error: bool`"]
        A --> D["`message: Optional[str]`"]
    end
    
    E["Input"] --> |"Success"| F["`Maybe(result=Model, error=False)`"]
    E --> |"Failure"| G["`Maybe(result=None, error=True, message='Error details')`"]
```

Sources: [instructor/dsl/maybe.py:7-74]()

### Key Capabilities

1. **Error Handling**: Provides a structured way to handle cases where data might be missing.
2. **Boolean Evaluation**: Implements `__bool__` to allow easy conditional checking.
3. **Error Messages**: Includes descriptive error messages when extraction fails.
4. **Type Safety**: Maintains type checking with `Optional[Model]`.

### Usage Example

```python
from instructor import Maybe

class UserData(BaseModel):
    name: str
    email: str

# Use Maybe when extraction might fail
MaybeUser = Maybe(UserData)

result = client.chat.completions.create(
    model="gpt-4",
    response_model=MaybeUser,
    messages=[{"role": "user", "content": "Extract user data if present"}]
)

if result:  # Uses __bool__ method checking if result is not None
    process_user(result.result)
else:
    handle_error(result.message)
```

Sources: [instructor/dsl/maybe.py:20-55]()

## Validators

The Instructor library provides validator components for ensuring data quality and compliance with requirements.

```mermaid
flowchart LR
    A["Input Field"] --> B["llm_validator"]
    A --> C["openai_moderation"]
    
    B --> D{Is Valid?}
    C --> E{Is Valid?}
    
    D -->|Yes| F["Return Value"]
    D -->|No| G["ValidationError"]
    
    E -->|Yes| H["Return Value"]
    E -->|No| I["ValidationError"]
```

Sources: [instructor/dsl/validators.py:10-138]()

### Key Capabilities

1. **LLM-Powered Validation**: Uses LLMs to validate field values against requirements.
2. **Moderation**: Integrates with OpenAI's moderation API to check for harmful content.
3. **Pydantic Integration**: Works with Pydantic's validation system.
4. **Error Messages**: Provides detailed error messages for failed validations.

### Usage Example

```python
from instructor import llm_validator, openai_moderation
from pydantic import BaseModel, Annotated

class SafeUserContent(BaseModel):
    name: Annotated[str, llm_validator("Must be a valid full name")]
    message: Annotated[str, openai_moderation(client)]

# Will raise ValidationError if name isn't valid or message is flagged
```

Sources: [instructor/dsl/validators.py:30-97](), [instructor/dsl/validators.py:100-138]()

## Citations

The `CitationMixin` enables source validation by finding spans in the source text that support the extracted information.

```mermaid
graph TD
    subgraph "CitationMixin Flow"
        A["Response with Citations"] --> B["Validation against Source"]
        B --> C["Extract Matching Spans"]
        C --> D["Validate Citations Exist in Source"]
    end
```

Sources: [instructor/dsl/citation.py:5-97]()

### Key Capabilities

1. **Source Validation**: Validates that outputs are grounded in source text.
2. **Span Extraction**: Finds spans of text that support the extracted information.
3. **Fuzzy Matching**: Handles minor text differences with fuzzy matching.
4. **Validation Context**: Uses the provided context to check citations.

### Usage Example

```python
from instructor import CitationMixin
from pydantic import BaseModel

class ExtractedInfo(BaseModel, CitationMixin):
    name: str
    age: int
    # Will include extracted citations
    # substring_quotes: list[str]

# Use with validation_context containing the source text
result = client.chat.completions.create(
    model="gpt-4",
    response_model=ExtractedInfo,
    messages=[{"role": "user", "content": "Extract info from: John is 30 years old"}],
    validation_context={"context": "John is 30 years old"}
)

# Access extracted quotes that support the data
for quote in result.substring_quotes:
    print(f"Citation: {quote}")
```

Sources: [instructor/dsl/citation.py:5-74]()

## Simple Types

Instructor supports extraction of simple types directly, without needing to define a full Pydantic model.

```mermaid
graph TD
    subgraph "Simple Type Extraction"
        A["LLM Response"] --> B{"Type Check"}
        B -->|"str/int/float"| C["Primitive Value"]
        B -->|"Enum"| D["Enum Value"]
        B -->|"Literal"| E["Literal Value"]
        B -->|"bool"| F["Boolean Value"]
    end
```

Sources: [instructor/dsl/__init__.py:6](), [tests/llm/test_vertexai/test_simple_types.py:10-62]()

### Supported Simple Types

1. **Primitive Types**: `str`, `int`, `float`
2. **Enums**: Python `enum.Enum` classes
3. **Literals**: `Literal` type hints
4. **Booleans**: `bool` values

### Usage Example

```python
from typing import Literal
import enum

class Options(enum.Enum):
    YES = "yes"
    NO = "no"
    MAYBE = "maybe"

# Extract a simple string
result = client.chat.completions.create(
    model="gpt-4",
    response_model=str,
    messages=[{"role": "user", "content": "Say hello"}]
)
# result: "Hello!"

# Extract an enum value
result = client.chat.completions.create(
    model="gpt-4",
    response_model=Options,
    messages=[{"role": "user", "content": "Answer yes, no, or maybe"}]
)
# result: Options.YES
```

Sources: [tests/llm/test_vertexai/test_simple_types.py:11-62]()

## Integration with Batch Processing

The DSL components integrate with Instructor's batch processing capabilities for efficient processing of multiple requests.

```mermaid
flowchart LR
    A["Batch of Requests"] --> B["BatchJob"]
    B --> C["Processed with DSL Components"]
    C --> D["Structured Results"]
```

Sources: [instructor/batch.py:1-165](), [instructor/cli/batch.py:1-203](), [docs/cli/batch.md:1-193]()

### Key Features

1. **File-Based Processing**: Process requests from JSONL files.
2. **Provider Support**: Works with both OpenAI and Anthropic.
3. **CLI Integration**: Command-line interface for batch job management.
4. **Result Parsing**: Methods for parsing batch results into model instances.

### Usage Example

```python
from instructor.batch import BatchJob
from pydantic import BaseModel

class Analysis(BaseModel):
    summary: str
    sentiment: str

# Create batch requests
messages_batch = [
    [{"role": "user", "content": "Analyze: I love this product"}],
    [{"role": "user", "content": "Analyze: This product is terrible"}]
]

# Generate batch job file
BatchJob.create_from_messages(
    messages_batch,
    model="gpt-4",
    response_model=Analysis,
    file_path="analysis_batch.jsonl"
)

# Later, parse results
results, errors = BatchJob.parse_from_file("results.jsonl", Analysis)
```

Sources: [instructor/batch.py:114-164](), [instructor/cli/batch.py:87-131]()

## Summary of DSL Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `Partial` | Process streaming responses | Incremental validation, optional fields |
| `IterableModel` | Extract multiple objects | List processing, dynamic model creation |
| `ParallelModel` | Multiple model extraction | Dynamic routing, concurrent extraction |
| `Maybe` | Handle optional data | Error tracking, boolean evaluation |
| `Validators` | Ensure data quality | LLM validation, moderation integration |
| `CitationMixin` | Validate source citations | Span extraction, fuzzy matching |
| `Simple Types` | Extract primitive values | Direct type extraction |

Together, these DSL components provide a comprehensive toolkit for advanced structured data extraction from LLMs, enabling sophisticated applications and workflows beyond basic model extraction.

---

