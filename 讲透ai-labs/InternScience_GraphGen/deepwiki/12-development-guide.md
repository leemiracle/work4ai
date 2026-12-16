<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/GraphGen · page 12 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgen/bases/__init__.py](graphgen/bases/__init__.py)
- [graphgen/models/__init__.py](graphgen/models/__init__.py)
- [graphgen/models/llm/limitter.py](graphgen/models/llm/limitter.py)
- [graphgen/operators/__init__.py](graphgen/operators/__init__.py)
- [graphgen/utils/calculate_confidence.py](graphgen/utils/calculate_confidence.py)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides technical information for contributors and developers who want to extend GraphGen with new components or modify existing functionality. It covers the development environment setup, architectural patterns, extension mechanisms, and implementation guidelines.

For detailed information on specific topics, see:
- Project structure and module organization: [Project Structure](#12.1)
- Code style guidelines and development tools: [Code Style and Tools](#12.2)
- Step-by-step tutorials for adding components: [Adding New Components](#12.3)
- API reference for base classes: [Base Classes](#11.1)

---

## Development Environment Setup

### Installation for Development

To set up GraphGen for development, clone the repository and install in editable mode:

```bash
git clone https://github.com/InternScience/GraphGen.git
cd GraphGen
pip install -e ".[dev]"
```

The editable installation allows you to modify source code without reinstalling. Development dependencies include testing frameworks, linters, and type checkers.

### Required Tools

The codebase uses several development tools configured in [pyproject.toml:1-12]():

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Code formatting | Line length: 88 characters |
| `isort` | Import sorting | Profile: black-compatible |
| `pytest` | Unit testing | Test discovery in `tests/` |
| `mypy` | Type checking | Static type validation |

Sources: [pyproject.toml:1-12]()

---

## Architecture Overview for Developers

### Component Registry and Lazy Loading

GraphGen uses a plugin architecture where components are registered in centralized registries and loaded on-demand. This pattern enables extensibility without tight coupling.

**Lazy Loading Pattern in Models Registry**

```mermaid
graph TB
    subgraph "Import Time"
        TypeCheck["TYPE_CHECKING block<br/>(graphgen/models/__init__.py:1-53)"]
        ImportMap["_import_map dictionary<br/>(graphgen/models/__init__.py:55-113)"]
    end
    
    subgraph "Runtime Access"
        GetAttr["__getattr__ function<br/>(graphgen/models/__init__.py:116-122)"]
        ImportLib["importlib.import_module"]
        LazyLoad["Actual module import"]
    end
    
    subgraph "Component Modules"
        ReaderModule["graphgen.models.reader"]
        GeneratorModule["graphgen.models.generator"]
        PartitionerModule["graphgen.models.partitioner"]
        KGBuilderModule["graphgen.models.kg_builder"]
        LLMModule["graphgen.models.llm"]
    end
    
    TypeCheck --> ImportMap
    ImportMap --> GetAttr
    GetAttr --> ImportLib
    ImportLib --> LazyLoad
    
    LazyLoad -.loads.-> ReaderModule
    LazyLoad -.loads.-> GeneratorModule
    LazyLoad -.loads.-> PartitionerModule
    LazyLoad -.loads.-> KGBuilderModule
    LazyLoad -.loads.-> LLMModule
```

The `_import_map` dictionary at [graphgen/models/__init__.py:55-113]() maps class names to module paths. When a component is accessed (e.g., `from graphgen.models import CSVReader`), the `__getattr__` function at [graphgen/models/__init__.py:116-122]() dynamically imports the module and returns the class. This defers heavy imports until actually needed.

**Operators Registry**

```mermaid
graph TB
    subgraph "Operators Module"
        OperatorsDict["operators dictionary<br/>(graphgen/operators/__init__.py:14-27)"]
    end
    
    subgraph "Operator Implementations"
        ReadOp["read function"]
        ChunkOp["ChunkService class"]
        BuildKGOp["BuildKGService class"]
        QuizOp["QuizService class"]
        JudgeOp["JudgeService class"]
        PartitionOp["PartitionService class"]
        GenerateOp["GenerateService class"]
        EvaluateOp["EvaluateService class"]
    end
    
    subgraph "Engine Access"
        Engine["GraphGenEngine"]
        GetOperator["engine.get_operator(name)"]
    end
    
    OperatorsDict --> ReadOp
    OperatorsDict --> ChunkOp
    OperatorsDict --> BuildKGOp
    OperatorsDict --> QuizOp
    OperatorsDict --> JudgeOp
    OperatorsDict --> PartitionOp
    OperatorsDict --> GenerateOp
    OperatorsDict --> EvaluateOp
    
    Engine --> GetOperator
    GetOperator --> OperatorsDict
```

The operators registry at [graphgen/operators/__init__.py:14-27]() provides a central mapping of operator names to their implementations. The engine uses this registry to instantiate operators during pipeline execution.

Sources: [graphgen/models/__init__.py:55-122](), [graphgen/operators/__init__.py:14-27]()

---

## Base Class Hierarchy

All extensible components inherit from abstract base classes that define their interfaces. Understanding this hierarchy is essential for implementing new components.

**Base Classes and Implementations**

```mermaid
graph TB
    subgraph "Base Abstractions"
        BaseOperator["BaseOperator<br/>(graphgen.bases)"]
        BaseReader["BaseReader<br/>(graphgen.bases)"]
        BaseGenerator["BaseGenerator<br/>(graphgen.bases)"]
        BaseKGBuilder["BaseKGBuilder<br/>(graphgen.bases)"]
        BasePartitioner["BasePartitioner<br/>(graphgen.bases)"]
        BaseLLMWrapper["BaseLLMWrapper<br/>(graphgen.bases)"]
        BaseEvaluator["BaseKGEvaluator<br/>BaseQAEvaluator<br/>BaseTripleEvaluator"]
    end
    
    subgraph "Concrete Implementations - Readers"
        CSVReader["CSVReader"]
        JSONReader["JSONReader"]
        PDFReader["PDFReader"]
        HFReader["HuggingFaceReader"]
    end
    
    subgraph "Concrete Implementations - Generators"
        AtomicGen["AtomicGenerator"]
        AggregatedGen["AggregatedGenerator"]
        MultiHopGen["MultiHopGenerator"]
        CoTGen["CoTGenerator"]
    end
    
    subgraph "Concrete Implementations - Partitioners"
        BFSPart["BFSPartitioner"]
        DFSPart["DFSPartitioner"]
        ECEPart["ECEPartitioner"]
        LeidenPart["LeidenPartitioner"]
    end
    
    subgraph "Concrete Implementations - KG Builders"
        LightRAG["LightRAGKGBuilder"]
        MMKG["MMKGBuilder"]
    end
    
    BaseReader -.-> CSVReader
    BaseReader -.-> JSONReader
    BaseReader -.-> PDFReader
    BaseReader -.-> HFReader
    
    BaseGenerator -.-> AtomicGen
    BaseGenerator -.-> AggregatedGen
    BaseGenerator -.-> MultiHopGen
    BaseGenerator -.-> CoTGen
    
    BasePartitioner -.-> BFSPart
    BasePartitioner -.-> DFSPart
    BasePartitioner -.-> ECEPart
    BasePartitioner -.-> LeidenPart
    
    BaseKGBuilder -.-> LightRAG
    BaseKGBuilder -.-> MMKG
```

Base classes are defined in [graphgen/bases/__init__.py:1-15]() and provide abstract methods that concrete implementations must override. Each base class defines:

| Base Class | Required Methods | Purpose |
|------------|------------------|---------|
| `BaseOperator` | `process()`, `setup()` | Pipeline stage execution |
| `BaseReader` | `read()`, `supports_format()` | Data ingestion |
| `BaseGenerator` | `generate()`, `format_prompt()` | QA pair generation |
| `BaseKGBuilder` | `build()`, `extract_entities()` | Knowledge graph construction |
| `BasePartitioner` | `partition()`, `get_communities()` | Graph partitioning |
| `BaseLLMWrapper` | `generate()`, `generate_with_logprobs()` | LLM inference |

Sources: [graphgen/bases/__init__.py:1-15](), [graphgen/models/__init__.py:55-113]()

---

## Component Registration System

### Registration Flow for New Components

```mermaid
graph LR
    subgraph "Implementation Phase"
        CreateClass["1. Create new class<br/>inheriting from base"]
        ImplementMethods["2. Implement required<br/>abstract methods"]
    end
    
    subgraph "Registration Phase"
        AddImport["3. Add to TYPE_CHECKING<br/>imports"]
        AddMapping["4. Add to _import_map<br/>dictionary"]
        AddAll["5. Add to __all__ list"]
    end
    
    subgraph "Usage Phase"
        Import["6. Import from<br/>graphgen.models"]
        Instantiate["7. Instantiate in<br/>operator or config"]
    end
    
    CreateClass --> ImplementMethods
    ImplementMethods --> AddImport
    AddImport --> AddMapping
    AddMapping --> AddAll
    AddAll --> Import
    Import --> Instantiate
```

**Example: Registering a New Reader**

1. **Create the implementation** in `graphgen/models/reader.py`:
   - Inherit from `BaseReader`
   - Implement `read()` method
   - Implement `supports_format()` method

2. **Add type checking import** in [graphgen/models/__init__.py:1-53]():
   ```python
   if TYPE_CHECKING:
       from .reader import MyNewReader
   ```

3. **Add to import map** in [graphgen/models/__init__.py:55-113]():
   ```python
   _import_map = {
       "MyNewReader": ".reader",
       # ... other entries
   }
   ```

4. **The `__getattr__` function** at [graphgen/models/__init__.py:116-122]() handles dynamic loading automatically.

Sources: [graphgen/models/__init__.py:1-122]()

---

## Rate Limiting and API Management

GraphGen implements sophisticated rate limiting for API-based LLM clients. Understanding this system is important when implementing new LLM backends.

**Rate Limiting Architecture**

```mermaid
graph TB
    subgraph "Rate Limiter Classes"
        RPM["RPM class<br/>(graphgen/models/llm/limitter.py:8-45)"]
        TPM["TPM class<br/>(graphgen/models/llm/limitter.py:47-87)"]
    end
    
    subgraph "Rate Limiter State"
        RPMRecord["rpm_slot: int<br/>counter: int"]
        TPMRecord["tpm_slot: int<br/>counter: int"]
    end
    
    subgraph "LLM Client Integration"
        LLMClient["BaseLLMWrapper<br/>implementation"]
        GenerateMethod["generate() method"]
        WaitCall["await rpm.wait()<br/>await tpm.wait(tokens)"]
    end
    
    subgraph "Time Management"
        GetMinuteSlot["get_minute_slot()<br/>Calculate minute slot<br/>from timestamp"]
        SleepLogic["asyncio.sleep()<br/>Wait until next minute<br/>when limit exceeded"]
    end
    
    RPM --> RPMRecord
    TPM --> TPMRecord
    
    LLMClient --> GenerateMethod
    GenerateMethod --> WaitCall
    WaitCall --> RPM
    WaitCall --> TPM
    
    RPM --> GetMinuteSlot
    TPM --> GetMinuteSlot
    RPM --> SleepLogic
    TPM --> SleepLogic
```

**RPM (Requests Per Minute)**

The `RPM` class at [graphgen/models/llm/limitter.py:8-45]() tracks requests per minute using a sliding window approach:

- `get_minute_slot()` at [graphgen/models/llm/limitter.py:14-18]() calculates the current minute slot
- `wait()` method at [graphgen/models/llm/limitter.py:20-44]() checks if the limit is exceeded
- If exceeded, sleeps until the next minute boundary

**TPM (Tokens Per Minute)**

The `TPM` class at [graphgen/models/llm/limitter.py:47-87]() tracks token consumption:

- Similar slot-based tracking mechanism
- `wait(token_count)` at [graphgen/models/llm/limitter.py:59-86]() accepts token count parameter
- Accumulates tokens and sleeps if TPM limit is reached

Both limiters use `asyncio.sleep()` for non-blocking waits, allowing other coroutines to continue execution during rate limit delays.

Sources: [graphgen/models/llm/limitter.py:8-87]()

---

## Confidence Calculation Utilities

The confidence calculation module demonstrates how GraphGen implements utility functions for model evaluation. This pattern is useful when adding new evaluation metrics.

**Confidence Calculation Methods**

```mermaid
graph TB
    subgraph "Input Data"
        TokensList["List[Token]<br/>text, prob, logprob,<br/>top_candidates"]
    end
    
    subgraph "Preprocessing"
        Preprocess["preprocess_tokens()<br/>(calculate_confidence.py:7-10)<br/>Filter tokens with prob > 0"]
    end
    
    subgraph "Confidence Metrics"
        JointProb["joint_probability()<br/>(calculate_confidence.py:13-17)<br/>exp(mean(logprobs))"]
        MinProb["min_prob()<br/>(calculate_confidence.py:20-23)<br/>Minimum token probability"]
        AvgProb["average_prob()<br/>(calculate_confidence.py:26-29)<br/>Mean token probability"]
        AvgConf["average_confidence()<br/>(calculate_confidence.py:32-36)<br/>Mean of prob/sum(top_5)"]
    end
    
    subgraph "Yes/No Specific"
        YesNoLoss["yes_no_loss()<br/>(calculate_confidence.py:39-49)<br/>Binary classification loss"]
        YesNoEntropy["yes_no_loss_entropy()<br/>(calculate_confidence.py:148-159)<br/>Cross-entropy loss"]
        NormalizeYesNo["_normalize_yes_no()<br/>(calculate_confidence.py:52-145)<br/>Synonym mapping"]
    end
    
    TokensList --> Preprocess
    Preprocess --> JointProb
    Preprocess --> MinProb
    Preprocess --> AvgProb
    Preprocess --> AvgConf
    
    TokensList --> YesNoLoss
    TokensList --> YesNoEntropy
    YesNoEntropy --> NormalizeYesNo
```

**Implementation Patterns**

1. **Token Preprocessing**: [graphgen/utils/calculate_confidence.py:7-10]() filters invalid tokens
2. **Multiple Metrics**: Different confidence calculations serve different purposes:
   - Joint probability: Overall sequence confidence
   - Min probability: Worst-case confidence
   - Average probability: General confidence level
3. **Domain-Specific Logic**: [graphgen/utils/calculate_confidence.py:52-145]() shows synonym mapping for yes/no questions in multiple languages
4. **Type Annotations**: All functions use type hints for better IDE support

Sources: [graphgen/utils/calculate_confidence.py:1-160]()

---

## Data Type System

GraphGen uses a consistent set of data types throughout the pipeline. Understanding these types is crucial for implementing components.

**Core Data Types**

The following types are defined in [graphgen/bases/__init__.py:15]():

| Type | Purpose | Key Fields |
|------|---------|------------|
| `Chunk` | Text segments | `id`, `content`, `metadata`, `tokens` |
| `Node` | KG entities | `id`, `name`, `description`, `type` |
| `Edge` | KG relations | `source`, `target`, `relation`, `weight` |
| `Community` | Graph partitions | `id`, `nodes`, `edges`, `summary` |
| `QAPair` | Generated QA | `question`, `answer`, `context`, `metadata` |
| `Token` | LLM tokens | `text`, `prob`, `logprob`, `top_candidates` |
| `Config` | Pipeline config | `global_params`, `nodes`, `dependencies` |

**Token Structure Example**

The `Token` datatype at [graphgen/bases/datatypes.py]() includes:
- `text`: The actual token string
- `prob`: Probability value (0-1)
- `logprob`: Log probability
- `top_candidates`: List of alternative tokens with probabilities

This structure enables confidence calculations like those in [graphgen/utils/calculate_confidence.py:32-36](), which compute relative confidence by comparing token probability to the sum of top candidates.

Sources: [graphgen/bases/__init__.py:15](), [graphgen/utils/calculate_confidence.py:1-160]()

---

## Development Workflow Best Practices

### Code Organization

Components should be organized by type:
- Readers: `graphgen/models/reader.py`
- Generators: `graphgen/models/generator.py`
- Partitioners: `graphgen/models/partitioner.py`
- Operators: `graphgen/operators/<operator_name>.py`

### Testing Strategy

```mermaid
graph TB
    subgraph "Test Levels"
        UnitTests["Unit Tests<br/>Test individual components"]
        IntegrationTests["Integration Tests<br/>Test operator chains"]
        E2ETests["End-to-End Tests<br/>Test full pipelines"]
    end
    
    subgraph "Test Fixtures"
        MockLLM["Mock LLM clients"]
        SampleData["Sample input files"]
        TempStorage["Temporary storage"]
    end
    
    subgraph "Testing Tools"
        Pytest["pytest framework"]
        Fixtures["pytest fixtures"]
        Mocks["unittest.mock"]
    end
    
    UnitTests --> MockLLM
    IntegrationTests --> SampleData
    E2ETests --> TempStorage
    
    MockLLM --> Pytest
    SampleData --> Fixtures
    TempStorage --> Mocks
```

### Debugging Distributed Execution

GraphGen uses Ray for distributed execution, which can complicate debugging:

1. **Local Mode**: Set `RAY_LOCAL_MODE=1` to run Ray in single-process mode
2. **Logging**: Use the logger from `graphgen.utils` for consistent log output
3. **Ray Dashboard**: Access at `http://localhost:8265` when Ray is running
4. **Actor Inspection**: Use Ray's `ray.get()` to fetch actor state

### Code Style Enforcement

The project uses automated formatting configured in [pyproject.toml:1-12]():

```bash
# Format code
black graphgen/
isort graphgen/

# Check formatting
black --check graphgen/
isort --check graphgen/

# Type checking
mypy graphgen/
```

Sources: [pyproject.toml:1-12]()

---

## Extension Points Summary

GraphGen provides multiple extension points for developers:

| Extension Point | Base Class | Registration Location | Example Use Case |
|-----------------|------------|----------------------|------------------|
| Data Readers | `BaseReader` | [graphgen/models/__init__.py:89-97]() | Add support for new file formats |
| KG Builders | `BaseKGBuilder` | [graphgen/models/__init__.py:77-78]() | Implement alternative extraction methods |
| Partitioners | `BasePartitioner` | [graphgen/models/__init__.py:84-88]() | Add new community detection algorithms |
| Generators | `BaseGenerator` | [graphgen/models/__init__.py:66-75]() | Create new QA generation styles |
| LLM Clients | `BaseLLMWrapper` | [graphgen/models/__init__.py:80-82]() | Support new inference backends |
| Operators | `BaseOperator` | [graphgen/operators/__init__.py:14-27]() | Add new pipeline stages |
| Evaluators | `BaseEvaluator` | [graphgen/models/__init__.py:57-62]() | Implement custom quality metrics |

Each extension point follows the same pattern:
1. Implement the base class interface
2. Register in the appropriate `__init__.py`
3. Configure in YAML pipeline definitions
4. Access via the component registry

For detailed implementation tutorials, see [Adding New Components](#12.3).

Sources: [graphgen/models/__init__.py:55-113](), [graphgen/operators/__init__.py:14-27](), [graphgen/bases/__init__.py:1-15]()

---

