<!-- source: DeepWiki mcp.deepwiki.com · repo plotly/plotly.py · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_plotly_utils/basevalidators.py](_plotly_utils/basevalidators.py)
- [codegen/__init__.py](codegen/__init__.py)
- [codegen/datatypes.py](codegen/datatypes.py)
- [codegen/figure.py](codegen/figure.py)
- [codegen/utils.py](codegen/utils.py)
- [codegen/validators.py](codegen/validators.py)
- [plotly/animation.py](plotly/animation.py)
- [plotly/basedatatypes.py](plotly/basedatatypes.py)
- [plotly/basewidget.py](plotly/basewidget.py)
- [plotly/graph_objs/__init__.py](plotly/graph_objs/__init__.py)
- [tests/test_plotly_utils/validators/test_subplotid_validator.py](tests/test_plotly_utils/validators/test_subplotid_validator.py)

</details>



This document explains the internal architecture of `plotly.py`, focusing on the class hierarchy, the property management system, and the automated code generation pipeline that synchronizes the Python API with the `plotly.js` engine.

## Overview

Plotly.py's architecture is organized into distinct layers that separate concerns between data specification, validation, code generation, and rendering. At the foundation is the `BaseFigure` class, which manages figure state through a property management system that tracks both user-specified values and library-generated defaults.

### Architectural Layers

```mermaid
graph TB
    subgraph "User-Facing APIs"
        PX["plotly.express<br/>High-level functions"]
        GO["plotly.graph_objects<br/>Figure, Scatter, Bar, etc."]
    end
    
    subgraph "Core Figure System"
        BaseFigure["BaseFigure<br/>plotly/basedatatypes.py:401"]
        BaseFigureWidget["BaseFigureWidget<br/>plotly/basewidget.py:12"]
        GraphObjs["Generated Graph Objects<br/>plotly/graph_objs/*"]
    end
    
    subgraph "Validation Layer"
        ValidatorCache["ValidatorCache<br/>plotly/validator_cache.py"]
        BaseValidator["BaseValidator classes<br/>_plotly_utils/basevalidators.py"]
        ValidatorJSON["_validators.json<br/>plotly/validators/_validators.json"]
    end
    
    subgraph "Code Generation"
        Schema["plot-schema.json<br/>codegen/resources/"]
        Codegen["codegen system<br/>codegen/__init__.py:111"]
        PlotlyNode["PlotlyNode hierarchy<br/>codegen/utils.py:212"]
    end
    
    subgraph "JavaScript Runtime"
        PlotlyJS["plotly.js bundle<br/>package_data/"]
    end
    
    PX --> GO
    GO --> BaseFigure
    BaseFigure --> GraphObjs
    BaseFigureWidget --> BaseFigure
    
    BaseFigure --> ValidatorCache
    ValidatorCache --> ValidatorJSON
    ValidatorJSON --> BaseValidator
    
    Schema --> Codegen
    Codegen --> PlotlyNode
    PlotlyNode --> GraphObjs
    PlotlyNode --> ValidatorJSON
    
    BaseFigure -.serializes to.-> PlotlyJS
```

Sources: [plotly/basedatatypes.py:401-666](), [plotly/basewidget.py:12-150](), [codegen/__init__.py:111-221](), [codegen/utils.py:212-240]()

## Core Figure Management

The `BaseFigure` class ([plotly/basedatatypes.py:401]()) is the central coordinator. It maintains the state of the figure across three primary dimensions: `data` (traces), `layout`, and `frames`.

### BaseFigure Class Hierarchy

```mermaid
classDiagram
    class BasePlotlyType {
        +_props: dict
        +_parent: BasePlotlyType
        +update(dict1, **kwargs)
    }

    class BaseFigure {
        +_data: list~dict~
        +_layout: dict
        +_data_defaults: list~dict~
        +_layout_defaults: dict
        +_data_objs: tuple
        +_layout_obj: Layout
        +add_trace(trace)
        +to_dict()
    }
    
    class BaseFigureWidget {
        +_widget_data: List
        +_widget_layout: Dict
        +_py2js_relayout: Dict
        +_js2py_traceDeltas: Dict
    }
    
    BasePlotlyType <|-- BaseFigure
    BaseFigure <|-- Figure
    BaseFigure <|-- BaseFigureWidget
```

Sources: [plotly/basedatatypes.py:401-666](), [plotly/basewidget.py:12-86](), [plotly/basedatatypes.py:3398-3405]()

### Property Storage and Defaults
`BaseFigure` implements a dual-dictionary system. User-specified values are stored in `_data` and `_layout`, while library-generated defaults (often returned from `plotly.js`) are stored in `_data_defaults` and `_layout_defaults` ([plotly/basedatatypes.py:542-552]()). This allows the library to distinguish between what the user explicitly requested and what the rendering engine provided.

For a deep dive into how these classes manage state, see [Figure Object](#2.1).

## Property System and Validation

Plotly.py uses a strict validation system to ensure that the Python figure structure matches the expectations of the `plotly.js` engine. 

### Validation Flow
When a property is set (e.g., `fig.layout.title = "My Plot"`), the system performs the following:
1. **Validator Lookup**: It retrieves a validator from the `ValidatorCache` ([plotly/validator_cache.py:1-50]()).
2. **Coercion**: The `BaseValidator.validate_coerce` method ([_plotly_utils/basevalidators.py:239]()) attempts to convert the input into a valid type (e.g., converting a list to a read-only numpy array via `copy_to_readonly_numpy_array` ([_plotly_utils/basevalidators.py:67]())).
3. **Storage**: If valid, the value is stored in the underlying `_props` dictionary of the object.

```mermaid
sequenceDiagram
    participant User
    participant GraphObj as "Graph Object (e.g. Scatter)"
    participant Validator as "BaseValidator Subclass"
    participant BaseFigure
    
    User->>GraphObj: set property (e.g. x=[1,2])
    GraphObj->>Validator: validate_coerce([1,2])
    Validator-->>GraphObj: return coerced value
    GraphObj->>BaseFigure: update _data/_layout
```

For more details on type coercion and specific validator types, see [Property System and Validation](#2.2).

## Code Generation Pipeline

Because `plotly.js` is updated frequently, `plotly.py` does not manually define every trace and layout property. Instead, it uses a code generation (`codegen`) system.

### The Codegen Process
1. **Schema Loading**: The system loads `plot-schema.json`, which contains the full specification of every plotly attribute ([codegen/__init__.py:125-130]()).
2. **Node Mapping**: It builds a tree of `PlotlyNode` objects ([codegen/utils.py:212]()) representing the hierarchy of traces and layout.
3. **Class Generation**:
   - `build_datatype_py` ([codegen/datatypes.py:59]()) generates the `graph_objs` classes.
   - `get_validator_params` ([codegen/validators.py:8]()) extracts validation rules into a JSON format used at runtime.
4. **Figure Method Generation**: `build_figure_py` ([codegen/figure.py:15]()) generates the `add_trace` style methods (e.g., `add_scatter`, `add_bar`) on the `Figure` class.

### Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language (Schema)"
        S_Trace["'scatter' trace definition"]
        S_Attr["'marker.color' attribute"]
    end

    subgraph "Code Entity Space"
        C_Class["plotly.graph_objs.Scatter<br/>(Generated)"]
        C_Val["ColorValidator<br/>(_plotly_utils/basevalidators.py)"]
        C_Node["TraceNode<br/>(codegen/utils.py)"]
    end

    S_Trace -- mapped by --> C_Node
    C_Node -- generates --> C_Class
    S_Attr -- dictates --> C_Val
```

Sources: [codegen/__init__.py:111-221](), [codegen/datatypes.py:59-117](), [codegen/utils.py:212-240]()

For technical documentation on the `PlotlyNode` hierarchy and how to run the generator, see [Code Generation](#2.3).

---

