<!-- source: DeepWiki mcp.deepwiki.com · repo marcotcr/lime · page 4 Visualization · fetched 2026-11-19 -->

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/images/lime.png](doc/images/lime.png)
- [doc/images/multiclass.png](doc/images/multiclass.png)
- [doc/images/tabular.png](doc/images/tabular.png)
- [doc/images/twoclass.png](doc/images/twoclass.png)
- [lime/bundle.js](lime/bundle.js)
- [lime/explanation.py](lime/explanation.py)
- [lime/js/bar_chart.js](lime/js/bar_chart.js)
- [lime/js/explanation.js](lime/js/explanation.js)
- [lime/test_table.html](lime/test_table.html)

</details>



This page documents the visualization capabilities in LIME, focusing on how explanations for model predictions are rendered for human interpretation. LIME provides multiple visualization methods for different data types (tabular, text, and image) and delivery formats (HTML, matplotlib, and Jupyter notebooks). For information about the underlying explanation algorithms, see [Core Algorithm](#2.1).

## Visualization System Architecture

The visualization system in LIME is centered around the `Explanation` class, which stores explanation data and provides methods to render visualizations. The `DomainMapper` classes adapt explanations for different data types to appropriate visual representations.

```mermaid
graph TD
    subgraph "Core Classes"
        Explanation["Explanation Class"]
        DomainMapper["DomainMapper (abstract)"]
    end
    
    subgraph "Domain-Specific Mappers"
        TableDomainMapper["TableDomainMapper"]
        TextDomainMapper["TextDomainMapper"]
        ImageDomainMapper["ImageDomainMapper"]
        
        DomainMapper --> TableDomainMapper
        DomainMapper --> TextDomainMapper
        DomainMapper --> ImageDomainMapper
    end
    
    subgraph "Visualization Methods"
        Explanation -- "contains" --> VisMethods["Visualization Methods"]
        VisMethods --> AsHTML["as_html()"]
        VisMethods --> AsPyplot["as_pyplot_figure()"]
        VisMethods --> ShowNotebook["show_in_notebook()"]
        VisMethods --> SaveToFile["save_to_file()"]
    end
    
    subgraph "Outputs"
        AsHTML --> HTMLOutput["Interactive HTML/JS"]
        AsPyplot --> MatplotlibOutput["Static Matplotlib Figure"]
        ShowNotebook --> NotebookOutput["IPython Display"]
        SaveToFile --> FileOutput["HTML File on Disk"]
    end
    
    subgraph "JavaScript Components"
        HTMLOutput --> JSUI["JavaScript UI Components"]
        JSUI --> Barchart["Barchart"]
        JSUI --> PredictProba["PredictProba"]
        JSUI --> PredictedValue["PredictedValue"]
        JSUI --> TextHighlight["Text Highlighting"]
    end
    
    TableDomainMapper --> Barchart
    TextDomainMapper --> TextHighlight
    ImageDomainMapper --> ImageMasks["Image Segmentation Masks"]
```

Sources: [lime/explanation.py:23-327], [lime/bundle.js:52-82]

## Core Visualization Methods

The `Explanation` class provides four main methods for generating and displaying visualizations:

### `as_pyplot_figure()`

Creates a static matplotlib figure showing feature contributions as a horizontal bar chart.

```mermaid
sequenceDiagram
    participant User
    participant Explanation as "Explanation"
    participant DomainMapper as "DomainMapper"
    participant Matplotlib as "matplotlib.pyplot"
    
    User->>Explanation: as_pyplot_figure(label=1, figsize=(4,4))
    Explanation->>DomainMapper: map_exp_ids(local_exp[label])
    DomainMapper-->>Explanation: [(feature1, weight1), (feature2, weight2), ...]
    Explanation->>Matplotlib: Create figure(figsize)
    Explanation->>Matplotlib: barh plot with features & weights
    Explanation->>Matplotlib: Set colors based on weight sign
    Matplotlib-->>User: Return figure object
```

Sources: [lime/explanation.py:153-183]

### `as_html()`

Generates an interactive HTML page with JavaScript visualizations using D3.js.

```mermaid
sequenceDiagram
    participant User
    participant Explanation as "Explanation"
    participant DomainMapper as "DomainMapper"
    participant HTML as "HTML Generator"
    participant JS as "JS Components"
    
    User->>Explanation: as_html(labels, predict_proba, show_predicted_value)
    Explanation->>HTML: Create base HTML structure
    Explanation->>HTML: Include bundle.js
    
    alt show prediction probabilities & classification mode
        Explanation->>JS: Add PredictProba component
    end
    
    alt show predicted value & regression mode
        Explanation->>JS: Add PredictedValue component
    end
    
    loop for each label
        Explanation->>DomainMapper: map_exp_ids(local_exp[label])
        DomainMapper-->>Explanation: [(feature1, weight1), (feature2, weight2), ...]
        Explanation->>JS: Add Barchart for features
    end
    
    Explanation->>DomainMapper: visualize_instance_html()
    DomainMapper-->>Explanation: HTML/JS for data-specific visualization
    HTML-->>User: Return complete HTML page
```

Sources: [lime/explanation.py:222-327]

### `show_in_notebook()`

Displays the HTML visualization directly in a Jupyter notebook.

```mermaid
sequenceDiagram
    participant User
    participant Explanation as "Explanation"
    participant IPython as "IPython.display"
    
    User->>Explanation: show_in_notebook(labels, predict_proba)
    Explanation->>Explanation: html = as_html(labels, predict_proba)
    Explanation->>IPython: display(HTML(html))
    IPython-->>User: Render in notebook
```

Sources: [lime/explanation.py:185-199]

### `save_to_file()`

Saves the HTML visualization to a file.

```mermaid
sequenceDiagram
    participant User
    participant Explanation as "Explanation"
    participant File as "File System"
    
    User->>Explanation: save_to_file('explanation.html', labels, predict_proba)
    Explanation->>Explanation: html = as_html(labels, predict_proba)
    Explanation->>File: Write html to file_path
    File-->>User: HTML file saved
```

Sources: [lime/explanation.py:201-220]

## Data Type-Specific Visualizations

LIME provides specialized visualizations for different data types through domain-specific mappers.

### Tabular Data Visualization

For tabular data, LIME visualizes feature contributions as horizontal bar charts.

```mermaid
graph TD
    subgraph "Tabular Visualization Flow"
        TabularExplainer["LimeTabularExplainer"] -- "creates" --> Explanation
        Explanation -- "contains" --> FeatureContributions["Feature Contributions"]
        FeatureContributions -- "visualized as" --> BarChart["Horizontal Bar Chart"]
        BarChart -- "shows" --> PositiveFeatures["Positive Features (green)"]
        BarChart -- "shows" --> NegativeFeatures["Negative Features (red)"]
    end
```

**Sample visualization:**
- Feature names are displayed on the y-axis
- Bar length represents importance
- Positive contributions are shown in green, negative in red
- For two-class problems, the visualization shows support for each class

Sources: [lime/explanation.py:153-183], [lime/js/bar_chart.js:1-103]

### Text Visualization

For text data, LIME highlights important words in the original text.

```mermaid
graph TD
    subgraph "Text Visualization Flow"
        TextExplainer["LimeTextExplainer"] -- "creates" --> Explanation
        Explanation -- "contains" --> WordContributions["Word Contributions"]
        WordContributions -- "visualized as" --> HighlightedText["Highlighted Text"]
        HighlightedText -- "shows" --> PositiveWords["Positive Words (highlighted)"]
        HighlightedText -- "shows" --> NegativeWords["Negative Words (highlighted)"]
    end
```

**Text visualization features:**
- Original text is displayed with highlighted words
- Words supporting the prediction are highlighted in one color
- Words opposing the prediction are highlighted in another color
- Color intensity indicates importance magnitude

Sources: [lime/js/explanation.js:145-143], [lime/explanation.py:262-267]

### Image Visualization

For images, LIME shows segments of the image that contribute to the prediction.

```mermaid
graph TD
    subgraph "Image Visualization Flow"
        ImageExplainer["LimeImageExplainer"] -- "creates" --> Explanation
        Explanation -- "contains" --> SegmentContributions["Segment Contributions"]
        SegmentContributions -- "visualized as" --> MaskedImage["Image with Segment Masks"]
        MaskedImage -- "shows" --> PositiveSegments["Positive Segments (highlighted)"]
        MaskedImage -- "shows" --> NegativeSegments["Negative Segments (highlighted)"]
    end
```

**Image visualization features:**
- Original image is displayed with segment overlays
- Segments supporting the prediction are highlighted in one color
- Segments opposing the prediction are highlighted in another color
- Color intensity indicates importance magnitude

Sources: [lime/explanation.py:310-315]

## JavaScript Visualization Components

LIME's HTML visualizations are powered by several JavaScript components:

```mermaid
classDiagram
    class Explanation {
        +constructor(class_names)
        +show(exp, label, div)
        +show_raw_text(exp, label, raw, div)
        +show_raw_tabular(exp, label, div)
        +display_raw_text(div, raw_text, word_lists, colors, max_weight, positions)
    }
    
    class Barchart {
        +constructor(svg, exp_array, two_sided, titles, colors, show_numbers, bar_height)
        +svg_height
    }
    
    class PredictProba {
        +constructor(svg, class_names, predict_proba)
    }
    
    class PredictedValue {
        +constructor(svg, predicted_value, min_value, max_value)
    }
    
    Explanation --> Barchart: uses
    Explanation --> PredictProba: uses for classification
    Explanation --> PredictedValue: uses for regression
```

These components handle:
1. **Barchart**: Renders horizontal bar charts for feature importances
2. **PredictProba**: Shows prediction probabilities for classification models
3. **PredictedValue**: Shows predicted value for regression models 
4. **Text Highlighting**: Applies formatting to important words in text

Sources: [lime/bundle.js:52-82], [lime/js/bar_chart.js:1-103], [lime/js/explanation.js:1-146]

## Customization Options

LIME provides several options to customize the visualization output:

| Parameter | Method | Description |
|-----------|--------|-------------|
| `labels` | `as_html()`, `show_in_notebook()` | Specific class labels to show explanations for |
| `predict_proba` | `as_html()`, `show_in_notebook()` | Whether to show prediction probabilities |
| `show_predicted_value` | `as_html()`, `show_in_notebook()` | Whether to show predicted value (regression) |
| `figsize` | `as_pyplot_figure()` | Size of the matplotlib figure |
| `kwargs` | All methods | Additional parameters passed to domain mapper |

Example of customization:

```python
# Show explanations for classes 0 and 1, with probabilities
explanation.as_html(labels=[0, 1], predict_proba=True)

# Show explanation without probabilities
explanation.as_html(predict_proba=False)

# Custom figure size for matplotlib
explanation.as_pyplot_figure(figsize=(8, 6))
```

Sources: [lime/explanation.py:222-327]

## Example Outputs

Here are examples of LIME's visualization outputs for different data types:

### Tabular Data Visualization

Bar chart showing feature contributions to a classification:

![Tabular visualization](doc/images/tabular.png)

### Text Classification Visualization

Two-class problem showing highlighted words:

![Text visualization](doc/images/twoclass.png)

### Multi-class Visualization

Multiple classes with feature contributions for each:

![Multi-class visualization](doc/images/multiclass.png)

Sources: [doc/images/tabular.png], [doc/images/twoclass.png], [doc/images/multiclass.png]

## Visualization Process Flow

The following diagram shows the process flow from obtaining an explanation to visualization:

```mermaid
flowchart TD
    subgraph "Explanation Generation"
        Explainer["LimeExplainer"] -- "explain_instance()" --> ExplanationObj["Explanation Object"]
        ExplanationObj -- "contains" --> LocalExp["local_exp (feature weights)"]
        ExplanationObj -- "contains" --> Intercept["intercept"]
        ExplanationObj -- "contains" --> Score["score (model accuracy)"]
    end
    
    subgraph "Visualization Options"
        ExplanationObj --> PyplotViz["as_pyplot_figure()"]
        ExplanationObj --> HTMLViz["as_html()"]
        ExplanationObj --> NotebookViz["show_in_notebook()"]
        ExplanationObj --> FileViz["save_to_file()"]
    end
    
    subgraph "Output Formats"
        PyplotViz --> MPLFig["Matplotlib Figure"]
        HTMLViz --> HTMLString["HTML String"]
        NotebookViz --> IPyDisplay["IPython Display"]
        FileViz --> HTMLFile["HTML File"]
    end
    
    DomainMapper["Domain Mapper"] -- "formats data for" --> PyplotViz
    DomainMapper -- "formats data for" --> HTMLViz
```

Sources: [lime/explanation.py:23-327]

---

