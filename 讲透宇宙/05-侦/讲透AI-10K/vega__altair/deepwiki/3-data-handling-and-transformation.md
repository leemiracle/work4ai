<!-- source: DeepWiki mcp.deepwiki.com · repo vega/altair · page 3 Data Handling and Transformation · fetched 2026-11-19 -->

# Data Handling and Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/_magics.py](altair/_magics.py)
- [altair/datasets/_data.py](altair/datasets/_data.py)
- [altair/datasets/_metadata/metadata.csv.gz](altair/datasets/_metadata/metadata.csv.gz)
- [altair/datasets/_metadata/metadata.parquet](altair/datasets/_metadata/metadata.parquet)
- [altair/datasets/_typing.py](altair/datasets/_typing.py)
- [altair/utils/_transformed_data.py](altair/utils/_transformed_data.py)
- [altair/utils/_vegafusion_data.py](altair/utils/_vegafusion_data.py)
- [altair/utils/data.py](altair/utils/data.py)
- [altair/vegalite/data.py](altair/vegalite/data.py)
- [doc/case_studies/index.rst](doc/case_studies/index.rst)
- [doc/case_studies/numpy-tooltip-images.rst](doc/case_studies/numpy-tooltip-images.rst)
- [doc/user_guide/data.rst](doc/user_guide/data.rst)
- [doc/user_guide/interactions/bindings_widgets.rst](doc/user_guide/interactions/bindings_widgets.rst)
- [doc/user_guide/interactions/expressions.rst](doc/user_guide/interactions/expressions.rst)
- [doc/user_guide/interactions/index.rst](doc/user_guide/interactions/index.rst)
- [doc/user_guide/interactions/jupyter_chart.rst](doc/user_guide/interactions/jupyter_chart.rst)
- [doc/user_guide/interactions/parameters.rst](doc/user_guide/interactions/parameters.rst)
- [doc/user_guide/marks/index.rst](doc/user_guide/marks/index.rst)
- [doc/user_guide/scale_resolve.rst](doc/user_guide/scale_resolve.rst)
- [doc/user_guide/times_and_dates.rst](doc/user_guide/times_and_dates.rst)
- [tests/examples_arguments_syntax/maps_faceted_species.py](tests/examples_arguments_syntax/maps_faceted_species.py)
- [tests/examples_methods_syntax/maps_faceted_species.py](tests/examples_methods_syntax/maps_faceted_species.py)
- [tests/test_transformed_data.py](tests/test_transformed_data.py)
- [tests/utils/test_data.py](tests/utils/test_data.py)
- [tools/datasets/npm.py](tools/datasets/npm.py)

</details>



This page documents how Altair handles different data sources, transforms them for visualization, and the architecture of the data transformation system. For information about data transformations applied within Vega-Lite (like aggregations, binning, etc.), see [Visualization Components](#4) or [Interactivity and Expressions](#5).

## Overview

Before data can be visualized, it must be processed into a format compatible with Vega-Lite specifications. Altair provides a flexible system for handling various data formats and transforming them appropriately through a plugin-based architecture.

```mermaid
flowchart TD
    subgraph "Natural Language Space (Input)"
        DF["Pandas DataFrame"]
        NDF["Narwhals/Polars/Arrow"]
        DD["Python Dictionary"]
        URL["URL String"]
        GEO["Geo-interface Object"]
    end

    subgraph "Code Entity Space (System)"
        direction TB
        is_data_type["is_data_type()"]
        DTR["DataTransformerRegistry"]
        DTT["DataTransformerType (Callable)"]
        LRows["limit_rows()"]
        ToV["to_values()"]
    end

    subgraph "Vega-Lite Spec (Output)"
        INLINE["'values': [...]"]
        URLREF["'url': '...'"]
    end

    DF & NDF & DD & URL & GEO --> is_data_type
    is_data_type --> DTR
    DTR --> DTT
    DTT --> LRows --> ToV
    ToV --> INLINE
    DTT -- "to_json/to_csv" --> URLREF
```

Sources: [altair/utils/data.py:69-73](), [altair/utils/data.py:91-94](), [altair/utils/data.py:135-137](), [altair/vegalite/data.py:32-41]()

## Supported Data Formats

Altair accepts multiple data formats, primarily tabular in nature [doc/user_guide/data.rst:8-11](). The `DataType` alias defines the union of supported types [altair/utils/data.py:57-59]().

1.  **Pandas DataFrames**: The most common input. Altair uses pandas type information to automatically determine encoding types (e.g., Quantitative, Nominal) [doc/user_guide/data.rst:25-29]().
2.  **Interchange Protocol (Narwhals)**: Supports Polars, PyArrow, and other DataFrames via the `__dataframe__` protocol [doc/user_guide/data.rst:18-19]().
3.  **Dictionaries**: Data provided as a list of records under a `values` key [doc/user_guide/data.rst:46-57]().
4.  **URLs**: Strings pointing to `json` or `csv` files [doc/user_guide/data.rst:21-21]().
5.  **Geo-spatial data**: Objects supporting `__geo_interface__`, such as GeoPandas GeoDataFrames [doc/user_guide/data.rst:22-22]().

Sources: [altair/utils/data.py:52-59](), [doc/user_guide/data.rst:16-24]()

## Data Transformer Registry

The `DataTransformerRegistry` manages how data is converted into a dictionary compatible with the Vega-Lite schema [altair/utils/data.py:79-81](). It inherits from `PluginRegistry` to allow users to swap transformation logic [altair/utils/data.py:94-94]().

```mermaid
classDiagram
    class PluginRegistry {
        +register(name, value)
        +enable(name, **options)
        +get()
    }
    
    class DataTransformerRegistry {
        +consolidate_datasets: bool
        +disable_max_rows()
    }
    
    class DataTransformerType {
        <<Callable>>
        +__call__(data: DataType) R
    }
    
    PluginRegistry <|-- DataTransformerRegistry
    DataTransformerRegistry o-- DataTransformerType : manages
```

For details on the plugin architecture, see [Data Transformer Registry](#3.1).

Sources: [altair/utils/data.py:94-105](), [altair/vegalite/data.py:47-54]()

## Large Dataset Handling

Altair implements a default safety limit of 5,000 rows to prevent browser crashes when embedding large datasets directly into HTML [altair/vegalite/data.py:33-33](). If this limit is exceeded, a `MaxRowsError` is raised [altair/utils/data.py:107-112]().

Strategies for large data include:
*   **Sampling**: Using the `sample()` utility to reduce rows without replacement [altair/utils/data.py:180-185]().
*   **External Files**: Using `to_json` or `to_csv` to store data externally [altair/utils/data.py:214-214]().
*   **VegaFusion**: A specialized transformer that pre-evaluates transforms in Python [altair/utils/_vegafusion_data.py:90-93]().

For detailed strategies, see [Large Dataset Handling](#3.2).

Sources: [altair/utils/data.py:115-128](), [altair/vegalite/data.py:32-44]()

## Built-in Datasets

The `altair.datasets` module provides access to standard Vega example datasets (e.g., `cars`, `iris`, `seattle_weather`) [altair/datasets/_typing.py:22-96](). These datasets support multiple backends, including pandas and polars, and provide metadata such as file size and format [altair/datasets/_typing.py:100-129]().

For a list of available datasets and usage, see [Built-in Datasets](#3.3).

Sources: [altair/datasets/_typing.py:186-198](), [doc/user_guide/data.rst:71-74]()

## Data Transformation Evaluation

Altair provides a utility function `transformed_data()` that allows users to inspect the result of data transformations (like filters or aggregations) defined in the chart before they are rendered [altair/utils/_transformed_data.py:78-83](). This function uses `VegaFusion` internally to execute the Vega-Lite transformation pipeline in the Python environment [altair/utils/_transformed_data.py:101-101]().

```python
import altair as alt
from altair.datasets import data

chart = alt.Chart(data.cars.url).transform_filter(
    alt.datum.Horsepower > 150
).mark_point().encode(x='Weight_in_lbs', y='Acceleration')

# Get the filtered data as a pandas DataFrame
df = chart.transformed_data()
```

Sources: [altair/utils/_transformed_data.py:62-75](), [tests/test_transformed_data.py:91-93]()

## Long-form vs. Wide-form Data

Altair's grammar is optimized for **long-form** data, where each row is a single observation [doc/user_guide/data.rst:133-134](). While wide-form data is common in spreadsheets, it often requires a `transform_fold` operation within Altair to map multiple columns to a single visual encoding [doc/user_guide/scale_resolve.rst:81-85]().

Sources: [doc/user_guide/data.rst:120-131](), [doc/user_guide/data.rst:154-168]()

---

