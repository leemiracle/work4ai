<!-- source: DeepWiki mcp.deepwiki.com · repo vibrantlabsai/ragas · page 7 Testset Generation · fetched 2026-11-13 -->

# Testset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/extra/components/choose_evaluator_llm.md](docs/extra/components/choose_evaluator_llm.md)
- [docs/extra/components/choose_generator_llm.md](docs/extra/components/choose_generator_llm.md)
- [docs/getstarted/rag_testset_generation.md](docs/getstarted/rag_testset_generation.md)
- [docs/howtos/customizations/testgenerator/prechunked_data.md](docs/howtos/customizations/testgenerator/prechunked_data.md)
- [docs/howtos/integrations/_llamaindex.md](docs/howtos/integrations/_llamaindex.md)
- [docs/howtos/integrations/llamaindex.ipynb](docs/howtos/integrations/llamaindex.ipynb)
- [docs/howtos/observability.md](docs/howtos/observability.md)
- [src/ragas/integrations/llama_index.py](src/ragas/integrations/llama_index.py)
- [src/ragas/testset/persona.py](src/ragas/testset/persona.py)
- [src/ragas/testset/synthesizers/generate.py](src/ragas/testset/synthesizers/generate.py)
- [src/ragas/testset/transforms/__init__.py](src/ragas/testset/transforms/__init__.py)
- [src/ragas/testset/transforms/default.py](src/ragas/testset/transforms/default.py)
- [src/ragas/testset/transforms/filters.py](src/ragas/testset/transforms/filters.py)
- [tests/unit/test_prechunked_generation.py](tests/unit/test_prechunked_generation.py)

</details>



This page provides an overview of the synthetic testset generation system in Ragas, covering how source documents are processed into a `KnowledgeGraph`, how that graph is transformed and enriched, and how query synthesizers turn graph nodes into `Testset` samples.

For the detailed internals of individual subsystems, see:
- [7.1 — TestsetGenerator Architecture](#7.1) for the `TestsetGenerator` class and its entry points
- [7.2 — Knowledge Graphs and Transformations](#7.2) for `KnowledgeGraph`, `Node`, and the transforms pipeline
- [7.3 — Query Synthesizers](#7.3) for `SingleHopSpecificQuerySynthesizer`, `MultiHopSpecificQuerySynthesizer`, `MultiHopAbstractQuerySynthesizer`, and query distribution
- [7.4 — Persona and Scenario Generation](#7.4) for the `Persona` class and `generate_personas_from_kg()`

---

## Purpose

The testset generation subsystem creates synthetic evaluation datasets from raw documents without manual labeling. Given a corpus of documents and an LLM with an embedding model, it:

1. Ingests documents and converts them to `KnowledgeGraph` nodes
2. Runs a configurable pipeline of transforms to enrich the graph (summarization, NER, embedding, relationship building)
3. Generates `Persona` objects that characterize the types of users likely to query the content
4. Draws scenarios from the graph according to a `QueryDistribution`
5. Synthesizes `(user_input, reference_contexts, reference)` samples for each scenario

The output is a `Testset` object that can be converted to an `EvaluationDataset` for use with the core evaluation system (see [2 — Core Evaluation System](#2)).

---

## System Overview

**End-to-end data flow from documents to testset:**

```mermaid
flowchart TD
    A["Raw Documents\n(LangChain / LlamaIndex)"] --> B["Convert to Node objects\n(NodeType.DOCUMENT or NodeType.CHUNK)"]
    B --> C["KnowledgeGraph\n(nodes + relationships)"]
    C --> D["apply_transforms()\ndefault_transforms() or\ndefault_transforms_for_prechunked()"]
    D --> E["Enriched KnowledgeGraph\n(summaries, NER, themes,\nembeddings, similarity edges)"]
    E --> F["generate_personas_from_kg()\nPersona list"]
    E --> G["QueryDistribution\n(synthesizer, weight) pairs"]
    F --> H["generate_scenarios()\nper synthesizer"]
    G --> H
    H --> I["generate_sample()\nper scenario"]
    I --> J["Testset\n(TestsetSample list)"]
    J --> K["EvaluationDataset\nvia to_evaluation_dataset()"]
```

Sources: [src/ragas/testset/synthesizers/generate.py:1-627]()

---

## Key Components

The following table maps each major component to its primary code location.

| Component | Class / Function | Location |
|---|---|---|
| Main orchestrator | `TestsetGenerator` | `src/ragas/testset/synthesizers/generate.py` |
| Graph data model | `KnowledgeGraph`, `Node`, `NodeType` | `src/ragas/testset/graph.py` |
| Default transforms (full docs) | `default_transforms()` | `src/ragas/testset/transforms/default.py` |
| Default transforms (pre-chunked) | `default_transforms_for_prechunked()` | `src/ragas/testset/transforms/default.py` |
| Transform engine | `apply_transforms()`, `Parallel`, `Transforms` | `src/ragas/testset/transforms/engine.py` |
| Persona generation | `Persona`, `generate_personas_from_kg()` | `src/ragas/testset/persona.py` |
| Default query distribution | `default_query_distribution()` | `src/ragas/testset/synthesizers/__init__.py` |
| Output schema | `Testset`, `TestsetSample` | `src/ragas/testset/synthesizers/testset_schema.py` |

Sources: [src/ragas/testset/synthesizers/generate.py:1-50](), [src/ragas/testset/transforms/__init__.py:1-56](), [src/ragas/testset/persona.py:1-30]()

---

## Entry Points

`TestsetGenerator` exposes four public entry points, depending on how documents are provided.

**Entry point decision tree:**

```mermaid
flowchart TD
    Q["How are your documents structured?"] --> A["LangChain Document objects\n(raw, unChunked)"]
    Q --> B["LlamaIndex Document objects\n(raw, unchunked)"]
    Q --> C["Pre-chunked content\n(Document or str list)"]
    Q --> D["KnowledgeGraph already built"]

    A --> E["generate_with_langchain_docs()"]
    B --> F["generate_with_llamaindex_docs()"]
    C --> G["generate_with_chunks()"]
    D --> H["generate()"]

    E --> H
    F --> H
    G --> H
```

Sources: [src/ragas/testset/synthesizers/generate.py:114-412]()

### Method Signatures Summary

| Method | Input node type | Splitting step | Notes |
|---|---|---|---|
| `generate_with_langchain_docs()` | `LCDocument` list | Yes (via `default_transforms`) | Wraps to `NodeType.DOCUMENT` |
| `generate_with_llamaindex_docs()` | `LlamaIndexDocument` list | Yes (via `default_transforms`) | Wraps to `NodeType.DOCUMENT` |
| `generate_with_chunks()` | `LCDocument` or `str` list | No | Wraps to `NodeType.CHUNK`; uses `default_transforms_for_prechunked` |
| `generate()` | (uses existing `knowledge_graph`) | No | Core method; all others delegate here |

---

## Construction: `from_langchain` and `from_llama_index`

`TestsetGenerator` is a `@dataclass`. It can be instantiated directly or via class methods that wrap framework-specific LLM/embedding objects.

```mermaid
classDiagram
    class TestsetGenerator {
        +llm: BaseRagasLLM
        +embedding_model: BaseRagasEmbeddings
        +knowledge_graph: KnowledgeGraph
        +persona_list: Optional[List[Persona]]
        +llm_context: Optional[str]
        +from_langchain(llm, embedding_model) TestsetGenerator
        +from_llama_index(llm, embedding_model) TestsetGenerator
        +generate_with_langchain_docs(documents, testset_size, ...) Testset
        +generate_with_llamaindex_docs(documents, testset_size, ...) Testset
        +generate_with_chunks(chunks, testset_size, ...) Testset
        +generate(testset_size, query_distribution, ...) Testset
    }

    class KnowledgeGraph {
        +nodes: List[Node]
        +save(path)
        +load(path) KnowledgeGraph
    }

    class Persona {
        +name: str
        +role_description: str
    }

    TestsetGenerator --> KnowledgeGraph
    TestsetGenerator --> Persona
```

- `from_langchain()` wraps its arguments with `LangchainLLMWrapper` and `LangchainEmbeddingsWrapper` [src/ragas/testset/synthesizers/generate.py:76-93]()
- `from_llama_index()` wraps with `LlamaIndexLLMWrapper` and `LlamaIndexEmbeddingsWrapper` [src/ragas/testset/synthesizers/generate.py:95-112]()

Sources: [src/ragas/testset/synthesizers/generate.py:54-112]()

---

## Phase 1: KnowledgeGraph Construction and Transforms

Each document ingestion method converts source documents to `Node` objects and loads them into a fresh `KnowledgeGraph`. It then calls `apply_transforms()` to enrich it.

**Transform pipeline for standard documents (`default_transforms`):**

```mermaid
flowchart LR
    subgraph "Sequential steps (long docs)"
        S1["HeadlinesExtractor\n(NodeType.DOCUMENT)"]
        S2["HeadlineSplitter\n→ NodeType.CHUNK"]
        S3["SummaryExtractor\n(DOCUMENT nodes)"]
        S4["CustomNodeFilter\n(CHUNK nodes)"]
        S5["Parallel:\nEmbeddingExtractor\nThemesExtractor\nNERExtractor"]
        S6["Parallel:\nCosineSimilarityBuilder\nOverlapScoreBuilder"]
        S1 --> S2 --> S3 --> S4 --> S5 --> S6
    end
```

**Transform pipeline for pre-chunked documents (`default_transforms_for_prechunked`):**

```mermaid
flowchart LR
    subgraph "Sequential steps (pre-chunked)"
        P1["SummaryExtractor\n(CHUNK nodes)"]
        P2["CustomNodeFilter\n(CHUNK nodes)"]
        P3["Parallel:\nEmbeddingExtractor\nThemesExtractor\nNERExtractor"]
        P4["Parallel:\nCosineSimilarityBuilder\nOverlapScoreBuilder"]
        P1 --> P2 --> P3 --> P4
    end
```

The distinction between the two pipelines is that `default_transforms_for_prechunked` omits headline extraction and splitting since data is already chunked. [src/ragas/testset/transforms/default.py:170-212]()

The document length distribution (measured in tokens) determines which branch of `default_transforms` runs:
- If ≥ 25% of documents have > 500 tokens → full pipeline with headline splitting
- If ≥ 25% of documents have 101–500 tokens → shorter pipeline without splitting
- Shorter documents raise a `ValueError` [src/ragas/testset/transforms/default.py:80-165]()

Sources: [src/ragas/testset/transforms/default.py:1-213](), [src/ragas/testset/transforms/__init__.py:1-56]()

---

## Phase 2: Persona Generation

After the graph is built, `generate()` calls `generate_personas_from_kg()` to derive `Persona` objects from document summaries.

The algorithm:
1. Filters nodes that have `summary_embedding` (documents and chunks)
2. Computes a cosine similarity matrix over their embeddings
3. Groups similar nodes (threshold = 0.75) and picks a representative summary per group
4. Calls the `PersonaGenerationPrompt` (a `PydanticPrompt`) via the LLM for each cluster
5. Returns up to `num_personas` (default: 3) `Persona` objects

[src/ragas/testset/persona.py:61-150]()

Each `Persona` has two fields:
- `name: str` — a descriptive role name (e.g. `"Digital Marketing Specialist"`)
- `role_description: str` — a one-sentence description of who this person is

Sources: [src/ragas/testset/persona.py:1-150]()

---

## Phase 3: Scenario and Sample Generation

The `generate()` method uses an `Executor` (see [2.2 — Executor and Parallelization](#2.2)) to run scenario and sample generation concurrently.

**Execution flow inside `generate()`:**

```mermaid
sequenceDiagram
    participant G as "generate()"
    participant E1 as "Executor\n(Generating Scenarios)"
    participant S as "synthesizer.generate_scenarios()"
    participant E2 as "Executor\n(Generating Samples)"
    participant SS as "synthesizer.generate_sample()"
    participant T as "Testset"

    G->>G: "calculate_split_values(query_distribution, testset_size)"
    G->>E1: "submit generate_scenarios() per synthesizer"
    E1->>S: "run async"
    S-->>E1: "List[BaseScenario]"
    E1-->>G: "scenario_sample_list"
    G->>E2: "submit generate_sample() per scenario"
    E2->>SS: "run async"
    SS-->>E2: "SingleTurnSample"
    E2-->>G: "eval_samples"
    G->>T: "build Testset(samples=[TestsetSample(...)])"
```

Sources: [src/ragas/testset/synthesizers/generate.py:414-626]()

### QueryDistribution

`QueryDistribution` is a `List[Tuple[BaseSynthesizer, float]]`. Each tuple pairs a synthesizer with its sampling probability (weights must sum to 1).

The default distribution produced by `default_query_distribution()`:

| Synthesizer | Default Weight |
|---|---|
| `SingleHopSpecificQuerySynthesizer` | 0.5 |
| `MultiHopAbstractQuerySynthesizer` | 0.25 |
| `MultiHopSpecificQuerySynthesizer` | 0.25 |

Sources: [docs/getstarted/rag_testset_generation.md:148-162]()

---

## Output: `Testset` and `TestsetSample`

`Testset` wraps a list of `TestsetSample` objects. Each `TestsetSample` contains an `eval_sample` (a `SingleTurnSample`) and a `synthesizer_name` string.

When exported via `to_pandas()`, a testset produces columns like:

| Column | Description |
|---|---|
| `user_input` | The generated question |
| `reference_contexts` | Source chunks used to derive the answer |
| `reference` | The ground-truth reference answer |
| `synthesizer_name` | Which synthesizer produced this row |

Convert to `EvaluationDataset` for use with `evaluate()`:

```python
eval_dataset = testset.to_evaluation_dataset()
```

The `Testset` also exposes `to_csv()`, `to_jsonl()`, and `to_pandas()` — the same methods as other `RagasDataset` subclasses (see [3.3 — Data Serialization and Formats](#3.3)).

Sources: [src/ragas/testset/synthesizers/generate.py:607-626](), [docs/getstarted/rag_testset_generation.md:51-57]()

---

## Saving and Reusing the KnowledgeGraph

The enriched `KnowledgeGraph` can be saved and reloaded to avoid re-running transforms on the same document set:

```python
kg.save("knowledge_graph.json")
loaded_kg = KnowledgeGraph.load("knowledge_graph.json")

generator = TestsetGenerator(llm=llm, embedding_model=embeddings, knowledge_graph=loaded_kg)
testset = generator.generate(testset_size=10, query_distribution=query_distribution)
```

After `apply_transforms()` runs, the graph typically has significantly more nodes (chunks) and relationships than the raw document count.

Sources: [docs/getstarted/rag_testset_generation.md:122-134]()

---

## Framework Integrations

`TestsetGenerator` supports both LangChain and LlamaIndex document objects natively.

| Framework | Constructor | Document method |
|---|---|---|
| LangChain | `TestsetGenerator.from_langchain(llm, embeddings)` | `generate_with_langchain_docs(docs, size)` |
| LlamaIndex | `TestsetGenerator.from_llama_index(llm, embeddings)` | `generate_with_llamaindex_docs(docs, size)` |
| Pre-chunked | `TestsetGenerator(llm=..., embedding_model=...)` | `generate_with_chunks(chunks, size)` |

For detailed LlamaIndex integration, see [8.2 — LlamaIndex Integration](#8.2).

Sources: [src/ragas/testset/synthesizers/generate.py:76-113](), [docs/howtos/integrations/_llamaindex.md:1-50]()

---

## Analytics

Each call to `generate()` tracks a `TestsetGenerationEvent` via the `track()` function, recording synthesizer names, their probabilities, and the total number of rows. This can be disabled by setting the `RAGAS_DO_NOT_TRACK` environment variable (see [9.4 — Analytics and Usage Tracking](#9.4)).

Sources: [src/ragas/testset/synthesizers/generate.py:614-626]()

---

