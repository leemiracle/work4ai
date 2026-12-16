<!-- source: DeepWiki mcp.deepwiki.com · repo HIT-SCIR/ltp · page 6 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/interface/README.md](python/interface/README.md)
- [python/interface/docs/quickstart.rst](python/interface/docs/quickstart.rst)
- [python/interface/examples/issues.py](python/interface/examples/issues.py)
- [python/interface/examples/simple.py](python/interface/examples/simple.py)
- [python/interface/ltp/generic.py](python/interface/ltp/generic.py)
- [python/interface/utils/upload_models.py](python/interface/utils/upload_models.py)
- [rust/ltp-cffi/src/model.rs](rust/ltp-cffi/src/model.rs)

</details>



This document provides comprehensive instructions on how to use the Language Technology Platform (LTP) for Chinese natural language processing tasks. It covers installation, basic usage patterns, available NLP tasks, and advanced features. For information about LTP's architecture and design principles, see [System Architecture](#2).

## Installation

LTP can be installed using pip with the following methods:

```bash
# Method 1: Using Tsinghua mirror (recommended for users in China)
# 1. Install PyTorch and Transformers dependencies
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple torch transformers
# 2. Install LTP
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple ltp ltp-core ltp-extension

# Method 2: Change to Tsinghua mirror globally, then install
# 1. Set global mirror
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
# 2. Install dependencies and LTP
pip install torch transformers
pip install ltp ltp-core ltp-extension
```

If you encounter any errors, try reinstalling using the commands above. If issues persist, please file a GitHub issue.

Sources: [README.md:66-78]()

## Model Selection and Loading

LTP provides multiple model variants offering different trade-offs between accuracy and speed:

| Model | CWS | POS | NER | SRL | DEP | SDP | Speed (sent/s) | Description |
|-------|-----|-----|-----|-----|-----|-----|---------------|-------------|
| Base | 98.7 | 98.5 | 95.4 | 80.6 | 89.5 | 75.2 | 39.12 | Most accurate neural model |
| Base1 | 99.22 | 98.73 | 96.39 | 79.28 | 89.57 | 76.57 | — | Specialized model |
| Base2 | 99.18 | 98.69 | 95.97 | 79.49 | 90.19 | 76.62 | — | Specialized model |
| Small | 98.4 | 98.2 | 94.3 | 78.4 | 88.3 | 74.7 | 43.13 | Good balance of speed and accuracy |
| Tiny | 96.8 | 97.1 | 91.6 | 70.9 | 83.8 | 70.1 | 53.22 | Fastest neural model |
| Legacy | 97.93 | 98.41 | 94.28 | — | — | — | 21,581.48 | Perceptron-based, extremely fast (16 threads) |

To load a model:

```python
import torch
from ltp import LTP

# Load a neural model (default is "small")
ltp = LTP("LTP/small")  # Options: "LTP/base", "LTP/small", "LTP/tiny"

# Alternatively, load a local model
# ltp = LTP("/path/to/your/model")  # Path should contain config.json and other model files

# Move model to GPU if available
if torch.cuda.is_available():
    ltp.to("cuda")

# Load legacy model for faster processing
legacy_ltp = LTP("LTP/legacy")
```

Sources: [README.md:84-96](), [README.md:146-158]()

## LTP Architecture and Pipeline

LTP's architecture organizes NLP tasks in a processing pipeline, with data flowing from basic tasks like word segmentation to more complex ones like dependency parsing.

```mermaid
graph LR
    Input["Chinese Text Input"] --> CWS["Chinese Word Segmentation (cws)"]
    CWS --> POS["Part-of-Speech Tagging (pos)"]
    POS --> NER["Named Entity Recognition (ner)"]
    NER --> SRL["Semantic Role Labeling (srl)"]
    SRL --> DEP["Dependency Parsing (dep)"]
    DEP --> SDP["Semantic Dependency Parsing (sdp)"]
    SDP --> SDPG["Semantic Dependency Graph (sdpg)"]
    
    subgraph "LTP Pipeline Flow"
        CWS
        POS
        NER
        SRL
        DEP
        SDP
        SDPG
    end
```

The model types and their supported tasks:

```mermaid
graph TB
    subgraph "LTP_Implementation_Types"
        Neural["Neural Implementation (PyTorch)"]
        Legacy["Legacy Implementation (Rust)"]
    end
    
    subgraph "LTP_Tasks"
        CWS["Chinese Word Segmentation (cws)"]
        POS["Part-of-Speech Tagging (pos)"]
        NER["Named Entity Recognition (ner)"]
        SRL["Semantic Role Labeling (srl)"]
        DEP["Dependency Parsing (dep)"]
        SDP["Semantic Dependency Parsing (sdp)"]
        SDPG["Semantic Dependency Graph (sdpg)"]
    end
    
    Neural --> CWS
    Neural --> POS
    Neural --> NER
    Neural --> SRL
    Neural --> DEP
    Neural --> SDP
    Neural --> SDPG
    
    Legacy --> CWS
    Legacy --> POS
    Legacy --> NER
```

Sources: [README.md:42-51]()

## Basic Usage

The main interface to LTP is the `pipeline` method, which processes text through a series of NLP tasks:

```python
# Process text with all available tasks
output = ltp.pipeline(
    ["他叫汤姆去拿外衣。"], 
    tasks=["cws", "pos", "ner", "srl", "dep", "sdp", "sdpg"]
)

# Access results using attribute notation
print(output.cws)  # Word segmentation results
print(output.pos)  # Part-of-speech tagging results

# Alternative access methods
print(output[0])       # Same as output.cws
print(output['cws'])   # Same as output.cws

# Convert to tuple format for unpacking
cws, pos, ner = ltp.pipeline(
    ["他叫汤姆去拿外衣。"], 
    tasks=["cws", "pos", "ner"]
).to_tuple()
```

Sources: [README.md:98-114](), [python/interface/ltp/generic.py:66-69]()

## Available Tasks

LTP supports the following NLP tasks:

### 1. Sentence Splitting

Split text into sentences:

```python
from ltp import StnSplit

splitter = StnSplit()
splitter.use_en = False  # Disable English sentence splitting

# Split a single text
sents = splitter.split("汤姆生病了。他去了医院。")
# Returns: ["汤姆生病了。", "他去了医院。"]

# Split multiple texts
sents = StnSplit().batch_split(["他叫汤姆去拿外衣。", "汤姆生病了。他去了医院。"])
# Returns: ["他叫汤姆去拿外衣。", "汤姆生病了。", "他去了医院。"]
```

Sources: [python/interface/examples/simple.py:5-24](), [python/interface/docs/quickstart.rst:22-42]()

### 2. Chinese Word Segmentation (CWS)

Divides Chinese text into words:

```python
from ltp import LTP

ltp = LTP("LTP/small")
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws"])
print(output.cws)
# Output: [['他', '叫', '汤姆', '去', '拿', '外衣', '。']]
```

Sources: [python/interface/docs/quickstart.rst:55-68]()

### 3. Part-of-Speech Tagging (POS)

Assigns part-of-speech tags to each word:

```python
from ltp import LTP

ltp = LTP("LTP/small")
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "pos"])
print(output.pos)
# Output: [['r', 'v', 'nh', 'v', 'v', 'n', 'wp']]
```

Note: POS tagging requires word segmentation results, so include "cws" in the tasks list.

Sources: [python/interface/docs/quickstart.rst:70-83]()

### 4. Named Entity Recognition (NER)

Identifies and classifies named entities:

```python
from ltp import LTP

ltp = LTP("LTP/small")
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "pos", "ner"])
print(output.ner)
```

Note: NER requires both word segmentation and POS tagging results.

Sources: [python/interface/docs/quickstart.rst:84-98]()

### 5. Semantic Role Labeling (SRL)

Identifies the semantic roles of words in a sentence:

```python
from ltp import LTP

ltp = LTP("LTP/small")
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "srl"])
print(output.srl)
```

Sources: [python/interface/docs/quickstart.rst:100-112]()

### 6. Dependency Parsing (DEP)

Analyzes the grammatical structure of sentences:

```python
from ltp import LTP

ltp = LTP("LTP/small")
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "dep"])
print(output.dep)
```

Note: In dependency syntax, the virtual node ROOT occupies position 0, so node indices start from 1.

Sources: [python/interface/docs/quickstart.rst:114-128]()

### 7. Semantic Dependency Parsing (SDP/SDPG)

Analyzes the semantic structure of sentences in tree (SDP) or graph (SDPG) format:

```python
from ltp import LTP

ltp = LTP("LTP/small")

# Semantic Dependency Tree
output_tree = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "sdp"])
print(output_tree.sdp)

# Semantic Dependency Graph
output_graph = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "sdpg"])
print(output_graph.sdpg)
```

Note: Like dependency parsing, indices start from 1.

Sources: [python/interface/docs/quickstart.rst:130-158]()

## Advanced Usage

### Custom Word Dictionary

LTP allows you to add custom words to improve word segmentation:

```python
from ltp import LTP

ltp = LTP("LTP/small")

# Add a single word
ltp.add_word("汤姆去", freq=2)

# Add multiple words
ltp.add_words(["外套", "外衣"], freq=2)

# Process text with custom dictionary
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws"])
print(output.cws)
```

Sources: [README.md:98-101](), [python/interface/examples/simple.py:45]()

### Processing Already Segmented Text

If your text is already segmented, you can skip the CWS task:

```python
from ltp import LTP

ltp = LTP("LTP/small")

# Already segmented text
segmented_text = [["他", "叫", "汤姆", "去", "拿", "外衣", "。"]]

# Skip CWS task
result = ltp.pipeline(
    segmented_text,
    tasks=["pos", "ner", "srl", "dep", "sdp"],
)
```

Sources: [python/interface/examples/simple.py:59-69]()

### Using the Legacy Model

The legacy model provides significantly faster processing for CWS, POS, and NER tasks:

```python
from ltp import LTP

ltp = LTP("LTP/legacy")

# Process text with the legacy model
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "pos", "ner"])

# Access results
cws, pos, ner = output.to_tuple()  # Convert to tuple format
```

Sources: [python/interface/examples/simple.py:27-36](), [README.md:106-114]()

### GPU Acceleration

To use GPU acceleration with neural models:

```python
import torch
from ltp import LTP

ltp = LTP("LTP/small")

# Move model to GPU
if torch.cuda.is_available():
    ltp.to("cuda")
```

Sources: [README.md:93-96](), [python/interface/examples/simple.py:42-43]()

## Downloading and Using Models

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant LTP as "LTP Class"
    participant HF as "Huggingface Hub"
    participant Local as "Local Storage"
    
    User->>LTP: LTP("LTP/small")
    alt Model specified by repository name
        LTP->>HF: Request model from "LTP/small"
        HF-->>LTP: Download model files
    else Model specified by local path
        LTP->>Local: Load from "path/to/model"
        Local-->>LTP: Read model files
    end
    LTP-->>User: Return initialized LTP instance
    
    User->>LTP: pipeline(["text"], tasks=["cws"])
    LTP-->>User: Return LTPOutput with results
```

You can download models in several ways:

```bash
# Using git-lfs
git lfs install
git clone https://huggingface.co/LTP/base  # or small, tiny, legacy, etc.

# Using SSH
git lfs install
git clone git@hf.co:LTP/base

# Downloading compressed archives
wget http://39.96.43.154/ltp/v4/base.tgz
tar -zxvf base.tgz -C base
```

Then use the downloaded model:

```python
from ltp import LTP

# Specify the path to the downloaded model
# The path should contain config.json
ltp = LTP("path/to/base")
```

Sources: [README.md:158-185](), [python/interface/utils/upload_models.py:6-28]()

## LTP Server

LTP provides a simple web service wrapper using Tornado:

```bash
pip install ltp tornado
python utils/server.py serve
```

Sources: [python/interface/docs/quickstart.rst:160-169]()

## Multilingual Support

LTP can handle multilingual text including Korean and English mixed with Chinese:

```python
from ltp import LTP

ltp = LTP("LTP/small")
result = ltp.pipeline(
    ["他叫汤姆去拿外衣。", "韓語：한국의 단오"],
    tasks=["cws", "pos", "ner"]
)
print(result.cws)
```

Sources: [python/interface/examples/simple.py:48-49]()

## Implementation Details

LTP is implemented using both Python (neural models based on PyTorch) and Rust (legacy perceptron-based models). The legacy models provide much faster processing speeds and are appropriate for high-throughput applications where maximum accuracy is not required.

```mermaid
graph TD
    subgraph "LTP_Implementation_Details"
        subgraph "Neural_Models"
            PyTorch["PyTorch Backend"]
            Transformers["Transformers Library"]
            NeuralLTP["Neural LTP Models"]
            PyTorch --> NeuralLTP
            Transformers --> NeuralLTP
        end
        
        subgraph "Legacy_Models"
            Perceptron["Perceptron Algorithm"]
            RustCore["Rust Core Implementation"]
            Legacy["Legacy LTP Models"]
            Perceptron --> Legacy
            RustCore --> Legacy
        end
        
        subgraph "LTP_API"
            Pipeline["Pipeline Interface"]
            ModelLoading["Model Loading"]
            TaskExecution["Task Execution"]
        end
        
        NeuralLTP --> Pipeline
        Legacy --> Pipeline
        ModelLoading --> Pipeline
        Pipeline --> TaskExecution
    end
```

The legacy model implementation is available through Python bindings but is actually implemented in Rust for high performance.

Sources: [rust/ltp-cffi/src/model.rs:11-16](), [README.md:42-51]()

## Limitations and Considerations

1. The legacy model only supports CWS, POS, and NER tasks
2. Neural models support all tasks but are slower
3. Neural models require more memory and benefit from GPU acceleration
4. Some tasks are dependent on others (e.g., NER requires POS tagging)

Sources: [README.md:42-51]()

---

