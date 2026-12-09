<!-- source: DeepWiki mcp.deepwiki.com · repo jessevig/bertviz · page 2 Visualization Types · fetched 2026-11-28 -->

# Visualization Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/head-view.gif](images/head-view.gif)
- [images/model-view-noscroll.gif](images/model-view-noscroll.gif)
- [images/neuron-view-dark.gif](images/neuron-view-dark.gif)
- [setup.py](setup.py)

</details>



This page provides a comprehensive overview of the three visualization types offered by BERTViz: Head View, Model View, and Neuron View. Each visualization type reveals different aspects of attention in Transformer models, allowing users to explore and understand attention mechanisms from various perspectives. For information about how attention is extracted from models, see [Attention Extraction](#3.1).

## Overview

BERTViz implements three distinct visualization approaches, each represented by corresponding Python modules and JavaScript rendering components:

```mermaid
graph TD
    subgraph "BERTViz Visualization Types"
        HeadView["head_view.py / head_view() function"]
        ModelView["model_view.py / model_view() function"]
        NeuronView["neuron_view.py / show() function"]
    end
    
    HeadView -- "Visualizes" --> Head["Individual attention heads\nwithin a specific layer"]
    ModelView -- "Provides" --> Overview["Bird's-eye view of attention patterns\nacross all layers and heads"]
    NeuronView -- "Examines" --> Neurons["Individual neurons in query/key vectors\nand attention computation mechanics"]
```

Sources: `README.md:22-48`

## Head View

The Head View visualizes attention patterns for individual attention heads within a specific layer. It shows how each token attends to other tokens by displaying lines of varying thickness between them, where thicker lines represent stronger attention.

### Architecture and Data Flow

```mermaid
flowchart TD
    subgraph "Input"
        InputText["Input Text (tokens)"]
    end
    
    subgraph "Model"
        TransformerModel["Transformer Model\nwith output_attentions=True"]
        AttentionTensor["Attention Tensor\n[batch, layers, heads, seq_len, seq_len]"]
    end
    
    subgraph "Head View Processing"
        HeadViewFunc["head_view() function"]
        AttentionData["Processed Attention Data"]
        HTMLGeneration["HTML/JS Generation with\nembedded attention data"]
    end
    
    subgraph "Visualization"
        HeadViewJS["head_view.js\nD3.js Visualization"]
        UserInterface["Interactive Visualization\n- Layer selector\n- Head selector\n- Token-to-token connections"]
    end
    
    InputText --> TransformerModel
    TransformerModel --> AttentionTensor
    AttentionTensor --> HeadViewFunc
    HeadViewFunc --> AttentionData
    AttentionData --> HTMLGeneration
    HTMLGeneration --> HeadViewJS
    HeadViewJS --> UserInterface
```

Sources: `README.md:24-31`, `README.md:147-169`

### Usage Example

```python
from transformers import AutoTokenizer, AutoModel, utils
from bertviz import head_view

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")
model = AutoModel.from_pretrained("bert-base-uncased", output_attentions=True)

# Process input text
inputs = tokenizer.encode("The cat sat on the mat", return_tensors='pt')
outputs = model(inputs)
attention = outputs[-1]  # Attention weights are in the last position
tokens = tokenizer.convert_ids_to_tokens(inputs[0])

# Visualize attention
head_view(attention, tokens)
```

Sources: `README.md:147-169`

### Key Features

- Visualizes token-to-token attention for specific attention heads
- Allows selection of layer and head(s) to view
- Displays attention as weighted connections between tokens
- Supports highlighting specific token pairs
- Can visualize attention between tokens in different sentences (for models like BERT)

## Model View

The Model View provides a comprehensive overview of attention patterns across all layers and heads in a model. It displays attention as a grid of small attention maps, allowing users to quickly identify patterns and compare different heads.

### Architecture and Data Flow

```mermaid
flowchart TD
    subgraph "Input"
        InputText["Input Text (tokens)"]
    end
    
    subgraph "Model"
        TransformerModel["Transformer Model\nwith output_attentions=True"]
        AttentionTensor["Attention Tensor\n[batch, layers, heads, seq_len, seq_len]"]
    end
    
    subgraph "Model View Processing"
        ModelViewFunc["model_view() function"]
        GridData["Formatted Grid Data\nfor all layers and heads"]
        HTMLGeneration["HTML/JS Generation with\nembedded grid data"]
    end
    
    subgraph "Visualization"
        ModelViewJS["model_view.js\nD3.js Grid Visualization"]
        UserInterface["Interactive Grid Visualization\n- Layer x Head matrix\n- Attention pattern in each cell\n- Highlighting and filtering options"]
    end
    
    InputText --> TransformerModel
    TransformerModel --> AttentionTensor
    AttentionTensor --> ModelViewFunc
    ModelViewFunc --> GridData
    GridData --> HTMLGeneration
    HTMLGeneration --> ModelViewJS
    ModelViewJS --> UserInterface
```

Sources: `README.md:34-40`, `README.md:87-101`

### Usage Example

```python
from transformers import AutoTokenizer, AutoModel, utils
from bertviz import model_view
utils.logging.set_verbosity_error()  # Suppress standard warnings

model_name = "microsoft/xtremedistil-l12-h384-uncased"
input_text = "The cat sat on the mat"  
model = AutoModel.from_pretrained(model_name, output_attentions=True)
tokenizer = AutoTokenizer.from_pretrained(model_name)
inputs = tokenizer.encode(input_text, return_tensors='pt')
outputs = model(inputs)
attention = outputs[-1]
tokens = tokenizer.convert_ids_to_tokens(inputs[0])
model_view(attention, tokens)
```

Sources: `README.md:87-101`

### Key Features

- Displays a comprehensive overview of attention patterns across the entire model
- Organizes attention heads in a grid by layer (rows) and head (columns)
- Enables quick comparison between different heads and layers
- Supports dark/light mode display options
- Can filter to specific layers to improve performance with large models

## Neuron View

The Neuron View provides the deepest level of detail, visualizing individual neurons in the query and key vectors and showing how they contribute to attention computation. This view requires special model implementations that expose query and key vectors.

### Architecture and Data Flow

```mermaid
flowchart TD
    subgraph "Input"
        SentenceA["Sentence A"]
        SentenceB["Sentence B (optional)"]
    end
    
    subgraph "Custom Model"
        CustomModel["Custom Transformer Model\n(BertModel, GPT2Model, RobertaModel)\nfrom transformers_neuron_view"]
        QueryKeyVectors["Query and Key Vectors\nexposed for visualization"]
    end
    
    subgraph "Neuron View Processing"
        NeuronViewShow["neuron_view.show() function"]
        NeuronData["Formatted Neuron Data\nwith vector values"]
        HTMLGeneration["HTML/JS Generation with\nembedded neuron data"]
    end
    
    subgraph "Visualization"
        NeuronViewJS["neuron_view.js\nD3.js Neuron Visualization"]
        UserInterface["Interactive Neuron Visualization\n- Query/Key vector heatmaps\n- Dot-product attention calculation\n- Neuron-level activations"]
    end
    
    SentenceA --> CustomModel
    SentenceB --> CustomModel
    CustomModel --> QueryKeyVectors
    QueryKeyVectors --> NeuronViewShow
    NeuronViewShow --> NeuronData
    NeuronData --> HTMLGeneration
    HTMLGeneration --> NeuronViewJS
    NeuronViewJS --> UserInterface
```

Sources: `README.md:42-48`, `README.md:180-195`

### Usage Example

```python
from bertviz.transformers_neuron_view import BertModel, BertTokenizer
from bertviz.neuron_view import show

model_type = 'bert'
model_version = 'bert-base-uncased'
do_lower_case = True
sentence_a = "The cat sat on the mat"
sentence_b = "The cat lay on the rug"

# Use the custom model implementation that exposes query/key vectors
model = BertModel.from_pretrained(model_version, output_attentions=True)
tokenizer = BertTokenizer.from_pretrained(model_version, do_lower_case=do_lower_case)

# Visualize neuron-level attention computation
show(model, model_type, tokenizer, sentence_a, sentence_b, layer=2, head=0)
```

Sources: `README.md:182-195`

### Key Features

- Visualizes individual neurons in query and key vectors
- Shows how dot-products between query and key vectors create attention scores
- Demonstrates the mathematical basis of attention computation
- Limited to custom BERT, GPT-2, and RoBERTa models included with BERTViz
- Supports dark/light mode display options

## Feature Comparison

| Feature | Head View | Model View | Neuron View |
|---------|-----------|------------|-------------|
| **Visualization Focus** | Token-to-token attention within specific heads | Grid overview of all layers and heads | Neuron-level query/key vectors and attention computation |
| **Input Requirements** | Attention weights tensor | Attention weights tensor | Query and key vectors (requires custom model) |
| **Model Support** | Any HuggingFace model with `output_attentions=True` | Any HuggingFace model with `output_attentions=True` | Only custom BERT, GPT-2, and RoBERTa implementations |
| **Dark/Light Mode** | No | Yes | Yes |
| **Layer Filtering** | Yes | Yes | N/A (focuses on single layer) |
| **Default Layer/Head Selection** | Yes | Yes | Yes |
| **Sentence Pair Visualization** | Yes | Yes | Yes (built-in) |

Sources: `README.md:22-48`, `README.md:259-329`

## Configuration Options

All visualization types support various configuration options to customize the display:

### Display Mode

The Model View and Neuron View support dark (default) and light display modes:

```python
model_view(attention, tokens, display_mode="light")
```

Sources: `README.md:259-265`

### Filtering Layers

To improve performance with larger models, you can restrict visualization to specific layers:

```python
model_view(attention, tokens, include_layers=[5, 6])  # Only display layers 5 and 6
```

Sources: `README.md:269-277`

### Setting Default Layer and Heads

You can pre-select specific layers and heads when the visualization loads:

```python
head_view(attention, tokens, layer=2, heads=[3, 5])  # Pre-select layer 2 and heads 3 and 5
```

Sources: `README.md:286-292`

### Visualizing Sentence Pairs

For models that process sentence pairs (like BERT), you can visualize attention between tokens in different sentences:

```python
# For BERT-like models processing two sentences:
sentence_b_start = token_type_ids[0].tolist().index(1)  # Find where second sentence begins
head_view(attention, tokens, sentence_b_start=sentence_b_start)
```

Sources: `README.md:303-329`

### Obtaining HTML Representations

You can get the HTML representation of any visualization to save or display elsewhere:

```python
html_head_view = head_view(attention, tokens, html_action='return')
with open("head_view.html", 'w') as file:
    file.write(html_head_view.data)
```

Sources: `README.md:338-367`

## Technical Implementation

The three visualization types share a common architectural pattern but differ in their implementation details:

```mermaid
graph TD
    subgraph "Python Processing Layer"
        HeadViewPy["head_view.py"]
        ModelViewPy["model_view.py"]
        NeuronViewPy["neuron_view.py"]
        UtilPy["util.py\n(Formatting functions)"]
        AttentionPy["attention.py\n(Extraction functions)"]
    end
    
    subgraph "JavaScript Visualization Layer"
        HeadViewJs["head_view.js"]
        ModelViewJs["model_view.js"]
        NeuronViewJs["neuron_view.js"]
        D3["D3.js Visualization Library"]
    end
    
    UtilPy --> HeadViewPy
    UtilPy --> ModelViewPy
    AttentionPy --> HeadViewPy
    AttentionPy --> ModelViewPy
    AttentionPy --> NeuronViewPy
    
    HeadViewPy --> HeadViewJs
    ModelViewPy --> ModelViewJs
    NeuronViewPy --> NeuronViewJs
    
    HeadViewJs --> D3
    ModelViewJs --> D3
    NeuronViewJs --> D3
```

Sources: `README.md:22-48`, System Architecture Diagram 2

Each visualization is implemented through:

1. **Python Components**:
   - Process attention data from transformer models
   - Format data for visualization
   - Generate HTML with embedded data and JavaScript

2. **JavaScript Components**:
   - Receive formatted data
   - Render interactive visualizations using D3.js
   - Handle user interactions

For information about the Python backend implementation, see [Python Backend](#3.2). For information about the JavaScript frontend, see [JavaScript Frontend](#3.3).

---

