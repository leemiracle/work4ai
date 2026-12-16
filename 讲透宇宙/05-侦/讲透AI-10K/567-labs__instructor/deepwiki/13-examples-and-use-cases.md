<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 13 Examples and Use Cases · fetched 2026-11-19 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/blog/posts/caching.md](docs/blog/posts/caching.md)
- [docs/blog/posts/citations.md](docs/blog/posts/citations.md)
- [docs/blog/posts/distilation-part1.md](docs/blog/posts/distilation-part1.md)
- [docs/blog/posts/generator.md](docs/blog/posts/generator.md)
- [docs/blog/posts/introduction.md](docs/blog/posts/introduction.md)
- [docs/blog/posts/learn-async.md](docs/blog/posts/learn-async.md)
- [docs/blog/posts/rag-and-beyond.md](docs/blog/posts/rag-and-beyond.md)
- [docs/blog/posts/validation-part1.md](docs/blog/posts/validation-part1.md)
- [docs/examples/action_items.md](docs/examples/action_items.md)
- [docs/examples/entity_resolution.md](docs/examples/entity_resolution.md)
- [docs/examples/exact_citations.md](docs/examples/exact_citations.md)
- [docs/examples/knowledge_graph.md](docs/examples/knowledge_graph.md)
- [docs/examples/planning-tasks.md](docs/examples/planning-tasks.md)
- [docs/examples/recursive.md](docs/examples/recursive.md)
- [docs/examples/search.md](docs/examples/search.md)
- [examples/citations/run.py](examples/citations/run.py)

</details>



This document provides a comprehensive catalog of practical examples demonstrating how to use Instructor for common LLM application patterns. Each example includes code references, implementation patterns, and architectural considerations.

For detailed tutorials on specific topics, see:
- [Getting Started](#8.1) - Fundamental patterns and basic extraction
- [Query Planning and Task Decomposition](#8.2) - Breaking down complex queries
- [Knowledge Graphs and Entity Resolution](#8.3) - Building structured knowledge representations
- [Citation and Fact Validation](#8.4) - Ensuring output accuracy with citations
- [RAG and Search Enhancement](#8.5) - Query understanding and retrieval optimization

For implementation details on specific features, see:
- [Validation Concepts](#3.3) - Validation and retry mechanisms
- [DSL Components](#5) - Partial, Iterable, and other streaming patterns
- [Multimodal Support](#6.1) - Working with images, audio, and PDFs
- [Function Distillation](#6.2) - Creating fine-tuning datasets

## Core Example Patterns

The Instructor library enables several fundamental patterns for working with LLMs. The following diagram shows the relationship between common use cases and the core code entities that implement them:

```mermaid
graph TB
    subgraph "Use Case Categories"
        BasicExtraction["Basic Data Extraction"]
        Validation["Validation & Verification"]
        Streaming["Streaming & Async"]
        ComplexStructures["Complex Structures"]
        RAG["Query Understanding & RAG"]
        Distillation["Dataset Generation"]
    end
    
    subgraph "Core Code Entities"
        Client["instructor.from_openai()"]
        ResponseModel["response_model parameter"]
        BaseModel["pydantic.BaseModel"]
        FieldValidator["@field_validator"]
        ModelValidator["@model_validator"]
        LLMValidator["llm_validator()"]
        Iterable["Iterable[T]"]
        Partial["Partial[T]"]
        AsyncClient["AsyncInstructor"]
        Instructions["Instructions class"]
        Distil["@instructions.distil"]
    end
    
    BasicExtraction --> Client
    BasicExtraction --> ResponseModel
    BasicExtraction --> BaseModel
    
    Validation --> FieldValidator
    Validation --> ModelValidator
    Validation --> LLMValidator
    Validation --> BaseModel
    
    Streaming --> Iterable
    Streaming --> Partial
    Streaming --> AsyncClient
    
    ComplexStructures --> BaseModel
    ComplexStructures --> Iterable
    
    RAG --> BaseModel
    RAG --> Iterable
    RAG --> AsyncClient
    
    Distillation --> Instructions
    Distillation --> Distil
```

**Sources:** [docs/blog/posts/introduction.md](), [docs/blog/posts/validation-part1.md](), [docs/blog/posts/rag-and-beyond.md](), [docs/blog/posts/distilation-part1.md]()

## 1. Basic Structured Extraction

The simplest and most common use case is extracting structured data from unstructured text into Pydantic models.

### User Information Extraction

The canonical example extracts user details from natural language:

```python
# Define the output structure
class UserDetail(BaseModel):
    name: str
    age: int

# Extract structured data
user = client.chat.completions.create(
    model="gpt-3.5-turbo",
    response_model=UserDetail,
    messages=[{"role": "user", "content": "Extract Jason is 25 years old"}]
)
```

**Key Components:**
- `client = instructor.from_openai(OpenAI())` - Patches the OpenAI client to support `response_model`
- `response_model=UserDetail` - Specifies the desired output structure
- `BaseModel` subclass - Defines fields with type annotations

**Sources:** [docs/blog/posts/introduction.md:41-65](), [docs/blog/posts/validation-part1.md:41-67]()

### Entity Extraction from Documents

For extracting multiple entities with properties, the pattern uses nested Pydantic models:

| Pattern | Implementation | Use Case |
|---------|---------------|----------|
| Single Entity | `response_model=Entity` | Extract one structured object |
| Multiple Entities | `response_model=Iterable[Entity]` | Extract a list of objects |
| Nested Properties | Nested `BaseModel` classes | Complex hierarchical data |
| Dependencies | `dependencies: List[int]` field | Track relationships between entities |

**Sources:** [docs/examples/entity_resolution.md:17-53]()

## 2. Validation Patterns

Instructor provides three tiers of validation that can be combined for robust output verification:

```mermaid
graph LR
    Input["LLM Raw Output"]
    
    subgraph "Validation Layers"
        Layer1["Field Validators<br/>@field_validator"]
        Layer2["Model Validators<br/>@model_validator"]
        Layer3["LLM Validators<br/>llm_validator()"]
    end
    
    subgraph "Validation Context"
        Context["ValidationInfo.context"]
        RuntimeData["Runtime Data"]
        SourceText["Source Documents"]
    end
    
    Output["Validated Model"]
    Retry["Retry with Error"]
    
    Input --> Layer1
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Output
    
    Context --> Layer1
    Context --> Layer2
    RuntimeData --> Context
    SourceText --> Context
    
    Layer1 -.->|"Validation Error"| Retry
    Layer2 -.->|"Validation Error"| Retry
    Layer3 -.->|"Validation Error"| Retry
    Retry -.-> Input
```

**Sources:** [docs/blog/posts/validation-part1.md:82-174]()

### Field-Level Validation

Traditional Pydantic validators check individual field values:

```python
class UserMessage(BaseModel):
    message: str
    
    @field_validator('message')
    def message_cannot_have_blacklisted_words(cls, v: str) -> str:
        for word in v.split():
            if word.lower() in {'rob', 'steal'}:
                raise ValueError(f"`{word}` was found in the message")
        return v
```

**Sources:** [docs/blog/posts/validation-part1.md:90-119]()

### Cross-Field Validation

Model validators check relationships between multiple fields:

```python
class AIResponse(BaseModel):
    chain_of_thought: str
    answer: str
    
    @model_validator(mode='before')
    @classmethod
    def chain_of_thought_makes_sense(cls, data: Any) -> Any:
        # Validate that answer follows from chain_of_thought
        return validate_chain_of_thought(data)
```

**Sources:** [docs/blog/posts/validation-part1.md:292-342]()

### Context-Based Validation

The `ValidationInfo.context` parameter enables validation against runtime data:

```python
class AnswerWithCitation(BaseModel):
    answer: str
    citation: str
    
    @field_validator('citation')
    @classmethod
    def citation_exists(cls, v: str, info: ValidationInfo):
        context = info.context
        if context:
            text_chunk = context.get('text_chunk')
            if v not in text_chunk:
                raise ValueError(f"Citation `{v}` not found in text chunks")
        return v

# Usage with context
answer = client.chat.completions.create(
    response_model=AnswerWithCitation,
    context={"text_chunk": source_document},
    messages=[...]
)
```

**Sources:** [docs/blog/posts/validation-part1.md:362-409]()

### LLM-Powered Validation

For complex semantic validation, use another LLM call:

```python
from instructor import llm_validator

class UserMessage(BaseModel):
    message: Annotated[
        str,
        AfterValidator(llm_validator("don't say objectionable things"))
    ]
```

**Sources:** [docs/blog/posts/validation-part1.md:182-222]()

## 3. Streaming and Async Patterns

Instructor supports streaming for both partial results and iterables, crucial for responsive applications.

### Streaming Architecture

```mermaid
graph TB
    subgraph "Streaming Methods"
        CreatePartial["create_partial()"]
        CreateIterable["create_iterable()"]
        AsyncGather["asyncio.gather()"]
        AsyncCompleted["asyncio.as_completed()"]
    end
    
    subgraph "Response Types"
        PartialModel["Partial[BaseModel]<br/>Progressive field population"]
        IterableModel["Iterable[BaseModel]<br/>Stream complete objects"]
        AsyncList["List[BaseModel]<br/>Concurrent batch processing"]
    end
    
    subgraph "Use Cases"
        RealTimeUI["Real-time UI updates"]
        MultipleObjects["Extract multiple items"]
        BatchProcessing["Process large datasets"]
    end
    
    CreatePartial --> PartialModel
    CreateIterable --> IterableModel
    AsyncGather --> AsyncList
    AsyncCompleted --> AsyncList
    
    PartialModel --> RealTimeUI
    IterableModel --> MultipleObjects
    AsyncList --> BatchProcessing
```

**Sources:** [docs/blog/posts/generator.md](), [docs/blog/posts/learn-async.md]()

### Partial Streaming for Progressive Updates

The `Partial` type enables streaming field-by-field updates:

```python
class ProductRecommendation(BaseModel):
    product_id: str
    product_name: str
    reasoning: str

# Stream partial results as fields populate
for partial in client.chat.completions.create(
    model="gpt-3.5-turbo",
    response_model=Partial[ProductRecommendation],
    stream=True,
    messages=[...]
):
    # partial.product_id may be None initially
    # partial.product_name fills in next
    # partial.reasoning completes last
    print(partial)
```

**Sources:** [docs/blog/posts/generator.md:241-258]()

### Iterable Streaming for Multiple Objects

The `Iterable` type streams complete objects one at a time:

```python
class Search(BaseModel):
    query: str
    type: Literal["web", "image", "video"]

# Stream multiple search queries
for search in client.chat.completions.create(
    model="gpt-4",
    response_model=Iterable[Search],
    stream=True,
    messages=[...]
):
    # Each search is complete when yielded
    print(f"Execute: {search.query} ({search.type})")
```

**Sources:** [docs/examples/search.md:18-57]()

### Async Concurrent Processing

For batch processing, async methods dramatically improve throughput:

| Method | Execution Pattern | Result Order | Use Case |
|--------|------------------|--------------|----------|
| Sequential | `await extract(item)` in loop | Input order | Simple workflows |
| `asyncio.gather()` | All concurrent | Input order preserved | Need ordered results |
| `asyncio.as_completed()` | All concurrent | Completion order | Stream results as available |
| Rate-limited gather | Semaphore-controlled | Input order | API rate limits |

**Performance Comparison** (7 items, ~100ms each):
- Sequential: ~700ms
- `asyncio.gather()`: ~100ms (7x faster)
- `asyncio.as_completed()`: ~100ms (7x faster, streaming)

**Sources:** [docs/blog/posts/learn-async.md:154-203]()

## 4. Complex Data Structures

### Query Planning with Dependencies

Query planning breaks complex questions into sub-queries with dependency graphs:

```mermaid
graph TD
    Question["Complex Question:<br/>'What is the population difference<br/>between Canada and Jason's home country?'"]
    
    subgraph "Query Plan - Flat List with Dependencies"
        Q1["Query id=1<br/>question: 'Identify Jason's home country'<br/>dependencies: []"]
        Q2["Query id=2<br/>question: 'Find population of Canada'<br/>dependencies: []"]
        Q3["Query id=3<br/>question: 'Find population of Jason's country'<br/>dependencies: [1]"]
        Q4["Query id=4<br/>question: 'Calculate population difference'<br/>dependencies: [2, 3]"]
    end
    
    Question --> Q1
    Question --> Q2
    Q1 --> Q3
    Q2 --> Q4
    Q3 --> Q4
```

**Key Pattern:** Use flat lists with `dependencies: List[int]` rather than recursive schemas - this is easier for LLMs to generate correctly.

**Implementation:**
```python
class Query(BaseModel):
    id: int
    question: str
    dependencies: List[int] = Field(default_factory=list)
    node_type: Literal["SINGLE", "MERGE_MULTIPLE_RESPONSES"]

class QueryPlan(BaseModel):
    query_graph: List[Query]
```

**Sources:** [docs/examples/planning-tasks.md:24-60]()

### Knowledge Graph Construction

Knowledge graphs use nodes and edges to represent entities and relationships:

```python
class Node(BaseModel, frozen=True):
    id: int
    label: str
    color: str

class Edge(BaseModel, frozen=True):
    source: int
    target: int
    label: str

class KnowledgeGraph(BaseModel):
    nodes: List[Node] = Field(default_factory=list)
    edges: List[Edge] = Field(default_factory=list)
    
    def update(self, other: "KnowledgeGraph") -> "KnowledgeGraph":
        """Merge two graphs, deduplicating nodes and edges."""
        return KnowledgeGraph(
            nodes=list(set(self.nodes + other.nodes)),
            edges=list(set(self.edges + other.edges))
        )
```

**Iterative Update Pattern:** For documents that don't fit in a single prompt, build the graph incrementally:

1. Initialize empty graph: `cur_state = KnowledgeGraph()`
2. For each text chunk, extract new nodes/edges
3. Merge with current state: `cur_state = cur_state.update(new_updates)`
4. Pass current state as context for next chunk

**Sources:** [docs/examples/knowledge_graph.md:18-39](), [docs/examples/knowledge_graph.md:182-314]()

### Recursive Schemas

While flat schemas are preferred, recursive models work for hierarchical data:

```python
class RecursiveNode(BaseModel):
    name: str
    value: Optional[str]
    children: List["RecursiveNode"] = Field(default_factory=list)

# Required for recursive models
RecursiveNode.model_rebuild()
```

**Best Practices:**
- Add max depth validation to prevent infinite recursion
- Use clear naming conventions
- Consider breaking large structures into chunks
- Prefer flat lists with dependencies when possible

**Sources:** [docs/examples/recursive.md:20-41]()

## 5. Citation and Fact Validation

Citation validation ensures LLM outputs are grounded in source documents.

### Three-Tier Citation Validation

```mermaid
graph TB
    subgraph "Validation Approaches"
        Substring["Substring Check<br/>Python 'in' operator"]
        LLMCheck["LLM Verification<br/>client.chat.completions.create()"]
        Alignment["Answer-Citation Alignment<br/>LLM cross-validation"]
    end
    
    subgraph "Implementation"
        FieldVal["@field_validator('substring_quote')"]
        ModelVal1["@model_validator (citation exists)"]
        ModelVal2["@model_validator (alignment)"]
    end
    
    subgraph "Context Flow"
        Context["ValidationInfo.context<br/>text_chunks: Dict[int, str]"]
    end
    
    Substring --> FieldVal
    LLMCheck --> ModelVal1
    Alignment --> ModelVal2
    
    Context --> FieldVal
    Context --> ModelVal1
    Context --> ModelVal2
```

**Sources:** [docs/blog/posts/citations.md](), [examples/citations/run.py]()

### Simple Substring Validation

```python
class Statements(BaseModel):
    body: str
    substring_quote: str
    
    @field_validator("substring_quote")
    @classmethod
    def substring_quote_exists(cls, v: str, info: ValidationInfo):
        text_chunks = info.context.get("text_chunks", {})
        for chunk in text_chunks.values():
            if v in chunk:
                return v
        raise ValueError(f"Could not find substring_quote `{v}` in contexts")
```

**Sources:** [examples/citations/run.py:21-37]()

### LLM-Based Citation Verification

```python
class Validation(BaseModel):
    is_valid: bool
    error_messages: Optional[str]

class Statements(BaseModel):
    body: str
    substring_quote: str
    
    @model_validator(mode="after")
    def substring_quote_exists(self, info: ValidationInfo):
        context = info.context.get("text_chunks")
        
        resp: Validation = client.chat.completions.create(
            response_model=Validation,
            messages=[{
                "role": "user",
                "content": f"Does the following citation exist in context?\n\n"
                          f"Citation: {self.substring_quote}\n\nContext: {context}"
            }],
            model="gpt-3.5-turbo"
        )
        
        if not resp.is_valid:
            raise ValueError(resp.error_messages)
        return self
```

**Sources:** [examples/citations/run.py:75-109]()

### Answer-Citation Alignment

Verify that answers actually match their citations:

```python
class AnswerWithCitation(BaseModel):
    question: str
    answer: List[Statements]
    
    @model_validator(mode="after")
    def validate_answer(self, info: ValidationInfo):
        context = info.context.get("text_chunks")
        
        resp: Validation = client.chat.completions.create(
            response_model=Validation,
            messages=[{
                "role": "user",
                "content": f"Does the answer match the question and context?\n\n"
                          f"Question: {self.question}\n"
                          f"Answer: {self.answer}\n"
                          f"Context: {context}"
            }],
            model="gpt-3.5-turbo"
        )
        
        if not resp.is_valid:
            raise ValueError(resp.error_messages)
        return self
```

**Sources:** [examples/citations/run.py:168-192]()

## 6. RAG and Query Understanding

RAG applications benefit from query understanding that routes to appropriate backends.

### Multi-Backend Query Routing

```mermaid
graph TB
    UserQuery["User Query:<br/>'What do I have today?'"]
    
    subgraph "Query Understanding"
        QU["client.chat.completions.create()<br/>response_model=Retrieval"]
    end
    
    subgraph "Parsed Structure"
        Q1["SearchClient<br/>source: GMAIL<br/>email: jason@example.com<br/>start_date: 2023-09-17"]
        Q2["SearchClient<br/>source: CALENDAR<br/>keywords: ['meeting', 'call']<br/>start_date: 2023-09-17"]
    end
    
    subgraph "Backend Execution"
        Gmail["Gmail API<br/>execute()"]
        Calendar["Calendar API<br/>execute()"]
    end
    
    Results["asyncio.gather()<br/>Combined Results"]
    
    UserQuery --> QU
    QU --> Q1
    QU --> Q2
    Q1 --> Gmail
    Q2 --> Calendar
    Gmail --> Results
    Calendar --> Results
```

**Sources:** [docs/blog/posts/rag-and-beyond.md:148-226]()

### Query Understanding Implementation

```python
class ClientSource(enum.Enum):
    GMAIL = "gmail"
    CALENDAR = "calendar"

class SearchClient(BaseModel):
    query: str
    keywords: List[str]
    email: str
    source: ClientSource
    start_date: datetime.date
    end_date: datetime.date
    
    async def execute(self) -> str:
        if self.source == ClientSource.GMAIL:
            # Call Gmail API
            ...
        elif self.source == ClientSource.CALENDAR:
            # Call Calendar API
            ...

class Retrieval(BaseModel):
    queries: List[SearchClient]
    
    async def execute(self) -> List[str]:
        return await asyncio.gather(*[q.execute() for q in self.queries])
```

**Sources:** [docs/blog/posts/rag-and-beyond.md:152-178]()

### Search Query Segmentation

For complex search requests, segment into multiple parallel queries:

```python
class Search(BaseModel):
    query: str
    type: Literal["web", "image", "video"]

# Extract multiple search queries
searches = client.chat.completions.create(
    model="gpt-4",
    response_model=Iterable[Search],
    messages=[{
        "role": "user",
        "content": "Search for a picture of a cat and a video of a dog"
    }]
)

# Results:
# Search(query="picture of a cat", type="image")
# Search(query="video of a dog", type="video")
```

**Sources:** [docs/examples/search.md:18-57]()

## 7. Fine-Tuning Dataset Generation

The `Instructions` class with `@distil` decorator automatically generates fine-tuning datasets:

```mermaid
graph LR
    Function["Python Function<br/>@instructions.distil"]
    Execution["Function Execution<br/>fn(a, b)"]
    
    subgraph "Automatic Logging"
        Logger["logging.FileHandler<br/>math_finetunes.jsonl"]
        Format["finetune_format='messages'"]
    end
    
    subgraph "Generated Data"
        Messages["messages: [<br/>  {role: 'system', content: '...'},<br/>  {role: 'user', content: 'Return fn(133, 539)'},<br/>  {role: 'assistant', function_call: {...}}<br/>]"]
        Functions["functions: [<br/>  {name: 'Multiply', description: '...'}<br/>]"]
    end
    
    CLI["instructor jobs create-from-file<br/>math_finetunes.jsonl"]
    
    Function --> Execution
    Execution --> Logger
    Logger --> Messages
    Logger --> Functions
    Messages --> CLI
    Functions --> CLI
```

**Sources:** [docs/blog/posts/distilation-part1.md]()

### Basic Distillation Pattern

```python
from instructor import Instructions

instructions = Instructions(
    name="three_digit_multiply",
    finetune_format="messages",
    log_handlers=[logging.FileHandler("math_finetunes.jsonl")]
)

class Multiply(BaseModel):
    a: int
    b: int
    result: int

@instructions.distil
def fn(a: int, b: int) -> Multiply:
    resp = a * b
    return Multiply(a=a, b=b, result=resp)

# Generate dataset
for _ in range(10):
    a = random.randint(100, 999)
    b = random.randint(100, 999)
    fn(a, b)  # Automatically logged to JSONL
```

**Sources:** [docs/blog/posts/distilation-part1.md:37-86]()

### Output Format

Each function call generates a training example:

```json
{
  "messages": [
    {"role": "system", "content": "Predict the results of this function: ..."},
    {"role": "user", "content": "Return fn(133, b=539)"},
    {
      "role": "assistant",
      "function_call": {
        "name": "Multiply",
        "arguments": "{\"a\":133,\"b\":539,\"result\":89509}"
      }
    }
  ],
  "functions": [
    {"name": "Multiply", "description": "Correctly extracted `Multiply`..."}
  ]
}
```

**Creating the fine-tuning job:**
```bash
instructor jobs create-from-file math_finetunes.jsonl
```

**Sources:** [docs/blog/posts/distilation-part1.md:104-134]()

## 8. Task and Action Item Extraction

Meeting transcripts can be automatically parsed into actionable tasks:

```python
class PriorityEnum(str, Enum):
    high = "High"
    medium = "Medium"
    low = "Low"

class Subtask(BaseModel):
    id: int
    name: str

class Ticket(BaseModel):
    id: int
    name: str
    description: str
    priority: PriorityEnum
    assignees: List[str]
    subtasks: Optional[List[Subtask]]
    dependencies: Optional[List[int]]

# Extract from transcript
tickets = client.chat.completions.create(
    model="gpt-4",
    response_model=Iterable[Ticket],
    messages=[{
        "role": "system",
        "content": "Extract action items from this meeting transcript..."
    }, {
        "role": "user",
        "content": transcript
    }]
)
```

**Output Structure:**
- High-priority tasks with assignees
- Subtasks breaking down complex work
- Dependencies tracking task relationships
- Can be visualized as dependency graphs

**Sources:** [docs/examples/action_items.md:28-98]()

## Performance Optimization Patterns

| Pattern | Technique | Speedup | Trade-off |
|---------|-----------|---------|-----------|
| Streaming | `Partial[T]` or `Iterable[T]` | Time-to-first-token: 5-10x | No batch optimization |
| Async Batch | `asyncio.gather()` | 7x for 7 items | Memory for all results |
| Async Streaming | `asyncio.as_completed()` | 7x + streaming | Results out of order |
| Rate Limiting | `asyncio.Semaphore()` | Controlled concurrency | Slower than unlimited |
| Caching | See [Caching](#6.4) | 200,000x for repeated queries | Stale data risk |

**Sources:** [docs/blog/posts/learn-async.md:206-244](), [docs/blog/posts/generator.md:66-105]()

## Common Implementation Patterns

### Pattern 1: Extract-Validate-Retry

```
1. Define Pydantic model with validators
2. Call client.chat.completions.create(response_model=Model, max_retries=3)
3. On validation failure, error is appended to conversation
4. LLM sees the error and self-corrects
5. Repeat until success or max_retries exhausted
```

### Pattern 2: Streaming with Progressive Rendering

```
1. Use Partial[Model] or Iterable[Model]
2. Set stream=True
3. Iterate over generator
4. Update UI with each partial result
5. Final result is complete validated model
```

### Pattern 3: Multi-Stage Processing

```
1. Query Understanding: Parse user intent into structured queries
2. Parallel Execution: Execute queries with asyncio.gather()
3. Result Aggregation: Combine results
4. Response Generation: Use aggregated data in final LLM call
```

### Pattern 4: Context-Based Validation

```
1. Load source documents into context dict
2. Pass context parameter to create()
3. Access via ValidationInfo.context in validators
4. Validate outputs against source material
5. Retry with specific error messages
```

**Sources:** Multiple files across [docs/blog/posts/]() and [docs/examples/]()

---

