<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-models · page 2 Model Management System · fetched 2026-11-19 -->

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

