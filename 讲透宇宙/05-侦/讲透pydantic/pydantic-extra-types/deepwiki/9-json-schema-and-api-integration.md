<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-extra-types · page 9 JSON Schema and API Integration · fetched 2026-11-25 -->

# JSON Schema and API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [pydantic_extra_types/__init__.py](pydantic_extra_types/__init__.py)
- [pydantic_extra_types/phone_numbers.py](pydantic_extra_types/phone_numbers.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)

</details>



## Purpose and Scope

This document explains how pydantic-extra-types generates JSON schemas and integrates with API documentation tools like OpenAPI/Swagger. Each custom type in this library implements schema generation hooks that enable automatic documentation generation when used in Pydantic models and FastAPI applications.

For implementation details of individual types, see their respective documentation pages ([Color Type](#8.1), [Phone Number Validation](#5.1), etc.). For the core integration patterns used, see [Pydantic Integration Patterns](#11.1).

## JSON Schema Generation Architecture

All pydantic-extra-types implement the `__get_pydantic_json_schema__` hook to customize how they appear in generated JSON schemas. This enables automatic API documentation with proper type constraints, format hints, and validation patterns.

```mermaid
graph TB
    subgraph "User Application"
        Model["BaseModel with<br/>Extra Type Field"]
        SchemaCall["model.model_json_schema()"]
    end
    
    subgraph "Pydantic Core"
        SchemaGenerator["Schema Generator"]
        CoreSchema["Core Schema<br/>from __get_pydantic_core_schema__"]
    end
    
    subgraph "Extra Type Implementation"
        JSONSchemaHook["__get_pydantic_json_schema__"]
        SchemaCustomization["Schema Customization<br/>• Format annotation<br/>• Pattern constraint<br/>• Enum values<br/>• Min/Max bounds"]
    end
    
    subgraph "Generated Output"
        JSONSchema["JSON Schema<br/>{type: 'string',<br/>format: 'phone',<br/>...}"]
        OpenAPIDoc["OpenAPI<br/>Documentation"]
    end
    
    Model --> SchemaCall
    SchemaCall --> SchemaGenerator
    SchemaGenerator --> CoreSchema
    SchemaGenerator --> JSONSchemaHook
    JSONSchemaHook --> SchemaCustomization
    SchemaCustomization --> JSONSchema
    JSONSchema --> OpenAPIDoc
    
    style JSONSchemaHook fill:#e1f5ff,stroke:#333,stroke-width:2px
    style SchemaCustomization fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Schema Generation Flow for Extra Types**

Sources: [tests/test_json_schema.py:1-557](), [pydantic_extra_types/phone_numbers.py:102-107]()

## The `__get_pydantic_json_schema__` Hook

Each extra type implements this method to customize its JSON schema representation:

```python
@classmethod
def __get_pydantic_json_schema__(
    cls, schema: core_schema.CoreSchema, handler: GetJsonSchemaHandler
) -> dict[str, Any]:
    json_schema = handler(schema)
    json_schema.update({'format': 'phone'})  # Add custom annotations
    return json_schema
```

The hook receives:
- `schema`: The core validation schema from `__get_pydantic_core_schema__`
- `handler`: A callable to generate the base JSON schema

The implementation can then add or modify fields like `format`, `pattern`, `enum`, `minLength`, `maxLength`, etc.

Sources: [pydantic_extra_types/phone_numbers.py:102-107](), [pydantic_extra_types/phone_numbers.py:236-242]()

## Schema Patterns by Type Category

```mermaid
graph LR
    subgraph "Format Annotations"
        ColorType["Color"]
        PhoneType["PhoneNumber"]
        DateTimeType["DateTime"]
        EpochTypes["epoch.Integer<br/>epoch.Number"]
    end
    
    subgraph "Pattern Constraints"
        CountryTypes["CountryAlpha2<br/>CountryAlpha3<br/>CountryNumericCode"]
        S3PathType["S3Path"]
        SemanticVersionType["SemanticVersion"]
    end
    
    subgraph "Enum + Length Constraints"
        ISO639Types["ISO639_3<br/>ISO639_5"]
        CurrencyTypes["ISO4217<br/>Currency"]
        ScriptType["ISO_15924"]
        TimezoneType["TimeZoneName"]
    end
    
    subgraph "Range Constraints"
        LatType["Latitude"]
        LonType["Longitude"]
    end
    
    subgraph "Complex Schemas"
        CoordType["Coordinate<br/>(anyOf + $defs)"]
        ULIDType["ULID<br/>(multiple formats)"]
    end
    
    ColorType -.->|"format: color"| FormatOutput["JSON Schema<br/>with Format"]
    PhoneType -.->|"format: phone"| FormatOutput
    DateTimeType -.->|"format: date-time"| FormatOutput
    EpochTypes -.->|"format: date-time"| FormatOutput
    
    CountryTypes -.->|"pattern: regex"| PatternOutput["JSON Schema<br/>with Pattern"]
    S3PathType -.->|"pattern: regex"| PatternOutput
    SemanticVersionType -.->|"pattern: regex"| PatternOutput
    
    ISO639Types -.->|"enum: [values]"| EnumOutput["JSON Schema<br/>with Enum"]
    CurrencyTypes -.->|"enum: [values]"| EnumOutput
    ScriptType -.->|"enum: [values]"| EnumOutput
    TimezoneType -.->|"enum: [values]"| EnumOutput
    
    LatType -.->|"min/max: bounds"| RangeOutput["JSON Schema<br/>with Range"]
    LonType -.->|"min/max: bounds"| RangeOutput
    
    CoordType -.->|"anyOf + ref"| ComplexOutput["Complex<br/>JSON Schema"]
    ULIDType -.->|"anyOf formats"| ComplexOutput
```

**Schema Generation Strategies by Type Category**

Sources: [tests/test_json_schema.py:60-557]()

## Format Annotations

Format annotations provide semantic hints to API documentation tools and clients about the expected data format:

| Type | Format Value | JSON Type | Notes |
|------|-------------|-----------|-------|
| `Color` | `color` | `string` | CSS color values |
| `PhoneNumber` | `phone` | `string` | International phone numbers |
| `DateTime` | `date-time` | `string` | ISO 8601 datetime |
| `epoch.Integer` | `date-time` | `integer` | Unix timestamp (seconds) |
| `epoch.Number` | `date-time` | `number` | Unix timestamp (milliseconds) |
| `ULID` (UUID format) | `uuid` | `string` | When parsing UUID input |
| `ULID` (binary format) | `binary` | `string` | When parsing binary input |

Example Color schema:
```json
{
  "type": "string",
  "format": "color",
  "title": "X"
}
```

Example PhoneNumber schema:
```json
{
  "type": "string",
  "format": "phone",
  "title": "X"
}
```

Sources: [tests/test_json_schema.py:63-70](), [tests/test_json_schema.py:421-433](), [tests/test_json_schema.py:269-276](), [tests/test_json_schema.py:499-531]()

## Pattern Constraints

Types that validate against specific patterns include the pattern in their JSON schema:

| Type | Pattern | Purpose |
|------|---------|---------|
| `CountryAlpha2` | `^\\w{2}$` | 2-character country codes |
| `CountryAlpha3` | `^\\w{3}$` | 3-character country codes |
| `CountryNumericCode` | `^[0-9]{3}$` | Numeric country codes |
| `LanguageAlpha2` | `^\\w{2}$` | 2-character language codes |
| `S3Path` | `^s3://([^/]+)/(.*?([^/]+)/?)$` | S3 bucket paths |
| `SemanticVersion` | `^(0\|[1-9]\\d*)\\.(0\|[1-9]\\d*)\\.(0\|[1-9]\\d*)...` | Semantic versioning |

Example SemanticVersion schema:
```json
{
  "type": "string",
  "pattern": "^(0|[1-9]\\d*)\\.(0|[1-9]\\d*)\\.(0|[1-9]\\d*)(?:-((?:0|[1-9]\\d*|\\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\\.(?:0|[1-9]\\d*|\\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?(?:\\+([0-9a-zA-Z-]+(?:\\.[0-9a-zA-Z-]+)*))?$",
  "title": "X"
}
```

Sources: [tests/test_json_schema.py:88-96](), [tests/test_json_schema.py:112-128](), [tests/test_json_schema.py:466-481](), [tests/test_json_schema.py:381-394]()

## Enum Generation for International Standards

Types backed by pycountry data generate enum arrays containing all valid values:

```mermaid
graph TB
    subgraph "pycountry Data Sources"
        Languages["pycountry.languages"]
        LanguageFamilies["pycountry.language_families"]
        Currencies["pycountry.currencies"]
        Scripts["pycountry.scripts"]
    end
    
    subgraph "Extra Types"
        ISO639_3["ISO639_3"]
        ISO639_5["ISO639_5"]
        ISO4217["ISO4217"]
        Currency["Currency<br/>(filtered subset)"]
        ISO_15924["ISO_15924"]
    end
    
    subgraph "Generated Schemas"
        EnumSchema["JSON Schema with<br/>enum: [...values],<br/>minLength: N,<br/>maxLength: N"]
    end
    
    Languages --> ISO639_3
    LanguageFamilies --> ISO639_5
    Currencies --> ISO4217
    Currencies --> Currency
    Scripts --> ISO_15924
    
    ISO639_3 --> EnumSchema
    ISO639_5 --> EnumSchema
    ISO4217 --> EnumSchema
    Currency --> EnumSchema
    ISO_15924 --> EnumSchema
```

**Enum Generation from International Standard Data**

Example ISO639_3 schema (excerpt showing structure):
```json
{
  "type": "string",
  "enum": ["aaa", "aab", "aac", ...],  // All 3-letter language codes
  "minLength": 3,
  "maxLength": 3,
  "title": "X"
}
```

Example Currency schema (filtered subset):
```json
{
  "type": "string",
  "enum": ["AED", "AFN", "ALL", ...],  // Everyday currencies only
  "minLength": 3,
  "maxLength": 3,
  "title": "X"
}
```

The `Currency` type filters out bonds, metals, and testing codes from the full `ISO4217` list.

Sources: [tests/test_json_schema.py:30-47](), [tests/test_json_schema.py:295-327](), [tests/test_json_schema.py:329-362](), [tests/test_json_schema.py:363-379]()

## Range Constraints for Geographic Types

Geographic types include min/max bounds in their schemas:

```json
// Latitude schema
{
  "anyOf": [
    {
      "type": "number",
      "minimum": -90.0,
      "maximum": 90.0
    },
    {
      "type": "string"
    }
  ],
  "title": "X"
}

// Longitude schema
{
  "anyOf": [
    {
      "type": "number",
      "minimum": -180.0,
      "maximum": 180.0
    },
    {
      "type": "string"
    }
  ],
  "title": "X"
}
```

The `anyOf` construct allows both numeric and string inputs (strings are parsed during validation).

Sources: [tests/test_json_schema.py:153-185]()

## Complex Schemas with Multiple Input Formats

### Coordinate Type

The `Coordinate` type demonstrates complex schema generation with multiple input formats and schema references:

```json
{
  "$defs": {
    "Coordinate": {
      "type": "object",
      "properties": {
        "latitude": {
          "anyOf": [
            {"type": "number", "minimum": -90.0, "maximum": 90.0},
            {"type": "string"}
          ],
          "title": "Latitude"
        },
        "longitude": {
          "anyOf": [
            {"type": "number", "minimum": -180.0, "maximum": 180.0},
            {"type": "string"}
          ],
          "title": "Longitude"
        }
      },
      "required": ["latitude", "longitude"],
      "title": "Coordinate"
    }
  },
  "properties": {
    "x": {
      "anyOf": [
        {"$ref": "#/$defs/Coordinate"},  // Object format
        {
          "type": "array",                // Tuple format
          "minItems": 2,
          "maxItems": 2,
          "prefixItems": [
            {"anyOf": [{"type": "number"}, {"type": "string"}]},
            {"anyOf": [{"type": "number"}, {"type": "string"}]}
          ]
        },
        {"type": "string"}               // String format
      ],
      "title": "X"
    }
  }
}
```

This schema accepts:
1. An object with `latitude` and `longitude` fields
2. A 2-element array `[lat, lon]`
3. A string representation

Sources: [tests/test_json_schema.py:186-234]()

### ULID Type

The `ULID` type accepts multiple input formats, reflected in its schema:

```json
{
  "anyOf": [
    {"type": "integer"},                // Numeric ULID
    {"type": "string", "format": "binary"},  // Binary representation
    {"type": "string"},                 // String representation
    {"type": "string", "format": "uuid"}     // UUID format
  ],
  "title": "X"
}
```

Sources: [tests/test_json_schema.py:235-253]()

## Length Constraints

Several types include min/max length validation in their schemas:

| Type | Min Length | Max Length | Notes |
|------|-----------|------------|-------|
| `PaymentCardNumber` | 12 | 19 | Standard card number lengths |
| `MongoObjectId` | 24 | 24 | Fixed length hex string |
| `ISO639_3` | 3 | 3 | Fixed 3-letter codes |
| `ISO639_5` | 3 | 3 | Fixed 3-letter codes |
| `ISO4217` | 3 | 3 | Fixed 3-letter codes |
| `Currency` | 3 | 3 | Fixed 3-letter codes |
| `ISO_15924` | 4 | 4 | Fixed 4-letter script codes |
| `TimeZoneName` | 1 | - | Minimum length for timezone names |

Example PaymentCardNumber schema:
```json
{
  "type": "string",
  "minLength": 12,
  "maxLength": 19,
  "title": "X"
}
```

Sources: [tests/test_json_schema.py:72-87](), [tests/test_json_schema.py:533-547](), [tests/test_json_schema.py:295-379](), [tests/test_json_schema.py:396-410]()

## OpenAPI and FastAPI Integration

When extra types are used in FastAPI routes, their JSON schemas automatically appear in OpenAPI documentation:

```mermaid
graph TB
    subgraph "FastAPI Application"
        Route["@app.post('/contact')"]
        RequestModel["Request Model<br/>with PhoneNumber field"]
    end
    
    subgraph "Schema Generation"
        OpenAPIGen["OpenAPI Schema<br/>Generator"]
        ExtraTypeSchema["Extra Type<br/>__get_pydantic_json_schema__"]
    end
    
    subgraph "Generated Documentation"
        OpenAPISpec["OpenAPI 3.x Spec"]
        SwaggerUI["Swagger UI"]
        ReDoc["ReDoc"]
    end
    
    subgraph "Client Benefits"
        Validation["Client-side<br/>Validation"]
        TypeInfo["Type Information<br/>for Code Generation"]
        Examples["Example Values<br/>in Documentation"]
    end
    
    Route --> RequestModel
    RequestModel --> OpenAPIGen
    OpenAPIGen --> ExtraTypeSchema
    ExtraTypeSchema --> OpenAPISpec
    OpenAPISpec --> SwaggerUI
    OpenAPISpec --> ReDoc
    OpenAPISpec --> Validation
    OpenAPISpec --> TypeInfo
    OpenAPISpec --> Examples
    
    style ExtraTypeSchema fill:#e1f5ff,stroke:#333,stroke-width:2px
    style OpenAPISpec fill:#fff4e1,stroke:#333,stroke-width:2px
```

**OpenAPI Integration Flow**

Example FastAPI usage:
```python
from fastapi import FastAPI
from pydantic import BaseModel
from pydantic_extra_types.phone_numbers import PhoneNumber
from pydantic_extra_types.color import Color

app = FastAPI()

class ContactRequest(BaseModel):
    name: str
    phone: PhoneNumber
    favorite_color: Color

@app.post("/contact")
async def create_contact(contact: ContactRequest):
    return contact

# The generated OpenAPI spec will include:
# - phone field with format: "phone"
# - favorite_color field with format: "color"
```

The OpenAPI specification at `/openapi.json` will contain proper type information that tools like Swagger UI, ReDoc, and code generators can use to provide better user experience and validation.

Sources: [pydantic_extra_types/phone_numbers.py:102-107]()

## Custom Validator JSON Schemas

Types that use `Annotated` with custom validators (like `PhoneNumberValidator`) also generate appropriate JSON schemas:

```python
# Custom validator usage
from typing import Annotated, Union
from pydantic_extra_types.phone_numbers import PhoneNumber, PhoneNumberValidator

USNumberE164 = Annotated[
    Union[str, PhoneNumber],
    PhoneNumberValidator(
        supported_regions=['US'],
        default_region='US',
        number_format='E164',
    ),
]
```

Generated schema (same format annotation regardless of configuration):
```json
{
  "type": "string",
  "format": "phone",
  "title": "X"
}
```

The validator configuration (regions, format) affects runtime validation but not the JSON schema itself. This is intentional - the schema describes the general format, while validation rules are applied at runtime.

Sources: [tests/test_json_schema.py:49-58](), [tests/test_json_schema.py:435-464](), [pydantic_extra_types/phone_numbers.py:236-242]()

## Schema Testing Strategy

The library includes comprehensive schema testing in [tests/test_json_schema.py:60-557](). The test suite:

1. Creates a `BaseModel` with each extra type as a field
2. Calls `model_json_schema()` to generate the schema
3. Asserts the generated schema matches the expected structure

This ensures that schema generation remains consistent across Pydantic versions and that all format annotations, patterns, and constraints are properly applied.

```python
@pytest.mark.parametrize('cls,expected', [
    (Color, {...}),
    (PhoneNumber, {...}),
    # ... 30+ type tests
])
def test_json_schema(cls: Any, expected: Dict[str, Any]) -> None:
    class Model(BaseModel):
        x: cls
    
    assert Model.model_json_schema() == expected
```

Sources: [tests/test_json_schema.py:60-557]()

## Summary

Pydantic-extra-types provides rich JSON schema generation through the `__get_pydantic_json_schema__` hook. The schemas include:

- **Format annotations** for semantic type hints (`phone`, `color`, `date-time`, etc.)
- **Pattern constraints** for validation rules
- **Enum arrays** for international standards backed by pycountry
- **Range constraints** for geographic coordinates
- **Length constraints** for fixed-format identifiers
- **Complex schemas** supporting multiple input formats with `anyOf` and `$defs`

These schemas enable automatic API documentation generation and provide clients with detailed type information for validation and code generation.

---

