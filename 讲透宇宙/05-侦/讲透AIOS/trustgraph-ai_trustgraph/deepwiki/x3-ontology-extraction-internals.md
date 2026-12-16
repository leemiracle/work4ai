<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · extra page Ontology Extraction Internals · fetched 2026-11-16 -->

# Ontology Extraction Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tech-specs/jsonl-prompt-output.md](docs/tech-specs/jsonl-prompt-output.md)
- [docs/tech-specs/ontology-extract-phase-2.md](docs/tech-specs/ontology-extract-phase-2.md)
- [docs/tech-specs/ontology.md](docs/tech-specs/ontology.md)
- [ontology-prompt.md](ontology-prompt.md)
- [tests/unit/test_extract/test_ontology/README.md](tests/unit/test_extract/test_ontology/README.md)
- [tests/unit/test_extract/test_ontology/__init__.py](tests/unit/test_extract/test_ontology/__init__.py)
- [tests/unit/test_extract/test_ontology/test_embedding_and_similarity.py](tests/unit/test_extract/test_ontology/test_embedding_and_similarity.py)
- [tests/unit/test_extract/test_ontology/test_entity_contexts.py](tests/unit/test_extract/test_ontology/test_entity_contexts.py)
- [tests/unit/test_extract/test_ontology/test_entity_normalizer.py](tests/unit/test_extract/test_ontology/test_entity_normalizer.py)
- [tests/unit/test_extract/test_ontology/test_ontology_loading.py](tests/unit/test_extract/test_ontology/test_ontology_loading.py)
- [tests/unit/test_extract/test_ontology/test_ontology_selector.py](tests/unit/test_extract/test_ontology/test_ontology_selector.py)
- [tests/unit/test_extract/test_ontology/test_ontology_triples.py](tests/unit/test_extract/test_ontology/test_ontology_triples.py)
- [tests/unit/test_extract/test_ontology/test_prompt_and_extraction.py](tests/unit/test_extract/test_ontology/test_prompt_and_extraction.py)
- [tests/unit/test_extract/test_ontology/test_text_processing.py](tests/unit/test_extract/test_ontology/test_text_processing.py)
- [tests/unit/test_extract/test_ontology/test_uri_expansion.py](tests/unit/test_extract/test_ontology/test_uri_expansion.py)
- [trustgraph-base/trustgraph/rdf.py](trustgraph-base/trustgraph/rdf.py)
- [trustgraph-flow/trustgraph/extract/kg/ontology/__init__.py](trustgraph-flow/trustgraph/extract/kg/ontology/__init__.py)
- [trustgraph-flow/trustgraph/extract/kg/ontology/entity_normalizer.py](trustgraph-flow/trustgraph/extract/kg/ontology/entity_normalizer.py)
- [trustgraph-flow/trustgraph/extract/kg/ontology/ontology_loader.py](trustgraph-flow/trustgraph/extract/kg/ontology/ontology_loader.py)
- [trustgraph-flow/trustgraph/extract/kg/ontology/run.py](trustgraph-flow/trustgraph/extract/kg/ontology/run.py)
- [trustgraph-flow/trustgraph/extract/kg/ontology/simplified_parser.py](trustgraph-flow/trustgraph/extract/kg/ontology/simplified_parser.py)
- [trustgraph-flow/trustgraph/extract/kg/ontology/text_processor.py](trustgraph-flow/trustgraph/extract/kg/ontology/text_processor.py)

</details>



This page details the OntoRAG extraction internals within TrustGraph. It covers the complete pipeline responsible for transforming unstructured text into structured, ontology-aligned semantic triples, including the ontology loader/embedder/selector, entity normalizer, simplified JSONL parser, triple validation converter, and text processor.

---

## 1. Introduction and Scope

OntoRAG extraction converts unstructured or semi-structured text chunks into linked data triples adhering to predefined ontology subsets. The pipeline involves:
- Loading and subsetting ontologies (`ontology_loader.py`)
- Generating text representations and vector embeddings for semantic matching (`ontology_embedder.py`, `vector_store.py`)
- Segmenting text into sentences and phrases (`text_processor.py`)
- Normalizing entity names and types into collision-free URIs (`entity_normalizer.py`)
- Constructing LLM prompts with ontology constraints (`extract.py`)
- Parsing truncation-resilient JSONL responses (`simplified_parser.py`)
- Validating triples and expanding URIs against the ontology subset

Sources: `trustgraph-flow/trustgraph/extract/kg/ontology/entity_normalizer.py:1-174`, `trustgraph-flow/trustgraph/extract/kg/ontology/simplified_parser.py:1-217`, `trustgraph-flow/trustgraph/extract/kg/ontology/text_processor.py:1-209`

---

## 2. Ontology Loader, Embedder, and Selector

The ontology loading and embedding subsystem bridges natural language queries and text chunks with formal OWL/RDFS ontologies.

### Key Components

- **`OntologySubset`**: Data container holding selected classes, object properties, datatype properties, and metadata [tests/unit/test_extract/test_ontology/test_prompt_and_extraction.py:30-92]().
- **`OntologyEmbedder`**: Converts ontology classes and properties into descriptive text representations and embeds them using an embedding service for vector-based retrieval [tests/unit/test_extract/test_ontology/test_embedding_and_similarity.py:11-50]().
- **`OntologySelector`**: Prunes and merges ontology subsets dynamically based on input context or relevance scoring.

Sources: `tests/unit/test_extract/test_ontology/test_prompt_and_extraction.py:28-92`, `tests/unit/test_extract/test_ontology/test_embedding_and_similarity.py:11-76`, `tests/unit/test_extract/test_ontology/test_ontology_selector.py:150-195`

---

## 3. Entity Normalizer

To prevent identifier collisions and ensure consistency across extraction passes, entities are passed through `trustgraph-flow/trustgraph/extract/kg/ontology/entity_normalizer.py`.

### Core Functions & Classes

- `normalize_entity_name(entity_name: str) -> str`: Converts natural language names to lowercase, replaces spaces/underscores with hyphens, strips invalid punctuation, and preserves Unicode characters (such as CJK) using Unicode-aware regex `\w` [trustgraph-flow/trustgraph/extract/kg/ontology/entity_normalizer.py:11-38]().
- `normalize_type_identifier(type_id: str) -> str`: Normalizes ontology types, handling slashes, colons, and spaces [trustgraph-flow/trustgraph/extract/kg/ontology/entity_normalizer.py:41-69]().
- `build_entity_uri(entity_name: str, entity_type: str, ontology_id: str, base_uri: str) -> str`: Combines type and name parts into a unique URI: `https://trustgraph.ai/{ontology_id}/{type_part}-{name_part}` [trustgraph-flow/trustgraph/extract/kg/ontology/entity_normalizer.py:72-111]().
- `EntityRegistry`: Maintains a registry mapping `(entity_name, entity_type)` tuples to stable URIs across an extraction session [trustgraph-flow/trustgraph/extract/kg/ontology/entity_normalizer.py:113-173]().

Sources: `trustgraph-flow/trustgraph/extract/kg/ontology/entity_normalizer.py:1-174`, `tests/unit/test_extract/test_ontology/test_entity_normalizer.py:1-80`

---

## 4. Simplified JSONL Parser

To overcome JSON array truncation issues when LLMs hit output token limits, TrustGraph supports a line-delimited JSON (JSONL) format (`trustgraph-flow/trustgraph/extract/kg/ontology/simplified_parser.py`).

### Data Structures & Parser Functions

- **Dataclasses**: `Entity`, `Relationship`, `Attribute`, and `ExtractionResult` encapsulate parsed elements [trustgraph-flow/trustgraph/extract/kg/ontology/simplified_parser.py:15-47]().
- `parse_extraction_response(response: Any) -> Optional[ExtractionResult]`: Handles string JSON decoding, JSONL lists, and legacy nested dict formats [trustgraph-flow/trustgraph/extract/kg/ontology/simplified_parser.py:49-91]().
- `parse_jsonl_format(data: List[Dict[str, Any]]) -> ExtractionResult`: Iterates over lines, inspecting the `type` discriminator field (`entity`, `relationship`, `attribute`) [trustgraph-flow/trustgraph/extract/kg/ontology/simplified_parser.py:94-147]().

Sources: `trustgraph-flow/trustgraph/extract/kg/ontology/simplified_parser.py:1-217`, `docs/tech-specs/jsonl-prompt-output.md:1-199`

---

## 5. Triple Converter, Validation, and Text Processor

### Triple Validation & Context Building

Extracted triples are validated against ontology constraints (`rdf:type` matching declared classes, valid object/datatype properties). Additionally, entity contexts (`EntityContext`) are built from `rdfs:label` and `skos:definition` triples to support downstream vector embedding [tests/unit/test_extract/test_ontology/test_entity_contexts.py:21-165]().

### Text Processor

`trustgraph-flow/trustgraph/extract/kg/ontology/text_processor.py` splits text chunks into granular units:
- `SentenceSplitter`: Uses NLTK tokenizers (`punkt_tab` with fallback to `punkt`) [trustgraph-flow/trustgraph/extract/kg/ontology/text_processor.py:58-82]()
- `PhraseExtractor`: Extracts noun and verb phrases using POS tagging [trustgraph-flow/trustgraph/extract/kg/ontology/text_processor.py:85-148]()
- `TextProcessor`: Coordinates chunk processing into `TextSegment` objects [trustgraph-flow/trustgraph/extract/kg/ontology/text_processor.py:150-197]()

Sources: `trustgraph-flow/trustgraph/extract/kg/ontology/text_processor.py:1-209`, `tests/unit/test_extract/test_ontology/test_entity_contexts.py:21-165`, `tests/unit/test_extract/test_ontology/test_ontology_triples.py:85-162`

---

## 6. Architecture & Data Flow

Title: OntoRAG Extraction Data Pipeline

```mermaid
flowchart TD
  NL["NaturalLanguageText"] --> TP["TextProcessor.process_chunk"]
  TP --> TS["TextSegmentList"]
  OS["OntologyLoader"] --> OSUB["OntologySubset"]
  OSUB --> PB["Processor.build_extraction_variables"]
  TS --> PB
  PB --> LLM["LlmService.generate_content"]
  LLM --> PAR["parse_extraction_response"]
  PAR --> ER["ExtractionResult"]
  ER --> VAL["Processor.validate_triple"]
  VAL --> EN["EntityRegistry.get_or_create_uri"]
  EN --> TRIPLES["TripleObjects"]

  subgraph CodeEntitySpace ["Code Entity Space"]
    TP
    OS
    OSUB
    PB
    PAR
    VAL
    EN
  end
```

Sources: `trustgraph-flow/trustgraph/extract/kg/ontology/text_processor.py:150-197`, `trustgraph-flow/trustgraph/extract/kg/ontology/simplified_parser.py:49-91`, `trustgraph-flow/trustgraph/extract/kg/ontology/entity_normalizer.py:113-174`

---

## 7. Natural Language to Code Entity Mapping

Title: Component Class Relationships and Code Mapping

```mermaid
classDiagram
  class TextProcessor {
    +SentenceSplitter sentence_splitter
    +PhraseExtractor phrase_extractor
    +process_chunk(chunk_text: str) List[TextSegment]
  }

  class OntologyLoader {
    +load_ontology(path: str) Ontology
  }

  class OntologyEmbedder {
    +EmbeddingService embedding_service
    +_create_text_representation()
  }

  class EntityRegistry {
    +dict _registry
    +get_or_create_uri(entity_name: str, entity_type: str) str
  }

  class SimplifiedParser {
    +parse_extraction_response(response: Any) ExtractionResult
    +parse_jsonl_format(data: List) ExtractionResult
  }

  class Processor {
    +build_extraction_variables(chunk: str, subset: OntologySubset)
    +build_entity_contexts(triples: List[Triple])
    +build_ontology_triples(subset: OntologySubset)
  }

  TextProcessor --> TextSegment
  OntologyLoader --> OntologySubset
  OntologyEmbedder --> OntologySubset
  Processor --> EntityRegistry
  Processor --> SimplifiedParser
```

Sources: `trustgraph-flow/trustgraph/extract/kg/ontology/entity_normalizer.py:113-174`, `trustgraph-flow/trustgraph/extract/kg/ontology/simplified_parser.py:49-147`, `trustgraph-flow/trustgraph/extract/kg/ontology/text_processor.py:150-197`

---

