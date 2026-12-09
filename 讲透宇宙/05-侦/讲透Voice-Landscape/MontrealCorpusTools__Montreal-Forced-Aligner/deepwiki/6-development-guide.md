<!-- source: DeepWiki mcp.deepwiki.com · repo MontrealCorpusTools/Montreal-Forced-Aligner · page 6 Development Guide · fetched 2026-12-09 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_corpus.py](tests/test_corpus.py)
- [tests/test_dict.py](tests/test_dict.py)

</details>



This document provides information for developers who want to contribute to, extend, or build upon the Montreal Forced Aligner (MFA) codebase. It covers the development environment setup, test infrastructure, build processes, and key architectural patterns that developers need to understand.

For information about using MFA as an end user, see [User Guide](#3). For details about the core processing systems, see [Core Processing Systems](#4). For information about building and packaging for distribution, see [Building and Packaging](#6.2).

## Development Environment Setup

MFA uses a modern Python development stack with pytest for testing, setuptools-scm for versioning, and SQLAlchemy for database operations. The development environment requires Python 3.8+ and several external dependencies including Kaldi binaries.

### Core Dependencies

The development environment relies on several key external systems:

```mermaid
graph TB
    subgraph "Development Environment"
        PYTHON["Python 3.8+"]
        PYTEST["pytest Testing Framework"]
        SQLALCHEMY["SQLAlchemy ORM"]
        SETUPTOOLS["setuptools-scm"]
    end
    
    subgraph "External Dependencies"
        KALDI["Kaldi Toolkit"]
        POSTGRES["PostgreSQL Database"]
        SQLITE["SQLite Database"]
        CONDA["Conda Package Manager"]
    end
    
    subgraph "Testing Infrastructure"
        CONFTEST["tests/conftest.py"]
        TEST_DATA["Test Data Fixtures"]
        DB_SETUP["Database Setup"]
    end
    
    PYTHON --> PYTEST
    PYTHON --> SQLALCHEMY
    PYTHON --> SETUPTOOLS
    
    PYTEST --> CONFTEST
    CONFTEST --> TEST_DATA
    CONFTEST --> DB_SETUP
    
    SQLALCHEMY --> POSTGRES
    SQLALCHEMY --> SQLITE
    
    DB_SETUP --> POSTGRES
    DB_SETUP --> SQLITE
```

Sources: [setup.py:1-5](), [tests/conftest.py:1-15]()

## Test Infrastructure

MFA uses pytest as its primary testing framework with an extensive fixture system for managing test data, database connections, and external model dependencies.

### Pytest Configuration

The test configuration is centralized in `conftest.py` with session-scoped and function-scoped fixtures:

```mermaid
graph TD
    subgraph "Global Test Configuration"
        MOCK_ENV["mock_settings_env_vars"]
        GLOBAL_CONFIG["global_config"]
        TEMP_DIR["temp_dir"]
    end
    
    subgraph "Test Data Fixtures"
        TEST_DIR["test_dir"]
        WAV_DIR["wav_dir"] 
        LAB_DIR["lab_dir"]
        TEXTGRID_DIR["textgrid_dir"]
        DICT_DIR["dict_dir"]
    end
    
    subgraph "Generated Test Corpora"
        BASIC_CORPUS["basic_corpus_dir"]
        STEREO_CORPUS["stereo_corpus_dir"]
        MULTILINGUAL["multilingual_ipa_corpus_dir"]
        FLAC_CORPUS["flac_corpus_dir"]
        MP3_CORPUS["mp3_corpus_dir"]
    end
    
    subgraph "Model Fixtures"
        MODEL_MANAGER["model_manager"]
        ENGLISH_AM["english_acoustic_model"]
        ENGLISH_DICT["english_dictionary"]
        G2P_MODEL["english_g2p_model"]
    end
    
    subgraph "Database Setup"
        DB_SETUP["db_setup"]
        SESSION_CLOSE["sqlalchemy.orm.close_all_sessions"]
    end
    
    MOCK_ENV --> GLOBAL_CONFIG
    GLOBAL_CONFIG --> TEMP_DIR
    
    TEST_DIR --> WAV_DIR
    TEST_DIR --> LAB_DIR
    TEST_DIR --> TEXTGRID_DIR
    TEST_DIR --> DICT_DIR
    
    WAV_DIR --> BASIC_CORPUS
    LAB_DIR --> BASIC_CORPUS
    WAV_DIR --> STEREO_CORPUS
    WAV_DIR --> MULTILINGUAL
    
    MODEL_MANAGER --> ENGLISH_AM
    MODEL_MANAGER --> ENGLISH_DICT
    MODEL_MANAGER --> G2P_MODEL
    
    DB_SETUP --> SESSION_CLOSE
```

Sources: [tests/conftest.py:17-100]()

### Test Data Organization

The test infrastructure provides fixtures for various corpus types and audio formats:

| Fixture Name | Purpose | Audio Format | Corpus Type |
|--------------|---------|--------------|-------------|
| `basic_corpus_dir` | Basic test corpus with lab files | WAV | Monolingual |
| `stereo_corpus_dir` | Stereo audio testing | WAV | Stereo channels |
| `flac_corpus_dir` | FLAC format testing | FLAC | Audio format |
| `mp3_corpus_dir` | MP3 format testing | MP3 | Audio format |
| `multilingual_ipa_corpus_dir` | IPA transcription testing | FLAC | Multilingual |
| `japanese_cv_dir` | Japanese Common Voice data | MP3 | Japanese |

Sources: [tests/conftest.py:284-643]()

### Database Test Setup

The database test infrastructure supports both PostgreSQL and SQLite backends with automatic session management:

```mermaid
graph LR
    subgraph "Database Configuration"
        GLOBAL_CONFIG["global_config fixture"]
        USE_POSTGRES["config.USE_POSTGRES = True"]
        USE_MP["config.USE_MP = True"]
        NUM_JOBS["config.NUM_JOBS = 2"]
    end
    
    subgraph "Session Management"
        DB_SETUP["db_setup fixture"]
        CLOSE_SESSIONS["sqlalchemy.orm.close_all_sessions()"]
        TEMP_DIR["Temporary Directory Setup"]
    end
    
    subgraph "Test Isolation"
        FUNCTION_SCOPE["Function-scoped cleanup"]
        SESSION_SCOPE["Session-scoped fixtures"]
    end
    
    GLOBAL_CONFIG --> USE_POSTGRES
    GLOBAL_CONFIG --> USE_MP
    GLOBAL_CONFIG --> NUM_JOBS
    
    DB_SETUP --> CLOSE_SESSIONS
    DB_SETUP --> TEMP_DIR
    
    CLOSE_SESSIONS --> FUNCTION_SCOPE
    TEMP_DIR --> SESSION_SCOPE
```

Sources: [tests/conftest.py:77-100]()

## Test Categories and Execution

The test suite is organized into several categories based on functionality:

### Corpus Management Tests

Tests in `test_corpus.py` cover corpus loading, audio format support, and text processing:

```mermaid
graph TB
    subgraph "Audio Format Tests"
        MP3_TEST["test_mp3()"]
        OPUS_TEST["test_opus()"]
        FLAC_TEST["test_flac()"]
        WAV_24BIT["test_24bit_wav()"]
    end
    
    subgraph "Corpus Loading Tests"
        BASIC_TEST["test_basic_txt()"]
        STEREO_TEST["test_stereo()"]
        SPLIT_DIR["test_audio_directory()"]
        SHORT_SEG["test_short_segments()"]
    end
    
    subgraph "Text Processing Tests"
        WEIRD_WORDS["test_weird_words()"]
        PUNCTUATED["test_punctuated()"]
        JAPANESE["test_japanese()"]
        XSAMPA["test_xsampa_corpus()"]
    end
    
    subgraph "Core Classes Tested"
        ACOUSTIC_CORPUS["AcousticCorpus"]
        ACOUSTIC_WITH_PRON["AcousticCorpusWithPronunciations"]
        TEXT_CORPUS["TextCorpus"]
        DICT_TEXT_CORPUS["DictionaryTextCorpus"]
    end
    
    MP3_TEST --> ACOUSTIC_CORPUS
    BASIC_TEST --> ACOUSTIC_CORPUS
    STEREO_TEST --> ACOUSTIC_CORPUS
    WEIRD_WORDS --> ACOUSTIC_WITH_PRON
    JAPANESE --> DICT_TEXT_CORPUS
```

Sources: [tests/test_corpus.py:17-643]()

### Dictionary Management Tests

Tests in `test_dict.py` focus on dictionary loading, phone set detection, and multilingual support:

```mermaid
graph TB
    subgraph "Dictionary Format Tests"
        ABSTRACT["test_abstract()"]
        TABBED["test_tabbed()"]
        MIXED["test_mixed_dictionary()"]
        EXTRA_ANNOTATIONS["test_extra_annotations()"]
    end
    
    subgraph "Phone Set Tests"
        ENGLISH_ARPA["test_english_clitics()"]
        ENGLISH_IPA["test_english_mfa()"]
        MANDARIN["test_mandarin_pinyin()"]
        VIETNAMESE["test_vietnamese_tones()"]
    end
    
    subgraph "Configuration Tests"
        MULTISPEAKER["test_multispeaker_config()"]
        POSITION_DEP["position_dependent_phones"]
    end
    
    subgraph "Core Class Tested"
        MULTI_DICT["MultispeakerDictionary"]
    end
    
    ABSTRACT --> MULTI_DICT
    ENGLISH_ARPA --> MULTI_DICT
    MULTISPEAKER --> MULTI_DICT
    VIETNAMESE --> MULTI_DICT
```

Sources: [tests/test_dict.py:8-239]()

## Running Tests

### Basic Test Execution

To run the full test suite:

```bash
pytest tests/
```

To run specific test categories:

```bash
# Corpus tests only
pytest tests/test_corpus.py

# Dictionary tests only  
pytest tests/test_dict.py

# Specific test function
pytest tests/test_corpus.py::test_basic_txt
```

### Test Configuration

Tests use environment variables and configuration profiles:

| Configuration | Default Value | Purpose |
|---------------|---------------|---------|
| `MFA_PROFILE` | "test" | Isolates test configuration |
| `config.USE_POSTGRES` | True | Database backend selection |
| `config.NUM_JOBS` | 2 | Parallel processing limit |
| `config.USE_MP` | True | Multiprocessing enablement |
| `config.DEBUG` | True | Debug output enablement |

Sources: [tests/conftest.py:18-88]()

## Code Organization Patterns

MFA uses several key architectural patterns that developers should understand:

### Mixin-Based Architecture

The codebase extensively uses mixin classes to compose functionality:

```mermaid
graph TB
    subgraph "Base Mixins"
        DATABASE_MIXIN["DatabaseMixin"]
        CORPUS_MIXIN["CorpusMixin"] 
        DICT_MIXIN["MultispeakerDictionaryMixin"]
        ACOUSTIC_MIXIN["AcousticCorpusMixin"]
    end
    
    subgraph "Composed Classes"
        ACOUSTIC_CORPUS["AcousticCorpus"]
        ACOUSTIC_WITH_PRON["AcousticCorpusWithPronunciations"]
        TEXT_CORPUS["TextCorpus"]
        ALIGNER["CorpusAligner"]
    end
    
    subgraph "Processing Functions"
        FEATURE_EXTRACTION["Feature Extraction"]
        ALIGNMENT["Alignment Processing"]
        MODEL_TRAINING["Model Training"]
    end
    
    DATABASE_MIXIN --> CORPUS_MIXIN
    CORPUS_MIXIN --> ACOUSTIC_MIXIN
    ACOUSTIC_MIXIN --> ACOUSTIC_CORPUS
    
    ACOUSTIC_CORPUS --> ACOUSTIC_WITH_PRON
    DICT_MIXIN --> ACOUSTIC_WITH_PRON
    
    ACOUSTIC_CORPUS --> ALIGNER
    ALIGNER --> FEATURE_EXTRACTION
    ALIGNER --> ALIGNMENT
    ALIGNER --> MODEL_TRAINING
```

Sources: [tests/test_corpus.py:6-14]()

### Database Session Management

The codebase uses SQLAlchemy with careful session management patterns:

```python
# Example session usage pattern from tests
with corpus.session() as session:
    # Database operations
    corpus.add_speaker(new_speaker, session)
    corpus.add_file(new_file, session)
    session.commit()
```

Sources: [tests/test_corpus.py:35-52]()

## Build and Packaging

### Setup Configuration

The build system uses `setuptools-scm` for automatic versioning:

```mermaid
graph LR
    subgraph "Build Configuration"
        SETUP_PY["setup.py"]
        SETUPTOOLS_SCM["setuptools_scm"]
        SETUP_CALL["setup()"]
    end
    
    subgraph "Version Management"
        GIT_TAGS["Git Tags"]
        AUTO_VERSION["Automatic Versioning"]
        PKG_VERSION["Package Version"]
    end
    
    subgraph "Distribution"
        WHEEL["Wheel Package"]
        SDIST["Source Distribution"]
        PYPI["PyPI Upload"]
    end
    
    SETUP_PY --> SETUPTOOLS_SCM
    SETUPTOOLS_SCM --> SETUP_CALL
    
    GIT_TAGS --> AUTO_VERSION
    AUTO_VERSION --> PKG_VERSION
    
    SETUP_CALL --> WHEEL
    SETUP_CALL --> SDIST
    WHEEL --> PYPI
    SDIST --> PYPI
```

Sources: [setup.py:1-5]()

### Development Dependencies

For development work, additional dependencies beyond the runtime requirements are needed:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| Testing | pytest, mock | Test execution and mocking |
| Database | SQLAlchemy, PostgreSQL | Database operations |
| Audio Processing | librosa, soundfile | Audio format support |
| External Tools | Kaldi, SpeechBrain | Core processing engines |

Sources: [tests/conftest.py:7-14]()

## Contributing Workflow

### Development Process

1. **Environment Setup**: Install development dependencies and configure test database
2. **Feature Development**: Implement changes following the mixin-based architecture patterns
3. **Test Addition**: Add appropriate tests in the relevant test files
4. **Test Execution**: Run full test suite to ensure no regressions
5. **Documentation**: Update relevant documentation for API changes

### Key Development Guidelines

- Follow the existing mixin-based architecture patterns
- Ensure proper database session management
- Add comprehensive test coverage for new functionality
- Use the existing fixture system for test data
- Maintain compatibility with both PostgreSQL and SQLite backends

Sources: [tests/conftest.py:1-1213](), [tests/test_corpus.py:1-643](), [tests/test_dict.py:1-239]()

---

