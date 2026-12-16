<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/projects · page 5 Notable Projects · fetched 2026-11-19 -->

# Notable Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/nel/project.yml](benchmarks/nel/project.yml)
- [benchmarks/nel/scripts/candidate_generation/base.py](benchmarks/nel/scripts/candidate_generation/base.py)
- [benchmarks/nel/scripts/candidate_generation/embeddings.py](benchmarks/nel/scripts/candidate_generation/embeddings.py)
- [benchmarks/nel/scripts/clean_data.py](benchmarks/nel/scripts/clean_data.py)
- [benchmarks/nel/scripts/compare_evaluations.py](benchmarks/nel/scripts/compare_evaluations.py)
- [benchmarks/nel/scripts/compile_corpora.py](benchmarks/nel/scripts/compile_corpora.py)
- [benchmarks/nel/scripts/datasets/dataset.py](benchmarks/nel/scripts/datasets/dataset.py)
- [benchmarks/nel/scripts/datasets/evaluation.py](benchmarks/nel/scripts/datasets/evaluation.py)
- [benchmarks/nel/scripts/datasets/mewsli_9.py](benchmarks/nel/scripts/datasets/mewsli_9.py)
- [benchmarks/nel/scripts/datasets/utils.py](benchmarks/nel/scripts/datasets/utils.py)
- [benchmarks/nel/scripts/evaluate.py](benchmarks/nel/scripts/evaluate.py)
- [benchmarks/nel/scripts/train.sh](benchmarks/nel/scripts/train.sh)
- [tutorials/nel_emerson/.gitignore](tutorials/nel_emerson/.gitignore)
- [tutorials/nel_emerson/project.yml](tutorials/nel_emerson/project.yml)
- [tutorials/nel_emerson/scripts/__init__.py](tutorials/nel_emerson/scripts/__init__.py)
- [tutorials/nel_emerson/scripts/create_corpus.py](tutorials/nel_emerson/scripts/create_corpus.py)
- [tutorials/nel_emerson/scripts/create_kb.py](tutorials/nel_emerson/scripts/create_kb.py)
- [tutorials/nel_emerson/scripts/custom_functions.py](tutorials/nel_emerson/scripts/custom_functions.py)
- [tutorials/nel_emerson/scripts/el_recipe.py](tutorials/nel_emerson/scripts/el_recipe.py)
- [tutorials/nel_emerson/scripts/evaluate.py](tutorials/nel_emerson/scripts/evaluate.py)
- [tutorials/rel_component/scripts/rel_model.py](tutorials/rel_component/scripts/rel_model.py)

</details>



This page provides detailed coverage of significant individual projects within the spaCy Projects repository that showcase important NLP techniques and serve as comprehensive examples. These projects demonstrate advanced implementations of entity linking, benchmarking systems, and specialized NLP workflows that go beyond basic tutorials.

For information about the broader project template categories, see [Project Categories](#3). For details about the core Weasel framework that orchestrates these projects, see [Weasel Framework](#2).

## Entity Linking Tutorial: Emerson Disambiguation

The `tutorials/nel_emerson/` project serves as a comprehensive example of Named Entity Linking (NEL) implementation, specifically focusing on disambiguating mentions of "Emerson" to unique Wikidata identifiers. This project demonstrates the complete workflow from knowledge base creation to model training and evaluation.

### Project Architecture and Components

```mermaid
graph TB
    subgraph "Input Assets"
        ET["emerson_input_text.txt<br/>Raw text data"]
        EA["emerson_annotated_text.jsonl<br/>Manual annotations"]
        EC["entities.csv<br/>Entity definitions"]
    end
    
    subgraph "Knowledge Base Creation"
        CKB["create_kb.py<br/>KB construction script"]
        KB["my_kb<br/>InMemoryLookupKB instance"]
        NLP["my_nlp<br/>spaCy pipeline"]
        VEC["en_core_web_md<br/>Pretrained vectors"]
    end
    
    subgraph "Corpus Generation"
        CC["create_corpus.py<br/>Training data preparation"]
        TRAIN["train.spacy<br/>Training corpus"]
        DEV["dev.spacy<br/>Development corpus"]
    end
    
    subgraph "Model Training"
        CFG["nel_entityruler.cfg<br/>Training configuration"]
        CF["custom_functions.py<br/>Custom readers/components"]
        MODEL["model-best<br/>Trained EL component"]
    end
    
    subgraph "Evaluation"
        EVAL["evaluate.py<br/>Performance assessment"]
        RESULTS["Evaluation metrics<br/>and predictions"]
    end
    
    ET --> CKB
    EA --> CC
    EC --> CKB
    VEC --> CKB
    CKB --> KB
    CKB --> NLP
    KB --> CC
    NLP --> CC
    CC --> TRAIN
    CC --> DEV
    CFG --> MODEL
    CF --> MODEL
    TRAIN --> MODEL
    DEV --> MODEL
    MODEL --> EVAL
    DEV --> EVAL
    EVAL --> RESULTS
```

Sources: [tutorials/nel_emerson/project.yml:1-106](), [tutorials/nel_emerson/scripts/create_kb.py:1-66](), [tutorials/nel_emerson/scripts/create_corpus.py:1-55]()

### Knowledge Base Construction Process

The knowledge base creation follows a structured approach using the `InMemoryLookupKB` class:

```mermaid
graph LR
    subgraph "Entity Data Processing"
        CSV["entities.csv<br/>QID,Name,Description"]
        LOAD["_load_entities()<br/>Parse CSV data"]
        DICTS["name_dict, desc_dict<br/>Entity mappings"]
    end
    
    subgraph "Vector Encoding"
        NLP_MODEL["en_core_web_md<br/>spaCy model"]
        DESC_PROC["Description processing<br/>doc.vector extraction"]
        VECTORS["Entity vectors<br/>300-dimensional"]
    end
    
    subgraph "KB Population"
        ADD_ENT["kb.add_entity()<br/>Entity registration"]
        ADD_ALIAS["kb.add_alias()<br/>Alias mapping"]
        PROB_CALC["Prior probabilities<br/>P(entity|alias)"]
    end
    
    CSV --> LOAD
    LOAD --> DICTS
    DICTS --> DESC_PROC
    NLP_MODEL --> DESC_PROC
    DESC_PROC --> VECTORS
    VECTORS --> ADD_ENT
    DICTS --> ADD_ALIAS
    ADD_ALIAS --> PROB_CALC
```

The knowledge base construction implements specific probability assignments:
- Unique entity names receive 100% prior probability: `kb.add_alias(alias=name, entities=[qid], probabilities=[1])`
- The ambiguous term "Emerson" receives distributed probabilities: `probs = [0.3 for qid in qids]`

Sources: [tutorials/nel_emerson/scripts/create_kb.py:21-43](), [tutorials/nel_emerson/scripts/create_kb.py:49-62]()

### Training Data Pipeline

The corpus creation process transforms manual annotations into spaCy training format:

```mermaid
graph TB
    subgraph "Annotation Processing"
        JSONL["emerson_annotated_text.jsonl<br/>Prodigy annotations"]
        PARSE["JSON line parsing<br/>extract text and spans"]
        FILTER["Answer filtering<br/>accept == 'accept'"]
    end
    
    subgraph "spaCy Doc Creation"
        MAKE_DOC["nlp.make_doc()<br/>Tokenization"]
        CHAR_SPAN["doc.char_span()<br/>Entity alignment"]
        ENT_ASSIGN["doc.ents assignment<br/>Entity linking"]
    end
    
    subgraph "Corpus Split"
        COUNTER["Counter(gold_ids)<br/>Entity distribution"]
        SPLIT["8 train + 2 dev<br/>per entity type"]
        DOCBIN["DocBin serialization<br/>Binary format"]
    end
    
    JSONL --> PARSE
    PARSE --> FILTER
    FILTER --> MAKE_DOC
    MAKE_DOC --> CHAR_SPAN
    CHAR_SPAN --> ENT_ASSIGN
    ENT_ASSIGN --> COUNTER
    COUNTER --> SPLIT
    SPLIT --> DOCBIN
```

The training data maintains balanced representation across entity types, with each of the three Emerson entities (Q312545, Q48226, Q215952) receiving equal training and development examples.

Sources: [tutorials/nel_emerson/scripts/create_corpus.py:9-51]()

## NEL Benchmark System

The `benchmarks/nel/` project implements a comprehensive benchmarking framework for Named Entity Linking approaches, supporting multiple datasets and evaluation methodologies. This system provides a production-ready infrastructure for comparing NEL techniques across different candidate generation and entity disambiguation strategies.

### System Architecture Overview

```mermaid
graph TB
    subgraph "Data Management"
        MEWSLI["mewsli_9/<br/>Benchmark dataset"]
        WIKID["wikid/<br/>Wikipedia processing"]
        ASSETS["assets/<br/>Processed data"]
    end
    
    subgraph "Core Processing Pipeline"
        DATASET["Dataset<br/>Abstract base class"]
        MEWSLI_DS["Mewsli9Dataset<br/>Concrete implementation"]
        PARSE["parse_corpus()<br/>Entity extraction"]
        COMPILE["compile_corpora()<br/>Train/dev/test split"]
    end
    
    subgraph "Knowledge Infrastructure"
        WIKI_DB["wiki.sqlite3<br/>Wikipedia database"]
        KB_CREATE["wikid create_kb<br/>Knowledge base generation"]
        NLP_BASE["nlp/<br/>Base spaCy model"]
    end
    
    subgraph "Training & Evaluation"
        TRAIN_SH["train.sh<br/>Training orchestration"]
        MODEL_BEST["model-best/<br/>Trained NEL model"]
        EVALUATE["evaluate.py<br/>Performance measurement"]
        COMPARE["compare_evaluations.py<br/>Multi-run comparison"]
    end
    
    MEWSLI --> MEWSLI_DS
    WIKID --> WIKI_DB
    WIKI_DB --> KB_CREATE
    KB_CREATE --> NLP_BASE
    MEWSLI_DS --> PARSE
    PARSE --> COMPILE
    COMPILE --> TRAIN_SH
    TRAIN_SH --> MODEL_BEST
    MODEL_BEST --> EVALUATE
    EVALUATE --> COMPARE
```

Sources: [benchmarks/nel/project.yml:1-163](), [benchmarks/nel/scripts/datasets/dataset.py:34-407]()

### Dataset Processing Framework

The benchmark system uses an abstract `Dataset` class with concrete implementations for different benchmark datasets:

```mermaid
graph LR
    subgraph "Abstract Interface"
        DATASET_BASE["Dataset<br/>ABC base class"]
        METHODS["parse_corpus()<br/>compile_corpora()<br/>evaluate()<br/>compare_evaluations()"]
    end
    
    subgraph "Mewsli-9 Implementation"
        MEWSLI_IMPL["Mewsli9Dataset<br/>Concrete implementation"]
        PARSE_IMPL["_parse_corpus()<br/>TSV processing"]
        ANNOTATE_IMPL["_create_annotated_docs()<br/>spaCy Doc creation"]
    end
    
    subgraph "Entity Resolution"
        FETCH_INFO["fetch_entity_information()<br/>Wikidata lookup"]
        CREATE_SPANS["create_spans_from_doc_annotation()<br/>Span alignment"]
        HARMONIZE["harmonize_with_doc_ents<br/>NER pipeline filtering"]
    end
    
    DATASET_BASE --> METHODS
    DATASET_BASE --> MEWSLI_IMPL
    MEWSLI_IMPL --> PARSE_IMPL
    MEWSLI_IMPL --> ANNOTATE_IMPL
    PARSE_IMPL --> FETCH_INFO
    ANNOTATE_IMPL --> CREATE_SPANS
    CREATE_SPANS --> HARMONIZE
```

The dataset processing handles complex entity alignment and overlap resolution through the `create_spans_from_doc_annotation()` function, which manages conflicting annotations and maintains consistency with NER pipeline outputs.

Sources: [benchmarks/nel/scripts/datasets/dataset.py:89-176](), [benchmarks/nel/scripts/datasets/mewsli_9.py:14-99](), [benchmarks/nel/scripts/datasets/utils.py:66-153]()

### Evaluation Methodology

The benchmark implements comprehensive evaluation metrics across multiple baseline approaches:

```mermaid
graph TB
    subgraph "Evaluation Metrics Infrastructure"
        METRICS["Metrics<br/>true_pos, false_pos, false_neg"]
        CALC["calculate_precision()<br/>calculate_recall()<br/>calculate_fscore()"]
        UPDATE["update_results()<br/>Metric aggregation"]
    end
    
    subgraph "Evaluation Strategies"
        BASELINE["DisambiguationBaselineResults<br/>Random, Prior, Oracle"]
        TRAINED["EvaluationResults<br/>Trained model performance"]
        CANDIDATE["Candidate generation<br/>evaluation"]
        SPACYFISHING["spacyfishing<br/>External system comparison"]
    end
    
    subgraph "Result Reporting"
        PRETTY["prettytable<br/>Console output"]
        CSV_OUT["CSV export<br/>Persistent storage"]
        COMPARE_TABLE["Comparison tables<br/>Multi-run analysis"]
    end
    
    METRICS --> CALC
    METRICS --> UPDATE
    UPDATE --> BASELINE
    UPDATE --> TRAINED
    UPDATE --> CANDIDATE
    UPDATE --> SPACYFISHING
    BASELINE --> PRETTY
    TRAINED --> PRETTY
    CANDIDATE --> PRETTY
    SPACYFISHING --> PRETTY
    PRETTY --> CSV_OUT
    CSV_OUT --> COMPARE_TABLE
```

The evaluation system supports multiple comparison strategies:
- **Random baseline**: Random candidate selection from available options
- **Prior baseline**: Selection based on entity frequency (`prior_prob`)
- **Oracle baseline**: Perfect selection (upper bound performance)
- **Trained model**: Actual NEL model performance
- **Candidate generation**: Evaluation of candidate recall before disambiguation

Sources: [benchmarks/nel/scripts/datasets/evaluation.py:20-293](), [benchmarks/nel/scripts/datasets/dataset.py:208-375]()

### Candidate Generation Framework

The benchmark includes extensible candidate generation approaches through the `NearestNeighborCandidateSelector` architecture:

```mermaid
graph LR
    subgraph "Abstract Candidate Selection"
        SELECTOR_BASE["NearestNeighborCandidateSelector<br/>ABC interface"]
        CALL_METHOD["__call__()<br/>Main entry point"]
        INIT_STRUCT["_init_lookup_structure()<br/>Setup method"]
        FETCH_CANDS["_fetch_candidates()<br/>Retrieval method"]
    end
    
    subgraph "Embedding-based Implementation"
        EMB_SELECTOR["EmbeddingCandidateSelector<br/>Cosine similarity search"]
        SKLEARN_NN["NearestNeighbors<br/>scikit-learn backend"]
        FUZZY_MATCH["normalized_similarity<br/>String matching filter"]
    end
    
    subgraph "Knowledge Integration"
        KB_VECTORS["kb.get_vector()<br/>Entity embeddings"]
        SPAN_VECTOR["span.vector<br/>Mention representation"]
        LEXICAL_FILTER["lexical_similarity_cutoff<br/>String similarity threshold"]
    end
    
    SELECTOR_BASE --> CALL_METHOD
    SELECTOR_BASE --> INIT_STRUCT
    SELECTOR_BASE --> FETCH_CANDS
    SELECTOR_BASE --> EMB_SELECTOR
    EMB_SELECTOR --> SKLEARN_NN
    EMB_SELECTOR --> FUZZY_MATCH
    INIT_STRUCT --> KB_VECTORS
    FETCH_CANDS --> SPAN_VECTOR
    FUZZY_MATCH --> LEXICAL_FILTER
```

The embedding-based candidate generation combines semantic similarity (cosine distance in embedding space) with lexical similarity (string matching) to identify potential entity candidates for disambiguation.

Sources: [benchmarks/nel/scripts/candidate_generation/base.py:15-72](), [benchmarks/nel/scripts/candidate_generation/embeddings.py:13-53]()

## Advanced Configuration and Workflow Management

Both notable projects demonstrate sophisticated configuration management and workflow orchestration patterns that serve as templates for complex NLP projects.

### Project Configuration Patterns

The projects use consistent variable management and dependency tracking:

```mermaid
graph TB
    subgraph "Configuration Variables"
        VARS["vars:<br/>name, config, vectors_model<br/>annotations, entities, kb"]
        DIRS["directories:<br/>assets, training, configs<br/>scripts, corpus, notebooks"]
        ASSETS["assets:<br/>dest, description, checksum"]
    end
    
    subgraph "Command Dependencies"
        DEPS["deps:<br/>Input file tracking"]
        OUTPUTS["outputs_no_cache:<br/>Generated artifacts"]
        WORKFLOWS["workflows:<br/>Command sequences"]
    end
    
    subgraph "Execution Control"
        CACHING["Dependency-based caching<br/>Smart re-execution"]
        PARALLEL["Parallel execution<br/>where possible"]
        ERROR_HANDLING["Error propagation<br/>and cleanup"]
    end
    
    VARS --> DEPS
    DIRS --> OUTPUTS
    ASSETS --> DEPS
    DEPS --> WORKFLOWS
    OUTPUTS --> WORKFLOWS
    WORKFLOWS --> CACHING
    CACHING --> PARALLEL
    PARALLEL --> ERROR_HANDLING
```

Both projects implement comprehensive cleanup commands and intermediate file management, ensuring reproducible builds and efficient resource utilization.

Sources: [tutorials/nel_emerson/project.yml:3-105](), [benchmarks/nel/project.yml:3-163]()

---

