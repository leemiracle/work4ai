<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-models · page 4 Model Metadata System · fetched 2026-11-19 -->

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

