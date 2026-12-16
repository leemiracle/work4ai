<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-extra-types · page 8 Format Validators · fetched 2026-11-25 -->

# Format Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/color.py](pydantic_extra_types/color.py)
- [pydantic_extra_types/cron.py](pydantic_extra_types/cron.py)
- [tests/test_cron.py](tests/test_cron.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_types_color.py](tests/test_types_color.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

Format Validators are specialized Pydantic types that validate and convert string-based data formats with complex parsing rules and multiple representation formats. This category includes types for color specifications and cron scheduling expressions that require domain-specific parsing logic and offer rich conversion methods.

This page provides an overview of the Format Validators category and its integration architecture. For detailed documentation on specific types, see:
- [Color Type](#8.1) - Named colors, hex, RGB/RGBA, HSL/HSLA formats
- [Cron Expression Validation](#8.2) - Cron scheduling expressions

For other validation categories, see [Type Categories Overview](#1.2).

---

## Format Validator Types Overview

The pydantic-extra-types library provides two format validator types:

| Type | Module | Purpose | External Dependency |
|------|--------|---------|---------------------|
| `Color` | `pydantic_extra_types.color` | CSS3 color validation with multiple format support | None (built-in parsing) |
| `CronStr` | `pydantic_extra_types.cron` | Cron expression validation and scheduling | `cron-converter` library |

Both types follow the same integration pattern with Pydantic while providing domain-specific functionality for their respective formats.

**Sources:** [pydantic_extra_types/color.py:1-599](), [pydantic_extra_types/cron.py:1-135]()

---

## Architecture: Format Validator Integration Pattern

The following diagram shows how format validators integrate with Pydantic's validation and serialization system:

```mermaid
graph TB
    subgraph "User Model Definition"
        UserModel["BaseModel with Format Types<br/>class Model(BaseModel):<br/>    color: Color<br/>    schedule: CronStr"]
    end
    
    subgraph "Format Validator Implementation"
        ColorClass["Color Class<br/>pydantic_extra_types.color.Color<br/>extends _repr.Representation"]
        CronClass["CronStr Class<br/>pydantic_extra_types.cron.CronStr<br/>extends str"]
        
        ColorSchema["Color.__get_pydantic_core_schema__<br/>with_info_plain_validator_function"]
        CronSchema["CronStr.__get_pydantic_core_schema__<br/>with_info_after_validator_function"]
        
        ColorJSON["Color.__get_pydantic_json_schema__<br/>format='color'"]
        CronJSON["CronStr.__get_pydantic_json_schema__<br/>type='string'"]
        
        ColorValidate["Color._validate<br/>Parse input to RGBA"]
        CronValidate["CronStr.validate<br/>Parse cron expression"]
    end
    
    subgraph "Domain Logic"
        ColorParsing["Color Parsing Functions<br/>• parse_str<br/>• parse_tuple<br/>• parse_hsl<br/>• ints_to_rgba"]
        
        CronLibrary["cron-converter Library<br/>• Cron class<br/>• Expression validation<br/>• Schedule calculation"]
        
        ColorOutput["Color Output Methods<br/>• as_named()<br/>• as_hex()<br/>• as_rgb() / as_rgb_tuple()<br/>• as_hsl() / as_hsl_tuple()"]
        
        CronOutput["CronStr Output Methods<br/>• schedule()<br/>• next_after()<br/>• next_run property"]
    end
    
    subgraph "Pydantic Core"
        ValidationEngine["Validation Engine<br/>core_schema execution"]
        Serialization["Serialization<br/>to_string_ser_schema"]
        JSONSchemaGen["JSON Schema Generator<br/>model_json_schema()"]
    end
    
    UserModel --> ColorClass
    UserModel --> CronClass
    
    ColorClass --> ColorSchema
    ColorClass --> ColorJSON
    CronClass --> CronSchema
    CronClass --> CronJSON
    
    ColorSchema --> ValidationEngine
    CronSchema --> ValidationEngine
    
    ValidationEngine --> ColorValidate
    ValidationEngine --> CronValidate
    
    ColorValidate --> ColorParsing
    CronValidate --> CronLibrary
    
    ColorParsing --> ColorClass
    CronLibrary --> CronClass
    
    ColorClass --> ColorOutput
    CronClass --> CronOutput
    
    ColorJSON --> JSONSchemaGen
    CronJSON --> JSONSchemaGen
    
    ColorSchema -.serialization.-> Serialization
    
    style ColorClass fill:#e1f5ff
    style CronClass fill:#e1f5ff
    style ValidationEngine fill:#ffe1e1
```

**Key Integration Points:**

1. **Schema Definition**: Both types implement `__get_pydantic_core_schema__` to define validation behavior
2. **Validation Functions**: `Color._validate` and `CronStr.validate` perform domain-specific parsing
3. **JSON Schema Generation**: `__get_pydantic_json_schema__` provides OpenAPI/documentation metadata
4. **Output Methods**: Rich conversion methods for different format representations

**Sources:** [pydantic_extra_types/color.py:214-219](), [pydantic_extra_types/color.py:91-96](), [pydantic_extra_types/cron.py:110-114](), [pydantic_extra_types/cron.py:117-120]()

---

## Type Implementation Patterns

### Color Type Implementation

The `Color` class provides comprehensive color format support with parsing and conversion capabilities:

```mermaid
graph LR
    subgraph "Input Formats"
        NamedColor["Named Colors<br/>'red', 'aliceblue'<br/>148 CSS3 colors"]
        HexFormat["Hex Format<br/>'#RGB', '#RRGGBB'<br/>'#RGBA', '#RRGGBBAA'"]
        RGBFormat["RGB/RGBA<br/>'rgb(r,g,b)'<br/>'rgba(r,g,b,a)'"]
        HSLFormat["HSL/HSLA<br/>'hsl(h,s,l)'<br/>'hsla(h,s,l,a)'"]
        TupleFormat["Tuple/List<br/>(r,g,b) or (r,g,b,a)"]
    end
    
    subgraph "Color Class"
        ColorInit["Color.__init__<br/>Accept ColorType"]
        
        RGBAInternal["Internal RGBA<br/>r,g,b: float [0-1]<br/>alpha: float or None"]
        
        ParseDispatch["Parse Dispatcher<br/>• isinstance(tuple/list) → parse_tuple<br/>• isinstance(str) → parse_str<br/>• isinstance(Color) → copy"]
    end
    
    subgraph "Output Formats"
        AsNamed["as_named()<br/>Color name or hex"]
        AsHex["as_hex(format='short')<br/>Hex representation"]
        AsRGB["as_rgb()<br/>RGB/RGBA string"]
        AsRGBTuple["as_rgb_tuple(alpha=None)<br/>Tuple format"]
        AsHSL["as_hsl()<br/>HSL/HSLA string"]
        AsHSLTuple["as_hsl_tuple(alpha=None)<br/>Tuple format"]
    end
    
    NamedColor --> ParseDispatch
    HexFormat --> ParseDispatch
    RGBFormat --> ParseDispatch
    HSLFormat --> ParseDispatch
    TupleFormat --> ParseDispatch
    
    ParseDispatch --> ColorInit
    ColorInit --> RGBAInternal
    
    RGBAInternal --> AsNamed
    RGBAInternal --> AsHex
    RGBAInternal --> AsRGB
    RGBAInternal --> AsRGBTuple
    RGBAInternal --> AsHSL
    RGBAInternal --> AsHSLTuple
    
    style ColorInit fill:#e1f5ff
    style RGBAInternal fill:#fff3cd
```

**Key Implementation Details:**

- **Internal Representation**: `RGBA` class stores normalized color values (line 27-42)
- **Parsing Functions**: Domain-specific parsers for each format (lines 238-434)
- **Color Constants**: `COLORS_BY_NAME` dict with 148 CSS3 colors (lines 448-596)
- **Serialization**: Uses `to_string_ser_schema()` for automatic string conversion (line 218)

**Sources:** [pydantic_extra_types/color.py:66-236](), [pydantic_extra_types/color.py:238-434](), [pydantic_extra_types/color.py:448-599]()

---

### CronStr Type Implementation

The `CronStr` class validates cron expressions and provides scheduling functionality:

```mermaid
graph TB
    subgraph "Input Processing"
        InputStr["String Input<br/>'*/5 * * * *'"]
        StripWS["Strip Whitespace<br/>strip_whitespace=True"]
        Validate["CronStr._validate<br/>Check format & parse"]
    end
    
    subgraph "cron-converter Integration"
        CronObj["Cron Object<br/>from cron_converter<br/>Expression parser"]
        Normalize["Normalize Expression<br/>to_string()"]
    end
    
    subgraph "CronStr Instance"
        StrValue["str base value<br/>'*/5 * * * *'"]
        Components["Component Properties<br/>• minute: '*/5'<br/>• hour: '*'<br/>• day_of_the_month: '*'<br/>• month: '*'<br/>• day_of_the_week: '*'"]
        CronObjAttr["cron_obj: Cron<br/>Underlying parser"]
    end
    
    subgraph "Scheduling Methods"
        Schedule["schedule(start_date, timezone_str)<br/>Return CronSeeker iterator"]
        NextAfter["next_after(start_date, timezone_str)<br/>Return datetime"]
        NextRun["next_run property<br/>ISO format string"]
    end
    
    InputStr --> StripWS
    StripWS --> Validate
    Validate --> CronObj
    CronObj --> Normalize
    Normalize --> StrValue
    
    StrValue --> Components
    CronObj --> CronObjAttr
    
    CronObjAttr --> Schedule
    Schedule --> NextAfter
    NextAfter --> NextRun
    
    style CronObj fill:#e1f5ff
    style StrValue fill:#fff3cd
```

**Key Implementation Details:**

- **Extends str**: `CronStr` is a subclass of `str` for seamless string operations (line 25)
- **Component Validation**: Requires exactly 5 space-separated components (lines 87-93)
- **Normalization**: Uses `cron-converter`'s canonical representation (line 102)
- **Scheduling**: Delegates to `cron-converter` for datetime calculations (lines 122-134)

**Sources:** [pydantic_extra_types/cron.py:25-135]()

---

## JSON Schema Generation

Format validators generate JSON schemas with appropriate format annotations for OpenAPI compatibility:

### Color Type Schema

```mermaid
graph LR
    subgraph "Model Definition"
        Model["class Model(BaseModel):<br/>    x: Color"]
    end
    
    subgraph "Generated JSON Schema"
        Schema["{'properties': {<br/>    'x': {<br/>        'type': 'string',<br/>        'format': 'color',<br/>        'title': 'X'<br/>    }<br/>},<br/>'required': ['x']}"]
    end
    
    Model --> Schema
    
    style Schema fill:#e1f5ff
```

The `Color` type generates a JSON schema with `format: 'color'`, which:
- Follows OpenAPI 3.0 specification for color fields
- Enables UI frameworks to render color pickers
- Provides clear documentation for API consumers

**Sources:** [tests/test_json_schema.py:63-71](), [pydantic_extra_types/color.py:91-96]()

### CronStr Type Schema

```mermaid
graph LR
    subgraph "Model Definition"
        Model["class Model(BaseModel):<br/>    x: CronStr"]
    end
    
    subgraph "Generated JSON Schema"
        Schema["{'properties': {<br/>    'x': {<br/>        'type': 'string',<br/>        'title': 'X'<br/>    }<br/>},<br/>'required': ['x']}"]
    end
    
    Model --> Schema
    
    style Schema fill:#e1f5ff
```

The `CronStr` type generates a basic string schema without special format annotation. The validation logic ensures only valid cron expressions are accepted.

**Sources:** [tests/test_json_schema.py:97-110](), [pydantic_extra_types/cron.py:117-120]()

---

## Common Usage Patterns

### Basic Validation

Both format validators integrate seamlessly with Pydantic models:

```python
from pydantic import BaseModel
from pydantic_extra_types.color import Color
from pydantic_extra_types.cron import CronStr

class MyModel(BaseModel):
    theme_color: Color
    backup_schedule: CronStr

# Valid inputs
model = MyModel(
    theme_color='#3498db',  # or 'rgb(52, 152, 219)' or 'dodgerblue'
    backup_schedule='0 2 * * *'  # Daily at 2 AM
)
```

**Sources:** [tests/test_types_color.py:121-138](), [tests/test_cron.py:10-24]()

---

### Format Conversion with Color

The `Color` type provides rich conversion methods:

| Method | Output Format | Example |
|--------|---------------|---------|
| `as_named()` | CSS color name | `'red'` |
| `as_hex()` | Hexadecimal | `'#ff0000'` or `'#f00'` |
| `as_rgb()` | RGB/RGBA string | `'rgb(255, 0, 0)'` |
| `as_rgb_tuple()` | Python tuple | `(255, 0, 0)` |
| `as_hsl()` | HSL/HSLA string | `'hsl(0, 100%, 50%)'` |
| `as_hsl_tuple()` | HSL tuple | `(0.0, 1.0, 0.5)` |

**Sources:** [pydantic_extra_types/color.py:98-209](), [tests/test_types_color.py:140-210]()

---

### Scheduling with CronStr

The `CronStr` type provides scheduling functionality:

```python
from datetime import datetime
from pydantic_extra_types.cron import CronStr

# Create cron expression
cron = CronStr('15 8 * * 1-5')  # 8:15 AM on weekdays

# Access components
print(cron.minute)  # '15'
print(cron.hour)    # '8'
print(cron.day_of_the_week)  # '1-5'

# Calculate next execution
next_run = cron.next_after(datetime(2024, 1, 1, 7, 0))
# Returns: datetime(2024, 1, 1, 8, 15)

# Get next run as ISO string
print(cron.next_run)  # '2025-10-07T22:40:00+00:00'
```

**Sources:** [tests/test_cron.py:39-44](), [pydantic_extra_types/cron.py:122-134]()

---

## Validation Error Handling

Both format validators raise `PydanticCustomError` with descriptive error types:

### Color Validation Errors

| Error Type | Condition | Example Input |
|------------|-----------|---------------|
| `color_error` | Invalid color name | `'chucknorris'` |
| `color_error` | Malformed hex | `'#0000000'` (7 digits) |
| `color_error` | Out of range RGB | `(256, 256, 256)` |
| `color_error` | Invalid alpha | `(0, 0, 0, 1.5)` |

**Sources:** [pydantic_extra_types/color.py:82-86](), [pydantic_extra_types/color.py:311-314](), [tests/test_types_color.py:115-118]()

### CronStr Validation Errors

| Error Type | Condition | Example Input |
|------------|-----------|---------------|
| `cron_str_type` | Non-string input | `123` |
| `cron_str_empty` | Empty string | `''` or `'   '` |
| `cron_str_components` | Wrong component count | `'* * * *'` (4 parts) |
| `cron_str_invalid` | Invalid value | `'60 0 * * *'` (minute > 59) |

**Sources:** [pydantic_extra_types/cron.py:79-98](), [tests/test_cron.py:27-36]()

---

## Design Philosophy

Format validators in pydantic-extra-types follow these principles:

1. **Rich Input Support**: Accept multiple equivalent formats for user convenience
2. **Canonical Representation**: Store data in normalized internal format
3. **Flexible Output**: Provide conversion methods for different use cases
4. **External Library Integration**: Leverage specialized libraries for complex parsing
5. **Standard Compliance**: Follow established specifications (CSS3, cron syntax)

The format validator pattern balances validation strictness with output flexibility, making these types suitable for both data validation and format conversion use cases.

**Sources:** [pydantic_extra_types/color.py:1-8](), [pydantic_extra_types/cron.py:1-2]()

---

