<!-- source: DeepWiki mcp.deepwiki.com · repo vega/altair · page 4 Visualization Components · fetched 2026-11-19 -->

# Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/user_guide/compound_charts.rst](doc/user_guide/compound_charts.rst)
- [doc/user_guide/configuration.rst](doc/user_guide/configuration.rst)
- [doc/user_guide/customization.rst](doc/user_guide/customization.rst)
- [doc/user_guide/encodings/index.rst](doc/user_guide/encodings/index.rst)
- [doc/user_guide/internals.rst](doc/user_guide/internals.rst)
- [doc/user_guide/marks/geoshape.rst](doc/user_guide/marks/geoshape.rst)
- [doc/user_guide/marks/text.rst](doc/user_guide/marks/text.rst)
- [doc/user_guide/transform/aggregate.rst](doc/user_guide/transform/aggregate.rst)
- [doc/user_guide/transform/bin.rst](doc/user_guide/transform/bin.rst)
- [doc/user_guide/transform/calculate.rst](doc/user_guide/transform/calculate.rst)
- [doc/user_guide/transform/density.rst](doc/user_guide/transform/density.rst)
- [doc/user_guide/transform/flatten.rst](doc/user_guide/transform/flatten.rst)
- [doc/user_guide/transform/fold.rst](doc/user_guide/transform/fold.rst)
- [doc/user_guide/transform/impute.rst](doc/user_guide/transform/impute.rst)
- [doc/user_guide/transform/joinaggregate.rst](doc/user_guide/transform/joinaggregate.rst)
- [doc/user_guide/transform/loess.rst](doc/user_guide/transform/loess.rst)
- [doc/user_guide/transform/pivot.rst](doc/user_guide/transform/pivot.rst)
- [doc/user_guide/transform/stack.rst](doc/user_guide/transform/stack.rst)
- [doc/user_guide/transform/timeunit.rst](doc/user_guide/transform/timeunit.rst)
- [doc/user_guide/transform/window.rst](doc/user_guide/transform/window.rst)
- [tests/examples_arguments_syntax/interactive_column_selection.py](tests/examples_arguments_syntax/interactive_column_selection.py)
- [tests/examples_arguments_syntax/interval_selection_map_quakes.py](tests/examples_arguments_syntax/interval_selection_map_quakes.py)
- [tests/examples_arguments_syntax/selection_zorder.py](tests/examples_arguments_syntax/selection_zorder.py)
- [tests/examples_arguments_syntax/strip_plot_jitter.py](tests/examples_arguments_syntax/strip_plot_jitter.py)
- [tests/examples_methods_syntax/interactive_column_selection.py](tests/examples_methods_syntax/interactive_column_selection.py)
- [tests/examples_methods_syntax/interval_selection_map_quakes.py](tests/examples_methods_syntax/interval_selection_map_quakes.py)
- [tests/examples_methods_syntax/strip_plot_jitter.py](tests/examples_methods_syntax/strip_plot_jitter.py)

</details>



This wiki page documents the building blocks used to construct visualizations in Altair. These components allow you to control how data is presented visually, from individual marks representing data points to the configuration of axes, scales, legends, and other elements that provide context and meaning.

## Chart Component Hierarchy

Altair charts consist of various components that work together to create a complete visualization. Understanding this hierarchy helps in creating and customizing charts effectively.

```mermaid
flowchart TD
    Chart["alt.Chart"]
    
    Data["Data (alt.Data)"]
    Mark["Mark (alt.MarkDef)"]
    Encoding["Encoding (alt.FacetedEncoding)"]
    Config["Configuration (alt.Config)"]
    
    Chart --> Data
    Chart --> Mark
    Chart --> Encoding
    Chart --> Config
    
    Mark --> MarkType["Mark Type (point, bar, line, etc.)"]
    Mark --> MarkProps["Mark Properties (color, size, etc.)"]
    
    Encoding --> Position["Position Channels (x, y)"]
    Encoding --> Appearance["Appearance Channels (color, size, etc.)"]
    
    Position --> Scale1["Scales (alt.Scale)"]
    Appearance --> Scale2["Scales (alt.Scale)"]
    
    Scale1 --> Axis["Axes (alt.Axis)"]
    Scale2 --> Legend["Legends (alt.Legend)"]
    
    Config --> ViewConfig["View Config (alt.ViewConfig)"]
    Config --> AxisConfig["Axis Config (alt.AxisConfig)"]
    Config --> LegendConfig["Legend Config (alt.LegendConfig)"]
    Config --> MarkConfig["Mark Config (alt.MarkConfig)"]
```

Sources: [doc/user_guide/customization.rst:14-121](), [doc/user_guide/configuration.rst:5-27](), [doc/user_guide/internals.rst:77-105]()

## Marks

Marks are the basic visual elements in a chart that represent data points. Each mark type provides a different visual representation and is suitable for different types of data and analysis goals.

### Mark Types

Altair provides two categories of marks:

```mermaid
flowchart TD
    Mark["Marks"]
    
    PrimitiveMark["Primitive Marks"]
    CompositeMark["Composite Marks"]
    
    Mark --> PrimitiveMark
    Mark --> CompositeMark
    
    PrimitiveMark --> MarkPoint["mark_point()"]
    PrimitiveMark --> MarkCircle["mark_circle()"]
    PrimitiveMark --> MarkSquare["mark_square()"]
    PrimitiveMark --> MarkText["mark_text()"]
    PrimitiveMark --> MarkTick["mark_tick()"]
    PrimitiveMark --> MarkBar["mark_bar()"]
    PrimitiveMark --> MarkRect["mark_rect()"]
    PrimitiveMark --> MarkLine["mark_line()"]
    PrimitiveMark --> MarkArea["mark_area()"]
    PrimitiveMark --> MarkTrail["mark_trail()"]
    PrimitiveMark --> MarkRule["mark_rule()"]
    PrimitiveMark --> MarkArc["mark_arc()"]
    PrimitiveMark --> MarkImage["mark_image()"]
    PrimitiveMark --> MarkGeoshape["mark_geoshape()"]
    
    CompositeMark --> MarkBoxplot["mark_boxplot()"]
    CompositeMark --> MarkErrorbar["mark_errorbar()"]
    CompositeMark --> MarkErrorband["mark_errorband()"]
```

#### Primitive Marks
Primitive marks represent basic geometric shapes. For example, `mark_geoshape` represents arbitrary shapes whose geometry is determined by spatial data [doc/user_guide/marks/geoshape.rst:5-7](). `mark_text` represents data points with text labels instead of points [doc/user_guide/marks/text.rst:5-7]().

#### Composite Marks
Composite marks are macros that expand into multiple primitive marks, such as `mark_boxplot`, `mark_errorbar`, and `mark_errorband` [doc/user_guide/configuration.rst:184-190]().

Sources: [doc/user_guide/configuration.rst:170-200](), [doc/user_guide/marks/geoshape.rst:1-12](), [doc/user_guide/marks/text.rst:1-10]()

### Mark Properties

Every mark type can be customized with properties that control its appearance. These properties can be set in three ways:

1.  **Global Config**: Acts as a theme for the whole chart via `configure_*` methods [doc/user_guide/customization.rst:38-48]().
2.  **Local Config**: Set as arguments to the `mark_*` method (e.g., `mark_point(color='red')`) [doc/user_guide/customization.rst:68-75]().
3.  **Encoding**: Mapping a property directly to a value using the `alt.value()` function within `encode()` [doc/user_guide/customization.rst:90-94]().

The precedence order (from lowest to highest) is: **Global Config < Local Config < Encoding** [doc/user_guide/customization.rst:110-113]().

Sources: [doc/user_guide/customization.rst:14-121](), [doc/user_guide/configuration.rst:170-205]()

## Encodings

Encodings map properties of the data to visual properties of the marks. This mapping is primarily handled through the `Chart.encode()` method [doc/user_guide/encodings/index.rst:8-12]().

### Encoding Data Types
Altair recognizes five main data types, which determine how scales and legends are generated [doc/user_guide/encodings/index.rst:115-130]():

| Data Type | Shorthand | Description |
| :--- | :--- | :--- |
| **quantitative** | `Q` | Continuous real-valued quantity |
| **ordinal** | `O` | Discrete ordered quantity |
| **nominal** | `N` | Discrete unordered category |
| **temporal** | `T` | Time or date value |
| **geojson** | `G` | Geographic shape |

For details, see [Marks and Encodings](#4.1).

Sources: [doc/user_guide/encodings/index.rst:115-126](), [doc/user_guide/marks/geoshape.rst:120-126]()

### Channel Options
Encoding channels (like `x`, `y`, `color`) accept options to configure axes, scales, and legends. Altair 5+ prefers a **method-based syntax** for these options (e.g., `alt.X('field').axis(tickMinStep=50)`) over the traditional attribute-based syntax [doc/user_guide/encodings/index.rst:33-53]().

Sources: [doc/user_guide/encodings/index.rst:33-77]()

## Compound Charts

Altair provides compound plot types to create stacked, layered, faceted, and repeated charts [doc/user_guide/compound_charts.rst:7-9]().

| Class | Functional Form | Operator | Reference |
| :--- | :--- | :--- | :--- |
| `LayerChart` | `alt.layer(c1, c2)` | `c1 + c2` | [Compound Charts](#4.2) |
| `HConcatChart` | `alt.hconcat(c1, c2)` | `c1 | c2` | [Compound Charts](#4.2) |
| `VConcatChart` | `alt.vconcat(c1, c2)` | `c1 & c2` | [Compound Charts](#4.2) |

Compound charts like `FacetChart` and `RepeatChart` allow for multi-view visualizations where panels are generated based on data categories or encoding modifications [doc/user_guide/compound_charts.rst:211-215]().

For details, see [Compound Charts](#4.2).

Sources: [doc/user_guide/compound_charts.rst:5-24](), [doc/user_guide/compound_charts.rst:115-120]()

## Geographical Visualization

Geographical visualizations in Altair primarily use the `mark_geoshape` mark type. It supports various data formats, including GeoJSON, TopoJSON, and GeoPandas `GeoDataFrame` [doc/user_guide/marks/geoshape.rst:5-15]().

Key features include:
*   **Projections**: Customizing map projections via the `.project()` method (e.g., `type='albers'`, `type='mercator'`) [doc/user_guide/marks/geoshape.rst:29-37](), [tests/examples_methods_syntax/interval_selection_map_quakes.py:45-45]().
*   **Spatial Encodings**: Mapping geographic coordinates to `longitude` and `latitude` channels [doc/user_guide/marks/geoshape.rst:194-203]().

For details, see [Geographical Visualization](#4.3).

Sources: [doc/user_guide/marks/geoshape.rst:5-37](), [tests/examples_methods_syntax/interval_selection_map_quakes.py:24-46]()

## Configuration and Themes

The appearance of charts can be controlled at a high level using `configure_*()` methods. These act as a "chart theme," setting default styles that can be overridden by local settings [doc/user_guide/configuration.rst:7-12]().

Common configuration methods include:
*   `Chart.configure_axis()`: Default settings for all axes [doc/user_guide/configuration.rst:45-48]().
*   `Chart.configure_legend()`: Customizes appearance of legends [doc/user_guide/configuration.rst:138-139]().
*   `Chart.configure_title()`: Configures font, anchor, and orientation of chart titles [doc/user_guide/configuration.rst:266-267]().

Sources: [doc/user_guide/configuration.rst:5-27](), [doc/user_guide/customization.rst:120-122]()

---

