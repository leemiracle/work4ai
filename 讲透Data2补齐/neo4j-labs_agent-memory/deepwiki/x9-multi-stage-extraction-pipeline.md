<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · extra page Multi-Stage Extraction Pipeline · fetched 2026-11-22 -->

# Multi-Stage Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/domain-schemas/news_articles.py](examples/domain-schemas/news_articles.py)
- [examples/domain-schemas/podcast_transcripts.py](examples/domain-schemas/podcast_transcripts.py)
- [examples/domain-schemas/poleo_investigations.py](examples/domain-schemas/poleo_investigations.py)
- [examples/domain-schemas/scientific_papers.py](examples/domain-schemas/scientific_papers.py)
- [src/neo4j_agent_memory/cli/main.py](src/neo4j_agent_memory/cli/main.py)
- [src/neo4j_agent_memory/embeddings/__init__.py](src/neo4j_agent_memory/embeddings/__init__.py)
- [src/neo4j_agent_memory/extraction/__init__.py](src/neo4j_agent_memory/extraction/__init__.py)
- [src/neo4j_agent_memory/extraction/base.py](src/neo4j_agent_memory/extraction/base.py)
- [src/neo4j_agent_memory/extraction/gliner_extractor.py](src/neo4j_agent_memory/extraction/gliner_extractor.py)
- [src/neo4j_agent_memory/extraction/llm_extractor.py](src/neo4j_agent_memory/extraction/llm_extractor.py)
- [src/neo4j_agent_memory/extraction/pipeline.py](src/neo4j_agent_memory/extraction/pipeline.py)
- [src/neo4j_agent_memory/extraction/streaming.py](src/neo4j_agent_memory/extraction/streaming.py)
- [src/neo4j_agent_memory/observability/base.py](src/neo4j_agent_memory/observability/base.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_mcp_server_integration.py](tests/integration/test_mcp_server_integration.py)
- [tests/integration/test_poleo_integration.py](tests/integration/test_poleo_integration.py)
- [tests/unit/embeddings/test_bedrock.py](tests/unit/embeddings/test_bedrock.py)
- [tests/unit/mcp/test_mcp_cli.py](tests/unit/mcp/test_mcp_cli.py)
- [tests/unit/mcp/test_mcp_tools.py](tests/unit/mcp/test_mcp_tools.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)
- [tests/unit/test_entity_deduplication.py](tests/unit/test_entity_deduplication.py)

</details>



## Purpose and Scope

This document describes the multi-stage entity extraction pipeline that combines three complementary extraction techniques to achieve optimal accuracy while managing cost and latency. The pipeline uses a cascade architecture where spaCy provides fast baseline extraction, GLiNER adds zero-shot domain-specific extraction, and LLM fallback handles complex cases that earlier stages miss.

This page covers:
- The three-stage extraction architecture (spaCy → GLiNER → LLM)
- Merge strategies for combining results from multiple extractors
- Configuration options and pipeline customization
- Domain schemas for GLiNER
- Batch and streaming extraction modes
- Relationship extraction with GLiREL

For entity resolution and deduplication after extraction, see [Entity Resolution and Deduplication](#3.3.2). For background enrichment of extracted entities, see [Entity Enrichment and Geocoding](#3.3.3).

---

## Pipeline Architecture Overview

The extraction pipeline implements a three-stage cascade that balances speed, accuracy, and cost. Each stage has different characteristics and is optimized for specific use cases.

### Extraction Data Flow

```mermaid
graph TB
    Input["Input Text"]
    
    subgraph Stage1["Stage 1: spaCy NER"]
        SpacyExtractor["SpacyEntityExtractor"]
        SpacyModel["en_core_web_sm"]
        SpacyOutput["Fast extraction<br/>PERSON, ORG, GPE, DATE"]
        
        SpacyExtractor --> SpacyModel
        SpacyModel --> SpacyOutput
    end
    
    subgraph Stage2["Stage 2: GLiNER"]
        GLiNERExtractor["GLiNEREntityExtractor"]
        GLiNERModel["gliner_medium-v2.5"]
        DomainSchema["DomainSchema<br/>podcast, news, scientific, etc."]
        GLiNEROutput["Zero-shot extraction<br/>Custom types + descriptions"]
        
        GLiNERExtractor --> GLiNERModel
        GLiNERExtractor --> DomainSchema
        GLiNERModel --> GLiNEROutput
    end
    
    subgraph Stage3["Stage 3: LLM Fallback"]
        LLMExtractor["LLMEntityExtractor"]
        LLMModel["gpt-4o-mini"]
        LLMOutput["High accuracy<br/>Context-aware"]
        
        LLMExtractor --> LLMModel
        LLMModel --> LLMOutput
    end
    
    subgraph Merge["Merge Stage"]
        MergeStrategy["MergeStrategy<br/>confidence | union | intersection<br/>cascade | first_success"]
        FilterStopwords["is_valid_entity_name<br/>~200 excluded terms"]
        ValidateTypes["Validate Entity Types"]
        
        MergeStrategy --> FilterStopwords
        FilterStopwords --> ValidateTypes
    end
    
    Input --> Stage1
    SpacyOutput --> Stage2
    GLiNEROutput --> Stage3
    LLMOutput --> Merge
    ValidateTypes --> Output["ExtractionResult<br/>entities + relations"]
    
    FallbackEmpty["fallback_on_empty=True"]
    FallbackEmpty -.-> Stage2
    FallbackEmpty -.-> Stage3
```

**Sources:** [src/neo4j_agent_memory/extraction/pipeline.py:15-80](), [src/neo4j_agent_memory/extraction/base.py:233-264](), [src/neo4j_agent_memory/extraction/gliner_extractor.py:66-79]()

---

## Stage 1: spaCy Statistical NER

The first stage uses spaCy's pre-trained statistical models for fast, free entity extraction. This stage is optimized for common entity types and provides baseline coverage.

**Key Characteristics:**
- **Speed:** ~5ms per text segment
- **Cost:** Free (runs locally)
- **Types:** PERSON, ORG (organization), GPE (geopolitical entity), DATE, MONEY, etc.
- **Confidence:** Fixed confidence score (default 0.85)

**Implementation:**

The `SpacyEntityExtractor` class wraps spaCy's NLP pipeline. It is often the first component added to an `ExtractionPipeline` [src/neo4j_agent_memory/extraction/pipeline.py:35-42]().

| Component | Description |
|-----------|-------------|
| `SpacyEntityExtractor` | Main extractor implementation |
| `spacy_model` | Model selection (default: `en_core_web_sm`) |
| `spacy_confidence` | Default confidence score applied to all spaCy results |

**Entity Type Mapping:**

spaCy labels are mapped to the standard POLE+O types used by the library [src/neo4j_agent_memory/extraction/base.py:267-289]().

**Sources:** [src/neo4j_agent_memory/extraction/pipeline.py:35-42](), [src/neo4j_agent_memory/extraction/base.py:267-289]()

---

## Stage 2: GLiNER Zero-Shot NER

The second stage uses GLiNER2 (Generalist and Lightweight Named Entity Recognition), a transformer-based model that performs zero-shot extraction using entity type descriptions.

**Key Characteristics:**
- **Speed:** ~50ms per text segment
- **Cost:** Free (runs locally)
- **Types:** Arbitrary types with natural language descriptions via `DomainSchema` [src/neo4j_agent_memory/extraction/gliner_extractor.py:66-79]()
- **Confidence:** Per-entity confidence scores from the model

### GLiNER Component Architecture

```mermaid
graph LR
    Input["Text Input"]
    
    subgraph GLiNER_Entity_Space["GLiNEREntityExtractor"]
        LoadModel["DEFAULT_GLINER2_MODEL<br/>gliner_medium-v2.5"]
        LoadSchema["DomainSchema<br/>name, entity_types, relation_types"]
        RunInference["gliner.predict_entities"]
        ApplyThreshold["ExtractionResult<br/>confidence filter"]
    end
    
    Output["ExtractedEntity[]"]
    
    Input --> LoadModel
    LoadModel --> LoadSchema
    LoadSchema --> RunInference
    RunInference --> ApplyThreshold
    ApplyThreshold --> Output
```

**Configuration Options:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `gliner_model` | `gliner-community/gliner_medium-v2.5` | Default GLiNER2 model [src/neo4j_agent_memory/extraction/gliner_extractor.py:57]() |
| `gliner_threshold` | `0.5` | Minimum confidence to include entity |
| `gliner_schema` | `None` | Domain schema name (e.g., "podcast", "medical") |

**Sources:** [src/neo4j_agent_memory/extraction/gliner_extractor.py:57-178](), [src/neo4j_agent_memory/extraction/gliner_extractor.py:66-79]()

---

## Stage 3: LLM Fallback Extraction

The third stage uses a Large Language Model for high-accuracy extraction when earlier stages are insufficient. This provides the best accuracy but has higher latency and cost.

**Key Characteristics:**
- **Speed:** ~500ms per text segment
- **Cost:** API costs (OpenAI/Anthropic)
- **Context-Aware:** Understands complex relationships and coreferences

**Implementation:**

The `LLMEntityExtractor` uses structured output from providers. It is configured via the `ExtractionConfig` [src/neo4j_agent_memory/cli/main.py:185-189]().

| Component | Description |
|-----------|-------------|
| `LLMEntityExtractor` | LLM-based extractor implementation |
| `llm_model` | Model selection (default: `gpt-4o-mini`) |

**Sources:** [src/neo4j_agent_memory/cli/main.py:185-189](), [tests/unit/test_cli.py:189-200]()

---

## Merge Strategies

When multiple extractors run on the same text, their results must be merged. The `ExtractionPipeline` supports several strategies to handle overlaps and contradictions.

**Strategy Comparison:**

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `confidence` | Keep highest confidence per entity | Default - best overall accuracy |
| `union` | Keep all unique entities from all stages | Maximum recall |
| `intersection` | Only entities found by multiple extractors | High precision |
| `cascade` | Use first extractor's results, fill gaps | Fast - stops at first success |
| `first_success` | Stop at first stage that returns results | Minimal processing |

**Implementation Details:**

- **Stopword Filtering:** The pipeline uses `is_valid_entity_name` to filter out ~200 common noise terms like "it", "the", "um", and generic nouns like "thing" [src/neo4j_agent_memory/extraction/base.py:10-221](), [src/neo4j_agent_memory/extraction/base.py:233-264]().
- **Validation:** Entities must meet `MIN_ENTITY_LENGTH` (2 characters) and not match `NUMERIC_PATTERN` or `INVALID_CHARS_PATTERN` [src/neo4j_agent_memory/extraction/base.py:223-231]().

**Sources:** [src/neo4j_agent_memory/extraction/base.py:10-264](), [src/neo4j_agent_memory/cli/main.py:113-144]()

---

## Building Custom Pipelines with ExtractorBuilder

The `ExtractorBuilder` provides a fluent API for constructing custom extraction pipelines without directly managing configuration objects [src/neo4j_agent_memory/cli/main.py:27]().

**Builder Methods:**

| Method | Description |
|--------|-------------|
| `with_spacy()` | Add spaCy stage |
| `with_gliner()` | Add GLiNER stage |
| `with_llm_fallback()` | Add LLM fallback stage |
| `with_merge_strategy()` | Set merge strategy (e.g., `confidence`) |
| `build()` | Construct the `ExtractionPipeline` |

**Sources:** [src/neo4j_agent_memory/cli/main.py:25-33](), [src/neo4j_agent_memory/cli/main.py:185-189]()

---

## Domain Schemas for GLiNER

GLiNER2 supports domain-specific schemas that improve extraction accuracy by providing natural language descriptions for entity types.

**Available Schemas [src/neo4j_agent_memory/extraction/gliner_extractor.py:82-178]():**

| Schema | Domain | Key Entity Types |
|--------|--------|------------------|
| `poleo` | Investigation | person, organization, location, event, object |
| `podcast` | Transcripts | person, company, product, concept, book, technology |
| `news` | Media | person, organization, location, event, date |
| `scientific` | Academic | author, institution, method, dataset, metric, tool |
| `medical` | Healthcare | disease, drug, symptom, procedure, body_part |

**Sources:** [src/neo4j_agent_memory/extraction/gliner_extractor.py:82-178]()

---

## Relationship Extraction

The pipeline supports relationship extraction, specifically through `ExtractedRelation` objects which link source and target entities with a specific type and confidence score [src/neo4j_agent_memory/extraction/base.py:303-315]().

### Relationship Data Model

```mermaid
classDiagram
    class ExtractionResult {
        +List~ExtractedEntity~ entities
        +List~ExtractedRelation~ relations
        +List~ExtractedPreference~ preferences
        +str source_text
    }
    class ExtractedRelation {
        +str source
        +str target
        +str relation_type
        +float confidence
        +dict attributes
    }
    ExtractionResult *-- ExtractedRelation
```

**Common POLE+O Relations:**
- `WORKS_AT`: Person → Organization
- `LOCATED_IN`: Organization/Person → Location
- `PARTICIPATED_IN`: Person → Event

**Sources:** [src/neo4j_agent_memory/extraction/base.py:303-315](), [tests/unit/test_cli.py:48-78](), [src/neo4j_agent_memory/cli/main.py:77-93]()

---

