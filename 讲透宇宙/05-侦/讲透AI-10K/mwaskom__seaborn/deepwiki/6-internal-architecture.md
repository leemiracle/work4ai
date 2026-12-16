<!-- source: DeepWiki mcp.deepwiki.com · repo mwaskom/seaborn · page 6 Internal Architecture · fetched 2026-11-19 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/heat_scatter.py](examples/heat_scatter.py)
- [seaborn/_base.py](seaborn/_base.py)
- [seaborn/_compat.py](seaborn/_compat.py)
- [seaborn/_core/plot.py](seaborn/_core/plot.py)
- [seaborn/_core/subplots.py](seaborn/_core/subplots.py)
- [tests/_core/test_plot.py](tests/_core/test_plot.py)
- [tests/test_axisgrid.py](tests/test_axisgrid.py)
- [tests/test_base.py](tests/test_base.py)
- [tests/test_categorical.py](tests/test_categorical.py)
- [tests/test_relational.py](tests/test_relational.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page provides an overview of Seaborn's internal architecture, focusing on the foundational systems that support all plotting functions. These systems handle data processing, semantic mapping (translating data values to visual properties), scaling, and statistical transformations.

The internal architecture is organized into several key subsystems:

- **Data Handling** ([VectorPlotter and Data Handling](#6.1)): Core classes for normalizing input data and managing variable assignments
- **Scale System** ([Scale System](#6.2)): Classes for mapping data values to visual coordinate spaces
- **Semantic Mapping** ([Semantic Mapping System](#6.3)): Systems for translating data to visual attributes like color, size, and style
- **Statistical Algorithms** ([Statistical Algorithms](#6.4)): Functions for data transformation, bootstrapping, and statistical computation

For information about how these systems are used in plotting functions, see [Core Plotting Systems](#2). For the declarative objects interface, see [Object-Oriented API](#5).

## Architecture Overview

The following diagram shows the high-level architecture of Seaborn's internal systems and how they interact:

```mermaid
flowchart TB
    subgraph "Data Input"
        UserData["User Data<br>DataFrame/dict/arrays"]
        Variables["Variable Specs<br>x, y, hue, size, etc."]
    end
    
    subgraph "Data Processing Layer"
        PlotData["PlotData<br>seaborn/_core/data.py"]
        VectorPlotter["VectorPlotter<br>seaborn/_base.py"]
        TypeInference["variable_type()<br>infer_orient()"]
    end
    
    subgraph "Semantic Mapping Layer"
        HueMapping["HueMapping<br>seaborn/_base.py"]
        SizeMapping["SizeMapping<br>seaborn/_base.py"]
        StyleMapping["StyleMapping<br>seaborn/_base.py"]
    end
    
    subgraph "Scale & Transform Layer"
        ScaleSystem["Scale Classes<br>seaborn/_core/scales.py"]
        StatFunctions["Statistical Functions<br>Bootstrap, KDE, etc."]
    end
    
    subgraph "Output"
        MatplotlibArtists["Matplotlib Artists<br>Lines, patches, collections"]
    end
    
    UserData --> PlotData
    Variables --> PlotData
    PlotData --> VectorPlotter
    VectorPlotter --> TypeInference
    VectorPlotter --> HueMapping
    VectorPlotter --> SizeMapping
    VectorPlotter --> StyleMapping
    VectorPlotter --> ScaleSystem
    ScaleSystem --> StatFunctions
    StatFunctions --> MatplotlibArtists
    HueMapping --> MatplotlibArtists
    SizeMapping --> MatplotlibArtists
    StyleMapping --> MatplotlibArtists
```

Sources: [seaborn/_base.py:1-1000](), [seaborn/_core/data.py](), [seaborn/_core/plot.py:1-100]()

## Data Processing Pipeline

Seaborn's data processing pipeline normalizes diverse input formats into a consistent internal representation. This pipeline is shared by both the function interface and the objects interface.

### Pipeline Stages

The data processing pipeline follows these stages:

| Stage | Component | Description | Output |
|-------|-----------|-------------|--------|
| **Input** | User code | DataFrames, arrays, dicts, Series | Raw data structures |
| **Normalization** | `PlotData` | Convert to long-form DataFrame | Standardized `PlotData.frame` |
| **Type Detection** | `variable_type()` | Infer numeric/categorical/datetime/boolean | `VectorPlotter.var_types` dict |
| **Semantic Setup** | `VectorPlotter` | Create mapping objects for hue/size/style | `_hue_map`, `_size_map`, `_style_map` |
| **Scaling** | `Scale` classes | Transform data to visual coordinates | Scaled numerical values |
| **Statistical Transform** | Stat functions | Apply aggregation, smoothing, etc. | Transformed data |
| **Property Resolution** | Mapping objects | Lookup colors, sizes, markers | Visual property values |

Sources: [seaborn/_base.py:545-700](), [seaborn/_core/data.py]()

### PlotData Class

The `PlotData` class ([seaborn/_core/data.py]()) serves as the central data container throughout the plotting pipeline. It normalizes various input formats into a standard long-form DataFrame.

**Key attributes:**
- `frame`: The normalized long-form DataFrame with all variable data
- `source_data`: Reference to the original input data
- `source_vars`: Mapping of variable names to their source specifications
- `names`: Mapping of variables to their display names
- `ids`: Unique identifiers for each variable

**Key methods:**
- `join(data, variables)`: Merge additional data and variables
- `__contains__(key)`: Check if a variable exists in the data

Sources: [seaborn/_core/data.py](), [tests/_core/test_plot.py:76-193]()

## VectorPlotter Base Class

The `VectorPlotter` class ([seaborn/_base.py:545-1400]()) is the base class for all function-based plotting. It manages the complete lifecycle of data processing and semantic mapping.

### VectorPlotter Architecture

```mermaid
classDiagram
    class VectorPlotter {
        +plot_data: DataFrame
        +variables: dict
        +var_types: dict
        +_hue_map: HueMapping
        +_size_map: SizeMapping
        +_style_map: StyleMapping
        +assign_variables(data, variables)
        +map_hue(palette, order, norm)
        +map_size(sizes, order, norm)
        +map_style(markers, dashes, order)
        +iter_data(grouping_vars, reverse, from_comp_data)
    }
    
    class SemanticMapping {
        <<abstract>>
        +plotter: VectorPlotter
        +levels: list
        +map_type: str
        +lookup_table: dict
        +__call__(key)
    }
    
    class HueMapping {
        +palette: str or list
        +cmap: Colormap
        +norm: Normalize
        +categorical_mapping()
        +numeric_mapping()
    }
    
    class SizeMapping {
        +sizes: tuple or dict
        +size_range: tuple
        +norm: Normalize
    }
    
    class StyleMapping {
        +markers: list or dict
        +dashes: list or dict
        +paths: dict
    }
    
    VectorPlotter --> SemanticMapping: creates
    SemanticMapping <|-- HueMapping
    SemanticMapping <|-- SizeMapping
    SemanticMapping <|-- StyleMapping
```

Sources: [seaborn/_base.py:545-600](), [seaborn/_base.py:29-86]()

### Variable Type Detection

The `variable_type()` function ([seaborn/_core/rules.py:38-142]()) infers the semantic type of a data vector. This determines how the data will be scaled and mapped to visual properties.

**Detected types:**
- `"numeric"`: Continuous numerical data (integers, floats)
- `"categorical"`: Discrete categories (strings, explicit categorical dtype)
- `"datetime"`: Temporal data (timestamps, dates)
- `"boolean"`: Binary data (True/False, 0/1 with only two values)

**Type detection logic:**

```mermaid
flowchart TD
    vector["Input vector"] --> check_cat{"Pandas Categorical?"}
    check_cat -->|Yes| cat_type["'categorical'"]
    check_cat -->|No| check_null{"All null?"}
    check_null -->|Yes| numeric_default["'numeric'<br>(default)"]
    check_null -->|No| drop_na["Drop nulls"]
    drop_na --> check_bool{"Only 2 values<br>& boolean-like?"}
    check_bool -->|Yes| bool_param{"boolean_type<br>parameter"}
    bool_param --> bool_type["'boolean' or<br>'numeric' or<br>'categorical'"]
    check_bool -->|No| check_numeric{"Numeric dtype?"}
    check_numeric -->|Yes| numeric_type["'numeric'"]
    check_numeric -->|No| check_datetime{"Datetime dtype?"}
    check_datetime -->|Yes| datetime_type["'datetime'"]
    check_datetime -->|No| check_entries["Check first entry"]
    check_entries --> entry_numeric{"Numeric?"}
    entry_numeric -->|Yes| numeric_type
    entry_numeric -->|No| entry_datetime{"Datetime?"}
    entry_datetime -->|Yes| datetime_type
    entry_datetime -->|No| cat_type
```

Sources: [seaborn/_core/rules.py:38-142](), [tests/_core/test_rules.py:25-74]()

## Semantic Mapping System

Seaborn uses a hierarchy of mapping classes to translate data values into visual properties. The base `SemanticMapping` class ([seaborn/_base.py:29-86]()) defines the common interface, with specialized subclasses for different aesthetic dimensions.

### Mapping Class Hierarchy

```mermaid
classDiagram
    class SemanticMapping {
        <<abstract>>
        +plotter: VectorPlotter
        +map_type: str
        +levels: list
        +lookup_table: dict
        +__init__(plotter)
        +__call__(key)
        +_lookup_single(key)
        +_check_list_length(levels, values, variable)
    }
    
    class HueMapping {
        +palette: str or dict or list
        +cmap: Colormap
        +norm: Normalize
        +saturation: float
        +infer_map_type(palette, norm, input_format, var_type)
        +categorical_mapping(data, palette, order)
        +numeric_mapping(data, palette, norm)
        +_lookup_single(key)
    }
    
    class SizeMapping {
        +sizes: tuple or dict or list
        +size_range: tuple
        +norm: Normalize
        +infer_map_type(norm, sizes, var_type)
        +categorical_mapping(data, sizes, order)
        +numeric_mapping(data, sizes, norm)
    }
    
    class StyleMapping {
        +markers: dict or list
        +dashes: dict or list
        +paths: dict
        +categorical_mapping(data, markers, dashes, order)
    }
    
    SemanticMapping <|-- HueMapping
    SemanticMapping <|-- SizeMapping
    SemanticMapping <|-- StyleMapping
```

Sources: [seaborn/_base.py:29-86](), [seaborn/_base.py:88-296](), [seaborn/_base.py:298-478](), [seaborn/_base.py:480-543]()

### Mapping Lifecycle

The following table describes how mapping objects are created and used:

| Stage | Action | Example Code |
|-------|--------|--------------|
| **Creation** | `VectorPlotter` instantiates mapping based on variable presence | `self._hue_map = HueMapping(self)` |
| **Configuration** | User parameters passed to mapping methods | `p.map_hue(palette="viridis", order=["a", "b"])` |
| **Type Inference** | Mapping determines if data is numeric or categorical | `map_type = self.infer_map_type(...)` |
| **Level Detection** | Unique values extracted and ordered | `levels = categorical_order(data, order)` |
| **Lookup Table** | Data values mapped to visual properties | `lookup_table = dict(zip(levels, colors))` |
| **Application** | Mapping called to convert data to visual values | `colors = self._hue_map(data["hue"])` |

For detailed information on each mapping type, see [Semantic Mapping System](#6.3).

Sources: [seaborn/_base.py:545-700](), [tests/test_base.py:47-319]()

## Categorical Ordering

The `categorical_order()` function ([seaborn/_core/rules.py:145-173]()) provides consistent ordering for categorical variables. This function is used throughout Seaborn to ensure that categorical data appears in a predictable order.

**Ordering logic:**

1. If `order` parameter provided: Use that order
2. If pandas Categorical with defined categories: Use category order
3. If numeric data: Sort numerically
4. Otherwise: Use order of appearance (after removing nulls)

**Usage example:**

```python
# In VectorPlotter.assign_variables()
if var_type == "categorical":
    levels = categorical_order(data[col], order)
```

Sources: [seaborn/_core/rules.py:145-173](), [seaborn/_base.py:220-252](), [tests/_core/test_rules.py:77-112]()

## Scale System Integration

The Scale system ([seaborn/_core/scales.py]()) works closely with the semantic mapping system to transform data into visual coordinates. While semantic mappings handle color, size, and style, scales handle the `x` and `y` coordinate transformations.

### Scale and Mapping Interaction

```mermaid
flowchart LR
    subgraph "Input Data"
        x_data["x values"]
        y_data["y values"]
        hue_data["hue values"]
        size_data["size values"]
    end
    
    subgraph "Scale System"
        x_scale["Continuous/Nominal<br>x scale"]
        y_scale["Continuous/Nominal<br>y scale"]
    end
    
    subgraph "Semantic Mappings"
        hue_map["HueMapping"]
        size_map["SizeMapping"]
    end
    
    subgraph "Visual Output"
        x_coords["x coordinates"]
        y_coords["y coordinates"]
        colors["RGB colors"]
        sizes["Point sizes"]
    end
    
    x_data --> x_scale
    y_data --> y_scale
    hue_data --> hue_map
    size_data --> size_map
    
    x_scale --> x_coords
    y_scale --> y_coords
    hue_map --> colors
    size_map --> sizes
```

For detailed information on scales, see [Scale System](#6.2).

Sources: [seaborn/_core/scales.py](), [seaborn/_core/plot.py:946-953]()

## Compatibility Layer

The `_compat` module ([seaborn/_compat.py]()) handles differences across matplotlib versions, ensuring consistent behavior. Key compatibility functions include:

| Function | Purpose | Versions Handled |
|----------|---------|------------------|
| `norm_from_scale()` | Create Normalize object from Scale | All versions |
| `get_colormap()` | Access colormaps | < 3.6 vs >= 3.6 |
| `set_layout_engine()` | Configure layout engine | < 3.6 vs >= 3.6 |
| `get_layout_engine()` | Retrieve layout engine | < 3.6 vs >= 3.6 |
| `share_axis()` | Share axes post-creation | < 3.5 vs >= 3.5 |
| `get_legend_handles()` | Get legend handles | < 3.7 vs >= 3.7 |
| `get_converter()` | Get axis converter | < 3.10 vs >= 3.10 |

Sources: [seaborn/_compat.py:1-130]()

## Core Pipeline Architecture

The following table summarizes the key processing stages in Seaborn's internal pipeline:

| Stage | Description | Key Components |
|-------|-------------|----------------|
| Input Processing | Convert various input formats to a standardized internal representation | `PlotData` class |
| Type Detection | Determine appropriate variable types for visualization | `variable_type()`, `VarType` class |
| Data Transformation | Apply statistical transformations (aggregation, smoothing, etc.) | Bootstrap algorithms, utility functions |
| Scale Mapping | Map data values to visual properties | Color utilities, scale functions |
| Visual Encoding | Generate appropriate visual marks | Plotter classes |
| Output Rendering | Render final visualization through matplotlib | Matplotlib integration utilities |

Sources: [seaborn/_core/rules.py](), [tests/_core/test_data.py](), [seaborn/utils.py]()

## Testing Infrastructure

Seaborn maintains a robust testing infrastructure to ensure the reliability of its internal architecture:

```mermaid
flowchart TD
    subgraph "Test Fixtures"
        RNG["Random Number Generation<br>rng()"]
        DataFixtures["Data Fixtures<br>wide_df, long_df, etc."]
    end
    
    subgraph "Core Tests"
        RulesTests["Type System Tests<br>test_rules.py"]
        DataTests["Data Handling Tests<br>test_data.py"]
        AlgorithmTests["Algorithm Tests<br>test_algorithms.py"]
    end
    
    subgraph "Infrastructure"
        Setup["Test Setup<br>conftest.py"]
        CleanupFixture["Cleanup Fixture<br>close_figs()"]
    end
    
    Setup --> RNG
    Setup --> DataFixtures
    RNG --> RulesTests
    RNG --> DataTests
    RNG --> AlgorithmTests
    DataFixtures --> RulesTests
    DataFixtures --> DataTests
    DataFixtures --> AlgorithmTests
```

Sources: [tests/conftest.py](), [tests/_core/test_rules.py](), [tests/_core/test_data.py](), [tests/test_algorithms.py]()

## Design Principles

Seaborn's internal architecture is built on several key design principles:

1. **Type-driven visualization**: The system automatically detects data types and chooses appropriate visual representations.

2. **Flexible data input**: The architecture accepts various data formats and normalizes them for consistent processing.

3. **Statistical foundation**: Core statistical methods are built in for data transformation and uncertainty visualization.

4. **Separation of concerns**: Clear separation between data handling, statistical processing, and visual rendering.

5. **Extensibility**: Components are designed to be reusable and composable.

Sources: [seaborn/_core/rules.py](), [tests/_core/test_data.py](), [seaborn/utils.py]()

This architecture enables Seaborn to provide high-level, user-friendly plotting functions while maintaining the flexibility and power needed for sophisticated statistical visualizations.

---

