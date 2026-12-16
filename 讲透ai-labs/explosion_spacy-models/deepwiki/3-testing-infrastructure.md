<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-models · page 3 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/data/performance_thresholds.csv](tests/data/performance_thresholds.csv)
- [tests/data/test_files/sl/README.md](tests/data/test_files/sl/README.md)
- [tests/data/test_files/sl/ssj500k-syn.ud-dev-487-499.json](tests/data/test_files/sl/ssj500k-syn.ud-dev-487-499.json)
- [tests/data/test_files/uk/README.md](tests/data/test_files/uk/README.md)
- [tests/data/test_files/uk/ukr_synth-dev_sample.json](tests/data/test_files/uk/ukr_synth-dev_sample.json)
- [tests/lang/de/test_vocab.py](tests/lang/de/test_vocab.py)
- [tests/lang/en/test_ner.py](tests/lang/en/test_ner.py)
- [tests/lang/en/test_parser.py](tests/lang/en/test_parser.py)
- [tests/lang/en/test_tagger.py](tests/lang/en/test_tagger.py)
- [tests/lang/en/test_vocab.py](tests/lang/en/test_vocab.py)
- [tests/requirements.txt](tests/requirements.txt)
- [tests/test_common.py](tests/test_common.py)
- [tests/util.py](tests/util.py)

</details>



This document covers the comprehensive testing framework used to validate spaCy model functionality, performance, and quality across all supported languages and components. The testing infrastructure ensures that models meet established quality standards before distribution and provides regression testing for model updates.

For information about model distribution and compatibility management, see [Model Management System](#2). For details about model metadata and pipeline definitions, see [Model Metadata System](#4).

## Core Testing Framework

The testing infrastructure is built on pytest and provides a standardized framework for testing models across different languages and components. The core framework includes configuration management, model fixtures, and common test patterns that apply to all models.

### Pytest Configuration and Fixtures

The main pytest configuration is defined in `conftest.py`, which sets up command-line options, model loading fixtures, and test collection logic:

```mermaid
graph TB
    subgraph "pytest Configuration"
        CONFTEST["conftest.py<br/>Main pytest config"]
        OPTIONS["Command Line Options<br/>--model, --lang, --has-*"]
        FIXTURES["Model Fixtures<br/>NLP, nlp, lang"]
    end
    
    subgraph "Test Collection"
        IGNORE["pytest_ignore_collect()<br/>Language filtering"]
        MODIFY["pytest_collection_modifyitems()<br/>Component marking"]
        GENERATE["pytest_generate_tests()<br/>Threshold parametrization"]
    end
    
    subgraph "Model Loading"
        NLP_FIXTURE["NLP fixture<br/>Session-scoped model"]
        SPACY_LOAD["spacy.load(model_name)"]
        MODEL_INSTANCE["Loaded Model Instance"]
    end
    
    CONFTEST --> OPTIONS
    CONFTEST --> FIXTURES
    CONFTEST --> IGNORE
    CONFTEST --> MODIFY
    CONFTEST --> GENERATE
    
    FIXTURES --> NLP_FIXTURE
    NLP_FIXTURE --> SPACY_LOAD
    SPACY_LOAD --> MODEL_INSTANCE
    
    OPTIONS --> IGNORE
    OPTIONS --> MODIFY
```

**Pytest Configuration and Model Loading**

Sources: [tests/conftest.py:1-164]()

The configuration system supports selective test execution based on model capabilities:

| Option | Purpose | Usage |
|--------|---------|-------|
| `--model` | Specifies model to test | Required parameter |
| `--lang` | Model language code | Required parameter |
| `--has-parser` | Model has parser component | Enables parser tests |
| `--has-tagger` | Model has tagger component | Enables tagger tests |
| `--has-ner` | Model has NER component | Enables NER tests |
| `--has-morphologizer` | Model has morphologizer | Enables morphology tests |

### Common Test Patterns

The `test_common.py` module defines test patterns that apply to all models, ensuring consistent validation across different languages and model types:

```mermaid
graph LR
    subgraph "Common Tests"
        INSTALL["test_common_installs()<br/>Basic model loading"]
        TOKENS["test_common_doc_tokens()<br/>Tokenization validation"]
        VOCAB["test_common_vocab_lex_attrs()<br/>Lexical attributes"]
    end
    
    subgraph "Component Tests"
        PARSER["test_common_parser()<br/>@pytest.mark.requires('parser')"]
        TAGGER["test_common_tagger()<br/>@pytest.mark.requires('tagger')"]
        NER["test_common_ner()<br/>@pytest.mark.requires('ner')"]
        MORPH["test_common_morphologizer()<br/>@pytest.mark.requires('morphologizer')"]
    end
    
    subgraph "Sanity Checks"
        TAG_SANITY["test_tagger_sanity_checks()<br/>Label validation"]
        PARSER_SANITY["test_parser_sanity_checks()<br/>Dependency validation"]
        NER_SANITY["test_ner_sanity_checks()<br/>Entity validation"]
    end
    
    INSTALL --> TOKENS
    TOKENS --> VOCAB
    
    PARSER --> TAG_SANITY
    TAGGER --> PARSER_SANITY
    NER --> NER_SANITY
```

**Common Test Architecture**

Sources: [tests/test_common.py:1-166]()

## Performance Standards

The testing framework includes a comprehensive performance evaluation system that defines quality thresholds for different NLP components across 21 languages. These standards ensure consistent model quality and catch performance regressions.

### Performance Thresholds System

The performance standards are defined in a CSV file that specifies minimum accuracy requirements for each component and language combination:

```mermaid
graph TB
    subgraph "Performance Thresholds"
        CSV["performance_thresholds.csv<br/>21 languages, 6 components"]
        STRUCTURE["language,model_size,component,filename,metric,accuracy"]
    end
    
    subgraph "Metrics by Component"
        PARSER_METRICS["Parser Metrics<br/>dep_uas, dep_las"]
        TAGGER_METRICS["Tagger Metrics<br/>tag_acc, pos_acc"]
        NER_METRICS["NER Metrics<br/>ents_f"]
        MORPH_METRICS["Morphology Metrics<br/>morph_acc, pos_acc"]
        LEMMA_METRICS["Lemmatizer Metrics<br/>lemma_acc"]
        SEG_METRICS["Segmenter Metrics<br/>token_acc"]
    end
    
    subgraph "Evaluation Process"
        PARAM["pytest_generate_tests()<br/>Dynamic parametrization"]
        CORPUS["evaluate_corpus()<br/>Threshold validation"]
        ASSERT["Assertion checks<br/>score >= threshold"]
    end
    
    CSV --> STRUCTURE
    STRUCTURE --> PARSER_METRICS
    STRUCTURE --> TAGGER_METRICS
    STRUCTURE --> NER_METRICS
    STRUCTURE --> MORPH_METRICS
    STRUCTURE --> LEMMA_METRICS
    STRUCTURE --> SEG_METRICS
    
    CSV --> PARAM
    PARAM --> CORPUS
    CORPUS --> ASSERT
```

**Performance Evaluation Pipeline**

Sources: [tests/data/performance_thresholds.csv:1-109](), [tests/conftest.py:101-164]()

### Evaluation Utilities

The `util.py` module provides core utilities for corpus evaluation and performance testing:

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `json_path_to_examples()` | Convert JSON test data to spaCy Examples | JSON loading, DocBin conversion, Example creation |
| `evaluate_corpus()` | Evaluate model against test corpus | Load examples, run evaluation, assert thresholds |
| `apply_transition_sequence()` | Apply parser transitions for testing | Parser state manipulation, transition application |

Sources: [tests/util.py:1-44]()

## Language-Specific Testing

Each language has dedicated test suites that validate component functionality and handle language-specific linguistic phenomena. The tests are organized by component type and use standardized patterns while accommodating linguistic differences.

### Component Test Organization

```mermaid
graph TB
    subgraph "English Test Suite"
        EN_PARSER["test_parser.py<br/>Dependency parsing tests"]
        EN_TAGGER["test_tagger.py<br/>POS tagging, lemmatization"]
        EN_NER["test_ner.py<br/>Named entity recognition"]
        EN_VOCAB["test_vocab.py<br/>Vocabulary attributes"]
    end
    
    subgraph "Test Categories"
        BASIC["Basic Functionality<br/>Component availability"]
        ACCURACY["Accuracy Tests<br/>Expected outputs"]
        EDGE_CASES["Edge Cases<br/>Unicode, punctuation"]
        REGRESSION["Regression Tests<br/>Known issues"]
    end
    
    subgraph "Test Data"
        GOLD_DATA["Gold Standard Corpora<br/>JSON format"]
        EXAMPLES["Example Sentences<br/>Language-specific"]
        THRESHOLDS["Performance Thresholds<br/>Component metrics"]
    end
    
    EN_PARSER --> BASIC
    EN_TAGGER --> ACCURACY
    EN_NER --> EDGE_CASES
    EN_VOCAB --> REGRESSION
    
    BASIC --> GOLD_DATA
    ACCURACY --> EXAMPLES
    EDGE_CASES --> THRESHOLDS
```

**Language-Specific Testing Architecture**

Sources: [tests/lang/en/test_parser.py:1-177](), [tests/lang/en/test_tagger.py:1-213](), [tests/lang/en/test_ner.py:1-45]()

### Parser Testing Patterns

Parser tests validate dependency parsing accuracy and ensure consistent label usage:

| Test Pattern | Purpose | Implementation |
|--------------|---------|----------------|
| `test_*_parser_example()` | Basic parsing functionality | Fixed sentence with expected dependencies |
| `test_*_parser_depset()` | Label consistency | Validate all predicted labels are in model vocabulary |
| `test_*_parser_*_issue()` | Regression testing | Address specific reported issues |

Sources: [tests/lang/en/test_parser.py:11-35]()

### Tagger and Morphology Testing

Tagger tests cover POS tagging, morphological analysis, and lemmatization:

```mermaid
graph LR
    subgraph "Tagger Tests"
        TAG_BASIC["test_*_tagger_example()<br/>Basic POS tagging"]
        TAG_SPACES["test_*_tagger_spaces()<br/>Whitespace handling"]
        TAG_LEMMA["test_*_tagger_lemma_*()<br/>Lemmatization accuracy"]
    end
    
    subgraph "Morphology Tests"
        MORPH_ANALYSIS["MorphAnalysis objects<br/>Feature validation"]
        MORPH_PIPELINE["morphologizer pipeline<br/>Component integration"]
        MORPH_ACCURACY["Morphological accuracy<br/>Feature prediction"]
    end
    
    subgraph "Edge Cases"
        CONTRACTIONS["Contraction handling<br/>English-specific"]
        UNICODE["Unicode normalization<br/>Cross-language"]
        PUNCT["Punctuation lemmas<br/>Special handling"]
    end
    
    TAG_BASIC --> MORPH_ANALYSIS
    TAG_SPACES --> MORPH_PIPELINE
    TAG_LEMMA --> MORPH_ACCURACY
    
    MORPH_ANALYSIS --> CONTRACTIONS
    MORPH_PIPELINE --> UNICODE
    MORPH_ACCURACY --> PUNCT
```

**Tagger and Morphology Test Patterns**

Sources: [tests/lang/en/test_tagger.py:6-213]()

### Test Data Management

Test corpora are stored in JSON format and converted to spaCy's internal representation for evaluation:

| Data Type | Location | Format | Purpose |
|-----------|----------|---------|---------|
| Evaluation corpora | `tests/data/test_files/` | JSON | Performance evaluation |
| Language examples | Language modules | Python | Basic functionality |
| Performance thresholds | `performance_thresholds.csv` | CSV | Quality standards |

The test data includes samples from various linguistic datasets:
- Universal Dependencies corpora for syntax
- CoNLL datasets for NER
- Language-specific treebanks
- Custom evaluation sets

Sources: [tests/data/test_files/sl/ssj500k-syn.ud-dev-487-499.json:1-50](), [tests/data/test_files/uk/ukr_synth-dev_sample.json:1-100]()

## Test Execution and Validation

The testing framework provides comprehensive validation through multiple execution modes and validation strategies that ensure model quality across different dimensions.

### Dynamic Test Parametrization

The framework uses dynamic parametrization to generate test cases based on model capabilities and performance thresholds:

```mermaid
graph TB
    subgraph "Test Generation"
        CONFTEST_GEN["pytest_generate_tests()<br/>Dynamic parametrization"]
        THRESH_PARSE["Performance threshold parsing<br/>CSV → test parameters"]
        MODEL_FILTER["Model capability filtering<br/>Component-based selection"]
    end
    
    subgraph "Parameter Sets"
        CORPUS_CONFIG["corpus_evaluation_config<br/>Filename + thresholds"]
        METRIC_BUNDLE["Metric threshold bundles<br/>Per test file"]
        SIZE_SPECIFIC["Model size specificity<br/>sm/md/lg overrides"]
    end
    
    subgraph "Validation Logic"
        DUPLICATE_CHECK["Duplicate metric detection<br/>Assert unique thresholds"]
        COMPONENT_CHECK["Component availability<br/>Skip unavailable tests"]
        EXECUTION["Test execution<br/>evaluate_corpus()"]
    end
    
    CONFTEST_GEN --> THRESH_PARSE
    THRESH_PARSE --> MODEL_FILTER
    MODEL_FILTER --> CORPUS_CONFIG
    
    CORPUS_CONFIG --> METRIC_BUNDLE
    METRIC_BUNDLE --> SIZE_SPECIFIC
    SIZE_SPECIFIC --> DUPLICATE_CHECK
    
    DUPLICATE_CHECK --> COMPONENT_CHECK
    COMPONENT_CHECK --> EXECUTION
```

**Dynamic Test Generation Pipeline**

Sources: [tests/conftest.py:101-164]()

### Corpus Evaluation Process

The `evaluate_corpus()` function provides the core evaluation logic that validates model performance against established thresholds:

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant Util as "util.evaluate_corpus()"
    participant Data as "Test Data"
    participant Model as "NLP Model"
    participant Assert as "Assertion Logic"
    
    Test->>Util: Call with NLP, data_path, thresholds
    Util->>Data: Load JSON test file
    Data->>Util: Return examples
    Util->>Model: NLP.evaluate(examples)
    Model->>Util: Return scores dict
    Util->>Assert: Compare scores >= thresholds
    Assert->>Test: Pass/Fail result
    
    Note over Util,Model: Additional pipeline consistency check
    Util->>Model: NLP.pipe() vs individual calls
    Model->>Util: Verify identical outputs
```

**Corpus Evaluation Sequence**

The evaluation process includes several validation steps:

1. **Data Loading**: Convert JSON test files to spaCy `Example` objects using `json_path_to_examples()`
2. **Model Evaluation**: Run `NLP.evaluate()` to get component scores
3. **Threshold Validation**: Assert each score meets the minimum threshold
4. **Pipeline Consistency**: Verify `NLP.pipe()` produces identical results to individual processing

Sources: [tests/util.py:20-32]()

### Test Marking and Conditional Execution

The framework uses pytest markers to conditionally execute tests based on model capabilities:

| Marker | Purpose | Implementation |
|--------|---------|----------------|
| `@pytest.mark.requires("parser")` | Parser component tests | Skipped if `--has-parser` not set |
| `@pytest.mark.requires("tagger")` | Tagger component tests | Skipped if `--has-tagger` not set |
| `@pytest.mark.requires("ner")` | NER component tests | Skipped if `--has-ner` not set |
| `@pytest.mark.xfail` | Expected failures | Known issues, don't fail CI |
| `@pytest.mark.skip` | Disabled tests | Temporarily disabled functionality |

This conditional execution ensures that tests only run for components that are actually present in the model being tested, preventing false failures and enabling focused testing of specific model configurations.

Sources: [tests/test_common.py:53-61](), [tests/conftest.py:67-75]()

---

