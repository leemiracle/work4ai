<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/GraphGen · page 6 Model Components · fetched 2026-11-19 -->

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgen/bases/__init__.py](graphgen/bases/__init__.py)
- [graphgen/models/__init__.py](graphgen/models/__init__.py)
- [graphgen/operators/__init__.py](graphgen/operators/__init__.py)

</details>



## Purpose and Scope

This document provides reference documentation for the **Model Components** layer in GraphGen. Model components are concrete implementations that perform specialized tasks within the data processing pipeline. They implement abstract interfaces defined in the `bases/` directory and are composed by operators to create processing services.

Model components are organized into seven categories:
- **Readers**: Data ingestion from various file formats (see [Readers](#6.1))
- **Knowledge Graph Builders**: Entity and relationship extraction (see [Knowledge Graph Builders](#6.2))
- **Partitioners**: Graph community detection algorithms (see [Partitioners](#6.3))
- **Generators**: Question-answer pair generation strategies (see [Generators](#6.4))
- **Evaluators**: Quality assessment metrics (see [Evaluators](#6.5))
- **Splitters**: Text segmentation utilities (see [Splitters and Utilities](#6.6))
- **Searchers**: Database and web search integrations (see [Searchers](#6.7))

For information about how these models are instantiated and used by operators, see [Operators System](#3.2). For details about the abstract base classes that models inherit from, see [Base Classes](#11.1).

---

## Model Architecture Overview

The model components layer sits between the abstract base classes and the operators that consume them. This three-tier architecture enables the Strategy pattern, allowing runtime selection of different implementations without modifying operator code.

**Tier 1: Abstract Bases** (`graphgen/bases/`) define interfaces and contracts
**Tier 2: Model Components** (`graphgen/models/`) provide concrete implementations  
**Tier 3: Operators** (`graphgen/operators/`) compose models into processing services

```mermaid
graph TB
    subgraph "Bases Layer (graphgen/bases/)"
        BaseReader["BaseReader"]
        BaseKGBuilder["BaseKGBuilder"]
        BasePartitioner["BasePartitioner"]
        BaseGenerator["BaseGenerator"]
        BaseEvaluator["BaseQAEvaluator<br/>BaseKGEvaluator<br/>BaseTripleEvaluator"]
        BaseSplitter["BaseSplitter"]
        BaseSearcher["BaseSearcher"]
    end
    
    subgraph "Models Layer (graphgen/models/)"
        subgraph "reader/"
            PDFReader["PDFReader"]
            CSVReader["CSVReader"]
            JSONReader["JSONReader"]
            TXTReader["TXTReader"]
            ParquetReader["ParquetReader"]
            RDFReader["RDFReader"]
            PickleReader["PickleReader"]
            HuggingFaceReader["HuggingFaceReader"]
        end
        
        subgraph "kg_builder/"
            LightRAGKGBuilder["LightRAGKGBuilder"]
            MMKGBuilder["MMKGBuilder"]
        end
        
        subgraph "partitioner/"
            BFSPartitioner["BFSPartitioner"]
            DFSPartitioner["DFSPartitioner"]
            ECEPartitioner["ECEPartitioner"]
            LeidenPartitioner["LeidenPartitioner"]
            AnchorBFSPartitioner["AnchorBFSPartitioner"]
        end
        
        subgraph "generator/"
            AtomicGenerator["AtomicGenerator"]
            AggregatedGenerator["AggregatedGenerator"]
            MultiHopGenerator["MultiHopGenerator"]
            CoTGenerator["CoTGenerator"]
            VQAGenerator["VQAGenerator"]
            MultiChoiceGenerator["MultiChoiceGenerator"]
            TrueFalseGenerator["TrueFalseGenerator"]
            QuizGenerator["QuizGenerator"]
            FillInBlankGenerator["FillInBlankGenerator"]
            MultiAnswerGenerator["MultiAnswerGenerator"]
        end
        
        subgraph "evaluator/"
            AccuracyEvaluator["AccuracyEvaluator"]
            StructureEvaluator["StructureEvaluator"]
            LengthEvaluator["LengthEvaluator"]
            MTLDEvaluator["MTLDEvaluator"]
            RewardEvaluator["RewardEvaluator"]
            UniEvaluator["UniEvaluator"]
        end
        
        subgraph "splitter/"
            RecursiveCharacterSplitter["RecursiveCharacterSplitter"]
            ChineseRecursiveTextSplitter["ChineseRecursiveTextSplitter"]
        end
        
        subgraph "searcher/"
            UniProtSearch["UniProtSearch"]
            NCBISearch["NCBISearch"]
            InterProSearch["InterProSearch"]
            RNACentralSearch["RNACentralSearch"]
            WikiSearch["WikiSearch"]
            BingSearch["BingSearch"]
            GoogleSearch["GoogleSearch"]
        end
        
        subgraph "Other Components"
            Tokenizer["Tokenizer"]
            RangeFilter["RangeFilter"]
            StyleControlledRephraser["StyleControlledRephraser"]
        end
    end
    
    subgraph "Operators Layer (graphgen/operators/)"
        read["read"]
        ChunkService["ChunkService"]
        BuildKGService["BuildKGService"]
        QuizService["QuizService"]
        PartitionService["PartitionService"]
        GenerateService["GenerateService"]
        EvaluateService["EvaluateService"]
        SearchService["SearchService"]
        RephraseService["RephraseService"]
        FilterService["FilterService"]
    end
    
    BaseReader --> PDFReader
    BaseReader --> CSVReader
    BaseReader --> JSONReader
    BaseReader --> TXTReader
    BaseReader --> ParquetReader
    BaseReader --> RDFReader
    BaseReader --> PickleReader
    BaseReader --> HuggingFaceReader
    
    BaseKGBuilder --> LightRAGKGBuilder
    BaseKGBuilder --> MMKGBuilder
    
    BasePartitioner --> BFSPartitioner
    BasePartitioner --> DFSPartitioner
    BasePartitioner --> ECEPartitioner
    BasePartitioner --> LeidenPartitioner
    BasePartitioner --> AnchorBFSPartitioner
    
    BaseGenerator --> AtomicGenerator
    BaseGenerator --> AggregatedGenerator
    BaseGenerator --> MultiHopGenerator
    BaseGenerator --> CoTGenerator
    BaseGenerator --> VQAGenerator
    BaseGenerator --> MultiChoiceGenerator
    BaseGenerator --> TrueFalseGenerator
    BaseGenerator --> QuizGenerator
    BaseGenerator --> FillInBlankGenerator
    BaseGenerator --> MultiAnswerGenerator
    
    BaseEvaluator --> AccuracyEvaluator
    BaseEvaluator --> StructureEvaluator
    BaseEvaluator --> LengthEvaluator
    BaseEvaluator --> MTLDEvaluator
    BaseEvaluator --> RewardEvaluator
    BaseEvaluator --> UniEvaluator
    
    BaseSplitter --> RecursiveCharacterSplitter
    BaseSplitter --> ChineseRecursiveTextSplitter
    
    BaseSearcher --> UniProtSearch
    BaseSearcher --> NCBISearch
    BaseSearcher --> InterProSearch
    BaseSearcher --> RNACentralSearch
    BaseSearcher --> WikiSearch
    BaseSearcher --> BingSearch
    BaseSearcher --> GoogleSearch
    
    PDFReader -.used by.-> read
    CSVReader -.used by.-> read
    JSONReader -.used by.-> read
    
    RecursiveCharacterSplitter -.used by.-> ChunkService
    ChineseRecursiveTextSplitter -.used by.-> ChunkService
    
    LightRAGKGBuilder -.used by.-> BuildKGService
    MMKGBuilder -.used by.-> BuildKGService
    
    QuizGenerator -.used by.-> QuizService
    
    BFSPartitioner -.used by.-> PartitionService
    ECEPartitioner -.used by.-> PartitionService
    
    AtomicGenerator -.used by.-> GenerateService
    AggregatedGenerator -.used by.-> GenerateService
    CoTGenerator -.used by.-> GenerateService
    
    AccuracyEvaluator -.used by.-> EvaluateService
    StructureEvaluator -.used by.-> EvaluateService
    
    UniProtSearch -.used by.-> SearchService
    WikiSearch -.used by.-> SearchService
    
    StyleControlledRephraser -.used by.-> RephraseService
    
    RangeFilter -.used by.-> FilterService
```

**Model-Base-Operator Relationship Diagram**

This diagram shows the complete hierarchy from abstract interfaces to concrete implementations to their consumption by operators. The dashed lines indicate "uses" relationships where operators select and instantiate specific model implementations at runtime.

Sources: [graphgen/bases/__init__.py:1-15](), [graphgen/models/__init__.py:1-126](), [graphgen/operators/__init__.py:1-28]()

---

## Dynamic Loading Mechanism

The `graphgen/models/` package uses Python's `__getattr__` mechanism to implement lazy loading of model components. This design pattern defers imports until a specific model class is actually accessed, reducing startup time and memory footprint.

```mermaid
graph LR
    UserCode["User Code<br/>from graphgen.models import PDFReader"]
    GetAttr["__getattr__('PDFReader')"]
    ImportMap["_import_map<br/>{PDFReader: '.reader'}"]
    Importlib["importlib.import_module<br/>('.reader')"]
    ReaderModule["graphgen.models.reader module"]
    PDFReaderClass["PDFReader class"]
    
    UserCode --> GetAttr
    GetAttr --> ImportMap
    ImportMap --> Importlib
    Importlib --> ReaderModule
    ReaderModule --> PDFReaderClass
    PDFReaderClass --> UserCode
```

**Dynamic Import Flow Diagram**

Sources: [graphgen/models/__init__.py:116-125]()

### Import Map Structure

The `_import_map` dictionary in [graphgen/models/__init__.py:55-113]() maps model class names to their respective submodules:

| Category | Class Names | Module Path |
|----------|-------------|-------------|
| **Evaluator** | `AccuracyEvaluator`, `LengthEvaluator`, `MTLDEvaluator`, `RewardEvaluator`, `StructureEvaluator`, `UniEvaluator` | `.evaluator` |
| **Filter** | `RangeFilter` | `.filter` |
| **Generator** | `AggregatedGenerator`, `AtomicGenerator`, `CoTGenerator`, `FillInBlankGenerator`, `MultiAnswerGenerator`, `MultiChoiceGenerator`, `MultiHopGenerator`, `QuizGenerator`, `TrueFalseGenerator`, `VQAGenerator` | `.generator` |
| **KG Builder** | `LightRAGKGBuilder`, `MMKGBuilder` | `.kg_builder` |
| **LLM** | `HTTPClient`, `OllamaClient`, `OpenAIClient` | `.llm` |
| **Partitioner** | `AnchorBFSPartitioner`, `BFSPartitioner`, `DFSPartitioner`, `ECEPartitioner`, `LeidenPartitioner` | `.partitioner` |
| **Reader** | `CSVReader`, `JSONReader`, `ParquetReader`, `PDFReader`, `PickleReader`, `RDFReader`, `TXTReader`, `HuggingFaceReader` | `.reader` |
| **Searcher (DB)** | `InterProSearch`, `NCBISearch`, `RNACentralSearch`, `UniProtSearch` | `.searcher.db.*_searcher` |
| **Searcher (KG)** | `WikiSearch` | `.searcher.kg.wiki_search` |
| **Searcher (Web)** | `BingSearch`, `GoogleSearch` | `.searcher.web.*_search` |
| **Splitter** | `ChineseRecursiveTextSplitter`, `RecursiveCharacterSplitter` | `.splitter` |
| **Tokenizer** | `Tokenizer` | `.tokenizer` |
| **Rephraser** | `StyleControlledRephraser` | `.rephraser` |

Sources: [graphgen/models/__init__.py:55-113]()

### Type Checking Support

The module provides full type checking support via `TYPE_CHECKING` imports in [graphgen/models/__init__.py:1-53](). These imports are only evaluated by static type checkers (mypy, pyright) and do not execute at runtime, preserving the lazy loading behavior while enabling IDE autocomplete and type validation.

Sources: [graphgen/models/__init__.py:1-53]()

---

## Model Categories Overview

GraphGen provides 53 distinct model implementations organized into seven functional categories. Each category addresses a specific stage in the data processing pipeline.

### Category Distribution

| Category | Count | Base Class(es) | Primary Purpose |
|----------|-------|----------------|-----------------|
| **Generators** | 10 | `BaseGenerator` | QA pair generation with different reasoning patterns |
| **Readers** | 8 | `BaseReader` | Data ingestion from heterogeneous sources |
| **Searchers** | 7 | `BaseSearcher` | External knowledge retrieval |
| **Evaluators** | 6 | `BaseQAEvaluator`, `BaseKGEvaluator`, `BaseTripleEvaluator` | Quality assessment and metrics |
| **Partitioners** | 5 | `BasePartitioner` | Graph community detection |
| **LLM Clients** | 3 | `BaseLLMWrapper` | API communication (note: more backends exist in `llm/` submodule) |
| **KG Builders** | 2 | `BaseKGBuilder` | Knowledge graph construction strategies |
| **Splitters** | 2 | `BaseSplitter` | Text segmentation |
| **Other** | 3 | Various | Tokenization, filtering, rephrasing |

```mermaid
graph TB
    subgraph "Input Processing"
        ReadersBox["8 Readers<br/>PDFReader, CSVReader, JSONReader,<br/>TXTReader, ParquetReader, RDFReader,<br/>PickleReader, HuggingFaceReader"]
        SplittersBox["2 Splitters<br/>RecursiveCharacterSplitter,<br/>ChineseRecursiveTextSplitter"]
    end
    
    subgraph "Knowledge Graph Construction"
        KGBuildersBox["2 KG Builders<br/>LightRAGKGBuilder,<br/>MMKGBuilder"]
        SearchersBox["7 Searchers<br/>UniProtSearch, NCBISearch,<br/>InterProSearch, RNACentralSearch,<br/>WikiSearch, BingSearch, GoogleSearch"]
    end
    
    subgraph "Graph Processing"
        PartitionersBox["5 Partitioners<br/>BFSPartitioner, DFSPartitioner,<br/>ECEPartitioner, LeidenPartitioner,<br/>AnchorBFSPartitioner"]
    end
    
    subgraph "QA Generation"
        GeneratorsBox["10 Generators<br/>AtomicGenerator, AggregatedGenerator,<br/>MultiHopGenerator, CoTGenerator,<br/>VQAGenerator, MultiChoiceGenerator,<br/>TrueFalseGenerator, QuizGenerator,<br/>FillInBlankGenerator, MultiAnswerGenerator"]
    end
    
    subgraph "Quality Assessment"
        EvaluatorsBox["6 Evaluators<br/>AccuracyEvaluator, StructureEvaluator,<br/>LengthEvaluator, MTLDEvaluator,<br/>RewardEvaluator, UniEvaluator"]
    end
    
    subgraph "Utilities"
        UtilsBox["3 Utilities<br/>Tokenizer, RangeFilter,<br/>StyleControlledRephraser"]
    end
    
    ReadersBox --> SplittersBox
    SplittersBox --> KGBuildersBox
    SearchersBox -.enriches.-> KGBuildersBox
    KGBuildersBox --> PartitionersBox
    PartitionersBox --> GeneratorsBox
    GeneratorsBox --> EvaluatorsBox
    UtilsBox -.supports.-> GeneratorsBox
    UtilsBox -.supports.-> EvaluatorsBox
```

**Model Categories and Processing Flow**

This diagram shows how the seven model categories participate in the typical data processing pipeline. Solid arrows indicate primary data flow, while dashed arrows indicate optional enrichment or support functions.

Sources: [graphgen/models/__init__.py:55-113]()

---

## Model Instantiation Pattern

Model components follow a consistent instantiation pattern throughout GraphGen. Operators receive model configuration via their `__init__` methods, then instantiate the appropriate model class based on configuration parameters.

### Configuration-Driven Selection

```mermaid
graph TD
    ConfigYAML["config.yaml<br/>node parameters"]
    OperatorInit["Operator.__init__<br/>(e.g., GenerateService)"]
    ModelSelection["Model Selection Logic<br/>if mode == 'atomic': AtomicGenerator<br/>elif mode == 'aggregated': AggregatedGenerator<br/>elif mode == 'cot': CoTGenerator"]
    ModelInit["Model.__init__<br/>(e.g., AtomicGenerator)"]
    ModelInstance["Model Instance<br/>stored in operator"]
    OperatorProcess["Operator.process<br/>calls model methods"]
    
    ConfigYAML --> OperatorInit
    OperatorInit --> ModelSelection
    ModelSelection --> ModelInit
    ModelInit --> ModelInstance
    ModelInstance --> OperatorProcess
```

**Model Instantiation Flow**

Operators extract model type information from YAML configuration, select the appropriate model class, instantiate it with configuration parameters, and store the instance for use during `process` calls.

### Example: Generator Selection

The `GenerateService` operator in `graphgen/operators/generate/` selects generator implementations based on the `mode` parameter:

```python
# Pseudo-code illustrating the pattern
class GenerateService(BaseOperator):
    def __init__(self, mode: str, **kwargs):
        if mode == "atomic":
            self.generator = AtomicGenerator(**kwargs)
        elif mode == "aggregated":
            self.generator = AggregatedGenerator(**kwargs)
        elif mode == "cot":
            self.generator = CoTGenerator(**kwargs)
        # ... additional modes
```

This pattern allows:
1. **Runtime flexibility**: Change model implementations via configuration
2. **Type safety**: Each model conforms to `BaseGenerator` interface
3. **Encapsulation**: Operators depend on abstractions, not concrete classes
4. **Testability**: Mock implementations can be substituted for testing

Sources: [graphgen/operators/__init__.py:14-27]()

---

## Model-Operator Mapping

The following table documents which operators consume which model categories, establishing the dependency structure between the operator and model layers:

| Operator | Model Categories Used | Specific Classes |
|----------|----------------------|------------------|
| `read` | Readers | `PDFReader`, `CSVReader`, `JSONReader`, `TXTReader`, `ParquetReader`, `RDFReader`, `PickleReader`, `HuggingFaceReader` |
| `ChunkService` | Splitters, Tokenizers | `RecursiveCharacterSplitter`, `ChineseRecursiveTextSplitter`, `Tokenizer` |
| `BuildKGService` | KG Builders, LLM Clients | `LightRAGKGBuilder`, `MMKGBuilder` (via LLM integration) |
| `QuizService` | Generators (Quiz) | `QuizGenerator` |
| `SearchService` | Searchers | `UniProtSearch`, `NCBISearch`, `InterProSearch`, `RNACentralSearch`, `WikiSearch`, `BingSearch`, `GoogleSearch` |
| `PartitionService` | Partitioners | `BFSPartitioner`, `DFSPartitioner`, `ECEPartitioner`, `LeidenPartitioner`, `AnchorBFSPartitioner` |
| `GenerateService` | Generators | `AtomicGenerator`, `AggregatedGenerator`, `MultiHopGenerator`, `CoTGenerator`, `VQAGenerator`, `MultiChoiceGenerator`, `TrueFalseGenerator`, `FillInBlankGenerator`, `MultiAnswerGenerator` |
| `EvaluateService` | Evaluators | `AccuracyEvaluator`, `StructureEvaluator`, `LengthEvaluator`, `MTLDEvaluator`, `RewardEvaluator`, `UniEvaluator` |
| `RephraseService` | Rephrasers | `StyleControlledRephraser` |
| `FilterService` | Filters | `RangeFilter` |

Sources: [graphgen/operators/__init__.py:14-27](), [graphgen/models/__init__.py:55-113]()

---

## Base Class Inheritance

Each model category inherits from a corresponding abstract base class that defines the interface contract. The inheritance hierarchy ensures polymorphic behavior and enables the Strategy pattern.

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        BaseReader["BaseReader<br/>graphgen/bases/base_reader.py"]
        BaseKGBuilder["BaseKGBuilder<br/>graphgen/bases/base_kg_builder.py"]
        BasePartitioner["BasePartitioner<br/>graphgen/bases/base_partitioner.py"]
        BaseGenerator["BaseGenerator<br/>graphgen/bases/base_generator.py"]
        BaseQAEvaluator["BaseQAEvaluator"]
        BaseKGEvaluator["BaseKGEvaluator"]
        BaseTripleEvaluator["BaseTripleEvaluator"]
        BaseSplitter["BaseSplitter<br/>graphgen/bases/base_splitter.py"]
        BaseSearcher["BaseSearcher<br/>graphgen/bases/base_searcher.py"]
        BaseRephraser["BaseRephraser<br/>graphgen/bases/base_rephraser.py"]
        BaseValueFilter["BaseValueFilter<br/>graphgen/bases/base_filter.py"]
    end
    
    subgraph "Reader Implementations"
        PDFReader["PDFReader"]
        CSVReader["CSVReader"]
        HuggingFaceReader["HuggingFaceReader"]
    end
    
    subgraph "KG Builder Implementations"
        LightRAGKGBuilder["LightRAGKGBuilder"]
        MMKGBuilder["MMKGBuilder"]
    end
    
    subgraph "Partitioner Implementations"
        BFSPartitioner["BFSPartitioner"]
        ECEPartitioner["ECEPartitioner"]
        LeidenPartitioner["LeidenPartitioner"]
    end
    
    subgraph "Generator Implementations"
        AtomicGenerator["AtomicGenerator"]
        AggregatedGenerator["AggregatedGenerator"]
        CoTGenerator["CoTGenerator"]
        VQAGenerator["VQAGenerator"]
    end
    
    subgraph "Evaluator Implementations"
        AccuracyEvaluator["AccuracyEvaluator"]
        StructureEvaluator["StructureEvaluator"]
        MTLDEvaluator["MTLDEvaluator"]
    end
    
    subgraph "Splitter Implementations"
        RecursiveCharacterSplitter["RecursiveCharacterSplitter"]
        ChineseRecursiveTextSplitter["ChineseRecursiveTextSplitter"]
    end
    
    subgraph "Searcher Implementations"
        UniProtSearch["UniProtSearch"]
        WikiSearch["WikiSearch"]
        BingSearch["BingSearch"]
    end
    
    subgraph "Other Implementations"
        StyleControlledRephraser["StyleControlledRephraser"]
        RangeFilter["RangeFilter"]
    end
    
    BaseReader --> PDFReader
    BaseReader --> CSVReader
    BaseReader --> HuggingFaceReader
    
    BaseKGBuilder --> LightRAGKGBuilder
    BaseKGBuilder --> MMKGBuilder
    
    BasePartitioner --> BFSPartitioner
    BasePartitioner --> ECEPartitioner
    BasePartitioner --> LeidenPartitioner
    
    BaseGenerator --> AtomicGenerator
    BaseGenerator --> AggregatedGenerator
    BaseGenerator --> CoTGenerator
    BaseGenerator --> VQAGenerator
    
    BaseQAEvaluator --> AccuracyEvaluator
    BaseKGEvaluator --> StructureEvaluator
    BaseTripleEvaluator --> MTLDEvaluator
    
    BaseSplitter --> RecursiveCharacterSplitter
    BaseSplitter --> ChineseRecursiveTextSplitter
    
    BaseSearcher --> UniProtSearch
    BaseSearcher --> WikiSearch
    BaseSearcher --> BingSearch
    
    BaseRephraser --> StyleControlledRephraser
    
    BaseValueFilter --> RangeFilter
```

**Base Class Inheritance Diagram**

This diagram shows the inheritance relationships between abstract base classes in `graphgen/bases/` and their concrete implementations in `graphgen/models/`. Each concrete class must implement the abstract methods defined by its base class.

Sources: [graphgen/bases/__init__.py:1-15](), [graphgen/models/__init__.py:1-53]()

---

## Summary

The Model Components layer provides 53 specialized implementations organized into seven functional categories. Key architectural features include:

1. **Dynamic Loading**: The `__getattr__` mechanism in [graphgen/models/__init__.py:116-125]() enables lazy imports, reducing startup overhead
2. **Strategy Pattern**: Operators depend on abstract base classes, allowing runtime model selection via configuration
3. **Clear Separation**: Models contain implementation logic, while operators orchestrate workflow
4. **Type Safety**: `TYPE_CHECKING` imports provide IDE support without compromising lazy loading

For detailed documentation of each model category, refer to the subsections:
- [Readers](#6.1) - File format ingestion
- [Knowledge Graph Builders](#6.2) - Entity/relationship extraction
- [Partitioners](#6.3) - Community detection algorithms
- [Generators](#6.4) - QA generation strategies
- [Evaluators](#6.5) - Quality assessment metrics
- [Splitters and Utilities](#6.6) - Text processing utilities
- [Searchers](#6.7) - External data integration

Sources: [graphgen/models/__init__.py:1-126](), [graphgen/bases/__init__.py:1-15](), [graphgen/operators/__init__.py:1-28]()

---

