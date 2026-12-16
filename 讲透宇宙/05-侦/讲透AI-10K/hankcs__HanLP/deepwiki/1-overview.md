<!-- source: DeepWiki mcp.deepwiki.com · repo hankcs/HanLP · page 1 Overview · fetched 2026-11-19 -->

# Overview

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
- [hanlp/components/mtl/tasks/srl/bio_srl.py](hanlp/components/mtl/tasks/srl/bio_srl.py)
- [hanlp/components/parsers/constituency/crf_constituency_parser.py](hanlp/components/parsers/constituency/crf_constituency_parser.py)
- [hanlp/components/srl/span_bio/span_bio.py](hanlp/components/srl/span_bio/span_bio.py)
- [hanlp/components/srl/span_rank/span_rank.py](hanlp/components/srl/span_rank/span_rank.py)
- [hanlp/components/srl/span_rank/span_ranking_srl_model.py](hanlp/components/srl/span_rank/span_ranking_srl_model.py)
- [hanlp/components/tokenizers/transformer.py](hanlp/components/tokenizers/transformer.py)
- [hanlp/datasets/tokenization/loaders/txt.py](hanlp/datasets/tokenization/loaders/txt.py)
- [hanlp/layers/transformers/relative_transformer.py](hanlp/layers/transformers/relative_transformer.py)
- [hanlp/transform/transformer_tokenizer.py](hanlp/transform/transformer_tokenizer.py)
- [hanlp/utils/lang/ja/__init__.py](hanlp/utils/lang/ja/__init__.py)
- [hanlp/utils/lang/ja/bert_tok.py](hanlp/utils/lang/ja/bert_tok.py)
- [hanlp/version.py](hanlp/version.py)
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
- [tests/test_mtl.py](tests/test_mtl.py)

</details>



HanLP (Han Language Processing) is a production-ready multilingual Natural Language Processing (NLP) library that provides state-of-the-art capabilities for a wide range of language understanding tasks. Built on both PyTorch and TensorFlow 2.x, HanLP offers comprehensive NLP functionality for over 130 languages, with particular strength in Chinese, English, and Japanese.

This wiki provides an overview of HanLP's architecture, core components, and usage patterns. For installation instructions, see [Installation and Setup](#1.1).

## System Architecture

HanLP is designed with a modular, component-based architecture that enables both flexibility and performance. The system offers two primary interfaces:

1. **Native API** - For high-volume, local processing with full capabilities
2. **RESTful API** - For lightweight, cross-platform integration with minimal dependencies

```mermaid
graph TD
    subgraph "User Interfaces"
        PythonAPI["Python API"]
        RESTfulAPI["RESTful API"]
        
        PythonAPI --> HanLPLoad["hanlp.load()"]
        RESTfulAPI --> HanLPClient["HanLPClient"]
    end
    
    subgraph "Core System"
        Component["Component<br>(Base Class)"]
        
        Component --> TorchComponent["TorchComponent"]
        Component --> KerasComponent["KerasComponent"]
        
        TorchComponent --> TransformersComponents["Transformer Components"]
        TransformersComponents --> MultiTaskLearning["Multi-Task Learning"]
        TransformersComponents --> SingleTaskModels["Single-Task Models"]
        
        MultiTaskLearning --> NLPTasks["Tokenization<br>POS Tagging<br>NER<br>Parsing<br>SRL..."]
    end
    
    subgraph "Resource Management"
        ModelLoader["Component Loader"]
        PretrainedRepo["Pretrained Models Repository"]
        ResourceCache["Local Resource Cache"]
    end
    
    HanLPLoad --> ModelLoader
    ModelLoader --> PretrainedRepo
    ModelLoader --> ResourceCache
    HanLPClient --> RESTServer["HanLP Server"]
```

Sources: [README.md:1-70](), [hanlp/__init__.py:1-58](), [plugins/hanlp_restful/hanlp_restful/__init__.py:1-40]()

## Two API Approaches

HanLP provides two complementary ways to access its NLP capabilities, each designed for different use cases:

### RESTful API

The RESTful API is a lightweight client-server approach requiring minimal setup:

- Only a few KB in size
- No GPU requirements
- Available in Python, Java, and Golang
- Perfect for mobile apps, web services, or cross-platform applications
- Runs on remote servers with pre-configured models

```python
from hanlp_restful import HanLPClient
HanLP = HanLPClient('https://www.hanlp.com/api', auth='YOUR_AUTH_KEY')
doc = HanLP('HanLP provides state-of-the-art NLP techniques.')
```

### Native API

The native API provides direct access to HanLP's full capabilities:

- Requires PyTorch/TensorFlow
- Runs models locally
- Higher throughput for large-scale processing
- Customizable models and configurations
- Suitable for research and production at scale

```python
import hanlp
HanLP = hanlp.load(hanlp.pretrained.mtl.CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH)
doc = HanLP(['HanLP提供次世代最先进的多语种NLP技术。', '阿婆主来到北京立方庭参观自然语义科技公司。'])
```

Sources: [README.md:66-164](,), [hanlp/__init__.py:13-44](,), [plugins/hanlp_restful/hanlp_restful/__init__.py:37-132]()

## Core Components

HanLP's architecture is built around a hierarchical component system that enables both modularity and extensibility.

```mermaid
classDiagram
    class Component {
        <<abstract>>
        +predict()
        +__call__()
    }
    
    class TorchComponent {
        +model
        +fit()
        +evaluate()
        +save()
        +load()
    }
    
    class MultiTaskLearning {
        +tasks: Dict
        +resolve_tasks()
        +build_model()
        +predict()
    }
    
    class TransformerTokenizer {
        +dict_force: DictInterface
        +dict_combine: DictInterface
        +tagging_scheme: String
    }
    
    class Document {
        +Dictionary~string, any~
        +to_dict()
        +to_json()
        +pretty_print()
    }
    
    Component <|-- TorchComponent
    TorchComponent <|-- MultiTaskLearning
    TorchComponent <|-- TransformerTokenizer
    MultiTaskLearning --> Document: produces
    TransformerTokenizer --> Document: produces
```

Sources: [hanlp/components/mtl/multi_task_learning.py](), [hanlp/components/tokenizers/transformer.py:21-300]()

### Component System

The base `Component` class provides a unified interface for all NLP tasks. Components can be:

- Loaded from pretrained models
- Trained on custom data
- Combined in pipelines
- Used as individual tasks or within multi-task learning

Specialized components exist for different tasks:

- **Tokenizers**: Split text into tokens (words, subwords)
- **Taggers**: Assign labels to tokens (POS tags, NER tags)
- **Parsers**: Extract structural relationships (dependency, constituency)
- **Multi-task models**: Perform multiple NLP tasks simultaneously

Sources: [hanlp/components/tokenizers/transformer.py:21-100](), [tests/test_mtl.py:1-40]()

### Document Model

The `Document` class serves as the central data structure in HanLP, providing a unified format for all NLP annotations. It's essentially a special dictionary where:

- Keys represent NLP tasks (tok, pos, ner, dep, etc.)
- Values store the outputs of those tasks
- Methods enable formatting, visualization, and conversion

```mermaid
graph TD
    subgraph "Document Structure"
        Doc["Document"]
        TokFine["tok/fine: Tokens (fine-grained)"]
        TokCoarse["tok/coarse: Tokens (coarse-grained)"]
        POS["pos/ctb: Part-of-speech tags"]
        NER["ner/msra: Named entities"]
        DEP["dep: Dependencies"]
        SRL["srl: Semantic roles"]
        SDP["sdp: Semantic dependencies"]
        CON["con: Constituency parse"]
        
        Doc --> TokFine
        Doc --> TokCoarse
        Doc --> POS
        Doc --> NER
        Doc --> DEP
        Doc --> SRL
        Doc --> SDP
        Doc --> CON
    end
```

Example of a `Document` structure:

```
{
  "tok/fine": [["HanLP", "provides", "state-of-the-art", "NLP", "techniques", "."]],
  "pos/ctb": [["NR", "VV", "JJ", "NN", "NN", "PU"]],
  "ner/msra": [[["HanLP", "ORGANIZATION", 0, 1]]],
  "dep": [[[2, "nsubj"], [0, "root"], [4, "amod"], [4, "nn"], [1, "dobj"], [1, "punct"]]]
}
```

The document can be visualized through the `pretty_print()` method, which renders a tabular representation of all annotations.

Sources: [README.md:166-260](), [data_format.md:15-116]()

### Multi-Task Learning

A key feature of HanLP is its Multi-Task Learning (MTL) capability, which enables:

- Sharing representations across multiple NLP tasks
- More efficient use of computational resources
- Better generalization through learning related tasks together

HanLP offers pre-trained MTL models covering various combinations of tasks:

```mermaid
graph LR
    Encoder["Shared Transformer Encoder"]
    
    Encoder --> TOK["Tokenization Decoder"]
    Encoder --> POS["POS Tagging Decoder"]
    Encoder --> NER["NER Decoder"]
    Encoder --> DEP["Dependency Parsing Decoder"]
    Encoder --> SDP["Semantic Dependency Decoder"]
    Encoder --> SRL["Semantic Role Labeling Decoder"]
    Encoder --> CON["Constituency Parsing Decoder"]
    
    TOK --> DocTOK["Document[tok]"]
    POS --> DocPOS["Document[pos]"]
    NER --> DocNER["Document[ner]"]
    DEP --> DocDEP["Document[dep]"]
    SDP --> DocSDP["Document[sdp]"]
    SRL --> DocSRL["Document[srl]"]
    CON --> DocCON["Document[con]"]
```

Sources: [tests/test_mtl.py:1-108](), [README.md:35-61]()

## Model Management

HanLP uses a sophisticated model management system that automatically handles downloading, caching, and loading of pretrained models.

```mermaid
graph TD
    subgraph "Model Loading Process"
        HanLPLoad["hanlp.load(id)"]
        MetaFile["meta.json / config.json"]
        ComponentClass["Component Class"]
        PretrainedList["Pretrained Models List"]
        LocalCache["Local Cache (~/.hanlp)"]
        RemoteServer["Remote Server"]
        
        HanLPLoad --> PretrainedList
        HanLPLoad --> MetaFile
        MetaFile --> ComponentClass
        
        PretrainedList -- "URL not cached" --> RemoteServer
        RemoteServer -- "download" --> LocalCache
        PretrainedList -- "URL cached" --> LocalCache
        LocalCache --> ComponentClass
    end
```

When using `hanlp.load()`, the system:

1. Resolves the model identifier to a URL
2. Checks if the model is already cached locally
3. Downloads the model if needed (to `~/.hanlp` by default)
4. Loads the model configuration from meta.json
5. Instantiates the appropriate Component class
6. Returns the initialized model

Sources: [hanlp/__init__.py:13-44](), [docs/install.md:80-133]()

## Data Processing Pipeline

HanLP processes text through a series of tasks, with each task building on the results of previous ones:

```mermaid
graph LR
    Text["Raw Text"] --> Tokenization["Tokenization"]
    Tokenization --> POS["POS Tagging"]
    POS --> NER["Named Entity Recognition"]
    POS --> DEP["Dependency Parsing"]
    POS --> SRL["Semantic Role Labeling"]
    POS --> SDP["Semantic Dependency Parsing"]
    POS --> CON["Constituency Parsing"]
    
    subgraph "Output Document"
        TokOut["tok"]
        POSOut["pos"]
        NEROut["ner"]
        DEPOut["dep"]
        SRLOut["srl"]
        SDPOut["sdp"]
        CONOut["con"]
    end
    
    Tokenization --> TokOut
    POS --> POSOut
    NER --> NEROut
    DEP --> DEPOut
    SRL --> SRLOut
    SDP --> SDPOut
    CON --> CONOut
```

The pipeline can be customized by specifying which tasks to run or skip:

```python
# Run only tokenization and POS tagging
doc = HanLP(text, tasks=['tok', 'pos'])

# Run all tasks except fine-grained tokenization
doc = HanLP(text, skip_tasks=['tok/fine'])
```

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:63-132](), [README.md:134-147]()

## Dictionary Customization

HanLP provides powerful dictionary mechanisms to customize tokenization:

1. **dict_force**: High-priority dictionary that takes precedence over model predictions
2. **dict_combine**: Low-priority dictionary that combines tokens in the model's output

```python
# Force specific tokenization
tokenizer = HanLP['tok/fine']
tokenizer.dict_force = {'自然语义科技'}  # Force this as a single token
tokenizer.dict_combine = {'立方庭'}  # Combine these characters if they appear consecutively
```

These dictionaries help handle domain-specific terms, new words, and special cases that the statistical model might not recognize correctly.

Sources: [hanlp/components/tokenizers/transformer.py:41-96](), [tests/test_mtl.py:66-108]()

## Conclusion

HanLP provides a comprehensive suite of NLP capabilities with flexible deployment options. Whether you need lightweight integration through the RESTful API or high-performance local processing with the native API, HanLP delivers state-of-the-art multilingual NLP technologies for both research and production environments.

For more detailed information about specific aspects of HanLP, please refer to the related pages in this wiki.

Sources: [README.md:1-30](), [docs/index.md:1-30]()

---

