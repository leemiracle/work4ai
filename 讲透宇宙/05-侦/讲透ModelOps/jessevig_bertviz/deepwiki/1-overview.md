<!-- source: DeepWiki mcp.deepwiki.com · repo jessevig/bertviz · page 1 Overview · fetched 2026-11-28 -->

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

