<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-core · page 7 Serialization · fetched 2026-11-25 -->

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/pydantic_core/__init__.py](python/pydantic_core/__init__.py)
- [python/pydantic_core/_pydantic_core.pyi](python/pydantic_core/_pydantic_core.pyi)
- [python/pydantic_core/core_schema.py](python/pydantic_core/core_schema.py)
- [src/serializers/config.rs](src/serializers/config.rs)
- [src/serializers/extra.rs](src/serializers/extra.rs)
- [src/serializers/infer.rs](src/serializers/infer.rs)
- [src/serializers/mod.rs](src/serializers/mod.rs)

</details>



The serialization system in pydantic-core enables converting Python objects into different formats, primarily Python objects (potentially transformed) and JSON. This system is implemented in Rust for performance but exposed through a Python API.

## Overview

The serialization system is distinct from but complementary to the validation system described in [Validation Flow](#2.3). While validation ensures data conforms to a schema, serialization transforms data according to specified rules.

### Architecture Overview

```mermaid
flowchart TD
    subgraph "Python Interface"
        SchemaSerializer["SchemaSerializer class"]
        SerSchema["SerSchema types"]
        CoreConfig["CoreConfig class"]
    end
    
    subgraph "Rust Implementation"
        CombinedSerializer["CombinedSerializer struct"]
        ObTypeLookup["ObTypeLookup struct"]
        InferFunctions["infer_to_python/infer_serialize functions"]
    end
    
    subgraph "Data Flow"
        Input["Input Value"]
        Output["Serialized Output"]
    end
    
    SchemaSerializer --> CombinedSerializer : "contains"
    SerSchema --> CombinedSerializer : "configures"
    CoreConfig --> CombinedSerializer : "configures"
    
    Input --> SchemaSerializer : "to_python()/to_json()"
    SchemaSerializer --> Output
    
    CombinedSerializer --> ObTypeLookup : "uses"
    CombinedSerializer --> InferFunctions : "calls"
```

Sources: [python/pydantic_core/__init__.py:17-23](), [python/pydantic_core/_pydantic_core.pyi:282-387]()

## SchemaSerializer

`SchemaSerializer` is the primary class for serialization operations. It's created with a schema that defines how data should be serialized and optional configuration parameters.

```mermaid
classDiagram
    class SchemaSerializer {
        +CombinedSerializer serializer
        +to_python(value, mode, include, exclude, by_alias, exclude_unset, exclude_defaults, exclude_none, round_trip, warnings, fallback, serialize_as_any, context)
        +to_json(value, indent, include, exclude, by_alias, exclude_unset, exclude_defaults, exclude_none, round_trip, warnings, fallback, serialize_as_any, context)
    }
    
    class CoreSchema {
        <<interface>>
        +type: str
        +serialization: SerSchema
    }
    
    class CoreConfig {
        +ser_json_timedelta: str
        +ser_json_bytes: str
        +ser_json_inf_nan: str
    }
    
    SchemaSerializer --> CoreSchema : "created from"
    SchemaSerializer --> CoreConfig : "configured by"
```

Sources: [python/pydantic_core/_pydantic_core.pyi:282-387]()

### Main Methods

- `to_python(value, *, mode=None, include=None, exclude=None, by_alias=None, exclude_unset=False, exclude_defaults=False, exclude_none=False, round_trip=False, warnings=True, fallback=None, serialize_as_any=False, context=None)`: Serializes to a Python object
- `to_json(value, *, indent=None, include=None, exclude=None, by_alias=None, exclude_unset=False, exclude_defaults=False, exclude_none=False, round_trip=False, warnings=True, fallback=None, serialize_as_any=False, context=None)`: Serializes directly to JSON bytes

Sources: [python/pydantic_core/_pydantic_core.pyi:297-387]()

### Standalone Functions

The module also provides standalone functions for common serialization operations:

- `to_json(value, *, indent=None, include=None, exclude=None, by_alias=True, exclude_none=False, round_trip=False, timedelta_mode='iso8601', bytes_mode='utf8', inf_nan_mode='constants', serialize_unknown=False, fallback=None, serialize_as_any=False, context=None)`: Serialize directly to JSON bytes
- `to_jsonable_python(value, *, include=None, exclude=None, by_alias=True, exclude_none=False, round_trip=False, timedelta_mode='iso8601', bytes_mode='utf8', inf_nan_mode='constants', serialize_unknown=False, fallback=None, serialize_as_any=False, context=None)`: Serialize to JSON-compatible Python objects

Sources: [python/pydantic_core/_pydantic_core.pyi:389-517]()

## Serialization Schemas

The `SerSchema` types define how values should be serialized. These are created using helper functions in `core_schema.py`.

```mermaid
classDiagram
    class SerSchema {
        <<interface>>
    }
    
    class SimpleSerSchema {
        +type: ExpectedSerializationType
    }
    
    class PlainSerializerFunctionSerSchema {
        +type: "function-plain"
        +function: SerializerFunction
        +is_field_serializer: bool
        +info_arg: bool
        +return_schema: CoreSchema
        +when_used: WhenUsed
    }
    
    class WrapSerializerFunctionSerSchema {
        +type: "function-wrap"
        +function: WrapSerializerFunction
        +is_field_serializer: bool
        +info_arg: bool
        +schema: CoreSchema
        +return_schema: CoreSchema
        +when_used: WhenUsed
    }
    
    class FormatSerSchema {
        +type: "format"
        +formatting_string: str
        +when_used: WhenUsed
    }
    
    class ToStringSerSchema {
        +type: "to-string"
        +when_used: WhenUsed
    }
    
    class ModelSerSchema {
        +type: "model"
        +cls: type
        +schema: CoreSchema
    }
    
    SerSchema <|-- SimpleSerSchema : "type"
    SerSchema <|-- PlainSerializerFunctionSerSchema : "function-plain"
    SerSchema <|-- WrapSerializerFunctionSerSchema : "function-wrap" 
    SerSchema <|-- FormatSerSchema : "format"
    SerSchema <|-- ToStringSerSchema : "to-string"
    SerSchema <|-- ModelSerSchema : "model"
```

Sources: [python/pydantic_core/core_schema.py:226-435]()

### Schema Types and Creation Functions

1. **Simple Serialization Schema**:
   ```python
   simple_ser_schema(type: ExpectedSerializationType) -> SimpleSerSchema
   ```

2. **Function-Based Serialization Schemas**:
   ```python
   plain_serializer_function_ser_schema(
       function: SerializerFunction,
       *,
       is_field_serializer: bool = None,
       info_arg: bool = None,
       return_schema: CoreSchema = None,
       when_used: WhenUsed = 'always',
   ) -> PlainSerializerFunctionSerSchema
   
   wrap_serializer_function_ser_schema(
       function: WrapSerializerFunction,
       *,
       is_field_serializer: bool = None,
       info_arg: bool = None,
       schema: CoreSchema = None,
       return_schema: CoreSchema = None,
       when_used: WhenUsed = 'always',
   ) -> WrapSerializerFunctionSerSchema
   ```

3. **Format-Based Serialization Schema**:
   ```python
   format_ser_schema(
       formatting_string: str,
       *,
       when_used: WhenUsed = 'json-unless-none',
   ) -> FormatSerSchema
   ```

4. **To-String Serialization Schema**:
   ```python
   to_string_ser_schema(
       *,
       when_used: WhenUsed = 'json-unless-none',
   ) -> ToStringSerSchema
   ```

5. **Model Serialization Schema**:
   ```python
   model_ser_schema(
       cls: type[Any],
       schema: CoreSchema,
   ) -> ModelSerSchema
   ```

Sources: [python/pydantic_core/core_schema.py:230-425]()

## Serialization Process

The serialization process involves determining the type of the input value, applying schema rules, and transforming the value to the desired format.

```mermaid
flowchart TD
    A["Input Value"] --> B["SchemaSerializer.to_python/to_json"]
    B --> C["SerSystem"]
    C --> D["ObTypeLookup.get_type()"]
    D --> E["infer_to_python/infer_serialize"]
    E --> F["Type-Specific Serialization"]
    F --> G["Apply Filters (include/exclude)"]
    G --> H["Return Serialized Value"]
```

Sources: [src/serializers/infer.rs:27-34](), [src/serializers/infer.rs:324-346]()

### Type Detection with ObType

The system determines the type of the input value using `ObTypeLookup`, which maps Python types to an internal `ObType` enum:

```mermaid
classDiagram
    class ObTypeLookup {
        +get_type(value: &PyAny) -> ObType
        +lookup_by_ob_type(op_value: Option<&PyAny>, py_type: &PyType) -> ObType
        +fallback_isinstance(value: &PyAny) -> ObType
    }
    
    class ObType {
        <<enum>>
        None
        Int
        IntSubclass
        Bool
        Float
        FloatSubclass
        Decimal
        Str
        StrSubclass
        Bytes
        Bytearray
        List
        Tuple
        Set
        Frozenset
        Dict
        Datetime
        Date
        Time
        Timedelta
        Url
        MultiHostUrl
        PydanticSerializable
        Dataclass
        Enum
        Generator
        Path
        Pattern
        Uuid
        Unknown
        Complex
    }
    
    ObTypeLookup --> ObType : "returns"
```

Sources: [src/serializers/ob_type.rs:14-340](), [src/serializers/ob_type.rs:372-420]()

## SerializationInfo Protocol

During serialization, context and options are provided through the `SerializationInfo` protocol:

```mermaid
classDiagram
    class SerializationInfo {
        <<protocol>>
        +include: IncExCall
        +exclude: IncExCall
        +context: Any | None
        +mode: str
        +by_alias: bool
        +exclude_unset: bool
        +exclude_defaults: bool
        +exclude_none: bool
        +serialize_as_any: bool
        +round_trip: bool
        +mode_is_json() -> bool
    }
    
    class FieldSerializationInfo {
        <<protocol>>
        +field_name: str
    }
    
    SerializationInfo <|-- FieldSerializationInfo
```

Sources: [python/pydantic_core/core_schema.py:122-164]()

## Customizing Serialization

### Function-Based Serializers

Custom serialization can be implemented through function-based serializers:

#### Plain Serializer Functions

These directly transform a value:

```python
def to_uppercase(value):
    return value.upper()

# Schema with custom serializer
schema = core_schema.str_schema(
    serialization=core_schema.plain_serializer_function_ser_schema(to_uppercase)
)
```

#### Wrap Serializer Functions

These work with an inner serializer:

```python
def append_xyz(value, serializer):
    inner_value = serializer(value)  # Call inner serializer
    return f"{inner_value}_xyz"

# Schema with wrap serializer
schema = core_schema.str_schema(
    serialization=core_schema.wrap_serializer_function_ser_schema(append_xyz)
)
```

Sources: [python/pydantic_core/core_schema.py:247-369]()

### Serialization Configuration

Configuration options in `CoreConfig` control how special values are serialized:

| Option | Description | Possible Values |
|--------|-------------|----------------|
| `ser_json_timedelta` | Timedelta serialization format | 'iso8601', 'float' |
| `ser_json_bytes` | Bytes serialization format | 'utf8', 'base64', 'hex' |
| `ser_json_inf_nan` | Infinity/NaN serialization | 'null', 'constants', 'strings' |

Example:

```python
from pydantic_core import SchemaSerializer, core_schema

# Create a serializer with custom configuration
serializer = SchemaSerializer(
    core_schema.any_schema(),
    core_schema.CoreConfig(
        ser_json_bytes='base64',
        ser_json_timedelta='float',
        ser_json_inf_nan='strings'
    )
)
```

Sources: [python/pydantic_core/core_schema.py:43-116]()

## Serialization Control Parameters

The `to_python()` and `to_json()` methods accept parameters to control serialization:

| Parameter | Description |
|-----------|-------------|
| `include` | Fields to include in the output |
| `exclude` | Fields to exclude from the output |
| `by_alias` | Whether to use field aliases |
| `exclude_unset` | Whether to exclude unset fields |
| `exclude_defaults` | Whether to exclude fields with default values |
| `exclude_none` | Whether to exclude None values |
| `round_trip` | Enable serialization and validation round-trip support |
| `warnings` | How to handle invalid fields ('none', 'warn', 'error') |
| `fallback` | Function to call for unknown types |
| `serialize_as_any` | Whether to use duck-typing serialization |
| `context` | Context data passed to serializer functions |

Sources: [python/pydantic_core/_pydantic_core.pyi:297-387]()

## Examples

### Basic Serialization

```python
from pydantic_core import SchemaSerializer, core_schema

serializer = SchemaSerializer(core_schema.any_schema())

# Python serialization
result = serializer.to_python({'a': 1, 'b': 'hello'})
# Result: {'a': 1, 'b': 'hello'}

# JSON serialization
json_result = serializer.to_json({'a': 1, 'b': 'hello'})
# Result: b'{"a":1,"b":"hello"}'
```

### Serialization with Include/Exclude

```python
from pydantic_core import SchemaSerializer, core_schema

serializer = SchemaSerializer(core_schema.any_schema())

# Include only certain fields
result = serializer.to_python({'a': 1, 'b': 2, 'c': 3}, include={'a', 'c'})
# Result: {'a': 1, 'c': 3}

# Exclude certain fields
result = serializer.to_python({'a': 1, 'b': 2, 'c': 3}, exclude={'b'})
# Result: {'a': 1, 'c': 3}
```

### Handling Special Types

```python
from datetime import datetime, timedelta
from pydantic_core import SchemaSerializer, core_schema

serializer = SchemaSerializer(core_schema.any_schema())

# Datetime serialization
dt = datetime(2022, 1, 1, 12, 0, 0)
json_dt = serializer.to_json(dt)  # b'"2022-01-01T12:00:00"'

# Timedelta serialization (ISO 8601 by default)
td = timedelta(hours=2)
json_td = serializer.to_json(td)  # b'"PT2H"'

# Custom timedelta serialization (float)
serializer_float_td = SchemaSerializer(
    core_schema.any_schema(),
    core_schema.CoreConfig(ser_json_timedelta='float')
)
json_td_float = serializer_float_td.to_json(td)  # b'7200.0'
```

Sources: [tests/serializers/test_any.py:87-197]()

---

