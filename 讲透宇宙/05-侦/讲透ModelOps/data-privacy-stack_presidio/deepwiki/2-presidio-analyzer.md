<!-- source: DeepWiki mcp.deepwiki.com · repo data-privacy-stack/presidio · page 2 Presidio Analyzer · fetched 2026-11-28 -->

# Presidio Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ahds_integration.md](docs/ahds_integration.md)
- [docs/analyzer/adding_recognizers.md](docs/analyzer/adding_recognizers.md)
- [docs/analyzer/customizing_nlp_models.md](docs/analyzer/customizing_nlp_models.md)
- [docs/analyzer/developing_recognizers.md](docs/analyzer/developing_recognizers.md)
- [docs/analyzer/index.md](docs/analyzer/index.md)
- [docs/analyzer/languages.md](docs/analyzer/languages.md)
- [docs/analyzer/nlp_engines/spacy_stanza.md](docs/analyzer/nlp_engines/spacy_stanza.md)
- [docs/analyzer/nlp_engines/transformers.md](docs/analyzer/nlp_engines/transformers.md)
- [docs/samples/python/langextract/index.md](docs/samples/python/langextract/index.md)
- [e2e-tests/tests/test_package_e2e_integration_flows.py](e2e-tests/tests/test_package_e2e_integration_flows.py)
- [presidio-analyzer/README.md](presidio-analyzer/README.md)
- [presidio-analyzer/app.py](presidio-analyzer/app.py)
- [presidio-analyzer/presidio_analyzer/__init__.py](presidio-analyzer/presidio_analyzer/__init__.py)
- [presidio-analyzer/presidio_analyzer/analyzer_engine.py](presidio-analyzer/presidio_analyzer/analyzer_engine.py)
- [presidio-analyzer/presidio_analyzer/analyzer_request.py](presidio-analyzer/presidio_analyzer/analyzer_request.py)
- [presidio-analyzer/presidio_analyzer/conf/transformers.yaml](presidio-analyzer/presidio_analyzer/conf/transformers.yaml)
- [presidio-analyzer/presidio_analyzer/llm_utils/__init__.py](presidio-analyzer/presidio_analyzer/llm_utils/__init__.py)
- [presidio-analyzer/presidio_analyzer/llm_utils/langextract_helper.py](presidio-analyzer/presidio_analyzer/llm_utils/langextract_helper.py)
- [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py](presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py)
- [presidio-analyzer/tests/test_analyzer_engine.py](presidio-analyzer/tests/test_analyzer_engine.py)
- [presidio-analyzer/tests/test_recognizer_registry.py](presidio-analyzer/tests/test_recognizer_registry.py)

</details>



The `presidio-analyzer` package serves as the core PII detection engine of the Presidio ecosystem. It is responsible for identifying Personally Identifiable Information (PII) within unstructured text by orchestrating multiple detection mechanisms, including Regular Expressions (Regex), rule-based checksum validation, and Named Entity Recognition (NER) models [docs/analyzer/index.md:1-11](), [presidio-analyzer/presidio_analyzer/analyzer_engine.py:35-55]().

## System Role and Orchestration

The primary entry point for detection is the `AnalyzerEngine` class [presidio-analyzer/presidio_analyzer/analyzer_engine.py:35-55](). It coordinates the interaction between the Natural Language Processing (`NlpEngine`) layer and the `RecognizerRegistry` of PII detectors [presidio-analyzer/presidio_analyzer/analyzer_engine.py:81-110](). Designed to be stateless, `AnalyzerEngine` can be consumed either directly via the Python SDK or through the REST API exposed by `Server` in `app.py` [presidio-analyzer/app.py:37-60]().

When text is analyzed, the engine executes a multi-step request pipeline:
1. **NLP Processing**: Invokes `NlpEngine.process_text()` to extract tokens, lemmas, and entities into `NlpArtifacts` [docs/analyzer/index.md:155-162]().
2. **Recognizer Execution**: Queries the `RecognizerRegistry` for matching recognizers and invokes their `analyze()` methods [presidio-analyzer/presidio_analyzer/analyzer_engine.py:202-212]().
3. **Context Enhancement**: Passes raw results to `LemmaContextAwareEnhancer` to adjust confidence scores based on surrounding keywords [presidio-analyzer/presidio_analyzer/analyzer_engine.py:125-133]().
4. **Filtering and Deduplication**: Filters results against `score_threshold`, `allow_list`, and resolves overlapping spans [presidio-analyzer/presidio_analyzer/analyzer_engine.py:227-234]().

For a detailed walkthrough of this execution loop, allow-lists, and the REST API endpoints, see [AnalyzerEngine and Request Pipeline](#2.1).

Sources: [presidio-analyzer/presidio_analyzer/analyzer_engine.py:35-133](), [presidio-analyzer/app.py:37-60](), [docs/analyzer/index.md:1-11]()

## Core Subsystems and Architecture

The analyzer package is divided into three major architectural pillars, each covered in detail by a child page:

### 1. Recognizer Framework
Managed via `RecognizerRegistry` [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:31-48](), recognizers inherit from `EntityRecognizer` or `PatternRecognizer` [docs/analyzer/adding_recognizers.md:12-24](). They encapsulate regex patterns, checksum validators, deny lists, and jurisdiction-specific logic (`supported_countries`) [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:128-143]().
* For details on generic built-ins, country-specific rules, third-party services, and LLM-based recognizers, see [Recognizer Framework](#2.2).

Sources: [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:31-48](), [docs/analyzer/adding_recognizers.md:12-24]()

### 2. NLP Engine Layer
The `NlpEngine` abstraction handles text featurization and NER token classification [docs/analyzer/index.md:155-162](). Concrete implementations include `SpacyNlpEngine`, `StanzaNlpEngine`, `TransformersNlpEngine`, and `NoOpNlpEngine` [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:10-16](), managed via `NlpEngineProvider` [presidio-analyzer/presidio_analyzer/analyzer_engine.py:70-74]().
* For details on model configurations (`NerModelConfiguration`), artifacts, and GPU management (`DeviceDetector`), see [NLP Engine Layer](#2.3).

Sources: [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:10-16](), [presidio-analyzer/presidio_analyzer/analyzer_engine.py:70-74]()

### 3. Configuration and Deployment
The analyzer behavior can be driven via YAML configuration files and Pydantic validation schemas, instantiated through `AnalyzerEngineProvider` and `RecognizerRegistryProvider` [presidio-analyzer/app.py:53-57]().
* For details on environment variables, Docker image variants, and model installation scripts, see [Analyzer Configuration and Deployment](#2.4).

Sources: [presidio-analyzer/app.py:53-57]()

## System Architecture Diagrams

### Request Orchestration Flow
This diagram illustrates how requests flow from the API layer through `AnalyzerEngine` into the NLP and recognizer execution subsystems.

```mermaid
graph TD
    subgraph "API / SDK Layer"
        Req["AnalyzerRequest"] -->|parse| AE["AnalyzerEngine.analyze()"]
    end

    subgraph "Orchestration Loop"
        AE -->|call| NEP["NlpEngine.process_text()"]
        NEP -->|return| Art["NlpArtifacts"]
        AE -->|fetch| Reg["RecognizerRegistry.get_recognizers()"]
        Reg -->|iterate| Rec["EntityRecognizer.analyze()"]
    end

    subgraph "Post-Processing"
        Rec -->|raw results| CAE["LemmaContextAwareEnhancer.enhance_using_context()"]
        CAE -->|filter & deduplicate| Res["List[RecognizerResult]"]
    end
```
Sources: [presidio-analyzer/app.py:67-118](), [presidio-analyzer/presidio_analyzer/analyzer_engine.py:169-238]()

### Natural Language to Code Entity Space
This diagram maps raw natural language inputs to concrete Presidio code classes and data structures.

```mermaid
graph LR
    subgraph "Natural Language Space"
        TXT["Text: 'My phone is 212-555-5555'"]
    end

    subgraph "Code Entity Space"
        TXT --> NE["NlpEngine (SpacyNlpEngine)"]
        NE --> ARTS["NlpArtifacts"]
        ARTS --> RR["RecognizerRegistry"]
        RR --> PR["PatternRecognizer (PhoneRecognizer)"]
        PR --> RES["RecognizerResult"]
    end

    subgraph "Configuration Space"
        YAML["default_recognizers.yaml"] --> RR
    end
```
Sources: [presidio-analyzer/presidio_analyzer/analyzer_engine.py:193-212](), [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:117-164]()

## Summary of Core Classes

| Component Name | File Reference | Primary Responsibility |
| :--- | :--- | :--- |
| `AnalyzerEngine` | [presidio-analyzer/presidio_analyzer/analyzer_engine.py]() | Main orchestration loop for analysis [presidio-analyzer/presidio_analyzer/analyzer_engine.py:35-55]() |
| `RecognizerRegistry` | [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py]() | Management and lifecycle of PII detectors [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:31-48]() |
| `NlpEngine` | [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine.py]() | Text tokenization, lemmatization, and NER [docs/analyzer/index.md:155-162]() |
| `EntityRecognizer` | [presidio-analyzer/presidio_analyzer/entity_recognizer.py]() | Abstract base class for all PII detectors [docs/analyzer/adding_recognizers.md:18-24]() |
| `PatternRecognizer` | [presidio-analyzer/presidio_analyzer/pattern_recognizer.py]() | Regex and deny-list based recognition [docs/analyzer/adding_recognizers.md:22-24]() |
| `AnalyzerRequest` | [presidio-analyzer/presidio_analyzer/analyzer_request.py]() | Validation and parsing of API payloads [presidio-analyzer/presidio_analyzer/analyzer_request.py:7-22]() |

Sources: [presidio-analyzer/presidio_analyzer/analyzer_engine.py:28-114](), [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:29-54](), [presidio-analyzer/presidio_analyzer/analyzer_request.py:7-22]()

---

