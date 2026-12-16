<!-- source: DeepWiki mcp.deepwiki.com · repo ludwig-ai/ludwig · page 9 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/data/utils.py](ludwig/data/utils.py)
- [ludwig/schema/__init__.py](ludwig/schema/__init__.py)
- [ludwig/schema/common_fields.py](ludwig/schema/common_fields.py)
- [ludwig/schema/defaults/utils.py](ludwig/schema/defaults/utils.py)
- [ludwig/schema/features/preprocessing/utils.py](ludwig/schema/features/preprocessing/utils.py)
- [ludwig/schema/metadata/__init__.py](ludwig/schema/metadata/__init__.py)
- [ludwig/schema/metadata/configs/combiners.yaml](ludwig/schema/metadata/configs/combiners.yaml)
- [ludwig/schema/metadata/configs/common.yaml](ludwig/schema/metadata/configs/common.yaml)
- [ludwig/schema/metadata/configs/preprocessing.yaml](ludwig/schema/metadata/configs/preprocessing.yaml)
- [ludwig/schema/metadata/parameter_metadata.py](ludwig/schema/metadata/parameter_metadata.py)
- [ludwig/schema/optimizers.py](ludwig/schema/optimizers.py)
- [ludwig/schema/preprocessing.py](ludwig/schema/preprocessing.py)
- [ludwig/schema/split.py](ludwig/schema/split.py)
- [ludwig/schema/utils.py](ludwig/schema/utils.py)
- [ludwig/utils/backward_compatibility.py](ludwig/utils/backward_compatibility.py)
- [ludwig/utils/config_utils.py](ludwig/utils/config_utils.py)
- [ludwig/utils/defaults.py](ludwig/utils/defaults.py)
- [ludwig/utils/version_transformation.py](ludwig/utils/version_transformation.py)
- [tests/ludwig/marshmallow/test_fields_misc.py](tests/ludwig/marshmallow/test_fields_misc.py)
- [tests/ludwig/utils/test_backward_compatibility.py](tests/ludwig/utils/test_backward_compatibility.py)
- [tests/ludwig/utils/test_config_utils.py](tests/ludwig/utils/test_config_utils.py)
- [tests/ludwig/utils/test_defaults.py](tests/ludwig/utils/test_defaults.py)
- [tests/ludwig/utils/test_version_transformation.py](tests/ludwig/utils/test_version_transformation.py)

</details>



The Ludwig Configuration System is a robust, schema-based approach to configuring machine learning models. It provides mechanisms for validating, transforming, and applying default values to user-defined configurations. This page documents how the system works, its components, and how to interact with it.

For information about specific configuration options for different model types or features, see the related pages like [Model Architectures](#5) or [Feature System](#4).

## Key Components

The configuration system consists of several key components that work together:

```mermaid
flowchart TD
    subgraph "User Interface"
        YAML["YAML Config"]
        Dict["Dict Config"]
    end

    subgraph "Configuration System"
        Parser["Config Parser"]
        Validator["Schema Validator"]
        Transformer["Version Transformer"]
        DefaultMerger["Default Value Merger"]
        Registry["Type Registries"]
    end

    subgraph "Model Building"
        ModelConfig["ModelConfig Object"]
        ModelBuilder["Model Builder"]
    end

    YAML --> Parser
    Dict --> Parser
    Parser --> Transformer
    Transformer --> Validator
    Validator --> DefaultMerger
    Registry --> Validator
    DefaultMerger --> ModelConfig
    ModelConfig --> ModelBuilder
```

Sources: [ludwig/schema/utils.py:160-213](), [ludwig/utils/defaults.py:35-98]()

### Schema-based Validation

Ludwig uses a schema-based approach for configuration validation. Configurations are defined as dataclasses that specify the expected structure, types, and default values. The system leverages Python's type annotations and marshmallow for validation.

```mermaid
classDiagram
    class BaseMarshmallowConfig {
        +to_dict()
        +from_dict(dict)
        +get_valid_field_names()
        +get_class_schema()
    }
    
    BaseMarshmallowConfig <|-- ModelConfig
    BaseMarshmallowConfig <|-- PreprocessingConfig
    BaseMarshmallowConfig <|-- FeatureConfig
    BaseMarshmallowConfig <|-- OptimizerConfig
    BaseMarshmallowConfig <|-- TrainerConfig
    
    class ModelConfig {
        +input_features
        +output_features
        +preprocessing
        +combiner
        +trainer
        +model_type
    }
    
    class FeatureConfig {
        +name
        +type
        +preprocessing
        +encoder/decoder
    }
```

Sources: [ludwig/schema/utils.py:159-221]()), [ludwig/schema/preprocessing.py:9-56]()

## Configuration Schemas

All Ludwig configuration schemas inherit from the `BaseMarshmallowConfig` class, which provides common functionality for serialization and validation. These schema classes are defined using the `@ludwig_dataclass` decorator, which is a wrapper around `marshmallow_dataclass.dataclass`.

The schemas define:
- Required and optional parameters
- Type constraints and validation rules
- Default values
- Parameter metadata (descriptions, expected impact, etc.)

```python
@ludwig_dataclass
class PreprocessingConfig(schema_utils.BaseMarshmallowConfig):
    """Global preprocessing config is a dataclass that configures the parameters used for global preprocessing."""

    sample_ratio: float = schema_utils.NonNegativeFloat(
        default=1.0,
        description="The ratio of the dataset to use...",
        parameter_metadata=PREPROCESSING_METADATA["sample_ratio"],
    )
    
    # Other fields...
```

Sources: [ludwig/schema/preprocessing.py:9-56](), [ludwig/schema/utils.py:29-159]()

## Field Types and Validation

Ludwig provides specialized field types that incorporate validation rules and constraints. These are defined in `ludwig/schema/utils.py` and include:

| Field Type | Description | Example |
|------------|-------------|---------|
| `StringOptions` | String with predefined valid options | `["relu", "tanh", "sigmoid"]` |
| `Integer` | Integer number | `num_layers: int = Integer(default=2)` |
| `PositiveInteger` | Integer > 0 | `batch_size: int = PositiveInteger(default=32)` |
| `NonNegativeFloat` | Float >= 0 | `learning_rate: float = NonNegativeFloat(default=0.001)` |
| `Dict` | Dictionary field | `params: dict = Dict(default={})` |
| `List` | List field | `layers: list = List(list_type=int)` |
| `Boolean` | Boolean field | `use_bias: bool = Boolean(default=True)` |

Each field type includes:
- Type validation
- Value constraints
- Default values
- Documentation metadata

Sources: [ludwig/schema/utils.py:303-896](), [ludwig/schema/common_fields.py:10-207]()

## Parameter Metadata

The configuration system includes detailed metadata for parameters, which provides documentation and helps UIs properly render options:

```mermaid
classDiagram
    class ParameterMetadata {
        +short_description: str
        +long_description: str
        +ui_display_name: str
        +default_value_reasoning: str
        +example_value: list
        +related_parameters: list
        +expected_impact: ExpectedImpact
        +suggested_values: Any
        +literature_references: list
        +compute_tier: ComputeTier
    }
    
    class ExpectedImpact {
        <<Enum>>
        UNKNOWN = 0
        LOW = 1
        MEDIUM = 2
        HIGH = 3
    }
    
    class ComputeTier {
        <<Enum>>
        CPU = 0
        GPU_LOW = 1
        GPU_MEDIUM = 2
        GPU_HIGH = 3
    }
    
    ParameterMetadata --> ExpectedImpact
    ParameterMetadata --> ComputeTier
```

Sources: [ludwig/schema/metadata/parameter_metadata.py:12-125](), [ludwig/schema/metadata/__init__.py:1-40](), [ludwig/schema/metadata/configs/preprocessing.yaml:1-172]()

## Default Value System

Ludwig provides comprehensive defaults for all configuration parameters. The default system works in multiple layers:

1. **Field-level defaults**: Each field in a schema has a default value 
2. **Schema-level defaults**: Components like features have type-specific defaults
3. **Global defaults**: Found in the defaults section of the model configuration

Default values are applied during configuration loading, ensuring all required parameters have valid values.

```python
# Example of how defaults are applied in the ModelConfig
config = {
    "input_features": [{"name": "x", "type": "number"}],
    "output_features": [{"name": "y", "type": "number"}]
}

# Loading a config applies defaults
complete_config = ModelConfig.from_dict(config).to_dict()
# Now complete_config contains all default values for preprocessing, trainer, etc.
```

Sources: [ludwig/utils/defaults.py:35-98](), [ludwig/schema/defaults/utils.py:1-62]()

## Backward Compatibility

To handle evolving configuration formats across versions, Ludwig includes a robust backward compatibility system:

```mermaid
flowchart TD
    OldConfig["Old Configuration"]
    VersionCheck["Version Check"]
    TransformRegistry["Transformation Registry"]
    ApplyTransform["Apply Transformations"]
    ValidConfig["Updated Configuration"]
    
    OldConfig --> VersionCheck
    VersionCheck --> TransformRegistry
    TransformRegistry --> ApplyTransform
    ApplyTransform --> ValidConfig
    
    subgraph "Transformation Registry"
        Transform1["v0.4 Transformations"]
        Transform2["v0.5 Transformations"]
        Transform3["v0.6 Transformations"]
        Transform4["v0.7 Transformations"]
    end
```

The system uses a decorator-based registration pattern to define version-specific transformations:

```python
@register_config_transformation("0.5")
def rename_training_to_trainer(config: ModelConfigDict) -> ModelConfigDict:
    if TRAINING in config:
        warnings.warn('Config section "training" renamed to "trainer" and will be removed in v0.6', DeprecationWarning)
        config[TRAINER] = config[TRAINING]
        del config[TRAINING]
    return config
```

When loading a configuration, all transformations for versions newer than the config's version are automatically applied in order.

Sources: [ludwig/utils/backward_compatibility.py:90-109](), [ludwig/utils/version_transformation.py:27-246](), [tests/ludwig/utils/test_version_transformation.py:1-47]()

## Configuration Loading and Rendering

The configuration system supports loading from various formats and rendering complete configurations:

```mermaid
flowchart LR
    YAMLString["YAML String"] --> ConfigLoader["Config Loader"]
    YAMLFile["YAML File"] --> ConfigLoader
    PythonDict["Python Dict"] --> ConfigLoader
    
    ConfigLoader --> VersionUpgrade["Version Upgrade"]
    VersionUpgrade --> SchemaLoad["Schema Loading"]
    SchemaLoad --> DefaultsApply["Apply Defaults"]
    DefaultsApply --> CompleteConfig["Complete Config"]
    
    CompleteConfig --> ConfigRender["Config Renderer"]
    ConfigRender --> OutputYAML["Output YAML"]
```

Users can render a complete configuration using the CLI:

```bash
ludwig render_config -c config.yaml -o rendered_config.yaml
```

This produces a full configuration with all default values filled in, which is useful for understanding available options.

Sources: [ludwig/utils/defaults.py:50-98]()

## Type Registries

Ludwig uses registries to manage different types of components (encoders, decoders, optimizers, etc.). The configuration system ensures that type values correspond to registered components:

```mermaid
classDiagram
    class Registry {
        +register(name, item)
        +get(name)
        +keys()
    }
    
    Registry <|-- FeatureRegistry
    Registry <|-- EncoderRegistry
    Registry <|-- DecoderRegistry
    Registry <|-- OptimizerRegistry
    Registry <|-- SplitRegistry
    
    FeatureRegistry --> EncoderRegistry: uses
    FeatureRegistry --> DecoderRegistry: uses
```

Registries allow for extension of Ludwig with custom components while maintaining schema validation.

Sources: [ludwig/schema/optimizers.py:16-27](), [ludwig/schema/split.py:11-201]()

## Configuration Example

Here's an abbreviated example of a Ludwig configuration:

```yaml
input_features:
  - name: text
    type: text
    encoder:
      type: bert
      pretrained_model_name_or_path: bert-base-uncased
      
output_features:
  - name: class
    type: category
    
trainer:
  batch_size: 32
  learning_rate: 0.001
  epochs: 10
```

When processed through the configuration system, all default values are filled in, validation is performed, and the result is a complete configuration that can be used to build a model.

## Creating Custom Configurations

When extending Ludwig with custom components, you need to define corresponding schema classes. A typical pattern is:

1. Create a dataclass that inherits from `BaseMarshmallowConfig`
2. Define fields with appropriate validation types
3. Register the class with the appropriate registry

For example, defining a custom optimizer:

```python
@register_optimizer(name="custom_optimizer")
@ludwig_dataclass
class CustomOptimizerConfig(BaseOptimizerConfig):
    """Parameters for custom optimization."""

    optimizer_class: ClassVar[torch.optim.Optimizer] = CustomOptimizer
    type: str = schema_utils.ProtectedString("custom_optimizer")
    
    # Custom parameters with validation
    my_param: float = schema_utils.NonNegativeFloat(
        default=0.01,
        description="My custom parameter",
    )
```

This ensures your custom components work seamlessly with the configuration system.

Sources: [ludwig/schema/optimizers.py:66-102](), [ludwig/schema/utils.py:32-43]()

---

