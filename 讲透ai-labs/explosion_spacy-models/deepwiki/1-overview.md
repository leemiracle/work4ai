<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-models · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [compatibility.json](compatibility.json)
- [meta/de_pytt_bertbasecased_lg-2.1.0.json](meta/de_pytt_bertbasecased_lg-2.1.0.json)
- [meta/en_pytt_bertbaseuncased_lg-2.1.0.json](meta/en_pytt_bertbaseuncased_lg-2.1.0.json)
- [meta/en_pytt_robertabase_lg-2.1.0.json](meta/en_pytt_robertabase_lg-2.1.0.json)
- [meta/en_pytt_xlnetbasecased_lg-2.1.0.json](meta/en_pytt_xlnetbasecased_lg-2.1.0.json)
- [tests/README.md](tests/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/lang/de/test_vocab.py](tests/lang/de/test_vocab.py)
- [tests/lang/en/test_vocab.py](tests/lang/en/test_vocab.py)
- [tests/requirements.txt](tests/requirements.txt)
- [tests/test_common.py](tests/test_common.py)

</details>



This document provides a high-level introduction to the spaCy models repository, which serves as the central distribution system for pre-trained natural language processing models compatible with the spaCy library. The repository manages model compatibility across spaCy versions, provides comprehensive testing infrastructure, and distributes models through GitHub releases as Python packages.

For detailed information about specific model types and their characteristics, see [Model Metadata System](#4). For testing procedures and quality assurance, see [Testing Infrastructure](#3). For model distribution mechanisms, see [Model Distribution](#2.2).

## Repository Purpose

The spaCy models repository functions as a centralized registry and distribution platform that:

- Maintains compatibility mappings between spaCy versions (3.0-3.8) and model versions through `compatibility.json`
- Distributes pre-trained models for 25+ languages as installable Python packages via GitHub releases
- Provides comprehensive testing infrastructure to validate model functionality across languages and components
- Manages model metadata and configuration through standardized JSON schemas
- Enables convenient model installation via `python -m spacy download [model]` command

## System Architecture

The repository implements a multi-layered architecture supporting model registry, distribution, and quality assurance:

```mermaid
graph TB
    subgraph "Model Registry"
        COMPAT["compatibility.json<br/>Central version mapping"]
        META["meta/*.json<br/>Model metadata files"]
        SHORTCUTS["shortcuts-v2.json<br/>Language shortcuts"]
    end
    
    subgraph "Distribution Layer"
        GITHUB["GitHub Releases<br/>.whl & .tar.gz packages"]
        SPACY_CLI["spacy download command<br/>CLI installation"]
        PIP["pip install<br/>Direct package install"]
    end
    
    subgraph "Quality Assurance"
        CONFTEST["conftest.py<br/>pytest configuration"]
        TEST_COMMON["test_common.py<br/>Cross-language tests"]
        LANG_TESTS["tests/lang/*<br/>Language-specific tests"]
        PERF_CSV["performance_thresholds.csv<br/>Quality benchmarks"]
    end
    
    subgraph "User Interface"
        README["README.md<br/>Documentation"]
        SPACY_LOAD["spacy.load()<br/>Model loading"]
    end
    
    COMPAT --> GITHUB
    META --> GITHUB
    SHORTCUTS --> SPACY_CLI
    
    CONFTEST --> TEST_COMMON
    CONFTEST --> LANG_TESTS
    PERF_CSV --> LANG_TESTS
    
    GITHUB --> SPACY_CLI
    GITHUB --> PIP
    SPACY_CLI --> SPACY_LOAD
    PIP --> SPACY_LOAD
    
    README --> SPACY_CLI
```

Sources: [compatibility.json:1-1011](), [README.md:1-207](), [tests/conftest.py:1-164](), [tests/test_common.py:1-166]()

## Core Component Integration

The repository's core components work together to ensure reliable model distribution and validation:

```mermaid
graph LR
    subgraph "Compatibility System"
        COMPAT_JSON["compatibility.json"]
        SPACY_VERSIONS["3.0 → 3.8 mapping"]
    end
    
    subgraph "Testing Framework"
        PYTEST_CONFIG["pytest_addoption()"]
        NLP_FIXTURE["NLP fixture"]
        REQUIRES_MARKER["@pytest.mark.requires"]
        LANG_FILTER["pytest_ignore_collect()"]
    end
    
    subgraph "Model Validation"
        COMMON_TESTS["test_common_*()"]
        PARSER_TESTS["test_*_parser()"]
        TAGGER_TESTS["test_*_tagger()"]
        NER_TESTS["test_*_ner()"]
    end
    
    subgraph "Metadata Management"
        META_JSON["meta/*.json files"]
        PIPELINE_DEF["pipeline definitions"]
        PERF_METRICS["performance metrics"]
    end
    
    COMPAT_JSON --> SPACY_VERSIONS
    PYTEST_CONFIG --> NLP_FIXTURE
    NLP_FIXTURE --> COMMON_TESTS
    REQUIRES_MARKER --> PARSER_TESTS
    REQUIRES_MARKER --> TAGGER_TESTS
    REQUIRES_MARKER --> NER_TESTS
    LANG_FILTER --> PARSER_TESTS
    
    META_JSON --> PIPELINE_DEF
    META_JSON --> PERF_METRICS
    PERF_METRICS --> COMMON_TESTS
```

Sources: [tests/conftest.py:38-50](), [tests/conftest.py:84-88](), [tests/test_common.py:53-59](), [meta/en_pytt_robertabase_lg-2.1.0.json:1-17]()

## Model Lifecycle Flow

Models follow a standardized lifecycle from development through user installation:

```mermaid
flowchart TD
    DEV["Model Development"]
    TRAIN["Training Pipeline"]
    PKG["Package Creation<br/>.whl & .tar.gz"]
    
    META_GEN["meta/*.json<br/>Metadata Generation"]
    COMPAT_UPD["compatibility.json<br/>Version Registration"]
    
    TEST_SUITE["Test Execution"]
    PYTEST_RUN["pytest --model MODEL_NAME<br/>--lang LANG --has-*"]
    PERF_CHECK["performance_thresholds.csv<br/>Quality Validation"]
    
    RELEASE["GitHub Release<br/>Asset Upload"]
    INSTALL["User Installation"]
    SPACY_DL["python -m spacy download"]
    SPACY_LD["spacy.load()"]
    
    DEV --> TRAIN
    TRAIN --> PKG
    PKG --> META_GEN
    META_GEN --> COMPAT_UPD
    COMPAT_UPD --> TEST_SUITE
    
    TEST_SUITE --> PYTEST_RUN
    PYTEST_RUN --> PERF_CHECK
    PERF_CHECK --> RELEASE
    
    RELEASE --> INSTALL
    INSTALL --> SPACY_DL
    SPACY_DL --> SPACY_LD
```

Sources: [tests/conftest.py:38-50](), [README.md:22-24](), [README.md:94-95](), [README.md:109-113]()

## Key System Components

The repository consists of several interconnected systems that collectively manage the model distribution ecosystem:

| System | Primary Files | Purpose |
|--------|--------------|---------|
| **Compatibility Management** | `compatibility.json` | Maps spaCy versions 3.0-3.8 to compatible model versions |
| **Model Registry** | `meta/*.json` | Stores model metadata, pipeline definitions, and performance metrics |
| **Testing Infrastructure** | `tests/conftest.py`, `test_common.py` | Provides pytest framework with NLP fixtures and cross-language validation |
| **Language Testing** | `tests/lang/*/test_*.py` | Language-specific validation for parser, tagger, NER components |
| **Performance Standards** | `performance_thresholds.csv` | Defines quality benchmarks for 21 languages across 6 components |
| **Distribution** | GitHub Releases, README.md | Manages model packaging and user installation documentation |

The system supports 25+ languages with models available in three size variants (`sm`, `md`, `lg`) and multiple model types (`core`, `dep`, `ent`, `trf`). All models undergo comprehensive testing through the `pytest` framework with language-specific test suites and performance threshold validation.

Sources: [compatibility.json:1-1011](), [tests/test_common.py:34-36](), [tests/conftest.py:84-88](), [README.md:34-57]()

---

