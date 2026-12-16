<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spaCy · page 3 Pipeline Components · fetched 2026-11-19 -->

# Pipeline Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/ml/models/__init__.py](spacy/ml/models/__init__.py)
- [spacy/ml/models/span_finder.py](spacy/ml/models/span_finder.py)
- [spacy/pipeline/__init__.py](spacy/pipeline/__init__.py)
- [spacy/pipeline/attributeruler.py](spacy/pipeline/attributeruler.py)
- [spacy/pipeline/dep_parser.pyx](spacy/pipeline/dep_parser.pyx)
- [spacy/pipeline/entityruler.py](spacy/pipeline/entityruler.py)
- [spacy/pipeline/lemmatizer.py](spacy/pipeline/lemmatizer.py)
- [spacy/pipeline/morphologizer.pyx](spacy/pipeline/morphologizer.pyx)
- [spacy/pipeline/multitask.pyx](spacy/pipeline/multitask.pyx)
- [spacy/pipeline/ner.pyx](spacy/pipeline/ner.pyx)
- [spacy/pipeline/pipe.pyx](spacy/pipeline/pipe.pyx)
- [spacy/pipeline/sentencizer.pyx](spacy/pipeline/sentencizer.pyx)
- [spacy/pipeline/senter.pyx](spacy/pipeline/senter.pyx)
- [spacy/pipeline/span_finder.py](spacy/pipeline/span_finder.py)
- [spacy/pipeline/spancat.py](spacy/pipeline/spancat.py)
- [spacy/pipeline/tagger.pyx](spacy/pipeline/tagger.pyx)
- [spacy/pipeline/textcat.py](spacy/pipeline/textcat.py)
- [spacy/pipeline/tok2vec.py](spacy/pipeline/tok2vec.py)
- [spacy/pipeline/transition_parser.pyx](spacy/pipeline/transition_parser.pyx)
- [spacy/tests/pipeline/test_attributeruler.py](spacy/tests/pipeline/test_attributeruler.py)
- [spacy/tests/pipeline/test_entity_ruler.py](spacy/tests/pipeline/test_entity_ruler.py)
- [spacy/tests/pipeline/test_lemmatizer.py](spacy/tests/pipeline/test_lemmatizer.py)
- [spacy/tests/pipeline/test_span_finder.py](spacy/tests/pipeline/test_span_finder.py)
- [spacy/tests/pipeline/test_spancat.py](spacy/tests/pipeline/test_spancat.py)
- [spacy/tests/pipeline/test_textcat.py](spacy/tests/pipeline/test_textcat.py)
- [website/docs/api/spancategorizer.mdx](website/docs/api/spancategorizer.mdx)
- [website/docs/api/spanfinder.mdx](website/docs/api/spanfinder.mdx)

</details>



## Purpose and Scope

Pipeline components are the core processing units in spaCy that analyze and annotate documents. Each component receives a `Doc` object, performs linguistic analysis, and returns the modified `Doc` for the next component in the pipeline. Components execute sequentially in the order they are added to the `Language` object, building up layers of linguistic annotations such as part-of-speech tags, syntactic dependencies, named entities, and custom attributes.

This page covers the component registration system, factory mechanism, pipeline management, and component execution flow. For details on specific built-in components, see:
- Tokenization: [Tokenizer](#3.1) — Explain the tokenization process, affix splitting, special cases, caching, and the multi-stage tokenization pipeline.
- Syntactic parsing: [Dependency Parser](#3.2) — Document the transition-based parser, ArcEager system, beam search, neural model integration, and training process.
- Entity recognition: [Named Entity Recognition & Rule-Based Matching](#3.3) — Cover entity recognition, Matcher, PhraseMatcher, EntityRuler, SpanRuler, and pattern-based annotation systems.
- Entity disambiguation: [Entity Linking](#3.4) — Explain the EntityLinker component, KnowledgeBase integration, candidate generation, and entity disambiguation.
- Morphological analysis: [Morphological Analysis & Tagging](#3.5) — Document morphological analysis, POS tagging, and how morphology integrates with tokens.

For information about the `Language` class that manages the pipeline, see [Language Pipeline](#2.1).

## Component Architecture

### Component Callables

All pipeline components must be callables with the signature `Callable[[Doc], Doc]`. Components receive a `Doc` object, modify it in place by adding annotations, and return the same `Doc` for the next component to process [spacy/pipeline/pipe.pyx:24-34]().

```mermaid
graph LR
    Input["Raw Doc"] --> Component["Component<br/>(Doc) -> Doc"]
    Component --> Output["Annotated Doc"]
    
    style Component stroke-width:2px
```

**Diagram: Basic Component Interface**

Components can be implemented as:
- **Function components**: Simple functions decorated with `@Language.component` [spacy/language.py:556-622]().
- **Class components**: Classes with `__call__` methods, registered via `@Language.factory` [spacy/language.py:466-553]().
- **Trainable components**: Classes inheriting from `TrainablePipe` with statistical models [spacy/pipeline/trainable_pipe.py:14-25]().

Sources: [spacy/language.py:74](), [spacy/pipeline/pipe.pyx:15-34](), [spacy/pipeline/trainable_pipe.py:14-25]()

### Component Types

```mermaid
graph TD
    [Component] --> [FunctionComponent]
    [Component] --> [FactoryComponent]
    
    [FunctionComponent] --> [StatelessFunction]
    
    [FactoryComponent] --> [TrainablePipe]
    [FactoryComponent] --> [RuleBasedPipe]
    
    [TrainablePipe] --> [NeuralModel]
    [RuleBasedPipe] --> [MatcherBased]
    
    subgraph "Code Entities"
    [NeuralModel] --- [Tagger]
    [NeuralModel] --- [TextCategorizer]
    [NeuralModel] --- [SpanCategorizer]
    [MatcherBased] --- [EntityRuler]
    [MatcherBased] --- [AttributeRuler]
    end
```

**Diagram: Pipeline Component Type Hierarchy**

Sources: [spacy/language.py:466-622](), [spacy/pipeline/trainable_pipe.py:14-25](), [spacy/pipeline/tagger.pyx:48-52](), [spacy/pipeline/textcat.py:89-93](), [spacy/pipeline/spancat.py:197-201](), [spacy/pipeline/entityruler.py:31-40](), [spacy/pipeline/attributeruler.py:51-56]()

## Component Registration System

### Factory Registration

The `@Language.factory` decorator registers component factories that create component instances. Factories receive the `nlp` object and component `name` as required arguments, plus optional configuration parameters [spacy/language.py:466-553]().

```mermaid
graph TB
    subgraph "Registration"
        [Decorator] --> [FactoryFunc]
        [FactoryFunc] --> [Registry]
    end
    
    subgraph "Metadata"
        [FactoryMeta] --- [DefaultConfig]
        [FactoryMeta] --- [Assigns]
        [FactoryMeta] --- [Requires]
    end
    
    subgraph "Storage"
        [Language._factory_meta]
        [registry.factories]
    end
    
    [FactoryFunc] --- [FactoryMeta]
    [FactoryMeta] --- [Language._factory_meta]
    [Registry] --- [registry.factories]
```

**Diagram: Component Factory Registration System**

The `@Language.factory` decorator performs the following operations:
1. Validates that factory function has `nlp` and `name` arguments [spacy/language.py:510-520]().
2. Creates a `FactoryMeta` object storing component metadata [spacy/language.py:532-540]().
3. Registers the factory in `registry.factories` with an internal name [spacy/language.py:542-544]().
4. Stores metadata in `Language._factory_meta` for retrieval [spacy/language.py:545]().

Sources: [spacy/language.py:466-553](), [spacy/language.py:154]()

### Component Registration

The `@Language.component` decorator provides a simplified registration path for stateless function components. It wraps the function in a factory that returns the function itself [spacy/language.py:556-622]().

```python
@Language.component("my_component")
def my_component(doc: Doc) -> Doc:
    # Modify doc
    return doc
```

Sources: [spacy/language.py:556-622]()

## Pipeline Management

### Adding Components

The `add_pipe` method is the primary interface for adding components to the pipeline. It creates a component instance from a factory and inserts it at the specified position [spacy/language.py:768-836]().

```mermaid
graph TB
    [nlp.add_pipe] --> [create_pipe]
    
    subgraph "Creation"
        [create_pipe] --> [registry.factories.get]
        [registry.factories.get] --> [registry.resolve]
        [registry.resolve] --> [ComponentInstance]
    end
    
    subgraph "Insertion"
        [nlp.add_pipe] --> [_get_pipe_index]
        [_get_pipe_index] --> [InsertAtIndex]
        [InsertAtIndex] --> [_link_components]
    end
```

**Diagram: add_pipe Component Creation and Insertion Flow**

The `add_pipe` method supports flexible positioning using `before`, `after`, `first`, or `last` [spacy/language.py:838-877]().

Sources: [spacy/language.py:768-877]()

### Batch Processing with nlp.pipe

For processing multiple texts efficiently, the `pipe` method batches documents and processes them through components that support batch processing [spacy/language.py:1042-1251]().

```mermaid
graph TB
    subgraph "Input Stream"
        [Texts] --> [Batching]
        [Batching] --> [DocBatches]
    end
    
    subgraph "Component Processing"
        [DocBatches] --> [HasPipeMethod]
        [HasPipeMethod] -- "Yes" --> [component.pipe]
        [HasPipeMethod] -- "No" --> [component.call]
    end
    
    subgraph "Output Stream"
        [ProcessedDocs] --> [IteratorDoc]
    end
```

**Diagram: Batch Processing with nlp.pipe**

Sources: [spacy/language.py:1042-1251](), [spacy/pipeline/pipe.pyx:36-54]()

## Built-in Components

spaCy provides several categories of built-in components, ranging from neural trainable pipes to rule-based logic.

### Trainable Components

| Component | Class | Model Architectures | Purpose |
|-----------|-------|---------------------|---------|
| `tok2vec` | `Tok2Vec` | `HashEmbedCNN`, `MultiHashEmbed` | Computes contextual token representations [spacy/pipeline/tok2vec.py:28-42]() |
| `tagger` | `Tagger` | `Tagger.v2` | Predicts coarse-grained POS tags [spacy/pipeline/tagger.pyx:48-52]() |
| `morphologizer` | `Morphologizer` | `Tagger.v2` | Predicts morphological features and POS [spacy/pipeline/morphologizer.pyx:71-84]() |
| `textcat` | `TextCategorizer` | `TextCatEnsemble`, `TextCatBOW` | Single-label text classification [spacy/pipeline/textcat.py:89-93]() |
| `spancat` | `SpanCategorizer` | `SpanCategorizer.v1` | Multi-label or multi-class span classification [spacy/pipeline/spancat.py:197-201]() |

### Rule-Based Components

| Component | Class | Primary Utility | Purpose |
|-----------|-------|-----------------|---------|
| `entity_ruler` | `EntityRuler` | `Matcher`, `PhraseMatcher` | Add spans to `Doc.ents` using rules [spacy/pipeline/entityruler.py:31-40]() |
| `attribute_ruler` | `AttributeRuler` | `Matcher` | Set token-level attributes via patterns [spacy/pipeline/attributeruler.py:51-56]() |

### Neural Model Bridge

The following diagram bridges the high-level component logic to the underlying Thinc model structures.

```mermaid
graph TD
    subgraph "Natural Language Space (Doc/Pipe)"
        [Tok2VecPipe]
        [TaggerPipe]
        [TextCatPipe]
        [SpanCatPipe]
    end

    subgraph "Code Entity Space (Thinc Models)"
        [MultiHashEmbed.v2]
        [MaxoutWindowEncoder.v2]
        [TaggerModel]
        [Tok2VecListener]
        [SpanCategorizer.v1]
    end

    [Tok2VecPipe] --> [MultiHashEmbed.v2]
    [Tok2VecPipe] --> [MaxoutWindowEncoder.v2]
    [TaggerPipe] --> [TaggerModel]
    [TaggerModel] --> [Tok2VecListener]
    [SpanCatPipe] --> [SpanCategorizer.v1]
    [Tok2VecListener] -.-> [Tok2VecPipe]
```

**Diagram: Bridge between Pipeline Components and Thinc Models**

Sources: [spacy/pipeline/tok2vec.py:28-42](), [spacy/pipeline/tagger.pyx:48-52](), [spacy/pipeline/textcat.py:16-43](), [spacy/pipeline/morphologizer.pyx:27-47](), [spacy/pipeline/spancat.py:19-44]()

## Component Lifecycle

### Initialization and Training
Trainable components must be initialized to infer model dimensions and set up labels. This is done via `nlp.initialize()` [spacy/language.py:1344-1476](). During training, components implement `update` to calculate gradients and update weights [spacy/pipeline/tagger.pyx:150-181](), [spacy/pipeline/textcat.py:182-217]().

### Serialization
Components implement `to_disk` and `from_disk` to save and load their state, including model weights and configuration [spacy/language.py:1948-2120](). Non-trainable components like `EntityRuler` also implement these to persist patterns [spacy/pipeline/entityruler.py:16]().

Sources: [spacy/language.py:1344-2120](), [spacy/pipeline/tagger.pyx:150-181](), [spacy/pipeline/textcat.py:182-217](), [spacy/pipeline/entityruler.py:16](), [spacy/pipeline/spancat.py:15-17]()

---

