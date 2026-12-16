# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/annotations/pos/863.md](docs/annotations/pos/863.md)
- [docs/annotations/pos/pku.md](docs/annotations/pos/pku.md)
- [docs/annotations/srl/cpb.md](docs/annotations/srl/cpb.md)
- [docs/api/common/index.md](docs/api/common/index.md)
- [docs/api/hanlp/index.md](docs/api/hanlp/index.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/data_format.md](docs/data_format.md)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/tutorial.md](docs/tutorial.md)
- [hanlp/__init__.py](hanlp/__init__.py)
- [hanlp/utils/lang/ja/__init__.py](hanlp/utils/lang/ja/__init__.py)
- [hanlp/utils/lang/ja/bert_tok.py](hanlp/utils/lang/ja/bert_tok.py)
- [hanlp/utils/log_util.py](hanlp/utils/log_util.py)
- [plugins/hanlp_common/hanlp_common/constant.py](plugins/hanlp_common/hanlp_common/constant.py)
- [plugins/hanlp_common/hanlp_common/document.py](plugins/hanlp_common/hanlp_common/document.py)
- [plugins/hanlp_common/hanlp_common/visualization.py](plugins/hanlp_common/hanlp_common/visualization.py)
- [plugins/hanlp_common/setup.py](plugins/hanlp_common/setup.py)
- [plugins/hanlp_demo/hanlp_demo/ja/__init__.py](plugins/hanlp_demo/hanlp_demo/ja/__init__.py)
- [plugins/hanlp_demo/hanlp_demo/ja/demo_mtl.py](plugins/hanlp_demo/hanlp_demo/ja/demo_mtl.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_del_tasks.py](plugins/hanlp_demo/hanlp_demo/zh/demo_del_tasks.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_document.py](plugins/hanlp_demo/hanlp_demo/zh/demo_document.py)
- [setup.py](setup.py)

</details>



This document guides you through the installation and configuration of HanLP, a multilingual NLP library designed for researchers and companies. It covers different installation methods, requirements, and initial setup steps to get you started with HanLP. For more information about using HanLP's features after installation, see [Overview](#1).

## Introduction

HanLP is a multilingual Natural Language Processing library built on PyTorch and TensorFlow that provides state-of-the-art NLP capabilities for multiple languages including English, Chinese, Japanese, and many others. The library offers two main ways to use its functionality:

1. **RESTful API** - Cloud-based service requiring minimal setup (recommended for beginners)
2. **Native Package** - Full-featured local installation with access to all models and components

This guide will walk you through both installation methods and help you set up HanLP for your specific needs.

Sources: [docs/install.md:1-15](), [docs/index.md:1-9]()

## Installation Methods

### Installation Workflow

```mermaid
flowchart TD
    Start["Start Installation"] --> InstallChoice["Choose Installation Type"]
    InstallChoice -->|"RESTful API (Beginners)"| RESTful["pip install hanlp_restful"]
    InstallChoice -->|"Native Package (Advanced)"| Native["pip install hanlp"]
    Native --> Flavor["Choose Flavor"]
    Flavor -->|"Default"| Default["Basic Functionality"]
    Flavor -->|"TF"| TF["TensorFlow & fastText Support"]
    Flavor -->|"AMR"| AMR["AMR Model Support"]
    Flavor -->|"Full"| Full["All Features"]
    RESTful --> Auth["Get Auth Key"]
    Auth --> UseRESTful["Use RESTful API Client"]
    Default --> UseModel["Load & Use Models"]
    TF --> UseModel
    AMR --> UseModel
    Full --> UseModel
```

Sources: [docs/install.md:13-74](), [docs/tutorial.md:34-56]()

### RESTful API Installation

The RESTful API is the easiest way to get started with HanLP. It requires minimal setup and runs the models on our servers. This is ideal if you want to quickly integrate NLP capabilities without managing models locally.

To install the RESTful client:

```bash
pip install hanlp_restful
```

After installation, you need to [obtain an auth key](https://bbs.hankcs.com/t/apply-for-free-hanlp-restful-apis/3178) to access the API. The RESTful API is available for Python, Java, and Golang.

Sources: [docs/install.md:13-41](), [docs/tutorial.md:34-41]()

### Native Package Installation

For more advanced use cases, or if you need to run HanLP locally, install the native package:

```bash
pip install hanlp
```

HanLP requires Python 3.6 or later. GPU/TPU is recommended but not mandatory.

Sources: [docs/install.md:42-58](), [setup.py:49-54]()

#### Installation Flavors

HanLP offers different installation flavors to meet various needs:

| Flavor  | Description | Installation Command |
| ------- | ----------- | -------------------- |
| default | Basic installation without heavy dependencies like TensorFlow | `pip install hanlp` |
| tf      | Includes TensorFlow and fastText support | `pip install hanlp[tf]` |
| amr     | Support for Abstract Meaning Representation (AMR) models | `pip install hanlp[amr]` |
| full    | Complete installation with all dependencies | `pip install hanlp[full]` |

Sources: [docs/install.md:59-77](), [setup.py:22-31]()

#### Platform-Specific Information

- **Windows**: Installation is fully supported. No need to install Microsoft Visual C++ Build Tools.
- **Apple Silicon**: HanLP supports acceleration on Apple Silicon M1 chips.

Sources: [docs/install.md:59-69]()

## Dependencies and Architecture

HanLP is organized into several related packages that work together:

```mermaid
flowchart TD
    hanlp["hanlp (Main Package)"] --> hanlp_common["hanlp_common (Shared Components)"]
    hanlp --> hanlp_trie["hanlp_trie (Prefix Tree)"]
    hanlp --> hanlp_downloader["hanlp_downloader (Model Downloader)"]
    hanlp_restful["hanlp_restful (API Client)"] --> hanlp_common
    
    subgraph "Core Dependencies"
        hanlp --> torch["torch (>=1.6.0)"]
        hanlp --> transformers["transformers (>=4.1.1)"]
        hanlp --> sentencepiece["sentencepiece (>=0.1.91)"]
    end
    
    subgraph "Optional Dependencies"
        hanlp -.-> tensorflow["tensorflow (TF flavor)"]
        hanlp -.-> fasttext["fasttext-wheel (TF flavor)"]
        hanlp -.-> penman["penman (AMR flavor)"]
        hanlp -.-> networkx["networkx (AMR flavor)"]
        hanlp -.-> perin["perin-parser (AMR flavor)"]
    end
```

Sources: [setup.py:60-70](), [plugins/hanlp_common/setup.py:11-45]()

## Model Management

### Automatic Model Installation

You don't need to manually download models. HanLP automatically downloads required models when you first call `hanlp.load()`. The models are cached in a directory called `HANLP_HOME` (default: `~/.hanlp`).

```mermaid
flowchart TD
    LoadFunction["hanlp.load(model_id)"] --> ModelCheck["Check if model exists locally"]
    ModelCheck -->|"Not Found"| Download["Download from remote server"]
    ModelCheck -->|"Found"| LoadModel["Load from local cache"]
    Download --> SaveLocally["Save to HANLP_HOME"]
    SaveLocally --> LoadModel
    LoadModel --> InitComponent["Initialize Component"]
    InitComponent --> Return["Return Component Instance"]
    
    subgraph "Model Resolution"
        model_id["Model Identifier"] --> Alias["Check if alias in hanlp.pretrained.ALL"]
        Alias -->|"Found"| RealPath["Resolve to real path/URL"]
        Alias -->|"Not Found"| DirectPath["Use as direct path/URL"]
    end
```

Sources: [docs/install.md:79-83](), [hanlp/__init__.py:13-43]()

### Handling Download Errors

If you encounter download errors with HanLP models:

1. Retry the download (the server might be busy).
2. Follow the terminal message to manually download a zip file to a specific path.
3. Use a mirror site which may be faster in your region.

For Hugging Face 🤗 Transformers models:

1. Retry the download (internet connectivity issues).
2. Force offline mode by setting `TRANSFORMERS_OFFLINE=1` if you've successfully loaded the model before.

### Server Without Internet Access

If your server has no internet access, develop on a local PC first and then transfer the following directories:

1. `~/.hanlp`: HanLP model home directory
2. `~/.cache/huggingface`: Hugging Face Transformers cache directory

Sources: [docs/install.md:84-121]()

## Basic Configuration

HanLP uses environment variables for configuration:

```mermaid
flowchart TD
    EnvVars["Environment Variables"] --> HANLP_HOME["HANLP_HOME: Model Location"]
    EnvVars --> HANLP_VERBOSE["HANLP_VERBOSE: Logging Level"]
    EnvVars --> HANLP_URL["HANLP_URL: Resource URL"]
    EnvVars --> TRANSFORMERS_OFFLINE["TRANSFORMERS_OFFLINE: Offline Mode"]
    
    HANLP_HOME --> DefaultHome["Default: ~/.hanlp"]
    HANLP_URL --> DefaultURL["Default: https://file.hankcs.com/hanlp/"]
    
    DefaultHome --> ModelCache["Model Cache Location"]
    DefaultURL --> Download["Download Source"]
    
    ModelCache --> LoadFunction["hanlp.load()"]
```

Key environment variables:
- `HANLP_HOME`: Directory for storing downloaded models (default: `~/.hanlp`)
- `HANLP_URL`: URL for downloading models (default: `https://file.hankcs.com/hanlp/`)
- `HANLP_VERBOSE`: Enable verbose output (default: `True`)
- `TRANSFORMERS_OFFLINE`: Use cached models without internet (default: unset)

Sources: [plugins/hanlp_common/hanlp_common/constant.py:16-19](), [hanlp/utils/log_util.py:61]()

## Verifying Installation

After installation, you can verify that HanLP is working correctly by running a simple example:

### Using RESTful API

```python
from hanlp_restful import HanLPClient
# Fill in your auth key obtained from https://bbs.hankcs.com/t/apply-for-free-hanlp-restful-apis/3178
HanLP = HanLPClient('https://hanlp.hankcs.com/api', auth='your_auth_key', language='mul')
doc = HanLP('Hello world!')
print(doc)
```

### Using Native API

```python
import hanlp
HanLP = hanlp.load(hanlp.pretrained.mtl.UD_ONTONOTES_TOK_POS_LEM_FEA_NER_SRL_DEP_SDP_CON_XLMR_BASE)
doc = HanLP(['Hello world!'])
print(doc)
```

The result should be a `Document` object containing various NLP annotations. You can visualize the results:

```python
doc.pretty_print()
```

Sources: [docs/tutorial.md:63-101](), [plugins/hanlp_common/hanlp_common/document.py:17-57]()

## Troubleshooting

### Import Errors

If you encounter import errors related to TensorFlow or fastText, install the full version:

```bash
pip install hanlp[full]
```

Important: Do not manually install third-party packages as versions not tested with HanLP might not work properly.

### Developer Installation

For developers who want to modify HanLP code, install from source:

```bash
git clone https://github.com/hankcs/HanLP --branch master
cd HanLP
pip install -e plugins/hanlp_trie
pip install -e plugins/hanlp_common
pip install -e plugins/hanlp_restful
pip install -e .
```

Sources: [docs/install.md:122-133](), [docs/contributing.md:13-24]()

## Next Steps

After successfully installing and setting up HanLP, you can learn more about using its capabilities in the [Overview](#1) and [Core Architecture](#2) documentation.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hanlp/common/component.py](hanlp/common/component.py)
- [hanlp/common/torch_component.py](hanlp/common/torch_component.py)
- [hanlp/common/transform.py](hanlp/common/transform.py)
- [hanlp/components/classifiers/transformer_classifier.py](hanlp/components/classifiers/transformer_classifier.py)
- [hanlp/components/ner/transformer_ner.py](hanlp/components/ner/transformer_ner.py)
- [hanlp/metrics/parsing/labeled_f1.py](hanlp/metrics/parsing/labeled_f1.py)
- [hanlp/utils/torch_util.py](hanlp/utils/torch_util.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_ner_dict.py](plugins/hanlp_demo/hanlp_demo/zh/demo_ner_dict.py)
- [plugins/hanlp_demo/hanlp_demo/zh/train/finetune_ner.py](plugins/hanlp_demo/hanlp_demo/zh/train/finetune_ner.py)

</details>



This document explains the fundamental design and architecture of HanLP. It covers the core abstractions, component system, and design patterns that enable HanLP's modular and extensible approach to natural language processing tasks.

For detailed information about specific components like Multi-Task Learning, see [Multi-Task Learning](#3), and for information about resource management, see [Resource Management](#2.3).

## Component System Overview

HanLP is built around a component-based architecture that provides a consistent interface for NLP operations. At its foundation is the `Component` abstract base class, which defines the minimal contract for all components. These components are specialized for different NLP tasks, with PyTorch-based implementations being the most common through the `TorchComponent` class.

```mermaid
classDiagram
    class Component {
        <<abstract>>
        +predict(*args, **kwargs)
        +__call__(*args, **kwargs)
    }
    
    class TorchComponent {
        +model: nn.Module
        +config: SerializableDict
        +vocabs: VocabDict
        +fit()
        +evaluate()
        +predict()
        +save()
        +load()
        +build_model()
        +build_dataloader()
        +build_criterion()
        +build_optimizer()
        +build_metric()
    }
    
    class TransformerComponent {
        +transformer_tokenizer
        +build_transformer()
        +build_optimizer()
    }
    
    class TransformerClassifier {
        +fit()
        +build_model()
        +feed_batch()
        +compute_loss()
        +update_metric()
    }
    
    class TransformerNamedEntityRecognizer {
        +dict_whitelist
        +dict_blacklist
        +tag_to_span()
        +decorate_spans()
    }
    
    Component <|-- TorchComponent
    TorchComponent <|-- TransformerComponent
    TransformerComponent <|-- TransformerClassifier
    TransformerComponent <|-- TransformerTagger
    TransformerTagger <|-- TransformerNamedEntityRecognizer
```

Sources: [hanlp/common/component.py:11-36](), [hanlp/common/torch_component.py:29-642](), [hanlp/components/classifiers/transformer_classifier.py:52-126](), [hanlp/components/ner/transformer_ner.py:18-240]()

The component hierarchy starts with the abstract `Component` class which defines the core contract of all NLP components. `TorchComponent` extends this with PyTorch-specific functionality including model training, evaluation, and lifecycle management. Further specializations include transformer-based components for various NLP tasks like classification and named entity recognition.

## Component Lifecycle

Components in HanLP follow a consistent lifecycle that encompasses training, evaluation, and inference phases.

```mermaid
flowchart TD
    subgraph "Component Creation"
        A["Initialize Component"] --> B["Configure Parameters"]
    end
    
    subgraph "Training Phase"
        C["Build Vocabulary"] --> D["Build Dataset"]
        D --> E["Build DataLoader"]
        E --> F["Build Model"]
        F --> G["Build Criterion/Optimizer"]
        G --> H["Execute Training Loop"]
        H --> I["Save Component"]
    end
    
    subgraph "Inference Phase"
        J["Load Component"] --> K["Process Input"]
        K --> L["Predict Output"]
    end
    
    B -->|fit()| C
    I -->|save()| J
    B -->|load()| J
```

Sources: [hanlp/common/torch_component.py:152-201](), [hanlp/common/torch_component.py:444-503](), [hanlp/common/torch_component.py:617-642]()

Each component implements standardized methods for training (`fit`), evaluation (`evaluate`), and inference (`predict`/`__call__`). During training, components build vocabularies, datasets, and models before executing the training loop. During inference, components simply process input data through their models to generate predictions.

## Data Representation

HanLP uses a standardized representation for linguistic data through its transform system, which provides a consistent way to convert between different data formats.

```mermaid
classDiagram
    class VocabDict {
        +Dict~string, Vocab~
        +save_vocabs()
        +load_vocabs()
        +lock()
        +unlock()
        +__call__(sample: dict)
    }
    
    class Vocab {
        +token_to_idx: Dict
        +idx_to_token: List
        +mutable: bool
        +get_idx()
        +get_token()
    }
    
    class FieldToIndex {
        +src: string
        +dst: string
        +vocab: Vocab
        +__call__(sample: dict)
    }
    
    class TransformList {
        +List~Transform~
        +__call__(sample: dict)
    }
    
    class ToIndex {
        <<abstract>>
        +vocab: Vocab
        +__call__(sample: dict)
        +save_vocab()
        +load_vocab()
    }
    
    VocabDict o-- Vocab
    ToIndex <|-- FieldToIndex
    TransformList o-- ToIndex
```

Sources: [hanlp/common/transform.py:19-65](), [hanlp/common/transform.py:67-97](), [hanlp/common/transform.py:99-228](), [hanlp/common/transform.py:306-334]()

The transform system handles the conversion of text and other forms of linguistic data to and from numerical indices used by neural networks. The `VocabDict` class manages mappings between tokens and their numerical representations, while transforms like `FieldToIndex` apply these mappings to input data.

## Model Integration

HanLP integrates with PyTorch for model definition, training, and inference. The `TorchComponent` class provides the infrastructure for this integration.

```mermaid
flowchart TD
    subgraph "PyTorch Integration"
        A["TorchComponent"] --> B["build_model()"]
        A --> C["build_criterion()"]
        A --> D["build_optimizer()"]
        A --> E["fit_dataloader()"]
        A --> F["evaluate_dataloader()"]
    end
    
    subgraph "Device Management"
        G["to()"] --> H["CUDA Device Selection"]
        H --> I["Model Parallelization"]
    end
    
    subgraph "Model I/O"
        J["save_weights()"] --> K["Store PyTorch State Dict"]
        L["load_weights()"] --> M["Load PyTorch State Dict"]
    end
    
    A --> G
    A --> J
    A --> L
```

Sources: [hanlp/common/torch_component.py:72-103](), [hanlp/common/torch_component.py:512-592](), [hanlp/utils/torch_util.py:21-104]()

The PyTorch integration in HanLP allows for seamless model creation, training on GPU, and inference. The `to()` method handles device placement, while `save_weights()` and `load_weights()` manage model persistence.

## Configuration System

HanLP components use a structured configuration system to manage their parameters and ensure reproducibility.

```mermaid
classDiagram
    class SerializableDict {
        +update()
        +save_json()
        +load_json()
    }
    
    class Configurable {
        +from_config()
    }
    
    class Component {
        <<abstract>>
    }
    
    class TorchComponent {
        +config: SerializableDict
        +_savable_config
        +save_config()
        +load_config()
        +on_config_ready()
    }
    
    Configurable <|-- Component
    Component <|-- TorchComponent
    TorchComponent o-- SerializableDict
```

Sources: [hanlp/common/torch_component.py:43-70](), [hanlp/common/torch_component.py:106-129](), [hanlp/common/torch_component.py:340-357]()

The configuration system allows components to save and load their parameters, ensuring that trained models can be correctly reconstructed. The `_savable_config` property creates a serializable representation of the component's configuration, which includes class path information to enable correct instantiation.

## Device Management

HanLP provides utilities for GPU management, enabling efficient utilization of computational resources.

```mermaid
flowchart TD
    subgraph "CUDA Device Selection"
        A["cuda_devices()"] --> B["gpus_available()"]
        B --> C["Memory Query"]
        C --> D["Select Best Device"]
    end
    
    subgraph "Model Placement"
        E["TorchComponent.to()"] --> F["Place on CPU/GPU"]
        F --> G["DataParallel for Multi-GPU"]
    end
    
    A --> E
```

Sources: [hanlp/utils/torch_util.py:21-50](), [hanlp/utils/torch_util.py:53-82](), [hanlp/common/torch_component.py:512-592]()

The device management system automatically detects available GPUs, selects the most suitable ones based on memory availability, and places models on these devices. For multi-GPU setups, it can parallelize models using PyTorch's `DataParallel`.

## Prediction and Inference

HanLP components provide a standardized interface for making predictions on new data.

```mermaid
flowchart LR
    subgraph "Component API"
        A["__call__(*args, **kwargs)"] --> B["predict(*args, **kwargs)"]
    end
    
    subgraph "TransformerClassifier Example"
        C["predict(data)"] --> D["build_dataloader(data)"]
        D --> E["feed_batch(batch)"]
        E --> F["Return Predictions"]
    end
    
    B --> C
```

Sources: [hanlp/common/component.py:25-36](), [hanlp/common/torch_component.py:617-642](), [hanlp/components/classifiers/transformer_classifier.py:321-354]()

The prediction API is standardized across all components through the `__call__` and `predict` methods. The `__call__` method wraps `predict` with `torch.no_grad()` to ensure efficient inference without gradient computation. Each component implements its own `predict` method to handle task-specific prediction logic.

## Integration with External Resources

HanLP can utilize external resources like dictionaries to enhance model predictions, demonstrated by the named entity recognition component.

```mermaid
flowchart TD
    subgraph "NER with Dictionary Integration"
        A["TransformerNamedEntityRecognizer"] --> B["Statistical NER Model"]
        A --> C["Dictionary Whitelist"]
        A --> D["Dictionary Blacklist"]
        
        B --> E["Initial Predictions"]
        E --> F["Apply Whitelist"]
        F --> G["Apply Blacklist"]
        G --> H["Final Entity Spans"]
    end
```

Sources: [hanlp/components/ner/transformer_ner.py:51-102](), [hanlp/components/ner/transformer_ner.py:222-240](), [plugins/hanlp_demo/hanlp_demo/zh/demo_ner_dict.py:9-16]()

The named entity recognition component can combine statistical models with dictionary-based approaches through whitelist and blacklist dictionaries. The whitelist overrides model predictions to capture entities in the dictionary, while the blacklist filters out false positives.

## Summary

HanLP's core architecture provides a flexible and extensible framework for NLP tasks through its component-based design. The integration with PyTorch enables efficient model training and inference, while the configuration and serialization systems ensure reproducibility and ease of use.

Sources: [hanlp/common/component.py:11-36](), [hanlp/common/torch_component.py:29-642]()

---

# Page: Component System

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/hanlp/pretrained/word2vec.md](docs/api/hanlp/pretrained/word2vec.md)
- [docs/references.bib](docs/references.bib)
- [hanlp/common/component.py](hanlp/common/component.py)
- [hanlp/components/amr/seq2seq/evaluation.py](hanlp/components/amr/seq2seq/evaluation.py)
- [hanlp/components/classifiers/transformer_classifier.py](hanlp/components/classifiers/transformer_classifier.py)
- [hanlp/layers/embeddings/fast_text.py](hanlp/layers/embeddings/fast_text.py)
- [hanlp/layers/embeddings/util.py](hanlp/layers/embeddings/util.py)
- [hanlp/layers/embeddings/word2vec.py](hanlp/layers/embeddings/word2vec.py)
- [hanlp/metrics/parsing/labeled_f1.py](hanlp/metrics/parsing/labeled_f1.py)
- [hanlp/pretrained/amr.py](hanlp/pretrained/amr.py)
- [hanlp/pretrained/word2vec.py](hanlp/pretrained/word2vec.py)
- [hanlp/utils/component_util.py](hanlp/utils/component_util.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_amr.py](plugins/hanlp_demo/hanlp_demo/zh/demo_amr.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_word2vec.py](plugins/hanlp_demo/hanlp_demo/zh/demo_word2vec.py)
- [plugins/hanlp_demo/hanlp_demo/zh/tf/demo_fasttext.py](plugins/hanlp_demo/hanlp_demo/zh/tf/demo_fasttext.py)

</details>



The Component System is the foundation of HanLP's modular architecture. It provides a standardized interface for all NLP processing modules, enabling consistent loading, prediction, and interoperability throughout the framework. This page describes the core component design pattern, component lifecycle, and how components interact within the codebase.

For information about specific component implementations, see [Transformer-Based Components](#4) or [Multi-Task Learning](#3).

## Core Component Architecture

At the heart of HanLP lies a simple but powerful component abstraction. All NLP processors inherit from a common base class that ensures a uniform interface while allowing specialized implementations for different algorithms, frameworks, or tasks.

```mermaid
classDiagram
    class Component {
        <<abstract>>
        +predict(*args, **kwargs)
        +__call__(*args, **kwargs)
    }
    
    class TorchComponent {
        +model
        +fit(trn_data, dev_data, save_dir)
        +evaluate(data)
        +build_dataloader(data)
        +build_optimizer()
        +build_criterion()
        +build_model(training)
        +save_weights(save_dir)
        +load_weights(save_dir)
    }
    
    class KerasComponent {
        +model
    }
    
    class Word2VecEmbeddingComponent {
        +model
        +predict(word)
        +most_similar(words, topk)
    }
    
    class TransformerClassifier {
        +build_model()
        +build_criterion()
        +build_transformer()
        +predict(data)
    }
    
    class TransformerNamedEntityRecognizer {
        +dict_whitelist
        +dict_blacklist
        +tag_to_span()
    }
    
    Component <|-- TorchComponent
    Component <|-- KerasComponent
    Component <|-- Word2VecEmbeddingComponent
    TorchComponent <|-- TransformerClassifier
    TransformerClassifier <|-- TransformerNamedEntityRecognizer
```

Sources: [hanlp/common/component.py:11-36](), [hanlp/components/classifiers/transformer_classifier.py:52-128](), [hanlp/layers/embeddings/word2vec.py:175-295]()

### Base Component Interface

All components inherit from the `Component` abstract base class which defines the core interface:

```python
class Component(Configurable, ABC):
    @abstractmethod
    def predict(self, *args, **kwargs):
        """Predict on data. This is the base class for all components, including rule based and statistical ones."""
        raise NotImplementedError('%s.%s()' % (self.__class__.__name__, inspect.stack()[0][3]))

    def __call__(self, *args, **kwargs):
        """A shortcut for predict."""
        return self.predict(*args, **kwargs)
```

Sources: [hanlp/common/component.py:11-36]()

The key aspects of the base component are:

1. Every component must implement a `predict()` method that processes input data
2. Components can be called directly as functions thanks to the `__call__` method
3. Components inherit from `Configurable`, enabling serialization and configuration management

## Component Framework Extensions

HanLP extends the base component design with framework-specific implementations:

### TorchComponent

The `TorchComponent` class expands the component interface with PyTorch-specific functionality, forming the basis for most modern neural network models in HanLP.

Key features include:
- Model building and management
- Training and evaluation loops
- Data loading and batching
- Optimization routines
- Serialization of weights and configuration

```mermaid
flowchart TB
    subgraph "Component Lifecycle"
        Init["Initialize\nComponent"] --> Build["Build\nModel"]
        Build --> Train["Train\n(Optional)"]
        Train --> Save["Save Weights\n(Optional)"]
        Save --> Load["Load Weights"]
        Load --> Predict["Predict"]
        
        Init --> Load
    end
    
    subgraph "Data Flow"
        RawInput["Raw Input\n(text, tokens, etc.)"] --> Dataloader["Component\nDataloader"]
        Dataloader --> BatchedData["Batched and\nTransformed Data"]
        BatchedData --> Model["Model\nProcessing"]
        Model --> Output["Component\nOutput"]
    end
```

Sources: [hanlp/components/classifiers/transformer_classifier.py:52-128](), [hanlp/components/classifiers/transformer_classifier.py:129-384]()

## Component Loading System

HanLP employs a sophisticated loading mechanism to instantiate components from saved configurations or pretrained models. This system handles:

1. Resolving component identifiers to actual files
2. Parsing configuration metadata
3. Instantiating the correct component class
4. Loading model weights and parameters
5. Handling version compatibility

```mermaid
flowchart LR
    subgraph "Component Loading Flow"
        Identifier["Component\nIdentifier"] --> Resolve["Resolve Path\n(local or URL)"]
        Resolve --> MetaFile["Load Meta File\n(meta.json/config.json)"]
        MetaFile --> Classpath["Extract Component\nClasspath"]
        Classpath --> Instantiate["Instantiate\nComponent"]
        Instantiate --> Load["Load Weights\nand Config"]
    end
    
    subgraph "Component Identification"
        Prebuilt["Predefined\nComponent Names"] --> IdResolver["component_util.py"]
        CustomPath["Custom File\nPaths"] --> IdResolver
        IdResolver --> Identifier
    end
```

Sources: [hanlp/utils/component_util.py:15-186]()

The core loading function is `load_from_meta_file` in `component_util.py`, which:

1. Takes a component identifier (name or path)
2. Resolves it to an actual file location
3. Loads the component's configuration from `meta.json` or `config.json`
4. Instantiates the component class specified in the configuration
5. Calls the component's `load()` method to load model weights and parameters

```python
def load_from_meta_file(save_dir: str, meta_filename='meta.json', transform_only=False, verbose=HANLP_VERBOSE,
                        **kwargs) -> Component:
    """
    Load a component from a ``meta.json`` (legacy TensorFlow component) or a ``config.json`` file.
    """
    # Implementation details...
```

Sources: [hanlp/utils/component_util.py:15-186]()

## Creating Custom Components

To create a custom component in HanLP, you need to:

1. Inherit from `Component` or a more specific base class like `TorchComponent`
2. Implement the required methods, especially `predict()`
3. For trainable components, implement additional methods like `fit()`, `build_model()`, etc.

Here's a simplified example of a component class structure:

```python
class MyComponent(Component):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Initialize your component
        
    def predict(self, *args, **kwargs):
        # Implement prediction logic
        return result
```

For components based on PyTorch:

```python
class MyTorchComponent(TorchComponent):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
    def build_model(self, **kwargs):
        # Build and return a PyTorch model
        
    def predict(self, data, **kwargs):
        # Implement prediction using the model
        return result
```

## Component Examples

HanLP includes various component types that follow this architecture:

### Word2Vec Embedding Component

The `Word2VecEmbeddingComponent` loads pre-trained word embeddings and provides methods to look up word vectors and find similar words:

```python
word2vec = hanlp.load(hanlp.pretrained.word2vec.CONVSEG_W2V_NEWS_TENSITE_WORD_PKU)
vector = word2vec('单词')  # Get vector for a word
similar_words = word2vec.most_similar('上海')  # Find similar words
```

Sources: [hanlp/layers/embeddings/word2vec.py:175-302](), [plugins/hanlp_demo/hanlp_demo/zh/demo_word2vec.py:1-24]()

### Transformer Classifier

The `TransformerClassifier` component uses transformer-based models for text classification:

```python
classifier = hanlp.load('text-classification')
label = classifier('这个产品很好用')  # Classify text
```

Sources: [hanlp/components/classifiers/transformer_classifier.py:129-384]()

## Component Configuration System

Components in HanLP use a configuration system that:

1. Stores parameters in a configuration dictionary
2. Supports serialization to/from JSON
3. Enables automatic instantiation of components from configuration

When saving a component, its configuration is stored in `config.json` along with the model weights. This configuration includes:

- The component's class path
- Model architecture parameters
- Training hyperparameters
- Vocabularies and other resources

```mermaid
flowchart LR
    subgraph "Component Configuration"
        Config["Component\nConfiguration"] --> Save["Save to\nconfig.json"]
        Save --> Load["Load from\nconfig.json"]
        Load --> Instantiate["Instantiate\nComponent"]
    end
    
    subgraph "Configuration Contents"
        Classpath["Component\nClasspath"] --> Config
        ModelParams["Model\nParameters"] --> Config
        Hyperparams["Training\nHyperparameters"] --> Config
        Resources["Resource\nReferences"] --> Config
    end
```

Sources: [hanlp/utils/component_util.py:15-186](), [hanlp/utils/component_util.py:189-195]()

## Pretrained Component Repository

HanLP provides a repository of pretrained components that can be loaded using their identifiers:

```python
tokenizer = hanlp.load('LARGE_ALBERT_BASE')  # Load a pretrained tokenizer
```

These identifiers are mapped to URLs pointing to the component files. The loading system will:

1. Download the component files if not already cached
2. Load the component configuration and weights
3. Instantiate and return the component

Sources: [hanlp/pretrained/word2vec.py:1-39](), [hanlp/utils/component_util.py:43-68]()

## Component Composition

Components can be composed to create processing pipelines. For example, you might chain a tokenizer, a POS tagger, and a dependency parser to process raw text:

```python
text = "HanLP是一个多语言自然语言处理工具包"
tokenizer = hanlp.load('LARGE_ALBERT_BASE')
pos_tagger = hanlp.load('POS_CTB5_ALBERT_BASE')
parser = hanlp.load('BIAFFINE_DEP_ZH')

tokens = tokenizer(text)
pos_tags = pos_tagger(tokens)
dependencies = parser(tokens, pos_tags)
```

The multi-task learning system in HanLP (covered in [Multi-Task Learning](#3)) provides an integrated way to handle such component composition.

---

# Page: Document Model

# Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hanlp/utils/log_util.py](hanlp/utils/log_util.py)
- [plugins/hanlp_common/hanlp_common/constant.py](plugins/hanlp_common/hanlp_common/constant.py)
- [plugins/hanlp_common/hanlp_common/document.py](plugins/hanlp_common/hanlp_common/document.py)
- [plugins/hanlp_common/hanlp_common/visualization.py](plugins/hanlp_common/hanlp_common/visualization.py)
- [plugins/hanlp_common/setup.py](plugins/hanlp_common/setup.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_document.py](plugins/hanlp_demo/hanlp_demo/zh/demo_document.py)
- [setup.py](setup.py)

</details>



The Document Model is the central data structure in HanLP, designed to represent and store linguistic annotations from various NLP tasks in a unified format. It serves as a standardized intermediate representation and output format for all components in the HanLP ecosystem, enabling seamless integration between different NLP tasks and allowing for consistent manipulation and visualization of linguistic data.

For information about how components generate and process documents, see [Component System](#2.1). For details about how resources like models interact with documents, see [Resource Management](#2.3).

## Document Class Overview

The Document class serves as the foundation of HanLP's data representation system. It inherits from Python's built-in `dict` class, extending it with specialized methods for handling linguistic structures and annotations.

```mermaid
classDiagram
    class "dict" {
        +get(key)
        +set(key, value)
        +items()
        +keys()
        +values()
    }
    
    class "Document" {
        +to_json(ensure_ascii, indent)
        +to_dict()
        +to_conll(tok, lem, pos, fea, dep, sdp)
        +to_pretty(tok, lem, pos, dep, sdp, ner, srl, con)
        +pretty_print()
        +translate(lang, tok, pos, dep, sdp, ner, srl)
        +squeeze(i)
        +get_by_prefix(prefix)
        +count_sentences()
    }
    
    dict <|-- Document
```

The Document class extends the standard dictionary with specialized methods to handle linguistic annotations and provide various representations of the data, making it both flexible and powerful for NLP applications.

Sources: [plugins/hanlp_common/hanlp_common/document.py:17-94]()

## Document Structure

A Document in HanLP is essentially a specialized dictionary where:
- Keys represent NLP task names (e.g., 'tok' for tokenization, 'pos' for part-of-speech tagging)
- Values store the corresponding linguistic annotations

The structure is designed to be flexible, allowing for a wide variety of annotation types and formats. The Document can represent both single-sentence and multi-sentence content, with a consistent nested structure.

```mermaid
graph TD
    subgraph "Document Structure"
        Document["Document Dict"] --> Tok["tok: Tokenization"]
        Document --> Pos["pos: Part-of-Speech Tags"]
        Document --> Ner["ner: Named Entities"]
        Document --> Dep["dep: Dependencies"]
        Document --> Sdp["sdp: Semantic Dependencies"]
        Document --> Srl["srl: Semantic Roles"]
        Document --> Con["con: Constituency Trees"]
        Document --> Amr["amr: Abstract Meaning Representation"]
        
        Tok --> Tok1["Sentence 1 Tokens"]
        Tok --> Tok2["Sentence 2 Tokens"]
        
        Pos --> Pos1["Sentence 1 POS Tags"]
        Pos --> Pos2["Sentence 2 POS Tags"]
        
        Ner --> Ner1["Sentence 1 Entities [entity, type, start, end]"]
        Ner --> Ner2["Sentence 2 Entities [entity, type, start, end]"]
    end
```

Each annotation type follows a specific structure:

| Task Type | Annotation Format | Example |
|-----------|-------------------|---------|
| Tokenization (`tok`) | List of tokens or list of lists for multi-sentence | `[["word1", "word2"], ["word3", "word4"]]` |
| POS Tags (`pos`) | List of POS tags aligned with tokens | `[["NN", "VB"], ["JJ", "NN"]]` |
| Named Entities (`ner`) | List of [text, type, start_idx, end_idx] | `[[["John Smith", "PERSON", 0, 2]]]` |
| Dependencies (`dep`) | List of [head_idx, relation] for each token | `[[[2, "nsubj"], [0, "root"]]]` |
| Semantic Roles (`srl`) | List of predicate-argument structures | `[[[["John", "ARG0", 0, 1], ["ate", "PRED", 1, 2]]]]` |
| Constituency Trees (`con`) | Nested parse tree structure | Stored as Tree objects or serialized lists |

Sources: [plugins/hanlp_common/hanlp_common/document.py:17-94](), [plugins/hanlp_demo/hanlp_demo/zh/demo_document.py:7-32]()

## Creating and Manipulating Documents

### Creating Documents

Documents can be created in several ways:

1. Directly from annotation dictionaries:

```python
doc = Document(
    tok=[["word1", "word2", "word3"]],
    pos=[["NN", "VB", "NN"]],
    ner=[[["word1", "PERSON", 0, 1]]]
)
```

2. From a Python dictionary:

```python
doc = Document({
    "tok": [["word1", "word2", "word3"]],
    "pos": [["NN", "VB", "NN"]]
})
```

3. As output from HanLP components:

```python
doc = nlp("Input text")  # Returns a Document with all annotations
```

### Accessing Document Content

Since Document inherits from dict, you can access annotations using standard dictionary operations:

```python
# Get tokenization result
tokens = doc['tok']

# Check available annotations
annotation_types = doc.keys()

# Iterate through annotations
for task, annotation in doc.items():
    print(f"{task}: {annotation}")
```

Additionally, Document provides specialized methods for accessing content:

```python
# Get the first sentence (if document contains multiple sentences)
first_sentence = doc.squeeze(0)

# Count number of sentences
num_sentences = doc.count_sentences()

# Find annotation by prefix
ner_annotation = doc.get_by_prefix('ner')  # Matches 'ner', 'ner/ontonotes', etc.
```

Sources: [plugins/hanlp_common/hanlp_common/document.py:476-544](), [plugins/hanlp_demo/hanlp_demo/zh/demo_document.py:20-26]()

## Document Representation and Visualization

HanLP's Document class offers multiple ways to represent and visualize linguistic annotations:

### Text Representations

```mermaid
graph LR
    Document["Document"] --> JSON["JSON String\n(to_json())"]
    Document --> Dict["Python Dict\n(to_dict())"]
    Document --> CoNLL["CoNLL Format\n(to_conll())"]
    Document --> Pretty["Pretty Text\n(to_pretty())"]
    Document --> Print["Terminal/Notebook\nVisualization\n(pretty_print())"]
```

1. **JSON Representation**: Convert a document to a JSON string for storage or API communication
   ```python
   json_str = doc.to_json(ensure_ascii=False, indent=2)
   ```

2. **Dictionary Representation**: Convert to a Python dictionary
   ```python
   dict_obj = doc.to_dict()
   ```

3. **CoNLL Format**: Convert to CoNLL format for compatibility with CoNLL-based tools
   ```python
   conll = doc.to_conll(tok='tok', pos='pos', dep='dep')
   ```

4. **Pretty Text**: Generate a human-readable visualization
   ```python
   pretty_text = doc.to_pretty(ner='ner/ontonotes')  # Specify which annotation to use
   ```

5. **Console/Notebook Visualization**: Display an interactive visualization
   ```python
   doc.pretty_print()
   ```

### Visualization Example

The `pretty_print()` and `to_pretty()` methods generate rich visualizations of linguistic structures. For example, a document with dependency parsing might be visualized as:

```
Token   POS   Dependency
John    NNP   ╰─►root
loves   VBZ   ╰─►conj
Mary    NNP   ╰─►dobj
.       .     ╰─►punct
```

Sources: [plugins/hanlp_common/hanlp_common/document.py:88-404](), [plugins/hanlp_common/hanlp_common/visualization.py:9-17]()

## Document in the HanLP Pipeline

The Document class is integral to the HanLP processing pipeline, serving as both an intermediate and final representation of processed text.

```mermaid
graph TD
    Input["Input Text"] --> Tokenizer["Tokenizer"]
    
    Tokenizer --> Doc1["Document\n{tok: tokens}"]
    Doc1 --> POSTag["POS Tagger"]
    
    POSTag --> Doc2["Document\n{tok: tokens, pos: tags}"]
    Doc2 --> NER["Named Entity Recognizer"]
    
    NER --> Doc3["Document\n{tok, pos, ner}"]
    Doc3 --> Parser["Dependency Parser"]
    
    Parser --> Doc4["Document\n{tok, pos, ner, dep}"]
    Doc4 --> SRL["Semantic Role Labeler"]
    
    SRL --> Doc5["Final Document\n{tok, pos, ner, dep, srl}"]
    
    subgraph "Multi-Task Learning Pipeline"
        MTL["MTL Model"] --> MTLDoc["Document with all annotations"]
    end
    
    Input --> MTL
```

The Document serves several key roles in the pipeline:

1. **Unified Format**: Provides a standardized format for all linguistic annotations
2. **Progressive Enhancement**: Each component adds its annotations to the existing document
3. **Batch Processing**: Supports both single sentences and batches of sentences
4. **Multi-Task Integration**: Enables integration between different NLP tasks
5. **Visualization**: Offers built-in visualization of complex linguistic structures

Sources: [plugins/hanlp_common/hanlp_common/document.py:17-94]()

## Document Transformation Capabilities

Besides representing data, the Document class also provides transformation capabilities:

1. **Translation**: Translate annotation tags to other languages
   ```python
   doc.translate('zh', pos='pos', ner='ner')  # Translate to Chinese
   ```

2. **Dimension Reduction**: Extract a single sentence from a multi-sentence document
   ```python
   single_sent_doc = doc.squeeze(0)  # Get first sentence as a Document
   ```

3. **Format Conversion**: Convert between different annotation formats
   ```python
   conll_format = doc.to_conll()  # Convert to CoNLL format
   ```

Sources: [plugins/hanlp_common/hanlp_common/document.py:434-492]()

## Integration with Other Components

The Document model integrates seamlessly with other HanLP components:

```mermaid
graph TD
    subgraph "Component System"
        Component["Component Base Class"]
        TorchComponent["TorchComponent"]
        MTL["MultiTaskLearning"]
    end
    
    subgraph "Document Model"
        Document["Document"]
        CoNLL["CoNLL Format"]
        JSON["JSON Format"]
    end
    
    Component -->|"produces"| Document
    Document -->|"input to"| Component
    
    TorchComponent -->|"batch processing"| Document
    MTL -->|"multi-task annotations"| Document
    
    Document -->|"converts to"| CoNLL
    Document -->|"converts to"| JSON
    
    subgraph "Visualization"
        Document -->|"pretty_print()"| Terminal["Terminal Display"]
        Document -->|"pretty_print(html=True)"| Notebook["Notebook Display"]
    end
```

This integration enables:

1. **Unified I/O**: Components can read from and write to Documents using a consistent interface
2. **Composability**: Components can be chained together, with each adding its annotations to the Document
3. **Multi-Task Learning**: MTL models can efficiently populate multiple annotation types in a single pass
4. **Visualization**: Complex linguistic structures can be easily visualized for debugging and analysis

Sources: [plugins/hanlp_common/hanlp_common/document.py:17-94]()

## Example Usage

Here's a comprehensive example demonstrating the creation and manipulation of a Document:

```python
# Create a document with multiple annotation types
doc = Document(
    tok=[["John", "loves", "Mary", "."]],
    pos=[["NNP", "VBZ", "NNP", "."]],
    ner=[[["John", "PERSON", 0, 1], ["Mary", "PERSON", 2, 3]]],
    dep=[[[1, "nsubj"], [0, "root"], [1, "dobj"], [1, "punct"]]]
)

# Print JSON representation
print(doc)

# Access specific annotation
print(doc['tok'])

# Get number of sentences
print(f'Document has {doc.count_sentences()} sentence(s)')

# Pretty print for visualization
doc.pretty_print()

# Convert to CoNLL format
conll = doc.to_conll()
print(conll)

# Extract a single sentence (in this case, the first one)
first_sentence = doc.squeeze(0)
print(first_sentence)
```

Sources: [plugins/hanlp_demo/hanlp_demo/zh/demo_document.py:7-67]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/hanlp/pretrained/word2vec.md](docs/api/hanlp/pretrained/word2vec.md)
- [docs/configure.md](docs/configure.md)
- [docs/references.bib](docs/references.bib)
- [hanlp/components/amr/seq2seq/evaluation.py](hanlp/components/amr/seq2seq/evaluation.py)
- [hanlp/datasets/parsing/loaders/_ctb_utils.py](hanlp/datasets/parsing/loaders/_ctb_utils.py)
- [hanlp/datasets/srl/ontonotes5/__init__.py](hanlp/datasets/srl/ontonotes5/__init__.py)
- [hanlp/datasets/srl/ontonotes5/_utils.py](hanlp/datasets/srl/ontonotes5/_utils.py)
- [hanlp/datasets/srl/ontonotes5/chinese.py](hanlp/datasets/srl/ontonotes5/chinese.py)
- [hanlp/datasets/srl/ontonotes5/english.py](hanlp/datasets/srl/ontonotes5/english.py)
- [hanlp/layers/embeddings/fast_text.py](hanlp/layers/embeddings/fast_text.py)
- [hanlp/layers/embeddings/util.py](hanlp/layers/embeddings/util.py)
- [hanlp/layers/embeddings/word2vec.py](hanlp/layers/embeddings/word2vec.py)
- [hanlp/metrics/amr/smatch_eval.py](hanlp/metrics/amr/smatch_eval.py)
- [hanlp/metrics/chunking/chunking_f1.py](hanlp/metrics/chunking/chunking_f1.py)
- [hanlp/metrics/chunking/conlleval.py](hanlp/metrics/chunking/conlleval.py)
- [hanlp/pretrained/amr.py](hanlp/pretrained/amr.py)
- [hanlp/pretrained/word2vec.py](hanlp/pretrained/word2vec.py)
- [hanlp/utils/component_util.py](hanlp/utils/component_util.py)
- [hanlp/utils/io_util.py](hanlp/utils/io_util.py)
- [plugins/README.md](plugins/README.md)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_amr.py](plugins/hanlp_demo/hanlp_demo/zh/demo_amr.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_word2vec.py](plugins/hanlp_demo/hanlp_demo/zh/demo_word2vec.py)
- [plugins/hanlp_demo/hanlp_demo/zh/tf/demo_fasttext.py](plugins/hanlp_demo/hanlp_demo/zh/tf/demo_fasttext.py)

</details>



Resource Management in HanLP handles downloading, caching, and loading of resources such as pre-trained models, embeddings, and datasets. This system ensures efficient access to potentially large resources while minimizing network traffic and storage requirements.

## Environment Configuration

HanLP stores all resources (models, embeddings, datasets) in a directory designated by the `HANLP_HOME` environment variable. By default, this resolves to:

- `~/.hanlp` on Unix/Linux/macOS
- `%APPDATA%\hanlp` on Windows

You can customize this location by setting the `HANLP_HOME` environment variable:

```bash
export HANLP_HOME=/data/hanlp
```

HanLP also supports mirror sites for downloading resources. If the default CDN is slow in your region, you can set a mirror URL using the `HANLP_URL` environment variable:

```bash
export HANLP_URL=https://mirror-site.com/hanlp/
```

Sources: [hanlp/utils/io_util.py:100-128](hanlp/utils/io_util.py:100-128), [docs/configure.md:1-66](docs/configure.md:1-66)

## Resource Resolution Flow

The resource resolution process transforms resource identifiers into actual file paths, downloading resources when necessary.

```mermaid
flowchart TD
    subgraph "Resource Resolution"
        A["Resource Identifier"]
        B{Local Resource?}
        C["Download from URL"]
        D{Compressed?}
        E["Extract Archive"]
        F["Return Resource Path"]
        
        A --> B
        B -- Yes --> F
        B -- No --> C
        C --> D
        D -- Yes --> E
        D -- No --> F
        E --> F
    end
    
    subgraph "URL Transformation"
        G["Original URL"]
        H{Official URL?}
        I["Store in HANLP_HOME"]
        J["Store in HANLP_HOME/thirdparty"]
        
        G --> H
        H -- Yes --> I
        H -- No --> J
    end
```

Key functions involved in this process:

1. `get_resource()`: Main entry point that resolves resource identifiers
2. `path_from_url()`: Maps URLs to local file paths 
3. `download()`: Downloads a resource if not available locally
4. `uncompress()`: Extracts compressed archives

Sources: [hanlp/utils/io_util.py:284-358](hanlp/utils/io_util.py:284-358), [hanlp/utils/io_util.py:144-195](hanlp/utils/io_util.py:144-195), [hanlp/utils/io_util.py:204-270](hanlp/utils/io_util.py:204-270)

## Component Loading System

Components in HanLP (like tokenizers, parsers, etc.) are loaded from metadata files using a sophisticated system that handles different component types and versions.

```mermaid
flowchart TD
    subgraph "Component Loading Flow"
        Start["hanlp.load(identifier)"]
        ResolvePath["Resolve Path"]
        ReadMeta["Read meta.json/config.json"]
        GetClass["Extract Class Path"]
        InstClass["Instantiate Class"]
        LoadModel["Load Model Weights"]
        Return["Return Component"]
        
        Start --> ResolvePath
        ResolvePath --> ReadMeta
        ReadMeta --> GetClass
        GetClass --> InstClass
        InstClass --> LoadModel
        LoadModel --> Return
    end
    
    subgraph "Component Resolution Types"
        id1["Predefined Identifier"]
        id2["Local Path"]
        id3["Remote URL"]
        
        id1 --> |"Look up in pretrained.*.ALL"| ResolvePath
        id2 --> ResolvePath
        id3 --> ResolvePath
    end
```

Key functions:

- `load_from_meta_file()`: Loads a component from metadata file
- `load_from_meta()`: Instantiates a component from a metadata dictionary

Sources: [hanlp/utils/component_util.py:15-186](hanlp/utils/component_util.py:15-186), [hanlp/utils/component_util.py:189-195](hanlp/utils/component_util.py:189-195)

## Metadata Structure

HanLP components are configured via metadata files (usually `meta.json` or `config.json`). A typical metadata file has:

```
{
    "classpath": "fully.qualified.ClassName",
    "hanlp_version": "2.x.y",
    ... component-specific configuration ...
}
```

The `load_from_meta_file()` function reads this metadata to:
1. Determine the correct class to instantiate
2. Check version compatibility with the running HanLP version
3. Pass configuration parameters to the component

Sources: [hanlp/utils/component_util.py:77-101](hanlp/utils/component_util.py:77-101)

## Archive Handling

HanLP can extract various compressed archive formats:

| Format | Extensions | Function |
|--------|------------|----------|
| Zip | .zip | Built-in zipfile extraction |
| Gzip | .gz | Built-in gzip extraction |
| Tar | .tar, .tgz | Built-in tarfile extraction |

The `uncompress()` function handles:
- Single file archives
- Multi-file archives
- Folders within archives
- Proper cleanup on failure

Sources: [hanlp/utils/io_util.py:204-270](hanlp/utils/io_util.py:204-270)

## Cache Management

HanLP implements caching mechanisms to avoid redundant network traffic and computation:

```mermaid
flowchart LR
    subgraph "Cache System"
        Request["Resource Request"]
        CheckCache{In Cache?}
        Fetch["Fetch Resource"]
        ModCheck{Modified?}
        CacheStore["Store in Cache"]
        Return["Return Resource"]
        
        Request --> CheckCache
        CheckCache -- Yes --> ModCheck
        CheckCache -- No --> Fetch
        ModCheck -- Yes --> Fetch
        ModCheck -- No --> Return
        Fetch --> CacheStore
        CacheStore --> Return
    end
```

Key functions:
- `file_cache()`: Check if a cached version exists
- `temp_lock()`: Prevent concurrent operations on the same resource

Sources: [hanlp/utils/io_util.py:624-629](hanlp/utils/io_util.py:624-629), [hanlp/utils/io_util.py:93-97](hanlp/utils/io_util.py:93-97)

## Pretrained Resource Management

HanLP provides a registry of pretrained resources, organized in modules like:

- `hanlp.pretrained.word2vec`: Word embedding models
- `hanlp.pretrained.amr`: Abstract Meaning Representation parsers
- `hanlp.datasets.srl.ontonotes5`: OntoNotes 5.0 datasets

Each module defines constants that map friendly identifiers to actual URLs:

```python
TENCENT_AILAB_EMBEDDING_LARGE_200 = 'https://ai.tencent.com/ailab/nlp/en/data/tencent-ailab-embedding-zh-d200-v0.2.0.tar.gz#tencent-ailab-embedding-zh-d200-v0.2.0.txt'
```

The `#` character is used to specify a specific file within an archive.

Sources: [hanlp/pretrained/word2vec.py:6-38](hanlp/pretrained/word2vec.py:6-38), [hanlp/pretrained/amr.py:6-72](hanlp/pretrained/amr.py:6-72)

## Resource Management for Specific Components

### Word2Vec and Embeddings

HanLP provides specialized resource handling for embedding models:

```mermaid
flowchart TD
    subgraph "Embedding Resource Flow"
        Request["Request Embedding"]
        Resolve["Resolve Embedding"]
        CheckLocal{Local File?}
        BuildEmbed["Build Embedding Layer"]
        Return["Return Embedding"]
        
        Request --> Resolve
        Resolve --> CheckLocal
        CheckLocal -- Yes --> BuildEmbed
        CheckLocal -- No --> |"Download"| BuildEmbed
        BuildEmbed --> Return
    end
    
    subgraph "Word2Vec Building"
        LoadVocab["Load Vocabulary"]
        LoadPretrained["Load Pretrained Vectors"]
        AlignVectors["Align with Vocabulary"]
        CreateEmbedding["Create Embedding Layer"]
        
        LoadVocab --> LoadPretrained
        LoadPretrained --> AlignVectors
        AlignVectors --> CreateEmbedding
    end
```

Key functions:
- `build_word2vec_with_vocab()`: Creates an embedding layer from pre-trained vectors
- `index_word2vec_with_vocab()`: Aligns pre-trained embeddings with a vocabulary

Sources: [hanlp/layers/embeddings/word2vec.py:92-167](hanlp/layers/embeddings/word2vec.py:92-167), [hanlp/layers/embeddings/util.py:14-110](hanlp/layers/embeddings/util.py:14-110)

### Dataset Resources

OntoNotes and other datasets are automatically downloaded and preprocessed:

```mermaid
flowchart TD
    subgraph "Dataset Resource Management"
        Request["Request Dataset"]
        CheckDownloaded{Downloaded?}
        Download["Download Dataset"]
        CheckPreprocessed{Preprocessed?}
        Preprocess["Preprocess Dataset"]
        Return["Return Dataset"]
        
        Request --> CheckDownloaded
        CheckDownloaded -- No --> Download
        CheckDownloaded -- Yes --> CheckPreprocessed
        Download --> CheckPreprocessed
        CheckPreprocessed -- No --> Preprocess
        CheckPreprocessed -- Yes --> Return
        Preprocess --> Return
    end
```

For datasets like OntoNotes:
1. Check if the raw dataset is downloaded
2. Convert to proper format (CoNLL, JSON, etc.)
3. Preprocess for specific tasks (NER, POS, dependency parsing)
4. Cache preprocessed versions

Sources: [hanlp/datasets/srl/ontonotes5/_utils.py:371-403](hanlp/datasets/srl/ontonotes5/_utils.py:371-403), [hanlp/datasets/srl/ontonotes5/chinese.py:60-103](hanlp/datasets/srl/ontonotes5/chinese.py:60-103)

## Locking Mechanism

HanLP implements a locking mechanism to handle concurrent operations safely:

```mermaid
flowchart LR
    subgraph "Resource Locking"
        Thread1["Thread 1"]
        Thread2["Thread 2"]
        Lock["Lock(resource)"]
        Operation["Download/Extract"]
        Release["Release Lock"]
        
        Thread1 --> Lock
        Thread2 --> Lock
        Lock --> Operation
        Operation --> Release
        Release --> Thread1
        Release --> Thread2
    end
```

The `temp_lock()` function creates a file lock for a specific resource path, ensuring only one process can download or extract a resource at a time.

Sources: [hanlp/utils/io_util.py:93-97](hanlp/utils/io_util.py:93-97), [hanlp/utils/io_util.py:344-354](hanlp/utils/io_util.py:344-354)

## Integration with Component System

```mermaid
flowchart TD
    subgraph "Resource Management Integration"
        Load["hanlp.load()"]
        ComponentUtil["component_util.load_from_meta_file()"]
        ResourceUtil["io_util.get_resource()"]
        Download["io_util.download()"]
        Uncompress["io_util.uncompress()"]
        Component["Component Instance"]
        
        Load --> ComponentUtil
        ComponentUtil --> ResourceUtil
        ResourceUtil --> Download
        Download --> Uncompress
        ResourceUtil --> Component
    end
```

This diagram shows how resource management integrates with the component system. When loading a component:

1. `hanlp.load()` calls `component_util.load_from_meta_file()`
2. That function resolves the resource using `io_util.get_resource()`
3. If needed, resources are downloaded and extracted
4. The component is instantiated using the prepared resources

Sources: [hanlp/utils/component_util.py:15-186](hanlp/utils/component_util.py:15-186), [hanlp/utils/io_util.py:284-358](hanlp/utils/io_util.py:284-358)

## Error Handling

HanLP's resource management includes robust error handling for common issues:

1. Network errors during download
2. Version incompatibilities
3. Missing dependencies
4. Corrupted archives

When errors occur, the system provides helpful messages including:
- Suggestions for resolving dependency issues
- Version compatibility information
- Command-line instructions for manual downloads
- Instructions for upgrading HanLP

Sources: [hanlp/utils/io_util.py:157-192](hanlp/utils/io_util.py:157-192), [hanlp/utils/component_util.py:125-186](hanlp/utils/component_util.py:125-186)

## Conclusion

HanLP's resource management system is a sophisticated infrastructure that handles the complexity of downloading, caching, and loading various resources required by NLP tasks. It provides a seamless experience by automatically managing resources while giving users control through environment variables and explicit paths when needed.

---

# Page: Multi-Task Learning

# Multi-Task Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/hanlp/pretrained/amr.md](docs/api/hanlp/pretrained/amr.md)
- [docs/api/hanlp/pretrained/constituency.md](docs/api/hanlp/pretrained/constituency.md)
- [docs/conf.py](docs/conf.py)
- [hanlp/common/dataset.py](hanlp/common/dataset.py)
- [hanlp/components/mtl/multi_task_learning.py](hanlp/components/mtl/multi_task_learning.py)
- [hanlp/components/mtl/tasks/srl/bio_srl.py](hanlp/components/mtl/tasks/srl/bio_srl.py)
- [hanlp/components/mtl/tasks/tok/tag_tok.py](hanlp/components/mtl/tasks/tok/tag_tok.py)
- [hanlp/components/parsers/constituency/crf_constituency_parser.py](hanlp/components/parsers/constituency/crf_constituency_parser.py)
- [hanlp/components/srl/span_bio/span_bio.py](hanlp/components/srl/span_bio/span_bio.py)
- [hanlp/components/srl/span_rank/span_rank.py](hanlp/components/srl/span_rank/span_rank.py)
- [hanlp/components/srl/span_rank/span_ranking_srl_model.py](hanlp/components/srl/span_rank/span_ranking_srl_model.py)
- [hanlp/components/tokenizers/transformer.py](hanlp/components/tokenizers/transformer.py)
- [hanlp/datasets/tokenization/loaders/txt.py](hanlp/datasets/tokenization/loaders/txt.py)
- [hanlp/layers/embeddings/contextual_word_embedding.py](hanlp/layers/embeddings/contextual_word_embedding.py)
- [hanlp/layers/transformers/encoder.py](hanlp/layers/transformers/encoder.py)
- [hanlp/layers/transformers/loader_tf.py](hanlp/layers/transformers/loader_tf.py)
- [hanlp/layers/transformers/pt_imports.py](hanlp/layers/transformers/pt_imports.py)
- [hanlp/layers/transformers/relative_transformer.py](hanlp/layers/transformers/relative_transformer.py)
- [hanlp/layers/transformers/resource.py](hanlp/layers/transformers/resource.py)
- [hanlp/layers/transformers/tf_imports.py](hanlp/layers/transformers/tf_imports.py)
- [hanlp/layers/transformers/utils.py](hanlp/layers/transformers/utils.py)
- [hanlp/metrics/accuracy.py](hanlp/metrics/accuracy.py)
- [hanlp/metrics/chunking/chunking_f1_tf.py](hanlp/metrics/chunking/chunking_f1_tf.py)
- [hanlp/pretrained/dep.py](hanlp/pretrained/dep.py)
- [hanlp/pretrained/mtl.py](hanlp/pretrained/mtl.py)
- [hanlp/transform/transformer_tokenizer.py](hanlp/transform/transformer_tokenizer.py)
- [hanlp/version.py](hanlp/version.py)
- [plugins/hanlp_demo/hanlp_demo/en/demo_tok.py](plugins/hanlp_demo/hanlp_demo/en/demo_tok.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_pos_dict.py](plugins/hanlp_demo/hanlp_demo/zh/demo_pos_dict.py)
- [plugins/hanlp_demo/hanlp_demo/zh/train_sota_bert_pku.py](plugins/hanlp_demo/hanlp_demo/zh/train_sota_bert_pku.py)
- [tests/test_mtl.py](tests/test_mtl.py)

</details>



This page documents HanLP's Multi-Task Learning (MTL) framework, which enables multiple NLP tasks to share the same contextual encoder while using task-specific decoders. For specific information about individual tasks like tokenization, part-of-speech tagging, or dependency parsing, see [Core Architecture](#2) and [Transformer-Based Components](#4).

## Introduction

The Multi-Task Learning component in HanLP allows for sharing a pre-trained transformer (like BERT, ELECTRA, XLM-R) across multiple NLP tasks. This approach has several benefits:

1. **Parameter Efficiency**: All tasks share the same encoder weights, reducing the overall model size compared to having separate models for each task.
2. **Knowledge Transfer**: Information learned for one task can benefit other related tasks.
3. **Single Pipeline**: Perform multiple analyses with a single model, reducing computational overhead and simplifying deployment.
4. **Improved Performance**: Cross-task knowledge sharing often leads to higher accuracy compared to single-task models.

The framework supports a variety of NLP tasks including tokenization, part-of-speech tagging, named entity recognition, dependency parsing, semantic dependency parsing, semantic role labeling, and constituency parsing.

Sources: [hanlp/components/mtl/multi_task_learning.py:93-113](). [hanlp/pretrained/mtl.py:1-45]().

## System Architecture

```mermaid
flowchart TD
    subgraph "MultiTaskLearning Framework"
        MTL["MultiTaskLearning Class"]
        MTModel["MultiTaskModel"]
        TaskInterface["Task Interface"]
        MTDataLoader["MultiTaskDataLoader"]
        
        MTL --> MTModel
        MTL --> MTDataLoader
        MTL --> TaskInterface
        
        MTModel --> Encoder["Shared Encoder\n(Transformer)"]
        MTModel --> ScalarMixes["Layer Attention\n(ScalarMix)"]
        MTModel --> Decoders["Task-specific Decoders"]
        
        MTDataLoader --> Sampling["Task Sampling Strategy"]
        
        TaskInterface --> TaskImplementations["Task Implementations\n(tok, pos, ner, srl, dep, sdp, con)"]
    end
    
    subgraph "External Components"
        DataSources["Data Sources"]
        Tokenizers["Transformer Tokenizers"]
        PretrainedModels["Pretrained Transformers"]
    end
    
    DataSources --> MTDataLoader
    Tokenizers --> TaskInterface
    PretrainedModels --> Encoder
```

The MTL architecture consists of several key components working together to enable efficient multi-task learning.

Sources: [hanlp/components/mtl/multi_task_learning.py:38-57](), [hanlp/components/mtl/multi_task_learning.py:93-113]().

### MultiTaskModel

The `MultiTaskModel` class serves as the core neural network architecture combining a shared encoder with task-specific decoders:

```mermaid
classDiagram
    class MultiTaskModel {
        +encoder: ContextualWordEmbeddingModule
        +scalar_mixes: ModuleDict
        +decoders: ModuleDict
        +use_raw_hidden_states: dict
        +forward()
    }
    
    class ContextualWordEmbeddingModule {
        +transformer: PreTrainedModel
        +average_subwords: bool
        +forward()
    }
    
    class TaskDecoder {
        <<interface>>
        +forward()
    }
    
    MultiTaskModel *-- ContextualWordEmbeddingModule: contains
    MultiTaskModel *-- "n" TaskDecoder: contains
    ContextualWordEmbeddingModule *-- PreTrainedModel: wraps
```

The `MultiTaskModel` houses:

1. **Shared Encoder**: A transformer-based contextual encoder that processes input text and produces contextualized representations
2. **Scalar Mixes**: Optional layer attention mechanisms that allow each task to focus on different transformer layers
3. **Task-specific Decoders**: A collection of decoders, each specialized for a particular NLP task

Each task can specify which layers of the transformer to use through scalar mixing, allowing different tasks to leverage different aspects of the encoder's representations.

Sources: [hanlp/components/mtl/multi_task_learning.py:38-57](), [hanlp/components/mtl/multi_task_learning.py:438-457]().

### MultiTaskDataLoader

The `MultiTaskDataLoader` manages the data flow for multiple tasks:

```mermaid
flowchart TD
    MTDataLoader["MultiTaskDataLoader"]
    TaskLoaders["Task-specific DataLoaders"]
    MTDataLoader --> TaskLoaders
    
    subgraph "Sampling Strategy"
        Sizes["Task Sizes"]
        Temp["Temperature τ"]
        Weights["Sampling Weights"]
        
        Sizes --> Weights
        Temp --> Weights
    end
    
    Weights --> MTDataLoader
    
    subgraph "Iterator Behavior"
        TrainingMode["Training Mode:\nSample tasks according to weights"]
        EvalMode["Evaluation Mode:\nProcess tasks sequentially"]
    end
    
    MTDataLoader --> TrainingMode
    MTDataLoader --> EvalMode
```

Key features:

1. **Task Sampling**: During training, tasks are sampled according to a distribution based on dataset sizes and a temperature parameter (τ)
2. **Temperature Control**: The τ parameter controls how balanced the sampling is:
   - Lower values prioritize smaller datasets
   - Higher values make sampling more proportional to dataset sizes

The sampling weights are calculated as:

```
weight(task) = (task_size/total_size)^τ / Z
```

where Z is a normalization factor ensuring weights sum to 1.

Sources: [hanlp/components/mtl/multi_task_learning.py:52-91]().

### Task Interface

Tasks in the MTL framework must implement the `Task` interface:

```mermaid
classDiagram
    class Task {
        <<interface>>
        +trn: Dataset
        +dev: Dataset 
        +tst: Dataset
        +dependencies: str
        +scalar_mix: ScalarMixBuilder
        +use_raw_hidden_states: bool
        +build_dataloader()
        +build_model()
        +build_criterion()
        +build_metric()
        +compute_loss()
        +decode_output()
        +update_metrics()
    }
    
    Task <|-- TokenizationTask
    Task <|-- POSTaggingTask
    Task <|-- NERTask
    Task <|-- DependencyParsingTask
    Task <|-- SemanticRoleLabeling
    Task <|-- ConstituencyParsingTask
    
    class TokenizationTask {
        +dict_force
        +dict_combine
    }
```

The task interface defines methods for:

1. **Data Handling**: Building dataloaders for training, development, and testing
2. **Model Components**: Creating task-specific models/decoders
3. **Training Logic**: Computing losses and updating metrics
4. **Inference**: Decoding model outputs into human-readable results

Sources: [hanlp/components/mtl/tasks/tok/tag_tok.py:36-186]().

## Task Dependency Resolution

Tasks in MTL can have dependencies on each other, which are resolved during decoding:

```mermaid
flowchart LR
    subgraph "Dependency Graph"
        direction LR
        Tokenization --> POS["Part-of-Speech Tagging"]
        Tokenization --> NER["Named Entity Recognition"]
        Tokenization --> SRL["Semantic Role Labeling"]
        Tokenization --> DEP["Dependency Parsing"]
        POS --> DEP
        Tokenization --> SDP["Semantic Dependency Parsing"]
        Tokenization --> CON["Constituency Parsing"]
    end
    
    subgraph "Topological Sorting"
        direction TB
        Level1["Level 1: Tokenization"]
        Level2["Level 2: POS, NER, SRL"]
        Level3["Level 3: DEP, SDP, CON"]
        
        Level1 --> Level2
        Level2 --> Level3
    end
```

The dependency resolution process:

1. Tasks declare their dependencies on other tasks
2. During prediction, tasks are executed in topological order
3. Output from prerequisite tasks is used as input for dependent tasks
4. Task grouping allows parallel execution of independent tasks

This ensures that, for example, dependency parsing has access to tokenization and POS tagging results when it runs.

Sources: [hanlp/components/mtl/multi_task_learning.py:458-568](), [hanlp/components/mtl/multi_task_learning.py:570-639]().

## Training and Optimization

The MTL framework employs specialized training and optimization techniques:

```mermaid
flowchart TD
    subgraph "MTL Optimization Strategy"
        Parameters["Parameter Groups"]
        Optimizers["Task Optimizers"]
        
        Parameters --> EncoderParams["Encoder Parameters\n(Transformer)"]
        Parameters --> DecoderParams["Decoder Parameters\n(Task-specific)"]
        
        EncoderParams --> SharedOptimizer["Shared Optimizer\n(AdamW + Linear Scheduler)"]
        DecoderParams --> Optimizers
        
        Optimizers --> SeparateOptimizers["Separate Optimizers\n(Task-specific)"]
        Optimizers --> SharedDecoderOptimizer["Shared Decoder Optimizer"]
    end
    
    subgraph "Training Loop"
        BatchSampling["Sample (task, batch)"]
        Forward["Forward Pass"]
        Loss["Compute Loss"]
        Backward["Backward Pass"]
        OptStep["Optimizer Step"]
        
        BatchSampling --> Forward
        Forward --> Loss
        Loss --> Backward
        Backward --> OptStep
        OptStep --> BatchSampling
    end
```

Key aspects of the training process:

1. **Parameter Grouping**: Different learning rates for encoder and decoders
2. **Optional Separate Optimizers**: Tasks can use custom optimizers
3. **Weight Decay Control**: No weight decay for bias and LayerNorm parameters
4. **Task Balancing**: Tasks are sampled based on dataset size and temperature
5. **Gradient Accumulation**: Support for larger effective batch sizes

Sources: [hanlp/components/mtl/multi_task_learning.py:208-263](), [hanlp/components/mtl/multi_task_learning.py:323-382]().

## Prediction and Inference

The prediction workflow:

```mermaid
flowchart TD
    subgraph "Prediction Process"
        Input["Text Input"]
        TaskResolution["Resolve Tasks and Dependencies"]
        FirstTask["Process First Task"]
        TaskGroups["Process Task Groups in Order"]
        Document["Output Document"]
        
        Input --> TaskResolution
        TaskResolution --> FirstTask
        FirstTask --> TaskGroups
        TaskGroups --> Document
    end
    
    subgraph "Document Structure"
        DocObj["Document Object"]
        TokensField["tokens: List[str]"]
        POSField["pos: List[str]"]
        NERField["ner: List[Tuple]"]
        DPField["dep: List[Tuple]"]
        
        DocObj --> TokensField
        DocObj --> POSField
        DocObj --> NERField
        DocObj --> DPField
    end
```

During prediction:

1. The system resolves which tasks to run based on user request and dependencies
2. Tasks are executed in topological order (respecting dependencies)
3. Results are collected in a `Document` object
4. The `Document` object contains fields corresponding to each task's output

Sources: [hanlp/components/mtl/multi_task_learning.py:458-568]().

## Available Pre-trained MTL Models

HanLP provides several pre-trained MTL models for different languages and task combinations:

| Model ID | Language | Encoder | Tasks | Description |
|----------|----------|---------|-------|-------------|
| `CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH` | Chinese | ELECTRA Small | tok, pos, ner, srl, dep (SD), sdp, con | Trained on closed-source Chinese corpus |
| `CLOSE_TOK_POS_NER_SRL_UDEP_SDP_CON_ELECTRA_SMALL_ZH` | Chinese | ELECTRA Small | tok, pos, ner, srl, dep (UD), sdp, con | Trained with Universal Dependencies |
| `CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_BASE_ZH` | Chinese | ELECTRA Base | tok, pos, ner, srl, dep, sdp, con | Larger model trained on closed-source Chinese corpus |
| `UD_ONTONOTES_TOK_POS_LEM_FEA_NER_SRL_DEP_SDP_CON_MMINILMV2L6` | Multilingual | mMiniLMv2 L6 | tok, pos, lem, fea, ner, srl, dep, sdp, con | Supports 130 languages, trained on UD 2.10 and OntoNotes5 |
| `UD_ONTONOTES_TOK_POS_LEM_FEA_NER_SRL_DEP_SDP_CON_XLMR_BASE` | Multilingual | XLM-R Base | tok, pos, lem, fea, ner, srl, dep, sdp, con | Higher accuracy multilingual model |

These models can be loaded using:

```python
import hanlp
mtl = hanlp.load(hanlp.pretrained.mtl.CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH)
```

Sources: [hanlp/pretrained/mtl.py:1-45](), [tests/test_mtl.py:1-112]().

## Advanced Features

### Scalar Mix for Layer Selection

```mermaid
flowchart LR
    subgraph "Layer Selection with Scalar Mix"
        Trans["Transformer Layers\n0, 1, 2, ..., L"]
        Weights["Learnable Weights\nw0, w1, w2, ..., wL"]
        Mixed["Task-specific Mixed Representation"]
        
        Trans --> |"Layer representations\nh0, h1, h2, ..., hL"| WeightCalc
        Weights --> WeightCalc["Weight Calculation\nSoftmax(w) = α"]
        WeightCalc --> |"α0, α1, α2, ..., αL"| WeightedSum
        Trans --> |"Layer representations\nh0, h1, h2, ..., hL"| WeightedSum["Weighted Sum\n∑αi·hi"]
        WeightedSum --> Mixed
    end
```

Each task can use scalar mixing to create optimal representations from different transformer layers:

1. **Layer Selection**: Each task can focus on specific transformer layers
2. **Learnable Weights**: The importance of each layer is learned during training
3. **Adaptive Representations**: Different linguistic tasks can leverage different levels of abstraction

Sources: [hanlp/layers/scalar_mix.py](), [hanlp/components/mtl/multi_task_learning.py:448-456]().

### Dictionary Integration

Tasks like tokenization and NER can integrate external dictionaries:

```mermaid
flowchart TD
    subgraph "Dictionary Integration"
        TextInput["Input Text"]
        
        subgraph "Dictionary Types"
            DictForce["dict_force\n(Higher Priority)"]
            DictCombine["dict_combine\n(Lower Priority)"]
        end
        
        TextInput --> TokenizationProcess
        
        subgraph "Tokenization Process"
            DictForce --> LPM["Longest Prefix Matching"]
            LPM --> |"Split into segments"| ModelSplit["Model Processes\nNon-dictionary Segments"]
            ModelSplit --> |"Token Candidates"| DictCombine
            DictCombine --> |"Combine Tokens"| FinalTokens["Final Tokens"]
        end
    end
```

This provides two levels of dictionary integration:

1. **Force Dictionary (High Priority)**: Applied before model processing, can override model behavior
2. **Combine Dictionary (Low Priority)**: Applied after model processing, combines model outputs

Sources: [hanlp/components/tokenizers/transformer.py:21-45](), [hanlp/components/mtl/tasks/tok/tag_tok.py:92-97]().

## Usage Examples

Basic usage for analyzing Chinese text:

```python
import hanlp
mtl = hanlp.load(hanlp.pretrained.mtl.CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH)
doc = mtl("2021年HanLPv2.1带来最先进的多语种NLP技术。")
print(doc)
```

Selecting specific tasks:

```python
# Run only tokenization and POS tagging
doc = mtl("商品和服务", tasks=['tok/fine', 'pos/ctb'])

# Skip specific tasks (useful for pre-tokenized input)
pre_tokenized = [["商品和服务", '一个', '词'], ["研究", "生命"]]
doc = mtl(pre_tokenized, skip_tasks='tok*')
```

Adding custom dictionaries for tokenization:

```python
mtl['tok/fine'].dict_force = {'用户ID'}  # Force dictionary
mtl['tok/fine'].dict_combine = {'先去'}  # Combine dictionary
```

Sources: [tests/test_mtl.py:14-40](), [tests/test_mtl.py:85-108]().

## Conclusion

HanLP's Multi-Task Learning framework provides an efficient way to perform multiple NLP tasks using a shared encoder. The architecture allows for knowledge sharing between tasks, parameter efficiency, and simplified deployment. Users can choose from various pre-trained models or train their own for specific domains and languages.

Sources: [hanlp/components/mtl/multi_task_learning.py:93-113]().

---

# Page: MTL Architecture

# MTL Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hanlp/common/dataset.py](hanlp/common/dataset.py)
- [hanlp/components/mtl/multi_task_learning.py](hanlp/components/mtl/multi_task_learning.py)
- [hanlp/layers/embeddings/contextual_word_embedding.py](hanlp/layers/embeddings/contextual_word_embedding.py)
- [hanlp/layers/transformers/encoder.py](hanlp/layers/transformers/encoder.py)
- [hanlp/layers/transformers/loader_tf.py](hanlp/layers/transformers/loader_tf.py)
- [hanlp/layers/transformers/pt_imports.py](hanlp/layers/transformers/pt_imports.py)
- [hanlp/layers/transformers/resource.py](hanlp/layers/transformers/resource.py)
- [hanlp/layers/transformers/tf_imports.py](hanlp/layers/transformers/tf_imports.py)
- [hanlp/layers/transformers/utils.py](hanlp/layers/transformers/utils.py)
- [hanlp/metrics/accuracy.py](hanlp/metrics/accuracy.py)
- [hanlp/metrics/chunking/chunking_f1_tf.py](hanlp/metrics/chunking/chunking_f1_tf.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_pos_dict.py](plugins/hanlp_demo/hanlp_demo/zh/demo_pos_dict.py)

</details>



This document describes the Multi-Task Learning (MTL) architecture in HanLP, which enables sharing neural representations across multiple NLP tasks. The architecture allows a single model to perform multiple tasks simultaneously with improved efficiency and accuracy compared to single-task models.

For information about available pre-trained MTL models, see [Pre-trained MTL Models](#3.2).

## Overview

HanLP's MTL architecture is built on the principle of shared representation learning. It follows the design described in papers by Clark et al. (2019) and He & Choi (2021), with additional scalar mix techniques from Kondratyuk & Straka (2019) that allow each task to attend to any subset of encoder layers.

The core idea is to share a common encoder (typically a transformer) across multiple task-specific decoders, enabling the model to:

1. Learn a unified representation beneficial for all tasks
2. Transfer knowledge between related tasks
3. Reduce the total number of parameters
4. Handle task dependencies and execution order automatically

## Core Architecture

The MTL system consists of several key components that work together:

```mermaid
classDiagram
    class MultiTaskLearning {
        +tasks: Dict[str, Task]
        +build_model()
        +fit()
        +predict()
        +resolve_tasks()
    }
    
    class MultiTaskModel {
        +encoder: ContextualWordEmbeddingModule
        +scalar_mixes: ModuleDict
        +decoders: ModuleDict
        +use_raw_hidden_states: dict
    }
    
    class Task {
        <<interface>>
        +dependencies
        +build_model()
        +decode_output()
        +compute_loss()
        +update_metrics()
    }
    
    class MultiTaskDataLoader {
        +dataloaders: Dict[str, DataLoader]
        +tau: float
        +sampling_weights
    }
    
    MultiTaskLearning *-- MultiTaskModel : builds
    MultiTaskLearning *-- "many" Task : manages
    MultiTaskLearning *-- MultiTaskDataLoader : uses
    MultiTaskModel *-- "1" ContextualWordEmbeddingModule : encoder
    MultiTaskModel *-- "many" "Task-specific decoders" : decoders
    MultiTaskModel *-- "many" ScalarMixWithDropout : scalar_mixes
```

Sources: [hanlp/components/mtl/multi_task_learning.py:38-49](), [hanlp/components/mtl/multi_task_learning.py:93-106]()

### MultiTaskModel

`MultiTaskModel` is a PyTorch module that contains:

1. **Encoder**: A transformer-based encoder (specifically a `ContextualWordEmbeddingModule`) that processes input text and generates contextual representations
2. **Scalar Mixes**: Optional layer-wise attention mechanism that allows each task to focus on different layers of the transformer 
3. **Decoders**: Task-specific decoders that transform the shared representations into task-specific outputs
4. **Configuration**: Settings for each task, such as whether to use raw hidden states

This design centralizes the most computation-intensive part (the encoder) while allowing task-specific optimizations in the decoders.

Sources: [hanlp/components/mtl/multi_task_learning.py:38-49]()

### MultiTaskDataLoader

`MultiTaskDataLoader` manages the loading and batching of data for multiple tasks:

```mermaid
graph TD
    subgraph "MultiTaskDataLoader"
        MTDLManager["MultiTaskDataLoader"]
        SamplingStrategy["Task Sampling Strategy"]
        MTDLManager --> SamplingStrategy
    end
    
    subgraph "Task-Specific DataLoaders"
        TaskLoader1["Task1 DataLoader"]
        TaskLoader2["Task2 DataLoader"] 
        TaskLoader3["Task3 DataLoader"]
    end
    
    MTDLManager --> TaskLoader1
    MTDLManager --> TaskLoader2
    MTDLManager --> TaskLoader3
    
    SamplingStrategy -- "Training Mode (weighted sampling)" --> TaskBatches1["Randomly sampled batches based on weights"]
    SamplingStrategy -- "Evaluation Mode (sequential)" --> TaskBatches2["Task1 batches → Task2 batches → Task3 batches"]
```

Key features:
- **Temperature-based sampling**: Uses a temperature parameter tau (τ) to control the sampling distribution
- **Training mode**: Samples tasks based on weighted probabilities to handle imbalanced datasets
- **Evaluation mode**: Processes tasks sequentially for deterministic evaluation
- **Flexible batch sizes**: Different tasks can have different batch sizes

Sources: [hanlp/components/mtl/multi_task_learning.py:52-90]()

### Task Interface

Tasks in the MTL framework implement a common interface with several important methods:

| Method | Purpose |
|--------|---------|
| `build_model()` | Creates the task-specific decoder |
| `decode_output()` | Converts model outputs to predictions |
| `compute_loss()` | Calculates loss for training |
| `update_metrics()` | Updates evaluation metrics |
| `build_criterion()` | Creates the loss function |
| `build_metric()` | Creates the evaluation metric |
| `build_dataloader()` | Creates the task-specific dataloader |

Each task also specifies its dependencies, which the MTL framework uses to determine execution order.

Sources: [hanlp/components/mtl/multi_task_learning.py:95-98]()

### MultiTaskLearning

The `MultiTaskLearning` class is the central component that manages the entire MTL pipeline:

```mermaid
graph TD
    subgraph "MultiTaskLearning Component"
        MTL["MultiTaskLearning"]
        MTL --> BuildModel["build_model()"]
        MTL --> BuildDataLoader["build_dataloader()"]
        MTL --> Training["fit()"]
        MTL --> Inference["predict()"]
        MTL --> TaskDependencies["resolve_tasks()"]
    end
    
    BuildModel --> Model["MultiTaskModel"]
    BuildDataLoader --> DataLoader["MultiTaskDataLoader"]
    
    Training --> FitDataloader["fit_dataloader()"]
    Training --> EvaluateDataloader["evaluate_dataloader()"]
    
    Inference --> FeedBatch["feed_batch()"]
    Inference --> Encode["_encode()"]
    Inference --> DecodeOutput["decode_output()"]
    
    TaskDependencies --> ResolveTaskName["_resolve_task_name()"]
    TaskDependencies --> TopologicalSort["Task topological ordering"]
```

This component:
- Builds and initializes the model architecture
- Manages task dependencies and execution order
- Coordinates training, evaluation, and inference
- Handles resource management and optimization

Sources: [hanlp/components/mtl/multi_task_learning.py:93-777]()

## Data Flow

Understanding the data flow through the MTL system is essential to grasp how it operates:

```mermaid
sequenceDiagram
    participant Input as Input Text
    participant Tokenizer as Transformer Tokenizer
    participant Encoder as Shared Encoder
    participant ScalarMix as Task-specific Scalar Mix
    participant Decoder as Task-specific Decoder
    participant Doc as Document
    
    Input ->> Tokenizer: Raw text
    Tokenizer ->> Encoder: input_ids, attention_mask
    Encoder ->> ScalarMix: Layer-wise hidden states
    ScalarMix ->> Decoder: Task-optimized representation
    Decoder ->> Doc: Task-specific predictions
    
    Note over Encoder,ScalarMix: Shared across all tasks
    Note over Decoder,Doc: Specific to each task
```

### Training Flow

During training, the process works as follows:

1. `MultiTaskDataLoader` samples a task based on the temperature-adjusted task weights
2. `MultiTaskLearning.fit_dataloader()` processes a batch for the selected task
3. The input is encoded by the shared encoder
4. The task-specific scalar mix (if enabled) attends to relevant layers
5. The task-specific decoder processes the representation
6. Loss is calculated and gradients are backpropagated
7. Metrics are updated (if evaluation during training is enabled)

### Inference Flow

During inference, the process follows these steps:

1. The input text is processed into a format suitable for the transformer
2. Tasks are executed in topological order based on their dependencies
3. Each task adds its outputs to a `Document` object
4. The document is returned with all task outputs properly formatted

Sources: [hanlp/components/mtl/multi_task_learning.py:459-568]()

## Task Dependencies and Execution Order

The MTL architecture handles task dependencies through a dependency graph:

```mermaid
graph TD
    subgraph "Example Task Dependencies"
        Tok["Tokenization"] --> POS["POS Tagging"]
        Tok --> NER["Named Entity Recognition"]
        POS --> DEP["Dependency Parsing"]
        POS --> SDP["Semantic Dependency Parsing"]
        NER --> SRL["Semantic Role Labeling"]
        DEP --> CON["Constituency Parsing"]
    end
    
    subgraph "Dependency Resolution"
        DG["Dependency Graph"] --> TS["Topological Sort"]
        TS --> Tasks["Execution Groups"]
    end
    
    Tasks -- "Group 1" --> G1["Tokenization"]
    Tasks -- "Group 2" --> G2["POS, NER"]
    Tasks -- "Group 3" --> G3["DEP, SDP, SRL"]
    Tasks -- "Group 4" --> G4["CON"]
```

The process works as follows:

1. Each task specifies its dependencies through the `dependencies` attribute
2. `MultiTaskLearning` builds a dependency graph during initialization
3. The graph is topologically sorted to determine the execution order
4. Tasks without dependencies on each other can be executed in parallel (within the same group)
5. During inference, tasks are executed group by group in the correct order

Sources: [hanlp/components/mtl/multi_task_learning.py:570-591]()

## Layer-wise Attention with Scalar Mix

One of the key features of HanLP's MTL architecture is the scalar mix mechanism:

```mermaid
graph TD
    subgraph "Layer-wise Attention"
        L1["Layer 1 Hidden States"]
        L2["Layer 2 Hidden States"]
        L3["Layer 3 Hidden States"]
        LN["Layer N Hidden States"]
        
        L1 --> W1["Weight 1"]
        L2 --> W2["Weight 2"]
        L3 --> W3["Weight 3"]
        LN --> WN["Weight N"]
        
        W1 --> Sum["Weighted Sum"]
        W2 --> Sum
        W3 --> Sum
        WN --> Sum
        
        Sum --> TaskRepresentation["Task-Optimized Representation"]
    end
```

This mechanism:
- Allows each task to attend to different layers of the transformer
- Uses learnable parameters to determine the importance of each layer
- Helps tasks focus on the most relevant language features
- Can include dropout for regularization

The scalar mix is applied in the `_encode` method of `MultiTaskLearning`:

```python
if task_name in model.scalar_mixes:
    scalar_mix = model.scalar_mixes[task_name]
    h = scalar_mix(hidden_states)
else:
    if model.scalar_mixes:  # If any task enables scalar_mix, hidden_states will be a 4d tensor
        hidden_states = hidden_states[-1, :, :, :]
    h = hidden_states
```

Sources: [hanlp/components/mtl/multi_task_learning.py:695-720](), [hanlp/layers/transformers/encoder.py:92-95]()

## Optimization Strategy

The MTL architecture implements a sophisticated optimization strategy:

1. **Separate optimization for encoder and decoders**:
   - The encoder (transformer) typically uses a smaller learning rate
   - Different decoders can have task-specific learning rates

2. **Task-specific optimizers**:
   - Tasks can specify `separate_optimizer=True` to use a custom optimizer
   - Default optimizer is AdamW with weight decay

3. **Parameter grouping**:
   - Parameters are grouped by:
     - Encoder vs. decoder
     - Parameters that should have weight decay vs. those that shouldn't
   - Learning rates are specified per group

4. **Gradient handling**:
   - Optional gradient accumulation for larger effective batch sizes
   - Optional gradient clipping (globally or separate for encoder/decoders)

Sources: [hanlp/components/mtl/multi_task_learning.py:208-263]()

## Implementation Details

### Transformer Encoder

The shared encoder is typically a pre-trained transformer model wrapped in a `ContextualWordEmbeddingModule`:

```python
encoder: ContextualWordEmbedding = self.config.encoder
transformer_module = encoder.module(training=training)
```

Key features:
- Supports various transformer models (BERT, RoBERTa, ELECTRA, etc.)
- Handles subword tokenization and alignment with word tokens
- Can average subword representations for word-level tasks
- Supports sliding window approach for long sequences

Sources: [hanlp/layers/embeddings/contextual_word_embedding.py:17-75](), [hanlp/layers/transformers/encoder.py:18-130]()

### Padding and Batching

The system efficiently handles sequences of varying lengths:

- `PadSequenceDataLoader` automatically pads sequences to the maximum length in a batch
- Padding values are intelligently determined based on field names and vocabularies
- Fields with common suffixes (`_id`, `_count`, `_offset`, etc.) are detected and padded appropriately
- Masking is used to ignore padded positions during computation

Sources: [hanlp/common/dataset.py:354-511]()

## Usage Example

Here's a simplified example of creating and using a multi-task model:

```python
# Create tasks
tokenizer = TaggingTokenization(...)
pos_tagger = TransformerTagging(...)
ner = TransformerNamedEntityRecognizer(...)

# Set up dependencies (pos depends on tokenization, ner depends on pos)
pos_tagger.dependencies = ['tok']
ner.dependencies = ['pos']

# Create MTL component
mtl = MultiTaskLearning(
    encoder=ContextualWordEmbedding(...),
    tok=tokenizer,
    pos=pos_tagger,
    ner=ner
)

# Train the model
mtl.fit(save_dir='my_model')

# Make predictions (all tasks)
doc = mtl("HanLP is an advanced NLP toolkit.")
print(doc['tok'])  # Tokenization results
print(doc['pos'])  # POS tagging results
print(doc['ner'])  # NER results

# Make predictions (specific tasks)
doc = mtl("HanLP is an advanced NLP toolkit.", tasks=['ner'])
print(doc['ner'])  # Only perform NER (and its dependencies)
```

Sources: [plugins/hanlp_demo/hanlp_demo/zh/demo_pos_dict.py:4-19]()

## Summary

HanLP's MTL architecture provides a powerful framework for combining multiple NLP tasks into a single model with shared representations. Key advantages include:

1. **Efficient parameter sharing** through a common encoder
2. **Knowledge transfer** between related tasks
3. **Flexible task configuration** with customizable decoders and hyperparameters
4. **Automatic dependency handling** ensuring correct execution order
5. **Layer-wise attention** allowing tasks to focus on relevant linguistic information
6. **Task-specific optimization** for better performance

Through careful design of the data flow, task dependencies, and optimization strategies, the architecture achieves both high performance and practical usability for a wide range of NLP applications.

---

# Page: Pre-trained MTL Models

# Pre-trained MTL Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/hanlp/pretrained/amr.md](docs/api/hanlp/pretrained/amr.md)
- [docs/api/hanlp/pretrained/constituency.md](docs/api/hanlp/pretrained/constituency.md)
- [docs/conf.py](docs/conf.py)
- [hanlp/components/mtl/tasks/tok/tag_tok.py](hanlp/components/mtl/tasks/tok/tag_tok.py)
- [hanlp/pretrained/dep.py](hanlp/pretrained/dep.py)
- [hanlp/pretrained/mtl.py](hanlp/pretrained/mtl.py)
- [plugins/hanlp_demo/hanlp_demo/en/demo_tok.py](plugins/hanlp_demo/hanlp_demo/en/demo_tok.py)
- [plugins/hanlp_demo/hanlp_demo/zh/train_sota_bert_pku.py](plugins/hanlp_demo/hanlp_demo/zh/train_sota_bert_pku.py)

</details>



This page documents the pre-trained Multi-Task Learning (MTL) models available in HanLP. These models provide a unified approach to multiple NLP tasks through shared representations, offering better performance and efficiency compared to using separate models for each task. For information about the architecture behind these models, see [MTL Architecture](#3.1).

## Overview of HanLP MTL Models

The pre-trained MTL models in HanLP are transformer-based models that can handle multiple NLP tasks simultaneously through a shared encoder with task-specific decoders. Instead of using separate models for tasks like tokenization, part-of-speech tagging, and named entity recognition, an MTL model processes all these tasks in a single forward pass, saving both computational resources and leveraging the knowledge shared between related tasks.

```mermaid
graph TD
    subgraph "MTL Model Architecture"
        Input["Input Text"] --> Encoder["Shared Transformer Encoder"]
        Encoder --> Hidden["Contextualized Representations"]
        Hidden --> TOK["Tokenization Decoder"]
        Hidden --> POS["POS Tagging Decoder"]
        Hidden --> NER["NER Decoder"]
        Hidden --> DEP["Dependency Parsing Decoder"]
        Hidden --> SDP["Semantic Dep. Parsing Decoder"]
        Hidden --> SRL["Semantic Role Labeling Decoder"]
        Hidden --> CON["Constituency Parsing Decoder"]
        TOK --> Document["Document with Annotations"]
        POS --> Document
        NER --> Document
        DEP --> Document
        SDP --> Document
        SRL --> Document
        CON --> Document
    end
```

Sources: [hanlp/pretrained/mtl.py](), [docs/api/hanlp/pretrained/amr.md]()

## Available Pre-trained MTL Models

HanLP offers various pre-trained MTL models for different languages and with different capabilities. These models are defined in the `hanlp.pretrained.mtl` module.

### Chinese Models

HanLP provides several Chinese MTL models, categorized as "open" (trained on open-source data) and "close" (trained on proprietary data):

#### Open-source Chinese Models

| Model Identifier | Base Model | Tasks | Size |
|-----------------|------------|-------|------|
| `OPEN_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH` | ELECTRA Small | tok, pos, ner, srl, dep, sdp, con | Small |
| `OPEN_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_BASE_ZH` | ELECTRA Base | tok, pos, ner, srl, dep, sdp, con | Base |

#### Proprietary Chinese Models

| Model Identifier | Base Model | Tasks | Size |
|-----------------|------------|-------|------|
| `CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH` | ELECTRA Small | tok, pos, ner, srl, dep (SD), sdp, con | Small |
| `CLOSE_TOK_POS_NER_SRL_UDEP_SDP_CON_ELECTRA_SMALL_ZH` | ELECTRA Small | tok, pos, ner, srl, dep (UD), sdp, con | Small |
| `CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_BASE_ZH` | ELECTRA Base | tok, pos, ner, srl, dep, sdp, con | Base |
| `CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ERNIE_GRAM_ZH` | ERNIE | tok, pos, ner, srl, dep, sdp, con | Base |

### Multilingual Models

HanLP also provides multilingual MTL models that support multiple languages:

| Model Identifier | Base Model | Tasks | Languages | Size |
|-----------------|------------|-------|-----------|------|
| `UD_ONTONOTES_TOK_POS_LEM_FEA_NER_SRL_DEP_SDP_CON_MMINILMV2L6` | mMiniLMv2 L6 | tok, pos, lem, fea, ner, srl, dep, sdp, con | 130 languages | Small |
| `UD_ONTONOTES_TOK_POS_LEM_FEA_NER_SRL_DEP_SDP_CON_MMINILMV2L12` | mMiniLMv2 L12 | tok, pos, lem, fea, ner, srl, dep, sdp, con | 130 languages | Base |
| `UD_ONTONOTES_TOK_POS_LEM_FEA_NER_SRL_DEP_SDP_CON_XLMR_BASE` | XLM-R | tok, pos, lem, fea, ner, srl, dep, sdp, con | 130 languages | Base |

### Japanese Models

There's also a dedicated model for Japanese:

| Model Identifier | Base Model | Tasks |
|-----------------|------------|-------|
| `NPCMJ_UD_KYOTO_TOK_POS_CON_BERT_BASE_CHAR_JA` | BERT Base | tok, pos, ner, dep, con, srl |

Sources: [hanlp/pretrained/mtl.py:6-43]()

## Model Performance

The pre-trained MTL models in HanLP achieve strong performance across multiple tasks. For example, the `CLOSE_TOK_POS_NER_SRL_UDEP_SDP_CON_ELECTRA_SMALL_ZH` model shows the following performance metrics:

- Constituency Parsing (con): UCM: 39.33%, LCM: 35.69%, UF: 90.26%, LF: 87.57%
- Dependency Parsing (dep): UAS: 86.80%, LAS: 82.82%
- Named Entity Recognition (ner/msra): P: 95.45%, R: 96.65%, F1: 96.05%
- Part-of-Speech Tagging (pos/ctb): Accuracy: 96.57%
- Semantic Dependency Parsing (sdp): UF: 85.55%, LF: 73.67%
- Semantic Role Labeling (srl): P: 75.71%, R: 74.25%, F1: 74.97%
- Tokenization (tok/fine): P: 97.44%, R: 97.32%, F1: 97.38%

Similarly, the multilingual models like `UD_ONTONOTES_TOK_POS_LEM_FEA_NER_SRL_DEP_SDP_CON_MMINILMV2L6` support 130 languages with competitive performance across all tasks.

Sources: [hanlp/pretrained/mtl.py:12-16](), [hanlp/pretrained/mtl.py:24-26]()

## Tasks Supported by MTL Models

The MTL models in HanLP can handle multiple NLP tasks simultaneously:

```mermaid
graph LR
    subgraph "Multi-Task Learning Pipeline"
        Text["Raw Text"] --> MTLModel["MTL Model"]
        MTLModel --> Tokens["Tokenization (tok)"]
        MTLModel --> POS["Part-of-Speech Tagging (pos)"]
        MTLModel --> NER["Named Entity Recognition (ner)"]
        MTLModel --> SRL["Semantic Role Labeling (srl)"]
        MTLModel --> DEP["Dependency Parsing (dep)"]
        MTLModel --> SDP["Semantic Dependency Parsing (sdp)"]
        MTLModel --> CON["Constituency Parsing (con)"]
        MTLModel --> LEM["Lemmatization (lem, in multilingual models)"]
        MTLModel --> FEA["Morphological Features (fea, in multilingual models)"]
        
        Tokens --> Document["HanLP Document"]
        POS --> Document
        NER --> Document
        SRL --> Document
        DEP --> Document
        SDP --> Document
        CON --> Document
        LEM --> Document
        FEA --> Document
    end
```

Sources: [hanlp/pretrained/mtl.py:6-43](), [hanlp/components/mtl/tasks/tok/tag_tok.py:36-87]()

## Loading and Using MTL Models

Pre-trained MTL models can be loaded using the `hanlp.load()` function by passing the model identifier:

```python
import hanlp

# Load a multilingual MTL model
mtl = hanlp.load(hanlp.pretrained.mtl.UD_ONTONOTES_TOK_POS_LEM_FEA_NER_SRL_DEP_SDP_CON_MMINILMV2L6)

# Process a sentence
doc = mtl("HanLP provides state-of-the-art multilingual NLP techniques.")

# Access different annotations
tokens = doc["tok"]
pos_tags = doc["pos"]
entities = doc["ner"]
dependencies = doc["dep"]
semantic_dependencies = doc["sdp"]
semantic_roles = doc["srl"]
constituency_tree = doc["con"]
```

For Chinese text processing, you can use one of the Chinese-specific models:

```python
# Load a Chinese MTL model
mtl_zh = hanlp.load(hanlp.pretrained.mtl.CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH)

# Process a Chinese sentence
doc = mtl_zh("汉语处理研究实验室提供先进的自然语言处理技术。")

# Access tokenization results
tokens = doc["tok"]
```

Sources: [hanlp/pretrained/mtl.py:6-43](), [docs/api/hanlp/pretrained/constituency.md:28-53]()

## Model Structure and Implementation

Internally, the MTL models in HanLP consist of:

1. A shared transformer encoder that generates contextualized representations
2. Task-specific decoders that convert these representations into task-specific outputs
3. A document aggregation mechanism that combines all outputs into a unified `Document` object

```mermaid
classDiagram
    class MultiTaskLearning {
        +tasks
        +build_model()
        +decode_output()
        +predict()
    }
    
    class MTLModel {
        +encoder
        +scalar_mixes
        +decoders
    }
    
    class Task {
        <<interface>>
        +build_model()
        +decode_output()
    }
    
    class Document {
        +Dictionary~string, any~
        +to_dict()
        +to_json()
        +to_conll()
        +to_pretty()
    }
    
    class TaggingTokenization {
        +build_dataloader()
        +compute_loss()
        +decode_output()
    }
    
    MultiTaskLearning *-- MTLModel : contains
    MultiTaskLearning *-- "many" Task : manages
    Task <|-- TaggingTokenization : implements
    MultiTaskLearning --> Document : produces
```

The design allows for efficient execution of multiple NLP tasks in a single forward pass through the model, with shared representations improving the performance of individual tasks through knowledge transfer.

Sources: [hanlp/components/mtl/tasks/tok/tag_tok.py:36-185]()

## Resource Management

HanLP handles the downloading and caching of pre-trained MTL models automatically. When you load a model for the first time, it downloads the required files from the HanLP server and caches them locally for future use. 

```mermaid
graph TD
    subgraph "Model Loading Process"
        load["hanlp.load(MTL_MODEL_ID)"] --> ComponentUtil["Component Utility"]
        ComponentUtil --> PretrainedURLs["Pretrained Model URLs"]
        PretrainedURLs --> Download["Download if not cached"]
        Download --> Cache["Local Resource Cache"]
        Cache --> LoadModel["Load Model into Memory"]
        LoadModel --> MTLInstance["MTL Model Instance"]
    end
```

The model URLs are defined in the `hanlp/pretrained/mtl.py` file and accessed through constants like `OPEN_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH`. The actual downloading is handled by the resource management system, which is documented in [Resource Management](#2.3).

Sources: [hanlp/pretrained/mtl.py:4-45]()

## Model Selection Guide

When choosing an MTL model, consider the following factors:

1. **Language support**: Select a model that supports your target language(s).
2. **Task requirements**: Ensure the model covers all the NLP tasks you need.
3. **Model size**: Smaller models are faster but may be less accurate; larger models are more accurate but require more computational resources.
4. **Data sources**: "Open" models are trained on open-source data, while "close" models use proprietary data and may offer better performance.

For Chinese processing, the ERNIE-based model (`CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ERNIE_GRAM_ZH`) generally offers the best performance, followed by ELECTRA Base models. For multilingual processing, the XLM-R-based model (`UD_ONTONOTES_TOK_POS_LEM_FEA_NER_SRL_DEP_SDP_CON_XLMR_BASE`) typically provides the strongest results across languages, while the mMiniLMv2-based models offer a good balance of performance and efficiency.

Sources: [hanlp/pretrained/mtl.py:6-38]()

## Relationship to Other HanLP Components

The pre-trained MTL models are a key part of the HanLP ecosystem, offering a unified approach to multiple NLP tasks. They build upon the Component system (see [Component System](#2.1)) and use the Document data structure (see [Document Model](#2.2)) to store and manipulate NLP annotations.

While MTL models provide an efficient way to handle multiple tasks, HanLP also offers task-specific models for cases where you only need a single capability, such as dependency parsing (see [Task-Specific Models](#5.2)). These specialized models may be more efficient when you don't need the full suite of NLP capabilities.

Sources: [hanlp/pretrained/dep.py:6-18](), [hanlp/pretrained/mtl.py:6-43]()

---

# Page: Transformer-Based Components

# Transformer-Based Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hanlp/components/mtl/tasks/srl/bio_srl.py](hanlp/components/mtl/tasks/srl/bio_srl.py)
- [hanlp/components/parsers/conll.py](hanlp/components/parsers/conll.py)
- [hanlp/components/parsers/constituency/crf_constituency_parser.py](hanlp/components/parsers/constituency/crf_constituency_parser.py)
- [hanlp/components/srl/span_bio/span_bio.py](hanlp/components/srl/span_bio/span_bio.py)
- [hanlp/components/srl/span_rank/span_rank.py](hanlp/components/srl/span_rank/span_rank.py)
- [hanlp/components/srl/span_rank/span_ranking_srl_model.py](hanlp/components/srl/span_rank/span_ranking_srl_model.py)
- [hanlp/components/taggers/tagger.py](hanlp/components/taggers/tagger.py)
- [hanlp/components/taggers/transformers/transformer_tagger.py](hanlp/components/taggers/transformers/transformer_tagger.py)
- [hanlp/components/tokenizers/transformer.py](hanlp/components/tokenizers/transformer.py)
- [hanlp/datasets/tokenization/loaders/txt.py](hanlp/datasets/tokenization/loaders/txt.py)
- [hanlp/layers/embeddings/char_rnn.py](hanlp/layers/embeddings/char_rnn.py)
- [hanlp/layers/transformers/__init__.py](hanlp/layers/transformers/__init__.py)
- [hanlp/layers/transformers/relative_transformer.py](hanlp/layers/transformers/relative_transformer.py)
- [hanlp/metrics/chunking/sequence_labeling.py](hanlp/metrics/chunking/sequence_labeling.py)
- [hanlp/transform/transformer_tokenizer.py](hanlp/transform/transformer_tokenizer.py)
- [hanlp/version.py](hanlp/version.py)
- [tests/test_mtl.py](tests/test_mtl.py)

</details>



This page documents the transformer-based components in HanLP, which provide state-of-the-art NLP capabilities powered by transformer architectures like BERT, RoBERTa, XLM-R, and others. These components form the backbone of HanLP's modern NLP capabilities and support multiple tasks including tokenization, tagging, named entity recognition, and classification. For information about multi-task learning specifically, see [Multi-Task Learning](#3).

## Architecture Overview

Transformer-based components in HanLP extend the base `Component` system and specifically build upon the PyTorch component infrastructure. They leverage pre-trained transformer models from libraries like Hugging Face Transformers while providing task-specific adaptations and fine-tuning capabilities.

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
    
    class TransformerComponent {
        +transformer_tokenizer
        +build_transformer()
        +fit()
        +build_optimizer_scheduler_with_transformer()
    }
    
    class TransformerTagger {
        +tokenizer_transform
        +feed_batch()
        +decode_output()
    }
    
    class TransformerClassifier {
        +build_dataloader()
        +predict()
    }
    
    class TransformerNamedEntityRecognizer {
        +dict_whitelist
        +dict_blacklist
        +tag_to_span()
    }
    
    class TransformerTaggingTokenizer {
        +dict_force
        +dict_combine
        +spans_to_tokens()
    }
    
    Component <|-- TorchComponent
    TorchComponent <|-- TransformerComponent
    TransformerComponent <|-- TransformerTagger
    TransformerComponent <|-- TransformerClassifier
    TransformerTagger <|-- TransformerNamedEntityRecognizer
    TransformerTagger <|-- TransformerTaggingTokenizer
```

**Transformer Component Hierarchy**

Sources: [hanlp/components/taggers/transformers/transformer_tagger.py:67-294](hanlp/components/taggers/transformers/transformer_tagger.py:67-294)

The diagram shows how transformer-based components inherit from the base Component system, with specialized implementations for different NLP tasks. The `TransformerComponent` class provides common functionality for working with transformer models, while task-specific classes like `TransformerTagger` and `TransformerClassifier` implement particular NLP capabilities.

## Core Components

### TransformerComponent

The `TransformerComponent` is the base class for all transformer-based models in HanLP. It provides common functionality:

- Loading and initializing pre-trained transformer models
- Managing tokenization for transformer inputs
- Building optimizers with scheduled learning rates for efficient fine-tuning
- Handling gradient accumulation for training with large batch sizes
- Creating data loaders with appropriate preprocessing for transformer inputs

### TransformerSequenceTokenizer

The `TransformerSequenceTokenizer` is a critical component that handles the tokenization of input text for transformer models. It manages the complex process of converting tokens into subtokens suitable for transformer models while preserving the necessary information to reconstruct the original tokens after processing.

```mermaid
flowchart TD
    subgraph "TransformerSequenceTokenizer Workflow"
        Input["Input Tokens"] --> TokenizerTransform["TransformerSequenceTokenizer"]
        TokenizerTransform --> SubtokenGeneration["Generate Subtokens"]
        SubtokenGeneration --> SpecialTokens["Add Special Tokens\n[CLS], [SEP]"]
        SpecialTokens --> ConvertToIDs["Convert to IDs"]
        ConvertToIDs --> CreateAttentionMask["Create Attention Mask"]
        CreateAttentionMask --> CreatePrefixMask["Create Prefix Mask"]
        CreatePrefixMask --> CreateTokenSpans["Create Token Spans"]
        CreateTokenSpans --> Output["Transformer-Ready Input"]
    end
```

**Transformer Tokenization Pipeline**

Sources: [hanlp/transform/transformer_tokenizer.py:82-549](hanlp/transform/transformer_tokenizer.py:82-549)

Key features of the `TransformerSequenceTokenizer`:

1. Honors token boundaries by tracking which subtokens belong to which original tokens
2. Handles special tokens ([CLS], [SEP], etc.) appropriately for different transformer architectures
3. Supports sliding window for processing long sequences beyond the transformer's maximum context length
4. Provides prefix masks to identify the first subtoken of each token
5. Supports dictionary-based forced tokenization for handling custom vocabularies

## Transformer-Based Taggers

The `TransformerTagger` class implements sequence labeling tasks using transformer models. It's the base for several specific tagging tasks like POS tagging and named entity recognition.

```mermaid
graph TD
    subgraph "TransformerTagger Architecture"
        Input["Text Input"] --> Tokenizer["TransformerSequenceTokenizer"]
        Tokenizer --> TokenIDs["Token IDs\nAttention Mask\nToken Spans"]
        TokenIDs --> EncoderLayer["Transformer Encoder"]
        EncoderLayer --> EncodedSeq["Contextual Representations"]
        EncodedSeq --> ClassifierLayer["Linear Classifier Layer"]
        ClassifierLayer --> OptionalCRF["Optional CRF Layer"]
        OptionalCRF --> OutputTags["Tag Sequence"]
    end
```

**Transformer Tagger Architecture**

Sources: [hanlp/components/taggers/transformers/transformer_tagger.py:28-64](hanlp/components/taggers/transformers/transformer_tagger.py:28-64)

The `TransformerTagger` uses a transformer encoder to generate contextual representations for each token, followed by a classification layer to predict tags. It optionally includes a Conditional Random Field (CRF) layer for modeling tag transitions.

### TransformerTaggingModel

The core model architecture used by transformer taggers is defined in the `TransformerTaggingModel` class:

```python
class TransformerTaggingModel(nn.Module):
    def __init__(self,
                 encoder: TransformerEncoder,
                 num_labels,
                 crf=False,
                 secondary_encoder=None,
                 extra_embeddings=None) -> None:
        # Initialize model with encoder, classifier, and optional CRF
```

This model takes sequence input, runs it through a transformer encoder, and uses a linear classifier to predict tags for each token. The CRF layer can be added to model label dependencies.

### TransformerTaggingTokenizer

The `TransformerTaggingTokenizer` extends `TransformerTagger` specifically for tokenization tasks. It implements a word segmentation approach based on sequence labeling, where tokens are tagged with BIO or BMES labels to indicate word boundaries.

Key features:

1. `dict_force`: High-priority dictionary for forcing specific tokenizations
2. `dict_combine`: Low-priority dictionary for combining predicted tokens
3. Support for span output to track character offsets of tokens

```mermaid
flowchart LR
    Input["Input Text"] --> DictForce["Dictionary Force\nLongest-Prefix-Matching"]
    
    DictForce --> Match{"Match Found?"}
    Match -->|Yes| ExtractKeyword["Extract Keyword"]
    Match -->|No| TransformerTokenize["Transformer Tokenize"]
    
    ExtractKeyword --> Combine["Combine Results"]
    TransformerTokenize --> PostProcess["Tag with BIO/BMES"]
    PostProcess --> Combine
    
    Combine --> DictCombine["Dictionary Combine\nMerge Tokens"]
    DictCombine --> Output["Final Tokens"]
```

**Tokenization Pipeline with Dictionary Integration**

Sources: [hanlp/components/tokenizers/transformer.py:21-239](hanlp/components/tokenizers/transformer.py:21-239)

## Named Entity Recognition

The `TransformerNamedEntityRecognizer` extends the tagging framework for named entity recognition. It uses the same tagging approach but with specialized logic for converting BIO/BMES tags to entity spans.

Key features:

1. Identifies entity spans based on token tags (B-XXX, I-XXX, etc.)
2. Supports dictionary-based entity recognition with whitelists and blacklists
3. Handles subtoken-level entity identification for efficient recognition

## Training and Optimization

Transformer-based components include specialized training routines to handle the unique challenges of fine-tuning transformer models:

1. **Separate Learning Rates**: Different learning rates for transformer parameters vs. task-specific parameters
2. **Gradient Accumulation**: Support for virtual batch sizes to handle memory constraints
3. **Warmup Schedules**: Learning rate warmup for stable transformer fine-tuning
4. **Weight Decay**: L2 regularization applied selectively

The `fit_dataloader` method of `TransformerTagger` illustrates this approach:

```python
def fit_dataloader(self,
                  trn: DataLoader,
                  criterion,
                  optimizer,
                  metric,
                  logger: logging.Logger,
                  history: History,
                  gradient_accumulation=1,
                  grad_norm=None,
                  transformer_grad_norm=None,
                  teacher: Tagger = None,
                  # ... more parameters ...)
```

Sources: [hanlp/components/taggers/transformers/transformer_tagger.py:81-139](hanlp/components/taggers/transformers/transformer_tagger.py:81-139)

The optimization process includes specialized clipping of gradients, with separate norms for transformer parameters and task-specific parameters.

## Integration with Multi-Task Learning

Transformer-based components serve as the foundation for HanLP's multi-task learning architecture. The shared transformer encoder provides contextual representations for multiple NLP tasks, enabling efficient knowledge sharing across tasks.

```mermaid
flowchart TD
    subgraph "Multi-Task Learning with Transformer Components"
        Input["Text Input"] --> SharedEncoder["Shared Transformer Encoder"]
        SharedEncoder --> TaskSpecificLayers["Task-Specific Layers"]
        
        TaskSpecificLayers --> Tokenization["Tokenization\nTransformerTaggingTokenizer"]
        TaskSpecificLayers --> POS["POS Tagging\nTransformerTagger"]
        TaskSpecificLayers --> NER["Named Entity Recognition\nTransformerNamedEntityRecognizer"]
        TaskSpecificLayers --> Parsing["Dependency Parsing"]
        TaskSpecificLayers --> SRL["Semantic Role Labeling"]
    end
```

**Multi-Task Architecture with Transformer Components**

Sources: [tests/test_mtl.py:1-89](tests/test_mtl.py:1-89), [hanlp/components/mtl/tasks/srl/bio_srl.py:22-127](hanlp/components/mtl/tasks/srl/bio_srl.py:22-127)

## Example Usage

Here's a simplified example of using a transformer-based component for tokenization:

```python
# Load a transformer tokenizer
tokenizer = hanlp.load('BERT_BASE_TOKENIZER')
tokenizer.dict_force = {'HanLP'} # Force 'HanLP' as a token
tokenizer.dict_combine = {'state-of-the-art'} # Combine tokens into 'state-of-the-art'

# Tokenize text
tokens = tokenizer('HanLP is a state-of-the-art toolkit for NLP')
# ['HanLP', 'is', 'a', 'state-of-the-art', 'toolkit', 'for', 'NLP']
```

For more complex tasks like named entity recognition:

```python
# Load a transformer-based NER model
ner = hanlp.load('BERT_BASE_NER')

# Recognize entities
entities = ner('John Smith visited New York last month')
# [('John Smith', 'PERSON'), ('New York', 'LOCATION'), ('last month', 'TIME')]
```

## Advanced Features

### Sliding Window for Long Sequences

Transformer models typically have a maximum sequence length (e.g., 512 tokens). HanLP's transformer components include sliding window functionality to handle longer inputs:

```mermaid
flowchart LR
    subgraph "Sliding Window for Long Sequences"
        Input["Long Input"] --> Split["Split into Windows"]
        Split --> Window1["Window 1\n[CLS] ... [SEP]"]
        Split --> Window2["Window 2\n[CLS] ... [SEP]"]
        Split --> Window3["Window 3\n[CLS] ... [SEP]"]
        
        Window1 --> Process["Process Each Window"]
        Window2 --> Process
        Window3 --> Process
        
        Process --> Merge["Merge Results"]
        Merge --> Output["Final Output"]
    end
```

**Sliding Window Process**

Sources: [hanlp/transform/transformer_tokenizer.py:19-38](hanlp/transform/transformer_tokenizer.py:19-38)

The sliding window technique uses overlapping windows with a 50% stride, ensuring that each token appears in at least one window's central region for reliable processing.

### Dictionary Integration

Transformer-based components in HanLP provide sophisticated dictionary integration:

1. **Dictionary Force**: A high-priority lexicon used to force segmentation of specific words prior to transformer processing.
2. **Dictionary Combine**: A low-priority lexicon used to merge transformer outputs according to a predefined vocabulary.

This approach combines the strengths of rule-based and neural approaches:

```mermaid
flowchart TD
    subgraph "Dictionary Integration Flow"
        Input["Input Text"] --> DictForce["Apply dict_force\nLongest-Prefix-Match"]
        DictForce --> Model["Transformer Model Processing"]
        Model --> DictCombine["Apply dict_combine\nMerge Tokens"]
        DictCombine --> Output["Final Output"]
    end
```

**Dictionary Integration Process**

Sources: [hanlp/components/tokenizers/transformer.py:42-96](hanlp/components/tokenizers/transformer.py:42-96)

## Conclusion

Transformer-based components form the foundation of HanLP's modern NLP capabilities. They leverage pre-trained transformer models while adding task-specific adaptations for tokenization, tagging, classification, and other NLP tasks. The components provide a flexible and efficient framework for building NLP applications, with features like dictionary integration, sliding windows for long sequences, and specialized optimization techniques for transformer fine-tuning.

These components seamlessly integrate with HanLP's multi-task learning architecture, enabling efficient knowledge sharing across different NLP tasks while maintaining task-specific performance.

---

# Page: Tokenization

# Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hanlp/common/vocab.py](hanlp/common/vocab.py)
- [hanlp/components/__init__.py](hanlp/components/__init__.py)
- [hanlp/components/mtl/tasks/srl/bio_srl.py](hanlp/components/mtl/tasks/srl/bio_srl.py)
- [hanlp/components/parsers/constituency/crf_constituency_parser.py](hanlp/components/parsers/constituency/crf_constituency_parser.py)
- [hanlp/components/srl/span_bio/span_bio.py](hanlp/components/srl/span_bio/span_bio.py)
- [hanlp/components/srl/span_rank/span_rank.py](hanlp/components/srl/span_rank/span_rank.py)
- [hanlp/components/srl/span_rank/span_ranking_srl_model.py](hanlp/components/srl/span_rank/span_ranking_srl_model.py)
- [hanlp/components/tokenizers/transformer.py](hanlp/components/tokenizers/transformer.py)
- [hanlp/datasets/tokenization/loaders/txt.py](hanlp/datasets/tokenization/loaders/txt.py)
- [hanlp/layers/transformers/relative_transformer.py](hanlp/layers/transformers/relative_transformer.py)
- [hanlp/pretrained/ner.py](hanlp/pretrained/ner.py)
- [hanlp/pretrained/pos.py](hanlp/pretrained/pos.py)
- [hanlp/pretrained/sdp.py](hanlp/pretrained/sdp.py)
- [hanlp/pretrained/srl.py](hanlp/pretrained/srl.py)
- [hanlp/pretrained/tok.py](hanlp/pretrained/tok.py)
- [hanlp/transform/transformer_tokenizer.py](hanlp/transform/transformer_tokenizer.py)
- [hanlp/utils/rules.py](hanlp/utils/rules.py)
- [hanlp/version.py](hanlp/version.py)
- [tests/test_mtl.py](tests/test_mtl.py)
- [tests/test_rules.py](tests/test_rules.py)

</details>



Tokenization is the process of breaking text into smaller units (tokens), which is a fundamental step in most NLP pipelines. In HanLP, tokenization is implemented through multiple approaches including transformer-based neural models that offer state-of-the-art performance across different languages. This page documents the tokenization architecture, components, and usage patterns in HanLP.

## Architecture Overview

The tokenization system in HanLP is built with a hierarchical architecture consisting of base tokenizers, specialized implementations, and various enhancement mechanisms.

```mermaid
classDiagram
    class TransformerTokenizer {
        +max_seq_length: int
        +truncate_long_sequences: bool
        +sliding_window()
    }
    
    class TransformerTextTokenizer {
        +tokenizer: PreTrainedTokenizer
        +text_a_key: str
        +text_b_key: str
        +output_key: List[str]
        +__call__(sample: dict)
    }
    
    class TransformerSequenceTokenizer {
        +tokenizer: PreTrainedTokenizer
        +input_key: str
        +output_key: List[str]
        +dict_force: DictInterface
        +ret_token_span: bool
        +__call__(sample: dict)
    }
    
    class TransformerTagger {
        +build_dataset()
        +build_dataloader()
        +build_model()
        +fit()
    }
    
    class TransformerTaggingTokenizer {
        +dict_force: DictInterface
        +dict_combine: DictInterface
        +tokenizer_transform: TransformerSequenceTokenizer
        +decode_output()
        +spans_to_tokens()
        +tag_to_span()
    }
    
    TransformerTokenizer <|-- TransformerTextTokenizer
    TransformerTokenizer <|-- TransformerSequenceTokenizer
    TransformerTagger <|-- TransformerTaggingTokenizer
    TransformerSequenceTokenizer --o TransformerTaggingTokenizer : "used by"
```

Sources: [hanlp/transform/transformer_tokenizer.py](), [hanlp/components/tokenizers/transformer.py]()

## Tokenization Process Flow

The tokenization process involves several steps from raw text to final tokens:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "TransformerTaggingTokenizer"
    participant Transformer as "PreTrainedTokenizer"
    participant Dict as "Dictionary (dict_force)"
    participant Model as "Tagging Model"
    participant DictCombine as "Dictionary (dict_combine)"
    
    User->>Tokenizer: "Input text"
    
    alt "Dictionary Force Enabled"
        Tokenizer->>Dict: "Perform longest-prefix-matching"
        Dict-->>Tokenizer: "Matched spans"
        Tokenizer->>Transformer: "Tokenize non-matched spans"
    else "No Dictionary Force"
        Tokenizer->>Transformer: "Tokenize full text"
    end
    
    Transformer-->>Tokenizer: "Subtokens"
    Tokenizer->>Model: "Feed subtokens"
    Model-->>Tokenizer: "Predicted tags (B/I/M/E/S)"
    Tokenizer->>Tokenizer: "Convert tags to spans"
    
    alt "Dictionary Combine Enabled"
        Tokenizer->>DictCombine: "Apply to predicted spans"
        DictCombine-->>Tokenizer: "Combined spans"
    end
    
    Tokenizer-->>User: "Final tokens"
```

Sources: [hanlp/components/tokenizers/transformer.py:244-300](), [hanlp/transform/transformer_tokenizer.py:244-257]()

## Key Components

### TransformerTokenizer

The base class for all transformer-based tokenizers, providing common functionality for handling sequence length constraints and sliding window processing.

```python
class TransformerTokenizer:
    def __init__(self, max_seq_length=512, truncate_long_sequences=True)
    def sliding_window(self, flat_wordpiece_ids, same_tail=True)
```

This handles:
- Maximum sequence length constraints
- Sliding window processing for long sequences

Sources: [hanlp/transform/transformer_tokenizer.py:13-38]()

### TransformerSequenceTokenizer

Designed for token-level tasks, this tokenizer preserves token boundaries while converting each token into subtokens.

```python
class TransformerSequenceTokenizer(TransformerTokenizer):
    def __init__(self, tokenizer, input_key, output_key=None, max_seq_length=512,
                truncate_long_sequences=False, ret_token_span=True, dict_force=None, ...)
    def __call__(self, sample: dict)
```

Key functionalities:
- Honors token boundaries during tokenization
- Returns token spans, prefix masks, and subtoken information
- Supports dictionary-based tokenization
- Handles special tokens (CLS, SEP)

Sources: [hanlp/transform/transformer_tokenizer.py:82-549]()

### TransformerTaggingTokenizer

This component uses transformer-based sequence tagging for tokenization, implementing it as a span prediction problem.

```python
class TransformerTaggingTokenizer(TransformerTagger):
    def __init__(self, **kwargs)
    @property
    def dict_force(self)
    @property
    def dict_combine(self)
    def tag_to_span(self, batch_tags, batch: dict)
    def spans_to_tokens(self, spans, batch, rebuild_span=False)
```

Key functionalities:
- Treats tokenization as a sequence tagging problem (BIO/BMES)
- Supports two dictionary enhancement mechanisms:
  - `dict_force`: High-priority dictionary for forcing tokenization
  - `dict_combine`: Low-priority dictionary for combining tokens
- Decodes tagged spans into tokens

Sources: [hanlp/components/tokenizers/transformer.py:21-299]()

## Dictionary Enhancement

HanLP's tokenization system has two powerful dictionary mechanisms to handle domain-specific terms, named entities, and other special cases:

### dict_force

A high-priority dictionary that performs longest-prefix-matching on input text, splitting it into:
1. Spans containing no keywords, which are fed into the tokenizer
2. Keywords, which are preserved as-is

```python
tokenizer.dict_force = {'和服', '服务行业'}
tokens = tokenizer("商品和服务行业")  # ['商品', '和服', '务行业']
```

### dict_combine

A low-priority dictionary that performs longest-prefix-matching on the model's output, combining predicted tokens:

```python
tokenizer.dict_combine = {'服务行业'}
tokens = tokenizer("商品和服务行业")  # ['商品', '和', '服务行业']
```

Sources: [hanlp/components/tokenizers/transformer.py:42-96]()

## Tagging Schemes

HanLP supports two tagging schemes for token boundary identification:

1. **BMES**: Beginning, Middle, End, Single
   - B: Beginning of a token
   - M: Middle of a token
   - E: End of a token
   - S: Single-character token

2. **BI**: Beginning, Inside
   - B: Beginning of a token
   - I: Inside (continuation) of a token

The scheme is applied during training and inference:

```python
def generate_tags_for_subtokens(sample: dict, tagging_scheme='BMES'):
    # ...
    if tagging_scheme == 'BMES':
        sample['tag'] = words_to_bmes(subtokens_group)
    elif tagging_scheme == 'BI':
        sample['tag'] = words_to_bi(subtokens_group)
```

Sources: [hanlp/datasets/tokenization/loaders/txt.py:85-114]()

## Pre-trained Models

HanLP provides numerous pre-trained tokenization models for different languages and domains:

| Model ID | Architecture | Training Data | Performance |
|----------|-------------|---------------|-------------|
| SIGHAN2005_PKU_CONVSEG | Conv | SIGHAN2005 PKU | - |
| LARGE_ALBERT_BASE | ALBERT | Large Chinese corpus | - |
| COARSE_ELECTRA_SMALL_ZH | Electra | Coarse-grained CWS | P: 98.34%, R: 98.38%, F1: 98.36% |
| FINE_ELECTRA_SMALL_ZH | Electra | Fine-grained CWS | P: 98.14%, R: 98.07%, F1: 98.11% |
| UD_TOK_MMINILMV2L6 | mMiniLM | UD 2.10 (130 languages) | F1: 94.86% |
| UD_TOK_MMINILMV2L12 | mMiniLM | UD 2.10 (130 languages) | F1: 95.33% |

Sources: [hanlp/pretrained/tok.py:1-51]()

## Integration with HanLP

The tokenization system is designed to work seamlessly within HanLP's architecture, including:

1. Standalone usage
2. Integration with pipelines
3. As part of the Multi-Task Learning (MTL) framework

```mermaid
graph TD
    Input["Raw Text"] --> Tokenizer["TransformerTaggingTokenizer"]
    
    subgraph "Multi-Task Learning Pipeline"
        Tokenizer --> |"Token Boundaries"| POS["POS Tagger"]
        Tokenizer --> |"Token Boundaries"| NER["NER Recognizer"]
        Tokenizer --> |"Token Boundaries"| DEP["Dependency Parser"]
        Tokenizer --> |"Token Boundaries"| SRL["Semantic Role Labeler"]
    end
    
    POS --> Document["Document Object"]
    NER --> Document
    DEP --> Document
    SRL --> Document
    
    Tokenizer --> |"Standalone Mode"| Tokens["Token List"]
```

Sources: [tests/test_mtl.py:1-112]()

## Usage Examples

### Standalone Tokenization

```python
import hanlp
tokenizer = hanlp.load(hanlp.pretrained.tok.COARSE_ELECTRA_SMALL_ZH)
tokens = tokenizer("商品和服务")  # ['商品', '和', '服务']
```

### Dictionary-Enhanced Tokenization

```python
# Force specific tokenization with dict_force
tokenizer.dict_force = {'和服', '服务行业'}
tokens = tokenizer("商品和服务行业")  # ['商品', '和服', '务行业']

# Combine tokens with dict_combine
tokenizer.dict_force = None
tokenizer.dict_combine = {'服务行业'}
tokens = tokenizer("商品和服务行业")  # ['商品', '和', '服务行业']
```

### Multi-Task Learning Integration

```python
# Load MTL model
mtl = hanlp.load(hanlp.pretrained.mtl.CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH)
doc = mtl("商品和服务")
print(doc['tok/fine'])  # ['商品', '和', '服务']

# Access and configure the tokenizer in MTL
mtl['tok/fine'].dict_combine = {'服务行业'}
doc = mtl("商品和服务行业")
print(doc['tok/fine'])  # ['商品', '和', '服务行业']
```

### Token Span Information

```python
tokenizer.config.output_spans = True
result = tokenizer("我先去看医生")
for token, start, end in result:
    print(f"{token} ({start}, {end})")  # e.g., 我 (0, 1)
```

Sources: [tests/test_mtl.py:8-108]()

## Implementation Details

### Dataset Processing

The `TextTokenizingDataset` class handles data loading and preprocessing:

```python
class TextTokenizingDataset(TransformableDataset):
    def __init__(self, data, transform=None, cache=None, 
                 generate_idx=None, delimiter=None, max_seq_len=None, 
                 sent_delimiter=None, char_level=False, hard_constraint=False)
```

Key features:
- Support for various data formats
- Sentence splitting for long texts
- Character-level processing option
- Constraint options for sequence length

Sources: [hanlp/datasets/tokenization/loaders/txt.py:12-82]()

### Token Span Calculation

Token spans are calculated based on subtokens and predicted tags:

```python
def tag_to_span(self, batch_tags, batch: dict):
    spans = []
    # Handle custom words and subtoken offsets
    # ...
    for tags in batch_tags:
        spans.append(bmes_to_spans(tags))
    return spans
```

Sources: [hanlp/components/tokenizers/transformer.py:115-155]()

## Advanced Features

### Handling Long Texts

The tokenizer automatically handles texts exceeding the maximum sequence length using sliding window:

```python
def sliding_window(self, flat_wordpiece_ids, same_tail=True):
    # Calculate window length and stride
    window_length = self.max_seq_length - len(start_piece_ids) - len(end_piece_ids)
    stride = window_length // 2
    # Create overlapping windows
    wordpiece_windows = [start_piece_ids + flat_wordpiece_ids[i:i + window_length] + end_piece_ids
                         for i in range(0, len(flat_wordpiece_ids), stride)]
    # Remove redundant overlap in the last window
    # ...
```

Sources: [hanlp/transform/transformer_tokenizer.py:19-38]()

### Multilingual Support

HanLP provides models for tokenizing 130+ languages:

```python
UD_TOK_MMINILMV2L6 = HANLP_URL + 'tok/ud_tok_mMiniLMv2L6_no_space_mul_20220619_091824.zip'
'''
mMiniLMv2 (:cite:`wang-etal-2021-minilmv2`) L6xH384 based tokenizer trained on UD 2.10.
The following 130 languages are supported: ``Afrikaans, Akkadian, Akuntsu, Albanian, Amharic, AncientGreek (to 1453), Ancient Hebrew, Apurinã, Arabic, Armenian, AssyrianNeo-Aramaic, Bambara, Basque, Beja, Belarusian, Bengali, Bhojpuri, Breton, Bulgarian, Catalan, Cebuano, Central Siberian Yupik, Chinese, Chukot, ChurchSlavic, Coptic, Croatian, Czech, Danish, Dutch, Emerillon, English, Erzya, Estonian, Faroese, Finnish, French, Galician, German, Gothic, Guajajára, Guarani, Hebrew, Hindi, Hittite, Hungarian, Icelandic, Indonesian, Irish, Italian, Japanese, Javanese, K\'iche\', Kangri, Karelian, Karo(Brazil), Kazakh, Khunsari, Komi-Permyak, Komi-Zyrian, Korean, Latin, Latvian, Ligurian, LiteraryChinese, Lithuanian, Livvi, LowGerman, Madi, Makuráp, Maltese, Manx, Marathi, MbyáGuaraní, Modern Greek (1453-), Moksha, Mundurukú, Nayini, Neapolitan, Nigerian Pidgin, NorthernKurdish, Northern Sami, Norwegian, OldFrench (842-ca. 1400), OldRussian, Old Turkish, Persian, Polish, Portuguese, Romanian, Russia Buriat, Russian, Sanskrit, ScottishGaelic, Serbian, SkoltSami, Slovak, Slovenian, Soi, South Levantine Arabic, Spanish, Swedish, SwedishSign Language, SwissGerman, Tagalog, Tamil, Tatar, Telugu, Thai, Tupinambá, Turkish, Uighur, Ukrainian, Umbrian, UpperSorbian, Urdu, Urubú-Kaapor, Vietnamese, Warlpiri, Welsh, Western Armenian, WesternFrisian, Wolof, Xibe, Yakut, Yoruba, YueChinese``.
Performance: ``P: 94.99% R: 94.74% F1: 94.86%``.
'''
```

Sources: [hanlp/pretrained/tok.py:37-42]()

---

# Page: Sequence Tagging

# Sequence Tagging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hanlp/common/torch_component.py](hanlp/common/torch_component.py)
- [hanlp/common/transform.py](hanlp/common/transform.py)
- [hanlp/components/ner/transformer_ner.py](hanlp/components/ner/transformer_ner.py)
- [hanlp/components/parsers/conll.py](hanlp/components/parsers/conll.py)
- [hanlp/components/taggers/tagger.py](hanlp/components/taggers/tagger.py)
- [hanlp/components/taggers/transformers/transformer_tagger.py](hanlp/components/taggers/transformers/transformer_tagger.py)
- [hanlp/layers/embeddings/char_rnn.py](hanlp/layers/embeddings/char_rnn.py)
- [hanlp/layers/transformers/__init__.py](hanlp/layers/transformers/__init__.py)
- [hanlp/metrics/chunking/sequence_labeling.py](hanlp/metrics/chunking/sequence_labeling.py)
- [hanlp/utils/torch_util.py](hanlp/utils/torch_util.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_ner_dict.py](plugins/hanlp_demo/hanlp_demo/zh/demo_ner_dict.py)
- [plugins/hanlp_demo/hanlp_demo/zh/train/finetune_ner.py](plugins/hanlp_demo/hanlp_demo/zh/train/finetune_ner.py)

</details>



Sequence tagging is a fundamental NLP task that assigns labels to individual tokens in a sequence. HanLP's sequence tagging framework provides robust implementations for tasks such as Part-of-Speech (POS) tagging and Named Entity Recognition (NER). This document covers the architecture, components, and usage of HanLP's sequence tagging system.

For information about tokenization, see [Tokenization](#4.1). For details on other NLP tasks like dependency parsing, see [Other NLP Tasks](#4.3).

## 1. Architecture Overview

The sequence tagging system in HanLP is built upon the transformer-based architecture with an optional Conditional Random Field (CRF) layer. The system follows a component-based design, allowing for modular and extensible implementations of various tagging tasks.

### Sequence Tagging Component Hierarchy

```mermaid
classDiagram
    class "Component" {
        <<abstract>>
        +predict()
        +__call__()
    }
    
    class "TorchComponent" {
        +model
        +fit()
        +evaluate()
        +save()
        +load()
    }
    
    class "Tagger" {
        +build_criterion()
        +build_metric()
        +decode_output()
        +write_prediction()
        +tagging_scheme
        +dict_tags
    }
    
    class "TransformerTagger" {
        +feed_batch()
        +build_dataloader()
        +build_model()
        +tokenizer_transform
    }
    
    class "TransformerNamedEntityRecognizer" {
        +dict_whitelist
        +dict_blacklist
        +tag_to_span()
        +prediction_to_human()
    }
    
    Component <|-- TorchComponent
    TorchComponent <|-- TransformerTagger
    Tagger <|-- TransformerTagger
    TransformerTagger <|-- TransformerNamedEntityRecognizer
```

Sources: [hanlp/common/torch_component.py:29-642](), [hanlp/components/taggers/tagger.py:25-231](), [hanlp/components/taggers/transformers/transformer_tagger.py:67-294](), [hanlp/components/ner/transformer_ner.py:18-240]()

### Data Flow in Sequence Tagging

```mermaid
flowchart TD
    subgraph "Input Processing"
        Input["Text Input"]
        Tokenization["Tokenizer"]
        FeatureExtraction["Transformer Tokenizer"]
        Input --> Tokenization
        Tokenization --> FeatureExtraction
    end
    
    subgraph "Model Processing"
        Transformer["Transformer Encoder"]
        LinearLayer["Linear Classifier"]
        OptionalCRF["Optional CRF Layer"]
        
        FeatureExtraction --> Transformer
        Transformer --> LinearLayer
        LinearLayer --> OptionalCRF
    end
    
    subgraph "Output Processing"
        TagSequence["Tag Sequence"]
        EntityExtraction["Entity Extraction"]
        DictOverride["Dictionary Override"]
        
        OptionalCRF --> TagSequence
        TagSequence --> EntityExtraction
        DictOverride --> EntityExtraction
    end
    
    EntityExtraction --> Output["Final Output (Document)"]
```

Sources: [hanlp/components/taggers/transformers/transformer_tagger.py:67-294](), [hanlp/components/ner/transformer_ner.py:18-240]()

## 2. Core Components

### 2.1 TransformerTaggingModel

The `TransformerTaggingModel` is the neural network model that powers the sequence tagging system:

```mermaid
classDiagram
    class "TransformerTaggingModel" {
        +encoder: TransformerEncoder
        +classifier: Linear
        +crf: CRF (optional)
        +forward(lens, input_ids, token_span, token_type_ids, batch)
    }
```

The model consists of:
- A transformer encoder (BERT, RoBERTa, etc.)
- A linear classification layer
- An optional CRF layer for modeling label dependencies

Sources: [hanlp/components/taggers/transformers/transformer_tagger.py:28-64]()

### 2.2 TransformerTagger

The `TransformerTagger` component orchestrates the model's training, evaluation, and inference:

```mermaid
flowchart TD
    subgraph "TransformerTagger"
        BuildModel["build_model()"]
        BuildDataloader["build_dataloader()"]
        FitDataloader["fit_dataloader()"]
        FeedBatch["feed_batch()"]
        DecodeOutput["decode_output()"]
        Predict["predict()"]
    end
    
    BuildModel --> FitDataloader
    BuildDataloader --> FitDataloader
    FitDataloader --> FeedBatch
    FeedBatch --> DecodeOutput
    DecodeOutput --> Predict
```

Key responsibilities:
- Transforming raw text into model-ready features
- Building and training the model
- Decoding model output into tag sequences
- Converting tag sequences into meaningful results

Sources: [hanlp/components/taggers/transformers/transformer_tagger.py:67-294]()

### 2.3 Named Entity Recognition Extension

The `TransformerNamedEntityRecognizer` extends the basic tagger with NER-specific features:

```mermaid
flowchart LR
    subgraph "TransformerNamedEntityRecognizer"
        TagToSpan["tag_to_span()"]
        DictWhitelist["dict_whitelist"]
        DictBlacklist["dict_blacklist"]
        DecorateSpans["decorate_spans()"]
    end
    
    TagToSpan --> DecorateSpans
    DictWhitelist --> TagToSpan
    DictBlacklist --> TagToSpan
```

The NER extension adds:
- Dictionary-based entity recognition (whitelist/blacklist)
- Entity span extraction from tag sequences
- Entity decoration with additional metadata

Sources: [hanlp/components/ner/transformer_ner.py:18-240]()

## 3. Tagging Schemes

HanLP supports multiple sequence tagging schemes:

| Scheme | Description | Example |
|--------|-------------|---------|
| BIO | Beginning, Inside, Outside | B-PER, I-PER, O |
| BIOES | Beginning, Inside, Outside, End, Single | B-PER, I-PER, E-PER, S-PER, O |
| IOB1 | Inside, Outside, Beginning | I-PER, O, B-PER |

The system automatically detects the tagging scheme used in training data:

```python
tagging_scheme = guess_tagging_scheme(self.vocabs.tag.idx_to_token)
```

Sources: [hanlp/components/taggers/tagger.py:193-202](), [hanlp/metrics/chunking/sequence_labeling.py:41-142]()

## 4. Model Training and Inference

### 4.1 Training Pipeline

```mermaid
flowchart TD
    subgraph "Data Preparation"
        Data["Training Data"]
        BuildVocab["build_vocabs()"]
        BuildDataLoader["build_dataloader()"]
        
        Data --> BuildVocab
        BuildVocab --> BuildDataLoader
    end
    
    subgraph "Model Training"
        BuildModel["build_model()"]
        BuildOptimizer["build_optimizer()"]
        BuildCriterion["build_criterion()"]
        TrainingLoop["execute_training_loop()"]
        
        BuildDataLoader --> BuildModel
        BuildModel --> BuildOptimizer
        BuildOptimizer --> BuildCriterion
        BuildCriterion --> TrainingLoop
    end
    
    subgraph "Evaluation"
        Evaluate["evaluate_dataloader()"]
        SaveBestModel["save_weights()"]
        
        TrainingLoop --> Evaluate
        Evaluate --> SaveBestModel
    end
    
    SaveBestModel --> FinalModel["Final Model"]
```

Sources: [hanlp/components/taggers/transformers/transformer_tagger.py:233-267](), [hanlp/components/taggers/tagger.py:67-99]()

### 4.2 Inference Process

```mermaid
flowchart LR
    Input["Text Input"] --> BuildSamples["build_samples()"]
    BuildSamples --> BuildDataLoader["build_dataloader()"]
    BuildDataLoader --> FeedBatch["feed_batch()"]
    FeedBatch --> DecodeOutput["decode_output()"]
    DecodeOutput --> PredictionToHuman["prediction_to_human()"]
    PredictionToHuman --> Output["Tagged Output"]
```

During inference:
1. Raw text is converted to samples
2. Samples are batched and transformed
3. The model processes the input
4. Tags are decoded from model output
5. Tags are converted to human-readable format

Sources: [hanlp/components/taggers/tagger.py:145-192](), [hanlp/components/ner/transformer_ner.py:104-118]()

## 5. Dictionary Integration

HanLP's sequence taggers can be enhanced with dictionary-based features:

### 5.1 Dictionary Whitelist

The whitelist dictionary allows forcing specific spans to be recognized as entities:

```python
ner.dict_whitelist = {'HanLP': 'TOOL', 'Python': 'LANG'}
```

During inference, longest-prefix matching is performed to override model predictions.

### 5.2 Dictionary Blacklist

The blacklist dictionary prevents certain spans from being recognized as entities:

```python
ner.dict_blacklist = {'false_entity', 'another_false_entity'}
```

Sources: [hanlp/components/ner/transformer_ner.py:59-100](), [hanlp/components/ner/transformer_ner.py:223-240]()

## 6. Advanced Features

### 6.1 Fine-tuning

HanLP supports fine-tuning pre-trained sequence taggers:

```python
ner.fit(
    trn_data=training_corpus,
    dev_data=development_corpus,
    save_dir=save_dir,
    finetune=hanlp.pretrained.ner.MSRA_NER_ELECTRA_SMALL_ZH,
    transformer='hfl/chinese-electra-180g-small-discriminator',
)
```

Source: [plugins/hanlp_demo/hanlp_demo/zh/train/finetune_ner.py:28-43]()

### 6.2 Conditional Matching

For more complex scenarios, conditional matching is supported:

```python
tagger.dict_tags = {('的', '希望'): ('补语成分', '名词'), '希望': '动词'}
```

This allows for context-dependent tagging based on surrounding tokens.

Source: [hanlp/components/taggers/tagger.py:205-231]()

## 7. Implementation Details

### 7.1 Sequence Length Handling

The sequence tagger handles variable-length inputs by:

1. Converting sequence lengths to masks
2. Masking out padded positions during loss computation
3. Only decoding valid positions in the output

```python
def lengths_to_mask(seq_len, max_len=None):
    """Convert sequence lengths to masking tensor"""
    batch_size = seq_len.size(0)
    max_len = int(max_len) if max_len else seq_len.max().long()
    broad_cast_seq_len = torch.arange(max_len).expand(batch_size, -1).to(seq_len)
    mask = broad_cast_seq_len.lt(seq_len.unsqueeze(1))
    return mask
```

Source: [hanlp/utils/torch_util.py:255-282]()

### 7.2 Entity Extraction

Entities are extracted from tag sequences using the `get_entities` function:

```python
def get_entities(seq, suffix=False):
    """Gets entities from a sequence of BIO/BIOES tags.
    
    Returns a list of (chunk_type, chunk_start, chunk_end) tuples.
    """
    # Implementation details in source code
```

This function handles the transition logic for different tagging schemes (BIO, BIOES, etc.).

Source: [hanlp/metrics/chunking/sequence_labeling.py:41-80]()

## 8. Performance Evaluation

Sequence taggers are evaluated using standard metrics:

| Metric | Description |
|--------|-------------|
| Precision | True positives / (True positives + False positives) |
| Recall | True positives / (True positives + False negatives) |
| F1 Score | 2 * (Precision * Recall) / (Precision + Recall) |
| Accuracy | Correctly predicted tags / Total tags |

These metrics are calculated at the entity level, not token level, for NER tasks.

Source: [hanlp/metrics/chunking/sequence_labeling.py:145-404]()

## 9. Conclusion

HanLP's sequence tagging framework provides a powerful and flexible system for tagging tasks such as POS tagging and NER. Built on modern transformer architectures with optional CRF layers, it delivers state-of-the-art performance while offering advanced features like dictionary integration and fine-tuning capabilities.

---

# Page: Other NLP Tasks

# Other NLP Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/hanlp/pretrained/amr.md](docs/api/hanlp/pretrained/amr.md)
- [docs/api/hanlp/pretrained/constituency.md](docs/api/hanlp/pretrained/constituency.md)
- [docs/conf.py](docs/conf.py)
- [hanlp/components/mtl/tasks/tok/tag_tok.py](hanlp/components/mtl/tasks/tok/tag_tok.py)
- [hanlp/pretrained/dep.py](hanlp/pretrained/dep.py)
- [hanlp/pretrained/mtl.py](hanlp/pretrained/mtl.py)
- [hanlp/pretrained/ner.py](hanlp/pretrained/ner.py)
- [hanlp/pretrained/pos.py](hanlp/pretrained/pos.py)
- [hanlp/pretrained/sdp.py](hanlp/pretrained/sdp.py)
- [hanlp/pretrained/srl.py](hanlp/pretrained/srl.py)
- [hanlp/pretrained/tok.py](hanlp/pretrained/tok.py)
- [plugins/hanlp_demo/hanlp_demo/en/demo_tok.py](plugins/hanlp_demo/hanlp_demo/en/demo_tok.py)
- [plugins/hanlp_demo/hanlp_demo/zh/train_sota_bert_pku.py](plugins/hanlp_demo/hanlp_demo/zh/train_sota_bert_pku.py)

</details>



This document provides a comprehensive overview of advanced Natural Language Processing tasks implemented in HanLP beyond tokenization and sequence tagging. It covers syntactic parsing, semantic parsing, and other specialized NLP capabilities that extract deeper linguistic structures from text. For basic text segmentation, see [Tokenization](#4.1), and for part-of-speech tagging and named entity recognition, see [Sequence Tagging](#4.2).

## Dependency Parsing

Dependency parsing analyzes the grammatical structure of a sentence by establishing relationships (dependencies) between words. Each dependency relation is typically labeled with a grammatical function (subject, object, modifier, etc.).

### Models and Implementation

HanLP implements dependency parsing primarily using biaffine attention mechanism (Dozat & Manning, 2017). The available models include:

| Model ID | Description | Performance |
|----------|-------------|-------------|
| `CTB5_BIAFFINE_DEP_ZH` | Biaffine LSTM model trained on CTB5 | - |
| `CTB7_BIAFFINE_DEP_ZH` | Biaffine LSTM model trained on CTB7 | - |
| `CTB9_DEP_ELECTRA_SMALL` | Electra small with Biaffine decoder on CTB9-SD330 | UAS=87.68% LAS=83.54% |
| `PMT1_DEP_ELECTRA_SMALL` | Electra small with Biaffine on PKU Multi-view Chinese Treebank | UAS=91.21% LAS=88.65% |
| `CTB9_UDC_ELECTRA_SMALL` | Electra small with Biaffine on CTB9-UD420 | UAS=85.92% LAS=81.13% |
| `PTB_BIAFFINE_DEP_EN` | Biaffine LSTM model trained on PTB | - |

Sources: [hanlp/pretrained/dep.py:1-23]()

### Usage Example

```python
import hanlp
dep_parser = hanlp.load(hanlp.pretrained.dep.CTB9_DEP_ELECTRA_SMALL)
sent = ["我", "爱", "北京", "天安门"]
tree = dep_parser(sent)
print(tree)
```

The output will be in the form of dependency relations stored in the `Document` object, where each token is linked to its head with a specific relation type.

## Semantic Dependency Parsing

Semantic Dependency Parsing (SDP) focuses on semantic relationships between words rather than purely syntactic ones. These relationships capture meaning and can cross syntactic boundaries.

### Models and Implementation

Similar to dependency parsing, SDP is implemented with biaffine attention. Available models include:

| Model ID | Description | Performance |
|----------|-------------|-------------|
| `SEMEVAL16_NEWS_BIAFFINE_ZH` | Biaffine SDP trained on SemEval16 news data | - |
| `SEMEVAL16_TEXT_BIAFFINE_ZH` | Biaffine SDP trained on SemEval16 text data | - |
| `SEMEVAL16_ALL_ELECTRA_SMALL_ZH` | Electra small on SemEval16 text and news | UF: 83.03% LF: 72.58% |
| `SEMEVAL15_PAS_BIAFFINE_EN` | Biaffine SDP trained on SemEval15 PAS data | - |
| `SEMEVAL15_PSD_BIAFFINE_EN` | Biaffine SDP trained on SemEval15 PSD data | - |
| `SEMEVAL15_DM_BIAFFINE_EN` | Biaffine SDP trained on SemEval15 DM data | - |

Sources: [hanlp/pretrained/sdp.py:1-22]()

### Architecture of Dependency and Semantic Parsers

```mermaid
flowchart TB
    subgraph "DependencyParsing"
        TokenEmbeddings["Token Embeddings"] --> BiLSTMEncoder["BiLSTM/Transformer Encoder"]
        BiLSTMEncoder --> HeadRep["Head Representations"]
        BiLSTMEncoder --> DepRep["Dependent Representations"]
        HeadRep --> BiaffineAttention["Biaffine Attention Layer"]
        DepRep --> BiaffineAttention
        BiaffineAttention --> ArcScores["Arc Scores Matrix"]
        BiaffineAttention --> RelScores["Relation Scores Tensor"]
        ArcScores --> DecodingAlgorithm["Maximum Spanning Tree (MST)"]
        RelScores --> DecodingAlgorithm
        DecodingAlgorithm --> DependencyTree["Dependency/Semantic Tree"]
    end
```

Sources: [hanlp/pretrained/dep.py:1-23](), [hanlp/pretrained/sdp.py:1-22]()

## Semantic Role Labeling

Semantic Role Labeling (SRL) identifies the semantic roles of arguments with respect to predicates in a sentence. It answers questions like "who did what to whom, when, where, why, and how."

### Models and Implementation

HanLP implements SRL using transformer-based models:

| Model ID | Description | Performance |
|----------|-------------|-------------|
| `CPB3_SRL_ELECTRA_SMALL` | Electra small model trained on CPB3 | P=75.87% R=76.24% F1=76.05% |

Sources: [hanlp/pretrained/srl.py:1-10]()

## Constituency Parsing

Constituency Parsing breaks down a sentence into sub-phrases (constituents), creating a hierarchical structure representing the syntactic organization of the sentence.

```mermaid
flowchart TD
    subgraph "ConstituentParsingExample"
        S["S (Sentence)"] --> NP["NP (Noun Phrase)"]
        S --> VP["VP (Verb Phrase)"]
        NP --> DT["DT (Determiner)\n'The'"]
        NP --> NN["NN (Noun)\n'boy'"]
        VP --> VBZ["VBZ (Verb)\n'likes'"]
        VP --> NP2["NP (Noun Phrase)"]
        NP2 --> NN2["NN (Noun)\n'apples'"]
    end
```

### Usage Example

```python
import hanlp
con = hanlp.load(hanlp.pretrained.constituency.CTB9_CON_FULL_TAG_ELECTRA_SMALL)
tree = con(["2021年", "HanLPv2.1", "带来", "最", "先进", "的", "多", "语种", "NLP", "技术", "。"])
print(tree)
```

The output is a nested list of constituencies that can be printed in bracketed form.

Sources: [docs/api/hanlp/pretrained/constituency.md:1-62]()

## Abstract Meaning Representation (AMR)

AMR captures "who is doing what to whom" in a sentence as a rooted, directed, acyclic graph with labeled edges (relations) and leaves (concepts).

### Usage Example

```python
import hanlp
amr_parser = hanlp.load(hanlp.pretrained.amr.AMR3_SEQ2SEQ_BART_LARGE)
amr = amr_parser('The boy wants the girl to believe him.')
print(amr)
```

Note: AMR requires additional dependencies to be installed via `pip install hanlp[amr] -U`.

Sources: [docs/api/hanlp/pretrained/amr.md:1-47]()

## Integration in HanLP's Architecture

All the above NLP tasks integrate into HanLP's component-based architecture, and can be used either standalone or as part of Multi-Task Learning (MTL) models.

### Component Hierarchy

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
    
    class BiaffineDependencyParser {
        +decoder
        +predict()
    }
    
    class BiaffineSemanticDependencyParser {
        +decoder
        +predict()
    }
    
    class SemanticRoleLabeler {
        +predict()
    }
    
    class ConstituencyParser {
        +predict()
    }
    
    class AMRParser {
        +predict()
    }
    
    Component <|-- TorchComponent
    TorchComponent <|-- BiaffineDependencyParser
    TorchComponent <|-- BiaffineSemanticDependencyParser
    TorchComponent <|-- SemanticRoleLabeler
    TorchComponent <|-- ConstituencyParser
    TorchComponent <|-- AMRParser
```

Sources: [hanlp/components/mtl/tasks/tok/tag_tok.py:1-206]()

## Multi-Task Learning Integration

HanLP provides several pre-trained MTL models that combine these advanced NLP tasks with basic tasks like tokenization and POS tagging:

| Model ID | Tasks | Languages | Model Size |
|----------|-------|-----------|------------|
| `OPEN_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH` | tok, pos, ner, srl, dep, sdp, con | Chinese | Electra small |
| `CLOSE_TOK_POS_NER_SRL_UDEP_SDP_CON_ELECTRA_SMALL_ZH` | tok, pos, ner, srl, dep (UD), sdp, con | Chinese | Electra small |
| `UD_ONTONOTES_TOK_POS_LEM_FEA_NER_SRL_DEP_SDP_CON_MMINILMV2L6` | tok, pos, lem, fea, ner, srl, dep, sdp, con | 130 languages | mMiniLMv2 L6 |
| `UD_ONTONOTES_TOK_POS_LEM_FEA_NER_SRL_DEP_SDP_CON_XLMR_BASE` | tok, pos, lem, fea, ner, srl, dep, sdp, con | 130 languages | XLM-R base |

Sources: [hanlp/pretrained/mtl.py:1-45]()

### Data Flow Through MTL Pipeline

```mermaid
flowchart TD
    RawText["Raw Text"] --> SharedEncoder["Shared Transformer Encoder\n(ELECTRA/XLM-R/mMiniLMv2)"]
    
    SharedEncoder --> TokDecoder["Tokenization Decoder"]
    SharedEncoder --> PosDecoder["POS Tagging Decoder"]
    SharedEncoder --> NerDecoder["NER Decoder"]
    SharedEncoder --> DepDecoder["Dependency Parsing Decoder"]
    SharedEncoder --> SdpDecoder["Semantic Dependency Decoder"]
    SharedEncoder --> SrlDecoder["Semantic Role Labeling Decoder"]
    SharedEncoder --> ConDecoder["Constituency Parsing Decoder"]
    
    TokDecoder --> DocObj["Document Object"]
    PosDecoder --> DocObj
    NerDecoder --> DocObj
    DepDecoder --> DocObj
    SdpDecoder --> DocObj
    SrlDecoder --> DocObj
    ConDecoder --> DocObj
    
    DocObj --> Application["Applications"]
```

Sources: [hanlp/pretrained/mtl.py:1-45]()

## Performance Considerations

The advanced NLP tasks are computationally more intensive than basic tasks like tokenization. When using these components:

1. Process multiple sentences in a batch for better efficiency
2. Consider using GPU acceleration when available
3. For production use cases where latency matters, the smallest variant of each model type often provides a good balance of speed and accuracy
4. Multi-task learning models can be more efficient than running separate models for each task

---

# Page: Pre-trained Models

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/hanlp/pretrained/word2vec.md](docs/api/hanlp/pretrained/word2vec.md)
- [docs/references.bib](docs/references.bib)
- [hanlp/components/amr/seq2seq/evaluation.py](hanlp/components/amr/seq2seq/evaluation.py)
- [hanlp/layers/embeddings/fast_text.py](hanlp/layers/embeddings/fast_text.py)
- [hanlp/layers/embeddings/util.py](hanlp/layers/embeddings/util.py)
- [hanlp/layers/embeddings/word2vec.py](hanlp/layers/embeddings/word2vec.py)
- [hanlp/pretrained/amr.py](hanlp/pretrained/amr.py)
- [hanlp/pretrained/ner.py](hanlp/pretrained/ner.py)
- [hanlp/pretrained/pos.py](hanlp/pretrained/pos.py)
- [hanlp/pretrained/sdp.py](hanlp/pretrained/sdp.py)
- [hanlp/pretrained/srl.py](hanlp/pretrained/srl.py)
- [hanlp/pretrained/tok.py](hanlp/pretrained/tok.py)
- [hanlp/pretrained/word2vec.py](hanlp/pretrained/word2vec.py)
- [hanlp/utils/component_util.py](hanlp/utils/component_util.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_amr.py](plugins/hanlp_demo/hanlp_demo/zh/demo_amr.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_word2vec.py](plugins/hanlp_demo/hanlp_demo/zh/demo_word2vec.py)
- [plugins/hanlp_demo/hanlp_demo/zh/tf/demo_fasttext.py](plugins/hanlp_demo/hanlp_demo/zh/tf/demo_fasttext.py)

</details>



HanLP provides a comprehensive collection of pre-trained models for various NLP tasks across multiple languages, with a focus on Chinese and English. This page documents the available models and explains how to use them with the HanLP framework. For information about the component architecture that powers these models, see [Core Architecture](#2) and [Component System](#2.1).

## Model Management System

HanLP implements a sophisticated system for managing, distributing, and loading pre-trained models. When you call `hanlp.load()` with a model identifier, the system:

1. Resolves the model identifier to a URL or local path
2. Downloads the model if needed and caches it locally
3. Loads the model's metadata (from `meta.json` or `config.json`)
4. Instantiates the appropriate component class
5. Initializes the model with its pre-trained weights

```mermaid
graph TD
    subgraph "User Interface"
        HanLPLoad["hanlp.load(id)"]
    end
    
    subgraph "Model Resolution & Loading"
        ComponentUtil["component_util.py"]
        MetaFile["meta.json/config.json"]
        MetaFile -- "specifies" --> ComponentClass["Component Class"]
        PretrainedURLs["Pretrained Model URLs"]
    end
    
    subgraph "Resource Management"
        IOUtil["IO Utilities"]
        ResourceCache["Local Cache (~/.hanlp)"]
        RemoteResources["Remote Resources"]
    end
    
    HanLPLoad --> ComponentUtil
    ComponentUtil --> MetaFile
    ComponentUtil --> PretrainedURLs
    PretrainedURLs --> IOUtil
    IOUtil --> ResourceCache
    IOUtil --> RemoteResources
    
    ComponentUtil --> ComponentClass
    ComponentClass --> ModelInstance["Pre-trained Model"]
    
    ModelInstance --> UserApplication["User Application"]
```

Sources: [hanlp/utils/component_util.py:15-186]()

The model loading system is implemented in `component_util.py`, with the `load_from_meta_file` function handling the loading process. Models are stored in a remote repository and automatically downloaded when needed.

## Categories of Pre-trained Models

HanLP provides models for various NLP tasks, organized by their function:

```mermaid
graph TD
    subgraph "Pre-trained Models"
        WordEmbeddings["Word Embeddings"]
        TokenizationModels["Tokenization Models"]
        POSModels["POS Tagging Models"]
        NERModels["NER Models"]
        SDP["Semantic Dependency Parsing"]
        SRL["Semantic Role Labeling"]
        AMR["Abstract Meaning Representation"]
    end
    
    WordEmbeddings --> Word2Vec["Word2Vec Models"]
    WordEmbeddings --> FastText["FastText Models"]
    
    TokenizationModels --> ConvModels["Convolutional Models"]
    TokenizationModels --> TransformerModels["Transformer Models"]
    
    TransformerModels --> BERT["BERT-based"]
    TransformerModels --> ALBERT["ALBERT-based"]
    TransformerModels --> ELECTRA["ELECTRA-based"]
    TransformerModels --> MiniLM["MiniLM-based"]
    
    NERModels --> NERBERT["BERT-based NER"]
    NERModels --> NERALBERT["ALBERT-based NER"]
    NERModels --> NERELECTRA["ELECTRA-based NER"]
```

Sources: [hanlp/pretrained/tok.py](), [hanlp/pretrained/pos.py](), [hanlp/pretrained/ner.py](), [hanlp/pretrained/sdp.py](), [hanlp/pretrained/word2vec.py](), [hanlp/pretrained/amr.py](), [hanlp/pretrained/srl.py]()

### Word Embeddings

Word embeddings map words to dense vector representations that capture semantic relationships. HanLP provides two types of word embeddings:

#### Word2Vec Models

HanLP supports various Word2Vec models through the `Word2VecEmbeddingComponent` class:

| Model ID | Description |
|----------|-------------|
| `CONVSEG_W2V_NEWS_TENSITE_WORD_PKU` | Word embeddings trained on news corpus for PKU segmentation |
| `CONVSEG_W2V_NEWS_TENSITE_WORD_MSR` | Word embeddings trained on news corpus for MSR segmentation |
| `TENCENT_AILAB_EMBEDDING_SMALL_200` | Tencent AI Lab embeddings (small vocab, 200 dims) |
| `TENCENT_AILAB_EMBEDDING_LARGE_200` | Tencent AI Lab embeddings (large vocab, 200 dims) |
| `MERGE_SGNS_BIGRAM_CHAR_300_ZH` | Skip-Gram with Negative Sampling embeddings (300 dims) |
| `RADICAL_CHAR_EMBEDDING_100` | Character embeddings enhanced with radical information |

Sources: [hanlp/pretrained/word2vec.py](), [hanlp/layers/embeddings/word2vec.py:175-302]()

#### FastText Models

FastText extends Word2Vec by incorporating subword information:

```python
import hanlp
fasttext = hanlp.load('FASTTEXT_EMBEDDINGS_PATH')
vector = fasttext('单词')
```

Sources: [hanlp/layers/embeddings/fast_text.py:90-108]()

### Tokenization Models

HanLP provides various models for word segmentation (tokenization), particularly for Chinese:

| Model ID | Description | Performance |
|----------|-------------|-------------|
| `SIGHAN2005_PKU_CONVSEG` | Conv model trained on SIGHAN2005 PKU dataset | - |
| `SIGHAN2005_MSR_CONVSEG` | Conv model trained on SIGHAN2005 MSR dataset | - |
| `LARGE_ALBERT_BASE` | ALBERT model trained on large corpus | - |
| `COARSE_ELECTRA_SMALL_ZH` | Electra small model (coarse-grained) | P: 98.34% R: 98.38% F1: 98.36% |
| `FINE_ELECTRA_SMALL_ZH` | Electra small model (fine-grained) | P: 98.14% R: 98.07% F1: 98.11% |
| `UD_TOK_MMINILMV2L6` | mMiniLMv2 L6 (130 languages) | P: 94.99% R: 94.74% F1: 94.86% |
| `UD_TOK_MMINILMV2L12` | mMiniLMv2 L12 (130 languages) | P: 95.41% R: 95.25% F1: 95.33% |

Sources: [hanlp/pretrained/tok.py]()

### POS Tagging Models

Part-of-speech tagging models assign grammatical categories to words:

| Model ID | Description | Accuracy |
|----------|-------------|----------|
| `CTB5_POS_RNN` | BiLSTM model trained on CTB5 | - |
| `CTB5_POS_RNN_FASTTEXT_ZH` | BiLSTM with FastText for Chinese | - |
| `CTB9_POS_ALBERT_BASE` | ALBERT model trained on CTB9 | - |
| `CTB9_POS_ELECTRA_SMALL` | Electra small model trained on CTB9 | 96.26% |
| `C863_POS_ELECTRA_SMALL` | Electra small model on Chinese 863 corpus | 95.19% |
| `PKU_POS_ELECTRA_SMALL` | Electra small model on PKU corpus | 97.55% |

Sources: [hanlp/pretrained/pos.py]()

### Named Entity Recognition Models

NER models identify entities such as people, organizations, and locations:

| Model ID | Description | Performance |
|----------|-------------|-------------|
| `MSRA_NER_BERT_BASE_ZH` | BERT model on MSRA (3 entity types) | - |
| `MSRA_NER_ALBERT_BASE_ZH` | ALBERT model on MSRA (3 entity types) | - |
| `MSRA_NER_ELECTRA_SMALL_ZH` | Electra small on MSRA (26 entity types) | F1: 95.16 |
| `CONLL03_NER_BERT_BASE_CASED_EN` | BERT model on CoNLL03 for English | - |

Sources: [hanlp/pretrained/ner.py]()

### Semantic Dependency Parsing Models

SDP models analyze the semantic relationships between words:

| Model ID | Description | Performance |
|----------|-------------|-------------|
| `SEMEVAL16_NEWS_BIAFFINE_ZH` | Biaffine SDP on SemEval16 news | - |
| `SEMEVAL16_TEXT_BIAFFINE_ZH` | Biaffine SDP on SemEval16 text | - |
| `SEMEVAL16_ALL_ELECTRA_SMALL_ZH` | Electra small on SemEval16 | UF: 83.03% LF: 72.58% |
| `SEMEVAL15_PAS_BIAFFINE_EN` | Biaffine SDP on SemEval15 PAS | - |

Sources: [hanlp/pretrained/sdp.py]()

### Semantic Role Labeling Models

SRL models identify semantic roles of arguments in relation to predicates:

| Model ID | Description | Performance |
|----------|-------------|-------------|
| `CPB3_SRL_ELECTRA_SMALL` | Electra small model on CPB3 dataset | P: 75.87% R: 76.24% F1: 76.05% |

Sources: [hanlp/pretrained/srl.py]()

### Abstract Meaning Representation Models

AMR models map sentences to graph-based semantic representations:

| Model ID | Description | Performance |
|----------|-------------|-------------|
| `AMR3_SEQ2SEQ_BART_LARGE` | Seq2seq BART large on AMR 3.0 | Smatch F1: 83.30% |
| `AMR3_GRAPH_PRETRAIN_PARSER` | BART with graph pre-training | Smatch F1: 84.0% |
| `MRP2020_AMR_ENG_ZHO_XLM_BASE` | Multilingual parser (EN/ZH) | - |
| `MRP2020_AMR_ZHO_MENGZI_BASE` | Chinese parser with Mengzi BERT | F1: 84.11% (dev) |

Sources: [hanlp/pretrained/amr.py]()

## Working with Pre-trained Models

### Basic Model Loading and Usage

Pre-trained models are loaded with the `hanlp.load()` function:

```python
import hanlp
model = hanlp.load(hanlp.pretrained.tok.SIGHAN2005_PKU_CONVSEG)
result = model('我爱北京天安门')
```

### Working with Word Embeddings

Word embeddings have special functionalities for similarity computation:

```python
import hanlp
import torch

# Load a pre-trained Word2Vec model
word2vec = hanlp.load(hanlp.pretrained.word2vec.CONVSEG_W2V_NEWS_TENSITE_WORD_PKU)

# Get embedding vector for a word
vec = word2vec('先进')

# Compute similarity between words
similarity = torch.nn.functional.cosine_similarity(word2vec('先进'), word2vec('优秀'), dim=0)
print(similarity)  # High value for similar words

# Find most similar words
similar_words = word2vec.most_similar('上海')

# Handle OOV (out-of-vocabulary) words using doc2vec mode
similar_to_oov = word2vec.most_similar('非常寒冷', doc2vec=True)

# Process short text in doc2vec mode
similar_to_text = word2vec.most_similar('国家图书馆推出2022年春节主题活动', doc2vec=True)
```

Sources: [plugins/hanlp_demo/hanlp_demo/zh/demo_word2vec.py]()

### Multilingual AMR Parsing

AMR models support multiple languages:

```python
import hanlp

# Load multilingual AMR parser
parser = hanlp.load(hanlp.pretrained.amr.MRP2020_AMR_ENG_ZHO_XLM_BASE)

# Parse Chinese sentence
chinese_amr = parser(["男孩", "希望", "女孩", "相信", "他", "。"])

# Parse English sentence (with lemmas for better performance)
english_amr = parser([('The', 'the'), ('boy', 'boy'), ('wants', 'want'), 
                     ('the', 'the'), ('girl', 'girl'), ('to', 'to'),
                     ('believe', 'believe'), ('him', 'he'), ('.', '.')], 
                    language='eng')
```

Sources: [plugins/hanlp_demo/hanlp_demo/zh/demo_amr.py](), [hanlp/components/amr/seq2seq/evaluation.py]()

## Model Resource Management

HanLP's resource management system automatically:

1. Downloads models when first used
2. Caches them locally (typically in `~/.hanlp`)
3. Reuses cached versions in future runs

The implementation in `component_util.py` handles:
- Resolving model identifiers to URLs
- Downloading models from remote repositories
- Loading model configuration from meta files
- Instantiating the appropriate component classes

When version conflicts occur, the system detects them and provides guidance to resolve the issue.

Sources: [hanlp/utils/component_util.py:77-186]()

This overview provides information about the pre-trained models available in HanLP. For task-specific models and their detailed capabilities, refer to the corresponding wiki pages for specific tasks like [Multi-Task Learning](#3) or [Transformer-Based Components](#4).

---

# Page: Word Embeddings

# Word Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/hanlp/pretrained/word2vec.md](docs/api/hanlp/pretrained/word2vec.md)
- [docs/references.bib](docs/references.bib)
- [hanlp/components/amr/seq2seq/evaluation.py](hanlp/components/amr/seq2seq/evaluation.py)
- [hanlp/layers/embeddings/fast_text.py](hanlp/layers/embeddings/fast_text.py)
- [hanlp/layers/embeddings/util.py](hanlp/layers/embeddings/util.py)
- [hanlp/layers/embeddings/word2vec.py](hanlp/layers/embeddings/word2vec.py)
- [hanlp/pretrained/amr.py](hanlp/pretrained/amr.py)
- [hanlp/pretrained/word2vec.py](hanlp/pretrained/word2vec.py)
- [hanlp/utils/component_util.py](hanlp/utils/component_util.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_amr.py](plugins/hanlp_demo/hanlp_demo/zh/demo_amr.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_word2vec.py](plugins/hanlp_demo/hanlp_demo/zh/demo_word2vec.py)
- [plugins/hanlp_demo/hanlp_demo/zh/tf/demo_fasttext.py](plugins/hanlp_demo/hanlp_demo/zh/tf/demo_fasttext.py)

</details>



This page documents the word embedding systems in HanLP. Word embeddings map discrete tokens to continuous vector representations, which capture semantic relationships between words. These embeddings serve as fundamental building blocks for many other NLP tasks in HanLP.

For information about task-specific pre-trained models that use embeddings, see [Task-Specific Models](#5.2).

## Overview of Word Embeddings

Word embeddings in HanLP provide distributed representations of words in a vector space, where words with similar meanings are positioned close to each other. The primary implementations available are:

1. **Word2Vec** - Traditional embedding models that map discrete words to dense vectors
2. **FastText** - Embedding models that incorporate subword information, effective for morphologically rich languages and OOV words

### Component Architecture

```mermaid
flowchart TD
    subgraph "Word Embedding Components"
        W2V["Word2VecEmbeddingComponent"]
        FT["FastTextEmbeddingComponent"]
    end
    
    subgraph "Embedding Modules"
        W2VM["Word2VecEmbeddingModule"]
        FTM["FastTextEmbeddingModule"]
    end
    
    subgraph "Embedding Builders"
        W2VE["Word2VecEmbedding"]
        FTE["FastTextEmbedding"]
    end
    
    subgraph "Utility Functions"
        BW2V["build_word2vec_with_vocab()"]
        IW2V["index_word2vec_with_vocab()"]
    end
    
    W2V -->|"uses"| W2VE
    FT -->|"uses"| FTE
    
    W2VE -->|"creates"| W2VM
    FTE -->|"creates"| FTM
    
    W2VE -->|"calls"| BW2V
    BW2V -->|"calls"| IW2V
```

Sources: [hanlp/layers/embeddings/word2vec.py:27-92](), [hanlp/layers/embeddings/word2vec.py:93-167](), [hanlp/layers/embeddings/word2vec.py:175-302](), [hanlp/layers/embeddings/fast_text.py:61-88](), [hanlp/layers/embeddings/fast_text.py:90-107](), [hanlp/layers/embeddings/fast_text.py:116-168](), [hanlp/layers/embeddings/util.py:14-110]()

## Word2Vec Embeddings

The Word2Vec implementation in HanLP consists of:

1. `Word2VecEmbeddingModule`: A PyTorch module that performs the actual embedding lookup
2. `Word2VecEmbedding`: A builder that configures and creates the embedding module
3. `Word2VecEmbeddingComponent`: A user-friendly component that provides methods for word similarity and lookup

### Component Design

```mermaid
classDiagram
    class Word2VecEmbeddingModule {
        +field: str
        +embed: nn.Embedding
        +word_dropout: WordDropout
        +second_channel: nn.Embedding
        +forward(batch: dict): Tensor
    }
    
    class Word2VecEmbedding {
        +field: str
        +embed: Union[int, str]
        +extend_vocab: bool
        +trainable: bool
        +normalize: str
        +module(vocabs): nn.Module
        +transform(vocabs): Callable
    }
    
    class Word2VecEmbeddingComponent {
        +vocabs: VocabDict
        +model: Word2VecEmbeddingModule
        +predict(word): Tensor
        +most_similar(words, topk): Dict[str, float]
    }
    
    Word2VecEmbeddingComponent --> Word2VecEmbedding: uses
    Word2VecEmbedding --> Word2VecEmbeddingModule: creates
```

Sources: [hanlp/layers/embeddings/word2vec.py:27-92](), [hanlp/layers/embeddings/word2vec.py:93-167](), [hanlp/layers/embeddings/word2vec.py:175-302]()

### Loading and Using Word2Vec

To use word embeddings in HanLP, you load a pre-trained model and then call it with words to get their vector representations:

```python
import hanlp
word2vec = hanlp.load(hanlp.pretrained.word2vec.CONVSEG_W2V_NEWS_TENSITE_WORD_PKU)
vector = word2vec('单词')  # Returns a tensor representation of the word
```

The `most_similar` method finds words with similar embeddings:

```python
similar_words = word2vec.most_similar('上海')  # Returns a dict with words and similarity scores
```

Sources: [hanlp/layers/embeddings/word2vec.py:231-274](), [docs/api/hanlp/pretrained/word2vec.md:34-54]()

## FastText Embeddings

FastText extends Word2Vec by incorporating subword information, making it effective for handling out-of-vocabulary words and morphologically rich languages.

### Component Design

```mermaid
classDiagram
    class FastTextTransform {
        +filepath: str
        +src: str
        +dst: str
        +_model: fasttext.FastText
        +__call__(sample): dict
        +embed(word): Tensor
    }
    
    class FastTextEmbeddingModule {
        +key: str
        +embedding_dim: int
        +__call__(batch): Tensor
        +get_output_dim(): int
    }
    
    class FastTextEmbedding {
        +src: str
        +filepath: str
        +_fasttext: FastTextTransform
        +transform(): Callable
        +module(): nn.Module
    }
    
    class FastTextEmbeddingComponent {
        +config: FastTextEmbedding
        +model: FastTextEmbeddingModule
        +predict(data): Tensor
    }
    
    FastTextEmbeddingComponent --> FastTextEmbedding: uses
    FastTextEmbedding --> FastTextEmbeddingModule: creates
    FastTextEmbedding --> FastTextTransform: uses
```

Sources: [hanlp/layers/embeddings/fast_text.py:26-49](), [hanlp/layers/embeddings/fast_text.py:61-88](), [hanlp/layers/embeddings/fast_text.py:90-107](), [hanlp/layers/embeddings/fast_text.py:116-168]()

## Advanced Features

### Handling OOV Words with Doc2Vec

For out-of-vocabulary (OOV) words or phrases, HanLP provides a Doc2Vec mode that averages the embeddings of component characters/words:

```python
# Regular word2vec cannot handle phrases
word2vec.most_similar('非常寒冷')  # Returns empty dict for OOV
# Doc2Vec mode can handle phrases
word2vec.most_similar('非常寒冷', doc2vec=True)  # Returns similar words
```

Sources: [hanlp/layers/embeddings/word2vec.py:231-274](), [docs/api/hanlp/pretrained/word2vec.md:56-70]()

### Second Channel and Word Dropout

Word2Vec embeddings in HanLP support two advanced features:

1. **Second Channel**: A trainable embedding layer that is added to the pre-trained embeddings, allowing for task-specific fine-tuning
2. **Word Dropout**: Random replacement of words with UNK tokens during training to improve robustness

```python
# Configuration example
embedding = Word2VecEmbedding(
    field='token',
    embed='path/to/embeddings.txt',
    trainable=False,  # Keep pre-trained embeddings fixed
    second_channel=True,  # Add a trainable channel
    word_dropout=0.1  # 10% chance to replace tokens with UNK
)
```

Sources: [hanlp/layers/embeddings/word2vec.py:27-92](), [hanlp/layers/embeddings/word2vec.py:93-167]()

## Pre-trained Embedding Models

HanLP provides several pre-trained embedding models for immediate use:

| Model ID | Description | Dimension | Language |
|----------|-------------|-----------|----------|
| `CONVSEG_W2V_NEWS_TENSITE_WORD_PKU` | Word embeddings trained on news data (PKU segmentation) | 50 | Chinese |
| `CONVSEG_W2V_NEWS_TENSITE_WORD_MSR` | Word embeddings trained on news data (MSR segmentation) | 50 | Chinese |
| `CONVSEG_W2V_NEWS_TENSITE_CHAR` | Character embeddings trained on news data | 200 | Chinese |
| `TENCENT_AILAB_EMBEDDING_SMALL_200` | Tencent AI Lab embeddings with small vocabulary | 200 | Chinese |
| `TENCENT_AILAB_EMBEDDING_LARGE_200` | Tencent AI Lab embeddings with large vocabulary | 200 | Chinese |
| `MERGE_SGNS_BIGRAM_CHAR_300_ZH` | Word embeddings with context features | 300 | Chinese |
| `RADICAL_CHAR_EMBEDDING_100` | Character embeddings with radical information | 100 | Chinese |

Sources: [hanlp/pretrained/word2vec.py:1-38]()

## Integration with Component System

The embedding components integrate with HanLP's component system through the `load_from_meta_file` function, which has special handling for loading word embedding models:

```mermaid
flowchart TD
    User -->|"hanlp.load()"| ComponentUtil["component_util.load_from_meta_file()"]
    ComponentUtil -->|"meta.json exists"| MetaConfig["Read configuration"]
    ComponentUtil -->|"No meta.json"| W2VCheck{Is a word2vec path?}
    W2VCheck -->|"Yes"| CreateW2V["Create W2V config"]
    W2VCheck -->|"No"| FastTextCheck{Is a fasttext path?}
    FastTextCheck -->|"Yes"| CreateFastText["Create FastText config"]
    
    CreateW2V --> W2VComponent["Word2VecEmbeddingComponent"]
    CreateFastText --> FastTextComponent["FastTextEmbeddingComponent"]
    MetaConfig --> ComponentClass["Load component class"]
    
    ComponentClass --> EmbeddingComponent["Return embedding component"]
    W2VComponent --> EmbeddingComponent
    FastTextComponent --> EmbeddingComponent
```

Sources: [hanlp/utils/component_util.py:14-186]()

The special handling for word embeddings in `component_util.py` allows users to directly load embedding files as components:

```python
# Loading embedding directly from path
word2vec = hanlp.load('path/to/embedding.txt')
```

When the system detects that a path points to a word embedding file, it automatically wraps it with the appropriate embedding component.

Sources: [hanlp/utils/component_util.py:54-67]()

## Implementation Details

### Building Embeddings

The `build_word2vec_with_vocab` function builds a PyTorch embedding layer from pre-trained embeddings and a vocabulary:

```python
def build_word2vec_with_vocab(embed, vocab, extend_vocab=True, unk=None, 
                             lowercase=False, trainable=False, 
                             init='zeros', normalize=None):
    # If embed is a string (path), load embeddings and create nn.Embedding
    # If embed is an integer, create randomly initialized nn.Embedding
    # Return the embedding layer
```

This function handles various options like extending the vocabulary, normalizing embeddings, and making embeddings trainable.

Sources: [hanlp/layers/embeddings/util.py:78-110]()

### Vocabulary Indexing

The `index_word2vec_with_vocab` function maps words in a vocabulary to their pre-trained embeddings:

```python
def index_word2vec_with_vocab(filepath, vocab, extend_vocab=True, unk=None,
                             lowercase=False, init='uniform', normalize=None):
    # Load pre-trained embeddings
    # Map vocabulary tokens to embeddings
    # Handle OOV tokens with initialization
    # Normalize if requested
    # Return the embedding matrix
```

Sources: [hanlp/layers/embeddings/util.py:14-75]()

## Summary

Word embeddings in HanLP provide flexible and powerful representations for text, with support for:

1. Pre-trained Word2Vec and FastText models
2. Advanced features like second channel and word dropout
3. Handling OOV words through Doc2Vec mode
4. Integration with the component system for easy use

These embeddings form the foundation for many higher-level NLP tasks in HanLP, providing rich semantic representations of words that can be used by downstream models.

---

# Page: Task-Specific Models

# Task-Specific Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hanlp/pretrained/ner.py](hanlp/pretrained/ner.py)
- [hanlp/pretrained/pos.py](hanlp/pretrained/pos.py)
- [hanlp/pretrained/sdp.py](hanlp/pretrained/sdp.py)
- [hanlp/pretrained/srl.py](hanlp/pretrained/srl.py)
- [hanlp/pretrained/tok.py](hanlp/pretrained/tok.py)

</details>



This page documents the various task-specific pre-trained models available in HanLP. Task-specific models focus on a single NLP task (such as tokenization or POS tagging), in contrast to the multi-task learning models covered in [Multi-Task Learning](#3) and [Pre-trained MTL Models](#3.2).

## Overview of Task-Specific Models

HanLP provides a comprehensive collection of pre-trained models for various NLP tasks, supporting multiple languages (primarily Chinese and English) and trained on different datasets. These models implement different neural architectures, including convolutional networks, recurrent networks, and transformer-based models.

```mermaid
graph TD
    subgraph "Task-Specific Models"
        TOK["Tokenization Models"]
        POS["Part-of-Speech Tagging Models"]
        NER["Named Entity Recognition Models"]
        SDP["Semantic Dependency Parsing Models"]
        SRL["Semantic Role Labeling Models"]
    end

    subgraph "Model Architectures"
        CONV["Convolutional Networks"]
        RNN["Recurrent Networks"]
        BERT["BERT"]
        ALBERT["ALBERT"]
        ELECTRA["ELECTRA"]
        BIAFFINE["Biaffine Networks"]
    end

    TOK --> CONV
    TOK --> BERT
    TOK --> ALBERT
    TOK --> ELECTRA
    
    POS --> RNN
    POS --> ALBERT
    POS --> ELECTRA
    
    NER --> BERT
    NER --> ALBERT
    NER --> ELECTRA
    
    SDP --> BIAFFINE
    SDP --> ELECTRA
    
    SRL --> ELECTRA
```

Sources: [hanlp/pretrained/tok.py](). [hanlp/pretrained/pos.py](). [hanlp/pretrained/ner.py](). [hanlp/pretrained/sdp.py](). [hanlp/pretrained/srl.py]().

## Model Loading Mechanism

Task-specific models in HanLP are loaded using the `hanlp.load()` function, which takes either a model identifier string or a direct path to a model. Model identifiers map to URL constants defined in the respective pretrained module files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        USER["User Request for Model"]
    end
    
    subgraph "Code Entity Space"
        HANLP_LOAD["hanlp.load()"]
        MODEL_CONSTANTS["Model Constants"]
        URLS["Model URLs"]
        COMPONENTS["Component Classes"]
    end
    
    USER --> HANLP_LOAD
    HANLP_LOAD --> MODEL_CONSTANTS
    MODEL_CONSTANTS --> URLS
    URLS --download--> COMPONENTS
    
    subgraph "Pretrained Module"
        TOK_PY["hanlp.pretrained.tok"]
        POS_PY["hanlp.pretrained.pos"]
        NER_PY["hanlp.pretrained.ner"]
        SDP_PY["hanlp.pretrained.sdp"]
        SRL_PY["hanlp.pretrained.srl"]
    end
    
    MODEL_CONSTANTS -.defined in.-> TOK_PY
    MODEL_CONSTANTS -.defined in.-> POS_PY
    MODEL_CONSTANTS -.defined in.-> NER_PY
    MODEL_CONSTANTS -.defined in.-> SDP_PY
    MODEL_CONSTANTS -.defined in.-> SRL_PY
```

Sources: [hanlp/pretrained/tok.py](). [hanlp/pretrained/pos.py](). [hanlp/pretrained/ner.py](). [hanlp/pretrained/sdp.py](). [hanlp/pretrained/srl.py]().

## Tokenization Models

HanLP provides a variety of tokenization models trained on different datasets and using different architectures. These models specialize in Chinese word segmentation (CWS) and multilingual tokenization.

### Chinese Word Segmentation Models

| Model ID | Architecture | Dataset | Performance | Description |
|----------|-------------|---------|-------------|-------------|
| `SIGHAN2005_PKU_CONVSEG` | Convolutional | SIGHAN2005 PKU | - | Convolutional model for Chinese word segmentation |
| `SIGHAN2005_MSR_CONVSEG` | Convolutional | SIGHAN2005 MSR | - | Convolutional model without CRF and embeddings |
| `CTB6_CONVSEG` | Convolutional | CTB6 | - | Convolutional model without word embeddings or CRF |
| `PKU_NAME_MERGED_SIX_MONTHS_CONVSEG` | Convolutional | PKU98 | - | Model with family and given names merged |
| `LARGE_ALBERT_BASE` | ALBERT | Large corpus | - | ALBERT model trained on a large dataset |
| `SIGHAN2005_PKU_BERT_BASE_ZH` | BERT | SIGHAN2005 PKU | - | BERT base model for Chinese word segmentation |
| `COARSE_ELECTRA_SMALL_ZH` | ELECTRA | Coarse-grained corpus | P: 98.34%, R: 98.38%, F1: 98.36% | Small ELECTRA model for coarse-grained segmentation |
| `FINE_ELECTRA_SMALL_ZH` | ELECTRA | Fine-grained corpus | P: 98.14%, R: 98.07%, F1: 98.11% | Small ELECTRA model for fine-grained segmentation |
| `CTB9_TOK_ELECTRA_SMALL` | ELECTRA | CTB9 | P: 97.15%, R: 97.36%, F1: 97.26% | Small ELECTRA model trained on CTB9 |
| `CTB9_TOK_ELECTRA_BASE` | ELECTRA | CTB9 | P: 97.62%, R: 97.67%, F1: 97.65% | Base ELECTRA model trained on CTB9 |
| `CTB9_TOK_ELECTRA_BASE_CRF` | ELECTRA + CRF | CTB9 | P: 97.68%, R: 97.71%, F1: 97.69% | Base ELECTRA model with CRF trained on CTB9 |
| `MSR_TOK_ELECTRA_BASE_CRF` | ELECTRA + CRF | MSR | P: 98.71%, R: 98.64%, F1: 98.68% | Base ELECTRA model with CRF trained on MSR dataset |

### Multilingual Tokenization Models

| Model ID | Architecture | Languages | Performance | Description |
|----------|-------------|-----------|-------------|-------------|
| `UD_TOK_MMINILMV2L6` | mMiniLMv2 L6 | 130 languages | P: 94.99%, R: 94.74%, F1: 94.86% | Multilingual tokenizer based on the L6xH384 architecture |
| `UD_TOK_MMINILMV2L12` | mMiniLMv2 L12 | 130 languages | P: 95.41%, R: 95.25%, F1: 95.33% | Multilingual tokenizer based on the L12xH384 architecture |

Sources: [hanlp/pretrained/tok.py:6-48]()

```mermaid
graph TD
    subgraph "Tokenization Models"
        subgraph "Chinese Word Segmentation"
            CONV["Convolutional Models"]
            BERT["BERT Models"]
            ALBERT["ALBERT Models"]
            ELECTRA["ELECTRA Models"]
        end
        
        subgraph "Multilingual"
            MMINILM["mMiniLMv2 Models"]
        end
    end
    
    CONV --> PKU_CONV["SIGHAN2005_PKU_CONVSEG"]
    CONV --> MSR_CONV["SIGHAN2005_MSR_CONVSEG"]
    CONV --> CTB6_CONV["CTB6_CONVSEG"]
    CONV --> PKU_NAME["PKU_NAME_MERGED_SIX_MONTHS"]
    
    BERT --> SIG_BERT["SIGHAN2005_PKU_BERT_BASE_ZH"]
    
    ALBERT --> LARGE_ALB["LARGE_ALBERT_BASE"]
    
    ELECTRA --> COARSE["COARSE_ELECTRA_SMALL_ZH"]
    ELECTRA --> FINE["FINE_ELECTRA_SMALL_ZH"]
    ELECTRA --> CTB9_S["CTB9_TOK_ELECTRA_SMALL"]
    ELECTRA --> CTB9_B["CTB9_TOK_ELECTRA_BASE"]
    ELECTRA --> CTB9_B_CRF["CTB9_TOK_ELECTRA_BASE_CRF"]
    ELECTRA --> MSR_B_CRF["MSR_TOK_ELECTRA_BASE_CRF"]
    
    MMINILM --> L6["UD_TOK_MMINILMV2L6"]
    MMINILM --> L12["UD_TOK_MMINILMV2L12"]
```

Sources: [hanlp/pretrained/tok.py:6-48]()

## Part-of-Speech Tagging Models

HanLP provides POS tagging models for both Chinese and English, using various neural architectures trained on different datasets.

| Model ID | Architecture | Dataset | Performance | Description |
|----------|-------------|---------|-------------|-------------|
| `CTB5_POS_RNN` | BiLSTM | CTB5 | - | BiLSTM model trained on CTB5 dataset |
| `CTB5_POS_RNN_FASTTEXT_ZH` | BiLSTM + FastText | CTB5 | - | BiLSTM model with FastText embeddings |
| `CTB9_POS_ALBERT_BASE` | ALBERT | CTB9 | - | ALBERT model (TensorFlow component) |
| `CTB9_POS_ELECTRA_SMALL_TF` | ELECTRA | CTB9 | Accuracy: 96.75% | Small ELECTRA model (TensorFlow component) |
| `CTB9_POS_ELECTRA_SMALL` | ELECTRA | CTB9 | Accuracy: 96.26% | Small ELECTRA model for CTB9 |
| `CTB9_POS_RADICAL_ELECTRA_SMALL` | ELECTRA + Radical | CTB9 | Accuracy: 96.14% | ELECTRA model with radical embeddings |
| `C863_POS_ELECTRA_SMALL` | ELECTRA | 863 Corpus | Accuracy: 95.19% | Small ELECTRA model for Chinese 863 corpus |
| `PKU_POS_ELECTRA_SMALL` | ELECTRA | PKU | Accuracy: 97.55% | Small ELECTRA model for PKU corpus |
| `PTB_POS_RNN_FASTTEXT_EN` | BiLSTM + FastText | PTB | - | BiLSTM model with FastText embeddings for English |

Sources: [hanlp/pretrained/pos.py:6-25]()

```mermaid
graph TD
    subgraph "POS Tagging Models"
        subgraph "Chinese Models"
            RNN_ZH["RNN-based Models"]
            TRANSFORMER_ZH["Transformer-based Models"]
        end
        
        subgraph "English Models"
            RNN_EN["RNN-based Models"]
        end
    end
    
    RNN_ZH --> CTB5_RNN["CTB5_POS_RNN"]
    RNN_ZH --> CTB5_RNN_FT["CTB5_POS_RNN_FASTTEXT_ZH"]
    
    TRANSFORMER_ZH --> CTB9_ALB["CTB9_POS_ALBERT_BASE"]
    TRANSFORMER_ZH --> CTB9_ELE_TF["CTB9_POS_ELECTRA_SMALL_TF"]
    TRANSFORMER_ZH --> CTB9_ELE["CTB9_POS_ELECTRA_SMALL"]
    TRANSFORMER_ZH --> CTB9_RAD["CTB9_POS_RADICAL_ELECTRA_SMALL"]
    TRANSFORMER_ZH --> C863["C863_POS_ELECTRA_SMALL"]
    TRANSFORMER_ZH --> PKU["PKU_POS_ELECTRA_SMALL"]
    
    RNN_EN --> PTB_RNN_FT["PTB_POS_RNN_FASTTEXT_EN"]
```

Sources: [hanlp/pretrained/pos.py:6-25]()

## Named Entity Recognition Models

HanLP provides NER models for both Chinese and English, with different transformer-based architectures.

| Model ID | Architecture | Dataset | Entity Types | Description |
|----------|-------------|---------|--------------|-------------|
| `MSRA_NER_BERT_BASE_ZH` | BERT | MSRA | 3 types | BERT base model for Chinese NER |
| `MSRA_NER_ALBERT_BASE_ZH` | ALBERT | MSRA | 3 types | ALBERT base model for Chinese NER |
| `MSRA_NER_ELECTRA_SMALL_ZH` | ELECTRA | MSRA | 26 types | ELECTRA small model for Chinese NER with F1 = 95.16% |
| `CONLL03_NER_BERT_BASE_CASED_EN` | BERT | CoNLL03 | Standard | BERT base cased model for English NER |

Sources: [hanlp/pretrained/ner.py:6-14]()

```mermaid
graph TD
    subgraph "Named Entity Recognition Models"
        subgraph "Chinese NER Models"
            BERT_ZH["BERT-based"]
            ALBERT_ZH["ALBERT-based"]
            ELECTRA_ZH["ELECTRA-based"]
        end
        
        subgraph "English NER Models"
            BERT_EN["BERT-based"]
        end
    end
    
    BERT_ZH --> MSRA_BERT["MSRA_NER_BERT_BASE_ZH"]
    ALBERT_ZH --> MSRA_ALBERT["MSRA_NER_ALBERT_BASE_ZH"]
    ELECTRA_ZH --> MSRA_ELECTRA["MSRA_NER_ELECTRA_SMALL_ZH"]
    BERT_EN --> CONLL_BERT["CONLL03_NER_BERT_BASE_CASED_EN"]
```

Sources: [hanlp/pretrained/ner.py:6-14]()

## Semantic Dependency Parsing Models

HanLP provides semantic dependency parsing models for both Chinese and English, implementing Biaffine and ELECTRA architectures.

| Model ID | Architecture | Dataset | Performance | Description |
|----------|-------------|---------|-------------|-------------|
| `SEMEVAL16_NEWS_BIAFFINE_ZH` | Biaffine | SemEval16 News | - | Biaffine SDP model for Chinese news |
| `SEMEVAL16_TEXT_BIAFFINE_ZH` | Biaffine | SemEval16 Text | - | Biaffine SDP model for Chinese text |
| `SEMEVAL16_ALL_ELECTRA_SMALL_ZH` | ELECTRA | SemEval16 (News+Text) | UF: 83.03%, LF: 72.58% | ELECTRA-based SDP model for Chinese |
| `SEMEVAL15_PAS_BIAFFINE_EN` | Biaffine | SemEval15 PAS | - | Biaffine SDP model for English PAS |
| `SEMEVAL15_PSD_BIAFFINE_EN` | Biaffine | SemEval15 PSD | - | Biaffine SDP model for English PSD |
| `SEMEVAL15_DM_BIAFFINE_EN` | Biaffine | SemEval15 DM | - | Biaffine SDP model for English DM |

Sources: [hanlp/pretrained/sdp.py:6-20]()

```mermaid
graph TD
    subgraph "Semantic Dependency Parsing Models"
        subgraph "Chinese SDP Models"
            BIAFFINE_ZH["Biaffine Models"]
            ELECTRA_ZH["ELECTRA Models"]
        end
        
        subgraph "English SDP Models"
            BIAFFINE_EN["Biaffine Models"]
        end
    end
    
    BIAFFINE_ZH --> NEWS["SEMEVAL16_NEWS_BIAFFINE_ZH"]
    BIAFFINE_ZH --> TEXT["SEMEVAL16_TEXT_BIAFFINE_ZH"]
    ELECTRA_ZH --> ALL["SEMEVAL16_ALL_ELECTRA_SMALL_ZH"]
    
    BIAFFINE_EN --> PAS["SEMEVAL15_PAS_BIAFFINE_EN"]
    BIAFFINE_EN --> PSD["SEMEVAL15_PSD_BIAFFINE_EN"]
    BIAFFINE_EN --> DM["SEMEVAL15_DM_BIAFFINE_EN"]
```

Sources: [hanlp/pretrained/sdp.py:6-20]()

## Semantic Role Labeling Models

HanLP provides a semantic role labeling model for Chinese based on the ELECTRA architecture.

| Model ID | Architecture | Dataset | Performance | Description |
|----------|-------------|---------|-------------|-------------|
| `CPB3_SRL_ELECTRA_SMALL` | ELECTRA | CPB3 | P: 75.87%, R: 76.24%, F1: 76.05% | Small ELECTRA model for Chinese SRL |

Sources: [hanlp/pretrained/srl.py:6-8]()

## Model Selection Guidelines

When selecting a task-specific model in HanLP, consider the following factors:

1. **Task Requirements**:
   - Choose the appropriate model for your specific NLP task (tokenization, POS tagging, NER, etc.)
   - Consider whether you need a single-task model or if a multi-task model would be more appropriate

2. **Language and Dataset**:
   - Select a model trained on data from your target language and domain
   - For Chinese, consider the specific segmentation standard (CTB, MSR, PKU, etc.) that matches your requirements

3. **Model Architecture**:
   - Newer transformer-based models (BERT, ALBERT, ELECTRA) generally offer better performance
   - ELECTRA models typically provide the best performance-to-size ratio
   - For resource-constrained environments, consider smaller models like ELECTRA-small

4. **Performance vs. Speed Trade-off**:
   - Larger models generally offer better performance but require more computational resources
   - For production environments, consider the balance between accuracy and inference speed

5. **Special Requirements**:
   - For multilingual tokenization, use the mMiniLMv2 models
   - For fine-grained vs. coarse-grained Chinese word segmentation, select the appropriate specialized model

Sources: [hanlp/pretrained/tok.py](). [hanlp/pretrained/pos.py](). [hanlp/pretrained/ner.py](). [hanlp/pretrained/sdp.py](). [hanlp/pretrained/srl.py]().

---

# Page: APIs and Interfaces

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

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/annotations/pos/863.md](docs/annotations/pos/863.md)
- [docs/annotations/pos/pku.md](docs/annotations/pos/pku.md)
- [docs/annotations/srl/cpb.md](docs/annotations/srl/cpb.md)
- [docs/api/common/index.md](docs/api/common/index.md)
- [docs/api/hanlp/index.md](docs/api/hanlp/index.md)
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
- [tests/test_mtl.py](tests/test_mtl.py)

</details>



This page documents the Python API for HanLP, which provides a programmatic interface to access HanLP's Natural Language Processing functionality directly in Python applications. This is the primary method for integrating HanLP's capabilities into Python workflows, as opposed to using the [RESTful API](#6.2).

## Overview

The HanLP Python API is designed to make sophisticated NLP capabilities accessible to developers while maintaining high performance. It provides access to both single-task models and multi-task learning (MTL) systems.

```mermaid
graph TD
    subgraph "Python API Interface"
        load["hanlp.load()"] --> component[HanLP Component]
        component --> predict["component(text)"]
        predict --> doc[Document]
    end
    
    subgraph "Component Types"
        component --> SingleTask[Single Task Component]
        component --> MTL[Multi-Task Learning]
        component --> Pipeline[Pipeline Component]
    end
    
    subgraph "Results Processing"
        doc --> visualization[pretty_print()]
        doc --> dict_output[to_dict()]
        doc --> json_output[to_json()]
    end
    
    classDef interface fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class load,predict,component interface;
```

Sources: 
- [hanlp/__init__.py:13-44]()
- [docs/tutorial.md:98-127]()

## Core Functions

The HanLP Python API provides two primary functions:

1. `hanlp.load()`: Loads a pre-trained component from an identifier or local path
2. `hanlp.pipeline()`: Creates a pipeline of components (primarily for Keras-based components)

### hanlp.load()

The `hanlp.load()` function is the main entry point for accessing HanLP's NLP functionality. It loads a pretrained component based on an identifier or local path.

```python
def load(save_dir: str, verbose=None, **kwargs) -> hanlp.common.component.Component:
    """Load a pretrained component from an identifier.
    """
```

Parameters:
- `save_dir`: The identifier to the saved component or a remote URL/local path
- `verbose`: Whether to print loading progress
- `**kwargs`: Additional arguments passed to the component loader

Important keyword arguments:
- `devices`: Specifies which GPU devices to use (important for hardware acceleration)

Sources:
- [hanlp/__init__.py:13-44]()

### Component System

All components loaded through `hanlp.load()` derive from the `Component` base class and include specialized implementations like `TorchComponent` and `MultiTaskLearning`.

```mermaid
classDiagram
    Component <|-- TorchComponent
    Component <|-- Pipeline
    TorchComponent <|-- TransformerComponent
    TorchComponent <|-- MultiTaskLearning
    TorchComponent <|-- TransformerTaggingTokenizer
    TorchComponent <|-- SpanBIOSemanticRoleLabeler
    TorchComponent <|-- CRFConstituencyParser
    TorchComponent <|-- SpanRankingSemanticRoleLabeler
    
    class Component {
        +predict()
        +__call__()
    }
    
    class TorchComponent {
        +model
        +device
        +fit()
        +evaluate()
        +save()
        +load()
    }
    
    class MultiTaskLearning {
        +tasks
        +load_vocabs()
        +save_vocabs()
        +forward()
    }
    
    class TransformerTaggingTokenizer {
        +dict_force
        +dict_combine
        +build_dataset()
        +predict()
    }
```

Sources:
- [hanlp/components/tokenizers/transformer.py:21-239]()
- [hanlp/components/mtl/tasks/srl/bio_srl.py:22-127]()
- [hanlp/components/srl/span_bio/span_bio.py:33-385]()
- [hanlp/components/parsers/constituency/crf_constituency_parser.py:27-323]()

## Basic Usage

Here's a typical pattern for using the Python API:

1. Load a model with `hanlp.load()`
2. Call the loaded component with text input
3. Process the returned `Document` object

```python
import hanlp
HanLP = hanlp.load('model_identifier')
doc = HanLP('Text to process')
print(doc)  # View as dictionary
doc.pretty_print()  # Visualize annotations
```

The return value is a `Document` object that acts as a specialized dictionary, with task names as keys and task outputs as values.

### Input Formats

The API supports several input formats:

| Input Type | Description | Example |
|------------|-------------|---------|
| String | Single sentence/document | `HanLP('单个句子')` |
| List of strings | Multiple sentences/documents | `HanLP(['句子1', '句子2'])` |
| List of tokens | Pre-tokenized text (with `skip_tasks='tok*'`) | `HanLP([['我', '爱', '北京']], skip_tasks='tok*')` |

Sources:
- [docs/tutorial.md:98-127]()
- [docs/data_format.md:17-65]()
- [tests/test_mtl.py:13-108]()

## Multi-Task Learning

The Multi-Task Learning (MTL) models are a powerful feature of HanLP, allowing multiple NLP tasks to be performed with a single model call.

```mermaid
graph TD
    subgraph "MTL Data Flow"
        InputText["Input Text"] --> EncoderLayer["Shared Encoder Layer"]
        EncoderLayer --> TaskA["Task A Decoder"]
        EncoderLayer --> TaskB["Task B Decoder"]
        EncoderLayer --> TaskC["Task C Decoder"]
        TaskA --> ResultA["Task A Results"]
        TaskB --> ResultB["Task B Results"]
        TaskC --> ResultC["Task C Results"]
        ResultA --> Document
        ResultB --> Document
        ResultC --> Document
    end
    
    subgraph "Task Selection"
        MTL["HanLP Object"] -- "tasks='tok,pos'" --> SelectedTasks["Selected Tasks"]
        MTL -- "skip_tasks='ner,srl'" --> SkippedTasks["Skipped Tasks"]
    end
```

When using MTL models, you can:

1. Select specific tasks to run using the `tasks` parameter
2. Skip specific tasks using the `skip_tasks` parameter
3. Access task-specific components with dictionary-like syntax: `HanLP['tok']`

Example with task selection:
```python
doc = HanLP(['In 2021, HanLP delivers NLP capabilities.'], tasks='tok,pos')
```

Sources:
- [docs/tutorial.md:105-130]()
- [plugins/hanlp_demo/hanlp_demo/zh/demo_del_tasks.py:1-20]()
- [tests/test_mtl.py:42-58]()

## Working with Tokenization

Tokenization is a foundational task in NLP, and HanLP provides specialized tokenizers with dictionary customization features.

### Dictionary Integration

HanLP tokenizers support two special dictionaries for improved tokenization:

1. `dict_force`: High-priority dictionary that takes precedence over model predictions
2. `dict_combine`: Low-priority dictionary that combines tokens in model predictions

```python
tokenizer = HanLP['tok/fine']  # Access tokenizer from MTL model
tokenizer.dict_force = {'自然语义科技'}  # Force this as a single token
tokenizer.dict_combine = {'iPadPro'}  # Combine tokens into this
```

Sources:
- [hanlp/components/tokenizers/transformer.py:42-96]()
- [tests/test_mtl.py:79-88]()

## Processing Results

The `Document` object returned by HanLP is a specialized dictionary that offers several methods for accessing and visualizing results:

| Method | Description |
|--------|-------------|
| `doc['task']` | Access task results directly |
| `doc.to_dict()` | Convert to a regular Python dictionary |
| `doc.to_json()` | Convert to JSON string |
| `doc.pretty_print()` | Visualize annotations in a readable format |
| `doc.squeeze()` | Simplify structure for single-sentence inputs |

### Task Output Formats

The output format varies by task according to this naming convention:

| Task Key | Description | Output Format |
|----------|-------------|---------------|
| tok | Tokenization | List of tokens |
| pos | Part-of-Speech Tagging | List of tags |
| ner | Named Entity Recognition | List of (entity, type, begin, end) tuples |
| dep | Dependency Parsing | List of (head, relation) tuples |
| con | Constituency Parsing | Bracketed constituents |
| srl | Semantic Role Labeling | List of (arg/pred, label, begin, end) tuples |
| sdp | Semantic Dependency Parsing | List of (head, relation) tuples |

Sources:
- [docs/data_format.md:71-115]()
- [docs/tutorial.md:79-101]()

## Hardware Acceleration

The Python API supports hardware acceleration on:

1. NVIDIA GPUs via CUDA
2. Apple Silicon M1/M2 chips
3. CPU-only environments

You can specify which devices to use when loading a model:

```python
# Use the first GPU
model = hanlp.load('model_id', devices=0)

# Use multiple GPUs with data parallelization
model = hanlp.load('model_id', devices=[0, 1])
```

Sources:
- [docs/install.md:57-71]()
- [hanlp/__init__.py:13-44]()

## Resource Management

HanLP automatically handles the downloading and caching of models. Models are downloaded to the directory specified by the `HANLP_HOME` environment variable (defaults to `~/.hanlp`).

```mermaid
graph LR
    subgraph "Model Loading Process"
        LoadCall["hanlp.load()"] --> CheckCache["Check Local Cache"]
        CheckCache -- "Not Found" --> Download["Download Model"]
        CheckCache -- "Found" --> LoadModel["Load Model"]
        Download --> SaveCache["Save to Cache"]
        SaveCache --> LoadModel
        LoadModel --> ReturnComponent["Return Component"]
    end
    
    subgraph "Resource Locations"
        ReturnComponent -.-> ModelResources["HanLP Models\n~/.hanlp/"]
        ReturnComponent -.-> TransformerResources["Transformer Models\n~/.cache/huggingface/"]
    end
```

Sources:
- [docs/install.md:79-121]()

## Advanced Usage

### Component Configuration

Components loaded with `hanlp.load()` can be customized through configuration parameters:

```python
component = hanlp.load('model_id', output_spans=True)  # Configure tokenizer to output spans
```

### Offline Usage

For servers without internet access, you can copy the following directories:
- `~/.hanlp`: The home directory for HanLP models
- `~/.cache/huggingface`: The home directory for Hugging Face Transformers

Sources:
- [docs/install.md:115-121]()
- [hanlp/components/tokenizers/transformer.py:217-228]()

## Common Issues and Solutions

### Model Download Errors

If auto-download of models fails:
1. Retry as the server might be busy
2. Manually download the ZIP file to the path shown in the error message
3. Use a mirror site which might be faster in your region

### Import Errors

If you encounter import errors related to TensorFlow or fastText, install the full version:

```bash
pip install hanlp[full]
```

Sources:
- [docs/install.md:84-134]()

---

# Page: RESTful API

# RESTful API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api/restful_java.md](docs/api/restful_java.md)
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



The HanLP RESTful API provides a lightweight alternative to the Native Python API for accessing HanLP's natural language processing capabilities. This HTTP-based interface allows applications to leverage powerful NLP functionalities without the need to set up deep learning environments or handle large model files, making it ideal for mobile applications, web services, cross-language integrations, and rapid development scenarios.

For information about the native Python API, see [Python API](#6.1).

## Architecture Overview

HanLP's RESTful API follows a client-server architecture where the NLP processing is performed on remote servers, and clients interact through HTTP requests.

### RESTful API Architecture

```mermaid
graph TD
    Client["Client Applications"] --> |"HTTP Requests"|API["HanLP RESTful API"]
    API --> |"Process Requests"|Server["HanLP Server"]
    Server --> |"Load Models"|Models["Pre-trained Models"]
    Server --> |"Return Results"|API
    API --> |"JSON Response"|Client

    subgraph "Client Side"
        ClientLibraries["Client Libraries"]
        ClientLibraries --> |"Python"|PythonClient["HanLPClient (Python)"]
        ClientLibraries --> |"Java"|JavaClient["HanLPClient (Java)"]
        ClientLibraries --> |"Golang"|GoClient["HanLPClient (Go)"]
        PythonClient --> Client
        JavaClient --> Client
        GoClient --> Client
    end

    subgraph "Server Side"
        Models --> |"Powers"|NLPTasks["NLP Tasks"]
        NLPTasks --> |"Tokenization"|Tokenization["tok"]
        NLPTasks --> |"POS Tagging"|POS["pos"]
        NLPTasks --> |"Named Entity Recognition"|NER["ner"]
        NLPTasks --> |"Dependency Parsing"|DEP["dep"]
        NLPTasks --> |"More Tasks..."|MoreTasks["..."]
    end
```

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py](), [README.md:66-71]()

## Client Libraries

HanLP provides official client libraries for Python, Java, and Golang to simplify integration with the RESTful API.

### Python Client

The Python client offers the most comprehensive support for all API features.

#### Installation and Setup

```bash
pip install hanlp_restful
```

```python
from hanlp_restful import HanLPClient
HanLP = HanLPClient('https://www.hanlp.com/api', auth=None, language='zh')
```

Parameters:
- `url`: API endpoint URL
- `auth`: Authentication key (optional)
- `language`: Default language for requests (e.g., 'zh' for Chinese, 'mul' for multilingual)
- `timeout`: Request timeout in seconds (default: 60)
- `verify`: Enable/disable SSL certificate verification (default: True)

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:37-61](), [plugins/hanlp_restful/setup.py:10-38]()

### Java Client

#### Installation and Setup

Add the following dependency to your Maven `pom.xml`:

```xml
<dependency>
    <groupId>com.hankcs.hanlp.restful</groupId>
    <artifactId>hanlp-restful</artifactId>
    <version>0.0.15</version>
</dependency>
```

```java
HanLPClient client = new HanLPClient("https://www.hanlp.com/api", null);
```

Parameters:
- `url`: API endpoint URL
- `auth`: Authentication key (optional)
- `language`: Default language (optional)
- `timeout`: Request timeout in seconds (default: 5)

Sources: [plugins/hanlp_restful_java/pom.xml:6-10](), [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java:46-68]()

### Golang Client

```bash
go get -u github.com/hankcs/gohanlp@main
```

```go
HanLP := hanlp.HanLPClient(hanlp.WithAuth(""), hanlp.WithLanguage("zh"))
```

Sources: [README.md:85-91]()

## Client Class Structure

The client libraries implement similar interfaces across different languages:

```mermaid
classDiagram
    class HanLPClient {
        +url: String
        +auth: String
        +language: String
        +timeout: int
        +parse(text, tokens, tasks, skip_tasks, language): Document
        +tokenize(text, coarse, language): List[List[String]]
        +text_style_transfer(text, target_style, language): String
        +semantic_textual_similarity(text, language): float
        +coreference_resolution(text, tokens, speakers, language): Object
        +abstract_meaning_representation(text, tokens, language): Object
        +keyphrase_extraction(text, topk, language): Map
        +extractive_summarization(text, topk, language): Map
        +abstractive_summarization(text, language): String
        +grammatical_error_correction(text, language): String
        +text_classification(text, model, topk, prob): Object
        +sentiment_analysis(text, language): float
        +language_identification(text, topk, prob): Object
    }
```

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:37-585](), [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java:32-558]()

## Authentication

The RESTful API supports both anonymous access (with limited quotas) and authenticated access:

1. Anonymous access:
   ```python
   HanLP = HanLPClient('https://www.hanlp.com/api', auth=None)
   ```

2. Authenticated access:
   ```python
   HanLP = HanLPClient('https://www.hanlp.com/api', auth='your-auth-key')
   ```

3. Using environment variable:
   ```
   # Set environment variable
   export HANLP_AUTH=your-auth-key
   
   # No need to specify auth in code
   HanLP = HanLPClient('https://www.hanlp.com/api')
   ```

For production usage, it's recommended to [obtain an API key](https://bbs.hanlp.com/t/hanlp2-1-restful-api/53) to avoid quota limitations.

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:39-61](), [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java:48-53](), [README.md:70-71]()

## API Methods

### Core Method: parse()

The `parse()` method is the primary interface to all NLP functionalities. It can process raw text or pre-tokenized input and perform multiple NLP tasks in a single request.

#### Python Implementation

```python
def parse(self,
          text: Union[str, List[str]] = None,
          tokens: List[List[str]] = None,
          tasks: Optional[Union[str, List[str]]] = None,
          skip_tasks: Optional[Union[str, List[str]]] = None,
          language: str = None,
          ) -> Document
```

#### Java Implementation

```java
public Map<String, List> parse(String text, String[] tasks, String[] skipTasks) throws IOException
public Map<String, List> parse(String[] sentences, String[] tasks, String[] skipTasks) throws IOException
public Map<String, List> parse(String[][] tokens, String[] tasks, String[] skipTasks) throws IOException
```

#### Parameters

- `text`: A document (string) or a list of sentences (list of strings)
- `tokens`: Pre-tokenized input as a list of sentences where each sentence is a list of tokens
- `tasks`: The tasks to perform (e.g., 'tok', 'pos', 'ner', 'dep')
- `skip_tasks`: Tasks to skip (e.g., 'tok/fine')
- `language`: The language of the input (defaults to the client's language setting)

#### Task Selection Examples

```python
# Process all tasks
doc = HanLP.parse('2021年HanLPv2.1为生产环境带来次世代最先进的多语种NLP技术。')

# Run only POS tagging and NER
doc = HanLP.parse('2021年HanLPv2.1为生产环境带来次世代最先进的多语种NLP技术。', 
                  tasks=['pos', 'ner'])

# Skip fine-grained tokenization
doc = HanLP.parse('2021年HanLPv2.1为生产环境带来次世代最先进的多语种NLP技术。', 
                  skip_tasks='tok/fine')
```

#### Response Format

The `parse()` method returns a `Document` object containing structured analysis results:

```json
{
  "tok/fine": [
    ["2021年", "HanLPv2.1", "为", "生产", "环境", "带来", "次", "世代", "最", "先进", "的", "多", "语种", "NLP", "技术", "。"]
  ],
  "pos/ctb": [
    ["NT", "NR", "P", "NN", "NN", "VV", "JJ", "NN", "AD", "JJ", "DEG", "CD", "NN", "NR", "NN", "PU"]
  ],
  "ner/ontonotes": [
    [["2021年", "DATE", 0, 1], ["HanLPv2.1", "ORG", 1, 2]]
  ]
}
```

In Python, the `Document` object supports pretty printing for visualization:

```python
doc.pretty_print()
```

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:63-120](), [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java:80-155](), [README.md:167-221](), [README.md:223-258]()

### Request-Response Flow

```mermaid
sequenceDiagram
    participant Client as Client
    participant Server as HanLP Server
    participant Models as NLP Models
    
    Client->>Server: HTTP POST /parse {text, tasks, language}
    Server->>Models: Process text with requested tasks
    Models-->>Server: Return analysis results
    Server-->>Client: JSON response
    Client->>Client: Convert JSON to Document object
```

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:113-120](), [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java:80-83]()

### Task-Specific Methods

The client libraries provide specialized methods for individual NLP tasks, offering simpler interfaces when only one type of analysis is needed.

#### tokenize()

Splits text into tokens.

```python
def tokenize(self, text: Union[str, List[str]], coarse: Optional[bool] = None, language=None) -> List[List[str]]
```

```python
HanLP.tokenize('商品和服务。')  # [['商品', '和', '服务', '。']]
HanLP.tokenize('商品和服务。', coarse=True)  # Use coarse-grained tokenization
```

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:275-328](), [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java:165-192]()

#### text_style_transfer()

Changes the style of text while preserving content.

```python
def text_style_transfer(self, text: Union[str, List[str]], target_style: str, language: str = None) -> Union[str, List[str]]
```

```python
HanLP.text_style_transfer('国家对中石油抱有很大的期望.', target_style='gov_doc')  
# '国家对中石油寄予厚望。'
```

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:170-201](), [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java:201-225]()

#### semantic_textual_similarity()

Calculates similarity between texts.

```python
def semantic_textual_similarity(self, text: Union[Tuple[str, str], List[Tuple[str, str]]], language: str = None) -> Union[float, List[float]]
```

```python
HanLP.semantic_textual_similarity(('看图猜一电影名', '看图猜电影'))  # 0.9764469
```

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:203-230](), [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java:285-307]()

#### coreference_resolution()

Identifies mentions that refer to the same entities.

```python
def coreference_resolution(self, text: Optional[str] = None, tokens: Optional[List[List[str]]] = None, speakers: Optional[List[str]] = None, language: Optional[str] = None)
```

```python
HanLP.coreference_resolution('我姐送我她的猫。我很喜欢它。')
# {'clusters': [[['我', 0, 1], ['我', 3, 4], ['我', 8, 9]], 
#               [['我姐', 0, 2], ['她', 4, 5]], 
#               [['她的猫', 4, 7], ['它', 11, 12]]],
#  'tokens': ['我', '姐', '送', '我', '她', '的', '猫', '。', '我', '很', '喜欢', '它', '。']}
```

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:232-273](), [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java:316-362]()

#### Other Task-Specific Methods

The client libraries also provide methods for:

- `abstract_meaning_representation()` - Generates AMR graphs
- `keyphrase_extraction()` - Extracts key phrases from text
- `extractive_summarization()` - Extracts important sentences
- `abstractive_summarization()` - Generates a concise summary
- `grammatical_error_correction()` - Corrects grammar errors
- `text_classification()` - Classifies text into categories
- `sentiment_analysis()` - Analyzes sentiment
- `language_identification()` - Identifies language

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:330-585](), [plugins/hanlp_restful_java/src/main/java/com/hankcs/hanlp/restful/HanLPClient.java:387-557]()

## Error Handling

The RESTful API uses standard HTTP status codes to indicate errors:

| Status Code | Meaning | Common Cause |
|-------------|---------|--------------|
| 400 | Bad Request | Invalid input (e.g., text too long, unsupported language) |
| 401 | Unauthorized | Missing or invalid authentication |
| 422 | Unprocessable Entity | Malformed JSON |
| 429 | Too Many Requests | Rate limit exceeded |

Python error handling example:

```python
try:
    result = HanLP.parse("example text")
except urllib.error.HTTPError as e:
    if e.code == 401:
        print("Authentication failed. Check your auth key.")
    elif e.code == 429:
        print("Rate limit exceeded. Try again later.")
    else:
        print(f"Error {e.code}: {e.reason}")
```

Java error handling example:

```java
try {
    Map<String, List> result = client.parse("example text");
} catch (IOException e) {
    // Handle HTTP errors
    System.err.println("API request failed: " + e.getMessage());
}
```

Sources: [plugins/hanlp_restful/hanlp_restful/__init__.py:99-111]()

## Best Practices

### Efficiency Considerations

- Process entire documents rather than individual sentences for better efficiency:
  ```python
  # Inefficient
  for sentence in sentences:
      HanLP.parse(sentence)
      
  # Efficient
  HanLP.parse(sentences)
  ```

- Use task-specific methods when only one analysis is needed:
  ```python
  # Instead of
  doc = HanLP.parse(text, tasks=['tok'])
  tokens = doc['tok/fine']
  
  # Use
  tokens = HanLP.tokenize(text)
  ```

### Language Support

- For multilingual support, specify `language='mul'`:
  ```python
  HanLP.tokenize([
      'In 2021, HanLPv2.1 delivers state-of-the-art multilingual NLP techniques.',
      '2021年、HanLPv2.1は次世代の最先端多言語NLP技術を本番環境に導入します。',
      '2021年 HanLPv2.1为生产环境带来次世代最先进的多语种NLP技术。'
  ], language='mul')
  ```

### Authentication

- For testing and development, anonymous access may be sufficient
- For production usage, obtain an authentication key to avoid quota limitations

Sources: [plugins/hanlp_restful/tests/test_client.py:27-40](), [README.md:70-71]()

## Comparison with Native API

| Feature | RESTful API | Native API |
|---------|-------------|------------|
| Installation Size | Few KB | GB (requires PyTorch/TensorFlow) |
| Setup Complexity | Simple | Requires Python environment and dependencies |
| Processing Location | Remote server | Local machine |
| Hardware Requirements | None (server-side) | Preferably GPU for optimal performance |
| Language Support | Any language with HTTP | Python only |
| Customization | Limited to provided models | Can train custom models |
| Performance | Network-dependent | Depends on local hardware |
| Usage Cost | May require subscription | Free (computing resources cost) |

Sources: [README.md:66-71](), [README.md:121-124]()

## Additional Resources

For more information and examples, refer to:
- [Client test cases](https://github.com/hankcs/HanLP/blob/master/plugins/hanlp_restful/tests/test_client.py)
- [Java client test cases](https://github.com/hankcs/HanLP/blob/master/plugins/hanlp_restful_java/src/test/java/com/hankcs/hanlp/restful/HanLPClientTest.java)
- [Data format documentation](https://hanlp.hankcs.com/docs/data_format.html)

Sources: [README.md:119](), [docs/api/restful_java.md:20-21]()