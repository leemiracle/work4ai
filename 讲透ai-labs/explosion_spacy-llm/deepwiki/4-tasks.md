<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-llm · page 4 Tasks · fetched 2026-11-19 -->

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/tasks/util/__init__.py](spacy_llm/tasks/util/__init__.py)
- [spacy_llm/tests/tasks/test_ner.py](spacy_llm/tests/tasks/test_ner.py)
- [spacy_llm/tests/tasks/test_textcat.py](spacy_llm/tests/tasks/test_textcat.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the available NLP tasks in spacy-llm and their capabilities. Tasks define the specific NLP operations that can be performed on documents using language models, from named entity recognition to text classification to relation extraction.

For information about configuring these tasks, see [Configuration System](#6). For details about the underlying task architecture and base classes, see [Task System](#3.2). For specific implementation details of individual tasks, see the sub-pages for [Named Entity Recognition and Text Classification](#4.1), [Sentiment Analysis](#4.2), [Relation Extraction](#4.3), and [Span Categorization and Other Tasks](#4.4).

## Task Registry and Architecture

Tasks in spacy-llm are registered components that can be dynamically loaded and configured. The task system provides a standardized interface for different NLP operations while allowing for specialized implementations.

**Task Registry Structure**
```mermaid
graph TD
    subgraph "Registry System"
        A[llm_tasks_registry] --> B["spacy.NER.v3"]
        A --> C["spacy.TextCat.v1"]
        A --> D["spacy.TextCat.v2"] 
        A --> E["spacy.TextCat.v3"]
        A --> F["spacy.Sentiment.v1"]
        A --> G["spacy.REL.v1"]
        A --> H["spacy.SpanCat.v1"]
        A --> I["spacy.Summarization.v1"]
        A --> J["spacy.Translation.v1"]
        A --> K["spacy.Lemma.v1"]
        A --> L["spacy.EntityLinker.v1"]
        A --> M["spacy.Raw.v1"]
    end
    
    subgraph "Task Factories"
        N[make_ner_task_v3]
        O[make_textcat_task_v3]
        P[make_sentiment_task_v1]
        Q[make_rel_task_v1]
        R[make_spancat_task_v1]
        S[make_summarization_task_v1]
        T[make_translation_task_v1]
        U[make_lemma_task_v1]
        V[make_entitylinker_task_v1]
        W[make_raw_task_v1]
    end
    
    B --> N
    C --> O
    D --> O
    E --> O
    F --> P
    G --> Q
    H --> R
    I --> S
    J --> T
    K --> U
    L --> V
    M --> W
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:56-57](), [spacy_llm/tests/tasks/test_textcat.py:39](), [spacy_llm/tests/tasks/test_textcat.py:97](), [spacy_llm/tests/tasks/test_textcat.py:127]()

## Task Integration with spaCy Pipeline

Tasks integrate seamlessly with spaCy's pipeline architecture through the `LLMWrapper` component. Each task processes documents and updates specific attributes based on the NLP operation performed.

**Task Pipeline Integration**
```mermaid
graph LR
    subgraph "spaCy Pipeline"
        A[Doc] --> B[LLMWrapper]
        B --> C[Updated_Doc]
    end
    
    subgraph "Task Outputs"
        D[NERTask] --> E["doc.ents"]
        F[TextCatTask] --> G["doc.cats"]
        H[SentimentTask] --> I["doc._.sentiment"]
        J[RELTask] --> K["doc._.rel"]
        L[SpanCatTask] --> M["doc.spans"]
        N[SummarizationTask] --> O["doc._.summary"]
        P[TranslationTask] --> Q["doc._.translation"]
        R[LemmaTask] --> S["token.lemma_"]
    end
    
    B --> D
    B --> F
    B --> H
    B --> J
    B --> L
    B --> N
    B --> P
    B --> R
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:207-208](), [spacy_llm/tests/tasks/test_textcat.py:206-207]()

## Core Task Categories

### Sequence Labeling Tasks

Tasks that identify and label spans of text within documents.

| Task | Registry Name | Output Attribute | Purpose |
|------|---------------|------------------|---------|
| **NER** | `spacy.NER.v3` | `doc.ents` | Named Entity Recognition |
| **SpanCat** | `spacy.SpanCat.v1` | `doc.spans` | Span Categorization |

### Classification Tasks

Tasks that assign categories or labels to entire documents or text segments.

| Task | Registry Name | Output Attribute | Purpose |
|------|---------------|------------------|---------|
| **TextCat** | `spacy.TextCat.v1-v3` | `doc.cats` | Text Classification |
| **Sentiment** | `spacy.Sentiment.v1` | `doc._.sentiment` | Sentiment Analysis |

### Relation and Structure Tasks

Tasks that identify relationships between entities or extract structured information.

| Task | Registry Name | Output Attribute | Purpose |
|------|---------------|------------------|---------|
| **REL** | `spacy.REL.v1` | `doc._.rel` | Relation Extraction |
| **EntityLinker** | `spacy.EntityLinker.v1` | `doc.ents` | Entity Linking |

### Generation Tasks

Tasks that generate new text content based on input documents.

| Task | Registry Name | Output Attribute | Purpose |
|------|---------------|------------------|---------|
| **Summarization** | `spacy.Summarization.v1` | `doc._.summary` | Text Summarization |
| **Translation** | `spacy.Translation.v1` | `doc._.translation` | Language Translation |

### Token-Level Tasks

Tasks that process individual tokens within documents.

| Task | Registry Name | Output Attribute | Purpose |
|------|---------------|------------------|---------|
| **Lemma** | `spacy.Lemma.v1` | `token.lemma_` | Lemmatization |

### Utility Tasks

Tasks for custom or specialized use cases.

| Task | Registry Name | Output Attribute | Purpose |
|------|---------------|------------------|---------|
| **Raw** | `spacy.Raw.v1` | Custom | Raw LLM Output |

## Common Task Features

### Label Management

Most tasks support label configuration for defining the categories or types they can recognize.

```python
# Configuration example
[components.llm.task]
@llm_tasks = "spacy.NER.v3"
labels = ["PER", "ORG", "LOC"]
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:57](), [spacy_llm/tests/tasks/test_textcat.py:40]()

### Few-Shot Examples

Tasks support few-shot learning by providing examples in various formats.

```python
# Configuration example
[components.llm.task.examples]
@misc = "spacy.FewShotReader.v1"
path = "examples/ner.json"
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:62-64](), [spacy_llm/tests/tasks/test_textcat.py:69-71]()

### Label Definitions

Tasks can include explicit definitions for labels to improve LLM understanding.

```python
# Configuration example
[components.llm.task.label_definitions]
PER = "Any named individual in the text"
ORG = "Any named organization in the text"
LOC = "The name of any politically or geographically defined location"
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:95-98](), [spacy_llm/tests/tasks/test_textcat.py:131-132]()

### Custom Templates

Tasks support custom Jinja2 templates for prompt generation.

```python
# Configuration example
[components.llm.task.template]
@misc = "spacy.FileReader.v1"
path = "templates/ner.jinja2"
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:161-163](), [spacy_llm/tests/tasks/test_textcat.py:101-103]()

### Normalizers

Tasks support text normalization for consistent processing.

```python
# Configuration example
[components.llm.task.normalizer]
@misc = "spacy.LowercaseNormalizer.v1"
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:59-60](), [spacy_llm/tests/tasks/test_textcat.py:43-44]()

## Task Initialization and Runtime

### Dynamic Label Discovery

Tasks can automatically discover labels from training examples during initialization.

**Sources:** [spacy_llm/tests/tasks/test_ner.py:722-765](), [spacy_llm/tests/tasks/test_textcat.py:736-787]()

### Sharding Support

Tasks implement the `ShardingLLMTask` protocol to handle documents that exceed LLM context limits.

**Sources:** [spacy_llm/tests/tasks/test_ner.py:208](), [spacy_llm/tests/tasks/test_textcat.py:207]()

### Label Consistency Validation

Tasks validate consistency between configured labels and examples, issuing warnings when mismatches are detected.

**Sources:** [spacy_llm/tests/tasks/test_ner.py:824-906]()

## Task-Specific Configuration Options

### NER Task Options

- `alignment_mode`: Controls how predicted entities are aligned with token boundaries (`"strict"`, `"contract"`, `"expand"`)
- `case_sensitive_matching`: Whether entity matching is case-sensitive

**Sources:** [spacy_llm/tests/tasks/test_ner.py:403-457](), [spacy_llm/tests/tasks/test_ner.py:465-508]()

### TextCat Task Options

- `exclusive_classes`: Whether classification is exclusive (single label) or non-exclusive (multiple labels)
- Automatic binary classification detection

**Sources:** [spacy_llm/tests/tasks/test_textcat.py:292-296](), [spacy_llm/tests/tasks/test_textcat.py:326-357]()

## Serialization and Persistence

Tasks support serialization for model persistence and deployment.

**Task State Persistence**
```mermaid
graph TD
    subgraph "Task Serialization"
        A[Task_Instance] --> B[to_bytes]
        A --> C[to_disk]
        D[from_bytes] --> A
        E[from_disk] --> A
    end
    
    subgraph "Serialized Components"
        F[_label_dict]
        G[_prompt_examples]
        H[configuration]
    end
    
    B --> F
    B --> G
    B --> H
    C --> F
    C --> G  
    C --> H
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:767-790](), [spacy_llm/tests/tasks/test_ner.py:792-821](), [spacy_llm/tests/tasks/test_textcat.py:789-823]()

---

