<!-- source: DeepWiki mcp.deepwiki.com · repo hankcs/HanLP · page 6 APIs and Interfaces · fetched 2026-11-19 -->

# APIs and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/annotations/pos/863.md](docs/annotations/pos/863.md)
- [docs/annotations/pos/pku.md](docs/annotations/pos/pku.md)
- [docs/annotations/srl/cpb.md](docs/annotations/srl/cpb.md)
- [docs/api/common/index.md](docs/api/common/index.md)
- [docs/api/hanlp/index.md](docs/api/hanlp/index.md)
- [docs/api/restful_java.md](docs/api/restful_java.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/data_format.md](docs/data_format.md)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/tutorial.md](docs/tutorial.md)
- [hanlp/__init__.py](hanlp/__init__.py)
- [hanlp/utils/lang/ja/__init__.py](hanlp/utils/lang/ja/__init__.py)
- [hanlp/utils/lang/ja/bert_tok.py](hanlp/utils/lang/ja/bert_tok.py)
- [plugins/hanlp_demo/hanlp_demo/ja/__init__.py](plugins/hanlp_demo/hanlp_demo/ja/__init__.py)
- [plugins/hanlp_demo/hanlp_demo/ja/demo_mtl.py](plugins/hanlp_demo/hanlp_demo/ja/demo_mtl.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_del_tasks.py](plugins/hanlp_demo/hanlp_demo/zh/demo_del_tasks.py)
- [plugins/hanlp_restful/hanlp_restful/__init__.py](plugins/hanlp_restful/hanlp_restful/__init__.py)
- [plugins/hanlp_restful/setup.py](plugins/hanlp_restful/setup.py)
- [plugins/hanlp_restful/tests/test_client.py](plugins/hanlp_restful/tests/test_client.py)
- [plugins/hanlp_restful_java/pom.xml](plugins/hanlp_restful_java/pom.xml)
- [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java](plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java)
- [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/Span.java](plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/Span.java)
- [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/mrp/Anchor.java](plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/mrp/Anchor.java)
- [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/mrp/Edge.java](plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/mrp/Edge.java)
- [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/mrp/MeaningRepresentation.java](plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/mrp/MeaningRepresentation.java)
- [plugins/hanlp_restful_java/src/test/java/com/hankcs/hanlp/restful/HanLPClientTest.java](plugins/hanlp_restful_java/src/test/java/com/hankcs/hanlp/restful/HanLPClientTest.java)

</details>



This page provides a comprehensive overview of the different APIs and interfaces available for interacting with HanLP. HanLP offers a dual API strategy to accommodate different usage scenarios - a lightweight RESTful API for easy integration and a more powerful native Python API for advanced usage. For detailed information about the core architecture, see [Core Architecture](#2).

## API Overview

HanLP provides two primary interface styles to interact with its NLP capabilities:

1. **RESTful API**: A lightweight, language-agnostic API that communicates with HanLP's servers
2. **Native Python API**: A more powerful interface that runs models locally on your machine

```mermaid
flowchart TB
    subgraph "Users"
        PythonApp["Python Application"]
        JavaApp["Java Application"]
        GoApp["Golang Application"]
        OtherApps["Other Applications"]
    end

    subgraph "HanLP Interface Layer"
        RESTful["RESTful API"]
        Native["Native Python API"]
    end

    subgraph "Core Processing"
        NLPModels["NLP Models"]
    end

    PythonApp --> RESTful
    PythonApp --> Native
    JavaApp --> RESTful
    GoApp --> RESTful
    OtherApps --> RESTful

    RESTful --> NLPModels
    Native --> NLPModels

    classDef interface fill:#f9f9f9,stroke:#333
    class RESTful,Native interface
```

Sources: [README.md:67-71](), [install.md:13-41]()

## RESTful API

The RESTful API is designed for scenarios requiring minimal dependencies, cross-language support, and quick integration. It's particularly well-suited for:

- Mobile applications
- Lightweight implementations
- Cross-platform applications
- Environments where setting up GPU/deep learning dependencies is challenging

### Client Libraries

HanLP provides official client libraries for multiple languages:

| Language | Package Name | Installation Command |
|----------|--------------|----------------------|
| Python   | hanlp_restful | `pip install hanlp_restful` |
| Java     | hanlp-restful | Maven: `com.hankcs.hanlp.restful:hanlp-restful:0.0.15` |
| Golang   | gohanlp | `go get -u github.com/hankcs/gohanlp@main` |

```mermaid
classDiagram
    class HanLPClient {
        +String url
        +String auth
        +String language
        +parse(text, tokens, tasks, skip_tasks, language)
        +tokenize(text, coarse, language)
        +semantic_textual_similarity(text, language)
        +text_style_transfer(text, target_style, language)
        +coreference_resolution(text, tokens, speakers, language)
        +abstract_meaning_representation(text, tokens, language)
        +keyphrase_extraction(text, topk, language)
        +extractive_summarization(text, topk, language)
        +abstractive_summarization(text, language)
        +grammatical_error_correction(text, language)
    }

    class Document {
        +Dictionary data
        +pretty_print()
        +to_dict()
        +to_json()
    }

    HanLPClient --> Document : returns
```

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:37-586](), [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java:32-586]()

### Client Initialization

All client libraries follow a similar initialization pattern:

```python
# Python
from hanlp_restful import HanLPClient
HanLP = HanLPClient('https://www.hanlp.com/api', auth=None, language='zh')
```

```java
// Java
HanLPClient HanLP = new HanLPClient("https://www.hanlp.com/api", null, "zh");
```

```go
// Golang
HanLP := hanlp.HanLPClient(hanlp.WithAuth(""),hanlp.WithLanguage("zh"))
```

The parameters include:
- `url`: API endpoint (default: https://www.hanlp.com/api)
- `auth`: Authentication key (obtain from service provider)
- `language`: Default language (e.g., 'zh' for Chinese, 'mul' for multilingual)

Sources: [README.md:80-92](), [docs/api/restful_java.md:13-18]()

### Core Method: parse()

The main method across all client implementations is `parse()`, which provides comprehensive NLP analysis:

```mermaid
sequenceDiagram
    participant App as Application
    participant Client as HanLPClient
    participant Server as HanLP Server
    
    App->>Client: parse(text, tasks)
    Client->>Server: HTTP POST /parse
    Note right of Server: Process NLP tasks
    Server->>Client: JSON response
    Client->>App: Document object
```

The `parse()` method accepts the following parameters:

- `text`: A document (str) or list of sentences (List[str])
- `tokens`: Alternatively, pre-tokenized sentences (List[List[str]])
- `tasks`: Specific tasks to perform (e.g., 'tok', 'pos', 'ner')
- `skip_tasks`: Tasks to skip (e.g., 'tok/fine')
- `language`: Language override for this specific call

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:63-120](), [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java:80-155]()

### Specialized Methods

In addition to `parse()`, the client libraries provide task-specific methods for convenience:

| Method | Description |
|--------|-------------|
| `tokenize()` | Word segmentation |
| `semantic_textual_similarity()` | Measures similarity between texts |
| `text_style_transfer()` | Changes text style while preserving content |
| `coreference_resolution()` | Identifies references to the same entities |
| `abstract_meaning_representation()` | Creates semantic graph representations |
| `keyphrase_extraction()` | Identifies important keywords |
| `extractive_summarization()` | Creates summaries using existing sentences |
| `abstractive_summarization()` | Generates new summary sentences |
| `grammatical_error_correction()` | Corrects grammatical errors |
| `language_identification()` | Detects the language of text |
| `sentiment_analysis()` | Analyzes sentiment polarity |

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:170-585](), [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java:164-533]()

## Native Python API

The native Python API provides direct access to HanLP's underlying models, enabling advanced usage, customization, and local processing. It's more suitable for:

- Large-scale processing
- Environments with GPU access
- Research and experimentation
- Customized NLP pipelines

```mermaid
flowchart TB
    subgraph "Native API Components"
        Load["hanlp.load()"]
        Pipeline["hanlp.pipeline()"]
        MTL["MultiTaskLearning"]
        STL["Single-Task Components"]
    end

    subgraph "Models & Data"
        PretrainedModels["Pretrained Models"]
        LocalModels["Local Models"]
        Document["Document"]
    end

    Load --> PretrainedModels
    Load --> LocalModels
    PretrainedModels --> MTL
    PretrainedModels --> STL
    Pipeline --> STL
    MTL --> Document
    STL --> Document

    classDef main fill:#f9f9f9,stroke:#333
    class Load,Pipeline main
```

Sources: [hanlp/__init__.py:13-57](), [README.md:132-164]()

### Installation and Model Loading

The native API is installed via pip and uses the `load()` function to initialize models:

```python
# Install
pip install hanlp

# Load a model
import hanlp
HanLP = hanlp.load(hanlp.pretrained.mtl.CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH)
```

The `load()` function handles:
- Downloading pretrained models automatically
- Loading configuration files
- Initializing the appropriate component classes
- Setting up device configuration (CPU/GPU)

Sources: [hanlp/__init__.py:13-43](), [README.md:139-141]()

### Multi-Task Learning API

The Multi-Task Learning (MTL) API provides a unified interface for performing multiple NLP tasks with a single model:

```python
# Load MTL model
HanLP = hanlp.load(hanlp.pretrained.mtl.CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH)

# Process text
doc = HanLP(['2021年HanLPv2.1为生产环境带来次世代最先进的多语种NLP技术。', 
             '阿婆主来到北京立方庭参观自然语义科技公司。'])
```

MTL models support task selection to improve efficiency:

```python
# Only perform tokenization and POS tagging
doc = HanLP(['Some text.'], tasks=['tok', 'pos'])
```

You can also remove tasks from loaded models to save memory:

```python
# Delete tasks to reduce memory usage
for task in list(HanLP.tasks.keys()):
    if task not in ('tok', 'pos'):
        del HanLP[task]
```

Sources: [README.md:135-147](), [plugins/hanlp_demo/hanlp_demo/zh/demo_del_tasks.py:1-21]()

### Single-Task and Pipeline API

For more flexibility, HanLP provides single-task models that can be assembled into pipelines:

```python
# Create a pipeline of single-task models
HanLP = hanlp.pipeline() \
    .append(hanlp.utils.rules.split_sentence, output_key='sentences') \
    .append(hanlp.load('FINE_ELECTRA_SMALL_ZH'), output_key='tok') \
    .append(hanlp.load('CTB9_POS_ELECTRA_SMALL'), output_key='pos') \
    .append(hanlp.load('MSRA_NER_ELECTRA_SMALL_ZH'), output_key='ner', input_key='tok')
```

The pipeline architecture enables:
- Custom processing flows
- Mixing rule-based and neural components
- Fine-grained control over inputs and outputs between steps

Sources: [README.md:152-162](), [hanlp/__init__.py:46-57]()

## Output Format

Both the RESTful and native APIs share a common output format: the `Document` object, which is essentially a specialized dictionary containing the results of various NLP tasks.

```mermaid
classDiagram
    class Document {
        +Dictionary~string, any~ data
        +to_dict()
        +to_json()
        +to_conll()
        +to_pretty()
        +pretty_print()
    }
    
    Document <|-- AnnotationLayers
    
    class AnnotationLayers {
        <<interface>>
        +tok[/fine|/coarse]: List[List[str]]
        +pos[/ctb|/pku|/863]: List[List[str]]
        +ner[/pku|/msra|/ontonotes]: List[List[Tuple]]
        +dep: List[List[Tuple]]
        +srl: List[List[List[Tuple]]]
        +sdp: List[List[List[List[Tuple]]]]
        +con: List[List]
    }
```

Example output format (JSON representation):

```json
{
  "tok/fine": [
    ["2021年", "HanLPv2.1", "为", "生产", "环境", "带来", "次", "世代", "最", "先进", "的", "多", "语种", "NLP", "技术", "。"]
  ],
  "pos/ctb": [
    ["NT", "NR", "P", "NN", "NN", "VV", "JJ", "NN", "AD", "JJ", "DEG", "CD", "NN", "NR", "NN", "PU"]
  ],
  "ner/msra": [
    [["2021年", "DATE", 0, 1], ["HanLPv2.1", "ORGANIZATION", 1, 2]]
  ],
  "dep": [
    [[6, "tmod"], [6, "nsubj"], [6, "prep"], [5, "nn"], [3, "pobj"], [0, "root"], [8, "amod"], [15, "nn"], [10, "advmod"], [15, "rcmod"], [10, "assm"], [13, "nummod"], [15, "nn"], [15, "nn"], [6, "dobj"], [6, "punct"]]
  ]
}
```

The Python API additionally provides visualization through the `pretty_print()` method, which renders NLP annotations in a human-readable format.

Sources: [README.md:169-221](), [README.md:223-259](), [docs/data_format.md:72-115]()

## RESTful vs. Native API Comparison

| Feature | RESTful API | Native API |
|---------|-------------|------------|
| **Installation Size** | Light (~KB) | Heavy (~GB with models) |
| **Dependencies** | Minimal | PyTorch/TensorFlow |
| **Processing Location** | Remote server | Local machine |
| **Language Support** | Python, Java, Golang | Python only |
| **Latency** | Network-dependent | Hardware-dependent |
| **Authentication** | Required | Not required |
| **Customizability** | Limited | Extensive |
| **GPU Utilization** | Server-side only | Local GPU support |
| **Best For** | Quick integration, Mobile apps | Research, Large-scale processing |

Sources: [README.md:67-70](), [README.md:122-132]()

## Advanced Features

### Custom Dictionaries

Both API types support custom dictionaries for specialized domains:

```python
# Using custom dictionaries with the MTL tokenizer
tokenizer = HanLP['tok/fine']
tokenizer.dict_force = {'自然语义科技': ['自然语义科技']}
tokenizer.dict_combine = {'自然语义': ['自然语义']}
```

Sources: [README.md:146-147]()

### Error Handling

The RESTful API implements robust error handling:

- `400 Bad Request`: Invalid request (e.g., text too long)
- `401 Unauthorized`: Missing or invalid authentication
- `422 Unprocessable Entity`: Malformed JSON
- `429 Too Many Requests`: Rate limit exceeded

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:99-110]()

## Summary

HanLP offers a dual API strategy to accommodate different usage scenarios:

1. **RESTful API**: A lightweight, cross-language solution ideal for quick integration
2. **Native API**: A powerful, flexible solution for advanced NLP applications

Both APIs provide access to the same core NLP capabilities and share a common output format, enabling users to choose the interface that best suits their specific requirements.

---

