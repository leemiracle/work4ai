<!-- source: DeepWiki mcp.deepwiki.com · repo shap/shap · page 6 Visualization System · fetched 2026-11-19 -->

# Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javascript/index.jsx](javascript/index.jsx)
- [javascript/package-lock.json](javascript/package-lock.json)
- [javascript/package.json](javascript/package.json)
- [javascript/webpack.config.js](javascript/webpack.config.js)
- [shap/plots/_bar.py](shap/plots/_bar.py)
- [shap/plots/_beeswarm.py](shap/plots/_beeswarm.py)
- [shap/plots/_heatmap.py](shap/plots/_heatmap.py)
- [shap/plots/_image.py](shap/plots/_image.py)
- [shap/plots/_text.py](shap/plots/_text.py)
- [shap/plots/_violin.py](shap/plots/_violin.py)
- [shap/plots/_waterfall.py](shap/plots/_waterfall.py)
- [shap/plots/resources/bundle.js](shap/plots/resources/bundle.js)

</details>



The Visualization System is a core component of the SHAP library that renders SHAP values in various formats to help users interpret and understand model predictions. It provides both static plots using Matplotlib and interactive visualizations with JavaScript for use in notebook environments. The visualization system transforms complex SHAP value explanations into intuitive visual representations that make model behavior more interpretable.

## System Architecture

The SHAP Visualization System consists of two main rendering backends (Matplotlib and JavaScript) and multiple plot types specialized for different use cases and data types.

```mermaid
flowchart TD
    subgraph "Explanation Data"
        Explanation["Explanation Object<br/>- values<br/>- base_values<br/>- data<br/>- feature_names"]
    end

    subgraph "Visualization System"
        direction TB
        PlotFunctions["Plot Functions"]
        CommonUtils["Common Utilities<br/>- colors<br/>- labels<br/>- data formatting"]
        
        subgraph "Rendering Backends"
            MatplotlibBackend["Matplotlib Backend<br/>(Static Plots)"]
            JavaScriptBackend["JavaScript Backend<br/>(Interactive Plots)"]
        end

        PlotFunctions --> CommonUtils
        PlotFunctions --> MatplotlibBackend
        PlotFunctions --> JavaScriptBackend
    end

    subgraph "Visualization Types"
        GlobalExplanations["Global Explanations<br/>(Dataset-Level)"]
        LocalExplanations["Local Explanations<br/>(Instance-Level)"]
        SpecializedVisualizations["Special Data Types<br/>(Text, Image)"]
    end

    Explanation --> PlotFunctions
    MatplotlibBackend --> GlobalExplanations
    MatplotlibBackend --> LocalExplanations
    MatplotlibBackend --> SpecializedVisualizations
    JavaScriptBackend --> LocalExplanations
    JavaScriptBackend --> SpecializedVisualizations
```

Sources: 
- [shap/plots/_beeswarm.py:1-518]()
- [shap/plots/_image.py:1-596]()
- [shap/plots/_text.py:1-647]()

## Visualization Plot Types

The SHAP library provides various plot types optimized for different explanation scenarios. For a comprehensive guide on each plot type, see [Plot Types](#6.1).

```mermaid
classDiagram
    class ExplanationPlots {
        Transforms Explanation objects into visual representations
    }
    
    class GlobalExplanations {
        Shows overall feature importance
        across entire dataset
    }
    
    class LocalExplanations {
        Explains individual predictions
        Shows feature contributions
    }
    
    class SpecialDataTypes {
        Visualizes non-tabular data
    }
    
    ExplanationPlots --> GlobalExplanations
    ExplanationPlots --> LocalExplanations
    ExplanationPlots --> SpecialDataTypes
    
    GlobalExplanations --> beeswarm["beeswarm()"]
    GlobalExplanations --> bar["bar()"]
    GlobalExplanations --> violin["violin()"]
    GlobalExplanations --> heatmap["heatmap()"]
    
    LocalExplanations --> waterfall["waterfall()"]
    LocalExplanations --> force["force()"]
    LocalExplanations --> decision_plot["decision_plot()"]
    
    SpecialDataTypes --> image["image()"]
    SpecialDataTypes --> text["text()"]
```

Sources:
- [shap/plots/_beeswarm.py:40-108]()
- [shap/plots/_bar.py:22-77]()
- [shap/plots/_waterfall.py:16-45]()
- [shap/plots/_violin.py:25-105]()
- [shap/plots/_heatmap.py:11-72]()
- [shap/plots/_image.py:27-83]()
- [shap/plots/_text.py:31-84]()

## Matplotlib-based Visualizations

Most SHAP visualizations are built on Matplotlib, providing static but highly customizable plots. These functions typically accept a multi-row or single-row `Explanation` object and render it according to specific visualization logic.

### Key Static Plots

| Plot Type | Function | Purpose |
|-----------|----------|---------|
| **Beeswarm** | `beeswarm()` | Shows distribution of SHAP values per feature, colored by feature value [shap/plots/_beeswarm.py:40-108](). |
| **Bar** | `bar()` | Creates global feature importance (mean absolute SHAP) or local importance plots [shap/plots/_bar.py:22-77](). |
| **Waterfall** | `waterfall()` | Explains a single prediction by showing how features move the model from the base value [shap/plots/_waterfall.py:16-45](). |
| **Violin** | `violin()` | Shows the density distribution of SHAP values for each feature [shap/plots/_violin.py:25-105](). |
| **Heatmap** | `heatmap()` | Visualizes population substructure using supervised clustering of explanations [shap/plots/_heatmap.py:11-72](). |

For detailed parameters and usage examples of these static plots, see [Plot Types](#6.1).

Sources:
- [shap/plots/_beeswarm.py:109-133]()
- [shap/plots/_bar.py:80-111]()
- [shap/plots/_waterfall.py:52-66]()
- [shap/plots/_heatmap.py:74-98]()

## JavaScript-based Visualizations

For interactive displays in Jupyter notebooks or HTML exports, SHAP utilizes a JavaScript backend. These visualizations are built using React and D3.js.

### Interactive Components

The JavaScript system is centered around the `force` plot, which provides an interactive view of feature contributions. The system uses a webpack build pipeline to bundle React components into a `bundle.js` file [javascript/webpack.config.js:1-54]().

*   **`AdditiveForceVisualizer`**: Renders a single instance explanation with interactive hover effects [javascript/index.jsx:5-13]().
*   **`AdditiveForceArrayVisualizer`**: Renders multiple instances stacked together, allowing for exploration of patterns across a dataset [javascript/index.jsx:6-13]().

For details on the JavaScript build process and interactive component architecture, see [JavaScript Visualizations](#6.2).

Sources:
- [javascript/package.json:1-40]()
- [javascript/index.jsx:1-24]()
- [shap/plots/resources/bundle.js:1-2]()

## Special Data Type Visualizations

The SHAP visualization system includes specialized plots for non-tabular data such as images and text.

### Image Visualizations
The `image()` function overlays SHAP values on input images. It can handle multi-channel data and grayscale conversions, using color maps (defaulting to `red_transparent_blue`) to indicate positive and negative feature importance [shap/plots/_image.py:27-136]().

### Text Visualizations
The `text()` function produces interactive HTML where tokens are highlighted and colored. Users can click on tokens to toggle the display of the specific SHAP values assigned to them [shap/plots/_text.py:31-84]().

Sources:
- [shap/plots/_image.py:85-136]()
- [shap/plots/_text.py:86-143]()

## Common Utilities

The visualization system shares several utility modules:
*   **`shap.plots.colors`**: Provides standard color maps like `red_blue` and `red_white_blue` [shap/plots/_heatmap.py:6-17]().
*   **`shap.plots._labels`**: Contains localized strings and template labels for plot axes and legends [shap/plots/_beeswarm.py:23-55]().
*   **`shap.plots._utils`**: Shared logic for sorting, clustering (e.g., `convert_ordering`), and handling dendrogram coordinates [shap/plots/_bar.py:14-14]().

Sources:
- [shap/plots/_beeswarm.py:22-30]()
- [shap/plots/_bar.py:10-15]()
- [shap/plots/_heatmap.py:5-9]()

---

