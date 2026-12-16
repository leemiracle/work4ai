<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-llm · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [migration_guide.md](migration_guide.md)
- [spacy_llm/tasks/sentiment/parser.py](spacy_llm/tasks/sentiment/parser.py)
- [usage_examples/README.md](usage_examples/README.md)
- [usage_examples/tests/test_readme_examples.py](usage_examples/tests/test_readme_examples.py)
- [usage_examples/tests/test_usage_examples.py](usage_examples/tests/test_usage_examples.py)
- [usage_examples/textcat_dolly/fewshot.cfg](usage_examples/textcat_dolly/fewshot.cfg)
- [usage_examples/textcat_dolly/zeroshot.cfg](usage_examples/textcat_dolly/zeroshot.cfg)

</details>



This document provides an introduction to using spacy-llm, covering installation, basic concepts, and common usage patterns. It focuses on getting you productive quickly with simple examples and fundamental workflows.

For advanced configuration options, see [Configuration System](#6). For detailed information about specific tasks, see [Tasks](#4). For model provider integrations, see [Models](#5).

## Overview

spacy-llm enables you to integrate Large Language Models (LLMs) directly into spaCy's NLP pipelines. The library provides a unified interface for various LLM providers (OpenAI, Anthropic, HuggingFace, etc.) and pre-built tasks for common NLP operations like named entity recognition, text classification, and sentiment analysis.

The core workflow involves:
1. Defining a **task** that specifies what you want the LLM to do
2. Configuring a **model** that defines which LLM to use
3. Adding the `llm` component to your spaCy pipeline
4. Processing text through the pipeline to get structured NLP results

Sources: [usage_examples/README.md:1-50](), [usage_examples/tests/test_readme_examples.py:14-40]()

## Core Architecture

```mermaid
graph TB
    subgraph "spaCy Integration"
        A[nlp] --> B["llm pipeline component"]
        B --> C["processed Doc objects"]
    end
    
    subgraph "spacy-llm Components"
        D["LLMWrapper"] --> E["Task"]
        D --> F["Model"]
        D --> G["Cache"]
        
        E --> H["generate_prompts()"]
        E --> I["parse_responses()"]
        
        F --> J["External LLM API"]
        F --> K["Local HuggingFace Model"]
        F --> L["LangChain Integration"]
    end
    
    subgraph "Configuration System"
        M["@llm_tasks registry"]
        N["@llm_models registry"]
        O["spaCy config (.cfg files)"]
    end
    
    B --> D
    M --> E
    N --> F
    O --> D
```

The `LLMWrapper` component orchestrates the interaction between tasks and models, while the registry system enables modular configuration of different combinations.

Sources: [usage_examples/README.md:14-30](), [spacy_llm/tasks/sentiment/parser.py:8-18]()

## Basic Usage Patterns

### Text Classification Example

The simplest way to get started is with text classification. Here's a complete configuration:

```ini
[nlp]
lang = "en"
pipeline = ["llm"]

[components]

[components.llm]
factory = "llm"

[components.llm.task]
@llm_tasks = "spacy.TextCat.v2"
labels = ["COMPLIMENT", "INSULT"]

[components.llm.model]
@llm_models = "spacy.GPT-3-5.v2"
```

This configuration creates a pipeline that classifies text into `COMPLIMENT` or `INSULT` categories using OpenAI's GPT-3.5 model.

Sources: [usage_examples/tests/test_readme_examples.py:16-32]()

### Python API Usage

You can also configure spacy-llm programmatically:

```python
import spacy

nlp = spacy.blank("en")
nlp.add_pipe(
    "llm",
    config={
        "task": {
            "@llm_tasks": "spacy.TextCat.v2",
            "labels": ["COMPLIMENT", "INSULT"]
        },
        "model": {
            "@llm_models": "spacy.GPT-3-5.v2"
        }
    }
)
nlp.initialize()
doc = nlp("You look gorgeous!")
print(doc.cats)  # {'COMPLIMENT': 0.9, 'INSULT': 0.1}
```

Sources: [usage_examples/tests/test_readme_examples.py:123-156]()

### Local Model Usage

For local models using HuggingFace:

```ini
[components.llm.model]
@llm_models = "spacy.Dolly.v1"
name = "dolly-v2-3b"
```

This uses the Dolly model running locally instead of making API calls.

Sources: [usage_examples/textcat_dolly/zeroshot.cfg:11-13](), [usage_examples/tests/test_readme_examples.py:44-64]()

## Configuration Workflow

```mermaid
sequenceDiagram
    participant User
    participant Config["spaCy Config System"]
    participant Registry["spacy-llm Registry"]
    participant Factory["Component Factory"]
    participant Pipeline["spaCy Pipeline"]
    
    User->>Config: "Load .cfg file"
    Config->>Registry: "Resolve @llm_tasks"
    Config->>Registry: "Resolve @llm_models"
    Registry->>Factory: "Create task instance"
    Registry->>Factory: "Create model instance"
    Factory->>Pipeline: "Create LLMWrapper component"
    Pipeline->>User: "Ready for processing"
```

The configuration system uses spaCy's registry to dynamically resolve task and model factories, enabling flexible composition of different components.

Sources: [usage_examples/README.md:32-34](), [usage_examples/tests/test_readme_examples.py:164-204]()

## Common Task Types

| Task Type | Registry Name | Output Location | Description |
|-----------|---------------|-----------------|-------------|
| Text Classification | `spacy.TextCat.v2` | `doc.cats` | Classify entire documents |
| Named Entity Recognition | `spacy.NER.v3` | `doc.ents` | Extract named entities |
| Sentiment Analysis | `spacy.Sentiment.v1` | `doc._.sentiment` | Determine sentiment scores |
| Relation Extraction | `spacy.REL.v1` | `doc._.rel` | Find relationships between entities |
| Span Categorization | `spacy.SpanCat.v1` | `doc.spans` | Categorize text spans |

Each task follows the same pattern of taking `Doc` objects as input and enriching them with structured NLP annotations.

Sources: [usage_examples/tests/test_usage_examples.py:18-36](), [usage_examples/tests/test_usage_examples.py:144-157]()

## Model Provider Options

### REST API Models
- **OpenAI**: `spacy.GPT-3-5.v2`, `spacy.GPT-4.v2`
- **Anthropic**: `spacy.Claude-1.v1`, `spacy.Claude-2.v1`
- **Cohere**: `spacy.Command.v1`
- **PaLM**: `spacy.PaLM.v1`

### Local Models
- **HuggingFace**: `spacy.Dolly.v1`, `spacy.Falcon.v1`, `spacy.Llama2.v1`
- **LangChain**: `langchain.OpenAI.v1`, `langchain.Anthropic.v1`

### Development/Testing
- **NoOp**: `spacy.NoOp.v1` for testing without actual LLM calls

Sources: [usage_examples/tests/test_readme_examples.py:164-177](), [usage_examples/textcat_dolly/fewshot.cfg:14-16]()

## Few-Shot Learning

Most tasks support few-shot learning through example configurations:

```ini
[components.llm.task]
@llm_tasks = "spacy.NER.v3"
labels = ["DISH", "INGREDIENT", "EQUIPMENT"]
description = "Entities are food dishes, ingredients, and cooking equipment"

[components.llm.task.examples]
@misc = "spacy.FewShotReader.v1"
path = "./examples.json"

[components.llm.task.label_definitions]
DISH = "Known food dishes, e.g. Lobster Ravioli, garlic bread"
INGREDIENT = "Individual parts of a food dish, including herbs and spices"
EQUIPMENT = "Any kind of cooking equipment, e.g. oven, cooking pot, grill"
```

The examples file contains training examples in JSON format that help the LLM understand the desired output format.

Sources: [usage_examples/tests/test_readme_examples.py:76-120](), [migration_guide.md:40-46]()

## Pipeline Processing Flow

```mermaid
graph LR
    A["Input Text"] --> B["spaCy nlp()"]
    B --> C["LLMWrapper.process()"]
    C --> D["Task.generate_prompts()"]
    D --> E["Model.execute()"]
    E --> F["LLM API/Local Model"]
    F --> G["Task.parse_responses()"]
    G --> H["Updated Doc Objects"]
    H --> I["Output with NLP Annotations"]
    
    J["Cache System"] -.-> C
    C -.-> J
```

The processing flow shows how text moves through the pipeline, with caching optimization to avoid redundant LLM calls for identical inputs.

Sources: [usage_examples/README.md:127-133](), [spacy_llm/tasks/sentiment/parser.py:8-29]()

## Next Steps

Once you have basic usage working:

1. **Explore specific tasks**: See [Tasks](#4) for detailed documentation of available NLP tasks and their configuration options.

2. **Configure advanced features**: See [Advanced Features](#7) for caching, document sharding, and performance optimization.

3. **Integrate different models**: See [Models](#5) for comprehensive model provider documentation.

4. **Customize configuration**: See [Configuration System](#6) for advanced configuration patterns and custom component development.

5. **Build custom tasks**: Follow the patterns in [usage_examples/README.md:36-98]() to implement custom NLP tasks for your specific use cases.

Sources: [usage_examples/README.md:1-175](), [usage_examples/tests/test_usage_examples.py:1-158]()

---

