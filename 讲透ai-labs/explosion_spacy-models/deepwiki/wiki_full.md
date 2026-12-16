# Page: Overview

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

# Page: Model Management System

# Model Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compatibility.json](compatibility.json)
- [meta/de_pytt_bertbasecased_lg-2.1.0.json](meta/de_pytt_bertbasecased_lg-2.1.0.json)
- [meta/en_pytt_bertbaseuncased_lg-2.1.0.json](meta/en_pytt_bertbaseuncased_lg-2.1.0.json)
- [meta/en_pytt_robertabase_lg-2.1.0.json](meta/en_pytt_robertabase_lg-2.1.0.json)
- [meta/en_pytt_xlnetbasecased_lg-2.1.0.json](meta/en_pytt_xlnetbasecased_lg-2.1.0.json)
- [shortcuts-v2.json](shortcuts-v2.json)
- [tests/lang/ru/__init__.py](tests/lang/ru/__init__.py)
- [tests/lang/ru/test_ner.py](tests/lang/ru/test_ner.py)
- [tests/lang/ru/test_parser.py](tests/lang/ru/test_parser.py)

</details>



The Model Management System serves as the central coordination layer for spaCy model distribution, compatibility tracking, and discovery. This system ensures that users can reliably install, discover, and load compatible spaCy models across different spaCy versions while providing a seamless user experience through automated compatibility resolution and convenient model shortcuts.

For information about the testing and validation of these models, see [Testing Infrastructure](#3). For details about the specific model configurations and metadata structure, see [Model Metadata System](#4).

## System Architecture

The Model Management System consists of three primary components that work together to provide comprehensive model lifecycle management:

```mermaid
graph TB
    subgraph "Core Management Components"
        COMPAT["compatibility.json<br/>Central compatibility registry"]
        SHORTCUTS["shortcuts-v2.json<br/>Language shortcuts mapping"]
        META["meta/*.json<br/>Model metadata files"]
    end
    
    subgraph "User Interface"
        SPACY_DOWNLOAD["spacy download command"]
        SPACY_LOAD["spacy.load() function"]
        PIP_INSTALL["pip install command"]
    end
    
    subgraph "Distribution Infrastructure"
        GITHUB_RELEASES["GitHub Releases<br/>.whl and .tar.gz files"]
        PYPI["PyPI packages"]
    end
    
    COMPAT --> SPACY_DOWNLOAD
    SHORTCUTS --> SPACY_LOAD
    META --> GITHUB_RELEASES
    
    SPACY_DOWNLOAD --> GITHUB_RELEASES
    PIP_INSTALL --> PYPI
    PYPI --> GITHUB_RELEASES
    
    GITHUB_RELEASES --> SPACY_LOAD
```

**Sources:** [compatibility.json:1-1300](), [shortcuts-v2.json:1-14](), [meta/en_pytt_robertabase_lg-2.1.0.json:1-18]()

## Compatibility Management System

The `compatibility.json` file serves as the authoritative registry for version compatibility between spaCy versions and model releases. This system supports spaCy versions from 3.0 through 3.8, maintaining backward compatibility while enabling new model releases.

### Compatibility Structure

```mermaid
graph LR
    subgraph "spaCy Versions"
        V38["3.8"]
        V37["3.7"]
        V36["3.6"]
        V30["3.0.9"]
    end
    
    subgraph "Model Compatibility Arrays"
        EN_SM["en_core_web_sm<br/>['3.8.0']"]
        EN_MD["en_core_web_md<br/>['3.8.0']"]
        EN_LG["en_core_web_lg<br/>['3.7.1', '3.7.0']"]
        EN_TRF["en_core_web_trf<br/>['3.7.3', '3.7.2']"]
    end
    
    V38 --> EN_SM
    V38 --> EN_MD
    V37 --> EN_LG
    V37 --> EN_TRF
```

The compatibility mapping follows this structure:

| spaCy Version | Compatible Models | Model Versions |
|---------------|-------------------|----------------|
| `3.8` | 65+ models | Latest releases (3.8.0) |
| `3.7` | 65+ models | Mixed versions (3.7.0-3.7.3) |
| `3.6` | 65+ models | Stable versions (3.6.0-3.6.1) |
| `3.0.x` | Core models only | Legacy versions (3.0.0) |

**Sources:** [compatibility.json:2-88](), [compatibility.json:105-108](), [compatibility.json:380-383]()

### Version Resolution Algorithm

The system handles multiple model versions per spaCy release, enabling patch releases and model updates:

```mermaid
flowchart TD
    USER_REQUEST["User requests model"] --> CHECK_SPACY["Check spaCy version"]
    CHECK_SPACY --> LOOKUP_COMPAT["Lookup in compatibility.json"]
    LOOKUP_COMPAT --> MULTIPLE_VERSIONS{"Multiple versions<br/>available?"}
    MULTIPLE_VERSIONS -->|Yes| SELECT_LATEST["Select latest compatible version"]
    MULTIPLE_VERSIONS -->|No| SINGLE_VERSION["Use single version"]
    SELECT_LATEST --> DOWNLOAD["Download model"]
    SINGLE_VERSION --> DOWNLOAD
    DOWNLOAD --> INSTALL["Install and register"]
```

**Sources:** [compatibility.json:105-108](), [compatibility.json:175-186]()

## Model Discovery System

The `shortcuts-v2.json` system provides convenient language-based model discovery, mapping ISO language codes to default model names for streamlined user experience.

### Language Shortcuts Mapping

The shortcuts system maintains a curated mapping of language codes to recommended models:

| Language Code | Default Model | Use Case |
|---------------|---------------|----------|
| `en` | `en_core_web_sm` | General English NLP |
| `de` | `de_core_news_sm` | German news processing |
| `es` | `es_core_news_sm` | Spanish text analysis |
| `xx` | `xx_ent_wiki_sm` | Multilingual entity recognition |

```mermaid
graph TB
    subgraph "User Interface"
        LANG_CODE["Language code: 'en'"]
        SPACY_LOAD_CALL["spacy.load('en')"]
    end
    
    subgraph "Resolution Process"
        SHORTCUTS_LOOKUP["shortcuts-v2.json lookup"]
        MODEL_NAME["Resolved: 'en_core_web_sm'"]
        COMPATIBILITY_CHECK["compatibility.json check"]
    end
    
    subgraph "Model Loading"
        MODEL_DOWNLOAD["Download if needed"]
        MODEL_INSTANCE["Return nlp object"]
    end
    
    LANG_CODE --> SPACY_LOAD_CALL
    SPACY_LOAD_CALL --> SHORTCUTS_LOOKUP
    SHORTCUTS_LOOKUP --> MODEL_NAME
    MODEL_NAME --> COMPATIBILITY_CHECK
    COMPATIBILITY_CHECK --> MODEL_DOWNLOAD
    MODEL_DOWNLOAD --> MODEL_INSTANCE
```

**Sources:** [shortcuts-v2.json:2-12]()

## Metadata Management System

The `meta/` directory contains JSON metadata files that define model characteristics, pipeline configurations, and requirements. Each model maintains its own metadata file following a standardized schema.

### Metadata Schema Structure

Model metadata files contain comprehensive information about model configuration:

```mermaid
graph TB
    subgraph "Core Metadata Fields"
        LANG["lang: Language code"]
        NAME["name: Model identifier"]
        VERSION["version: Model version"]
        SPACY_VERSION["spacy_version: Compatibility"]
    end
    
    subgraph "Pipeline Configuration"
        PIPELINE["pipeline: Component list"]
        REQUIREMENTS["requirements: Dependencies"]
        LANG_FACTORY["lang_factory: Factory name"]
    end
    
    subgraph "Distribution Info"
        DESCRIPTION["description: Model details"]
        SIZE["size: Download size"]
        SOURCES["sources: Training data"]
        LICENSE["license: Usage terms"]
    end
    
    LANG --> PIPELINE
    NAME --> PIPELINE
    VERSION --> REQUIREMENTS
    PIPELINE --> DESCRIPTION
```

### Model Type Classifications

The metadata system supports different model architectures and use cases:

| Model Type | Metadata Pattern | Example File |
|------------|------------------|--------------|
| Core Models | `{lang}_core_{domain}_{size}` | Standard NLP pipelines |
| Transformer Models | `{lang}_pytt_{model}_{size}` | PyTorch transformer models |
| Specialized Models | `{lang}_{task}_{domain}_{size}` | Task-specific models |

**Sources:** [meta/en_pytt_robertabase_lg-2.1.0.json:1-18](), [meta/en_pytt_bertbaseuncased_lg-2.1.0.json:1-16]()

### Pipeline Component Management

Model metadata defines the processing pipeline components and their execution order:

```mermaid
flowchart LR
    subgraph "Transformer Pipeline"
        SENTENCIZER["sentencizer"]
        WORDPIECER["pytt_wordpiecer"]
        TOK2VEC["pytt_tok2vec"]
    end
    
    subgraph "Standard Pipeline"
        TOKENIZER["tokenizer"]
        TAGGER["tagger"]
        PARSER["parser"]
        NER["ner"]
    end
    
    SENTENCIZER --> WORDPIECER
    WORDPIECER --> TOK2VEC
    
    TOKENIZER --> TAGGER
    TAGGER --> PARSER
    PARSER --> NER
```

**Sources:** [meta/en_pytt_robertabase_lg-2.1.0.json:14](), [meta/de_pytt_bertbasecased_lg-2.1.0.json:14]()

## Distribution Coordination

The Model Management System coordinates with external distribution infrastructure to ensure reliable model delivery and installation.

### Distribution Flow

```mermaid
sequenceDiagram
    participant USER as "User"
    participant SPACY as "spaCy CLI"
    participant COMPAT as "compatibility.json"
    participant GITHUB as "GitHub Releases"
    participant SYSTEM as "Local System"
    
    USER->>SPACY: spacy download en_core_web_sm
    SPACY->>COMPAT: Check compatibility
    COMPAT->>SPACY: Return compatible version
    SPACY->>GITHUB: Request model package
    GITHUB->>SPACY: Download .whl/.tar.gz
    SPACY->>SYSTEM: Install model
    SYSTEM->>SPACY: Confirm installation
    SPACY->>USER: Installation complete
```

The system maintains separation between version management (local) and package distribution (external), enabling flexible deployment strategies while ensuring version consistency.

**Sources:** [compatibility.json:1-1300](), [shortcuts-v2.json:1-14]()

---

# Page: Compatibility Management

# Compatibility Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compatibility.json](compatibility.json)
- [meta/de_pytt_bertbasecased_lg-2.1.0.json](meta/de_pytt_bertbasecased_lg-2.1.0.json)
- [meta/en_pytt_bertbaseuncased_lg-2.1.0.json](meta/en_pytt_bertbaseuncased_lg-2.1.0.json)
- [meta/en_pytt_robertabase_lg-2.1.0.json](meta/en_pytt_robertabase_lg-2.1.0.json)
- [meta/en_pytt_xlnetbasecased_lg-2.1.0.json](meta/en_pytt_xlnetbasecased_lg-2.1.0.json)

</details>



This document describes the compatibility management system that ensures proper version alignment between spaCy library versions and distributed model packages. The system maintains a centralized registry that maps spaCy versions to compatible model versions, enabling automatic version resolution during model installation and loading.

For information about model distribution mechanisms, see [Model Distribution](#2.2). For details about language-specific model shortcuts, see [Language Shortcuts](#2.3).

## Compatibility Registry Structure

The compatibility management system centers around the `compatibility.json` file, which serves as the authoritative source for version compatibility mappings across all spaCy models and library versions.

```mermaid
graph TB
    subgraph "Compatibility Registry"
        COMPAT[compatibility.json]
        SPACY_3_8["spacy.3.8"]
        SPACY_3_7["spacy.3.7"] 
        SPACY_3_6["spacy.3.6"]
        SPACY_DEV["spacy.3.x.0.dev0"]
        SPACY_OLDER["spacy.3.0.x - 3.5"]
    end
    
    subgraph "Model Categories"
        CORE_MODELS["Core Models<br/>ca_core_news_*, da_core_news_*<br/>de_core_news_*, en_core_web_*"]
        TRF_MODELS["Transformer Models<br/>*_trf variants<br/>ca_core_news_trf, en_core_web_trf"]
        SPECIALIZED["Specialized Models<br/>xx_ent_wiki_sm, xx_sent_ud_sm<br/>de_dep_news_trf, es_dep_news_trf"]
    end
    
    subgraph "Version Arrays"
        VERSION_SINGLE["Single Version<br/>['3.8.0']"]
        VERSION_MULTIPLE["Multiple Versions<br/>['3.7.1', '3.7.0']"]
        VERSION_PATCH["Patch Updates<br/>['3.7.3', '3.7.2']"]
    end
    
    COMPAT --> SPACY_3_8
    COMPAT --> SPACY_3_7
    COMPAT --> SPACY_3_6
    COMPAT --> SPACY_DEV
    COMPAT --> SPACY_OLDER
    
    SPACY_3_8 --> CORE_MODELS
    SPACY_3_8 --> TRF_MODELS
    SPACY_3_8 --> SPECIALIZED
    
    CORE_MODELS --> VERSION_SINGLE
    TRF_MODELS --> VERSION_MULTIPLE
    SPECIALIZED --> VERSION_PATCH
```

The registry follows a hierarchical structure where each spaCy version key contains a mapping of model names to arrays of compatible model versions. This design supports multiple model versions per spaCy version, enabling patch releases and incremental updates.

**Sources:** [compatibility.json:1-2000]()

## Version Mapping System

The compatibility system maps spaCy library versions to specific model version arrays, supporting both stable releases and development versions. The mapping enables precise version resolution during model installation and loading operations.

| spaCy Version | Model Coverage | Version Strategy |
|---------------|----------------|------------------|
| `3.8` | 87 models | Single version alignment (`3.8.0`) |
| `3.7` | 87 models | Multiple versions for core models (`3.7.1`, `3.7.0`) |
| `3.6` | 85 models | Patch updates for transformer models (`3.6.1`) |
| `3.x.0.dev0` | 10 models | Development builds for transformer models |
| `3.0.x` series | Legacy support | Backward compatibility maintenance |

The system handles several compatibility patterns:

**Standard Core Models:** Most models follow a direct version mapping where spaCy `3.8` corresponds to model version `3.8.0`.

```mermaid
graph LR
    subgraph "Standard Mapping"
        SPACY_VER["spacy==3.8"]
        MODEL_VER["model==3.8.0"]
        SPACY_VER --> MODEL_VER
    end
    
    subgraph "Multiple Version Support"
        SPACY_37["spacy==3.7"]
        MODEL_37_1["model==3.7.1"]
        MODEL_37_0["model==3.7.0"]
        SPACY_37 --> MODEL_37_1
        SPACY_37 --> MODEL_37_0
    end
    
    subgraph "Development Versions"
        SPACY_DEV["spacy==3.7.0.dev0"]
        MODEL_DEV_1["model==3.7.1"]
        MODEL_DEV_0["model==3.7.0"]
        SPACY_DEV --> MODEL_DEV_1
        SPACY_DEV --> MODEL_DEV_0
    end
```

**Transformer Model Updates:** Transformer models like `en_core_web_trf` often receive patch updates (`3.7.3`, `3.7.2`) to address specific issues while maintaining compatibility with the same spaCy version.

**Development Version Support:** The system includes `3.x.0.dev0` mappings for development builds, primarily covering transformer models that require early testing.

**Sources:** [compatibility.json:3-88](), [compatibility.json:89-174](), [compatibility.json:175-186]()

## Model Metadata Integration

The compatibility system integrates with individual model metadata files that specify spaCy version requirements. Each model's metadata file contains a `spacy_version` field that defines minimum version requirements, which must align with the compatibility registry.

```mermaid
graph TB
    subgraph "Compatibility Resolution"
        COMPAT_JSON["compatibility.json<br/>Central Registry"]
        META_FILES["meta/*.json<br/>Individual Model Metadata"]
        SPACY_VER_FIELD["spacy_version field<br/>Version requirements"]
    end
    
    subgraph "Version Validation"
        MIN_VERSION["Minimum Version<br/>'>=2.1.7', '>=3.0.0'"]
        COMPAT_ARRAY["Compatible Versions<br/>['3.8.0'], ['3.7.1', '3.7.0']"]
        RESOLUTION["Version Resolution<br/>Install-time validation"]
    end
    
    subgraph "Legacy Models"
        PYTT_MODELS["PyTorch Transformer Models<br/>en_pytt_*, de_pytt_*"]
        LEGACY_DEPS["Legacy Dependencies<br/>spacy-pytorch-transformers"]
        LEGACY_VER["Legacy Versions<br/>'>=2.1.7'"]
    end
    
    COMPAT_JSON --> RESOLUTION
    META_FILES --> SPACY_VER_FIELD
    SPACY_VER_FIELD --> MIN_VERSION
    
    MIN_VERSION --> RESOLUTION
    COMPAT_ARRAY --> RESOLUTION
    
    PYTT_MODELS --> LEGACY_DEPS
    LEGACY_DEPS --> LEGACY_VER
    LEGACY_VER --> RESOLUTION
```

**Model Metadata Structure:** Each model metadata file contains version requirements that complement the compatibility registry:

- `spacy_version`: Specifies minimum spaCy version (e.g., `">=2.1.7"`, `">=3.0.0"`)
- `version`: Model package version that must appear in compatibility registry
- `requirements`: Additional dependencies like `spacy-pytorch-transformers`

**Legacy Model Support:** Older PyTorch transformer models (e.g., `en_pytt_robertabase_lg`) maintain compatibility with spaCy 2.x versions and require additional dependencies.

**Sources:** [meta/en_pytt_robertabase_lg-2.1.0.json:7](), [meta/en_pytt_bertbaseuncased_lg-2.1.0.json:7](), [meta/de_pytt_bertbasecased_lg-2.1.0.json:7]()

## Compatibility Resolution Process

The compatibility resolution process determines which model versions are installable for a given spaCy environment. This process occurs during model installation via `spacy download` or direct pip installation.

```mermaid
sequenceDiagram
    participant USER as "User/System"
    participant SPACY as "spaCy Library"
    participant COMPAT as "compatibility.json"
    participant META as "Model Metadata"
    participant INSTALL as "Installation System"
    
    USER->>SPACY: "Request model installation"
    SPACY->>SPACY: "Detect spaCy version"
    SPACY->>COMPAT: "Query compatible versions"
    COMPAT->>SPACY: "Return version array"
    
    SPACY->>META: "Check model metadata"
    META->>SPACY: "Validate spacy_version requirement"
    
    alt Compatible Version Found
        SPACY->>INSTALL: "Install compatible version"
        INSTALL->>USER: "Installation successful"
    else No Compatible Version
        SPACY->>USER: "Compatibility error"
    end
    
    alt Multiple Compatible Versions
        SPACY->>SPACY: "Select latest version"
        SPACY->>INSTALL: "Install selected version"
    end
```

**Resolution Algorithm:**

1. **Environment Detection:** Determine installed spaCy version
2. **Registry Lookup:** Query `compatibility.json` for spaCy version key
3. **Model Availability:** Check if requested model exists in version mapping
4. **Version Selection:** Select appropriate model version from available array
5. **Metadata Validation:** Verify model metadata `spacy_version` requirements
6. **Installation Execution:** Proceed with installation if all checks pass

**Version Selection Strategy:** When multiple model versions are compatible with a spaCy version, the system typically selects the latest available version from the array.

**Error Handling:** Incompatible version requests result in clear error messages directing users to compatible alternatives or spaCy version upgrades.

**Sources:** [compatibility.json:1-2000]()

---

# Page: Model Distribution

# Model Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/README.md](tests/README.md)

</details>



This document covers the distribution system for spaCy models, including packaging formats, release mechanisms, and installation methods. It explains how pre-trained models are packaged as Python wheels and tarballs, distributed via GitHub releases, and installed through the `spacy download` command or direct `pip` installation.

For information about version compatibility between models and spaCy versions, see [Compatibility Management](#2.1). For language-specific model shortcuts, see [Language Shortcuts](#2.3).

## Distribution Architecture

The spaCy model distribution system operates through a multi-stage pipeline that transforms trained models into installable Python packages distributed via GitHub releases.

### Model Distribution Flow

```mermaid
flowchart TD
    TrainedModel["Trained Model"] --> Package["Model Packaging"]
    Package --> Formats["Package Formats"]
    
    Formats --> WHL["model.whl<br/>(Python Wheel)"]
    Formats --> TGZ["model.tar.gz<br/>(Source Distribution)"]
    
    WHL --> GitHubRelease["GitHub Releases<br/>github.com/explosion/spacy-models/releases"]
    TGZ --> GitHubRelease
    
    GitHubRelease --> SpacyDownload["python -m spacy download"]
    GitHubRelease --> PipInstall["pip install"]
    GitHubRelease --> ManualDownload["Manual Download"]
    
    SpacyDownload --> SpacyLoad["spacy.load()"]
    PipInstall --> SpacyLoad
    ManualDownload --> SpacyLoad
    
    SpacyLoad --> UserCode["User Application"]
```

Sources: [README.md:1-148]()

### GitHub Release URL Structure

The distribution system uses a consistent URL pattern for accessing model packages:

```mermaid
flowchart LR
    BaseURL["https://github.com/explosion/spacy-models/releases/download/"]
    ModelVersion["MODEL_NAME-VERSION/"]
    PackageFile["MODEL_NAME-VERSION.FORMAT"]
    
    BaseURL --> ModelVersion
    ModelVersion --> PackageFile
    
    PackageFile --> WheelExample["en_core_web_sm-3.0.0-py3-none-any.whl"]
    PackageFile --> TarExample["en_core_web_sm-3.0.0.tar.gz"]
```

Sources: [README.md:100-101]()

## Package Formats

Models are distributed in two standard Python package formats, each serving different installation scenarios.

### Python Wheel (.whl)

Python wheels are the preferred binary distribution format:
- Pre-built and ready for installation
- Faster installation process
- Platform-specific naming: `{model}-{version}-py3-none-any.whl`
- Contains compiled package structure

### Source Distribution (.tar.gz)

Tarball archives contain the complete source package:
- Includes `setup.py` for installation
- Contains all model data and metadata
- Can be installed on any platform
- Larger file size due to uncompressed structure

Sources: [README.md:14-15](), [README.md:97-101]()

## Installation Methods

The distribution system supports multiple installation pathways to accommodate different user needs and deployment scenarios.

### spacy download Command

The recommended installation method uses spaCy's built-in download command:

```bash
python -m spacy download en_core_web_sm
```

This command:
- Automatically selects the best-matching model version for the installed spaCy version
- Downloads from GitHub releases
- Installs as a Python package
- Creates model shortcuts for `spacy.load()`

### Direct pip Installation

Models can be installed directly using `pip` with various source types:

| Installation Source | Command Example |
|---------------------|-----------------|
| Local wheel file | `pip install /path/to/en_core_web_sm-3.0.0-py3-none-any.whl` |
| Local tarball | `pip install /path/to/en_core_web_sm-3.0.0.tar.gz` |
| Remote wheel URL | `pip install https://github.com/.../en_core_web_sm-3.0.0-py3-none-any.whl` |
| Remote tarball URL | `pip install https://github.com/.../en_core_web_sm-3.0.0.tar.gz` |

### Manual Installation

For custom deployment scenarios, models can be downloaded and installed manually:

1. Download archive from GitHub releases
2. Extract to desired location
3. Install using `pip install` with local path
4. Load via `spacy.load()` with model name or path

Sources: [README.md:22-24](), [README.md:94-102](), [README.md:127-146]()

## Package Structure

Each model package follows a standardized directory structure that enables consistent installation and loading across different models.

### Archive Contents

```mermaid
flowchart TD
    Archive["model-version.tar.gz"] --> Root["Archive Root"]
    
    Root --> SetupPy["setup.py<br/>(pip installation script)"]
    Root --> MetaJson["meta.json<br/>(pipeline metadata copy)"]
    Root --> ModelPkg["model_package/<br/>(main package directory)"]
    
    ModelPkg --> InitPy["__init__.py<br/>(package initialization)"]
    ModelPkg --> ModelData["model-version/<br/>(pipeline data directory)"]
    
    ModelData --> ConfigCfg["config.cfg<br/>(pipeline configuration)"]
    ModelData --> MetaJson2["meta.json<br/>(pipeline metadata)"]
    ModelData --> Components["component directories<br/>(tok2vec, tagger, parser, ner, etc.)"]
```

### Package Installation Integration

The package structure integrates with Python's import system:

```mermaid
flowchart LR
    PipInstall["pip install model.whl"] --> SitePackages["site-packages/model_name/"]
    SitePackages --> ImportModel["import model_name"]
    ImportModel --> LoadMethod["model_name.load()"]
    LoadMethod --> NLPObject["spacy.Language object"]
    
    SpacyLoad["spacy.load('model_name')"] --> NLPObject
```

Sources: [README.md:136-146](), [README.md:115-125]()

## Integration with spaCy Library

The distribution system seamlessly integrates with spaCy's model loading infrastructure to provide multiple access patterns.

### Model Loading Methods

| Method | Code Example | Use Case |
|--------|--------------|----------|
| Name-based loading | `spacy.load("en_core_web_sm")` | Standard usage with installed models |
| Direct import | `import en_core_web_sm; nlp = en_core_web_sm.load()` | Explicit model import |
| Path-based loading | `spacy.load("/path/to/model")` | Custom model locations |

### Loading Resolution Process

```mermaid
flowchart TD
    SpacyLoad["spacy.load(model_identifier)"] --> CheckType["Check identifier type"]
    
    CheckType --> IsName["Model name?<br/>(e.g., 'en_core_web_sm')"]
    CheckType --> IsPath["File path?<br/>(e.g., '/path/to/model')"]
    
    IsName --> ImportModule["Import installed package"]
    IsPath --> LoadFromPath["Load from directory"]
    
    ImportModule --> CallLoad["module.load()"]
    LoadFromPath --> DirectLoad["Direct model loading"]
    
    CallLoad --> NLPObject["spacy.Language object"]
    DirectLoad --> NLPObject
```

### Runtime Model Discovery

The spaCy library discovers installed models through Python's package management system:
- Models installed via `pip` appear in `site-packages`
- Model packages contain `__init__.py` with `load()` function
- `spacy.load()` can import and instantiate models dynamically

Sources: [README.md:104-125](), [README.md:109-113](), [README.md:119-124]()

## GitHub Releases System

The GitHub releases system serves as the central distribution hub for all spaCy models, providing version control and public access to model packages.

### Release Structure

Each model version creates a dedicated GitHub release containing both package formats:

```mermaid
flowchart LR
    Release["GitHub Release<br/>'en_core_web_sm-3.0.0'"] --> Assets["Release Assets"]
    
    Assets --> Wheel["en_core_web_sm-3.0.0-py3-none-any.whl"]
    Assets --> Tarball["en_core_web_sm-3.0.0.tar.gz"]
    
    Release --> Metadata["Release Metadata"]
    Metadata --> ReleaseNotes["Release Notes"]
    Metadata --> VersionTag["Version Tag"]
    Metadata --> PublishDate["Publication Date"]
```

### Distribution Benefits

The GitHub releases approach provides several advantages:
- **Version History**: Complete historical record of all model versions
- **Binary Distribution**: Efficient storage of large model files outside git repository
- **Public Access**: Direct download URLs for automated installation
- **Release Management**: Structured versioning and release notes

The system avoids storing large binary model files directly in the git repository while maintaining public accessibility and version control.

Sources: [README.md:5-16](), [README.md:86-87](), [README.md:130-132]()

---

# Page: Language Shortcuts

# Language Shortcuts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shortcuts-v2.json](shortcuts-v2.json)
- [tests/lang/ru/__init__.py](tests/lang/ru/__init__.py)
- [tests/lang/ru/test_ner.py](tests/lang/ru/test_ner.py)
- [tests/lang/ru/test_parser.py](tests/lang/ru/test_parser.py)

</details>



## Purpose and Scope

The Language Shortcuts system provides a convenient mapping from two-letter language codes to default model names, enabling users to load spaCy models using simple language identifiers instead of remembering full model names. This system bridges user-friendly language codes like `"en"` to specific model identifiers like `"en_core_web_sm"`.

For information about model compatibility and version management, see [Compatibility Management](#2.1). For details about how models are distributed and installed, see [Model Distribution](#2.2).

## Shortcuts Mapping System

The shortcuts system centers around the `shortcuts-v2.json` file, which contains a simple key-value mapping from language codes to default model names.

### shortcuts-v2.json Structure

The shortcuts file defines direct mappings between ISO language codes and default small models:

```mermaid
graph LR
    subgraph "shortcuts-v2.json"
        EN["\"en\""] --> EN_MODEL["\"en_core_web_sm\""]
        DE["\"de\""] --> DE_MODEL["\"de_core_news_sm\""]
        ES["\"es\""] --> ES_MODEL["\"es_core_news_sm\""]
        PT["\"pt\""] --> PT_MODEL["\"pt_core_news_sm\""]
        FR["\"fr\""] --> FR_MODEL["\"fr_core_news_sm\""]
        IT["\"it\""] --> IT_MODEL["\"it_core_news_sm\""]
        NL["\"nl\""] --> NL_MODEL["\"nl_core_news_sm\""]
        EL["\"el\""] --> EL_MODEL["\"el_core_news_sm\""]
        NB["\"nb\""] --> NB_MODEL["\"nb_core_news_sm\""]
        LT["\"lt\""] --> LT_MODEL["\"lt_core_news_sm\""]
        XX["\"xx\""] --> XX_MODEL["\"xx_ent_wiki_sm\""]
    end
```

Sources: [shortcuts-v2.json:1-13]()

### Language Coverage

The current shortcuts system supports 11 languages with their corresponding default models:

| Language Code | Language | Default Model | Model Type |
|---------------|----------|---------------|------------|
| `en` | English | `en_core_web_sm` | Core web model |
| `de` | German | `de_core_news_sm` | Core news model |
| `es` | Spanish | `es_core_news_sm` | Core news model |
| `pt` | Portuguese | `pt_core_news_sm` | Core news model |
| `fr` | French | `fr_core_news_sm` | Core news model |
| `it` | Italian | `it_core_news_sm` | Core news model |
| `nl` | Dutch | `nl_core_news_sm` | Core news model |
| `el` | Greek | `el_core_news_sm` | Core news model |
| `nb` | Norwegian Bokmål | `nb_core_news_sm` | Core news model |
| `lt` | Lithuanian | `lt_core_news_sm` | Core news model |
| `xx` | Multilingual | `xx_ent_wiki_sm` | Entity-only model |

Sources: [shortcuts-v2.json:2-12]()

## Integration with spaCy Loading System

The shortcuts system integrates with spaCy's model loading infrastructure to provide transparent language-code-based model loading:

```mermaid
graph TD
    USER_CODE["spacy.load(\"en\")"] --> SPACY_LOAD["spacy.load()"]
    SPACY_LOAD --> SHORTCUT_LOOKUP["shortcuts-v2.json lookup"]
    SHORTCUT_LOOKUP --> RESOLVE_NAME["Resolve \"en\" → \"en_core_web_sm\""]
    RESOLVE_NAME --> LOAD_MODEL["Load en_core_web_sm"]
    LOAD_MODEL --> NLP_OBJECT["NLP pipeline object"]
    
    subgraph "Fallback Behavior"
        SHORTCUT_LOOKUP --> DIRECT_LOAD["Direct model name loading"]
        DIRECT_LOAD --> LOAD_MODEL
    end
```

Sources: [shortcuts-v2.json:1-13]()

## Model Selection Strategy

The shortcuts system implements a consistent model selection strategy across languages:

### Default Size Selection
All shortcuts point to small (`_sm`) model variants, prioritizing:
- **Fast loading times** for development and experimentation
- **Lower memory footprint** for resource-constrained environments
- **Consistent baseline performance** across languages

### Model Type Patterns
Two primary model types are used as defaults:

1. **Core Web Models**: Used for English (`en_core_web_sm`)
   - Trained on web text data
   - Balanced for general-purpose usage

2. **Core News Models**: Used for most other languages (`*_core_news_sm`)
   - Trained on news corpora
   - Optimized for formal text processing

3. **Entity Models**: Used for multilingual scenarios (`xx_ent_wiki_sm`)
   - Specialized for named entity recognition
   - Trained on Wikipedia data

Sources: [shortcuts-v2.json:2-12]()

## Relationship to Model Management System

The shortcuts system connects to other components of the model management infrastructure:

```mermaid
graph TB
    subgraph "Model Discovery"
        SHORTCUTS["shortcuts-v2.json"] --> DEFAULT_MODELS["Default model resolution"]
    end
    
    subgraph "Model Registry"
        COMPATIBILITY["compatibility.json"] --> VERSION_CHECK["Version compatibility check"]
        META_FILES["meta/*.json"] --> PIPELINE_INFO["Pipeline configuration"]
    end
    
    subgraph "User Interface"
        SPACY_DOWNLOAD["spacy download en"] --> SHORTCUTS
        SPACY_LOAD["spacy.load(\"en\")"] --> SHORTCUTS
    end
    
    DEFAULT_MODELS --> VERSION_CHECK
    DEFAULT_MODELS --> PIPELINE_INFO
    VERSION_CHECK --> MODEL_LOADING["Actual model loading"]
    PIPELINE_INFO --> MODEL_LOADING
```

Sources: [shortcuts-v2.json:1-13]()

The shortcuts system serves as the entry point for language-based model discovery, working in coordination with the compatibility system ([Compatibility Management](#2.1)) and model metadata system ([Model Metadata System](#4)) to ensure users can easily access appropriate models for their target languages.

---

# Page: Testing Infrastructure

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

# Page: Core Testing Framework

# Core Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/lang/de/test_vocab.py](tests/lang/de/test_vocab.py)
- [tests/lang/en/test_vocab.py](tests/lang/en/test_vocab.py)
- [tests/requirements.txt](tests/requirements.txt)
- [tests/test_common.py](tests/test_common.py)

</details>



## Purpose and Scope

The Core Testing Framework provides the pytest-based infrastructure for validating spaCy models across all languages and model types. It establishes common test patterns, fixtures, and configuration mechanisms that ensure consistent quality validation. For performance benchmarking and thresholds, see [Performance Standards](#3.2). For language-specific test implementations, see [Language-Specific Testing](#3.3).

## Architecture Overview

```mermaid
graph TB
    subgraph "pytest Configuration Layer"
        conftest["conftest.py"]
        requirements["requirements.txt"]
    end
    
    subgraph "Core Test Framework"
        test_common["test_common.py"]
        example_text["example_text fixture"]
        sanity_checks["Component sanity checks"]
    end
    
    subgraph "Component Testing"
        requires_parser["@pytest.mark.requires('parser')"]
        requires_tagger["@pytest.mark.requires('tagger')"]
        requires_ner["@pytest.mark.requires('ner')"]
        requires_morphologizer["@pytest.mark.requires('morphologizer')"]
    end
    
    subgraph "Model Fixtures"
        NLP_session["NLP (session scope)"]
        nlp_function["nlp (function scope)"]
        lang_fixture["lang fixture"]
    end
    
    subgraph "Test Collection Logic"
        pytest_ignore_collect["pytest_ignore_collect()"]
        pytest_collection_modifyitems["pytest_collection_modifyitems()"]
        corpus_evaluation_config["corpus_evaluation_config"]
    end
    
    conftest --> NLP_session
    conftest --> nlp_function
    conftest --> lang_fixture
    conftest --> pytest_ignore_collect
    conftest --> pytest_collection_modifyitems
    conftest --> corpus_evaluation_config
    
    test_common --> example_text
    test_common --> sanity_checks
    test_common --> requires_parser
    test_common --> requires_tagger
    test_common --> requires_ner
    test_common --> requires_morphologizer
    
    NLP_session --> test_common
    example_text --> sanity_checks
```

Sources: [tests/conftest.py:1-164](), [tests/test_common.py:1-166](), [tests/requirements.txt:1-2]()

## Test Configuration System

The test configuration system in `conftest.py` provides the foundation for model-agnostic testing through command-line options and dynamic test collection.

### Command Line Options

The framework accepts model-specific configuration through pytest command-line options:

| Option | Purpose | Example |
|--------|---------|---------|
| `--model` | Model name to test | `en_core_web_sm` |
| `--lang` | Model language | `en` |
| `--has-parser` | Model has parser component | Boolean flag |
| `--has-tagger` | Model has tagger component | Boolean flag |
| `--has-ner` | Model has NER component | Boolean flag |
| `--has-morphologizer` | Model has morphologizer | Boolean flag |
| `--has-lemmatizer` | Model has lemmatizer | Boolean flag |
| `--has-vectors` | Model has word vectors | Boolean flag |
| `--has-segmenter` | Model has segmenter | Boolean flag |

```mermaid
graph LR
    subgraph "Command Line Interface"
        model_opt["--model en_core_web_sm"]
        lang_opt["--lang en"]
        parser_opt["--has-parser"]
        tagger_opt["--has-tagger"]
        ner_opt["--has-ner"]
        morph_opt["--has-morphologizer"]
    end
    
    subgraph "Option Mapping"
        OPT_MAPPING["OPT_MAPPING dict"]
    end
    
    subgraph "Test Collection"
        pytest_ignore_collect["pytest_ignore_collect()"]
        pytest_collection_modifyitems["pytest_collection_modifyitems()"]
    end
    
    model_opt --> OPT_MAPPING
    lang_opt --> OPT_MAPPING
    parser_opt --> OPT_MAPPING
    tagger_opt --> OPT_MAPPING
    ner_opt --> OPT_MAPPING
    morph_opt --> OPT_MAPPING
    
    OPT_MAPPING --> pytest_ignore_collect
    OPT_MAPPING --> pytest_collection_modifyitems
```

Sources: [tests/conftest.py:17-35](), [tests/conftest.py:38-50]()

### Dynamic Test Collection

The framework implements intelligent test collection that skips irrelevant tests based on model capabilities:

- **Language filtering**: [tests/conftest.py:52-65]() skips language-specific tests for non-matching languages
- **Component filtering**: [tests/conftest.py:67-75]() skips tests for components not present in the model
- **Performance evaluation setup**: [tests/conftest.py:101-164]() generates parameterized tests for corpus evaluation

Sources: [tests/conftest.py:52-75](), [tests/conftest.py:101-164]()

## Model Fixtures

The framework provides three core fixtures for accessing loaded models:

### Session-Scoped NLP Fixture

```python
@pytest.fixture(scope="session")
def NLP(request):
    name = request.config.getoption(OPT_MODEL)
    return spacy.load(name)
```

The `NLP` fixture loads the model once per test session, providing efficient access for tests that don't modify the model state.

### Function-Scoped nlp Fixture

```python
@pytest.fixture
def nlp(request):
    name = request.config.getoption(OPT_MODEL)
    return spacy.load(name)
```

The `nlp` fixture creates a fresh model instance for each test function, ensuring test isolation when needed.

### Language Fixture

```python
@pytest.fixture(scope="session") 
def lang(request):
    return request.config.getoption(OPT_LANG)
```

Sources: [tests/conftest.py:84-99]()

## Common Test Framework

The `test_common.py` file implements cross-language validation tests that verify fundamental model functionality.

### Example Text Generation

```mermaid
graph TB
    subgraph "example_text Fixture"
        import_examples["importlib.import_module('spacy.lang.{lang}.examples')"]
        fallback_sentences["Fallback: 'This is a sentence.'"]
        punct_fix["Punctuation fixing logic"]
        lang_specific["Language-specific handling"]
    end
    
    subgraph "Language Handling"
        ja_zh["Japanese/Chinese: add '。'"]
        other_langs["Other languages: add '.'"]
        sent_sep["Sentence separator logic"]
    end
    
    import_examples --> punct_fix
    fallback_sentences --> punct_fix
    punct_fix --> lang_specific
    lang_specific --> ja_zh
    lang_specific --> other_langs
    lang_specific --> sent_sep
```

The `example_text` fixture [tests/test_common.py:9-31]() dynamically generates appropriate test text for each language, handling language-specific punctuation and sentence separation rules.

Sources: [tests/test_common.py:9-31]()

### Component-Based Testing

The framework uses pytest markers to conditionally run tests based on model capabilities:

```mermaid
graph TB
    subgraph "Component Markers"
        requires_parser["@pytest.mark.requires('parser')"]
        requires_tagger["@pytest.mark.requires('tagger')"]
        requires_ner["@pytest.mark.requires('ner')"]
        requires_morphologizer["@pytest.mark.requires('morphologizer')"]
    end
    
    subgraph "Test Functions"
        test_parser["test_common_parser()"]
        test_tagger["test_common_tagger()"]
        test_ner["test_common_ner()"]
        test_morphologizer["test_common_morphologizer()"]
    end
    
    subgraph "Validation Logic"
        pipe_names_check["'component' in NLP.pipe_names"]
        annotation_check["doc.has_annotation(ANNOTATION_TYPE)"]
        label_validation["Label subset validation"]
    end
    
    requires_parser --> test_parser
    requires_tagger --> test_tagger
    requires_ner --> test_ner
    requires_morphologizer --> test_morphologizer
    
    test_parser --> pipe_names_check
    test_tagger --> pipe_names_check
    test_ner --> pipe_names_check
    test_morphologizer --> pipe_names_check
    
    pipe_names_check --> annotation_check
    annotation_check --> label_validation
```

Sources: [tests/test_common.py:53-101]()

### Sanity Check Framework

The framework implements comprehensive sanity checks for each component:

#### Parser Sanity Checks
- **Sentence segmentation**: [tests/test_common.py:142-143]() verifies multiple sentences are detected
- **Label validation**: [tests/test_common.py:144-149]() ensures dependency labels are subsets of model metadata
- **Non-empty labels**: [tests/test_common.py:63-68]() validates that dependency labels aren't empty

#### Tagger Sanity Checks  
- **Label validation**: [tests/test_common.py:131-136]() ensures POS tags match model metadata
- **Non-empty tags**: [tests/test_common.py:83-87]() validates that POS tags aren't empty

#### NER Sanity Checks
- **Label validation**: [tests/test_common.py:155-160]() ensures entity labels match model metadata

Sources: [tests/test_common.py:128-161]()

## Test Execution Flow

```mermaid
graph TB
    subgraph "Test Discovery"
        pytest_start["pytest execution begins"]
        collect_phase["Collection phase"]
        ignore_collect["pytest_ignore_collect()"]
        modify_items["pytest_collection_modifyitems()"]
    end
    
    subgraph "Test Filtering"
        lang_filter["Language-based filtering"]
        component_filter["Component-based filtering"]  
        marker_processing["@pytest.mark.requires processing"]
    end
    
    subgraph "Test Execution"
        fixture_setup["Fixture setup (NLP, nlp, lang)"]
        common_tests["Common test execution"]
        lang_specific["Language-specific tests"]
        corpus_eval["Corpus evaluation tests"]
    end
    
    subgraph "Reporting"
        report_header["pytest_report_header()"]
        test_results["Test results output"]
    end
    
    pytest_start --> collect_phase
    collect_phase --> ignore_collect
    ignore_collect --> modify_items
    modify_items --> lang_filter
    
    lang_filter --> component_filter
    component_filter --> marker_processing
    marker_processing --> fixture_setup
    
    fixture_setup --> common_tests
    fixture_setup --> lang_specific
    fixture_setup --> corpus_eval
    
    common_tests --> report_header
    lang_specific --> report_header
    corpus_eval --> report_header
    report_header --> test_results
```

The test execution follows a structured flow:

1. **Collection Phase**: [tests/conftest.py:52-75]() filters tests based on language and model components  
2. **Marker Processing**: [tests/conftest.py:67-75]() skips tests for unavailable components
3. **Fixture Setup**: [tests/conftest.py:84-99]() provides model and language fixtures
4. **Test Execution**: [tests/test_common.py:34-166]() runs common validation tests
5. **Reporting**: [tests/conftest.py:77-82]() provides test run metadata

Sources: [tests/conftest.py:52-82](), [tests/conftest.py:84-99](), [tests/test_common.py:34-166]()

## Core Validation Tests

The framework implements essential validation tests that every model must pass:

| Test Category | Function | Purpose |
|---------------|----------|---------|
| Basic functionality | `test_common_installs` | Verifies model loads without errors |
| Tokenization | `test_common_doc_tokens` | Validates Doc and Token object creation |
| Lexical attributes | `test_common_vocab_lex_attrs` | Tests basic lexical properties |
| Parser validation | `test_common_parser` | Verifies parser component and annotations |
| Tagger validation | `test_common_tagger` | Verifies tagger component and annotations |
| NER validation | `test_common_ner` | Verifies NER component presence |
| Edge cases | `test_common_issue1242_issue1380` | Tests empty document handling |

Sources: [tests/test_common.py:34-166]()

---

# Page: Performance Standards

# Performance Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/performance_thresholds.csv](tests/data/performance_thresholds.csv)
- [tests/data/test_files/sl/README.md](tests/data/test_files/sl/README.md)
- [tests/data/test_files/sl/ssj500k-syn.ud-dev-487-499.json](tests/data/test_files/sl/ssj500k-syn.ud-dev-487-499.json)
- [tests/data/test_files/uk/README.md](tests/data/test_files/uk/README.md)
- [tests/data/test_files/uk/ukr_synth-dev_sample.json](tests/data/test_files/uk/ukr_synth-dev_sample.json)

</details>



## Purpose and Scope

This document describes the performance standards system that defines quality benchmarks for spaCy models across 21 languages and 6 NLP components. The system validates model performance against predefined accuracy thresholds using standardized test corpora and evaluation metrics.

For information about the testing framework that executes these performance validations, see [Core Testing Framework](#3.1). For details about language-specific test implementations, see [Language-Specific Testing](#3.3).

## Performance Thresholds Architecture

The performance standards system is centered around the `performance_thresholds.csv` file, which defines minimum accuracy requirements for each language-component combination.

```mermaid
graph TB
    subgraph "Performance Standards Core"
        THRESH_CSV["performance_thresholds.csv<br/>Central threshold definitions"]
        TEST_FILES["tests/data/test_files/<br/>Language-specific test corpora"]
    end
    
    subgraph "Threshold Structure"
        LANG["language<br/>21 supported languages"]
        SIZE["model_size<br/>* (all sizes)"]
        COMP["component<br/>6 NLP components"]
        FILE["filename<br/>Test corpus files"]
        METRIC["metric<br/>Evaluation metrics"]
        ACC["accuracy<br/>Minimum threshold"]
    end
    
    subgraph "Component Coverage"
        PARSER["parser<br/>dep_uas, dep_las"]
        MORPH["morphologizer<br/>pos_acc, morph_acc"]
        NER["ner<br/>ents_f"]
        TAGGER["tagger<br/>tag_acc"]
        LEMMA["lemmatizer<br/>lemma_acc"]
        SEG["segmenter<br/>token_acc"]
    end
    
    THRESH_CSV --> LANG
    THRESH_CSV --> SIZE
    THRESH_CSV --> COMP
    THRESH_CSV --> FILE
    THRESH_CSV --> METRIC
    THRESH_CSV --> ACC
    
    COMP --> PARSER
    COMP --> MORPH
    COMP --> NER
    COMP --> TAGGER
    COMP --> LEMMA
    COMP --> SEG
    
    TEST_FILES --> FILE
```

**Sources:** [tests/data/performance_thresholds.csv:1-109]()

## Threshold Definition Structure

The `performance_thresholds.csv` file uses a tabular structure with six columns that define comprehensive performance requirements:

| Column | Purpose | Values |
|--------|---------|--------|
| `language` | Target language code | ca, da, de, en, es, fi, fr, hr, ja, ko, lt, nb, nl, pl, pt, ro, ru, sl, sv, uk, zh |
| `model_size` | Model size variant | `*` (applies to all sizes: sm, md, lg) |
| `component` | NLP pipeline component | parser, morphologizer, ner, tagger, lemmatizer, segmenter |
| `filename` | Test corpus file | Language-specific JSON files |
| `metric` | Evaluation metric | dep_uas, dep_las, pos_acc, morph_acc, ents_f, tag_acc, lemma_acc, token_acc |
| `accuracy` | Minimum threshold | Float values (0.0-1.0) |

**Sources:** [tests/data/performance_thresholds.csv:1-109]()

## Component Metrics Mapping

Each NLP component is evaluated using specific metrics that measure different aspects of performance:

```mermaid
graph LR
    subgraph "Parser Metrics"
        PARSER_COMP["parser"]
        DEP_UAS["dep_uas<br/>Unlabeled Attachment Score"]
        DEP_LAS["dep_las<br/>Labeled Attachment Score"]
        PARSER_COMP --> DEP_UAS
        PARSER_COMP --> DEP_LAS
    end
    
    subgraph "Morphological Analysis"
        MORPH_COMP["morphologizer"]
        POS_ACC["pos_acc<br/>Part-of-speech accuracy"]
        MORPH_ACC["morph_acc<br/>Morphological features accuracy"]
        MORPH_COMP --> POS_ACC
        MORPH_COMP --> MORPH_ACC
    end
    
    subgraph "Entity Recognition"
        NER_COMP["ner"]
        ENTS_F["ents_f<br/>Entity F1 score"]
        NER_COMP --> ENTS_F
    end
    
    subgraph "Tagging"
        TAGGER_COMP["tagger"]
        TAG_ACC["tag_acc<br/>Tag accuracy"]
        TAGGER_COMP --> TAG_ACC
    end
    
    subgraph "Lemmatization"
        LEMMA_COMP["lemmatizer"]
        LEMMA_ACC["lemma_acc<br/>Lemma accuracy"]
        LEMMA_COMP --> LEMMA_ACC
    end
    
    subgraph "Segmentation"
        SEG_COMP["segmenter"]
        TOKEN_ACC["token_acc<br/>Token accuracy"]
        SEG_COMP --> TOKEN_ACC
    end
```

**Sources:** [tests/data/performance_thresholds.csv:2-108]()

## Test Data Organization

Test corpora are organized in language-specific directories under `tests/data/test_files/`, with each file containing annotated data in spaCy's JSON format:

```mermaid
graph TB
    subgraph "Test File Structure"
        ROOT["tests/data/test_files/"]
        
        subgraph "Language Directories"
            SL_DIR["sl/<br/>Slovenian"]
            UK_DIR["uk/<br/>Ukrainian"]
            OTHER_DIRS["...<br/>Other languages"]
        end
        
        subgraph "Slovenian Files"
            SL_JSON["ssj500k-syn.ud-dev-487-499.json<br/>Evaluation corpus"]
            SL_README["README.md<br/>Dataset documentation"]
        end
        
        subgraph "Ukrainian Files"
            UK_JSON["ukr_synth-dev_sample.json<br/>Evaluation corpus"]
            UK_README["README.md<br/>Dataset documentation"]
        end
    end
    
    ROOT --> SL_DIR
    ROOT --> UK_DIR
    ROOT --> OTHER_DIRS
    
    SL_DIR --> SL_JSON
    SL_DIR --> SL_README
    
    UK_DIR --> UK_JSON
    UK_DIR --> UK_README
```

### Test File Format

Each test file contains annotated documents with token-level annotations for multiple NLP tasks:

```mermaid
graph TB
    subgraph "JSON Structure"
        DOC["Document"]
        PARA["paragraphs[]"]
        SENT["sentences[]"]
        TOKENS["tokens[]"]
        
        subgraph "Token Annotations"
            ORTH["orth: surface form"]
            POS["pos: part-of-speech"]
            TAG["tag: morphological tag"]
            MORPH["morph: morphological features"]
            LEMMA["lemma: lemmatized form"]
            HEAD["head: dependency head"]
            DEP["dep: dependency relation"]
            NER_TAG["ner: named entity tag"]
        end
        
        DOC --> PARA
        PARA --> SENT
        SENT --> TOKENS
        TOKENS --> ORTH
        TOKENS --> POS
        TOKENS --> TAG
        TOKENS --> MORPH
        TOKENS --> LEMMA
        TOKENS --> HEAD
        TOKENS --> DEP
        TOKENS --> NER_TAG
    end
```

**Sources:** [tests/data/test_files/sl/ssj500k-syn.ud-dev-487-499.json:1-50](), [tests/data/test_files/uk/ukr_synth-dev_sample.json:1-50]()

## Language Coverage and Thresholds

The performance standards cover 21 languages with varying threshold requirements based on language complexity and available training data:

| Language | Components | Highest Threshold | Lowest Threshold |
|----------|------------|-------------------|------------------|
| Polish (pl) | 5 components | 0.97 (pos_acc) | 0.75 (ents_f) |
| Russian (ru) | 3 components | 0.96 (pos_acc, morph_acc) | 0.90 (dep_las) |
| Ukrainian (uk) | 5 components | 0.98 (pos_acc, tag_acc) | 0.86 (ents_f) |
| Chinese (zh) | 4 components | 0.74 (morph_acc) | 0.25 (dep_uas) |
| Japanese (ja) | 3 components | 0.96 (token_acc) | 0.63 (ents_f) |
| English (en) | 2 components | 0.94 (tag_acc) | 0.78 (dep_las) |

**Sources:** [tests/data/performance_thresholds.csv:64-108]()

## Performance Validation Process

The performance standards system integrates with the testing framework to validate model quality:

```mermaid
flowchart TD
    subgraph "Validation Pipeline"
        LOAD_THRESH["Load performance_thresholds.csv"]
        LOAD_MODEL["Load model for testing"]
        LOAD_CORPUS["Load test corpus"]
        
        subgraph "Component Evaluation"
            EVAL_PARSER["Evaluate parser<br/>dep_uas, dep_las"]
            EVAL_MORPH["Evaluate morphologizer<br/>pos_acc, morph_acc"]
            EVAL_NER["Evaluate NER<br/>ents_f"]
            EVAL_TAGGER["Evaluate tagger<br/>tag_acc"]
            EVAL_LEMMA["Evaluate lemmatizer<br/>lemma_acc"]
            EVAL_SEG["Evaluate segmenter<br/>token_acc"]
        end
        
        COMPARE_THRESH["Compare against thresholds"]
        PASS_FAIL["Pass/Fail determination"]
    end
    
    LOAD_THRESH --> LOAD_MODEL
    LOAD_MODEL --> LOAD_CORPUS
    LOAD_CORPUS --> EVAL_PARSER
    LOAD_CORPUS --> EVAL_MORPH
    LOAD_CORPUS --> EVAL_NER
    LOAD_CORPUS --> EVAL_TAGGER
    LOAD_CORPUS --> EVAL_LEMMA
    LOAD_CORPUS --> EVAL_SEG
    
    EVAL_PARSER --> COMPARE_THRESH
    EVAL_MORPH --> COMPARE_THRESH
    EVAL_NER --> COMPARE_THRESH
    EVAL_TAGGER --> COMPARE_THRESH
    EVAL_LEMMA --> COMPARE_THRESH
    EVAL_SEG --> COMPARE_THRESH
    
    COMPARE_THRESH --> PASS_FAIL
```

**Sources:** [tests/data/performance_thresholds.csv:1-109]()

## Specialized Language Requirements

Some languages have unique evaluation requirements based on their linguistic characteristics:

### Segmentation Languages
Languages like Chinese and Japanese require token segmentation evaluation:
- **Chinese (zh)**: `token_acc` threshold of 0.7 on `zh_gsd-ud-dev_sample.json`
- **Japanese (ja)**: `token_acc` threshold of 0.96 on `ja_gsd-ud-dev_sample.json`

### Morphologically Rich Languages
Languages with complex morphology have separate POS and morphological feature evaluation:
- **Polish (pl)**: `pos_acc` 0.97, `morph_acc` 0.94 on `pl_pdb-ud-dev001_10.json`
- **Finnish (fi)**: `pos_acc` 0.92, `morph_acc` 0.855 on `fi_tdt-ud-dev001_1.json`

### Low-Resource Languages
Some languages have lower thresholds due to limited training data:
- **Lithuanian (lt)**: `dep_uas` 0.6, `dep_las` 0.51 on `lt_alksnis-ud-dev01_10.json`
- **Chinese (zh)**: `dep_uas` 0.25 on `zh_gsd-ud-dev_sample.json`

**Sources:** [tests/data/performance_thresholds.csv:44-108]()

---

# Page: Language-Specific Testing

# Language-Specific Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/.flake8](tests/.flake8)
- [tests/lang/da/test_morphologizer.py](tests/lang/da/test_morphologizer.py)
- [tests/lang/de/test_parser.py](tests/lang/de/test_parser.py)
- [tests/lang/de/test_tagger.py](tests/lang/de/test_tagger.py)
- [tests/lang/en/test_ner.py](tests/lang/en/test_ner.py)
- [tests/lang/en/test_parser.py](tests/lang/en/test_parser.py)
- [tests/lang/en/test_tagger.py](tests/lang/en/test_tagger.py)
- [tests/lang/pl/test_tagger.py](tests/lang/pl/test_tagger.py)
- [tests/lang/zh/__init__.py](tests/lang/zh/__init__.py)
- [tests/lang/zh/test_tagger.py](tests/lang/zh/test_tagger.py)
- [tests/util.py](tests/util.py)

</details>



This document covers the language-specific test suites that validate NLP component functionality for individual languages in the spaCy models repository. These tests ensure that parser, tagger, NER, and other pipeline components work correctly for language-specific linguistic phenomena, edge cases, and known issues.

For information about the core testing framework and pytest configuration, see [Core Testing Framework](#3.1). For performance benchmarking and quality thresholds, see [Performance Standards](#3.2).

## Test Organization Structure

Language-specific tests are organized in a hierarchical directory structure under `tests/lang/`, with each language having its own subdirectory containing component-specific test files.

### Directory Structure

```mermaid
graph TD
    TESTS["tests/"]
    LANG["lang/"]
    
    EN["en/"]
    DE["de/"] 
    ZH["zh/"]
    PL["pl/"]
    DA["da/"]
    OTHER["...other languages"]
    
    EN_PARSER["test_parser.py"]
    EN_TAGGER["test_tagger.py"] 
    EN_NER["test_ner.py"]
    
    DE_PARSER["test_parser.py"]
    DE_TAGGER["test_tagger.py"]
    
    ZH_TAGGER["test_tagger.py"]
    
    PL_TAGGER["test_tagger.py"]
    
    DA_MORPH["test_morphologizer.py"]
    
    TESTS --> LANG
    LANG --> EN
    LANG --> DE
    LANG --> ZH
    LANG --> PL
    LANG --> DA
    LANG --> OTHER
    
    EN --> EN_PARSER
    EN --> EN_TAGGER
    EN --> EN_NER
    
    DE --> DE_PARSER
    DE --> DE_TAGGER
    
    ZH --> ZH_TAGGER
    
    PL --> PL_TAGGER
    
    DA --> DA_MORPH
```

**Sources:** [tests/lang/en/test_parser.py:1-177](), [tests/lang/en/test_tagger.py:1-213](), [tests/lang/en/test_ner.py:1-45](), [tests/lang/de/test_parser.py:1-37](), [tests/lang/de/test_tagger.py:1-171](), [tests/lang/zh/test_tagger.py:1-23](), [tests/lang/pl/test_tagger.py:1-45](), [tests/lang/da/test_morphologizer.py:1-29]()

## Component Testing Architecture

Language-specific tests validate individual NLP pipeline components using pytest fixtures and language-specific test data. Each component type has standardized test patterns across languages.

### Component Test Flow

```mermaid
flowchart TD
    NLP_FIXTURE["NLP fixture\n(from conftest.py)"]
    TEST_DATA["test_files/\nlanguage-specific corpora"]
    UTIL_FUNCS["util.py\njson_path_to_examples()"]
    
    PARSER_TESTS["test_parser.py\ndependency parsing validation"]
    TAGGER_TESTS["test_tagger.py\nPOS tagging and lemmatization"]
    NER_TESTS["test_ner.py\nnamed entity recognition"]
    MORPH_TESTS["test_morphologizer.py\nmorphological analysis"]
    
    DEPSET_CHECK["Dependency label validation\nagainst gold standard"]
    TAGSET_CHECK["POS tag validation\nagainst known tagsets"]
    ENTITY_CHECK["Entity span and label validation"]
    SPACE_HANDLING["Whitespace and special character handling"]
    
    NLP_FIXTURE --> PARSER_TESTS
    NLP_FIXTURE --> TAGGER_TESTS  
    NLP_FIXTURE --> NER_TESTS
    NLP_FIXTURE --> MORPH_TESTS
    
    TEST_DATA --> UTIL_FUNCS
    UTIL_FUNCS --> PARSER_TESTS
    UTIL_FUNCS --> TAGGER_TESTS
    
    PARSER_TESTS --> DEPSET_CHECK
    TAGGER_TESTS --> TAGSET_CHECK
    NER_TESTS --> ENTITY_CHECK
    
    PARSER_TESTS --> SPACE_HANDLING
    TAGGER_TESTS --> SPACE_HANDLING
    MORPH_TESTS --> SPACE_HANDLING
```

**Sources:** [tests/util.py:7-17](), [tests/lang/en/test_parser.py:21-34](), [tests/lang/de/test_tagger.py:27-50](), [tests/lang/en/test_ner.py:4-13]()

## Parser Testing Patterns

Parser tests validate dependency parsing accuracy, label consistency, and sentence boundary detection across languages using language-specific dependency schemes.

### English Parser Testing

English parser tests include comprehensive validation of dependency relations, noun chunk detection, and sentence boundary detection with extensive edge case coverage.

| Test Function | Purpose | Key Validations |
|---------------|---------|-----------------|
| `test_en_parser_example` | Basic dependency parsing | Validates expected dependency labels for sample sentence |
| `test_en_parser_depset` | Label set consistency | Ensures only gold standard dependency labels are produced |
| `test_en_parser_norm_exceptions` | Unicode normalization | Tests parser invariance to different unicode variations |
| `test_en_parser_issue*` | Regression tests | Validates fixes for specific GitHub issues |

**Sources:** [tests/lang/en/test_parser.py:11-15](), [tests/lang/en/test_parser.py:18-34](), [tests/lang/en/test_parser.py:37-46](), [tests/lang/en/test_parser.py:71-108]()

### German Parser Testing

German parser testing focuses on the STTS tagset and Tiger dependency scheme validation using the `de_pud-ud-test.stts.json` test corpus.

```mermaid
graph LR
    DE_PARSER["test_de_parser_depset()"]
    GOLD_DEPS["gold_deps set\n41 dependency labels"]
    TEST_FILE["de_pud-ud-test.stts.json"]
    PARSER_PIPE["NLP.get_pipe('parser')"]
    PRED_DEPS["predicted dependency labels"]
    VALIDATION["assert len(pred_deps - gold_deps) == 0"]
    
    DE_PARSER --> GOLD_DEPS
    DE_PARSER --> TEST_FILE
    TEST_FILE --> PARSER_PIPE
    PARSER_PIPE --> PRED_DEPS
    GOLD_DEPS --> VALIDATION
    PRED_DEPS --> VALIDATION
```

**Sources:** [tests/lang/de/test_parser.py:10-36]()

## Tagger Testing Patterns

Tagger tests validate POS tagging accuracy, tagset consistency, lemmatization, and morphological analysis across different languages and writing systems.

### Cross-Language Tagger Validations

All language tagger tests include common validation patterns for handling whitespace, return characters, and special tokens.

| Test Pattern | Languages | Implementation |
|--------------|-----------|----------------|
| Space handling | en, de, zh, pl, da | Validates `SPACE` POS tag assignment for whitespace tokens |
| Return character handling | en, de, zh, pl, da | Tests `\r\n` sequence handling and space detection |
| Tag name consistency | en, de | Ensures tag attributes return correct types (int vs str) |

**Sources:** [tests/lang/en/test_tagger.py:24-35](), [tests/lang/de/test_tagger.py:53-64](), [tests/lang/zh/test_tagger.py:1-11](), [tests/lang/pl/test_tagger.py:5-16](), [tests/lang/da/test_morphologizer.py:4-14]()

### English Tagger Specifics

English tagger tests include extensive lemmatization validation, morphological analysis, and contraction handling.

```mermaid
graph TD
    EN_TAGGER["English Tagger Tests"]
    
    BASIC_TESTS["Basic POS/Tag Validation\ntest_en_tagger_example()"]
    LEMMA_TESTS["Lemmatization Tests\ntest_en_tagger_lemma_*()"]
    MORPH_TESTS["Morphological Analysis\nMorphAnalysis integration"]
    CONTRACTION_TESTS["Contraction Handling\nattribute_ruler integration"]
    
    BASIC_TESTS --> TAG_CONSISTENCY["Tag name type checking\nPROPN, AUX, VERB validation"]
    
    LEMMA_TESTS --> NOUN_LEMMAS["Noun lemmatization\naardwolves → aardwolf"]
    LEMMA_TESTS --> VERB_LEMMAS["Verb lemmatization\nsaw → see"]
    LEMMA_TESTS --> PUNCT_LEMMAS["Punctuation normalization\n" " → \""]
    
    MORPH_TESTS --> MORPH_FEATURES["Morphological features\nNumber=Plur, VerbForm=Past"]
    
    CONTRACTION_TESTS --> CONTRACTION_LEMMAS["Contraction lemmas\ndidn't → do + not"]
    
    EN_TAGGER --> BASIC_TESTS
    EN_TAGGER --> LEMMA_TESTS
    EN_TAGGER --> MORPH_TESTS
    EN_TAGGER --> CONTRACTION_TESTS
```

**Sources:** [tests/lang/en/test_tagger.py:14-22](), [tests/lang/en/test_tagger.py:59-81](), [tests/lang/en/test_tagger.py:83-93](), [tests/lang/en/test_tagger.py:190-213]()

### German Tagger Specifics

German tagger tests focus on STTS tagset validation and German-specific punctuation handling patterns.

**Sources:** [tests/lang/de/test_tagger.py:27-50](), [tests/lang/de/test_tagger.py:81-110]()

## NER Testing Patterns

Named Entity Recognition tests validate entity span detection, label accuracy, and entity type consistency using language-specific examples and test cases.

### English NER Testing

```mermaid
graph LR
    EN_NER["test_en_ner_example()"]
    INPUT_TEXT["'Apple is looking at buying U.K. startup for $1 billion'"]
    EXPECTED_ENTS["Expected entities:\n(Apple, 0, 5, ORG)\n(U.K., 27, 31, GPE)\n($1 billion, 44, 54, MONEY)"]
    DOC_ENTS["doc.ents"]
    VALIDATION["Entity span and label validation"]
    
    EN_NER --> INPUT_TEXT
    INPUT_TEXT --> DOC_ENTS
    DOC_ENTS --> EXPECTED_ENTS
    EXPECTED_ENTS --> VALIDATION
```

**Sources:** [tests/lang/en/test_ner.py:4-13]()

## Test Data Integration

Language-specific tests integrate with standardized test corpora through the `json_path_to_examples` utility function, enabling consistent evaluation across languages.

### Test Data Flow

```mermaid
flowchart TD
    TEST_FILES_DIR["TEST_FILES_DIR\nPath(__file__).parent.parent.parent / 'data' / 'test_files' / LANG"]
    JSON_FILES["Language-specific JSON files\nen_pud-ud-test.json\nmasc-penn-treebank-sample.json\nde_pud-ud-test.stts.json"]
    
    JSON_PATH_TO_EXAMPLES["json_path_to_examples()\nutil.py function"]
    DOC_BIN["DocBin conversion\nvocab alignment"]
    EXAMPLES["spacy.training.Example objects"]
    
    COMPONENT_PIPES["NLP pipeline components\ntagger(), parser(), ner()"]
    PRED_OUTPUTS["Predicted outputs\ntags, deps, entities"]
    ASSERTIONS["Test assertions\ntagset validation\ndependency validation"]
    
    TEST_FILES_DIR --> JSON_FILES
    JSON_FILES --> JSON_PATH_TO_EXAMPLES
    JSON_PATH_TO_EXAMPLES --> DOC_BIN
    DOC_BIN --> EXAMPLES
    
    EXAMPLES --> COMPONENT_PIPES
    COMPONENT_PIPES --> PRED_OUTPUTS
    PRED_OUTPUTS --> ASSERTIONS
```

**Sources:** [tests/util.py:7-17](), [tests/lang/en/test_parser.py:8-8](), [tests/lang/en/test_parser.py:24-27](), [tests/lang/de/test_tagger.py:9-9](), [tests/lang/de/test_parser.py:7-7]()

## Regression Testing and Known Issues

Language-specific tests include regression tests for previously identified issues, marked with GitHub issue numbers and appropriate pytest markers.

### Issue Tracking Patterns

| Marker Type | Purpose | Example Usage |
|-------------|---------|---------------|
| `@pytest.mark.xfail` | Expected failures for known limitations | Sentence boundary detection edge cases |
| `@pytest.mark.skip` | Temporarily disabled tests | Tests for deprecated functionality |
| `@pytest.mark.parametrize` | Multiple test case validation | Unicode normalization variations |

**Sources:** [tests/lang/en/test_parser.py:90-95](), [tests/lang/en/test_parser.py:49-49](), [tests/lang/en/test_parser.py:168-176](), [tests/lang/de/test_tagger.py:112-117]()

---

# Page: Model Metadata System

# Model Metadata System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta/da_core_news_lg-3.0.0a0.json](meta/da_core_news_lg-3.0.0a0.json)
- [meta/da_core_news_md-3.0.0a0.json](meta/da_core_news_md-3.0.0a0.json)
- [meta/da_core_news_sm-3.0.0a0.json](meta/da_core_news_sm-3.0.0a0.json)
- [meta/de_core_news_lg-3.0.0a0.json](meta/de_core_news_lg-3.0.0a0.json)
- [meta/de_core_news_md-3.0.0a0.json](meta/de_core_news_md-3.0.0a0.json)
- [meta/de_core_news_sm-3.0.0a0.json](meta/de_core_news_sm-3.0.0a0.json)
- [meta/de_dep_news_trf-3.0.0a0.json](meta/de_dep_news_trf-3.0.0a0.json)
- [meta/el_core_news_lg-3.0.0a0.json](meta/el_core_news_lg-3.0.0a0.json)
- [meta/el_core_news_md-3.0.0a0.json](meta/el_core_news_md-3.0.0a0.json)
- [meta/el_core_news_sm-3.0.0a0.json](meta/el_core_news_sm-3.0.0a0.json)
- [meta/en_core_web_lg-3.0.0a0.json](meta/en_core_web_lg-3.0.0a0.json)
- [meta/es_ent_wiki_sm-2.0.0a0.json](meta/es_ent_wiki_sm-2.0.0a0.json)

</details>



## Purpose and Scope

The Model Metadata System defines the structure and content of JSON metadata files that describe spaCy language models. These files contain comprehensive information about model characteristics, pipeline configuration, performance metrics, and compatibility requirements. The metadata system enables automated model discovery, validation, and integration with the broader spaCy ecosystem.

For information about version compatibility management, see [Compatibility Management](#2.1). For details about model distribution and packaging, see [Model Distribution](#2.2).

## Metadata File Structure

Model metadata files are stored in the `meta/` directory with a consistent naming convention: `{lang}_{type}_{size}-{version}.json`. Each file contains a comprehensive JSON structure describing all aspects of a spaCy model.

```mermaid
graph TB
    subgraph "meta_dir[meta/ Directory]"
        da_sm["da_core_news_sm-3.0.0a0.json"]
        da_md["da_core_news_md-3.0.0a0.json"] 
        da_lg["da_core_news_lg-3.0.0a0.json"]
        de_sm["de_core_news_sm-3.0.0a0.json"]
        de_md["de_core_news_md-3.0.0a0.json"]
        de_lg["de_core_news_lg-3.0.0a0.json"]
        el_sm["el_core_news_sm-3.0.0a0.json"]
        en_lg["en_core_web_lg-3.0.0a0.json"]
        es_ent["es_ent_wiki_sm-2.0.0a0.json"]
    end
    
    subgraph "structure[JSON Structure]"
        basic["Basic Info\n(lang, name, version)"]
        compat["Compatibility\n(spacy_version)"]
        vectors["Vector Info\n(width, count)"]
        labels["Component Labels\n(parser, ner, etc.)"]
        pipeline["Pipeline Config\n(enabled/disabled)"]
        perf["Performance Metrics\n(accuracy scores)"]
        sources["Training Sources\n(datasets, licenses)"]
    end
    
    da_sm --> basic
    da_sm --> compat
    da_sm --> vectors
    da_sm --> labels
    da_sm --> pipeline
    da_sm --> perf
    da_sm --> sources
```

**Metadata File Naming Convention**
- `{lang}`: ISO language code (da, de, el, en, es, etc.)
- `{type}`: Model type (core_news, core_web, ent_wiki)
- `{size}`: Size variant (sm, md, lg)
- `{version}`: Semantic version (3.0.0a0, 2.0.0a0)

Sources: [meta/da_core_news_sm-3.0.0a0.json:1-280](), [meta/de_core_news_lg-3.0.0a0.json:1-1](), [meta/el_core_news_lg-3.0.0a0.json:1-481]()

## Core Metadata Fields

Each metadata file contains standardized fields that define the model's identity, capabilities, and requirements.

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `lang` | string | ISO language code | `"da"`, `"en"`, `"de"` |
| `name` | string | Model identifier | `"core_news_sm"`, `"core_web_lg"` |
| `version` | string | Semantic version | `"3.0.0a0"` |
| `description` | string | Human-readable description | `"Danish pipeline optimized for CPU"` |
| `spacy_version` | string | Compatible spaCy versions | `">=3.0.0a41,<3.1.0"` |
| `author` | string | Model creator | `"Explosion"` |
| `license` | string | License identifier | `"MIT"`, `"CC BY-SA 4.0"` |
| `size` | string | Disk space requirement | `"23 MB"`, `"747 MB"` |
| `checksum` | string | SHA256 hash for integrity | `"ff82d7e6e830ace4c90952ac..."` |

```mermaid
graph LR
    subgraph "basic_info[Basic Information]"
        lang["lang: 'da'"]
        name["name: 'core_news_sm'"]
        version["version: '3.0.0a0'"]
        desc["description: 'Danish pipeline...'"]
    end
    
    subgraph "compat_info[Compatibility]" 
        spacy_ver["spacy_version: '>=3.0.0a41,<3.1.0'"]
        parent["parent_package: 'spacy-nightly'"]
        requirements["requirements: []"]
    end
    
    subgraph "package_info[Package Information]"
        author["author: 'Explosion'"]
        license["license: 'CC BY-SA 4.0'"]
        size["size: '23 MB'"]
        checksum["checksum: 'ff82d7e6...'"]
    end
    
    basic_info --> compat_info
    compat_info --> package_info
```

Sources: [meta/da_core_news_sm-3.0.0a0.json:2-11](), [meta/en_core_web_lg-3.0.0a0.json:2-11](), [meta/es_ent_wiki_sm-2.0.0a0.json:15-27]()

## Vector Configuration

The `vectors` field specifies word vector information for models that include pre-trained embeddings.

```mermaid
graph TB
    subgraph "vector_config[Vector Configuration]"
        sm_vectors["Small Models\nwidth: 0\nvectors: 0\nkeys: 0\nname: null"]
        md_vectors["Medium Models\nwidth: 300\nvectors: 20000\nkeys: 500000\nname: 'lang_vectors'"]
        lg_vectors["Large Models\nwidth: 300\nvectors: 500000+\nkeys: 500000+\nname: 'lang_vectors'"]
    end
    
    subgraph "examples[Examples]"
        da_sm["da_core_news_sm\nNo vectors"]
        da_md["da_core_news_md\n20K vectors"]
        da_lg["da_core_news_lg\n500K vectors"]
        en_lg["en_core_web_lg\n684K vectors"]
    end
    
    sm_vectors --> da_sm
    md_vectors --> da_md
    lg_vectors --> da_lg
    lg_vectors --> en_lg
```

**Vector Field Definitions**:
- `width`: Dimensionality of vector space (0 for no vectors, typically 300)
- `vectors`: Number of unique word vectors 
- `keys`: Total vocabulary size including subwords
- `name`: Vector set identifier (null for models without vectors)

Sources: [meta/da_core_news_sm-3.0.0a0.json:12-17](), [meta/da_core_news_md-3.0.0a0.json:12-17](), [meta/en_core_web_lg-3.0.0a0.json:12-17]()

## Pipeline Component Labels

The `labels` field defines the output labels for each pipeline component, enabling proper interpretation of model predictions.

```mermaid
graph TB
    subgraph "component_labels[Component Labels Structure]"
        tok2vec["tok2vec: []<br/>(no output labels)"]
        tagger["tagger: [POS tags]<br/>NOUN, VERB, ADJ..."]
        morphologizer["morphologizer: [Features]<br/>Case=Nom|Gender=Masc..."]
        parser["parser: [Dependencies]<br/>ROOT, nsubj, obj..."]
        senter["senter: [Boundaries]<br/>I, S"]
        ner["ner: [Entity Types]<br/>PER, ORG, LOC..."]
        attribute_ruler["attribute_ruler: []<br/>(rule-based)"]
        lemmatizer["lemmatizer: []<br/>(dictionary-based)"]
    end
    
    subgraph "lang_specific[Language-Specific Examples]"
        en_ner["English NER<br/>PERSON, ORG, GPE<br/>DATE, MONEY, etc."]
        da_ner["Danish NER<br/>PER, ORG, LOC<br/>MISC"]
        de_tagger["German Tagger<br/>STTS tagset<br/>NN, VVFIN, etc."]
    end
    
    ner --> en_ner
    ner --> da_ner  
    tagger --> de_tagger
```

**Component Label Categories**:
- **Morphological**: Features like case, gender, number, tense
- **Syntactic**: Dependency relations (nsubj, obj, amod)
- **Named Entity**: Entity types (PERSON, ORG, LOC, MISC)
- **Part-of-Speech**: Language-specific tagsets (Penn Treebank, STTS)

Sources: [meta/da_core_news_sm-3.0.0a0.json:18-225](), [meta/en_core_web_lg-3.0.0a0.json:18-144](), [meta/de_core_news_lg-3.0.0a0.json:18-75]()

## Pipeline Configuration

The metadata specifies which components are included in the model pipeline and their execution order.

```mermaid
graph LR
    subgraph "pipeline_fields[Pipeline Fields]"
        pipeline["pipeline:<br/>Enabled components<br/>in execution order"]
        components["components:<br/>All available<br/>components"]
        disabled["disabled:<br/>Components to skip<br/>during processing"]
    end
    
    subgraph "execution_flow[Execution Flow]"
        tok2vec["tok2vec"] --> morphologizer["morphologizer"]
        morphologizer --> parser["parser"] 
        parser --> ner["ner"]
        ner --> attr_ruler["attribute_ruler"]
        attr_ruler --> lemmatizer["lemmatizer"]
        
        senter["senter<br/>(disabled)"]
    end
    
    pipeline --> tok2vec
    components --> senter
    disabled --> senter
```

**Pipeline Configuration Fields**:
- `pipeline`: Array of component names in execution order
- `components`: All components available in the model
- `disabled`: Components present but not executed by default

**Common Pipeline Patterns**:
- **Core Models**: tok2vec → morphologizer → parser → ner → attribute_ruler → lemmatizer
- **English Models**: tok2vec → tagger → parser → ner → attribute_ruler → lemmatizer
- **Entity Models**: ner (specialized for named entity recognition)

Sources: [meta/da_core_news_sm-3.0.0a0.json:226-245](), [meta/en_core_web_lg-3.0.0a0.json:145-164](), [meta/es_ent_wiki_sm-2.0.0a0.json:3-5]()

## Performance Metrics

Each model includes comprehensive performance metrics across different NLP tasks, enabling quality assessment and comparison.

| Metric | Description | Range | Example |
|--------|-------------|--------|---------|
| `tok` | Tokenization accuracy | 0-100% | 99.95 |
| `tag` | POS tagging accuracy | 0-100% | 97.39 |
| `pos` | Coarse POS accuracy | 0-100% | 96.47 |
| `morph` | Morphological accuracy | 0-100% | 93.91 |
| `lemma` | Lemmatization accuracy | 0-100% | 84.91 |
| `uas` | Unlabeled attachment score | 0-100% | 92.15 |
| `las` | Labeled attachment score | 0-100% | 90.37 |
| `ner_p` | NER precision | 0-100% | 86.06 |
| `ner_r` | NER recall | 0-100% | 84.74 |
| `ner_f` | NER F1-score | 0-100% | 85.39 |
| `speed` | Tokens per second | Variable | 7313.0 |

```mermaid
graph TB
    subgraph "accuracy_metrics[Accuracy Metrics]"
        tokenization["Tokenization: 99.9%+<br/>Word boundary detection"]
        tagging["POS Tagging: 95-97%<br/>Part-of-speech labels"]
        parsing["Parsing: 85-92%<br/>Syntactic dependencies"]
        ner["NER: 75-85%<br/>Named entity recognition"]
        morphology["Morphology: 90-95%<br/>Grammatical features"]
        lemmatization["Lemmatization: 80-90%<br/>Word base forms"]
    end
    
    subgraph "performance_metrics[Performance Metrics]" 
        speed["Processing Speed<br/>3K-10K tokens/sec"]
        size_impact["Size vs Accuracy<br/>sm: faster, less accurate<br/>lg: slower, more accurate"]
    end
    
    accuracy_metrics --> performance_metrics
```

Sources: [meta/da_core_news_sm-3.0.0a0.json:246-261](), [meta/en_core_web_lg-3.0.0a0.json:165-180](), [meta/el_core_news_lg-3.0.0a0.json:448-463]()

## Training Data Sources

The `sources` field documents the datasets used for model training, including licensing and attribution information.

```mermaid
graph TB
    subgraph "source_structure[Source Documentation]"
        name["name: Dataset identifier"]
        url["url: Source location"]
        license["license: Usage terms"]
        author["author: Dataset creators"]
    end
    
    subgraph "common_sources[Common Training Sources]"
        ud["Universal Dependencies<br/>Syntactic annotations<br/>CC BY-SA licenses"]
        ontonotes["OntoNotes 5<br/>English NER/parsing<br/>Commercial license"]
        wiki["Wikipedia<br/>Entity recognition<br/>CC BY-SA 3.0"]
        custom["Language-specific<br/>DaNE (Danish)<br/>Various licenses"]
    end
    
    source_structure --> ud
    source_structure --> ontonotes
    source_structure --> wiki
    source_structure --> custom
```

**Source Information Fields**:
- `name`: Human-readable dataset name
- `url`: Repository or catalog URL
- `license`: Legal terms for usage
- `author`: Original dataset creators

**License Categories**:
- **Open**: CC BY-SA, MIT (freely redistributable)
- **Commercial**: OntoNotes (licensed by Explosion)
- **Attribution**: CC BY-SA (requires attribution)

Sources: [meta/da_core_news_sm-3.0.0a0.json:262-275](), [meta/en_core_web_lg-3.0.0a0.json:181-187](), [meta/el_core_news_lg-3.0.0a0.json:464-476]()

## Model Size Variants

The metadata system supports three standard size variants, each representing different trade-offs between accuracy, speed, and resource usage.

```mermaid
graph LR
    subgraph "size_variants[Size Variants]"
        sm["Small (sm)<br/>• No word vectors<br/>• ~15-50 MB<br/>• Fastest processing<br/>• Lower accuracy"]
        md["Medium (md)<br/>• 20K word vectors<br/>• ~50-100 MB<br/>• Balanced performance<br/>• Good accuracy"]
        lg["Large (lg)<br/>• 500K+ word vectors<br/>• 200MB-1GB<br/>• Slower processing<br/>• Highest accuracy"]
    end
    
    subgraph "examples[Real Examples]"
        da_sm_ex["da_core_news_sm<br/>23 MB, 10K tok/sec"]
        da_md_ex["da_core_news_md<br/>52 MB, 8K tok/sec"] 
        da_lg_ex["da_core_news_lg<br/>553 MB, 8.5K tok/sec"]
        en_lg_ex["en_core_web_lg<br/>747 MB, 7.3K tok/sec"]
    end
    
    sm --> da_sm_ex
    md --> da_md_ex
    lg --> da_lg_ex
    lg --> en_lg_ex
```

**Size Variant Characteristics**:
- **Small**: Optimized for deployment scenarios with resource constraints
- **Medium**: Balanced for most production applications
- **Large**: Maximum accuracy for research and high-quality applications

Sources: [meta/da_core_news_sm-3.0.0a0.json:278](), [meta/da_core_news_md-3.0.0a0.json:278](), [meta/da_core_news_lg-3.0.0a0.json:278](), [meta/en_core_web_lg-3.0.0a0.json:190]()

## Integration with Model Management

The metadata system integrates closely with other components of the spaCy model management infrastructure.

```mermaid
graph TB
    subgraph "metadata_integration[Metadata Integration]"
        meta_files["meta/*.json<br/>Model descriptions"]
        compat_json["compatibility.json<br/>Version mappings"] 
        shortcuts["shortcuts-v2.json<br/>Language defaults"]
        github_releases["GitHub Releases<br/>Model packages"]
    end
    
    subgraph "validation_flow[Validation Flow]"
        checksum_verify["Checksum Verification<br/>SHA256 integrity check"]
        version_check["Version Compatibility<br/>spaCy version range"]
        component_valid["Component Validation<br/>Pipeline configuration"]
        perf_threshold["Performance Thresholds<br/>Quality requirements"]
    end
    
    meta_files --> checksum_verify
    meta_files --> version_check
    meta_files --> component_valid
    compat_json --> version_check
    meta_files --> perf_threshold
    
    checksum_verify --> github_releases
    version_check --> shortcuts
    component_valid --> github_releases
```

**Integration Points**:
- **Compatibility System**: `spacy_version` field links to compatibility matrix
- **Distribution**: `checksum` and `size` enable package verification
- **Discovery**: Metadata enables automated model selection
- **Quality Assurance**: Performance metrics support testing validation

Sources: [meta/da_core_news_sm-3.0.0a0.json:10](), [meta/da_core_news_sm-3.0.0a0.json:279](), [meta/da_core_news_sm-3.0.0a0.json:246-261]()

---

# Page: Core Language Models

# Core Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta/da_core_news_lg-3.0.0a0.json](meta/da_core_news_lg-3.0.0a0.json)
- [meta/da_core_news_md-3.0.0a0.json](meta/da_core_news_md-3.0.0a0.json)
- [meta/da_core_news_sm-3.0.0a0.json](meta/da_core_news_sm-3.0.0a0.json)
- [meta/de_core_news_lg-3.0.0a0.json](meta/de_core_news_lg-3.0.0a0.json)
- [meta/de_core_news_md-2.1.0a0.json](meta/de_core_news_md-2.1.0a0.json)
- [meta/de_core_news_md-3.0.0a0.json](meta/de_core_news_md-3.0.0a0.json)
- [meta/de_core_news_sm-3.0.0a0.json](meta/de_core_news_sm-3.0.0a0.json)
- [meta/de_dep_news_trf-3.0.0a0.json](meta/de_dep_news_trf-3.0.0a0.json)
- [meta/el_core_news_lg-3.0.0a0.json](meta/el_core_news_lg-3.0.0a0.json)
- [meta/el_core_news_md-3.0.0a0.json](meta/el_core_news_md-3.0.0a0.json)
- [meta/el_core_news_sm-3.0.0a0.json](meta/el_core_news_sm-3.0.0a0.json)
- [meta/en_core_web_lg-2.1.0a0.json](meta/en_core_web_lg-2.1.0a0.json)
- [meta/en_core_web_lg-3.0.0a0.json](meta/en_core_web_lg-3.0.0a0.json)
- [meta/es_core_news_md-2.1.0a0.json](meta/es_core_news_md-2.1.0a0.json)

</details>



This document covers the standard multi-task NLP models for major European languages (Danish, German, Greek, English, Spanish) that provide comprehensive linguistic analysis capabilities. These models implement a consistent pipeline architecture with tokenization, morphological analysis, dependency parsing, and named entity recognition components.

For specialized single-task models, see [Specialized Models](#4.2). For information about model size variants and their trade-offs, see [Model Size Variants](#4.3).

## Pipeline Architecture

Core language models follow a standardized multi-stage processing pipeline that transforms raw text through increasingly sophisticated linguistic analysis layers.

```mermaid
flowchart TD
    Input["Raw Text Input"] --> tok2vec["tok2vec<br/>Token vectorization"]
    tok2vec --> morph_or_tag{Language Type}
    
    morph_or_tag -->|"Morphologically Rich"| morphologizer["morphologizer<br/>Morphological analysis"]
    morph_or_tag -->|"English/Spanish"| tagger["tagger<br/>POS tagging"]
    
    morphologizer --> parser["parser<br/>Dependency parsing"]
    tagger --> parser
    
    parser --> ner["ner<br/>Named entity recognition"]
    ner --> attribute_ruler["attribute_ruler<br/>Rule-based corrections"]
    attribute_ruler --> lemmatizer["lemmatizer<br/>Lemmatization"]
    
    lemmatizer --> senter["senter<br/>Sentence boundary detection<br/>(typically disabled)"]
    senter --> Output["Processed Document"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:2px
    classDef disabled fill:#ffeeee,stroke:#999,stroke-dasharray: 5 5
    
    class tok2vec,morphologizer,tagger,parser,ner,attribute_ruler,lemmatizer component
    class senter disabled
```

**Sources:** [meta/da_core_news_sm-3.0.0a0.json:226-233](), [meta/de_core_news_lg-3.0.0a0.json:226-245](), [meta/en_core_web_lg-3.0.0a0.json:145-152]()

## Language-Specific Component Mapping

Different languages use different morphological analysis approaches based on their linguistic complexity:

| Language | Code | Morphological Component | Dependency Labels | NER Labels |
|----------|------|------------------------|-------------------|------------|
| Danish | `da` | `morphologizer` | 31 relations | 4 entities (LOC, MISC, ORG, PER) |
| German | `de` | `tagger` + `morphologizer` | 44 relations | 4 entities (LOC, MISC, ORG, PER) |
| Greek | `el` | `morphologizer` | 31 relations | 6 entities (EVENT, GPE, LOC, ORG, PERSON, PRODUCT) |
| English | `en` | `tagger` | 46 relations | 18 entities (CARDINAL, DATE, EVENT, etc.) |
| Spanish | `es` | `tagger` | 23 relations | 4 entities (LOC, MISC, ORG, PER) |

**Sources:** [meta/da_core_news_sm-3.0.0a0.json:180-212](), [meta/de_core_news_lg-3.0.0a0.json:226-445](), [meta/el_core_news_lg-3.0.0a0.json:379-412](), [meta/en_core_web_lg-3.0.0a0.json:71-117](), [meta/es_core_news_md-2.1.0a0.json:19-23]()

## Model Metadata Structure

Core language models share a consistent metadata schema that defines their capabilities and configuration:

```mermaid
graph TB
    subgraph ModelMetadata["Model JSON Metadata"]
        BasicInfo["lang: 'da'<br/>name: 'core_news_sm'<br/>version: '3.0.0a0'<br/>spacy_version: '>=3.0.0a41,<3.1.0'"]
        
        VectorInfo["vectors:<br/>width: 300<br/>vectors: 20000<br/>keys: 500000<br/>name: 'da_vectors'"]
        
        Pipeline["pipeline: [<br/>'tok2vec',<br/>'morphologizer',<br/>'parser',<br/>'ner',<br/>'attribute_ruler',<br/>'lemmatizer'<br/>]"]
        
        Labels["labels:<br/>morphologizer: [179 tags]<br/>parser: [31 relations]<br/>ner: [4 entities]"]
        
        Performance["performance:<br/>tok: 99.95<br/>tag: 95.19<br/>uas: 80.36<br/>las: 75.54<br/>ner_f: 68.42"]
        
        Sources["sources: [<br/>'UD Danish DDT v2.5',<br/>'DaNE'<br/>]"]
    end
    
    BasicInfo --- VectorInfo
    VectorInfo --- Pipeline  
    Pipeline --- Labels
    Labels --- Performance
    Performance --- Sources
```

**Sources:** [meta/da_core_news_sm-3.0.0a0.json:1-10](), [meta/da_core_news_sm-3.0.0a0.json:12-17](), [meta/da_core_news_sm-3.0.0a0.json:226-233](), [meta/da_core_news_sm-3.0.0a0.json:246-261]()

## Performance Characteristics

Core language models achieve consistent performance levels across different linguistic analysis tasks:

### Tokenization and Morphological Analysis
- **Tokenization accuracy**: 99.17% - 100% across all languages
- **POS tagging accuracy**: 92.91% - 97.39% depending on language complexity
- **Morphological analysis**: 91.11% - 95.70% for morphologically rich languages

### Syntactic Parsing
- **Unlabeled Attachment Score (UAS)**: 80.36% - 92.15%
- **Labeled Attachment Score (LAS)**: 75.54% - 90.37% 
- German and English achieve highest parsing accuracy due to larger training corpora

### Named Entity Recognition
- **F1 scores**: 68.42% - 85.39%
- English models achieve highest NER performance with 18 entity types
- European languages typically recognize 4-6 core entity types

**Sources:** [meta/da_core_news_sm-3.0.0a0.json:246-261](), [meta/de_core_news_lg-3.0.0a0.json:246-281](), [meta/en_core_web_lg-3.0.0a0.json:165-180](), [meta/el_core_news_lg-3.0.0a0.json:448-463]()

## Training Data Sources

Core language models are trained on high-quality linguistic resources:

### Universal Dependencies Corpora
- **Danish**: UD Danish DDT v2.5 + DaNE corpus
- **German**: TIGER Corpus + additional German resources  
- **Greek**: UD Greek GDT v2.5 + custom NER corpus
- **English**: OntoNotes 5 (commercial license)
- **Spanish**: AnCora corpus + WikiNER

### Vector Embeddings
Models include pre-trained word vectors with consistent dimensions:
- **Width**: 300 dimensions for all languages
- **Vocabulary size**: 20,000 - 684,830 vectors depending on model size
- **Key mappings**: 500,000 vocabulary keys for most languages

**Sources:** [meta/da_core_news_sm-3.0.0a0.json:262-275](), [meta/de_core_news_lg-3.0.0a0.json:282-289](), [meta/el_core_news_lg-3.0.0a0.json:464-476](), [meta/en_core_web_lg-3.0.0a0.json:181-187](), [meta/es_core_news_md-2.1.0a0.json:24-27]()

## Component Label Sets

Each pipeline component maintains language-specific label inventories that reflect linguistic characteristics:

### Morphological Labels
Languages with rich morphology (Danish, German, Greek) use extensive morphological tag sets:
- **Danish**: 179 morphological tags covering definiteness, gender, number, case
- **German**: 650+ morphological combinations including case, gender, tense, mood
- **Greek**: 377 morphological tags with complex case and aspect systems

### Dependency Relations  
Syntactic relationships vary by language:
- **English**: 46 dependency relations (most comprehensive)
- **German**: 44 relations including German-specific constructions
- **Danish/Greek**: 31 relations following Universal Dependencies standard
- **Spanish**: 23 core relations

**Sources:** [meta/da_core_news_sm-3.0.0a0.json:20-179](), [meta/de_core_news_lg-3.0.0a0.json:76-445](), [meta/el_core_news_lg-3.0.0a0.json:20-378](), [meta/en_core_web_lg-3.0.0a0.json:20-70]()

---

# Page: Specialized Models

# Specialized Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compatibility.json](compatibility.json)
- [meta/de_dep_news_sm-2.0.0a0.json](meta/de_dep_news_sm-2.0.0a0.json)
- [meta/de_pytt_bertbasecased_lg-2.1.0.json](meta/de_pytt_bertbasecased_lg-2.1.0.json)
- [meta/en_pytt_bertbaseuncased_lg-2.1.0.json](meta/en_pytt_bertbaseuncased_lg-2.1.0.json)
- [meta/en_pytt_robertabase_lg-2.1.0.json](meta/en_pytt_robertabase_lg-2.1.0.json)
- [meta/en_pytt_xlnetbasecased_lg-2.1.0.json](meta/en_pytt_xlnetbasecased_lg-2.1.0.json)
- [meta/es_ent_wiki_sm-2.0.0a0.json](meta/es_ent_wiki_sm-2.0.0a0.json)

</details>



This document covers specialized models in the spaCy models repository that serve specific NLP tasks or use specialized architectures, distinct from the standard multi-task models. These include entity-only models, dependency-only models, transformer-based models, and legacy PyTorch transformer models.

For information about standard multi-task models with full pipelines, see [Core Language Models](#4.1). For details about model size variants and their characteristics, see [Model Size Variants](#4.3).

## Model Specialization Types

The repository contains several categories of specialized models that deviate from the standard `tok2vec → tagger → parser → ner` pipeline used in core models.

### Specialized Model Architecture

```mermaid
graph TB
    subgraph "Specialized Model Types"
        ENT["Entity-Only Models<br/>xx_ent_wiki_sm"]
        DEP["Dependency-Only Models<br/>de_dep_news_sm"]
        TRF["Transformer Models<br/>*_trf suffix"]
        PYTT["PyTorch Transformers<br/>pytt_* models"]
        SENT["Sentence Models<br/>xx_sent_ud_sm"]
    end
    
    subgraph "Pipeline Configurations"
        ENT_PIPE["Pipeline: [\"ner\"]"]
        DEP_PIPE["Pipeline: [\"tagger\", \"parser\"]"]
        TRF_PIPE["Pipeline: [\"transformer\", \"tagger\", \"parser\", \"ner\"]"]
        PYTT_PIPE["Pipeline: [\"sentencizer\", \"pytt_wordpiecer\", \"pytt_tok2vec\"]"]
        SENT_PIPE["Pipeline: [\"sentencizer\"]"]
    end
    
    subgraph "Use Cases"
        ENT_USE["Named Entity Recognition<br/>Wikipedia-trained"]
        DEP_USE["Syntactic Parsing<br/>No entity recognition"]
        TRF_USE["High-accuracy tasks<br/>GPU-optimized"]
        PYTT_USE["Feature extraction<br/>Contextual embeddings"]
        SENT_USE["Sentence segmentation<br/>Cross-language"]
    end
    
    ENT --> ENT_PIPE --> ENT_USE
    DEP --> DEP_PIPE --> DEP_USE
    TRF --> TRF_PIPE --> TRF_USE
    PYTT --> PYTT_PIPE --> PYTT_USE
    SENT --> SENT_PIPE --> SENT_USE
```

Sources: [compatibility.json:1-1095](), [meta/es_ent_wiki_sm-2.0.0a0.json:1-35](), [meta/de_dep_news_sm-2.0.0a0.json:1-30]()

## Entity-Only Models

Entity-only models focus exclusively on named entity recognition without part-of-speech tagging or dependency parsing. These models are optimized for scenarios where only entity extraction is required.

### Entity Model Configuration

| Model Name | Language | Pipeline | Training Data | Size |
|------------|----------|----------|---------------|------|
| `xx_ent_wiki_sm` | Multilingual | `["ner"]` | Wikipedia | ~14 MB |
| `es_ent_wiki_sm` | Spanish | `["ner"]` | Wikipedia | ~14 MB |

```mermaid
graph LR
    subgraph "Entity-Only Pipeline"
        INPUT["Raw Text"]
        TOK["Tokenizer"]
        NER["Named Entity Recognizer"]
        OUTPUT["Entities: PER, LOC, ORG, MISC"]
    end
    
    INPUT --> TOK --> NER --> OUTPUT
    
    subgraph "Compatibility Matrix"
        COMPAT["compatibility.json"]
        ENT_ENTRY["xx_ent_wiki_sm: [\"3.8.0\"]"]
    end
    
    COMPAT --> ENT_ENTRY
```

Sources: [meta/es_ent_wiki_sm-2.0.0a0.json:3-4](), [compatibility.json:82-82](), [compatibility.json:266-266]()

The entity-only models achieve high precision on entity recognition tasks, with the Spanish model showing:
- Entity precision: 88.74%
- Entity recall: 88.49%
- Entity F-score: 88.61%

Sources: [meta/es_ent_wiki_sm-2.0.0a0.json:6-14]()

## Dependency-Only Models

Dependency-only models provide syntactic parsing and part-of-speech tagging without named entity recognition. These are useful for applications focused on grammatical structure analysis.

### Dependency Model Pipeline

```mermaid
graph LR
    subgraph "Dependency-Only Pipeline"
        INPUT["Raw Text"]
        TOK["Tokenizer"]
        TAG["POS Tagger"]
        PARSE["Dependency Parser"]
        OUTPUT["POS Tags + Dependency Tree"]
    end
    
    INPUT --> TOK --> TAG --> PARSE --> OUTPUT
    
    subgraph "Example: de_dep_news_sm"
        META["meta/de_dep_news_sm-2.0.0a0.json"]
        PIPELINE_DEF["pipeline: [\"tagger\", \"parser\"]"]
        ACCURACY["UAS: 47.46%, LAS: 39.68%"]
    end
    
    META --> PIPELINE_DEF
    META --> ACCURACY
```

Sources: [meta/de_dep_news_sm-2.0.0a0.json:3-6](), [meta/de_dep_news_sm-2.0.0a0.json:11-14]()

The German dependency model (`de_dep_news_sm`) is trained on the TIGER Corpus and provides:
- POS tagging accuracy: 72.82%
- Unlabeled attachment score (UAS): 47.46%
- Labeled attachment score (LAS): 39.68%

Sources: [meta/de_dep_news_sm-2.0.0a0.json:22-24](), [meta/de_dep_news_sm-2.0.0a0.json:11-14]()

## Transformer Models

Transformer models use modern neural architectures for high-accuracy NLP tasks. These models are identified by the `_trf` suffix and require significant computational resources.

### Transformer Model Distribution

```mermaid
graph TB
    subgraph "Transformer Models by Language"
        EN_TRF["en_core_web_trf"]
        DE_TRF["de_dep_news_trf"]
        ES_TRF["es_dep_news_trf"]
        FR_TRF["fr_dep_news_trf"]
        JA_TRF["ja_core_news_trf"]
        ZH_TRF["zh_core_web_trf"]
        CA_TRF["ca_core_news_trf"]
        DA_TRF["da_core_news_trf"]
        SL_TRF["sl_core_news_trf"]
        UK_TRF["uk_core_news_trf"]
    end
    
    subgraph "Compatibility Mapping"
        COMPAT_38["spaCy 3.8 Compatible"]
        COMPAT_37["spaCy 3.7 Compatible"]
        COMPAT_36["spaCy 3.6 Compatible"]
    end
    
    EN_TRF --> COMPAT_38
    DE_TRF --> COMPAT_38
    ES_TRF --> COMPAT_38
    FR_TRF --> COMPAT_38
    JA_TRF --> COMPAT_38
    ZH_TRF --> COMPAT_38
    
    COMPAT_38 --> COMPAT_37
    COMPAT_37 --> COMPAT_36
```

Sources: [compatibility.json:22-22](), [compatibility.json:15-15](), [compatibility.json:26-26](), [compatibility.json:33-33](), [compatibility.json:46-46](), [compatibility.json:87-87]()

### Transformer Model Categories

| Type | Pattern | Example | Use Case |
|------|---------|---------|----------|
| Core Web | `*_core_web_trf` | `en_core_web_trf` | General web text processing |
| Core News | `*_core_news_trf` | `da_core_news_trf` | News text processing |
| Dependency-focused | `*_dep_news_trf` | `de_dep_news_trf` | Syntactic parsing emphasis |

Sources: [compatibility.json:22-22](), [compatibility.json:11-11](), [compatibility.json:15-15]()

## PyTorch Transformer Models (Legacy)

Legacy PyTorch transformer models use the `spacy-pytorch-transformers` package and are identified by the `pytt_` prefix. These models provide contextual word embeddings for downstream tasks.

### PyTorch Transformer Architecture

```mermaid
graph TB
    subgraph "PyTorch Transformer Models"
        BERT["en_pytt_bertbaseuncased_lg"]
        ROBERTA["en_pytt_robertabase_lg"]
        XLNET["en_pytt_xlnetbasecased_lg"]
        DE_BERT["de_pytt_bertbasecased_lg"]
    end
    
    subgraph "Pipeline Components"
        SENT["sentencizer"]
        WORDPIECE["pytt_wordpiecer"]
        TOK2VEC["pytt_tok2vec"]
    end
    
    subgraph "Requirements"
        SPACY_PYTT["spacy-pytorch-transformers>=0.0.1"]
        CUDA["CUDA-compatible GPU (recommended)"]
    end
    
    BERT --> SENT
    BERT --> WORDPIECE
    BERT --> TOK2VEC
    
    ROBERTA --> SENT
    ROBERTA --> WORDPIECE
    ROBERTA --> TOK2VEC
    
    SPACY_PYTT --> BERT
    SPACY_PYTT --> ROBERTA
    SPACY_PYTT --> XLNET
    SPACY_PYTT --> DE_BERT
```

Sources: [meta/en_pytt_bertbaseuncased_lg-2.1.0.json:14-14](), [meta/en_pytt_robertabase_lg-2.1.0.json:14-14](), [meta/en_pytt_xlnetbasecased_lg-2.1.0.json:14-14]()

### PyTorch Model Specifications

| Model | Base Architecture | Author | Size | Requirements |
|-------|------------------|--------|------|--------------|
| `en_pytt_bertbaseuncased_lg` | BERT Base Uncased | Google Research | ~292 MB | `spacy-pytorch-transformers>=0.0.1` |
| `en_pytt_robertabase_lg` | RoBERTa Base | Facebook | ~292 MB | `spacy-pytorch-transformers>=0.3.0` |
| `en_pytt_xlnetbasecased_lg` | XLNet Base Cased | CMU & Google Brain | N/A | `spacy-pytorch-transformers>=0.0.1` |
| `de_pytt_bertbasecased_lg` | BERT Base German Cased | deepset | N/A | `spacy-pytorch-transformers>=0.0.1` |

Sources: [meta/en_pytt_bertbaseuncased_lg-2.1.0.json:10-10](), [meta/en_pytt_robertabase_lg-2.1.0.json:10-10](), [meta/en_pytt_xlnetbasecased_lg-2.1.0.json:10-10](), [meta/de_pytt_bertbasecased_lg-2.1.0.json:10-10]()

## Multilingual Specialized Models

Specialized models that work across multiple languages, identified by the `xx_` language code prefix.

### Multilingual Model Types

```mermaid
graph LR
    subgraph "Multilingual Models"
        ENT_WIKI["xx_ent_wiki_sm"]
        SENT_UD["xx_sent_ud_sm"]
    end
    
    subgraph "Functionality"
        ENT_FUNC["Named Entity Recognition<br/>Cross-language entities"]
        SENT_FUNC["Sentence Segmentation<br/>Universal Dependencies"]
    end
    
    subgraph "Version Support"
        V38["spaCy 3.8: supported"]
        V37["spaCy 3.7: supported"]
        V36["spaCy 3.6: supported"]
    end
    
    ENT_WIKI --> ENT_FUNC
    SENT_UD --> SENT_FUNC
    
    ENT_WIKI --> V38
    SENT_UD --> V38
    
    V38 --> V37
    V37 --> V36
```

Sources: [compatibility.json:82-83](), [compatibility.json:168-169](), [compatibility.json:266-267]()

### Model Characteristics

| Model | Pipeline | Purpose | Training Data |
|-------|----------|---------|---------------|
| `xx_ent_wiki_sm` | `["ner"]` | Cross-language entity recognition | Wikipedia |
| `xx_sent_ud_sm` | `["sentencizer"]` | Universal sentence segmentation | Universal Dependencies |

The multilingual entity model (`xx_ent_wiki_sm`) supports entity types: PER, LOC, ORG, and MISC across multiple languages, while the sentence model (`xx_sent_ud_sm`) provides language-agnostic sentence boundary detection.

Sources: [compatibility.json:82-82](), [compatibility.json:83-83]()

---

# Page: Model Size Variants

# Model Size Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta/de_core_news_sm-2.1.0a0.json](meta/de_core_news_sm-2.1.0a0.json)
- [meta/en_core_web_sm-2.1.0a0.json](meta/en_core_web_sm-2.1.0a0.json)
- [meta/zh_core_web_lg-3.0.0a0.json](meta/zh_core_web_lg-3.0.0a0.json)
- [meta/zh_core_web_md-3.0.0a0.json](meta/zh_core_web_md-3.0.0a0.json)

</details>



This document describes the different size variants of spaCy language models and their characteristics. It covers the trade-offs between model size, accuracy, speed, and memory usage across the three main size categories: small (`sm`), medium (`md`), and large (`lg`).

For information about the specific model architectures and pipeline components, see [Core Language Models](#4.1). For details about specialized model types, see [Specialized Models](#4.2).

## Size Variant Overview

spaCy models are distributed in three primary size variants, each optimized for different use cases and resource constraints:

| Variant | Suffix | Typical Size | Word Vectors | Primary Use Case |
|---------|--------|-------------|--------------|------------------|
| Small | `sm` | 25-50 MB | None | Fast processing, minimal storage |
| Medium | `md` | 50-100 MB | ~20K vectors | Balanced performance |
| Large | `lg` | 400-600 MB | ~500K vectors | Maximum accuracy |

The size variants follow a consistent naming pattern across languages: `{lang}_core_web_{size}` or `{lang}_core_news_{size}`.

**Size Variant Architecture Comparison**

```mermaid
graph TB
    subgraph "Small Models (sm)"
        SM_PIPELINE["tok2vec → tagger → parser → ner"]
        SM_VECTORS["No word vectors"]
        SM_SIZE["25-50 MB"]
        SM_SPEED["~5,400 tokens/sec"]
    end
    
    subgraph "Medium Models (md)"
        MD_PIPELINE["tok2vec → tagger → parser → ner"]
        MD_VECTORS["20K word vectors<br/>300 dimensions"]
        MD_SIZE["50-100 MB"]
        MD_SPEED["~6,100 tokens/sec"]
    end
    
    subgraph "Large Models (lg)"
        LG_PIPELINE["tok2vec → tagger → parser → ner"]
        LG_VECTORS["500K word vectors<br/>300 dimensions"]
        LG_SIZE["400-600 MB"]
        LG_SPEED["~5,600 tokens/sec"]
    end
    
    SM_PIPELINE --> SM_VECTORS
    SM_VECTORS --> SM_SIZE
    SM_SIZE --> SM_SPEED
    
    MD_PIPELINE --> MD_VECTORS
    MD_VECTORS --> MD_SIZE
    MD_SIZE --> MD_SPEED
    
    LG_PIPELINE --> LG_VECTORS
    LG_VECTORS --> LG_SIZE
    LG_SIZE --> LG_SPEED
```

Sources: [meta/en_core_web_sm-2.1.0a0.json:34-34](), [meta/zh_core_web_md-3.0.0a0.json:175-175](), [meta/zh_core_web_lg-3.0.0a0.json:175-175]()

## Vector Embeddings by Size

The primary differentiator between model sizes is the number of word vectors included:

**Vector Configuration Across Sizes**

```mermaid
graph LR
    subgraph "Vector_Metadata"
        VECTORS_FIELD["vectors field"]
        WIDTH_FIELD["width field"]
        KEYS_FIELD["keys field"]
        NAME_FIELD["name field"]
    end
    
    subgraph "Small_Models"
        SM_NO_VECTORS["No vectors field<br/>in metadata"]
        SM_FAST["Fastest processing"]
        SM_MINIMAL["Minimal storage"]
    end
    
    subgraph "Medium_Models"
        MD_20K["vectors: 20000"]
        MD_WIDTH["width: 300"]
        MD_KEYS["keys: 500000"]
        MD_BALANCED["Balanced accuracy"]
    end
    
    subgraph "Large_Models"
        LG_500K["vectors: 500000"]
        LG_WIDTH["width: 300"]
        LG_KEYS["keys: 500000"]
        LG_ACCURATE["Highest accuracy"]
    end
    
    VECTORS_FIELD --> MD_20K
    VECTORS_FIELD --> LG_500K
    WIDTH_FIELD --> MD_WIDTH
    WIDTH_FIELD --> LG_WIDTH
    KEYS_FIELD --> MD_KEYS
    KEYS_FIELD --> LG_KEYS
    
    SM_NO_VECTORS --> SM_FAST
    MD_20K --> MD_BALANCED
    LG_500K --> LG_ACCURATE
```

Sources: [meta/zh_core_web_md-3.0.0a0.json:12-17](), [meta/zh_core_web_lg-3.0.0a0.json:12-17]()

## Performance Characteristics

Model performance varies significantly across size variants, with different optimization priorities:

| Metric | Small (sm) | Medium (md) | Large (lg) |
|--------|------------|-------------|------------|
| **Speed** | ~5,400 tokens/sec | ~6,100 tokens/sec | ~5,600 tokens/sec |
| **Memory** | Lowest (~25MB) | Medium (~80MB) | Highest (~580MB) |
| **NER F1** | ~85.6 | ~69.5 | ~70.0 |
| **POS Accuracy** | ~96.8% | ~89.9% | ~90.1% |
| **UAS** | ~91.8% | ~70.2% | ~70.5% |

**Performance Trade-off Matrix**

```mermaid
graph TB
    subgraph "Performance_Dimensions"
        SPEED["Speed (tokens/sec)"]
        ACCURACY["Accuracy (F1/%)"]
        MEMORY["Memory Usage (MB)"]
        VECTORS["Vector Coverage"]
    end
    
    subgraph "sm_characteristics"
        SM_SPEED["5,400 tokens/sec"]
        SM_ACCURACY["High for core tasks"]
        SM_MEMORY["25-50 MB"]
        SM_VECTORS["No vectors"]
    end
    
    subgraph "md_characteristics"
        MD_SPEED["6,100 tokens/sec"]
        MD_ACCURACY["Balanced performance"]
        MD_MEMORY["50-100 MB"]
        MD_VECTORS["20K vectors"]
    end
    
    subgraph "lg_characteristics"
        LG_SPEED["5,600 tokens/sec"]
        LG_ACCURACY["Vector-enhanced"]
        LG_MEMORY["400-600 MB"]
        LG_VECTORS["500K vectors"]
    end
    
    SPEED --> SM_SPEED
    SPEED --> MD_SPEED
    SPEED --> LG_SPEED
    
    ACCURACY --> SM_ACCURACY
    ACCURACY --> MD_ACCURACY
    ACCURACY --> LG_ACCURACY
    
    MEMORY --> SM_MEMORY
    MEMORY --> MD_MEMORY
    MEMORY --> LG_MEMORY
    
    VECTORS --> SM_VECTORS
    VECTORS --> MD_VECTORS
    VECTORS --> LG_VECTORS
```

Sources: [meta/en_core_web_sm-2.1.0a0.json:27-33](), [meta/zh_core_web_md-3.0.0a0.json:149-163](), [meta/zh_core_web_lg-3.0.0a0.json:149-163]()

## Metadata Structure Differences

The `meta/*.json` files reveal how size variants are differentiated in the model metadata:

**Key Metadata Fields by Size**

```mermaid
graph TB
    subgraph "Common_Fields"
        NAME["name field"]
        VERSION["version field"]
        PIPELINE["pipeline array"]
        PERFORMANCE["performance object"]
        SIZE_FIELD["size field"]
    end
    
    subgraph "Size_Specific_Fields"
        VECTORS_OBJECT["vectors object"]
        VECTORS_COUNT["vectors.vectors"]
        VECTORS_WIDTH["vectors.width"]
        VECTORS_KEYS["vectors.keys"]
        VECTORS_NAME["vectors.name"]
    end
    
    subgraph "sm_metadata"
        SM_NAME["core_web_sm"]
        SM_SIZE["25-50 MB"]
        SM_NO_VECTORS["vectors: undefined"]
    end
    
    subgraph "md_metadata"
        MD_NAME["core_web_md"]
        MD_SIZE["50-100 MB"]
        MD_VECTORS_20K["vectors: 20000"]
    end
    
    subgraph "lg_metadata"
        LG_NAME["core_web_lg"]
        LG_SIZE["400-600 MB"]
        LG_VECTORS_500K["vectors: 500000"]
    end
    
    NAME --> SM_NAME
    NAME --> MD_NAME
    NAME --> LG_NAME
    
    SIZE_FIELD --> SM_SIZE
    SIZE_FIELD --> MD_SIZE
    SIZE_FIELD --> LG_SIZE
    
    VECTORS_COUNT --> SM_NO_VECTORS
    VECTORS_COUNT --> MD_VECTORS_20K
    VECTORS_COUNT --> LG_VECTORS_500K
```

Sources: [meta/en_core_web_sm-2.1.0a0.json:16-16](), [meta/zh_core_web_md-3.0.0a0.json:3-3](), [meta/zh_core_web_lg-3.0.0a0.json:12-17]()

## Pipeline Component Consistency

All size variants maintain identical pipeline architectures for core functionality:

```mermaid
graph LR
    subgraph "Core_Pipeline"
        TOK2VEC["tok2vec"]
        TAGGER["tagger"]
        PARSER["parser"]
        NER["ner"]
        ATTR_RULER["attribute_ruler"]
    end
    
    subgraph "Size_Variants"
        SM_PIPELINE["sm models"]
        MD_PIPELINE["md models"]
        LG_PIPELINE["lg models"]
    end
    
    TOK2VEC --> TAGGER
    TAGGER --> PARSER
    PARSER --> NER
    NER --> ATTR_RULER
    
    SM_PIPELINE --> TOK2VEC
    MD_PIPELINE --> TOK2VEC
    LG_PIPELINE --> TOK2VEC
```

The `pipeline` field in metadata shows consistent component ordering across all sizes: `["tok2vec", "tagger", "parser", "ner", "attribute_ruler"]`.

Sources: [meta/zh_core_web_md-3.0.0a0.json:131-137](), [meta/zh_core_web_lg-3.0.0a0.json:131-137]()

## Selection Guidelines

Choose model size based on deployment constraints and accuracy requirements:

| Use Case | Recommended Size | Rationale |
|----------|------------------|-----------|
| **Production API** | `sm` | Fastest processing, minimal memory |
| **Development/Testing** | `sm` | Quick iteration, sufficient accuracy |
| **Desktop Applications** | `md` | Good balance of size and accuracy |
| **Research/Analysis** | `lg` | Maximum accuracy with vector similarity |
| **Mobile/Edge** | `sm` | Storage and memory constraints |
| **Semantic Search** | `lg` | Requires dense vector representations |

The size suffix directly correlates to the model filename pattern in the repository structure and compatibility matrices.

Sources: [meta/en_core_web_sm-2.1.0a0.json:1-38](), [meta/zh_core_web_md-3.0.0a0.json:1-177](), [meta/zh_core_web_lg-3.0.0a0.json:1-177]()

---

# Page: Language Coverage

# Language Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta/el_core_news_sm-2.2.0.json](meta/el_core_news_sm-2.2.0.json)
- [meta/zh_core_web_lg-3.0.0a0.json](meta/zh_core_web_lg-3.0.0a0.json)
- [tests/.flake8](tests/.flake8)
- [tests/lang/de/test_parser.py](tests/lang/de/test_parser.py)
- [tests/lang/de/test_tagger.py](tests/lang/de/test_tagger.py)
- [tests/lang/zh/__init__.py](tests/lang/zh/__init__.py)
- [tests/lang/zh/test_tagger.py](tests/lang/zh/test_tagger.py)

</details>



## Purpose and Scope

This document provides an overview of the languages supported by the spaCy models repository, their specific linguistic characteristics, pipeline configurations, and testing requirements. It covers the technical implementation details of how different languages are handled within the model architecture, including tagset variations, pipeline component differences, and language-specific processing requirements.

For detailed information about European language implementations, see [European Languages](#5.1). For Asian language specifics including Chinese and Japanese models, see [Asian Languages](#5.2).

## Language Organization and Distribution

The spaCy models repository organizes languages into distinct categories based on linguistic families and technical requirements. The following diagram illustrates the current language coverage and model distribution:

### Language Coverage Architecture

```mermaid
graph TB
    subgraph "European Languages"
        GERMANIC["Germanic Languages<br/>en, de, da, nb, sv, nl"]
        ROMANCE["Romance Languages<br/>es, fr, it, pt, ro"]  
        HELLENIC["Hellenic Languages<br/>el"]
        FINNO_UGRIC["Finno-Ugric Languages<br/>fi"]
    end
    
    subgraph "Slavic Languages"
        WEST_SLAVIC["West Slavic<br/>pl"]
        EAST_SLAVIC["East Slavic<br/>ru, uk"]
        SOUTH_SLAVIC["South Slavic<br/>hr, sl"]
        BALTIC["Baltic<br/>lt"]
    end
    
    subgraph "Asian Languages"
        SINO_TIBETAN["Sino-Tibetan<br/>zh"]
        JAPONIC["Japonic<br/>ja"]
        KOREANIC["Koreanic<br/>ko"]
    end
    
    subgraph "Multilingual Models"
        XX_MODELS["xx_ent_wiki_sm<br/>Cross-language NER"]
    end
    
    subgraph "Pipeline Components"
        TOK2VEC["tok2vec"]
        TAGGER["tagger"]  
        PARSER["parser"]
        NER["ner"]
        SENTER["senter"]
        ATTR_RULER["attribute_ruler"]
        MORPHOLOGIZER["morphologizer"]
    end
    
    GERMANIC --> TOK2VEC
    ROMANCE --> TOK2VEC
    HELLENIC --> TAGGER
    SINO_TIBETAN --> TOK2VEC
    
    TOK2VEC --> TAGGER
    TOK2VEC --> PARSER
    TAGGER --> PARSER
    PARSER --> NER
    SENTER --> NER
    NER --> ATTR_RULER
    MORPHOLOGIZER --> PARSER
```

Sources: [meta/el_core_news_sm-2.2.0.json:21-25](), [meta/zh_core_web_lg-3.0.0a0.json:131-137]()

## Pipeline Architecture Variations

Different languages require distinct pipeline configurations based on their linguistic properties. The following diagram shows the technical implementation of pipeline variations across language families:

### Language-Specific Pipeline Configurations

```mermaid
graph LR
    subgraph "Greek Models"
        EL_PIPELINE["el_core_news_sm<br/>tagger → parser → ner"]
        EL_TAGSET["Greek Tagset<br/>ADJ, ADP, ADV, AUX<br/>AtDf, AsPpSp"]
        EL_NER["Greek NER<br/>EVENT, GPE, LOC<br/>ORG, PERSON, PRODUCT"]
    end
    
    subgraph "Chinese Models"  
        ZH_PIPELINE["zh_core_web_lg<br/>tok2vec → tagger → parser → ner"]
        ZH_TAGSET["Chinese Tagset<br/>AD, AS, BA, CC, CD<br/>NN, NR, NT, VV"]
        ZH_NER["Chinese NER<br/>CARDINAL, DATE, EVENT<br/>GPE, PERSON, ORG"]
        ZH_DISABLED["Disabled Components<br/>senter"]
    end
    
    subgraph "German Models"
        DE_TAGSET["German STTS Tagset<br/>ADJA, ADJD, ADV, APPR<br/>NN, VVFIN, PPER"]
        DE_PUNCT["German Punctuation<br/>$., $(, $,"]
        DE_DEPS["German Dependencies<br/>ROOT, ac, adc, ag, ams<br/>sb, oa, nk"]
    end
    
    EL_PIPELINE --> EL_TAGSET
    EL_PIPELINE --> EL_NER
    ZH_PIPELINE --> ZH_TAGSET  
    ZH_PIPELINE --> ZH_NER
    ZH_PIPELINE --> ZH_DISABLED
    DE_TAGSET --> DE_PUNCT
    DE_TAGSET --> DE_DEPS
```

Sources: [meta/el_core_news_sm-2.2.0.json:44-63](), [meta/zh_core_web_lg-3.0.0a0.json:20-56](), [tests/lang/de/test_tagger.py:31-38](), [tests/lang/de/test_parser.py:14-23]()

## Language-Specific Testing Patterns

Each language implements specialized testing patterns to validate linguistic accuracy and model performance. The testing infrastructure adapts to language-specific requirements:

| Language | Test Components | Tagset Validation | Special Considerations |
|----------|----------------|-------------------|----------------------|
| German (`de`) | `test_tagger.py`, `test_parser.py` | STTS tagset (38 tags) | Punctuation handling, compound words |
| Chinese (`zh`) | `test_tagger.py` | Chinese tagset (35 tags) | Space tokenization, segmentation |
| Greek (`el`) | Metadata validation | Universal Dependencies | Custom NER schema |

### German Language Testing

German models implement comprehensive tagset validation using the STTS (Stuttgart-Tübingen Tagset):

```python
# Validated STTS tags from test_de_tagger_tagset
gold_tags = {"$(", "$,", "$.", "ADJA", "ADJD", "ADV", "APPO", "APPR",
             "APPRART", "APZR", "ART", "CARD", "FM", "ITJ", "KOKOM", "KON",
             "KOUI", "KOUS", "NE", "NN", "NNE", "PDAT", "PDS", "PIAT",
             "PIS", "PPER", "PPOSAT", "PPOSS", "PRELAT", "PRELS", "PRF",
             "PROAV", "PTKA", "PTKANT", "PTKNEG", "PTKVZ", "PTKZU", "PWAT",
             "PWAV", "PWS", "TRUNC", "VAFIN", "VAIMP", "VAINF", "VAPP",
             "VMFIN", "VMINF", "VMPP", "VVFIN", "VVIMP", "VVINF", "VVIZU",
             "VVPP", "XY"}
```

The German dependency parser validates against a specific dependency tagset including specialized German grammatical relations like `sb` (subject), `oa` (accusative object), and `nk` (noun kernel modifier).

Sources: [tests/lang/de/test_tagger.py:31-38](), [tests/lang/de/test_parser.py:14-23]()

### Chinese Language Processing

Chinese models require special handling for tokenization and space processing due to the lack of explicit word boundaries:

```python
# Chinese space handling validation
def test_zh_tagger_spaces(NLP):
    doc = NLP("作为语言而言，为世界使用人数最多的语言，  目前世界有五分之一人口做\n\n为母语。")
    for t in doc:
        if t.is_space:
            assert t.pos_ == "SPACE"
            assert t.tag_ == "_SP"
```

The Chinese pipeline includes a specialized segmenter and uses the `spacy-pkuseg` dependency for accurate tokenization.

Sources: [tests/lang/zh/test_tagger.py:1-11](), [meta/zh_core_web_lg-3.0.0a0.json:171-173]()

## Model Performance and Resource Requirements

Different languages exhibit varying performance characteristics and resource requirements based on their linguistic complexity:

### Performance Metrics by Language

| Language | Model Size | Accuracy Metrics | Special Requirements |
|----------|------------|------------------|---------------------|
| Greek (`el_core_news_sm`) | 10 MB | LAS: 80.98, UAS: 84.40, NER F1: 71.88 | CC BY-NC-SA 3.0 license |
| Chinese (`zh_core_web_lg`) | 582 MB | UAS: 70.45, LAS: 65.38, NER F1: 70.04 | 500K word vectors, pkuseg |

The Chinese large model requires significantly more resources due to its 500,000 word vectors and specialized tokenization requirements, while the Greek small model prioritizes efficiency with a compact 10 MB footprint.

Sources: [meta/el_core_news_sm-2.2.0.json:29-36](), [meta/zh_core_web_lg-3.0.0a0.json:149-162](), [meta/zh_core_web_lg-3.0.0a0.json:12-17]()

## Tagset and Label System Variations

Each language family implements distinct tagset systems reflecting their linguistic properties:

### Cross-Language Tagset Comparison

```mermaid
graph TB
    subgraph "Universal Dependencies Base"
        UD_CORE["ADJ, ADP, ADV, AUX<br/>CCONJ, DET, NOUN<br/>NUM, PART, PRON"]
    end
    
    subgraph "Greek Specific Extensions"  
        EL_TAGS["AsPpSp, AtDf<br/>Language-specific morphology"]
    end
    
    subgraph "Chinese Specific Tags"
        ZH_TAGS["BA, DEC, DEG, DER<br/>Chinese grammatical particles"]
        ZH_FUNCTION["AS, CC, CS<br/>Functional categories"]
    end
    
    subgraph "German STTS System"
        DE_VERBAL["VAFIN, VAIMP, VAINF<br/>Auxiliary verb forms"]
        DE_NOMINAL["NN, NNE, NE<br/>Noun categories"]
        DE_FUNCTIONAL["KOKOM, KOUS, KOUI<br/>Conjunction types"]
    end
    
    UD_CORE --> EL_TAGS
    UD_CORE --> ZH_TAGS
    ZH_TAGS --> ZH_FUNCTION
    DE_VERBAL --> DE_NOMINAL
    DE_NOMINAL --> DE_FUNCTIONAL
```

Sources: [meta/el_core_news_sm-2.2.0.json:44-64](), [meta/zh_core_web_lg-3.0.0a0.json:20-56](), [tests/lang/de/test_tagger.py:31-38]()

## Testing Infrastructure Integration

The language coverage system integrates with the repository's testing infrastructure through standardized test patterns:

- Test files located in `tests/lang/{language_code}/` directories
- Common test utilities in `tests/util.py` for cross-language functionality  
- Performance threshold validation via `performance_thresholds.csv`
- Language-specific test data in `tests/data/test_files/{language_code}/`

Each language implements the `NLP` fixture pattern for model loading and validation, ensuring consistent testing across all supported languages while accommodating language-specific requirements.

Sources: [tests/lang/de/test_tagger.py:7-9](), [tests/lang/zh/__init__.py:1]()

---

# Page: European Languages

# European Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta/de_core_news_md-2.1.0a0.json](meta/de_core_news_md-2.1.0a0.json)
- [meta/de_core_news_md-3.0.0a0.json](meta/de_core_news_md-3.0.0a0.json)
- [meta/de_core_news_sm-3.0.0a0.json](meta/de_core_news_sm-3.0.0a0.json)
- [meta/de_dep_news_trf-3.0.0a0.json](meta/de_dep_news_trf-3.0.0a0.json)
- [meta/el_core_news_lg-3.0.0a0.json](meta/el_core_news_lg-3.0.0a0.json)
- [meta/el_core_news_md-3.0.0a0.json](meta/el_core_news_md-3.0.0a0.json)
- [meta/el_core_news_sm-3.0.0a0.json](meta/el_core_news_sm-3.0.0a0.json)
- [meta/en_core_web_lg-3.0.0a0.json](meta/en_core_web_lg-3.0.0a0.json)
- [meta/es_core_news_md-2.1.0a0.json](meta/es_core_news_md-2.1.0a0.json)
- [tests/.flake8](tests/.flake8)
- [tests/lang/de/test_parser.py](tests/lang/de/test_parser.py)
- [tests/lang/de/test_tagger.py](tests/lang/de/test_tagger.py)
- [tests/lang/pl/test_tagger.py](tests/lang/pl/test_tagger.py)

</details>



This page covers the European language models and testing infrastructure in the spaCy models repository. It documents the supported European languages, their model variants, linguistic features, and validation frameworks. For information about Asian language models, see [Asian Languages](#5.2). For details about model metadata structure, see [Model Metadata System](#4).

## Supported Languages

The repository provides comprehensive language models for major European languages, with varying levels of complexity and linguistic feature support:

| Language | Code | Model Types | Size Variants | Linguistic Features |
|----------|------|-------------|---------------|-------------------|
| German | `de` | core_news, dep_news, trf | sm, md, lg | Morphology, Complex Case System |
| Greek | `el` | core_news | sm, md, lg | Rich Morphology, Case/Gender/Number |
| Spanish | `es` | core_news | md | Standard Pipeline |
| English | `en` | core_web | lg | Full NLP Pipeline |
| Polish | `pl` | - | - | Test Infrastructure Only |

Sources: [meta/de_core_news_md-3.0.0a0.json:1-5](), [meta/el_core_news_lg-3.0.0a0.json:1-5](), [meta/es_core_news_md-2.1.0a0.json:1-5](), [meta/en_core_web_lg-3.0.0a0.json:1-5]()

## Model Architecture and Pipeline Components

### Standard Pipeline Architecture

```mermaid
graph TD
    INPUT["Raw Text Input"] --> TOK2VEC["tok2vec"]
    TOK2VEC --> BRANCH{{"Language Branch"}}
    
    BRANCH --> GERMAN["German Pipeline"]
    BRANCH --> GREEK["Greek Pipeline"] 
    BRANCH --> SPANISH["Spanish Pipeline"]
    BRANCH --> ENGLISH["English Pipeline"]
    
    GERMAN --> DE_TAGGER["tagger (STTS)"]
    GERMAN --> DE_MORPH["morphologizer"]
    DE_TAGGER --> DE_PARSER["parser"]
    DE_MORPH --> DE_PARSER
    DE_PARSER --> DE_NER["ner"]
    DE_NER --> DE_ATTR["attribute_ruler"]
    DE_ATTR --> DE_LEMMA["lemmatizer"]
    
    GREEK --> EL_MORPH["morphologizer (Rich)"]
    EL_MORPH --> EL_PARSER["parser (UD)"]
    EL_PARSER --> EL_NER["ner"]
    EL_NER --> EL_ATTR["attribute_ruler"]
    EL_ATTR --> EL_LEMMA["lemmatizer"]
    
    SPANISH --> ES_TAGGER["tagger"]
    ES_TAGGER --> ES_PARSER["parser"]
    ES_PARSER --> ES_NER["ner"]
    
    ENGLISH --> EN_TAGGER["tagger (Penn)"]
    EN_TAGGER --> EN_PARSER["parser"]
    EN_PARSER --> EN_NER["ner"]
```

Sources: [meta/de_core_news_md-3.0.0a0.json:428-435](), [meta/el_core_news_lg-3.0.0a0.json:428-435](), [meta/es_core_news_md-2.1.0a0.json:19-23]()

### German Language Specificity

German models use the STTS tagset and include specialized handling for German linguistic complexity:

```mermaid
graph LR
    GERMAN_INPUT["German Text"] --> TOKENIZER["Tokenization"]
    TOKENIZER --> TOK2VEC["tok2vec"]
    TOK2VEC --> TAGGER["STTS Tagger"]
    TOK2VEC --> MORPHOLOGIZER["Morphologizer"]
    
    TAGGER --> STTS_TAGS["STTS Tags<br/>$(, $,, $.<br/>ADJA, ADJD, ADV<br/>NN, NE, PPER"]
    MORPHOLOGIZER --> MORPH_FEATURES["Morphological Features<br/>Case=Nom|Gen|Dat|Acc<br/>Gender=Masc|Fem|Neut<br/>Number=Sing|Plur"]
    
    STTS_TAGS --> PARSER["Dependency Parser"]
    MORPH_FEATURES --> PARSER
    PARSER --> NER["Named Entity Recognition"]
    NER --> LEMMATIZER["Rule-based Lemmatizer"]
```

Sources: [meta/de_core_news_md-3.0.0a0.json:20-75](), [meta/de_core_news_md-3.0.0a0.json:76-500](), [tests/lang/de/test_tagger.py:27-39]()

## Language-Specific Features

### German STTS Tagset Validation

The German models use comprehensive STTS (Stuttgart-Tübingen Tagset) validation:

```mermaid
graph TD
    DE_TEXT["German Text Input"] --> DE_TAGGER["German Tagger"]
    DE_TAGGER --> STTS_VALIDATION{"STTS Tagset Validation"}
    
    STTS_VALIDATION --> PUNCT_TAGS["Punctuation Tags<br/>$(, $,, $."]
    STTS_VALIDATION --> ADJ_TAGS["Adjective Tags<br/>ADJA, ADJD"]
    STTS_VALIDATION --> NOUN_TAGS["Noun Tags<br/>NN, NE, NNE"]
    STTS_VALIDATION --> VERB_TAGS["Verb Tags<br/>VAFIN, VAINF, VVFIN<br/>VVINF, VMFIN"]
    STTS_VALIDATION --> PRON_TAGS["Pronoun Tags<br/>PPER, PPOSAT, PPOSS<br/>PRELAT, PRELS"]
    
    PUNCT_TAGS --> TEST_CORPUS["de_pud-ud-test.stts.json"]
    ADJ_TAGS --> TEST_CORPUS
    NOUN_TAGS --> TEST_CORPUS
    VERB_TAGS --> TEST_CORPUS
    PRON_TAGS --> TEST_CORPUS
```

Sources: [tests/lang/de/test_tagger.py:30-39](), [tests/lang/de/test_tagger.py:27-28]()

### Greek Morphological Complexity

Greek models feature the most complex morphological system among European languages:

```mermaid
graph TD
    EL_INPUT["Greek Text"] --> EL_MORPH["Greek Morphologizer"]
    EL_MORPH --> CASE_SYSTEM["Case System"]
    EL_MORPH --> GENDER_SYSTEM["Gender System"]
    EL_MORPH --> NUMBER_SYSTEM["Number System"]
    EL_MORPH --> POS_SYSTEM["POS System"]
    
    CASE_SYSTEM --> CASES["Case=Nom|Gen|Acc|Dat|Voc"]
    GENDER_SYSTEM --> GENDERS["Gender=Masc|Fem|Neut"]
    NUMBER_SYSTEM --> NUMBERS["Number=Sing|Plur"]
    POS_SYSTEM --> POS_TAGS["POS=NOUN|VERB|ADJ|DET<br/>PRON|ADP|ADV|CCONJ"]
    
    CASES --> COMPLEX_FEATURES["Combined Features<br/>Case=Nom|Definite=Def<br/>|Gender=Fem|Number=Sing<br/>|POS=DET|PronType=Art"]
    GENDERS --> COMPLEX_FEATURES
    NUMBERS --> COMPLEX_FEATURES
    POS_TAGS --> COMPLEX_FEATURES
```

Sources: [meta/el_core_news_lg-3.0.0a0.json:20-378](), [meta/el_core_news_md-3.0.0a0.json:20-378]()

## Testing Infrastructure

### Language-Specific Test Framework

```mermaid
graph TD
    TEST_FRAMEWORK["Language Test Framework"] --> DE_TESTS["German Tests"]
    TEST_FRAMEWORK --> PL_TESTS["Polish Tests"]
    TEST_FRAMEWORK --> COMMON_TESTS["Common European Tests"]
    
    DE_TESTS --> DE_TAGGER_TEST["test_de_tagger.py"]
    DE_TESTS --> DE_PARSER_TEST["test_de_parser.py"]
    
    DE_TAGGER_TEST --> STTS_VALIDATION["STTS Tagset Validation"]
    DE_TAGGER_TEST --> PUNCT_HANDLING["Punctuation Handling"]
    DE_TAGGER_TEST --> SPACE_HANDLING["Space Token Handling"]
    DE_TAGGER_TEST --> LEMMA_TESTS["Lemmatization Tests"]
    
    DE_PARSER_TEST --> DEP_VALIDATION["Dependency Label Validation"]
    
    PL_TESTS --> PL_TAGGER_TEST["test_pl_tagger.py"]
    PL_TAGGER_TEST --> PL_SPACE_HANDLING["Polish Space Handling"]
    PL_TAGGER_TEST --> PL_LEMMA_TESTS["Polish Lemmatization"]
    
    COMMON_TESTS --> NLP_FIXTURE["NLP Pytest Fixture"]
    COMMON_TESTS --> CORPUS_TESTS["Test Corpus Validation"]
```

Sources: [tests/lang/de/test_tagger.py:1-10](), [tests/lang/de/test_parser.py:1-10](), [tests/lang/pl/test_tagger.py:1-5]()

### German Dependency Parser Testing

German dependency parsing uses a specialized label set validation:

```mermaid
graph LR
    DE_PARSER_INPUT["German Parser Input"] --> DEP_LABELS["Dependency Labels"]
    DEP_LABELS --> CORE_DEPS["Core Dependencies<br/>ROOT, ac, adc, ag<br/>ams, app, avc, cc"]
    DEP_LABELS --> CLAUSE_DEPS["Clause Dependencies<br/>cd, cj, cm, cp<br/>cvc, da, dm, ep"]
    DEP_LABELS --> VERBAL_DEPS["Verbal Dependencies<br/>ju, mnr, mo, ng<br/>nk, nmc, oa, oc"]
    DEP_LABELS --> MISC_DEPS["Miscellaneous Dependencies<br/>og, op, par, pd<br/>pg, ph, pm, pnc"]
    
    CORE_DEPS --> VALIDATION["dep_validation"]
    CLAUSE_DEPS --> VALIDATION
    VERBAL_DEPS --> VALIDATION
    MISC_DEPS --> VALIDATION
    
    VALIDATION --> TEST_CORPUS["de_pud-ud-test.stts.json"]
```

Sources: [tests/lang/de/test_parser.py:14-23](), [tests/lang/de/test_parser.py:25-36]()

## Performance Characteristics

European language models demonstrate varying performance characteristics based on linguistic complexity:

| Language | Token Accuracy | POS Accuracy | Morphology | UAS | LAS | NER F1 |
|----------|----------------|--------------|------------|-----|-----|--------|
| German (md) | 100.0% | - | 91.99% | 88.01% | 84.81% | 76.07% |
| Greek (lg) | 100.0% | 96.47% | 91.99% | 88.01% | 84.81% | 76.07% |
| Greek (md) | 100.0% | 95.9% | 91.11% | 88.23% | 84.66% | 75.83% |
| Spanish (md) | 100.0% | 97.18% | - | 90.73% | 87.96% | 89.52% |
| English (lg) | 99.97% | 97.39% | - | 92.15% | 90.37% | 85.39% |

Sources: [meta/de_core_news_md-3.0.0a0.json:448-463](), [meta/el_core_news_lg-3.0.0a0.json:448-463](), [meta/el_core_news_md-3.0.0a0.json:448-463](), [meta/es_core_news_md-2.1.0a0.json:2-9](), [meta/en_core_web_lg-3.0.0a0.json:165-180]()

### Model Size and Vector Characteristics

```mermaid
graph TD
    SIZE_VARIANTS["Model Size Variants"] --> SMALL["Small Models (sm)"]
    SIZE_VARIANTS --> MEDIUM["Medium Models (md)"]
    SIZE_VARIANTS --> LARGE["Large Models (lg)"]
    
    SMALL --> SM_VECTORS["No Vectors<br/>vectors: 0<br/>keys: 0"]
    MEDIUM --> MD_VECTORS["20K Vectors<br/>vectors: 20000<br/>width: 300"]
    LARGE --> LG_VECTORS["500K Vectors<br/>vectors: 500000<br/>width: 300"]
    
    SM_VECTORS --> GERMAN_SM["de_core_news_sm<br/>Size: ~50MB"]
    MD_VECTORS --> GERMAN_MD["de_core_news_md<br/>Size: ~100MB"]
    MD_VECTORS --> GREEK_MD["el_core_news_md<br/>Size: 48MB"]
    LG_VECTORS --> GREEK_LG["el_core_news_lg<br/>Size: 549MB"]
    LG_VECTORS --> ENGLISH_LG["en_core_web_lg<br/>Size: 747MB"]
```

Sources: [meta/de_core_news_sm-3.0.0a0.json:12-17](), [meta/de_core_news_md-3.0.0a0.json:12-17](), [meta/el_core_news_md-3.0.0a0.json:12-17](), [meta/el_core_news_lg-3.0.0a0.json:12-17](), [meta/en_core_web_lg-3.0.0a0.json:12-17]()

---

# Page: Asian Languages

# Asian Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta/zh_core_web_lg-3.0.0a0.json](meta/zh_core_web_lg-3.0.0a0.json)
- [meta/zh_core_web_md-3.0.0a0.json](meta/zh_core_web_md-3.0.0a0.json)
- [meta/zh_core_web_sm-3.0.0a0.json](meta/zh_core_web_sm-3.0.0a0.json)
- [tests/lang/da/test_morphologizer.py](tests/lang/da/test_morphologizer.py)
- [tests/lang/zh/__init__.py](tests/lang/zh/__init__.py)
- [tests/lang/zh/test_tagger.py](tests/lang/zh/test_tagger.py)

</details>



This document covers the spaCy models and testing infrastructure for Asian languages. Currently, the repository primarily supports Chinese language models with comprehensive pipeline components for tokenization, tagging, parsing, and named entity recognition. The Asian language models have unique characteristics compared to European languages, particularly in tokenization and writing system handling.

For information about European language models, see [European Languages](#5.1). For details about the core testing framework used across all languages, see [Core Testing Framework](#3.1).

## Chinese Language Models

The repository provides Chinese language support through the `zh_core_web_*` model family, which includes small, medium, and large variants. These models are specifically designed to handle Chinese text processing challenges including word segmentation, character-based writing systems, and Chinese-specific linguistic structures.

The Chinese models use the OntoNotes 5 dataset as their training source and require the `spacy-pkuseg` package for proper tokenization and segmentation functionality.

Sources: [meta/zh_core_web_lg-3.0.0a0.json:1-177](), [meta/zh_core_web_md-3.0.0a0.json:1-177](), [meta/zh_core_web_sm-3.0.0a0.json:1-177]()

## Model Architecture and Pipeline

The Chinese models follow a consistent pipeline architecture across all size variants, with specific components optimized for Chinese language processing:

```mermaid
flowchart TD
    subgraph "Chinese Model Pipeline"
        input["Chinese Text Input"]
        pkuseg["spacy-pkuseg tokenizer"]
        tok2vec["tok2vec component"]
        tagger["tagger component"]
        parser["parser component"]
        ner["ner component"]
        senter["senter component (disabled)"]
        attr["attribute_ruler component"]
        output["Processed Document"]
    end
    
    subgraph "Component Labels"
        pos_tags["Chinese POS Tags<br/>AD, AS, BA, CC, CD, CS, DEC, DEG<br/>NN, NR, NT, VA, VC, VE, VV, etc."]
        dep_labels["Dependency Relations<br/>advmod:dvp, advmod:loc, advmod:rcomp<br/>compound:nn, compound:vc<br/>nmod:assmod, nmod:poss, etc."]
        ner_labels["NER Entities<br/>CARDINAL, DATE, EVENT, FAC<br/>GPE, PERSON, ORG, etc."]
    end
    
    input --> pkuseg
    pkuseg --> tok2vec
    tok2vec --> tagger
    tagger --> parser
    parser --> ner
    ner --> attr
    attr --> output
    
    tagger -.-> pos_tags
    parser -.-> dep_labels
    ner -.-> ner_labels
    senter -.-> parser
```

The pipeline configuration is defined in the metadata files with the `pipeline` field specifying the active components: `["tok2vec", "tagger", "parser", "ner", "attribute_ruler"]`. The `senter` component is available but disabled by default.

Sources: [meta/zh_core_web_lg-3.0.0a0.json:131-147](), [meta/zh_core_web_md-3.0.0a0.json:131-147](), [meta/zh_core_web_sm-3.0.0a0.json:131-147]()

## Tokenization and Segmentation

Chinese language processing requires specialized tokenization due to the lack of explicit word boundaries in Chinese text. The models use the `spacy-pkuseg` package as a dependency to handle word segmentation:

```mermaid
graph LR
    subgraph "Chinese Tokenization Process"
        raw["Raw Chinese Text<br/>作为语言而言，为世界使用人数最多的语言"]
        pkuseg_dep["spacy-pkuseg>=0.0.27,<0.1.0"]
        segments["Word Segments<br/>作为 | 语言 | 而言 | ， | 为 | 世界 | 使用 | 人数 | 最多 | 的 | 语言"]
        tokens["spaCy Tokens<br/>with POS tags and features"]
    end
    
    raw --> pkuseg_dep
    pkuseg_dep --> segments
    segments --> tokens
```

The tokenization process is validated through specific tests that ensure proper handling of spaces and special characters. The test suite verifies that space characters receive the correct POS tag `SPACE` and tag `_SP`.

Sources: [meta/zh_core_web_lg-3.0.0a0.json:171-173](), [tests/lang/zh/test_tagger.py:1-23]()

## Chinese Linguistic Features

The Chinese models use language-specific tag sets and dependency relations that reflect Chinese grammatical structures:

### POS Tag Set

The Chinese models use a comprehensive POS tag set derived from Chinese linguistic analysis:

| Category | Tags | Description |
|----------|------|-------------|
| Adverbs | `AD` | Adverbs |
| Aspect Markers | `AS` | Aspect particles |
| Prepositions | `BA`, `P` | Ba-construction and prepositions |
| Conjunctions | `CC`, `CS` | Coordinating and subordinating conjunctions |
| Numerals | `CD`, `OD` | Cardinal and ordinal numbers |
| Particles | `DEC`, `DEG`, `DER`, `DEV` | Various Chinese particles |
| Nouns | `NN`, `NR`, `NT` | Common nouns, proper nouns, temporal nouns |
| Verbs | `VA`, `VC`, `VE`, `VV` | Various verb categories |

### Dependency Relations

Chinese dependency parsing uses specialized relations that capture Chinese-specific syntactic patterns:

| Relation | Description |
|----------|-------------|
| `advmod:dvp` | Adverbial modifier in DVP construction |
| `advmod:loc` | Locative adverbial modifier |
| `compound:nn` | Noun-noun compound |
| `compound:vc` | Verb-complement compound |
| `nmod:assmod` | Associative modifier |
| `aux:ba` | Ba-construction auxiliary |
| `mark:clf` | Classifier marker |

Sources: [meta/zh_core_web_lg-3.0.0a0.json:18-104](), [meta/zh_core_web_md-3.0.0a0.json:18-104](), [meta/zh_core_web_sm-3.0.0a0.json:18-104]()

## Size Variants and Performance

The Chinese models are available in three size variants with different performance characteristics and resource requirements:

```mermaid
graph TB
    subgraph "Chinese Model Variants"
        sm["zh_core_web_sm<br/>Size: 52 MB<br/>Vectors: 0<br/>Speed: 6588 tokens/sec"]
        md["zh_core_web_md<br/>Size: 81 MB<br/>Vectors: 20K (300d)<br/>Speed: 6140 tokens/sec"]
        lg["zh_core_web_lg<br/>Size: 582 MB<br/>Vectors: 500K (300d)<br/>Speed: 5663 tokens/sec"]
    end
    
    subgraph "Performance Metrics"
        tok_acc["Tokenization: ~97.88%"]
        tag_acc["POS Tagging: 89.22% - 90.10%"]
        parse_acc["Parsing UAS: 69.20% - 70.45%<br/>Parsing LAS: 63.61% - 65.38%"]
        ner_acc["NER F1: 67.26% - 70.04%"]
    end
    
    sm --> tok_acc
    md --> tok_acc
    lg --> tok_acc
    
    sm --> tag_acc
    md --> tag_acc
    lg --> tag_acc
    
    sm --> parse_acc
    md --> parse_acc
    lg --> parse_acc
    
    sm --> ner_acc
    md --> ner_acc
    lg --> ner_acc
```

### Performance Comparison

| Metric | Small (sm) | Medium (md) | Large (lg) |
|--------|------------|-------------|------------|
| Tokenization | 97.88% | 97.88% | 97.88% |
| POS Tagging | 89.22% | 89.91% | 90.10% |
| UAS (Unlabeled) | 69.20% | 70.16% | 70.45% |
| LAS (Labeled) | 63.61% | 64.97% | 65.38% |
| NER F1 | 67.26% | 69.45% | 70.04% |
| Processing Speed | 6588 tok/sec | 6140 tok/sec | 5663 tok/sec |

Sources: [meta/zh_core_web_sm-3.0.0a0.json:149-163](), [meta/zh_core_web_md-3.0.0a0.json:149-163](), [meta/zh_core_web_lg-3.0.0a0.json:149-163]()

## Testing Infrastructure

The Chinese language models are validated through specialized test suites that ensure proper handling of Chinese text characteristics:

### Space and Character Handling Tests

The test suite includes specific validations for space character processing, which is critical for Chinese text that may contain mixed scripts and formatting:

```mermaid
flowchart LR
    subgraph "Chinese Test Suite"
        test_spaces["test_zh_tagger_spaces()"]
        test_return["test_zh_tagger_return_char()"]
        nlp_fixture["NLP fixture"]
    end
    
    subgraph "Validation Checks"
        space_pos["Space tokens → POS: SPACE"]
        space_tag["Space tokens → Tag: _SP"]
        non_space["Non-space tokens ≠ SPACE"]
        return_char["\\r\\n handling"]
    end
    
    nlp_fixture --> test_spaces
    nlp_fixture --> test_return
    
    test_spaces --> space_pos
    test_spaces --> space_tag
    test_spaces --> non_space
    
    test_return --> return_char
```

The test functions validate that:
- Space characters are correctly identified with `t.is_space`
- Space tokens receive POS tag `SPACE` and tag `_SP`
- Non-space tokens do not receive space-related tags
- Mixed Chinese and English text with various whitespace characters is handled correctly

Sources: [tests/lang/zh/test_tagger.py:1-23](), [tests/lang/zh/__init__.py:1]()

---

# Page: Development Guide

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