# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



BERTViz is an interactive visualization tool for understanding attention mechanisms in Transformer-based language models. It provides a suite of visualization tools that allow researchers and practitioners to analyze how attention behaves across different layers and heads in models like BERT, GPT-2, T5, and other Transformer architectures.

For specific installation instructions, see [Installation and Setup](#1.1). For detailed descriptions of the available visualization types, see [Visualization Types](#2).

## Purpose and Scope

BERTViz enables users to:

1. Visualize attention patterns in transformer models through different interactive views
2. Explore how individual attention heads focus on different parts of the input text
3. Examine attention across all layers and heads simultaneously
4. Inspect neuron-level details in attention computation

The tool is primarily designed for use in Jupyter notebooks or Google Colab, providing a Python API that integrates with Hugging Face's Transformers library.

Sources: [README.md:13-17]()

## Visualization Types

BERTViz offers three primary visualization types, each providing a different perspective on attention mechanisms:

### Head View

Focuses on individual attention heads within a specific layer, allowing detailed inspection of token-to-token attention patterns. Users can select specific heads and layers to visualize.

### Model View

Provides a comprehensive bird's-eye view of attention across all layers and heads simultaneously, enabling users to identify patterns spanning the entire model architecture.

### Neuron View

Offers a granular examination of individual neurons in query and key vectors, revealing how these components interact to compute attention scores.

```mermaid
graph TD
    subgraph "BERTViz Visualization Types"
        HeadView["Head View"]
        ModelView["Model View"]
        NeuronView["Neuron View"]
    end
    
    HeadView -->|"Visualizes"| A1["Individual attention head patterns"]
    ModelView -->|"Visualizes"| A2["Attention across all layers/heads"]
    NeuronView -->|"Visualizes"| A3["Query/key vectors and their interactions"]
    
    User["User"] -->|"Interacts with"| HeadView
    User -->|"Interacts with"| ModelView
    User -->|"Interacts with"| NeuronView
```

Sources: [README.md:22-48]()

## System Architecture

BERTViz follows a Python-JavaScript architecture where Python handles the backend model interaction and data processing, while JavaScript (particularly D3.js) renders the interactive visualizations.

```mermaid
flowchart TD
    subgraph "Backend (Python)"
        P1["head_view.py"]
        P2["model_view.py"] 
        P3["neuron_view.py"]
        P4["util.py"]
        P5["attention.py"]
    end
    
    subgraph "Frontend (JavaScript)"
        J1["head_view.js"]
        J2["model_view.js"]
        J3["neuron_view.js"]
    end
    
    subgraph "Transformer Models (HuggingFace)"
        M1["BERT"]
        M2["GPT-2"]
        M3["T5"]
        M4["BART"]
        M5["Other Transformers"]
    end
    
    User["User"] -->|"Uses"| Jupyter["Jupyter/Colab"]
    Jupyter -->|"Imports"| P1 & P2 & P3
    
    M1 & M2 & M3 & M4 & M5 -->|"Provides\nattention data"| P5
    P5 -->|"Processes\nattention"| P1 & P2 & P3
    P4 -->|"Provides utility\nfunctions"| P1 & P2 & P3
    
    P1 -->|"Generates\nHTML/JS"| J1
    P2 -->|"Generates\nHTML/JS"| J2
    P3 -->|"Generates\nHTML/JS"| J3
    
    J1 & J2 & J3 -->|"Renders in"| Jupyter
```

Sources: [README.md:163-173](), [README.md:177-205]()

## Data Flow

The following diagram illustrates how data flows through the BERTViz system, from input text to interactive visualization:

```mermaid
flowchart LR
    subgraph "Input Processing"
        Text["Input Text"] -->|"Tokenized"| Tokens["Tokens"]
        Tokens -->|"Fed to"| Model["Transformer Model"]
    end
    
    subgraph "Attention Extraction"
        Model -->|"output_attentions=True"| AttentionWeights["Attention Weights"]
        Model -->|"For Neuron View"| Vectors["Query/Key Vectors"]
    end
    
    subgraph "Visualization Generation"
        AttentionWeights -->|"Processed by"| PythonBackend["BERTViz Python Functions"]
        Vectors -->|"Processed by"| PythonBackend
        Tokens -->|"Used for labels"| PythonBackend
        PythonBackend -->|"Generates"| HTML["HTML/JavaScript"]
    end
    
    HTML -->|"Renders"| Interactive["Interactive Visualization"]
```

Sources: [README.md:85-101]()

## Core Components

### Python Backend

The Python backend consists of several key modules that process attention data and generate the visualizations:

| Module | Purpose |
|--------|---------|
| `head_view.py` | Generates the Head View visualization |
| `model_view.py` | Generates the Model View visualization |
| `neuron_view.py` | Generates the Neuron View visualization |
| `attention.py` | Extracts and processes attention data from models |
| `util.py` | Provides utility functions for formatting data |

These modules handle the integration with Transformer models, process the attention data, and generate the HTML/JavaScript needed for the visualizations.

Sources: [README.md:163-173](), [README.md:177-205]()

### JavaScript Frontend

The JavaScript frontend is responsible for rendering the interactive visualizations in the notebook environment:

| File | Purpose |
|------|---------|
| `head_view.js` | Renders the Head View visualization |
| `model_view.js` | Renders the Model View visualization |
| `neuron_view.js` | Renders the Neuron View visualization |

These JavaScript components use D3.js to create the interactive visualizations that allow users to explore attention patterns.

Sources: [README.md:163-173]()

## Model Compatibility

BERTViz is primarily designed to work with Hugging Face's Transformers library, supporting:

1. Self-attention models (e.g., BERT, GPT-2, RoBERTa)
2. Encoder-decoder models (e.g., BART, T5, MarianMT)

The Head View and Model View support most Hugging Face models, while the Neuron View has more limited compatibility due to its need to access query and key vectors (currently supporting custom versions of BERT, GPT-2, and RoBERTa included with BERTViz).

Sources: [README.md:142-248]()

## Usage Example

To use BERTViz, users typically:

1. Load a transformer model with `output_attentions=True`
2. Tokenize input text and run the model
3. Extract attention weights from the model outputs
4. Pass the attention weights and tokens to one of the BERTViz visualization functions

This basic pattern enables visualization of attention patterns in transformer models with minimal code.

Sources: [README.md:85-101]()

## Limitations

- Performance may degrade with very long input texts or large models
- The Neuron View is limited to custom versions of BERT, GPT-2, and RoBERTa included with the tool
- Attention visualizations provide insight into model architecture but should not be considered direct explanations for model predictions

Sources: [README.md:401-416]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides detailed instructions for installing BERTViz and setting up your environment to use it. BERTViz is a tool for visualizing attention in Transformer models like BERT, GPT-2, and T5. This page focuses exclusively on getting the library installed and configured - for information about using the visualization features, see [Visualization Types](#2).

## Prerequisites

Before installing BERTViz, ensure you have:
- Python 3.6 or later
- pip package manager

BERTViz can be used in two primary environments:
- Jupyter Notebook/Lab
- Google Colab

## Installation Methods

### Installation Workflow

```mermaid
flowchart TD
    Start([Start]) --> CheckEnv{"Choose Environment"}
    CheckEnv -->|"Jupyter Notebook"| JupyterPath
    CheckEnv -->|"Google Colab"| ColabPath
    
    JupyterPath -->|"Step 1"| InstallPip["Install BERTViz via pip"]
    InstallPip -->|"Step 2"| InstallJupyter["Install Jupyter & ipywidgets"]
    InstallJupyter -->|"Step 3"| LaunchJupyter["Launch Jupyter Notebook"]
    LaunchJupyter --> VerifyInstall
    
    ColabPath -->|"Step 1"| InstallColabPip["Run !pip install bertviz"]
    InstallColabPip --> VerifyInstall
    
    VerifyInstall["Verify Installation with Sample Code"] --> End([End])
    
    Start -.->|"Alternative"| SourcePath["Install from Source"]
    SourcePath -->|"Step 1"| CloneRepo["Clone GitHub Repository"]
    CloneRepo -->|"Step 2"| SetupDev["Run setup.py develop"]
    SetupDev --> VerifyInstall
```

Sources: [README.md:50-82](), [setup.py:11-23]()

### Installing via pip

The recommended method for installing BERTViz is via pip:

```bash
pip install bertviz
```

This will install BERTViz and its required dependencies as specified in the setup.py file.

Sources: [README.md:56-58](), [setup.py:11-23]()

### Required Dependencies

BERTViz automatically installs the following dependencies when using pip:

| Dependency | Minimum Version |
|------------|-----------------|
| transformers | 2.0 |
| torch | 1.0 |
| tqdm | - |
| boto3 | - |
| requests | - |
| regex | - |
| sentencepiece | - |

Sources: [setup.py:22]()

### Installing from source

For development or to access unreleased features, you can install directly from the GitHub repository:

```bash
git clone https://github.com/jessevig/bertviz.git
cd bertviz
python setup.py develop
```

Sources: [README.md:250-255]()

## Setting Up the Environment

### BERTViz System Architecture

```mermaid
graph TD
    User([User]) -->|"Imports"| BERTViz["BERTViz Package"]
    
    subgraph "Dependencies"
        Transformers["transformers"]
        Torch["torch"]
        IPWidgets["ipywidgets"]
    end
    
    BERTViz -->|"Requires"| Transformers & Torch & IPWidgets
    
    subgraph "Visualization Components"
        HeadView["head_view.py"]
        ModelView["model_view.py"] 
        NeuronView["neuron_view.py"]
        Utils["util.py"]
        Attention["attention.py"]
    end
    
    BERTViz -->|"Contains"| HeadView & ModelView & NeuronView & Utils & Attention
    
    HeadView & ModelView & NeuronView -->|"Render in"| JupyterDisplay["Jupyter/Colab\nEnvironment"]
```

Sources: [README.md:14-17](), [setup.py:20-22]()

### Jupyter Notebook/Lab Setup

For using BERTViz in Jupyter Notebook, you need to install Jupyter and ipywidgets:

```bash
pip install jupyterlab
pip install ipywidgets
```

If you encounter issues, consult the official documentation for [Jupyter](https://jupyter.org/install) and [ipywidgets](https://ipywidgets.readthedocs.io/en/stable/user_install.html).

To create and run a new Jupyter notebook:

```bash
jupyter notebook
```

Then click `New` and select `Python 3 (ipykernel)` in the Jupyter interface.

Sources: [README.md:59-73]()

### Google Colab Setup

To use BERTViz in Google Colab, add and execute the following cell at the beginning of your notebook:

```python
!pip install bertviz
```

Sources: [README.md:76-82]()

## Verifying Installation

After installation, you can verify that BERTViz is working correctly by running a basic example:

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

If the installation is successful, this code will display an interactive visualization of the model's attention weights.

Sources: [README.md:84-101]()

## Data Flow in BERTViz

```mermaid
sequenceDiagram
    participant User
    participant HF as "HuggingFace Models"
    participant BViz as "BERTViz Modules"
    participant Display as "Jupyter/Colab"
    
    User->>HF: Load model and tokenizer
    User->>HF: Process text (output_attentions=True)
    HF-->>User: Return attention matrices and tokens
    User->>BViz: Pass attention data to visualization function
    BViz->>BViz: Format data for visualization
    BViz->>Display: Generate interactive HTML/JS visualization
    Display-->>User: Render visualization
```

Sources: [README.md:84-101](), [README.md:147-161]()

## Sample Notebooks

BERTViz includes sample notebooks that demonstrate various features:

```bash
git clone --depth 1 git@github.com:jessevig/bertviz.git
cd bertviz/notebooks
jupyter notebook
```

Sources: [README.md:107-115]()

## Troubleshooting

If you encounter visualization issues with long input texts or large models, you can improve performance by:

1. Using the `include_layers` parameter to filter which layers are visualized
2. Using shorter input texts for demonstration purposes
3. In Colab, limiting the visualization to a subset of layers to prevent runtime disconnection

Sources: [README.md:403-406]()

---

# Page: Visualization Types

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

# Page: Head View

# Head View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bertviz/head_view.js](bertviz/head_view.js)
- [bertviz/head_view.py](bertviz/head_view.py)
- [bertviz/model_view.js](bertviz/model_view.js)
- [bertviz/model_view.py](bertviz/model_view.py)
- [bertviz/util.py](bertviz/util.py)
- [images/head-view.gif](images/head-view.gif)

</details>



Head View is a visualization component within BERTViz that allows users to inspect attention patterns at the level of individual attention heads and layers within transformer models. This page documents the purpose, architecture, and usage of the Head View visualization system. For information about other visualization types, see [Visualization Types](#2) and for specific details about Model View, see [Model View](#2.2).

## Overview

Head View provides an interactive visualization that enables users to:
- Examine attention patterns for specific layers and heads
- Visualize how tokens attend to other tokens
- Toggle individual attention heads on/off
- Explore different attention patterns in the model, including self-attention and cross-attention

The visualization displays tokens on both sides with colored attention lines connecting them, where the opacity of each line represents the attention weight.

```mermaid
graph TD
    subgraph "User Interface"
        LayerSelector["Layer Selector"]
        HeadCheckboxes["Head Checkboxes"]
        TokenDisplay["Token Display"]
        AttentionLines["Attention Lines"]
    end
    
    subgraph "Head View System"
        HeadViewFunc["head_view() function"]
        ProcessAttention["Process Attention Data"]
        GenerateHTML["Generate HTML/JS"]
        RenderVis["Render Visualization"]
    end
    
    User([User]) -->|"Selects Layer/Head"| LayerSelector
    User -->|"Hovers Over Token"| TokenDisplay
    User -->|"Toggles Head"| HeadCheckboxes
    
    HeadViewFunc -->|"Creates"| ProcessAttention
    ProcessAttention -->|"Formats Data"| GenerateHTML
    GenerateHTML -->|"Displays"| RenderVis
    
    RenderVis -->|"Updates"| LayerSelector
    RenderVis -->|"Updates"| HeadCheckboxes
    RenderVis -->|"Updates"| TokenDisplay
    RenderVis -->|"Updates"| AttentionLines
```

Sources: [bertviz/head_view.py:10-51](), [bertviz/head_view.js:1-16]()

## Architecture

Head View follows a Python-JavaScript architecture where the Python component processes model data and generates visualization parameters, while the JavaScript component renders the interactive visualization in a Jupyter notebook.

```mermaid
flowchart LR
    subgraph "Python Backend"
        head_view["head_view() function"]
        format_attention["format_attention()"]
        format_special_chars["format_special_chars()"]
    end
    
    subgraph "JavaScript Frontend"
        renderVis["renderVis()"]
        renderText["renderText()"]
        renderAttention["renderAttention()"]
        drawCheckboxes["drawCheckboxes()"]
    end
    
    TransformerModel["Transformer Model"] -->|"attention matrices"| head_view
    head_view -->|"calls"| format_attention
    head_view -->|"calls"| format_special_chars
    head_view -->|"generates HTML with\nJSON parameters"| renderVis
    
    renderVis -->|"calls"| renderText
    renderVis -->|"calls"| renderAttention
    renderVis -->|"calls"| drawCheckboxes
    
    renderText -->|"displays tokens"| UserInterface["User Interface"]
    renderAttention -->|"draws attention lines"| UserInterface
    drawCheckboxes -->|"creates head selectors"| UserInterface
```

Sources: [bertviz/head_view.py:10-238](), [bertviz/head_view.js:27-373]()

## Data Processing

The Head View visualization begins with the `head_view()` function that takes attention matrices from a transformer model and processes them for visualization.

### Input Arguments

| Argument | Description |
|----------|-------------|
| `attention` | List of attention matrices for self-attention models |
| `tokens` | List of tokens from the model |
| `sentence_b_start` | Index where second sentence begins (for sentence pairs) |
| `encoder_attention` | Attention matrices for encoder (for encoder-decoder models) |
| `decoder_attention` | Attention matrices for decoder (for encoder-decoder models) |
| `cross_attention` | Cross-attention matrices (for encoder-decoder models) |
| `layer` | Initial layer to display (defaults to 0) |
| `heads` | Initial heads to display (defaults to all) |
| `include_layers` | Layers to include in visualization (filtering can improve performance) |
| `prettify_tokens` | Whether to clean up special characters in tokens |

Sources: [bertviz/head_view.py:10-51]()

### Data Flow Process

```mermaid
flowchart TD
    ModelInput["Model Input\n(Attention Matrices + Tokens)"] --> ProcessData["Process Data\n(head_view function)"]
    
    ProcessData -->|"Self-Attention\nModel"| FormatSelfAttention["Format Self-Attention"]
    ProcessData -->|"Encoder-Decoder\nModel"| FormatEncoderDecoder["Format Encoder-Decoder Attention"]
    
    FormatSelfAttention -->|"Single Sentence"| SingleSentence["Create Single\nAttention Visualization"]
    FormatSelfAttention -->|"Sentence Pair"| SentencePair["Create 5 Attention Views:\n- All\n- A→A\n- B→B\n- A→B\n- B→A"]
    
    FormatEncoderDecoder --> EncoderAttention["Process Encoder Attention"]
    FormatEncoderDecoder --> DecoderAttention["Process Decoder Attention"]
    FormatEncoderDecoder --> CrossAttention["Process Cross Attention"]
    
    SingleSentence --> PrepareJSON["Prepare JSON\nfor JavaScript"]
    SentencePair --> PrepareJSON
    EncoderAttention --> PrepareJSON
    DecoderAttention --> PrepareJSON
    CrossAttention --> PrepareJSON
    
    PrepareJSON --> GenerateHTML["Generate HTML\nand JavaScript"]
    GenerateHTML --> Visualization["Interactive\nVisualization"]
```

Sources: [bertviz/head_view.py:52-165](), [bertviz/util.py:4-18]()

## Visualization Components

The Head View visualization consists of several interactive components rendered by JavaScript:

### 1. Layer Selector

A dropdown menu that allows users to select which layer of the transformer model to visualize. Each layer contains multiple attention heads.

Sources: [bertviz/head_view.py:182-184](), [bertviz/head_view.js:65-79]()

### 2. Head Checkboxes

Colored squares representing each attention head in the selected layer. Users can:
- Click to toggle a head on/off
- Double-click to isolate a single head

When multiple heads are selected, their attention patterns are blended in the visualization.

Sources: [bertviz/head_view.js:318-356]()

### 3. Token Display

Left and right token displays showing the input tokens. For self-attention models, both sides display the same tokens. For cross-attention in encoder-decoder models, left shows decoder tokens and right shows encoder tokens.

Sources: [bertviz/head_view.js:113-243]()

### 4. Attention Visualization

Colored lines between tokens representing attention weights. Key features:
- Line opacity corresponds to attention weight
- Colors correspond to different attention heads
- Hovering over a token highlights all its attention connections
- Lines are drawn from left tokens to right tokens

Sources: [bertviz/head_view.js:245-302]()

## User Interactions

The Head View provides several ways for users to interact with the visualization:

```mermaid
sequenceDiagram
    participant User
    participant LayerSelector as "Layer Selector"
    participant HeadCheckboxes as "Head Checkboxes"
    participant TokenDisplay as "Token Display"
    participant AttentionLines as "Attention Lines"
    
    User->>LayerSelector: Selects a different layer
    LayerSelector->>AttentionLines: Updates attention pattern
    LayerSelector->>TokenDisplay: Maintains same tokens
    
    User->>HeadCheckboxes: Clicks to toggle head
    HeadCheckboxes->>AttentionLines: Updates visible attention lines
    
    User->>HeadCheckboxes: Double-clicks to isolate head
    HeadCheckboxes->>AttentionLines: Shows only selected head's attention
    
    User->>TokenDisplay: Hovers over token
    TokenDisplay->>AttentionLines: Highlights connections to/from token
    TokenDisplay->>TokenDisplay: Highlights token weights on opposite side
```

Sources: [bertviz/head_view.js:176-242](), [bertviz/head_view.js:338-355]()

## Special Features

### Sentence Pair Visualization

When visualizing attention for sentence pairs (where `sentence_b_start` is provided), Head View creates separate attention views:

1. **All** - Complete attention matrix
2. **Sentence A → Sentence A** - Attention within first sentence
3. **Sentence B → Sentence B** - Attention within second sentence
4. **Sentence A → Sentence B** - Attention from first to second sentence
5. **Sentence B → Sentence A** - Attention from second to first sentence

This allows for more detailed analysis of how the model processes relationships between sentences.

Sources: [bertviz/head_view.py:74-115]()

### Encoder-Decoder Model Support

Head View can visualize three types of attention in encoder-decoder models:

1. **Encoder Attention** - Self-attention within the encoder
2. **Decoder Attention** - Self-attention within the decoder
3. **Cross Attention** - Attention from decoder tokens to encoder tokens

Users can switch between these views using a dropdown menu.

Sources: [bertviz/head_view.py:116-160](), [bertviz/head_view.py:172-178]()

## Implementation Details

### Token Processing

Tokens from the model are processed to improve readability:
- Special characters like 'Ġ', '▁', and '</w>' are removed or replaced
- Tokens are validated to ensure they match the attention matrix dimensions

Sources: [bertviz/head_view.py:189-204](), [bertviz/util.py:29-30]()

### Attention Data Format

Attention data is formatted as a nested structure:
- List of layers
- Each layer contains a list of heads
- Each head contains an attention matrix (source tokens × target tokens)

The `format_attention()` utility function handles this conversion, including filtering by specified layers.

Sources: [bertviz/util.py:4-18](), [bertviz/head_view.py:63-65]()

### JavaScript Rendering

The core visualization is rendered using D3.js with the following key functions:
- `renderVis()`: Sets up the SVG container and coordinates rendering of components
- `renderText()`: Displays the tokens and handles token highlighting
- `renderAttention()`: Creates the attention arcs between tokens
- `updateAttention()`: Updates attention lines based on selected heads
- `drawCheckboxes()`: Creates clickable boxes for head selection

Sources: [bertviz/head_view.js:82-111](), [bertviz/head_view.js:245-302]()

## Usage

To use Head View in a Jupyter notebook:

1. Load a transformer model and generate attention matrices
2. Call the `head_view()` function with the attention matrices and tokens
3. Interact with the visualization to explore attention patterns

The visualization allows for dynamic exploration of how different attention heads focus on different linguistic phenomena in the input text.

Sources: [bertviz/head_view.py:10-51]()

---

# Page: Model View

# Model View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bertviz/head_view.js](bertviz/head_view.js)
- [bertviz/head_view.py](bertviz/head_view.py)
- [bertviz/model_view.js](bertviz/model_view.js)
- [bertviz/model_view.py](bertviz/model_view.py)
- [bertviz/util.py](bertviz/util.py)
- [images/model-view-noscroll.gif](images/model-view-noscroll.gif)
- [images/neuron-view-dark.gif](images/neuron-view-dark.gif)

</details>



The Model View provides a bird's-eye visualization of attention patterns across all layers and heads in a transformer model. This visualization allows users to simultaneously observe and analyze attention patterns throughout the entire model architecture, making it easier to identify meaningful patterns and variations across different layers and heads.

For details about visualizing individual attention heads, see [Head View](#2.1). For neuron-level visualizations showing the internal mechanics of attention computation, see [Neuron View](#2.3).

## System Architecture

The Model View visualization is implemented through Python backend and JavaScript frontend components:

```mermaid
flowchart TD
    A["Input Text"] -->|"Tokenized"| B["Transformer Model"]
    B -->|"output_attentions=True"| C["Attention Matrices"]
    C --> D["model_view() Function"]
    D -->|"format_attention()"| E["Processed Attention"]
    E -->|"JSON Parameters"| F["model_view.js"]
    F -->|"D3.js Rendering"| G["Interactive Visualization"]
    G --> H["Thumbnail Grid"]
    G --> I["Detail View (on click)"]
```

Sources: [bertviz/model_view.py:10-24](), [bertviz/model_view.js:57-92]()

### Component Interaction

```mermaid
flowchart TD
    A["model_view() Function"] --> B["Process Attention Data"]
    A --> C["Generate Visualization"]
    
    B --> D["format_attention()"]
    B --> E["format_special_chars()"]
    
    C --> F["Generate HTML Container"]
    C --> G["Load model_view.js"]
    C --> H["Pass JSON Parameters"]
    
    F --> I["Display in Notebook"]
    G --> I
    H --> J["initialize() Function"]
    
    J --> K["render() Function"]
    K --> L["renderAxisLabels()"]
    K --> M["renderThumbnail()"]
    M --> N["renderThumbnailAttn()"]
    
    O["Thumbnail Click"] --> P["renderDetail()"]
    P --> Q["renderDetailFrame()"]
    P --> R["renderDetailHeading()"]
    P --> S["renderDetailText()"]
    P --> T["renderDetailAttn()"]
```

Sources: [bertviz/model_view.py:53-250](), [bertviz/model_view.js:57-428]()

## Implementation Details

### Python Backend

The `model_view` function in `model_view.py` is the main entry point for creating the visualization:

```python
model_view(
    attention=None,          # For self-attention models
    tokens=None,             # Tokens for self-attention models
    sentence_b_start=None,   # Index where sentence B starts
    encoder_attention=None,  # For encoder-decoder models
    decoder_attention=None,  # For encoder-decoder models
    cross_attention=None,    # For encoder-decoder models
    encoder_tokens=None,     # Tokens for encoder
    decoder_tokens=None,     # Tokens for decoder
    include_layers=None,     # Which layers to include
    include_heads=None,      # Which heads to include
    display_mode="dark",     # 'light' or 'dark' theme
    html_action='view'       # 'view' or 'return'
)
```

The function supports two types of transformer architectures:

1. **Self-attention models** (like BERT): Uses the `attention` and `tokens` parameters
2. **Encoder-decoder models** (like T5): Uses separate encoder/decoder/cross attention parameters

For sentence pair inputs, it creates multiple attention views:

| View | Description |
|------|-------------|
| All | All attention patterns |
| Sentence A → Sentence A | Attention within first sentence |
| Sentence B → Sentence B | Attention within second sentence |
| Sentence A → Sentence B | Attention from first to second sentence |
| Sentence B → Sentence A | Attention from second to first sentence |

Sources: [bertviz/model_view.py:10-119]()

### Attention Data Processing

The function processes attention data through the following steps:

1. Validates input parameters and checks for required data
2. Filters layers and heads if specified by `include_layers` and `include_heads`
3. Processes attention tensors using `format_attention()` from `util.py`
4. Formats tokens using `format_special_chars()` to improve readability
5. Converts processed data to JSON format for the JavaScript frontend
6. Generates HTML container and embeds JavaScript code
7. Displays the visualization in the notebook or returns HTML

Sources: [bertviz/model_view.py:53-224](), [bertviz/util.py:4-30]()

### JavaScript Frontend

The visualization is rendered by `model_view.js` using D3.js:

```mermaid
flowchart TD
    A["initialize() Function"] --> B["Set Configuration"]
    B --> C["render() Function"]
    
    C --> D["Set Global Variables"]
    C --> E["Create SVG Container"]
    C --> F["renderAxisLabels()"]
    C --> G["For each Layer/Head"]
    G --> H["renderThumbnail()"]
    H --> I["renderThumbnailAttn()"]
    
    J["Thumbnail Click"] --> K["renderDetail()"]
    K --> L["renderDetailFrame()"]
    K --> M["renderDetailHeading()"]
    K --> N["renderDetailText()"]
    K --> O["renderDetailAttn()"]
```

Key JavaScript functions:
- `initialize()`: Sets up configuration from Python parameters
- `render()`: Main function for creating the visualization
- `renderThumbnail()`: Creates a thumbnail for each layer-head combination
- `renderDetail()`: Displays detailed view when a thumbnail is clicked

Sources: [bertviz/model_view.js:57-428]()

## Visualization Components

### Thumbnail Grid

The core of the Model View is a grid of attention thumbnails:

```mermaid
flowchart TD
    A["Model View Visualization"] --> B["Layer Axis"]
    A --> C["Head Axis"]
    A --> D["Thumbnail Grid"]
    
    D --> E["Layer 0, Head 0"]
    D --> F["Layer 0, Head 1"]
    D --> G["Layer 1, Head 0"]
    D --> H["Layer 1, Head 1"]
    
    E --> I["Attention Pattern"]
    I --> J["Source Token Positions"]
    I --> K["Target Token Positions"]
    I --> L["Attention Lines"]
```

Each thumbnail shows:
- Source tokens (left side)
- Target tokens (right side)
- Attention connections between tokens (lines)
- Line opacity corresponds to attention weight

The thumbnails are organized in a grid where:
- Rows represent layers (0 to N-1)
- Columns represent attention heads (0 to H-1)

Sources: [bertviz/model_view.js:143-149](), [bertviz/model_view.js:271-344]()

### Detail View

When a thumbnail is clicked, a detailed view appears:

```mermaid
flowchart TD
    A["Detailed View"] --> B["Layer/Head Heading"]
    A --> C["Source Tokens"]
    A --> D["Attention Connections"]
    A --> E["Target Tokens"]
    
    C --> F["Interactive Highlighting"]
    D --> G["Weighted Attention Lines"]
    F --> H["Highlight on Hover"]
```

The detail view features:
- Title showing layer and head information
- Left panel with source tokens
- Middle panel with attention connections
- Right panel with target tokens
- Hover interactions to highlight specific attention patterns
- Line thickness/opacity representing attention weights

Sources: [bertviz/model_view.js:151-181](), [bertviz/model_view.js:350-394]()

## Usage Examples

### Basic Usage with BERT

```python
from transformers import AutoModel, AutoTokenizer
from bertviz import model_view

# Load model and tokenizer
model = AutoModel.from_pretrained("bert-base-uncased", 
                                  output_attentions=True)
tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")

# Tokenize input text
inputs = tokenizer("Hello, how are you?", return_tensors="pt")

# Get attention weights
outputs = model(**inputs)
attention = outputs.attentions

# Visualize attention
model_view(
    attention=attention, 
    tokens=tokenizer.convert_ids_to_tokens(inputs.input_ids[0])
)
```

### With Sentence Pairs

```python
# Prepare input with two sentences
inputs = tokenizer("Hello world", "How are you?", return_tensors="pt")
outputs = model(**inputs)
attention = outputs.attentions
tokens = tokenizer.convert_ids_to_tokens(inputs.input_ids[0])

# Find where second sentence starts (after [SEP] token)
sentence_b_start = tokens.index(tokenizer.sep_token) + 1

# Visualize with sentence pair option
model_view(
    attention=attention, 
    tokens=tokens, 
    sentence_b_start=sentence_b_start
)
```

### With Layer and Head Filtering

```python
# Show only specific layers and heads
model_view(
    attention=attention, 
    tokens=tokens,
    include_layers=[0, 2, 4],  # Only layers 0, 2, and 4
    include_heads=[0, 3, 7]    # Only heads 0, 3, and 7
)
```

Sources: [bertviz/model_view.py:10-24]()

## Configuration Options

Model View provides several configuration options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `include_layers` | List of layer indices to include | All layers |
| `include_heads` | List of head indices to include | All heads |
| `display_mode` | Visual theme ("light" or "dark") | "dark" |
| `prettify_tokens` | Clean up token display | True |
| `html_action` | Display or return HTML | "view" |

The `display_mode` parameter controls the visualization appearance:
```python
# Light mode
model_view(attention=attention, tokens=tokens, display_mode="light")

# Dark mode (default)
model_view(attention=attention, tokens=tokens, display_mode="dark")
```

Sources: [bertviz/model_view.py:10-24](), [bertviz/model_view.js:44-55]()

---

# Page: Neuron View

# Neuron View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bertviz/neuron_view.js](bertviz/neuron_view.js)
- [bertviz/neuron_view.py](bertviz/neuron_view.py)
- [images/head-view.gif](images/head-view.gif)
- [images/model-view-noscroll.gif](images/model-view-noscroll.gif)
- [images/neuron-view-dark.gif](images/neuron-view-dark.gif)

</details>



## Purpose and Scope

The Neuron View provides an in-depth visualization of the attention mechanism in Transformer models at the neuron level. Unlike the [Head View](#2.1) and [Model View](#2.2) which visualize attention weights at higher levels, Neuron View exposes the underlying vector computations that produce attention weights, including query and key vectors and their interactions. This visualization helps researchers and developers understand how individual neurons contribute to the self-attention mechanism.

Sources: [bertviz/neuron_view.py:23-26]()

## Overview of Neuron View

Neuron View visualizes the computational process behind the self-attention mechanism in Transformer models. It displays:

1. **Query vectors** for each token in the input sequence
2. **Key vectors** for each token in the input sequence 
3. **Element-wise products** of query and key vectors
4. **Dot products** between query and key vectors
5. **Softmax-normalized attention weights**

This visualization provides insights into how attention scores are calculated from the interaction of query and key vectors.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "User Interface"
        JN["Jupyter Notebook"]
    end
    
    subgraph "Python Backend (neuron_view.py)"
        show["show()"]
        getAttn["get_attention()"]
        format["format_special_chars()"]
    end
    
    subgraph "JavaScript Frontend (neuron_view.js)"
        render["render()"]
        renderVisExpanded["renderVisExpanded()"]
        renderVisCollapsed["renderVisCollapsed()"]
        showComputation["showComputation()"]
    end
    
    subgraph "Model"
        transformer["Transformer Model"]
    end
    
    JN -->|"Call"| show
    show -->|"Extract\nattention data"| getAttn
    getAttn -->|"Query model\nfor attention"| transformer
    transformer -->|"Return attention\nqueries, keys"| getAttn
    getAttn -->|"Return formatted\nattention data"| show
    show -->|"Inject params\nand JavaScript"| JN
    JN -->|"Execute"| render
    render -->|"Expanded view"| renderVisExpanded
    render -->|"Collapsed view"| renderVisCollapsed
    renderVisExpanded -->|"Show computation\non hover"| showComputation
```

Sources: [bertviz/neuron_view.py:37-98](), [bertviz/neuron_view.js:75-106]()

## How Neuron View Works

Neuron View provides two display modes:

1. **Collapsed View**: A simplified view showing only tokens and attention weights between them
2. **Expanded View**: A detailed view showing the full computation process from query/key vectors to attention weights

When a user hovers over a token in the left text panel, the visualization highlights the computation process for that token's query vector and its interaction with all key vectors.

### Data Flow Diagram

```mermaid
flowchart LR
    Input["Input Text"] -->|"Tokenize"| Tokens["Tokens"]
    Tokens -->|"Feed to model"| Model["Transformer Model"]
    
    Model -->|"Extract"| QVectors["Query Vectors"]
    Model -->|"Extract"| KVectors["Key Vectors"]
    Model -->|"Extract"| Attention["Attention Weights"]
    
    QVectors --> PyBackend["Python Backend\n(neuron_view.py)"]
    KVectors --> PyBackend
    Attention --> PyBackend
    
    PyBackend -->|"Format data as JSON"| JSFrontend["JavaScript Frontend\n(neuron_view.js)"]
    
    JSFrontend -->|"Render"| Visualization["Interactive Visualization"]
    
    subgraph "User Interaction"
        Visualization -->|"Hover over token"| HighlightQuery["Highlight Query Vector"]
        HighlightQuery --> ShowProduct["Show Element-wise Product"]
        ShowProduct --> ShowDotProduct["Show Dot Product"]
        ShowDotProduct --> ShowAttention["Show Attention Weight"]
    end
```

Sources: [bertviz/neuron_view.py:101-129](), [bertviz/neuron_view.js:881-913]()

## Component Details

### Python Backend

The Python backend is responsible for extracting attention data from the transformer model and preparing it for visualization.

#### Main Components

- **show()**: Entry point function that initializes the visualization
- **get_attention()**: Extracts attention data, query vectors, and key vectors from the model

#### Supported Models

Neuron View supports various transformer models:

| Model Type | Supported | Notes |
|------------|-----------|-------|
| BERT       | Yes       | Supports sentence pairs |
| GPT-2      | Yes       | Single sentence only |
| XLNet      | Yes       | Single sentence only |
| RoBERTa    | Yes       | Supports sentence pairs |

Sources: [bertviz/neuron_view.py:37-98](), [bertviz/neuron_view.py:101-129]()

### JavaScript Frontend

The JavaScript frontend renders the interactive visualization using D3.js.

#### Key Visualization Components

```mermaid
flowchart TD
    subgraph "Visualization Components"
        leftText["Left Text\n(Source Tokens)"]
        queryVectors["Query Vectors"]
        keyVectors["Key Vectors"]
        productVectors["Element-wise Product"]
        dotProduct["Dot Product"]
        rightText["Right Text\n(Target Tokens)"]
    end
    
    subgraph "Interactive Components"
        hover["Hover Events"]
        expand["Expand/Collapse Toggle"]
        layerSelect["Layer Selector"]
        headSelect["Head Selector"]
        filterSelect["Attention Filter\n(for sentence pairs)"]
    end
    
    hover -->|"Triggers"| computation["Computation Visualization"]
    
    computation -->|"Updates"| queryVectors
    computation -->|"Updates"| keyVectors
    computation -->|"Updates"| productVectors
    computation -->|"Updates"| dotProduct
    computation -->|"Updates"| rightText
    
    expand -->|"Toggles between"| expandedView["Expanded View"]
    expand -->|"Toggles between"| collapsedView["Collapsed View"]
    
    layerSelect -->|"Changes"| dataLayer["Active Layer Data"]
    headSelect -->|"Changes"| dataHead["Active Head Data"]
    filterSelect -->|"Changes"| dataFilter["Attention Filter"]
```

Sources: [bertviz/neuron_view.js:108-121](), [bertviz/neuron_view.js:123-151]()

## Visualization Details

### Expanded View

The expanded view shows the entire computation process of attention:

1. **Query Vectors**: Visualized as colored rectangles for each token, with color intensity representing the value magnitude
2. **Key Vectors**: Similar to query vectors, displayed for each token
3. **Element-wise Product**: Shows the result of multiplying query and key vectors element-wise
4. **Dot Product**: Shows the scalar result of the dot product computation
5. **Attention Weight**: Shows the softmax-normalized attention weight

This view helps users understand how attention is calculated from query and key vectors.

Sources: [bertviz/neuron_view.js:123-151](), [bertviz/neuron_view.js:424-520]()

### Collapsed View

The collapsed view shows only:

1. **Source tokens** (left text)
2. **Target tokens** (right text)
3. **Attention weights** represented as lines between tokens

This simplified view is useful for a quick overview of attention patterns.

Sources: [bertviz/neuron_view.js:108-121](), [bertviz/neuron_view.js:391-422]()

### Element Representation

```mermaid
flowchart LR
    subgraph "Vector Elements"
        direction TB
        VE1["Positive Element"] --> PR1["Higher Opacity Blue"]
        VE2["Negative Element"] --> PR2["Higher Opacity Orange"]
        VE3["Near-Zero Element"] --> PR3["Low Opacity"]
    end
    
    subgraph "Attention Lines"
        direction TB
        AW1["High Attention"] --> AR1["High Opacity Line"]
        AW2["Low Attention"] --> AR2["Low Opacity Line"]
        AW3["Zero Attention"] --> AR3["No Line"]
    end
```

Sources: [bertviz/neuron_view.js:42-73](), [bertviz/neuron_view.js:489-519]()

## Interactive Features

Neuron View provides several interactive features to explore attention:

1. **Token Hovering**: When a token is hovered on the left side, the visualization highlights:
   - The token's query vector
   - The element-wise products with all key vectors
   - The resulting dot products
   - The attention weights

2. **Layer/Head Selection**: Users can select different layers and attention heads to explore different parts of the model.

3. **Expand/Collapse**: Toggle between expanded view (showing computation details) and collapsed view (showing only attention weights).

4. **Attention Filtering**: For sentence pairs, users can filter attention patterns (e.g., only show attention from sentence A to sentence B).

Sources: [bertviz/neuron_view.js:575-658](), [bertviz/neuron_view.js:737-831](), [bertviz/neuron_view.js:881-943]()

## Computation Visualization

Neuron View visualizes the attention computation process as follows:

```mermaid
flowchart LR
    q["Query Vector (q)"] --> mul["Element-wise\nMultiplication"]
    k["Key Vector (k)"] --> mul
    mul --> sum["Sum"]
    sum --> dot["Dot Product (q⋅k)"]
    dot --> sm["Softmax"]
    sm --> attn["Attention Weight"]
    
    subgraph "Vector Visualization"
        qv["Colored Rectangles\nfor Vector Elements"]
    end
    
    subgraph "Product Visualization"
        pv["Highlighted Rectangles\nShowing Element-wise Products"]
    end
    
    subgraph "Dot Product Visualization"
        dpv["Single Colored Box\nShowing Scalar Value"]
    end
    
    subgraph "Attention Visualization"
        av["Colored Line with Opacity\nProportional to Attention Weight"]
    end
    
    q --- qv
    mul --- pv
    dot --- dpv
    attn --- av
```

Sources: [bertviz/neuron_view.js:881-943](), [bertviz/neuron_view.js:881-943]()

## Usage Example

To use Neuron View, a user would:

1. Import the BERTViz library
2. Load a model and tokenizer
3. Call the `neuron_view.show()` function with input text

Basic usage example (to be executed in a Jupyter notebook):

```python
from bertviz import neuron_view
from transformers import AutoModel, AutoTokenizer

# Load model and tokenizer
model_name = "bert-base-uncased"
model = AutoModel.from_pretrained(model_name, output_attentions=True)
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Define input text
sentence_a = "The cat sat on the mat."

# Show neuron view visualization
neuron_view.show(model, model_type="bert", tokenizer=tokenizer, 
                 sentence_a=sentence_a)
```

Sources: [bertviz/neuron_view.py:37-98]()

## Technical Implementation

### Attention Extraction

The `get_attention()` function extracts attention data from the model, including:

1. Attention weights for each layer and head
2. Query vectors for each token
3. Key vectors for each token

This data is formatted into a structured JSON object that the JavaScript visualization can consume.

Sources: [bertviz/neuron_view.py:101-269]()

### Visualization Rendering

The JavaScript code uses D3.js to render the visualization. The main rendering functions are:

- `render()`: Main rendering function
- `renderVisExpanded()`: Renders the expanded view
- `renderVisCollapsed()`: Renders the collapsed view
- `renderVectors()`: Renders query and key vectors
- `renderText()`: Renders token text
- `showComputation()`: Updates the visualization when a token is hovered

Sources: [bertviz/neuron_view.js:75-106](), [bertviz/neuron_view.js:108-121](), [bertviz/neuron_view.js:123-151](), [bertviz/neuron_view.js:424-520](), [bertviz/neuron_view.js:522-659](), [bertviz/neuron_view.js:881-943]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bertviz/head_view.js](bertviz/head_view.js)
- [bertviz/head_view.py](bertviz/head_view.py)
- [bertviz/model_view.js](bertviz/model_view.js)
- [bertviz/model_view.py](bertviz/model_view.py)
- [bertviz/neuron_view.js](bertviz/neuron_view.js)
- [bertviz/neuron_view.py](bertviz/neuron_view.py)
- [bertviz/util.py](bertviz/util.py)

</details>



This document provides a technical overview of the BERTViz system architecture, focusing on how the components interact to visualize attention in Transformer models. For detailed information about specific visualization types, see [Visualization Types](#2) and its subpages.

## High-Level Architecture

BERTViz follows a client-server architecture pattern, where:
1. Python components extract and process attention data from transformer models
2. JavaScript components render interactive visualizations using D3.js
3. Data flows from Python to JavaScript as JSON through Jupyter notebook integration

```mermaid
graph TD
    subgraph "Python Backend"
        Extraction["Attention Extraction"]
        Processing["Data Processing"]
        HTMLGen["HTML/JS Generation"]
    end
    
    subgraph "JavaScript Frontend"
        D3["D3.js Rendering"]
        Vis["Interactive Visualization"]
    end
    
    subgraph "Visualization Types"
        HeadView["Head View"]
        ModelView["Model View"]
        NeuronView["Neuron View"]
    end
    
    Model["Transformer Model"] --> Extraction
    Extraction --> Processing
    Processing --> HTMLGen
    HTMLGen --> D3
    D3 --> Vis
    Vis --> HeadView & ModelView & NeuronView
```

Sources: [bertviz/head_view.py](bertviz/head_view.py), [bertviz/model_view.py](bertviz/model_view.py), [bertviz/neuron_view.py](bertviz/neuron_view.py)

## Python-JavaScript Bridge

BERTViz connects Python backend processing with JavaScript frontend visualization through a specific bridge pattern:

```mermaid
sequenceDiagram
    participant User as "Jupyter Notebook"
    participant Python as "Python Functions"
    participant JS as "JavaScript (D3.js)"
    participant HTML as "HTML Elements"
    
    User->>Python: Call visualization function
    Python->>Python: Extract attention data
    Python->>Python: Process data
    Python->>HTML: Generate HTML skeleton
    Python->>JS: Convert data to JSON
    Python->>JS: Generate JS with embedded data
    JS->>HTML: Render visualization
    HTML->>User: Display in notebook cell
```

Each visualization type follows this pattern, with the key step being the JSON serialization of attention data that's embedded directly in the generated JavaScript.

Sources: [bertviz/head_view.py:215-221](bertviz/head_view.py:215-221), [bertviz/model_view.py:227-233](bertviz/model_view.py:227-233), [bertviz/neuron_view.py:86-90](bertviz/neuron_view.py:86-90)

## Core Components

The BERTViz system consists of several core components that work together to provide attention visualizations.

### Attention Extraction and Processing

```mermaid
flowchart TD
    Model["Transformer Model"] -->|"output_attentions=True"| RawAttn["Raw Attention Weights"]
    RawAttn --> FormatAttn["format_attention()"]
    Model -->|"tokenization"| Tokens["Token IDs"]
    Tokens --> FormatTokens["format_special_chars()"]
    
    FormatAttn --> ProcessedAttn["Processed Attention Arrays"]
    FormatTokens --> ProcessedTokens["Formatted Token Strings"]
    
    ProcessedAttn --> JSONData["JSON Data Structure"]
    ProcessedTokens --> JSONData
    
    subgraph "Attention Data Structure"
        JSONData -->|"contains"| LayerData["Layer Data"]
        JSONData -->|"contains"| HeadData["Head Data"]
        JSONData -->|"contains"| TokenPairs["Token Pair Mappings"]
    end
```

The main attention processing utility functions are located in `util.py`:
- `format_attention()`: Reformats raw attention tensors for visualization
- `format_special_chars()`: Cleans up tokenizer special characters for display

Sources: [bertviz/util.py:4-18](bertviz/util.py:4-18), [bertviz/util.py:29-30](bertviz/util.py:29-30)

### Python Backend Components

Each visualization type has its own Python module with a main entry function:

| Visualization | Module | Main Function | Purpose |
|---------------|--------|--------------|---------|
| Head View | `head_view.py` | `head_view()` | Visualize attention patterns between tokens for specific heads |
| Model View | `model_view.py` | `model_view()` | Provide overview of attention across all layers and heads |
| Neuron View | `neuron_view.py` | `show()` | Display neuron-level details of query and key vectors |

These functions share a common pattern:
1. Extract and validate attention data
2. Format attention data and tokens
3. Generate HTML with a unique div ID
4. Create parameters object with attention data
5. Load and inject JavaScript with the parameters

Sources: [bertviz/head_view.py:10-238](bertviz/head_view.py:10-238), [bertviz/model_view.py:10-250](bertviz/model_view.py:10-250), [bertviz/neuron_view.py:37-98](bertviz/neuron_view.py:37-98)

### JavaScript Frontend Components

Each visualization has a corresponding JavaScript file that renders the visualization:

```mermaid
classDiagram
    class BaseVisualization {
        +params
        +initialize()
        +render()
    }
    
    class HeadView {
        +renderText()
        +renderAttention()
        +highlightSelection()
    }
    
    class ModelView {
        +renderAxisLabels()
        +renderThumbnail()
        +renderDetail()
    }
    
    class NeuronView {
        +renderVectors()
        +renderDotProducts()
        +showComputation()
    }
    
    BaseVisualization <|-- HeadView
    BaseVisualization <|-- ModelView
    BaseVisualization <|-- NeuronView
```

The JavaScript components use D3.js to create interactive visualizations. Each visualization file:
1. Loads parameters passed from Python
2. Sets up event handlers for interactive elements
3. Renders SVG elements for the visualization
4. Implements interactivity (hover, click, selection)

Sources: [bertviz/head_view.js:24-374](bertviz/head_view.js:24-374), [bertviz/model_view.js:23-430](bertviz/model_view.js:23-430), [bertviz/neuron_view.js:24-1128](bertviz/neuron_view.js:24-1128)

## Visualization Architecture Details

### Head View Architecture

The Head View visualization focuses on attention patterns between tokens for selected heads in a specific layer.

```mermaid
flowchart TD
    HeadViewFunc["head_view() function"] -->|"Processes"| AttnData["Attention Data"]
    HeadViewFunc -->|"Generates"| HTML["HTML with Divs"]
    HeadViewFunc -->|"Generates"| JS["JavaScript with JSON Data"]
    
    HTML -->|"Contains"| LayerSelect["Layer Selector"]
    HTML -->|"Contains"| HeadSelect["Head Checkboxes"]
    HTML -->|"Contains"| VisDiv["Visualization Container"]
    
    JS -->|"Renders"| Tokens["Token Text"]
    JS -->|"Renders"| AttnLines["Attention Connection Lines"]
    
    AttnLines -->|"Controlled by"| HeadSelect
    AttnLines -->|"Controlled by"| LayerSelect
    
    Tokens -->|"Interacts with"| Highlighting["Token Highlighting"]
```

Key technical elements:
- Uses a checkbox UI to toggle visibility of different attention heads
- Renders attention as lines with thickness/opacity representing attention weight
- Supports filtering by layer and head
- Handles special case for sentence pair inputs with multiple view options

Sources: [bertviz/head_view.py:10-52](bertviz/head_view.py:10-52), [bertviz/head_view.js:24-46](bertviz/head_view.js:24-46), [bertviz/head_view.js:82-111](bertviz/head_view.js:82-111)

### Model View Architecture

The Model View provides a bird's-eye view of attention across all layers and heads.

```mermaid
flowchart TD
    ModelViewFunc["model_view() function"] -->|"Processes"| AttnData["Attention Data"]
    ModelViewFunc -->|"Generates"| HTML["HTML with Divs"]
    ModelViewFunc -->|"Generates"| JS["JavaScript with JSON Data"]
    
    HTML -->|"Contains"| FilterSelect["Filter Selector"]
    HTML -->|"Contains"| VisDiv["Visualization Container"]
    
    JS -->|"Renders"| AxisLabels["Layer/Head Labels"]
    JS -->|"Renders"| Thumbnails["Attention Thumbnails"]
    JS -->|"Renders"| DetailView["Detail View"]
    
    Thumbnails -->|"Click triggers"| DetailView
    DetailView -->|"Shows"| DetailAttn["Detailed Attention"]
```

Key technical elements:
- Provides matrix of small attention visualizations (thumbnails)
- Clicking a thumbnail shows detailed view
- Supports filtering different types of attention (self-attention, cross-attention)
- Uses color-coding to distinguish layers

Sources: [bertviz/model_view.py:10-53](bertviz/model_view.py:10-53), [bertviz/model_view.js:57-85](bertviz/model_view.js:57-85), [bertviz/model_view.js:144-148](bertviz/model_view.js:144-148)

### Neuron View Architecture

The Neuron View visualizes the attention computation process at the neuron level.

```mermaid
flowchart TD
    ShowFunc["show() function"] -->|"Calls"| GetAttn["get_attention() function"]
    GetAttn -->|"Returns"| AttnData["Attention, Queries, Keys"]
    ShowFunc -->|"Generates"| HTML["HTML with Divs"]
    ShowFunc -->|"Generates"| JS["JavaScript with Data"]
    
    JS -->|"Renders"| LayerHead["Layer/Head Selectors"]
    JS -->|"Renders"| TokenText["Token Text"]
    JS -->|"Renders"| QueryVecs["Query Vectors"]
    JS -->|"Renders"| KeyVecs["Key Vectors"]
    JS -->|"Renders"| Products["Element-wise Products"]
    JS -->|"Renders"| DotProds["Dot Products"]
    
    TokenText -->|"Selection drives"| VectorHighlight["Vector Highlighting"]
    QueryVecs & KeyVecs -->|"Multiplication shows"| Products
    Products -->|"Summation gives"| DotProds
    DotProds -->|"Softmax gives"| Attention["Attention Weights"]
```

Key technical elements:
- Visualizes intermediate computation steps in attention mechanism
- Shows query and key vectors with element-wise products
- Illustrates the mathematical process behind attention
- Allows selection of specific layer and head

Sources: [bertviz/neuron_view.py:37-98](bertviz/neuron_view.py:37-98), [bertviz/neuron_view.py:101-269](bertviz/neuron_view.py:101-269), [bertviz/neuron_view.js:78-106](bertviz/neuron_view.js:78-106)

## Integration with Jupyter Notebooks

BERTViz is designed to be used in Jupyter notebooks, with specific integration mechanisms:

```mermaid
flowchart TD
    ModelOutput["Transformer Model Output"] -->|"Passed to"| BERTVizFunc["BERTViz Visualization Function"]
    BERTVizFunc -->|"Creates"| HTMLContent["HTML Content"]
    BERTVizFunc -->|"Creates"| JSContent["JavaScript Content"]
    
    HTMLContent -->|"Displayed via"| IPythonHTML["IPython.display.HTML()"]
    JSContent -->|"Executed via"| IPythonJS["IPython.display.Javascript()"]
    
    IPythonHTML & IPythonJS -->|"Rendered in"| NotebookCell["Notebook Cell Output"]
    
    UniqueID["UUID Generation"] -->|"Ensures"| MultipleVis["Multiple Visualizations\nper Notebook"]
```

The integration uses several IPython display mechanisms:
- `IPython.display.HTML()` for rendering HTML elements
- `IPython.display.Javascript()` for executing JavaScript code
- Unique div IDs (generated with `uuid.uuid4()`) to allow multiple visualizations in one notebook
- Also supports returning HTML objects for custom embedding (`html_action='return'`)

Sources: [bertviz/head_view.py:168-235](bertviz/head_view.py:168-235), [bertviz/model_view.py:179-247](bertviz/model_view.py:179-247), [bertviz/neuron_view.py:53-96](bertviz/neuron_view.py:53-96)

## Data Flow Through the System

The complete data flow from transformer model to visualization follows this path:

```mermaid
flowchart LR
    Model["Transformer Model"] -->|"Forward Pass\nwith output_attentions=True"| AttentionWeights["Attention Weights\n(PyTorch Tensors)"]
    
    AttentionWeights -->|"format_attention()"| FormattedAttention["Formatted Attention\n(Reshaped Tensors)"]
    
    Tokenizer["Tokenizer"] -->|"tokenize()"| TokenIDs["Token IDs"]
    TokenIDs -->|"format_special_chars()"| FormattedTokens["Formatted Tokens\n(Human-readable)"]
    
    FormattedAttention & FormattedTokens -->|"Combined into"| AttentionData["Attention Data Structure"]
    
    AttentionData -->|"json.dumps()"| JSONData["JSON Data"]
    
    JSONData -->|"Embedded in"| JavaScript["JavaScript Code"]
    
    JavaScript -->|"Executed in"| Browser["Browser/Notebook"]
    
    subgraph "D3.js Visualization"
        Browser -->|"Creates"| SVGElements["SVG Elements"]
        SVGElements -->|"Renders"| VisualElements["Visual Elements\n(Lines, Rectangles, Text)"]
        VisualElements -->|"Responds to"| UserInteraction["User Interaction\n(Hover, Click)"]
    end
```

This architecture enables BERTViz to provide interactive visualizations of attention mechanisms directly in Jupyter notebooks, making it a valuable tool for understanding and analyzing transformer models.

Sources: [bertviz/head_view.py:52-115](bertviz/head_view.py:52-115), [bertviz/model_view.py:54-120](bertviz/model_view.py:54-120), [bertviz/neuron_view.py:101-160](bertviz/neuron_view.py:101-160)

---

# Page: Attention Extraction

# Attention Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bertviz/tests/test_attention.py](bertviz/tests/test_attention.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains how BERTViz extracts attention weights from transformer models for visualization. Attention extraction is a critical component that bridges the gap between transformer models and the visualization tools provided by BERTViz. This page focuses specifically on the technical details of accessing, retrieving, and formatting attention data for use in the visualization components. 

For information about the Python backend that processes this attention data, see [Python Backend](#3.2). For details about the visualization components themselves, see [Visualization Types](#2).

## Attention Extraction Process

The attention extraction process in BERTViz follows a sequence of steps to retrieve and format attention data from transformer models.

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["Input Text"] -->|"Tokenization"| B["Tokenized Input"]
        B -->|"Model Forward Pass\nwith output_attentions=True"| C["Model Outputs"]
    end
    
    subgraph "Attention Extraction"
        C -->|"Access last element\nof outputs tuple"| D["Raw Attention Tensors"]
        D -->|"Format according to\nmodel type"| E["Formatted Attention Data"]
    end
    
    subgraph "Token Processing"
        B -->|"convert_ids_to_tokens"| F["Token Representations"]
    end
    
    E --> G["Visualization Component"]
    F --> G
```

**Diagram: Attention Extraction Flow**

Sources: [README.md:87-100]()

## Configuration for Attention Output

To extract attention weights from Hugging Face transformer models, you must configure the model to output attention values when it is loaded:

```python
model = AutoModel.from_pretrained("model-name", output_attentions=True)
```

When the `output_attentions` parameter is set to `True`, the model will include attention weights in its outputs. These weights can then be accessed from the model outputs after performing a forward pass.

Sources: [README.md:87-100]()

## Accessing Attention Weights

After running the model with the input text, attention weights can be accessed from the model outputs. The exact method depends on the model type:

### Self-Attention Models (BERT, GPT-2, etc.)

For standard self-attention models like BERT or GPT-2, attention weights are typically retrieved as follows:

```python
outputs = model(inputs)
attention = outputs[-1]  # Last element contains attention when output_attentions=True
```

The attention data is returned as a tuple of tensors with the following structure:

```mermaid
flowchart TD
    A["attention\n(Tuple of tensors)"] --> B["Layer 0\n(tensor)"]
    A --> C["Layer 1\n(tensor)"]
    A --> D["..."]
    A --> E["Layer N\n(tensor)"]
    
    B --> F["Shape: [batch_size, num_heads, seq_length, seq_length]"]
    
    subgraph "Tensor Dimensions"
        G["batch_size: Number of samples in batch (usually 1)"]
        H["num_heads: Number of attention heads in the model"]
        I["seq_length: Length of the input sequence"]
    end
```

**Diagram: Attention Data Structure for Self-Attention Models**

Sources: [README.md:157-161](), [bertviz/tests/test_attention.py:47-53]()

### Encoder-Decoder Models (BART, T5, etc.)

For encoder-decoder models, the attention extraction is more complex as it involves three types of attention:

1. **Encoder self-attention**: Attention within the encoder
2. **Decoder self-attention**: Attention within the decoder
3. **Cross-attention**: Attention from decoder to encoder

These are accessed as follows:

```python
outputs = model(input_ids=encoder_input_ids, decoder_input_ids=decoder_input_ids)
encoder_attention = outputs.encoder_attentions
decoder_attention = outputs.decoder_attentions
cross_attention = outputs.cross_attentions
```

Sources: [README.md:224-241]()

## Attention Data Processing

The raw attention tensors extracted from the model need to be processed and formatted for visualization. This involves several steps:

### 1. Converting Input IDs to Tokens

To make the visualization meaningful, the input IDs need to be converted back to human-readable tokens:

```python
tokens = tokenizer.convert_ids_to_tokens(inputs[0])
```

### 2. Formatting Attention for Visualization

The `head_view`, `model_view`, and `neuron_view` functions in BERTViz handle the formatting of attention data for visualization. Each view has different requirements for the format of the attention data.

Sources: [README.md:157-161](), [README.md:224-241]()

## Special Cases in Attention Extraction

### Sentence Pairs

For models like BERT that can process sentence pairs, BERTViz provides special handling to visualize attention between the two sentences. This requires identifying the start index of the second sentence:

```mermaid
flowchart LR
    A["Input: Sentence A + Sentence B"] --> B["Model Processing"]
    B --> C["Attention Matrix"]
    
    subgraph "Attention Splitting"
        C --> D["A→A\nAttention between\ntokens in sentence A"]
        C --> E["A→B\nAttention from tokens in\nsentence A to tokens in B"]
        C --> F["B→A\nAttention from tokens in\nsentence B to tokens in A"]
        C --> G["B→B\nAttention between\ntokens in sentence B"]
    end
```

**Diagram: Attention Processing for Sentence Pairs**

Sources: [README.md:296-328](), [bertviz/tests/test_attention.py:17-74]()

### Testing Attention Extraction

BERTViz includes comprehensive tests to ensure that attention extraction works correctly for different model types. These tests verify that:

1. The attention matrices have the correct format
2. Attention probabilities sum to 1 for each token
3. Attention submatrices (for sentence pairs) can be reassembled correctly

Sources: [bertviz/tests/test_attention.py:17-189]()

## Integration with Neuron View

The Neuron View requires additional data beyond standard attention weights. It needs access to the query and key vectors used to compute attention. This is handled by specialized versions of models in the `transformers_neuron_view` module:

```python
from bertviz.transformers_neuron_view import BertModel
from bertviz.neuron_view import get_attention

# This function extracts not just attention weights but also query/key vectors
attn_data = get_attention(model, model_type, tokenizer, sentence_a, sentence_b, include_queries_and_keys=True)
```

The `get_attention` function returns a more comprehensive data structure that includes query and key vectors in addition to attention weights.

Sources: [README.md:177-195](), [bertviz/tests/test_attention.py:1-3]()

## Summary

Attention extraction in BERTViz is the critical first step that enables the visualization of attention patterns in transformer models. By configuring models to output attention and properly formatting this data, BERTViz provides a bridge between the mathematical representations inside the models and the interactive visualizations that help users understand how these models work.

The extraction process handles different model architectures (self-attention vs. encoder-decoder), supports single sentences and sentence pairs, and provides the necessary data structures for all three visualization types (Head View, Model View, and Neuron View).

---

# Page: Python Backend

# Python Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bertviz/head_view.py](bertviz/head_view.py)
- [bertviz/model_view.py](bertviz/model_view.py)
- [bertviz/tests/test_attention.py](bertviz/tests/test_attention.py)
- [bertviz/util.py](bertviz/util.py)

</details>



The Python Backend of BERTViz is responsible for extracting attention data from transformer models, processing this data into appropriate formats, and generating the HTML/JavaScript code needed for visualization. This page details the core components of the backend, their functions, and the data processing pipeline. For information about how attention is extracted from models, see [Attention Extraction](#3.1), and for details on the JavaScript visualization components, see [JavaScript Frontend](#3.3).

## Core Components

The Python Backend consists of several key modules, each responsible for a specific visualization type or utility function:

```mermaid
graph TD
    subgraph "Python Backend Components"
        HV["head_view.py"]
        MV["model_view.py"]
        NV["neuron_view.py"]
        UT["util.py"]
        AT["attention.py"]
    end
    
    HV -->|"Provides"| HVF["head_view() function"]
    MV -->|"Provides"| MVF["model_view() function"]
    NV -->|"Provides"| NVF["neuron_view() function"]
    
    UT -->|"Supports"| HV
    UT -->|"Supports"| MV
    UT -->|"Supports"| NV
    
    AT -->|"Extracts attention from"| MOD["Transformer Models"]
    MOD -->|"Feeds data to"| HV
    MOD -->|"Feeds data to"| MV
    MOD -->|"Feeds data to"| NV
```

Sources: [bertviz/head_view.py](), [bertviz/model_view.py](), [bertviz/util.py]()

### Main Visualization Modules

| Module | Main Function | Purpose |
|--------|---------------|---------|
| head_view.py | `head_view()` | Visualizes attention for individual heads at specific layers |
| model_view.py | `model_view()` | Provides a bird's-eye view of attention across all layers and heads |
| neuron_view.py | `neuron_view()` | Shows neuron-level details including query and key vectors |

Each module contains a primary function that processes attention data and generates the appropriate visualization. These functions share a similar structure but have specialized parameters and processing for their respective visualization types.

Sources: [bertviz/head_view.py:10-51](), [bertviz/model_view.py:10-52]()

## Data Processing Flow

The Python Backend follows a consistent pattern for processing attention data across all visualization types:

```mermaid
flowchart LR
    subgraph "Input"
        TM["Transformer Model"]
        TK["Tokens"]
    end
    
    subgraph "Processing"
        EX["Extract Attention Weights"]
        FA["format_attention()"]
        FC["format_special_chars()"]
        PR["Prepare JSON Data"]
    end
    
    subgraph "Output"
        HTML["Generate HTML"]
        JS["Load JavaScript"]
        DISP["Display or Return"]
    end
    
    TM -->|"Output attention matrices"| EX
    TK -->|"Provide tokens"| PR
    EX -->|"Raw attention tensors"| FA
    FA -->|"Formatted attention"| PR
    TK -->|"Optional prettifying"| FC
    FC -->|"Formatted tokens"| PR
    PR -->|"JSON parameters"| HTML
    PR -->|"JSON parameters"| JS
    HTML -->|"Create visualization container"| DISP
    JS -->|"Visualization logic"| DISP
```

Sources: [bertviz/head_view.py:53-238](), [bertviz/model_view.py:54-250](), [bertviz/util.py]()

### Attention Data Processing

The backend handles different types of attention data:
1. **Self-attention** (for models like BERT)
2. **Encoder-decoder attention** (for models like T5 or BART):
   - Encoder self-attention
   - Decoder self-attention
   - Cross-attention between encoder and decoder

Each visualization module validates the input data, formats it appropriately using utility functions, and prepares it for visualization.

Sources: [bertviz/head_view.py:54-162](), [bertviz/model_view.py:54-176]()

## Key Utility Functions

The `util.py` module provides critical functions for processing attention data:

```mermaid
classDiagram
    class util {
        +format_attention(attention, layers, heads)
        +num_layers(attention)
        +num_heads(attention)
        +format_special_chars(tokens)
    }
    
    class "format_attention()" {
        +Filters specified layers
        +Filters specified heads
        +Squeezes attention tensors
        +Returns stacked tensor
    }
    
    class "format_special_chars()" {
        +Removes special characters
        +Cleans tokenizer artifacts
    }
    
    util --> "format_attention()"
    util --> "num_layers()"
    util --> "num_heads()"
    util --> "format_special_chars()"
```

Sources: [bertviz/util.py:1-31]()

### Common Utility Functions

- `format_attention()`: Processes raw attention tensors, squeezing dimensions and filtering by specified layers and heads.
- `num_layers()`: Returns the number of layers in an attention tensor.
- `num_heads()`: Returns the number of attention heads in a layer.
- `format_special_chars()`: Cleans up special characters from tokenized text for better readability.

Sources: [bertviz/util.py:4-18](), [bertviz/util.py:21-30]()

## Interface with JavaScript Frontend

The Python Backend generates HTML and JavaScript code that is displayed in a Jupyter notebook:

```mermaid
flowchart LR
    subgraph "Python Backend"
        PROC["Process Attention Data"]
        JSON["Format as JSON"]
        GEN["Generate Unique ID"]
        HTML["Create HTML Container"]
        JS["Load JavaScript"]
    end
    
    subgraph "Bridge"
        PARAMS["JSON Parameters"]
        DISPLAY["IPython Display"]
    end
    
    subgraph "JavaScript Frontend"
        VIS["Visualization Script"]
        D3["D3.js Rendering"]
    end
    
    PROC --> JSON
    JSON --> PARAMS
    GEN --> HTML
    HTML --> DISPLAY
    JS -->|"Replace PYTHON_PARAMS"| PARAMS
    JS --> DISPLAY
    DISPLAY -->|"Execute in Notebook"| VIS
    VIS -->|"Render visualization"| D3
```

Sources: [bertviz/head_view.py:167-238](), [bertviz/model_view.py:177-250]()

### HTML and JavaScript Generation

1. The backend generates a unique ID for each visualization to enable multiple visualizations in a single notebook.
2. It creates an HTML container with appropriate elements (selectors, filters, etc.).
3. It loads the corresponding JavaScript file and replaces a placeholder (`PYTHON_PARAMS`) with the JSON-formatted attention data.
4. The visualization is either displayed directly in the notebook or returned as an HTML object for further processing.

Examples from `head_view.py`:

```python
# Generate unique ID
vis_id = 'bertviz-%s'%(uuid.uuid4().hex)

# Create HTML container
vis_html = f"""      
    <div id="{vis_id}" style="font-family:'Helvetica Neue', Helvetica, Arial, sans-serif;">
        <span style="user-select:none">
            Layer: <select id="layer"></select>
            {select_html}
        </span>
        <div id='vis'></div>
    </div>
"""

# Load JavaScript and replace parameters
vis_js = open(os.path.join(__location__, 'head_view.js')).read().replace("PYTHON_PARAMS", json.dumps(params))
```

Sources: [bertviz/head_view.py:167-221](), [bertviz/model_view.py:178-234]()

## Function Parameters and Configuration

All visualization functions accept configuration parameters that control how the visualization is displayed:

```mermaid
graph TD
    subgraph "Common Parameters"
        AT["attention"]
        TK["tokens"]
        PRT["prettify_tokens"]
        INC["include_layers"]
        ACT["html_action"]
    end
    
    subgraph "Head View Specific"
        LAY["layer"]
        HDS["heads"]
    end
    
    subgraph "Model View Specific"
        DM["display_mode"]
        IH["include_heads"]
    end
    
    subgraph "Encoder-Decoder Parameters"
        EA["encoder_attention"]
        DA["decoder_attention"]
        CA["cross_attention"]
        ET["encoder_tokens"]
        DT["decoder_tokens"]
    end
    
    AT --> FUNC["Visualization Function"]
    TK --> FUNC
    PRT --> FUNC
    INC --> FUNC
    ACT --> FUNC
    LAY --> FUNC
    HDS --> FUNC
    DM --> FUNC
    IH --> FUNC
    EA --> FUNC
    DA --> FUNC
    CA --> FUNC
    ET --> FUNC
    DT --> FUNC
```

Sources: [bertviz/head_view.py:10-51](), [bertviz/model_view.py:10-52]()

### Output Options

The Python backend provides two output options controlled by the `html_action` parameter:
1. `'view'`: Displays the visualization directly in the notebook (default)
2. `'return'`: Returns an HTML object for further processing or custom display

Sources: [bertviz/head_view.py:215-238](), [bertviz/model_view.py:227-250]()

## Error Handling and Validation

The Python Backend includes robust validation to ensure that attention data matches token count and appropriate parameters are provided:

- Validates that attention matrices match the token count
- Ensures required parameters are provided based on the model type
- Handles sentence pair inputs appropriately
- Manages encoder-decoder models with specialized processing

Sources: [bertviz/head_view.py:189-201](), [bertviz/model_view.py:199-211]()

---

# Page: JavaScript Frontend

# JavaScript Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bertviz/head_view.js](bertviz/head_view.js)
- [bertviz/model_view.js](bertviz/model_view.js)
- [bertviz/neuron_view.js](bertviz/neuron_view.js)
- [bertviz/neuron_view.py](bertviz/neuron_view.py)

</details>



This document details the JavaScript components of BERTViz that render interactive visualizations of transformer attention patterns. The JavaScript frontend is responsible for taking the attention data processed by the [Python Backend](#3.2) and creating dynamic, interactive visualizations in the user's browser.

## 1. Architecture Overview

The JavaScript frontend of BERTViz consists of three primary visualization components, each corresponding to a specific view type described in [Visualization Types](#2). Each visualization component is built using D3.js and jQuery, and follows a similar structure with specialized rendering logic.

### JavaScript Component Structure

```mermaid
flowchart TB
    subgraph "JavaScript Frontend"
        headView["head_view.js"]
        modelView["model_view.js"]
        neuronView["neuron_view.js"]
    end
    
    subgraph "Dependencies"
        d3["D3.js"]
        jquery["jQuery"]
    end
    
    subgraph "Visualization Features"
        tokenRendering["Token Rendering"]
        attentionVis["Attention Visualization"]
        interactivity["Interactive Elements"]
        highlighting["Selection Highlighting"]
        vectorVis["Vector Visualization"]
    end
    
    d3 --> headView & modelView & neuronView
    jquery --> headView & modelView & neuronView
    
    headView --> tokenRendering & attentionVis & interactivity & highlighting
    modelView --> tokenRendering & attentionVis & interactivity & highlighting
    neuronView --> tokenRendering & attentionVis & interactivity & highlighting & vectorVis
```

Sources: [bertviz/neuron_view.js:17-22](), [bertviz/model_view.js:16-21](), [bertviz/head_view.js:18-23]()

## 2. Common Implementation Patterns

All three visualization components share common implementation patterns:

1. **RequireJS Configuration**: Each file begins with a RequireJS configuration to load D3.js and jQuery dependencies
2. **Parameter Initialization**: Configuration parameters are received from the Python backend
3. **Render Pipeline**: Functions for rendering various aspects of the visualization (tokens, attention weights, etc.)
4. **Interactivity Handlers**: Event handlers for user interactions like mouseover, click events
5. **Dynamic State Updates**: Functions to update the visualization based on user interaction

### Data Flow

```mermaid
sequenceDiagram
    participant PB as "Python Backend"
    participant JS as "JavaScript Frontend"
    participant DOM as "Browser DOM"
    participant User
    
    PB->>JS: "Preprocessed Attention Data"
    JS->>JS: "Initialize Configuration"
    JS->>DOM: "Render Base Visualization"
    User->>DOM: "Interaction (click/hover)"
    DOM->>JS: "Trigger Event Handler"
    JS->>JS: "Update Internal State"
    JS->>DOM: "Update Visualization"
```

Sources: [bertviz/neuron_view.js:27-29](), [bertviz/model_view.js:25-26](), [bertviz/head_view.js:27-44]()

## 3. Visualization Components

### 3.1 Head View (head_view.js)

The Head View visualization focuses on individual attention heads in a specific layer. It renders tokens on both sides and connects them with lines representing attention weights.

Key features:
- Displays tokens from source and target sequences
- Draws attention arcs between tokens with thickness/opacity based on attention weights
- Includes interactive checkboxes to toggle visibility of specific heads
- Highlights relevant attention patterns when hovering over tokens

#### Implementation Details

- Token rendering: [bertviz/head_view.js:113-243]()
- Attention rendering: [bertviz/head_view.js:245-302]()
- Checkbox controls: [bertviz/head_view.js:318-356]()

Sources: [bertviz/head_view.js]()

### 3.2 Model View (model_view.js)

The Model View provides a bird's-eye view of attention across all layers and heads, allowing users to explore patterns across the entire model.

Key features:
- Matrix of thumbnails showing attention patterns for each layer-head combination
- Detailed view of selected layer-head combinations
- Interactive selection of specific attention patterns
- Layer-based color coding

#### Implementation Details

- Thumbnail rendering: [bertviz/model_view.js:144-149]()
- Detailed view rendering: [bertviz/model_view.js:151-181]()
- Axis label rendering: [bertviz/model_view.js:94-141]()

Sources: [bertviz/model_view.js]()

### 3.3 Neuron View (neuron_view.js)

The Neuron View visualization shows detailed neuron-level information, including query and key vectors for each token and their interactions.

Key features:
- Two modes: collapsed (simplified) and expanded (detailed)
- In expanded mode, displays query vectors, key vectors, element-wise products, and dot products
- Visualization of the attention calculation process step by step
- Interactive selection to explore specific token relationships

#### Implementation Details

```mermaid
flowchart TB
    initialize["initialize()"] --> render["render()"]
    render --> renderVisExpanded["renderVisExpanded()"]
    render --> renderVisCollapsed["renderVisCollapsed()"]
    
    renderVisExpanded --> renderText["renderText()"]
    renderVisExpanded --> renderVectors["renderVectors()"]
    renderVisExpanded --> renderDotProducts["renderDotProducts()"]
    renderVisExpanded --> renderHeadingsExpanded["renderHeadingsExpanded()"]
    
    renderVisCollapsed --> renderText
    renderVisCollapsed --> renderAttn["renderAttn()"]
    
    subgraph "User Interaction"
        showExpanded["showExpanded()"]
        showCollapsed["showCollapsed()"]
        highlightSelection["highlightSelection()"]
        unhighlightSelection["unhighlightSelection()"]
        showComputation["showComputation()"]
        hideComputation["hideComputation()"]
    end
    
    renderText -.-> highlightSelection & unhighlightSelection
    renderText -.-> showExpanded & showCollapsed
```

- Initialization: [bertviz/neuron_view.js:967-1008]()
- Main render function: [bertviz/neuron_view.js:78-106]()
- Expanded view rendering: [bertviz/neuron_view.js:123-151]()
- Collapsed view rendering: [bertviz/neuron_view.js:108-120]()
- Vector rendering: [bertviz/neuron_view.js:424-520]()

Sources: [bertviz/neuron_view.js]()

## 4. Rendering Process

All three visualization components share a similar rendering process:

1. **Initialization**: Parse parameters from Python backend and set up configuration
2. **Base DOM Construction**: Create SVG container and base elements
3. **Token Rendering**: Display source and target tokens
4. **Attention Visualization**: Render attention weights as lines, matrices, or other visual elements
5. **Interactive Element Setup**: Add event handlers for user interactions

### SVG-Based Visualization

The visualizations use SVG (Scalable Vector Graphics) through D3.js for rendering. This approach offers several advantages:
- Precise control over visual elements
- Smooth scaling across different screen sizes
- Support for complex animations and transitions
- Efficient updates in response to user interaction

Sources: [bertviz/neuron_view.js:89-92](), [bertviz/model_view.js:77-81](), [bertviz/head_view.js:97-100]()

## 5. Interactivity Features

All visualization components include rich interactivity features to help users explore attention patterns:

### 5.1 User Interface Controls

```mermaid
flowchart LR
    subgraph "User Controls"
        layerSelect["Layer Selector"]
        headSelect["Head Selector"]
        filterSelect["Filter Selector"]
        headCheckboxes["Head Checkboxes"]
    end
    
    subgraph "Visualization State"
        config["Configuration Object"]
    end
    
    layerSelect --> config
    headSelect --> config
    filterSelect --> config
    headCheckboxes --> config
    
    config --> renderFunction["re-render()"]
```

Each visualization includes dropdown menus and other UI controls:
- Layer selection: Choose which layer to visualize
- Head selection: Select specific attention heads
- Filter selection: Filter attention by source/target token types (for models with multiple inputs)

Sources: [bertviz/neuron_view.js:983-1008](), [bertviz/model_view.js:421-425](), [bertviz/head_view.js:65-79]()

### 5.2 Interactive Elements

The visualizations include several types of interactive elements:
- **Mouseover highlighting**: Highlight relevant attention patterns when hovering over tokens
- **Click-to-select**: Select specific elements for detailed examination
- **Toggle visibility**: Turn specific heads or layers on/off
- **Expand/collapse**: Toggle between simplified and detailed views (Neuron View)

Sources: [bertviz/neuron_view.js:578-588](), [bertviz/model_view.js:325-343](), [bertviz/head_view.js:176-242]()

## 6. Integration with Python Backend

The JavaScript frontend integrates with the Python backend through a parameter passing mechanism:

1. Python code processes model outputs to extract attention weights
2. This data is formatted as JSON and passed to the JavaScript code
3. The JavaScript visualization renders the data using D3.js

### Data Format

The attention data is structured as a nested JSON object with the following schema:

```
{
  "attention": {
    "filter1": {
      "left_text": ["token1", "token2", ...],
      "right_text": ["token1", "token2", ...],
      "attn": [layer][head][source_token][target_token],
      "queries": [layer][head][token][vector_dim] (Neuron View only),
      "keys": [layer][head][token][vector_dim] (Neuron View only)
    },
    "filter2": { ... }
  }
}
```

Sources: [bertviz/neuron_view.js:968-974](), [bertviz/model_view.js:414-420](), [bertviz/head_view.js:48-61]()

## 7. Styling and Appearance

The visualization components include configuration for styling and appearance:

### 7.1 Light/Dark Mode Support

Neuron View and Model View support both light and dark display modes through color palettes:

```
PALETTE = {
  'dark': { colors for dark mode },
  'light': { colors for light mode }
}
```

Sources: [bertviz/neuron_view.js:42-73](), [bertviz/model_view.js:44-55]()

### 7.2 Layout Configuration

Each visualization defines constants for sizing and layout:
- Box dimensions for tokens
- Line widths for attention connections
- Spacing and padding between elements
- Font sizes and text positioning

Sources: [bertviz/neuron_view.js:31-41](), [bertviz/model_view.js:28-40](), [bertviz/head_view.js:28-33]()

## 8. Performance Considerations

The JavaScript frontend includes several optimizations for performance:
- DOM elements are created/removed efficiently to minimize reflow
- Rendering is broken down into smaller functions to manage complexity
- Event handlers are attached at container level where possible
- Visual elements are updated in-place rather than recreated when state changes

Sources: [bertviz/neuron_view.js:919-941](), [bertviz/model_view.js:290-316](), [bertviz/head_view.js:289-302]()

---

# Page: Example Usage

# Example Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/model_view_bart.ipynb](notebooks/model_view_bart.ipynb)
- [notebooks/model_view_encoder_decoder.ipynb](notebooks/model_view_encoder_decoder.ipynb)
- [setup.py](setup.py)

</details>



This page provides a comprehensive guide on how to use BERTViz to visualize attention patterns in transformer models. BERTViz offers three visualization types: Head View, Model View, and Neuron View, each providing different perspectives on the attention mechanism. This page focuses on practical examples of using BERTViz with different types of models and customization options.

For an overview of BERTViz, see [Overview](#1). For details on the specific visualization types, see [Visualization Types](#2).

## Basic Usage Workflow

The general workflow for using BERTViz follows these steps:

```mermaid
flowchart TD
    A["1. Install BERTViz"] --> B["2. Import Libraries"]
    B --> C["3. Load Model"]
    C --> D["4. Prepare Input Text"]
    D --> E["5. Run Model"]
    E --> F["6. Extract Attention"]
    F --> G["7. Visualize"]
    
    subgraph "Visualization Options"
        H1["head_view()"]
        H2["model_view()"] 
        H3["neuron_view.show()"]
    end
    
    G --> H1
    G --> H2
    G --> H3
```

Sources: [README.md:86-101]()

## Self-Attention Models Example

Here's how to visualize attention in a self-attention model like BERT:

```mermaid
sequenceDiagram
    participant User
    participant AutoTokenizer
    participant AutoModel
    participant BERTViz
    
    User->>AutoTokenizer: tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")
    User->>AutoModel: model = AutoModel.from_pretrained("bert-base-uncased", output_attentions=True)
    User->>AutoTokenizer: inputs = tokenizer.encode("The cat sat on the mat", return_tensors='pt')
    User->>AutoModel: outputs = model(inputs)
    User->>User: attention = outputs[-1]
    User->>AutoTokenizer: tokens = tokenizer.convert_ids_to_tokens(inputs[0])
    User->>BERTViz: model_view(attention, tokens)
```

A complete example for using the model view with BERT:

1. Install BERTViz:
```
pip install bertviz
```

2. Import the required libraries:
```python
from transformers import AutoTokenizer, AutoModel, utils
from bertviz import model_view
utils.logging.set_verbosity_error()  # Suppress standard warnings
```

3. Load the model and tokenizer:
```python
model_name = "microsoft/xtremedistil-l12-h384-uncased"
model = AutoModel.from_pretrained(model_name, output_attentions=True)
tokenizer = AutoTokenizer.from_pretrained(model_name)
```

4. Prepare input and run the model:
```python
input_text = "The cat sat on the mat"
inputs = tokenizer.encode(input_text, return_tensors='pt')
outputs = model(inputs)
```

5. Extract attention and tokens:
```python
attention = outputs[-1]  # Retrieve attention from model outputs
tokens = tokenizer.convert_ids_to_tokens(inputs[0])
```

6. Visualize the attention patterns:
```python
model_view(attention, tokens)
```

Sources: [README.md:86-101](), [README.md:146-169]()

## Encoder-Decoder Models Example

BERTViz also supports encoder-decoder models like BART, T5, or MarianMT:

```mermaid
flowchart TD
    subgraph "BERTViz Visualization Flow for Encoder-Decoder Models"
        A1["AutoTokenizer"] --> B1["tokenize encoder text"]
        A1 --> B2["tokenize decoder text"]
        B1 --> C1["encoder_input_ids"]
        B2 --> C2["decoder_input_ids"]
        C1 --> D["AutoModel"]
        C2 --> D
        D --> E1["encoder_attentions"]
        D --> E2["decoder_attentions"]
        D --> E3["cross_attentions"]
        E1 --> F["model_view()"]
        E2 --> F
        E3 --> F
        B1 --> G1["encoder_tokens"]
        B2 --> G2["decoder_tokens"]
        G1 --> F
        G2 --> F
        F --> H["Interactive Visualization"]
    end
```

Example with a translation model (Helsinki-NLP/opus-mt-en-de):

```python
from transformers import AutoTokenizer, AutoModel, utils
from bertviz import model_view

# Initialize tokenizer and model
tokenizer = AutoTokenizer.from_pretrained("Helsinki-NLP/opus-mt-en-de")
model = AutoModel.from_pretrained("Helsinki-NLP/opus-mt-en-de", output_attentions=True)

# Prepare inputs
encoder_input_ids = tokenizer("She sees the small elephant.", return_tensors="pt", add_special_tokens=True).input_ids
with tokenizer.as_target_tokenizer():
    decoder_input_ids = tokenizer("Sie sieht den kleinen Elefanten.", return_tensors="pt", add_special_tokens=True).input_ids

# Run model
outputs = model(input_ids=encoder_input_ids, decoder_input_ids=decoder_input_ids)

# Extract tokens
encoder_text = tokenizer.convert_ids_to_tokens(encoder_input_ids[0])
decoder_text = tokenizer.convert_ids_to_tokens(decoder_input_ids[0])

# Visualize attention
model_view(
    encoder_attention=outputs.encoder_attentions,
    decoder_attention=outputs.decoder_attentions,
    cross_attention=outputs.cross_attentions,
    encoder_tokens=encoder_text,
    decoder_tokens=decoder_text
)
```

Sources: [notebooks/model_view_encoder_decoder.ipynb:11-38]()

## Visualizing BART Models

BART models, which are particularly effective for summarization tasks, can be visualized in a similar way:

```python
from transformers import AutoTokenizer, AutoModel, utils
from bertviz import model_view

# Load BART fine-tuned for summarization
model_name = "facebook/bart-large-cnn"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModel.from_pretrained(model_name, output_attentions=True)

# Prepare inputs
encoder_input_ids = tokenizer("The House Budget Committee voted Saturday to pass a $3.5 trillion spending bill", 
                             return_tensors="pt", add_special_tokens=True).input_ids
decoder_input_ids = tokenizer("The House Budget Committee passed a spending bill.", 
                             return_tensors="pt", add_special_tokens=True).input_ids

# Run model
outputs = model(input_ids=encoder_input_ids, decoder_input_ids=decoder_input_ids)

# Extract tokens
encoder_text = tokenizer.convert_ids_to_tokens(encoder_input_ids[0])
decoder_text = tokenizer.convert_ids_to_tokens(decoder_input_ids[0])

# Visualize attention
model_view(
    encoder_attention=outputs.encoder_attentions,
    decoder_attention=outputs.decoder_attentions,
    cross_attention=outputs.cross_attentions,
    encoder_tokens=encoder_text,
    decoder_tokens=decoder_text
)
```

Sources: [notebooks/model_view_bart.ipynb:11-39]()

## Neuron View Example

The Neuron View provides a deeper look at the attention mechanism, showing individual neurons in query and key vectors:

```mermaid
flowchart TD
    subgraph "BERTViz Neuron View Workflow"
        A["Import specialized model versions"] --> B["Load model and tokenizer"]
        B --> C["Prepare input sentences"]
        C --> D["neuron_view.show()"]
        D --> E["Interactive Visualization"]
    end
    
    subgraph "Specialized Model Imports"
        F1["bertviz.transformers_neuron_view.BertModel"]
        F2["bertviz.transformers_neuron_view.BertTokenizer"]
        F3["bertviz.neuron_view"]
    end
```

```python
# Import specialized versions of models (that return query/key vectors)
from bertviz.transformers_neuron_view import BertModel, BertTokenizer
from bertviz.neuron_view import show

model_type = 'bert'
model_version = 'bert-base-uncased'
do_lower_case = True
sentence_a = "The cat sat on the mat"
sentence_b = "The cat lay on the rug"
model = BertModel.from_pretrained(model_version, output_attentions=True)
tokenizer = BertTokenizer.from_pretrained(model_version, do_lower_case=do_lower_case)
show(model, model_type, tokenizer, sentence_a, sentence_b, layer=2, head=0)
```

Sources: [README.md:183-195]()

## Customization Options

BERTViz provides several options to customize the visualizations:

| Feature | Function | Parameters | Description |
|---------|----------|------------|-------------|
| Display Mode | `model_view()`, `head_view()` | `display_mode="light"` or `"dark"` | Sets light or dark mode (dark is default) |
| Filter Layers | `model_view()`, `head_view()` | `include_layers=[layer_indices]` | Restricts visualization to specific layers |
| Filter Heads | `model_view()` | `include_heads=[head_indices]` | Restricts visualization to specific attention heads |
| Default Selection | `head_view()` | `layer=index, heads=[indices]` | Pre-selects specific layer and heads |
| Sentence Pairs | `head_view()`, `model_view()` | `sentence_b_start=index` | Enables filtering attention between sentences |
| HTML Output | `head_view()`, `model_view()`, `neuron_view.show()` | `html_action='return'` | Returns HTML instead of displaying visualization |

Sources: [README.md:258-388]()

### Display Mode Example

```python
model_view(attention, tokens, display_mode="light")
```

### Filtering Layers Example

```python
model_view(attention, tokens, include_layers=[5, 6])
```

### Setting Default Selection Example

```python
head_view(attention, tokens, layer=2, heads=[3,5])
```

### Sentence Pairs Example

```python
# For BERT sentence pairs
sentence_a = "the rabbit quickly hopped"
sentence_b = "The turtle slowly crawled"
inputs = tokenizer.encode_plus(sentence_a, sentence_b, return_tensors='pt')
input_ids = inputs['input_ids']
token_type_ids = inputs['token_type_ids']
attention = model(input_ids, token_type_ids=token_type_ids)[-1]
sentence_b_start = token_type_ids[0].tolist().index(1)
token_ids = input_ids[0].tolist()
tokens = tokenizer.convert_ids_to_tokens(token_ids)    
head_view(attention, tokens, sentence_b_start)
```

### Obtaining HTML Representations

```python
html_head_view = head_view(attention, tokens, html_action='return')

with open("head_view.html", 'w') as file:
    file.write(html_head_view.data)
```

Sources: [README.md:258-388]()

## Performance Considerations

When working with large models or long input texts, BERTViz may run slowly. To improve performance:

1. Filter layers to display only a subset:
   ```python
   model_view(attention, tokens, include_layers=[0, 5, 11])
   ```

2. For encoder-decoder models, consider visualizing only specific attention types:
   ```python
   model_view(
       encoder_attention=outputs.encoder_attentions,
       decoder_attention=None,  # Skip decoder attention
       cross_attention=outputs.cross_attentions,
       encoder_tokens=encoder_text,
       decoder_tokens=decoder_text
   )
   ```

3. For long inputs, consider truncating the text or analyzing segments separately.

Sources: [README.md:401-406]()

---

# Page: Visualizing Encoder-Decoder Models

# Visualizing Encoder-Decoder Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/model_view_encoder_decoder.ipynb](notebooks/model_view_encoder_decoder.ipynb)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains how to use BERTViz to visualize attention patterns in encoder-decoder transformer models such as T5, BART, and MarianMT. It covers the specialized functionality for visualizing the three distinct attention mechanisms in these models: encoder self-attention, decoder self-attention, and cross-attention. For information about visualizing traditional self-attention models like BERT or GPT-2, see [Visualization Types](#2).

## Encoder-Decoder Model Architecture

Encoder-decoder models differ from encoder-only (like BERT) or decoder-only (like GPT-2) models in their architecture and attention mechanisms. Understanding these differences is essential for proper visualization.

### Architecture of Encoder-Decoder Attention

```mermaid
flowchart LR
    subgraph "Encoder"
        EncoderInput["Input Tokens"]
        EncoderLayers["Encoder Layers"]
        EncoderOutput["Encoder Output"]
        
        EncoderInput --> EncoderLayers
        EncoderLayers --> EncoderOutput
    end
    
    subgraph "Decoder"
        DecoderInput["Decoder Input Tokens"]
        DecoderLayers["Decoder Layers"]
        DecoderOutput["Output Tokens"]
        
        DecoderInput --> DecoderLayers
        DecoderLayers --> DecoderOutput
    end
    
    EncoderSelfAttention["Encoder Self-Attention"]
    DecoderSelfAttention["Decoder Self-Attention"]
    CrossAttention["Cross-Attention"]
    
    EncoderLayers --- EncoderSelfAttention
    EncoderSelfAttention --> EncoderLayers
    
    DecoderLayers --- DecoderSelfAttention
    DecoderSelfAttention --> DecoderLayers
    
    EncoderOutput --> CrossAttention
    DecoderLayers --- CrossAttention
    CrossAttention --> DecoderLayers
```

Sources: [README.md:207-246]()

## Visualizing Encoder-Decoder Models with BERTViz

BERTViz supports visualization of all three attention types in encoder-decoder models through both the Head View and Model View visualizations. This allows users to gain insights into how these models process and generate text.

### Data Flow for Encoder-Decoder Visualization

```mermaid
flowchart TD
    subgraph "User Input"
        SourceText["Source Text"]
        TargetText["Target Text"]
    end
    
    subgraph "HuggingFace API"
        Tokenizer["AutoTokenizer"]
        Model["AutoModel with output_attentions=True"]
        
        SourceText --> Tokenizer
        TargetText --> Tokenizer
        
        EncoderInputIds["encoder_input_ids"]
        DecoderInputIds["decoder_input_ids"]
        
        Tokenizer --> EncoderInputIds
        Tokenizer --> DecoderInputIds
        
        EncoderInputIds --> Model
        DecoderInputIds --> Model
        
        ModelOutputs["model outputs"]
        Model --> ModelOutputs
    end
    
    subgraph "Attention Data"
        EncoderAttentions["encoder_attentions"]
        DecoderAttentions["decoder_attentions"]
        CrossAttentions["cross_attentions"]
        
        ModelOutputs --> EncoderAttentions
        ModelOutputs --> DecoderAttentions
        ModelOutputs --> CrossAttentions
    end
    
    subgraph "Token Data"
        EncoderTokens["encoder_tokens"]
        DecoderTokens["decoder_tokens"]
        
        EncoderInputIds --> EncoderTokens
        DecoderInputIds --> DecoderTokens
    end
    
    subgraph "BERTViz Visualization"
        ModelView["model_view()"]
        HeadView["head_view()"]
        
        EncoderAttentions --> ModelView & HeadView
        DecoderAttentions --> ModelView & HeadView
        CrossAttentions --> ModelView & HeadView
        EncoderTokens --> ModelView & HeadView
        DecoderTokens --> ModelView & HeadView
        
        VisualizationHTML["Interactive HTML Visualization"]
        
        ModelView --> VisualizationHTML
        HeadView --> VisualizationHTML
    end
```

Sources: [notebooks/model_view_encoder_decoder.ipynb:10-38](), [README.md:211-245]()

## Basic Usage

To visualize attention in an encoder-decoder model, follow these steps:

1. Import the necessary libraries
2. Load a pre-trained encoder-decoder model with `output_attentions=True`
3. Prepare source and target texts
4. Get attention values and tokens
5. Call `model_view()` or `head_view()` with the appropriate parameters

### Code Example

```python
from transformers import AutoTokenizer, AutoModel
from bertviz import model_view

# Initialize model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("Helsinki-NLP/opus-mt-en-de")
model = AutoModel.from_pretrained("Helsinki-NLP/opus-mt-en-de", output_attentions=True)

# Prepare inputs
encoder_input_ids = tokenizer("She sees the small elephant.", return_tensors="pt").input_ids
with tokenizer.as_target_tokenizer():
    decoder_input_ids = tokenizer("Sie sieht den kleinen Elefanten.", return_tensors="pt").input_ids

# Get model outputs
outputs = model(input_ids=encoder_input_ids, decoder_input_ids=decoder_input_ids)

# Convert token IDs to readable tokens
encoder_text = tokenizer.convert_ids_to_tokens(encoder_input_ids[0])
decoder_text = tokenizer.convert_ids_to_tokens(decoder_input_ids[0])

# Display visualization
model_view(
    encoder_attention=outputs.encoder_attentions,
    decoder_attention=outputs.decoder_attentions,
    cross_attention=outputs.cross_attentions,
    encoder_tokens=encoder_text,
    decoder_tokens=decoder_text
)
```

Sources: [notebooks/model_view_encoder_decoder.ipynb:10-38](), [README.md:211-245]()

## Interface Features

When visualizing encoder-decoder models, BERTViz provides a dropdown selector in the upper left corner of the visualization to switch between different attention types:

1. **Encoder**: Shows self-attention within the encoder
2. **Decoder**: Shows self-attention within the decoder
3. **Cross**: Shows cross-attention from decoder to encoder

### Visualization Interface Components

```mermaid
flowchart TD
    subgraph "BERTViz Encoder-Decoder Interface"
        AttentionSelector["Attention Type Selector\n(Encoder/Decoder/Cross)"]
        AttentionDisplay["Attention Visualization Area"]
        
        EncoderTokensDisplay["Encoder Tokens"]
        DecoderTokensDisplay["Decoder Tokens"]
        
        LayerSelector["Layer Selector"]
        HeadSelector["Head(s) Selector"]
        DisplayModeToggle["Dark/Light Mode Toggle"]
        
        AttentionSelector --> AttentionDisplay
        LayerSelector --> AttentionDisplay
        HeadSelector --> AttentionDisplay
        
        EncoderTokensDisplay --- AttentionDisplay
        DecoderTokensDisplay --- AttentionDisplay
    end
```

Sources: [README.md:244-246]()

## Parameter Reference Table

When calling `model_view()` or `head_view()` for encoder-decoder models, you need to provide different parameters than for self-attention models:

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `encoder_attention` | List | Attention tensors from encoder layers | Yes |
| `decoder_attention` | List | Attention tensors from decoder layers | Yes |
| `cross_attention` | List | Cross-attention tensors from decoder to encoder | Yes |
| `encoder_tokens` | List | Tokenized input text for the encoder | Yes |
| `decoder_tokens` | List | Tokenized input text for the decoder | Yes |
| `include_layers` | List | Subset of layers to include in visualization | No |
| `display_mode` | String | "dark" or "light" theme | No |
| `html_action` | String | "view" (default) or "return" to get HTML | No |

Sources: [README.md:211-246]()

## Supported Models

BERTViz supports various encoder-decoder models from the Hugging Face Transformers library, including:

1. MarianMT (`Helsinki-NLP/opus-mt-*` models)
2. BART
3. T5
4. Other encoder-decoder models that follow the standard Hugging Face API

Sources: [README.md:211-246](), [notebooks/model_view_encoder_decoder.ipynb:17-18]()

## Advanced Options

### Filtering Layers

To improve performance, you can restrict the visualization to specific layers using the `include_layers` parameter:

```python
model_view(
    encoder_attention=outputs.encoder_attentions,
    decoder_attention=outputs.decoder_attentions,
    cross_attention=outputs.cross_attentions,
    encoder_tokens=encoder_text,
    decoder_tokens=decoder_text,
    include_layers=[0, 1, 2]  # Only show first three layers
)
```

Sources: [README.md:268-286]()

### Obtaining HTML Representation

You can obtain the HTML representation of the visualization by setting `html_action='return'`:

```python
html_viz = model_view(
    encoder_attention=outputs.encoder_attentions,
    decoder_attention=outputs.decoder_attentions,
    cross_attention=outputs.cross_attentions,
    encoder_tokens=encoder_text,
    decoder_tokens=decoder_text,
    html_action='return'
)

# Save to file
with open("encoder_decoder_viz.html", 'w') as file:
    file.write(html_viz.data)
```

Sources: [README.md:336-388]()

## Limitations

- Visualizations may become slow with very long input texts or very large models
- When running in Colab, the visualization may fail with long inputs
- To mitigate performance issues, consider filtering layers with the `include_layers` parameter

Sources: [README.md:401-407]()

---

# Page: Visualizing BART Models

# Visualizing BART Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/model_view_bart.ipynb](notebooks/model_view_bart.ipynb)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains how to use BERTViz to visualize attention patterns in BART (Bidirectional and Auto-Regressive Transformers) models. BART is an encoder-decoder transformer model commonly used for tasks like summarization, translation, and text generation. For information about visualizing other encoder-decoder models such as T5, see [Visualizing Encoder-Decoder Models](#4.1).

## BART Architecture Overview

BART combines a bidirectional encoder (like BERT) with an autoregressive decoder (like GPT). This architecture enables three distinct types of attention mechanisms that can be visualized using BERTViz.

```mermaid
flowchart LR
    subgraph "BART_Model"
        direction TB
        subgraph "Encoder"
            E1["Encoder Layer 1"]
            E2["Encoder Layer 2"]
            E_dots["..."]
            E_n["Encoder Layer n"]
            
            E1 --> E2 --> E_dots --> E_n
        end
        
        subgraph "Decoder"
            D1["Decoder Layer 1"]
            D2["Decoder Layer 2"]
            D_dots["..."]
            D_n["Decoder Layer n"]
            
            D1 --> D2 --> D_dots --> D_n
        end
        
        E_n -.-> D1
        E_n -.-> D2
        E_n -.-> D_n
    end
    
    InputText["Input Text"] --> Encoder
    Decoder --> OutputText["Output Text"]
    
    classDef default fill:none,stroke:#333,stroke-width:1px;
```

Sources: [README.md:127-246]()

The diagram illustrates the three types of attention in BART:
1. **Encoder Self-Attention**: Within the encoder layers (tokens attending to other tokens in the input)
2. **Decoder Self-Attention**: Within the decoder layers (tokens attending to previous tokens in the output)
3. **Cross-Attention**: Between encoder and decoder (output tokens attending to input tokens)

## Visualizing BART with BERTViz

The following diagram illustrates the workflow for visualizing BART models with BERTViz:

```mermaid
flowchart TD
    Start["Start"] --> LoadModel["Load BART Model"]
    LoadModel --> PrepareInput["Prepare Input Text"]
    PrepareInput --> EncodeInputs["Encode Input & Output Texts"]
    EncodeInputs --> RunModel["Run Model with output_attentions=True"]
    RunModel --> ExtractAttention["Extract Attention Weights"]
    ExtractAttention --> ConvertTokens["Convert Token IDs to Strings"]
    ConvertTokens --> Visualize["Visualize with model_view()"]
    
    Visualize --> ViewEncoder["View Encoder Attention"]
    Visualize --> ViewDecoder["View Decoder Attention"]
    Visualize --> ViewCross["View Cross Attention"]
    
    classDef default fill:none,stroke:#333,stroke-width:1px;
```

Sources: [notebooks/model_view_bart.ipynb:11-39]()

## Step-by-Step Implementation

### 1. Install BERTViz

Make sure you have the BERTViz package installed. You can install it using pip:

```
pip install bertviz
```

Sources: [README.md:56-58]()

### 2. Import Required Libraries

```python
from transformers import AutoTokenizer, AutoModel, utils
from bertviz import model_view

utils.logging.set_verbosity_error()  # Suppress standard warnings
```

Sources: [notebooks/model_view_bart.ipynb:11-14]()

### 3. Initialize BART Model and Tokenizer

Load a pre-trained BART model and tokenizer. For example, you can use BART fine-tuned for summarization:

```python
model_name = "facebook/bart-large-cnn"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModel.from_pretrained(model_name, output_attentions=True)
```

Note that `output_attentions=True` is required to get attention weights from the model.

Sources: [notebooks/model_view_bart.ipynb:17-20]()

### 4. Prepare Input and Output Text

For BART, you need both encoder input (source text) and decoder input (target/output text):

```python
# Encoder input (source text)
encoder_input_ids = tokenizer("The House Budget Committee voted Saturday to pass a $3.5 trillion spending bill", 
                              return_tensors="pt", add_special_tokens=True).input_ids

# Decoder input (target text)
decoder_input_ids = tokenizer("The House Budget Committee passed a spending bill.", 
                              return_tensors="pt", add_special_tokens=True).input_ids
```

Sources: [notebooks/model_view_bart.ipynb:22-26]()

### 5. Run the Model and Extract Attention Weights

```python
outputs = model(input_ids=encoder_input_ids, decoder_input_ids=decoder_input_ids)

encoder_text = tokenizer.convert_ids_to_tokens(encoder_input_ids[0])
decoder_text = tokenizer.convert_ids_to_tokens(decoder_input_ids[0])
```

Sources: [notebooks/model_view_bart.ipynb:28-31]()

### 6. Visualize Attention Patterns

Use the `model_view` function to create the visualization:

```python
model_view(
    encoder_attention=outputs.encoder_attentions,
    decoder_attention=outputs.decoder_attentions,
    cross_attention=outputs.cross_attentions,
    encoder_tokens=encoder_text,
    decoder_tokens=decoder_text
)
```

Sources: [notebooks/model_view_bart.ipynb:33-39]()

## Attention Types in BART Visualization

When using the model_view visualization with BART, you can toggle between three types of attention using the dropdown menu in the upper left corner:

```mermaid
flowchart LR
    subgraph "model_view_visualization"
        direction TB
        AttentionSelector["Attention Type Selector"]
        
        subgraph "Visualization_Area"
            EA["Encoder Attention"]
            DA["Decoder Attention"]
            CA["Cross Attention"]
        end
        
        AttentionSelector -->|"Selection: Encoder"| EA
        AttentionSelector -->|"Selection: Decoder"| DA
        AttentionSelector -->|"Selection: Cross"| CA
    end
    
    classDef default fill:none,stroke:#333,stroke-width:1px;
```

Sources: [README.md:244-246]()

### Encoder Attention
Visualizes how tokens in the input text attend to other tokens in the same input text. This helps identify which parts of the input are most influential for encoding each token.

### Decoder Attention
Shows how tokens in the output text attend to previously generated tokens in the output. This highlights the autoregressive nature of the decoder.

### Cross Attention
Displays how tokens in the output text attend to tokens in the input text. This is particularly useful for understanding which parts of the input contribute most to each generated token in the output.

## Best Practices for BART Visualization

### Performance Considerations

For improved performance when visualizing large models or long inputs, you can filter the visualization to specific layers:

```python
model_view(
    encoder_attention=outputs.encoder_attentions,
    decoder_attention=outputs.decoder_attentions,
    cross_attention=outputs.cross_attentions,
    encoder_tokens=encoder_text,
    decoder_tokens=decoder_text,
    include_layers=[0, 1, 2]  # Only visualize the first three layers
)
```

Sources: [README.md:270-277]()

### Visualization Modes

BERTViz supports both dark (default) and light modes:

```python
model_view(
    encoder_attention=outputs.encoder_attentions,
    decoder_attention=outputs.decoder_attentions,
    cross_attention=outputs.cross_attentions,
    encoder_tokens=encoder_text,
    decoder_tokens=decoder_text,
    display_mode="light"
)
```

Sources: [README.md:261-265]()

### Exporting Visualizations

You can export the HTML representation of the visualization for sharing or embedding:

```python
html_visualization = model_view(
    encoder_attention=outputs.encoder_attentions,
    decoder_attention=outputs.decoder_attentions,
    cross_attention=outputs.cross_attentions,
    encoder_tokens=encoder_text,
    decoder_tokens=decoder_text,
    html_action='return'
)

with open("bart_visualization.html", 'w') as file:
    file.write(html_visualization.data)
```

Sources: [README.md:337-367]()

## Example Use Cases for BART Visualization

### Summarization Analysis
Visualize attention patterns in BART models fine-tuned for summarization (like bart-large-cnn) to understand which parts of the source text the model focuses on when generating summaries.

### Translation Inspection
For BART models used in translation, examine cross-attention to see how the model aligns words between source and target languages.

### Error Analysis
When a BART model produces unexpected outputs, use attention visualization to diagnose potential issues, such as the model focusing on irrelevant parts of the input.

Sources: [README.md:246-247](), [notebooks/model_view_bart.ipynb:1-64]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bertviz/tests/test_attention.py](bertviz/tests/test_attention.py)

</details>



This document provides technical guidance for developers who want to contribute to or extend the BERTViz library. It covers the development environment setup, testing framework, and extension patterns. For information about using BERTViz as an end-user, please refer to [Overview](#1) and [Example Usage](#4).

## Development Environment Setup

Setting up a development environment for BERTViz requires the following steps:

1. Clone the repository from GitHub:
   ```bash
   git clone https://github.com/jessevig/bertviz.git
   cd bertviz
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install the package in development mode:
   ```bash
   pip install -e .
   ```

4. Install development dependencies:
   ```bash
   pip install torch jupyter pytest
   ```

Sources: [.gitignore:1-2]()

## Project Structure

The following diagram illustrates the development-focused view of BERTViz's architecture:

```mermaid
graph TD
    subgraph "Core Visualization Modules"
        HeadView["head_view.py"]
        ModelView["model_view.py"]
        NeuronView["neuron_view.py"]
    end
    
    subgraph "Support Modules"
        Attention["attention.py"]
        Util["util.py"]
    end
    
    subgraph "Testing"
        TestAttention["test_attention.py"]
    end
    
    subgraph "Frontend Assets"
        HeadViewJS["head_view.js"]
        ModelViewJS["model_view.js"]
        NeuronViewJS["neuron_view.js"]
    end
    
    HeadView --> HeadViewJS
    ModelView --> ModelViewJS
    NeuronView --> NeuronViewJS
    
    Attention --> HeadView
    Attention --> ModelView
    Attention --> NeuronView
    
    Util --> HeadView
    Util --> ModelView
    
    TestAttention --> Attention
    TestAttention --> NeuronView
```

## Testing Framework

BERTViz uses the standard Python `unittest` framework for testing. The primary test file is `test_attention.py`, which validates the attention extraction functionality across different transformer models.

```mermaid
flowchart LR
    subgraph "test_attention.py"
        direction TB
        setUp["setUp()"]
        testBERT["test_bert_attn()"]
        testRoBERTa["test_roberta_attn()"]
        testGPT2["test_gpt2_attn()"]
        testXLNet["test_xlnet_attn()"]
    end
    
    setUp -->|"Environment check"| testBERT
    setUp -->|"Environment check"| testRoBERTa
    setUp -->|"Environment check"| testGPT2
    setUp -->|"Environment check"| testXLNet
    
    testBERT -->|"Validates"| BERTAttention["BERT attention extraction"]
    testRoBERTa -->|"Validates"| RoBERTaAttention["RoBERTa attention extraction"]
    testGPT2 -->|"Validates"| GPT2Attention["GPT-2 attention extraction"]
    testXLNet -->|"Validates"| XLNetAttention["XLNet attention extraction"]
    
    BERTAttention & RoBERTaAttention & GPT2Attention & XLNetAttention -->|"Use"| get_attention["get_attention()"]
```

Sources: [bertviz/tests/test_attention.py:5-193]()

### Running Tests

To run the tests, you must first set an environmental variable to enable testing:

```bash
export BERTVIZ_DO_TESTS=true  # On Windows: set BERTVIZ_DO_TESTS=true
python -m unittest bertviz.tests.test_attention
```

This requirement exists because the tests download model weights, which consume significant disk space.

Sources: [bertviz/tests/test_attention.py:11-15]()

### Test Structure

The test suite validates several aspects of the attention extraction process:

1. **Token extraction**: Verifies that tokens are correctly extracted and formatted from the input text.
2. **Attention matrix structure**: Checks that attention matrices have the expected dimensions and properties.
3. **Probability integrity**: Ensures that attention probabilities sum to 1 across each token.
4. **Component reconstruction**: For models like BERT and RoBERTa, verifies that the attention matrix can be reconstructed from its component parts (for attention between different segments).

A typical test follows this pattern:

```python
# Initialize the model and tokenizer
model = ModelClass.from_pretrained('model-name')
tokenizer = TokenizerClass.from_pretrained('model-name')

# Get attention data for input text
attn_data = get_attention(model, 'model-type', tokenizer, text, include_queries_and_keys=False)

# Verify token extraction
self.assertEqual(attn_data['all']['left_text'], expected_tokens)

# Check attention structure and probabilities
attn_all = attn_data['all']['attn']
for layer in range(num_layers):
    # Verify probabilities sum to 1
    sum_probs = torch.tensor(attn_all[layer]).sum(dim=-1)
    expected = torch.ones(num_heads, seq_len, dtype=torch.float32)
    self.assertTrue(torch.allclose(sum_probs, expected))
```

Sources: [bertviz/tests/test_attention.py:17-152](), [bertviz/tests/test_attention.py:154-189]()

## Extending BERTViz

When extending BERTViz to support new models or features, consider the following components:

### Adding Support for New Models

The following table outlines the key steps to add support for a new transformer model:

| Step | Description |
|------|-------------|
| 1 | Import the model and tokenizer from Hugging Face |
| 2 | Identify how attention is extracted from the model |
| 3 | Add model-specific logic to the `get_attention` function |
| 4 | Create test cases for the new model |

The model-specific attention extraction logic should address:

- Handling of model-specific tokens (e.g., CLS, SEP, padding)
- Managing bidirectional vs. unidirectional attention patterns
- Processing model-specific attention formats

### Extending Visualization Types

To create a new visualization type beyond the existing Head View, Model View, and Neuron View:

1. Create a new Python module (e.g., `new_view.py`) that processes attention data
2. Create a corresponding JavaScript file (e.g., `new_view.js`) for rendering
3. Implement functions to transform attention data into a format suitable for visualization
4. Use D3.js to create interactive visualizations in the JavaScript component

```mermaid
flowchart TD
    subgraph "New Visualization Development"
        PyModule["1. Create Python module"]
        JSModule["2. Create JavaScript module"]
        DataTransform["3. Implement data transformations"]
        D3Visualize["4. Implement D3.js visualization"]
    end
    
    PyModule --> DataTransform
    DataTransform --> JSModule
    JSModule --> D3Visualize
    
    subgraph "Integration"
        IntegrateExisting["5. Integrate with existing BERTViz components"]
        TestNew["6. Create tests for new visualization"]
        Document["7. Document new visualization"]
    end
    
    D3Visualize --> IntegrateExisting
    IntegrateExisting --> TestNew
    TestNew --> Document
```

## Development Best Practices

When contributing to BERTViz, adhere to these best practices:

1. **Test coverage**: Add tests for any new functionality using the existing test patterns in `test_attention.py`.
2. **Documentation**: Update or add documentation for new features or changes.
3. **Backward compatibility**: Maintain compatibility with existing visualizations when making changes.
4. **Performance**: Be mindful of performance, especially when processing large models or long sequences.
5. **Browser compatibility**: Ensure visualizations work across major browsers.

### Pull Request Process

When submitting changes to BERTViz:

1. Fork the repository and create a feature branch
2. Add your changes with appropriate tests
3. Ensure all tests pass with `BERTVIZ_DO_TESTS=true`
4. Submit a pull request with a clear description of the changes

Sources: [bertviz/tests/test_attention.py:5-193]()