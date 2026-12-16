<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-models · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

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



This guide provides technical information for developers contributing to the spaCy models repository, including model creation workflows, testing frameworks, and compatibility management systems. It covers the development processes, repository structure, and tools needed to create, test, and maintain spaCy language models.

For information about using existing models, see [Overview](#1). For details about the testing infrastructure, see [Testing Infrastructure](#3). For model metadata structure, see [Model Metadata System](#4).

## Repository Architecture for Developers

The spacy-models repository follows a structured approach to model development and distribution, with several key systems working together:

```mermaid
graph TB
    subgraph "Development Workflow"
        DEV["Model Development"]
        TEMPLATE["template/ directory<br/>Model creation templates"]
        META_GEN["Metadata Generation<br/>meta/*.json creation"]
    end
    
    subgraph "Quality Assurance"
        TEST_FRAMEWORK["tests/test_common.py<br/>Core testing framework"]
        CONFTEST["tests/conftest.py<br/>pytest configuration"]
        LANG_TESTS["tests/lang/*<br/>Language-specific tests"]
        PERF_THRESH["tests/data/performance_thresholds.csv<br/>Quality benchmarks"]
    end
    
    subgraph "Release Management"
        COMPAT_UPDATE["compatibility.json<br/>Version mapping updates"]
        GITHUB_RELEASE["GitHub Releases<br/>.whl and .tar.gz distribution"]
        SHORTCUTS_UPDATE["shortcuts-v2.json<br/>Language shortcut updates"]
    end
    
    DEV --> TEMPLATE
    TEMPLATE --> META_GEN
    META_GEN --> TEST_FRAMEWORK
    TEST_FRAMEWORK --> CONFTEST
    CONFTEST --> LANG_TESTS
    LANG_TESTS --> PERF_THRESH
    PERF_THRESH --> COMPAT_UPDATE
    COMPAT_UPDATE --> GITHUB_RELEASE
    GITHUB_RELEASE --> SHORTCUTS_UPDATE
```

**Development Workflow Architecture**

Sources: [README.md:1-207](), [tests/conftest.py:1-164](), [tests/test_common.py:1-166]()

## Model Creation and Testing Workflow

The model development process follows a systematic approach from creation to release:

```mermaid
flowchart TD
    A["spacy train<br/>Model Training"] --> B["template/ Directory<br/>Apply model templates"]
    B --> C["meta/*.json<br/>Generate metadata files"]
    C --> D["pytest Configuration<br/>conftest.py setup"]
    
    D --> E["test_common.py<br/>Run common tests"]
    E --> F["tests/lang/{language}/<br/>Language-specific tests"]
    F --> G["performance_thresholds.csv<br/>Validate against benchmarks"]
    
    G --> H["compatibility.json<br/>Update version mappings"]
    H --> I["GitHub Release<br/>Create .whl/.tar.gz packages"]
    I --> J["shortcuts-v2.json<br/>Update language shortcuts"]
    
    subgraph "Testing Components"
        K["@pytest.mark.requires<br/>Component validation"]
        L["NLP fixture<br/>Model loading"]
        M["corpus_evaluation_config<br/>Performance evaluation"]
    end
    
    E --> K
    F --> L
    G --> M
```

**Model Creation and Testing Pipeline**

Sources: [tests/conftest.py:38-164](), [tests/test_common.py:34-166](), [README.md:34-72]()

## Testing Framework Architecture

The testing system uses pytest with custom fixtures and markers to validate model functionality across different components and languages:

### Core Testing Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `pytest_addoption` | [tests/conftest.py:38-50]() | Command-line argument parsing |
| `NLP` fixture | [tests/conftest.py:84-88]() | Session-scoped model loading |
| `nlp` fixture | [tests/conftest.py:90-94]() | Test-scoped model loading |
| `pytest.mark.requires` | [tests/conftest.py:67-75]() | Component requirement validation |
| `corpus_evaluation_config` | [tests/conftest.py:101-164]() | Performance threshold testing |

### Test Execution Flow

```mermaid
graph LR
    subgraph "Command Line Options"
        OPT_MODEL["--model<br/>Model name to test"]
        OPT_LANG["--lang<br/>Language code"]
        OPT_COMPONENTS["--has-parser<br/>--has-tagger<br/>--has-ner<br/>--has-morphologizer<br/>--has-lemmatizer<br/>--has-vectors<br/>--has-segmenter"]
    end
    
    subgraph "Test Collection"
        PYTEST_IGNORE["pytest_ignore_collect()<br/>Filter language-specific tests"]
        PYTEST_MODIFY["pytest_collection_modifyitems()<br/>Skip tests based on components"]
    end
    
    subgraph "Test Execution"
        COMMON_TESTS["test_common.py<br/>Universal model tests"]
        LANG_TESTS["tests/lang/{lang}/<br/>Language-specific tests"]
        COMPONENT_TESTS["@pytest.mark.requires<br/>Component-based filtering"]
    end
    
    OPT_MODEL --> PYTEST_IGNORE
    OPT_LANG --> PYTEST_IGNORE
    OPT_COMPONENTS --> PYTEST_MODIFY
    
    PYTEST_IGNORE --> COMMON_TESTS
    PYTEST_MODIFY --> LANG_TESTS
    COMPONENT_TESTS --> LANG_TESTS
```

**Test Framework Execution Flow**

Sources: [tests/conftest.py:52-75](), [tests/test_common.py:9-166](), [tests/README.md:50-69]()

## Compatibility Management System

The `compatibility.json` file serves as the central registry for spaCy version compatibility, mapping each spaCy version to compatible model versions:

### Compatibility Structure

```mermaid
graph TB
    subgraph "compatibility.json Structure"
        ROOT["spacy"]
        V38["3.8"]
        V37["3.7"] 
        V36["3.6"]
        OLDER["3.5, 3.4, 3.3, etc."]
    end
    
    subgraph "Model Mappings"
        EN_CORE["en_core_web_sm: ['3.8.0']"]
        DE_CORE["de_core_news_lg: ['3.8.0']"]
        ZH_CORE["zh_core_web_trf: ['3.8.0']"]
        MULTI_VER["en_core_web_lg: ['3.7.1', '3.7.0']"]
    end
    
    ROOT --> V38
    ROOT --> V37
    ROOT --> V36
    ROOT --> OLDER
    
    V38 --> EN_CORE
    V38 --> DE_CORE
    V38 --> ZH_CORE
    V37 --> MULTI_VER
```

**Compatibility Mapping Structure**

The compatibility system supports:
- **Single version mapping**: Most models map to one version per spaCy release
- **Multiple version support**: Some models like `en_core_web_trf` support multiple patch versions
- **Development versions**: Special handling for `.dev0` versions for transformer models
- **Backward compatibility**: Models remain compatible across spaCy patch versions

Sources: [compatibility.json:1-1051](), [README.md:58-72]()

## Performance Validation System

The testing framework includes automated performance validation using predefined thresholds:

### Performance Threshold Configuration

```mermaid
graph LR
    subgraph "performance_thresholds.csv Structure"
        FILENAME["filename<br/>Test corpus identifier"]
        LANGUAGE["language<br/>ISO language code"]
        COMPONENT["component<br/>parser, tagger, ner, etc."]
        MODEL_SIZE["model_size<br/>sm, md, lg, or *"]
        METRIC["metric<br/>Accuracy measure"]
        ACCURACY["accuracy<br/>Minimum threshold"]
    end
    
    subgraph "Test Generation"
        PYTEST_GEN["pytest_generate_tests()<br/>Dynamic test parameterization"]
        CONFIG_PARAM["corpus_evaluation_config<br/>Parameter sets per test file"]
    end
    
    FILENAME --> PYTEST_GEN
    LANGUAGE --> PYTEST_GEN  
    COMPONENT --> PYTEST_GEN
    MODEL_SIZE --> PYTEST_GEN
    METRIC --> CONFIG_PARAM
    ACCURACY --> CONFIG_PARAM
```

**Performance Validation Pipeline**

The system automatically:
1. Parses `performance_thresholds.csv` to extract test configurations
2. Filters tests based on model size and available components
3. Generates parameterized tests for each corpus/metric combination
4. Validates that no metric thresholds are set ambiguously

Sources: [tests/conftest.py:101-164](), [README.md:70-155]()

## Common Test Patterns

The `test_common.py` module provides standardized tests that run across all models:

### Core Test Categories

| Test Function | Purpose | Requirements |
|---------------|---------|--------------|
| `test_common_installs()` | Verify model loads successfully | None |
| `test_common_doc_tokens()` | Validate tokenization functionality | None |
| `test_common_vocab_lex_attrs()` | Check lexical attributes | None |
| `test_common_parser()` | Validate dependency parsing | `@pytest.mark.requires("parser")` |
| `test_common_tagger()` | Check part-of-speech tagging | `@pytest.mark.requires("tagger")` |
| `test_common_morphologizer()` | Validate morphological analysis | `@pytest.mark.requires("morphologizer")` |
| `test_common_ner()` | Check named entity recognition | `@pytest.mark.requires("ner")` |

### Language-Specific Testing

```mermaid
graph TB
    subgraph "Language Test Structure"
        LANG_DIR["tests/lang/{language}/"]
        TEST_VOCAB["test_vocab.py<br/>Vocabulary and lexical tests"]
        TEST_PARSER["test_parser.py<br/>Parsing accuracy tests"]
        TEST_TAGGER["test_tagger.py<br/>POS tagging tests"]
        TEST_NER["test_ner.py<br/>NER performance tests"]
        TEST_VECTORS["test_vectors.py<br/>Word vector tests"]
    end
    
    subgraph "Test Fixtures"
        NLP_FIXTURE["NLP fixture<br/>Session-scoped model"]
        EXAMPLE_TEXT["example_text fixture<br/>Language-specific examples"]
    end
    
    LANG_DIR --> TEST_VOCAB
    LANG_DIR --> TEST_PARSER
    LANG_DIR --> TEST_TAGGER
    LANG_DIR --> TEST_NER
    LANG_DIR --> TEST_VECTORS
    
    NLP_FIXTURE --> TEST_VOCAB
    EXAMPLE_TEXT --> TEST_PARSER
```

**Language-Specific Testing Architecture**

Sources: [tests/test_common.py:9-166](), [tests/lang/en/test_vocab.py:1-29](), [tests/lang/de/test_vocab.py:1-16]()

## Development Commands and Workflow

### Setting Up Development Environment

```bash
# Clone repository
git clone https://github.com/explosion/spacy-models
cd spacy-models

# Install testing requirements
pip install -r tests/requirements.txt

# Install spaCy (specific version)
pip install spacy==3.8.0
```

### Running Tests During Development

```bash
# Test specific model with all components
python -m pytest tests --model en_core_web_sm --lang en \
    --has-parser --has-tagger --has-ner --has-morphologizer --has-lemmatizer

# Test only common functionality
python -m pytest tests/test_common.py --model de_core_news_md --lang de \
    --has-parser --has-tagger

# Test language-specific functionality
python -m pytest tests/lang/en/ --model en_core_web_lg --lang en \
    --has-vectors --has-parser --has-tagger --has-ner
```

### Model Validation Commands

The testing framework provides several validation levels:

| Command Pattern | Purpose |
|-----------------|---------|
| `pytest tests/test_common.py` | Basic functionality validation |
| `pytest tests/lang/{lang}/` | Language-specific feature testing |
| `pytest tests --model {model}` | Full model validation suite |

Sources: [tests/README.md:37-52](), [tests/requirements.txt:1-2](), [tests/conftest.py:17-50]()

## Contributing to Model Development

### Repository Structure for Contributors

The repository follows a specific structure that developers should understand:

- **`/compatibility.json`**: Central version compatibility registry
- **`/meta/`**: Model metadata files in JSON format
- **`/tests/`**: Comprehensive testing framework
  - **`/tests/conftest.py`**: pytest configuration and fixtures
  - **`/tests/test_common.py`**: Universal model tests
  - **`/tests/lang/`**: Language-specific test suites
  - **`/tests/data/`**: Test data and performance thresholds
- **`/template/`**: Model creation templates and scaffolding
- **`/shortcuts-v2.json`**: Language code to model name mappings

### Model Release Process

1. **Create Model**: Use templates from `template/` directory
2. **Generate Metadata**: Create appropriate `meta/{model}.json` file
3. **Update Compatibility**: Add entry to `compatibility.json`
4. **Run Test Suite**: Validate with full test framework
5. **Create Release**: Package as `.whl` and `.tar.gz` files
6. **Update Shortcuts**: Add entries to `shortcuts-v2.json` if needed

Sources: [README.md:1-207](), [compatibility.json:1-1051]()