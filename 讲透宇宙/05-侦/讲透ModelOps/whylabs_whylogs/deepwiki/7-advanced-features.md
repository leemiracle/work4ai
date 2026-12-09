<!-- source: DeepWiki mcp.deepwiki.com · repo whylabs/whylogs · page 7 Advanced Features · fetched 2026-11-28 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/experimental/whylogs_UDF_examples.ipynb](python/examples/experimental/whylogs_UDF_examples.ipynb)
- [python/tests/core/test_declarative_schema.py](python/tests/core/test_declarative_schema.py)
- [python/tests/experimental/core/metrics/test_udf_metric.py](python/tests/experimental/core/metrics/test_udf_metric.py)
- [python/tests/experimental/core/test_udf_schema.py](python/tests/experimental/core/test_udf_schema.py)
- [python/whylogs/core/resolvers.py](python/whylogs/core/resolvers.py)
- [python/whylogs/core/schema.py](python/whylogs/core/schema.py)
- [python/whylogs/experimental/core/metrics/udf_metric.py](python/whylogs/experimental/core/metrics/udf_metric.py)
- [python/whylogs/experimental/core/udf_schema.py](python/whylogs/experimental/core/udf_schema.py)

</details>



This page documents the advanced features of whylogs that enable customization and extension beyond the core functionality. Specifically, this covers User-Defined Functions (UDFs) and constraints-based validation. These features allow users to apply custom transformations to data, define specialized metrics, and validate data quality according to custom rules.

For information about core profiling functionality, see [Data Profiling Core](#2). For information about the schema system that configures which metrics apply to which data elements, see [Schema System](#2.3).

## User-Defined Functions (UDFs)

User-Defined Functions (UDFs) enable you to extend whylogs with custom data transformations and metrics. UDFs in whylogs are primarily used to compute new features derived from your input data before profiling, or to compute specialized metrics for specific columns.

```mermaid
flowchart TD
    A["Input Data"] --> B["UDF Schema"]
    B --> |"Apply UDFs"| C["Transformed Data"]
    C --> D["Dataset Profile"]
    
    subgraph "UDF Registration"
        E["register_dataset_udf"] --> H["UDF Registry"]
        F["register_multioutput_udf"] --> H
        G["register_type_udf"] --> H
        I["register_metric_udf"] --> H
    end
    
    H --> B
```

There are four primary types of UDFs in whylogs:

1. **Dataset UDFs** - Generate a new column from one or more input columns
2. **Multioutput UDFs** - Generate multiple output columns from one or more input columns
3. **Type UDFs** - Apply a transformation to all columns of a specified type
4. **Metric UDFs** - Apply a transformation to data and track its output using whylogs metrics

Sources: [python/whylogs/experimental/core/udf_schema.py:1-264](), [python/whylogs/experimental/core/metrics/udf_metric.py:1-100]()

### UDF Schema

The UDF system is built on top of whylogs' schema system through the `UdfSchema` class, which extends `DeclarativeSchema`. This specialized schema adds the ability to apply custom transformations to your data before profiling.

```mermaid
classDiagram
    class DatasetSchema {
        +types: Dict
        +resolvers: Resolver
        +copy()
        +resolve()
        +_run_udfs()
    }
    
    class DeclarativeSchema {
        +resolvers: DeclarativeResolver
        +add_resolver()
        +add_resolver_spec()
    }
    
    class UdfSchema {
        +multicolumn_udfs: List[UdfSpec]
        +type_udfs: Dict
        +drop_columns: Set[str]
        +apply_udfs()
        +_run_udfs_on_row()
        +_run_udfs_on_dataframe()
    }
    
    DatasetSchema <|-- DeclarativeSchema
    DeclarativeSchema <|-- UdfSchema
    
    class UdfSpec {
        +column_names: List[str]
        +column_type: DataType
        +udfs: Dict
        +udf: Callable
        +name: str
        +prefix: str
    }
    
    UdfSchema --> UdfSpec : "contains"
```

To use UDFs, create an instance of `UdfSchema` and register your UDFs with it:

```python
from whylogs.experimental.core.udf_schema import udf_schema, register_dataset_udf

@register_dataset_udf(["column_a", "column_b"])
def my_udf(data):
    # Transform data
    return result

schema = udf_schema()  # Creates schema with all registered UDFs
profile = why.log(dataframe, schema=schema)
```

Sources: [python/whylogs/experimental/core/udf_schema.py:165-258](), [python/whylogs/core/schema.py:26-79]()

### Dataset UDFs

Dataset UDFs take one or more input columns and produce a single new column. They are ideal for feature engineering, such as computing ratios, averages, or any derived feature.

```mermaid
flowchart LR
    A["Input Columns"] --> B["Dataset UDF"]
    B --> C["New Column"]
    
    subgraph "Example"
        D["mass, volume"] --> E["density = mass/volume"]
        E --> F["density column"]
    end
```

Dataset UDFs have the following signature:

```python
def dataset_udf(data: Union[Dict[str, List], pd.DataFrame]) -> Union[List, pd.Series]:
    # Process data and return transformed values
```

The UDF receives either a dictionary of column values (for row-based logging) or a pandas DataFrame containing the requested columns. It should return either a list or a pandas Series with one value for each input row.

Register a dataset UDF using the `@register_dataset_udf` decorator:

```python
@register_dataset_udf(["mass", "volume"])
def density(data):
    if isinstance(data, pd.DataFrame):
        return data["mass"] / data["volume"]
    else:
        return [m/v for m, v in zip(data["mass"], data["volume"])]
```

Sources: [python/whylogs/experimental/core/udf_schema.py:279-345](), [python/tests/experimental/core/test_udf_schema.py:120-128]()

### Multioutput UDFs

Multioutput UDFs are similar to dataset UDFs but produce multiple output columns. They are useful for computing multiple related features simultaneously.

```mermaid
flowchart LR
    A["Input Columns"] --> B["Multioutput UDF"]
    B --> C["New Column 1"]
    B --> D["New Column 2"]
    B --> E["New Column n"]
    
    subgraph "Example"
        F["price"] --> G["normalize(price)"]
        G --> H["price.z_score"]
        G --> I["price.scaled"]
    end
```

Multioutput UDFs have the following signature:

```python
def multioutput_udf(data: Union[Dict[str, List], pd.DataFrame]) -> Union[Dict[str, List], pd.DataFrame]:
    # Process data and return dictionary or DataFrame with new columns
```

Register a multioutput UDF using the `@register_multioutput_udf` decorator:

```python
@register_multioutput_udf(["x"])
def powers(data):
    if isinstance(data, pd.DataFrame):
        result = pd.DataFrame()
        result["square"] = data["x"] ** 2
        result["cube"] = data["x"] ** 3
        return result
    else:
        return {
            "square": [x**2 for x in data["x"]],
            "cube": [x**3 for x in data["x"]]
        }
```

The output columns will be prefixed with the UDF name, so the above would create columns named `powers.square` and `powers.cube`.

Sources: [python/whylogs/experimental/core/udf_schema.py:279-317](), [python/tests/experimental/core/test_udf_schema.py:58-79]()

### Type UDFs

Type UDFs are applied to all columns of a specified data type. They are useful for applying consistent transformations to columns based on their type, such as standardizing strings or scaling numeric values.

```mermaid
flowchart TB
    A["Column Type"] --> B["Type UDF"]
    C["Column 1\n(matching type)"] --> B
    D["Column 2\n(matching type)"] --> B
    E["Column n\n(matching type)"] --> B
    
    B --> F["New Column 1"]
    B --> G["New Column 2"]
    B --> H["New Column n"]
    
    subgraph "Example"
        I["Fractional Type"] --> J["square()"]
        K["price (float)"] --> J
        L["weight (float)"] --> J
        
        J --> M["price.square"]
        J --> N["weight.square"]
    end
```

Type UDFs have the following signature:

```python
def type_udf(data: Union[List, pd.Series]) -> Union[List, pd.Series]:
    # Process the single column's data and return transformed values
```

Register a type UDF using the `@register_type_udf` decorator:

```python
from whylogs.core.datatypes import Fractional

@register_type_udf(Fractional)
def square(data):
    return [x * x for x in data]
```

This UDF will be applied to all columns with the `Fractional` data type, generating a new column for each input column with the suffix `.square`.

Sources: [python/whylogs/experimental/core/udf_schema.py:379-417](), [python/tests/experimental/core/test_udf_schema.py:530-557]()

### Metric UDFs

Metric UDFs don't create new columns but instead attach custom metrics to existing columns. This allows tracking specialized statistics about your data without altering the dataset structure.

```mermaid
flowchart TD
    A["Column"] --> B["UdfMetric"]
    B --> |"Apply UDF"| C["UDF Output"]
    C --> D["Metrics for UDF Output"]
    
    subgraph "UdfMetric Structure"
        E["UdfMetric"] --> F["Submetric 1"]
        E --> G["Submetric 2"]
        E --> H["Submetric n"]
        
        F --> I["Standard Metrics"]
        G --> J["Standard Metrics"]
        H --> K["Standard Metrics"]
    end
```

Metric UDFs have a simple signature:

```python
def metric_udf(value: Any) -> Any:
    # Transform a single value and return the result
```

Register a metric UDF using the `@register_metric_udf` decorator:

```python
from whylogs.experimental.core.metrics.udf_metric import register_metric_udf
from whylogs.core.datatypes import String

@register_metric_udf(col_type=String)
def upper(value):
    return value.upper()
```

The metrics for the transformed values will appear in the profile under the namespace `udf/[udf_name]`.

Sources: [python/whylogs/experimental/core/metrics/udf_metric.py:126-215](), [python/whylogs/experimental/core/metrics/udf_metric.py:251-315]()

### UDF Registration and Schema Configuration

UDFs are typically registered using decorators, which store the UDF information in a registry. When you create a UDF schema, it collects all the registered UDFs and applies them during profiling.

```mermaid
sequenceDiagram
    participant App as Application
    participant Decorator as UDF Decorator
    participant Registry as UDF Registry
    participant Schema as UdfSchema
    participant Profile as DatasetProfile
    
    App->>Decorator: @register_dataset_udf
    Decorator->>Registry: Store UDF information
    
    App->>Schema: udf_schema()
    Schema->>Registry: Get registered UDFs
    Registry-->>Schema: UDF specifications
    
    App->>Profile: why.log(data, schema)
    Profile->>Schema: Apply UDFs to data
    Schema-->>Profile: Transformed data
    Profile->>Profile: Generate profile with UDF results
```

The UDF schema creation function accepts various parameters to customize behavior:

```python
schema = udf_schema(
    other_udf_specs=[],           # Additional UdfSpec objects
    resolvers=[],                  # Additional resolver specifications
    schema_name="my_schema",       # Custom schema name
    include_default_schema=True,   # Include globally registered UDFs
    drop_columns={"col_to_drop"}   # Columns to exclude from profile
)
```

UDFs can be organized into named schemas, allowing you to manage collections of related UDFs:

```python
@register_dataset_udf(["col1"], schema_name="text_processing")
def word_count(data):
    # ...

@register_dataset_udf(["col2"], schema_name="text_processing")
def sentiment(data):
    # ...

# Create schema with only text processing UDFs
schema = udf_schema(schema_name="text_processing", include_default_schema=False)
```

Sources: [python/whylogs/experimental/core/udf_schema.py:458-497](), [python/tests/experimental/core/test_udf_schema.py:458-513]()

## Constraints and Validation

whylogs supports defining constraints on your data to validate that it meets expected quality standards. This is implemented through condition validators that check custom conditions and can trigger actions when conditions fail.

```mermaid
flowchart TD
    A["Data"] --> B["Validator"]
    B --> C{"Condition Check"}
    C -->|"Pass"| D["Continue"]
    C -->|"Fail"| E["Execute Actions"]
    
    subgraph "Validator Components"
        F["Condition"] --> |"applies to"| G["Column(s)"]
        F --> |"triggers"| H["Action(s)"]
    end
```

### Condition Validators

Condition validators are defined using the `@condition_validator` decorator, which associates a condition function with one or more columns and action functions.

```python
@condition_validator(["column_name"], condition_name="condition_id", actions=[action_function])
def my_condition(value):
    # Return True if value meets condition, False otherwise
    return value > 0
```

When a value fails the condition, the associated actions are triggered. Actions receive information about the failing value and condition:

```python
def my_action(validator_name, condition_name, value, column_id=None):
    print(f"Validation failed: {condition_name} for value {value}")
    # Take appropriate action (logging, alerting, etc.)
```

Sources: [python/tests/experimental/core/test_udf_schema.py:142-187]()

### Combining UDFs and Validators

UDFs and validators can be combined to create powerful data quality checks on derived features:

```python
from whylogs.experimental.core.validators import condition_validator

@register_dataset_udf(["revenue", "cost"])
def profit_margin(data):
    return [(r - c) / r for r, c in zip(data["revenue"], data["cost"])]

@condition_validator(["profit_margin"], condition_name="healthy_margin", actions=[alert_team])
def margin_check(value):
    return value >= 0.15  # Ensure margin is at least 15%
```

This setup will compute the profit margin for each row and then validate that it meets the minimum threshold, triggering alerts for any violations.

Sources: [python/tests/experimental/core/test_udf_schema.py:142-176]()

## Declarative Schema System

The declarative schema system provides a flexible way to customize which metrics are tracked for different columns in your dataset. It's built on the concept of resolvers that map column names and types to metrics.

```mermaid
flowchart TD
    A["Input Data"] --> B["DeclarativeSchema"]
    B --> C["ResolverSpecs"]
    C --> |"Match columns"| D["Matched Columns"]
    D --> E["Apply Metrics"]
    
    subgraph "ResolverSpec Components"
        F["Column Name (optional)"]
        G["Column Type (optional)"]
        H["Metrics List"]
        I["Exclude Flag"]
    end
    
    F --> C
    G --> C
    H --> C
    I --> C
```

### Creating a Declarative Schema

A `DeclarativeSchema` is created with a list of `ResolverSpec` objects, each specifying which metrics to apply to matching columns:

```python
from whylogs.core.schema import DeclarativeSchema
from whylogs.core.resolvers import ResolverSpec, MetricSpec
from whylogs.core.metrics import StandardMetric

schema = DeclarativeSchema([
    ResolverSpec(
        column_name="numeric_col",
        metrics=[
            MetricSpec(StandardMetric.distribution.value),
            MetricSpec(StandardMetric.ints.value)
        ]
    ),
    ResolverSpec(
        column_type=String,
        metrics=[
            MetricSpec(StandardMetric.frequent_items.value),
            MetricSpec(StandardMetric.cardinality.value)
        ]
    )
])
```

This schema will track distribution and integer metrics for the column "numeric_col", and frequent items and cardinality for all string columns.

Sources: [python/whylogs/core/schema.py:215-293](), [python/whylogs/core/resolvers.py:96-137]()

### Anti-Resolvers for Excluding Metrics

You can use anti-resolvers to exclude specific metrics from matching columns:

```python
schema = DeclarativeSchema([
    # Standard resolvers (include all standard metrics)
    *STANDARD_RESOLVER,
    # Anti-resolver to exclude frequent items from string columns
    ResolverSpec(
        column_type=String,
        metrics=[MetricSpec(StandardMetric.frequent_items.value)],
        exclude=True
    )
])
```

This schema will apply all standard metrics to columns based on their types, but will exclude the frequent items metric from string columns, which can be useful for columns with high cardinality.

Sources: [python/whylogs/core/resolvers.py:143-166](), [python/tests/core/test_declarative_schema.py:327-348]()

## Integration Between UDFs and Declarative Schema

UDFs and the declarative schema system work together to provide a powerful framework for custom data profiling:

```mermaid
flowchart TD
    A["Input Data"] --> B["UdfSchema"]
    B --> C["Apply UDFs"]
    C --> D["Transformed Data"]
    D --> E["Declarative Resolution"]
    E --> F["Apply Metrics"]
    F --> G["Dataset Profile"]
    
    subgraph "Schema Configuration"
        H["UDF Registration"]
        I["Resolver Specs"]
        J["Metric Specs"]
        
        H --> B
        I --> E
        J --> F
    end
```

When using `udf_schema()`, you can pass resolver specifications to customize which metrics are tracked for both the original columns and the columns generated by UDFs:

```python
from whylogs.experimental.core.udf_schema import udf_schema, register_dataset_udf
from whylogs.core.resolvers import ResolverSpec, MetricSpec
from whylogs.core.metrics import StandardMetric

@register_dataset_udf(["text"])
def text_length(data):
    return [len(t) for t in data["text"]]

# Only track distribution metrics for numeric columns, including UDF output
schema = udf_schema(
    resolvers=[
        ResolverSpec(
            column_type=Integral,
            metrics=[
                MetricSpec(StandardMetric.distribution.value)
            ]
        )
    ]
)
```

This setup will apply the text_length UDF to create a new column, then apply only distribution metrics to all numeric columns, including the newly created length column.

Sources: [python/whylogs/experimental/core/udf_schema.py:458-497](), [python/tests/experimental/core/test_udf_schema.py:270-344]()

## Best Practices

When working with advanced features in whylogs, consider the following best practices:

1. **Organize UDFs by domain**: Use the `schema_name` parameter to group related UDFs together.
2. **Consider performance**: UDFs are executed for every row of data, so keep them efficient.
3. **Handle errors gracefully**: UDFs should handle edge cases and missing values to prevent pipeline failures.
4. **Leverage type UDFs for consistency**: Use type UDFs for transformations that should apply to all columns of a certain type.
5. **Combine UDFs with validators**: Use UDFs to derive features and validators to ensure they meet quality standards.
6. **Drop intermediate columns when needed**: Use the `drop_columns` parameter to exclude temporary columns from the final profile.

```python
# Example of organizing UDFs by domain and handling errors
@register_dataset_udf(["text"], schema_name="text_processing")
def word_count(data):
    try:
        if isinstance(data, pd.DataFrame):
            return data["text"].str.split().str.len()
        else:
            return [len(t.split()) if isinstance(t, str) else 0 for t in data["text"]]
    except Exception:
        # Return appropriate fallback value
        return [0] * (len(data["text"]) if isinstance(data, pd.DataFrame) else 1)
```

Sources: [python/tests/experimental/core/test_udf_schema.py:350-395]()

## Summary

The advanced features in whylogs, including UDFs and constraints-based validation, provide powerful capabilities for customizing the profiling process:

- **User-Defined Functions** allow transformation and derivation of features before profiling
- **Declarative Schemas** provide fine-grained control over which metrics are tracked for each column
- **Constraint Validation** enables quality checks with custom actions for violations

These features can be combined to create sophisticated data quality monitoring systems tailored to specific domains and requirements.

---

