<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-extra-types · page 3 Geographic and Location Types · fetched 2026-11-25 -->

# Geographic and Location Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/s3.py](pydantic_extra_types/s3.py)
- [tests/test_coordinate.py](tests/test_coordinate.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_s3.py](tests/test_s3.py)

</details>



This document describes the geographic and location validation types provided by pydantic-extra-types. These types enable validation of latitude, longitude, coordinate pairs, and timezone names in Pydantic models with automatic bounds checking, format conversion, and JSON schema generation.

For temporal types and timezone-aware datetime handling, see [Temporal Types](#2). For network infrastructure types, see [Network and Infrastructure Types](#5).

## Type Overview

The geographic types module provides four primary types for validating location-related data:

| Type | Purpose | Valid Range | Input Formats |
|------|---------|-------------|---------------|
| `Latitude` | Single latitude value | -90.0 to 90.0 | `float`, `Decimal`, `str` |
| `Longitude` | Single longitude value | -180.0 to 180.0 | `float`, `Decimal`, `str` |
| `Coordinate` | Latitude/longitude pair | Combined bounds | `tuple`, `str`, `dict`, `Coordinate` object |
| `TimeZoneName` | IANA timezone identifier | IANA timezone database | `str` from enumerated list |

**Sources:** [tests/test_json_schema.py:11-28](), [tests/test_coordinate.py:9-22]()

## Architecture and Type Relationships

```mermaid
graph TB
    subgraph "User Models"
        UserModel["BaseModel with<br/>Geographic Fields"]
    end
    
    subgraph "pydantic_extra_types.coordinate"
        Latitude["Latitude<br/>Type Alias<br/>Annotated[...]"]
        Longitude["Longitude<br/>Type Alias<br/>Annotated[...]"]
        Coordinate["Coordinate<br/>Class<br/>lat/long fields"]
    end
    
    subgraph "pydantic_extra_types.timezone_name"
        TimeZoneName["TimeZoneName<br/>IANA Timezone<br/>Validator"]
    end
    
    subgraph "Validation Layer"
        LatValidator["Latitude Validator<br/>ge=-90, le=90"]
        LongValidator["Longitude Validator<br/>ge=-180, le=180"]
        CoordValidator["Coordinate Validator<br/>Multiple Input<br/>Formats"]
        TZValidator["TimeZone Validator<br/>allowed_values_list"]
    end
    
    subgraph "Pydantic Core"
        CoreSchema["core_schema<br/>Validation Rules"]
        JSONSchema["JSON Schema<br/>Generation"]
    end
    
    UserModel --> Latitude
    UserModel --> Longitude
    UserModel --> Coordinate
    UserModel --> TimeZoneName
    
    Latitude --> LatValidator
    Longitude --> LongValidator
    Coordinate --> CoordValidator
    Coordinate --> Latitude
    Coordinate --> Longitude
    TimeZoneName --> TZValidator
    
    LatValidator --> CoreSchema
    LongValidator --> CoreSchema
    CoordValidator --> CoreSchema
    TZValidator --> CoreSchema
    
    CoreSchema --> JSONSchema
    
    JSONSchema --> UserModel
```

**Sources:** [tests/test_coordinate.py:12-22](), [tests/test_json_schema.py:11-28](), [tests/test_json_schema.py:153-185]()

## Latitude Type

The `Latitude` type validates single latitude values with automatic bounds checking. It enforces the geographic constraint that latitude values must fall between -90.0 (South Pole) and 90.0 (North Pole).

### Validation Rules

The type accepts numeric inputs (float, Decimal) and string representations. Validation fails if the value is outside the valid range:

| Constraint | Value | Description |
|------------|-------|-------------|
| Minimum | -90.0 | South Pole |
| Maximum | 90.0 | North Pole |
| Type | `number` or `string` | JSON schema accepts both |

**Sources:** [tests/test_coordinate.py:103-128](), [tests/test_json_schema.py:153-168]()

### Input Format Support

```mermaid
graph LR
    subgraph "Input Types"
        FloatInput["float<br/>20.0"]
        DecimalInput["Decimal<br/>Decimal('20.0')"]
        StringInput["str<br/>'20.0'"]
    end
    
    subgraph "Validation"
        Bounds["Bounds Check<br/>-90 ≤ value ≤ 90"]
    end
    
    subgraph "Output"
        LatValue["Validated<br/>Latitude Value"]
    end
    
    FloatInput --> Bounds
    DecimalInput --> Bounds
    StringInput --> Bounds
    
    Bounds --> LatValue
```

**Sources:** [tests/test_coordinate.py:103-128]()

### JSON Schema Representation

The `Latitude` type generates a JSON schema with bounds validation using `anyOf` to support both numeric and string inputs:

```
{
  "anyOf": [
    {"maximum": 90.0, "minimum": -90.0, "type": "number"},
    {"type": "string"}
  ],
  "title": "X"
}
```

This schema allows API clients to send either numeric or string-encoded latitude values while enforcing range constraints on numeric inputs.

**Sources:** [tests/test_json_schema.py:153-168](), [tests/test_coordinate.py:214-271]()

## Longitude Type

The `Longitude` type validates single longitude values with bounds checking for the geographic constraint that longitude values must fall between -180.0 (International Date Line, west) and 180.0 (International Date Line, east).

### Validation Rules

| Constraint | Value | Description |
|------------|-------|-------------|
| Minimum | -180.0 | 180° West |
| Maximum | 180.0 | 180° East |
| Type | `number` or `string` | Supports both formats |

Values outside this range trigger validation errors. The type accepts the same input formats as `Latitude`: float, Decimal, and string representations.

**Sources:** [tests/test_coordinate.py:131-160](), [tests/test_json_schema.py:169-185]()

### JSON Schema Representation

The JSON schema for `Longitude` follows the same pattern as `Latitude` but with longitude-specific bounds:

```
{
  "anyOf": [
    {"maximum": 180.0, "minimum": -180.0, "type": "number"},
    {"type": "string"}
  ],
  "title": "X"
}
```

**Sources:** [tests/test_json_schema.py:169-185]()

## Coordinate Type

The `Coordinate` type is a composite type that combines latitude and longitude into a single validated object. It supports multiple input formats for convenience and provides structured access to both components.

### Input Format Matrix

The `Coordinate` type implements flexible input parsing to support various data sources:

| Input Format | Example | Parsed To |
|--------------|---------|-----------|
| Tuple (numeric) | `(20.0, 10.0)` | `Coordinate(latitude=20.0, longitude=10.0)` |
| Tuple (mixed) | `('20.0', 10.0)` | `Coordinate(latitude=20.0, longitude=10.0)` |
| String (comma-separated) | `'45.678, -123.456'` | `Coordinate(latitude=45.678, longitude=-123.456)` |
| Coordinate object | `Coordinate(20.0, 10.0)` | `Coordinate(latitude=20.0, longitude=10.0)` |
| Dict/kwargs | `{"latitude": 20.0, "longitude": 10.0}` | `Coordinate(latitude=20.0, longitude=10.0)` |
| Decimal values | `(Decimal('20.0'), Decimal('10.0'))` | `Coordinate(latitude=Decimal('20.0'), ...)` |

**Sources:** [tests/test_coordinate.py:24-69]()

### Validation Flow

```mermaid
graph TB
    subgraph "Input Parsing"
        TupleInput["Tuple Input<br/>(lat, long)"]
        StringInput["String Input<br/>'lat,long'"]
        ObjectInput["Coordinate<br/>Object"]
        DictInput["Dict/ArgsKwargs<br/>Input"]
    end
    
    subgraph "Coordinate Construction"
        ParseTuple["Parse Tuple<br/>Extract lat/long"]
        ParseString["Parse String<br/>Split on comma"]
        PassThrough["Use Existing<br/>Object"]
        ParseDict["Extract from<br/>Dict/kwargs"]
    end
    
    subgraph "Component Validation"
        ValidateLat["Validate Latitude<br/>-90 ≤ lat ≤ 90"]
        ValidateLong["Validate Longitude<br/>-180 ≤ long ≤ 180"]
    end
    
    subgraph "Output"
        CoordObject["Coordinate<br/>latitude: float|Decimal<br/>longitude: float|Decimal"]
    end
    
    TupleInput --> ParseTuple
    StringInput --> ParseString
    ObjectInput --> PassThrough
    DictInput --> ParseDict
    
    ParseTuple --> ValidateLat
    ParseTuple --> ValidateLong
    ParseString --> ValidateLat
    ParseString --> ValidateLong
    PassThrough --> ValidateLat
    PassThrough --> ValidateLong
    ParseDict --> ValidateLat
    ParseDict --> ValidateLong
    
    ValidateLat --> CoordObject
    ValidateLong --> CoordObject
```

**Sources:** [tests/test_coordinate.py:24-69](), [tests/test_coordinate.py:72-100]()

### Decimal Precision Support

The `Coordinate` type preserves `Decimal` precision when provided with Decimal inputs. This is critical for applications requiring high-precision geographic calculations:

```python
# Float representation
Coordinate(20.0, 10.0)
# String representation: '20.0,10.0'

# Decimal representation (preserves precision)
Coordinate(Decimal('20.000'), Decimal('10.000'))
# String representation: '20.000,10.000'
```

Hash and equality operations respect Decimal precision, allowing coordinates with different precision levels to be compared correctly.

**Sources:** [tests/test_coordinate.py:38-44](), [tests/test_coordinate.py:163-174](), [tests/test_coordinate.py:177-212]()

### Object Methods

The `Coordinate` class implements standard Python object methods:

| Method | Behavior | Example Output |
|--------|----------|----------------|
| `__str__()` | Returns comma-separated format | `'20.0,10.0'` |
| `__repr__()` | Returns constructor format | `'Coordinate(latitude=20.0, longitude=10.0)'` |
| `__eq__()` | Value-based equality | `Coordinate(20.0, 10.0) == Coordinate('20.0', '10.0')` |
| `__hash__()` | Hashable for use in sets/dicts | Consistent hash for equal coordinates |

**Sources:** [tests/test_coordinate.py:163-175](), [tests/test_coordinate.py:177-194](), [tests/test_coordinate.py:196-212]()

### JSON Schema for Coordinate

The `Coordinate` type generates a complex JSON schema that supports all input formats in validation mode and a structured object in serialization mode:

#### Validation Mode Schema

```
{
  "anyOf": [
    {"$ref": "#/$defs/Coordinate"},
    {
      "maxItems": 2,
      "minItems": 2,
      "prefixItems": [
        {"anyOf": [{"type": "number"}, {"type": "string"}]},
        {"anyOf": [{"type": "number"}, {"type": "string"}]}
      ],
      "type": "array"
    },
    {"type": "string"}
  ]
}
```

The schema definition includes:

```
"Coordinate": {
  "properties": {
    "latitude": {
      "anyOf": [
        {"maximum": 90.0, "minimum": -90.0, "type": "number"},
        {"type": "string"}
      ]
    },
    "longitude": {
      "anyOf": [
        {"maximum": 180.0, "minimum": -180.0, "type": "number"},
        {"type": "string"}
      ]
    }
  },
  "required": ["latitude", "longitude"],
  "type": "object"
}
```

#### Serialization Mode Schema

In serialization mode, the schema enforces structured output:

```
{
  "properties": {
    "value": {"$ref": "#/$defs/Coordinate"}
  }
}
```

This ensures that serialized coordinates always appear as structured objects with `latitude` and `longitude` fields, regardless of the input format.

**Sources:** [tests/test_coordinate.py:214-271](), [tests/test_json_schema.py:187-234]()

## TimeZoneName Type

The `TimeZoneName` type validates timezone identifiers against the IANA timezone database. It ensures that only valid timezone names (e.g., `'America/New_York'`, `'Europe/London'`, `'UTC'`) are accepted.

### Validation Mechanism

```mermaid
graph LR
    subgraph "Input"
        TZString["Timezone String<br/>'America/New_York'"]
    end
    
    subgraph "TimeZoneName Validation"
        AllowedList["allowed_values_list<br/>IANA Database<br/>Enumeration"]
        CheckMembership["Check if value<br/>in allowed list"]
    end
    
    subgraph "Output"
        ValidTZ["Valid TimeZoneName<br/>String"]
        Error["ValidationError<br/>Invalid timezone"]
    end
    
    TZString --> CheckMembership
    AllowedList --> CheckMembership
    
    CheckMembership -->|"Valid"| ValidTZ
    CheckMembership -->|"Invalid"| Error
```

**Sources:** [tests/test_json_schema.py:27](), [tests/test_json_schema.py:45](), [tests/test_json_schema.py:396-410]()

### JSON Schema Representation

The `TimeZoneName` type generates a JSON schema with an enumeration of all valid IANA timezone names:

```
{
  "properties": {
    "x": {
      "title": "X",
      "type": "string",
      "enum": ["Africa/Abidjan", "Africa/Accra", ..., "UTC", ...],
      "minLength": 1
    }
  }
}
```

The `enum` field lists all valid timezone identifiers from the IANA database, enabling API documentation tools to display available options and client-side validation.

**Sources:** [tests/test_json_schema.py:396-410]()

## Integration with Pydantic Models

The geographic types integrate seamlessly with Pydantic's validation and serialization infrastructure through the standard Pydantic type annotation mechanism.

### Usage Examples

```mermaid
graph TB
    subgraph "Model Definition"
        LocationModel["class LocationModel(BaseModel):<br/>    lat: Latitude<br/>    lng: Longitude<br/>    coord: Coordinate<br/>    timezone: TimeZoneName"]
    end
    
    subgraph "Input Processing"
        JSONInput["JSON/Dict Input<br/>{lat: 45.0, lng: -93.0,<br/>coord: (45.0, -93.0),<br/>timezone: 'America/Chicago'}"]
        TupleInput["Constructor Args<br/>lat=45.0, lng=-93.0"]
    end
    
    subgraph "Validation"
        Validate["Pydantic Validation<br/>1. Parse input<br/>2. Check bounds<br/>3. Verify timezone"]
    end
    
    subgraph "Output"
        ValidModel["Validated Model<br/>with typed fields"]
        SerializedJSON["model_dump_json()<br/>Structured output"]
    end
    
    LocationModel --> Validate
    JSONInput --> Validate
    TupleInput --> Validate
    
    Validate --> ValidModel
    ValidModel --> SerializedJSON
```

**Sources:** [tests/test_coordinate.py:12-22](), [tests/test_json_schema.py:553-556]()

### Validation Error Handling

When validation fails, the types produce structured error messages with context:

| Error Condition | Error Message Pattern |
|----------------|----------------------|
| Latitude out of bounds | `'Input should be greater than or equal to -90'` or `'Input should be less than or equal to 90'` |
| Longitude out of bounds | `'Input should be greater than or equal to -180'` or `'Input should be less than or equal to 180'` |
| Invalid coordinate format | `'string is not recognized as a valid coordinate'` |
| Wrong tuple length | `'Tuple should have at most 2 items'` or `'Field required'` |
| Invalid type | `'Input should be a dictionary or an instance of Coordinate'` |

**Sources:** [tests/test_coordinate.py:46-69](), [tests/test_coordinate.py:79-100]()

## Type System Integration

```mermaid
graph TB
    subgraph "Type Definitions"
        LatType["Latitude =<br/>Annotated[Union[float, Decimal],<br/>Ge(-90), Le(90)]"]
        LongType["Longitude =<br/>Annotated[Union[float, Decimal],<br/>Ge(-180), Le(180)]"]
        CoordClass["class Coordinate:<br/>latitude: Latitude<br/>longitude: Longitude"]
    end
    
    subgraph "Core Schema Hooks"
        GetCoreSchema["__get_pydantic_core_schema__<br/>Returns validation schema"]
        GetJSONSchema["__get_pydantic_json_schema__<br/>Returns JSON schema"]
    end
    
    subgraph "Pydantic Integration"
        Annotated["Annotated Types<br/>with Constraints"]
        CoreSchemaBuilder["core_schema builders<br/>union_schema<br/>model_schema<br/>str_schema"]
    end
    
    LatType --> Annotated
    LongType --> Annotated
    CoordClass --> GetCoreSchema
    CoordClass --> GetJSONSchema
    
    Annotated --> CoreSchemaBuilder
    GetCoreSchema --> CoreSchemaBuilder
    GetJSONSchema --> CoreSchemaBuilder
```

**Sources:** [tests/test_json_schema.py:153-234](), [tests/test_coordinate.py:214-271]()

## Comparison with Related Types

| Aspect | Geographic Types | S3Path | DomainStr |
|--------|-----------------|---------|-----------|
| Module | `pydantic_extra_types.coordinate` | `pydantic_extra_types.s3` | `pydantic_extra_types.domain` |
| Validation | Numeric bounds checking | Regex pattern matching | Domain format validation |
| Input Formats | Multiple (tuple, string, object) | Single (string) | Single (string) |
| Component Access | `.latitude`, `.longitude` | `.bucket`, `.key`, `.last_key` | N/A |
| Precision Support | Decimal precision preserved | N/A | N/A |
| Use Case | Geographic coordinates | AWS S3 URL parsing | Domain name validation |

**Sources:** [pydantic_extra_types/s3.py:17-70](), [tests/test_s3.py:7-9](), [tests/test_json_schema.py:483-497]()

---

