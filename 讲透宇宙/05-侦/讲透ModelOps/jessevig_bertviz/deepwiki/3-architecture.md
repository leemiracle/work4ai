<!-- source: DeepWiki mcp.deepwiki.com · repo jessevig/bertviz · page 3 Architecture · fetched 2026-11-28 -->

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

