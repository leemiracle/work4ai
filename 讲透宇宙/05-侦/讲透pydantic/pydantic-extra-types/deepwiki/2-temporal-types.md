<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-extra-types · page 2 Temporal Types · fetched 2026-11-25 -->

# Temporal Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/pendulum_dt.py](pydantic_extra_types/pendulum_dt.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_pendulum_dt.py](tests/test_pendulum_dt.py)

</details>



## Purpose and Scope

This document describes the temporal validation types provided by pydantic-extra-types for handling date, time, and duration data using the Pendulum library. These types enable Pydantic models to work with timezone-aware datetime objects, durations with month/year precision, and Unix epoch timestamps while maintaining full compatibility with Pydantic's validation and serialization infrastructure.

For geographic types including timezone names, see [Geographic and Location Types](#3).

**Sources:** [pydantic_extra_types/pendulum_dt.py:1-367](), [tests/test_pendulum_dt.py:1-547]()

## Type Overview

The temporal types module provides five primary type categories:

| Type | Base Class | Purpose | Input Formats |
|------|-----------|---------|---------------|
| `DateTime` | `pendulum.DateTime` | Timezone-aware datetime with enhanced parsing | ISO 8601, Unix timestamps, datetime objects |
| `Date` | `pendulum.Date` | Calendar dates without time components | ISO date strings, date objects |
| `Time` | `pendulum.Time` | Time of day with optional timezone | Time strings, time objects |
| `Duration` | `pendulum.Duration` | Time spans with year/month precision | ISO 8601 durations, timedelta objects |
| `epoch.Integer` | N/A | Unix timestamps as integers | Integer seconds since epoch |
| `epoch.Number` | N/A | Unix timestamps with fractional seconds | Float seconds since epoch |

**Sources:** [pydantic_extra_types/pendulum_dt.py:34-367](), [tests/test_json_schema.py:269-276](), [tests/test_json_schema.py:499-531]()

## Type Hierarchy and Integration Architecture

```mermaid
graph TB
    subgraph "Pendulum Library Types"
        PendulumDateTime["pendulum.DateTime<br/>(External)"]
        PendulumDate["pendulum.Date<br/>(External)"]
        PendulumTime["pendulum.Time<br/>(External)"]
        PendulumDuration["pendulum.Duration<br/>(External)"]
    end
    
    subgraph "pydantic_extra_types.pendulum_dt Module"
        DateTime["DateTime<br/>Class with __get_pydantic_core_schema__"]
        Date["Date<br/>Class with __get_pydantic_core_schema__"]
        Time["Time<br/>Class with __get_pydantic_core_schema__"]
        Duration["Duration<br/>Class with __get_pydantic_core_schema__"]
        
        DateTimeSettings["DateTimeSettings<br/>Metaclass for strict mode"]
        
        DateTimeValidate["DateTime._validate()<br/>Validation Logic"]
        DateValidate["Date._validate()<br/>Validation Logic"]
        TimeValidate["Time._validate()<br/>Validation Logic"]
        DurationValidate["Duration._validate()<br/>Validation Logic"]
    end
    
    subgraph "Pydantic Core"
        CoreSchemaDateTime["core_schema.datetime_schema()"]
        CoreSchemaDate["core_schema.date_schema()"]
        CoreSchemaTime["core_schema.time_schema()"]
        CoreSchemaTimedelta["core_schema.timedelta_schema()"]
        WrapValidator["core_schema.no_info_wrap_validator_function()"]
    end
    
    subgraph "Pendulum Parsing"
        PendulumParse["pendulum.parse()<br/>String parsing"]
        PendulumInstance["DateTime.instance()<br/>Object conversion"]
    end
    
    DateTime -.inherits.-> PendulumDateTime
    Date -.inherits.-> PendulumDate
    Time -.inherits.-> PendulumTime
    Duration -.inherits.-> PendulumDuration
    
    DateTime -.uses.-> DateTimeSettings
    
    DateTime --> DateTimeValidate
    Date --> DateValidate
    Time --> TimeValidate
    Duration --> DurationValidate
    
    DateTimeValidate --> CoreSchemaDateTime
    DateValidate --> CoreSchemaDate
    TimeValidate --> CoreSchemaTime
    DurationValidate --> CoreSchemaTimedelta
    
    DateTimeValidate --> WrapValidator
    DateValidate --> WrapValidator
    TimeValidate --> WrapValidator
    DurationValidate --> WrapValidator
    
    DateTimeValidate --> PendulumParse
    DateTimeValidate --> PendulumInstance
    DateValidate --> PendulumParse
    TimeValidate --> PendulumParse
    DurationValidate --> PendulumParse
```

**Sources:** [pydantic_extra_types/pendulum_dt.py:24-32](), [pydantic_extra_types/pendulum_dt.py:34-97](), [pydantic_extra_types/pendulum_dt.py:99-159](), [pydantic_extra_types/pendulum_dt.py:161-218](), [pydantic_extra_types/pendulum_dt.py:220-367]()

## DateTime Type

### Class Definition and Configuration

The `DateTime` class extends `pendulum.DateTime` and implements Pydantic's validation protocol through `__get_pydantic_core_schema__`. It uses a metaclass `DateTimeSettings` to support strict mode configuration.

```mermaid
graph LR
    subgraph "DateTime Class Structure"
        DateTimeClass["DateTime<br/>(pydantic_extra_types.pendulum_dt)"]
        
        GetSchema["__get_pydantic_core_schema__()<br/>Returns core schema"]
        Validate["_validate()<br/>Validation implementation"]
        
        StrictMode["strict: bool<br/>Configurable via metaclass"]
    end
    
    subgraph "Validation Input Types"
        ExistingDateTime["pendulum.DateTime<br/>datetime.datetime"]
        ISOString["ISO 8601 Strings<br/>'2021-01-01T00:00:00+00:00'"]
        UnixTimestamp["Unix Timestamps<br/>1718096578 / 1718096578.5"]
        UnixStringTimestamp["String Timestamps<br/>'1718096578' / '1718096578.5'"]
    end
    
    subgraph "Validation Path"
        CoreHandler["Pydantic core handler<br/>datetime_schema validation"]
        PendulumParseStrict["pendulum.parse(value, strict=True)"]
        PendulumParseNonStrict["pendulum.parse(value, strict=False)"]
        Instance["DateTime.instance()<br/>Conversion to DateTime"]
    end
    
    DateTimeClass --> GetSchema
    DateTimeClass --> Validate
    DateTimeClass --> StrictMode
    
    ExistingDateTime --> Instance
    ISOString --> CoreHandler
    UnixTimestamp --> CoreHandler
    UnixStringTimestamp --> CoreHandler
    
    CoreHandler --> Instance
    CoreHandler -.fallback.-> PendulumParseStrict
    CoreHandler -.fallback.-> PendulumParseNonStrict
    
    StrictMode -.controls.-> PendulumParseStrict
    StrictMode -.controls.-> PendulumParseNonStrict
```

**Sources:** [pydantic_extra_types/pendulum_dt.py:24-32](), [pydantic_extra_types/pendulum_dt.py:34-97]()

### Validation Behavior

The `DateTime._validate` method processes inputs through multiple stages:

1. **Direct instance pass-through**: If the value is already a `pendulum.DateTime` or `datetime.datetime`, it's converted via `DateTime.instance()` [pydantic_extra_types/pendulum_dt.py:80-81]()
2. **Core schema validation**: Attempts validation through Pydantic's standard `datetime_schema()`, which handles ISO 8601 strings and Unix timestamps [pydantic_extra_types/pendulum_dt.py:85-86]()
3. **Pendulum parsing fallback**: If core validation fails, uses `pendulum.parse()` with respect to the `strict` mode [pydantic_extra_types/pendulum_dt.py:88-96]()

**Strict Mode**: When `strict=True` (default), only RFC 3339/ISO 8601 formats are accepted. When `strict=False`, Pendulum's lenient parsing is enabled, accepting formats like `"Sat Oct 11 17:13:46 UTC 2003"`.

**Sources:** [pydantic_extra_types/pendulum_dt.py:69-96](), [tests/test_pendulum_dt.py:183-191]()

### Timezone Preservation

The `DateTime` type preserves timezone information across all accessor properties. This addresses a regression where timezone data was lost during validation:

```mermaid
graph LR
    InputString["Input String<br/>'2021-01-01T12:00:00+05:00'"]
    ParsedDT["pendulum.parse()<br/>DateTime with FixedTimezone(+05:00)"]
    ValidatedDT["Validated DateTime Object"]
    
    subgraph "Preserved Timezone Properties"
        TZInfo["dt.tzinfo<br/>FixedTimezone object"]
        TZ["dt.tz<br/>Timezone accessor"]
        Timezone["dt.timezone<br/>Alternative accessor"]
    end
    
    InputString --> ParsedDT
    ParsedDT --> ValidatedDT
    
    ValidatedDT --> TZInfo
    ValidatedDT --> TZ
    ValidatedDT --> Timezone
```

**Sources:** [tests/test_pendulum_dt.py:157-173](), [pydantic_extra_types/pendulum_dt.py:80-86]()

### Unix Timestamp Support

The `DateTime` type accepts Unix timestamps in multiple formats:

| Format | Example | Notes |
|--------|---------|-------|
| Integer | `1718096578` | Seconds since epoch |
| Float | `1718096578.5` | Fractional seconds supported |
| Negative | `-5` | Before epoch (1970-01-01) |
| String integer | `"1718096578"` | String representation of integer |
| String float | `"1718096578.5"` | String representation with decimals |
| Scientific notation | `2e10 + 1` | Large values via float |

All timestamp values without timezone information are coerced to UTC, consistent with Pendulum's behavior.

**Sources:** [tests/test_pendulum_dt.py:193-252](), [pydantic_extra_types/pendulum_dt.py:85-86]()

### JSON Schema Generation

The `DateTime` type generates JSON schema with the `date-time` format annotation:

```json
{
  "properties": {
    "x": {
      "format": "date-time",
      "title": "X",
      "type": "string"
    }
  },
  "required": ["x"],
  "title": "Model",
  "type": "object"
}
```

**Sources:** [tests/test_json_schema.py:268-276]()

## Date Type

The `Date` class provides calendar date validation without time components. It accepts date strings, datetime strings (extracting only the date portion), and existing date objects.

### Validation Flow

```mermaid
graph TB
    Input["Input Value"]
    
    CheckInstance{"Is pendulum.Date<br/>or datetime.date?"}
    DirectConvert["Date(year, month, day)<br/>Direct construction"]
    
    ParseValue["pendulum.parse(value)"]
    CheckParsed{"Is parsed value<br/>DateTime or Date?"}
    ExtractDate["Extract year, month, day<br/>Date(parsed.year, ...)"]
    
    Error["PydanticCustomError<br/>'value is not a valid date'"]
    ValidDate["Valid Date Object"]
    
    Input --> CheckInstance
    CheckInstance -->|Yes| DirectConvert
    CheckInstance -->|No| ParseValue
    
    DirectConvert --> ValidDate
    
    ParseValue --> CheckParsed
    CheckParsed -->|Yes| ExtractDate
    CheckParsed -->|No| Error
    
    ExtractDate --> ValidDate
```

**Sources:** [pydantic_extra_types/pendulum_dt.py:196-217]()

The `Date` type accepts:
- ISO date strings: `"2021-01-01"`
- Date objects: `date(2021, 1, 1)`
- Pendulum date objects: `pendulum.date(2021, 1, 1)`
- DateTime strings: `"2021-01-01T12:00:00"` (time portion ignored)

**Sources:** [tests/test_pendulum_dt.py:79-92](), [tests/test_pendulum_dt.py:262-268]()

## Time Type

The `Time` class validates time-of-day values with optional timezone information. It uses `pendulum.parse()` with `exact=True` to ensure only time values are accepted.

### Validation Implementation

The `Time._validate` method [pydantic_extra_types/pendulum_dt.py:134-158]():

1. **Instance pass-through**: Accepts `pendulum.Time` and `datetime.time` objects directly
2. **Exact parsing**: Uses `parse(value, exact=True)` to reject datetime strings
3. **DateTime extraction**: If a DateTime is parsed, extracts the time component via `dt.time()`
4. **Type checking**: Ensures the parsed result is a Time object

Accepted input formats:
- Time strings: `"17:53:12.266369"`, `"17:53:46"`
- Time objects: `datetime.now().time()`
- Pendulum time objects: `pendulum.now().time()`

**Sources:** [pydantic_extra_types/pendulum_dt.py:134-158](), [tests/test_pendulum_dt.py:377-413]()

## Duration Type

The `Duration` class provides comprehensive support for time spans with year and month precision, which standard `timedelta` objects cannot represent.

### Duration Components and Validation

```mermaid
graph TB
    subgraph "Input Types"
        PendulumDur["pendulum.Duration<br/>Native Pendulum objects"]
        Timedelta["datetime.timedelta<br/>Standard Python objects"]
        ISOString["ISO 8601 Duration Strings<br/>'P1DT25H', 'P3.14D'"]
        NegativeISO["Negative Durations<br/>'-P1DT25H'"]
    end
    
    subgraph "Duration Components"
        Years["years: int"]
        Months["months: int"]
        Weeks["weeks: int"]
        Days["days: int"]
        Hours["hours: int"]
        Minutes["minutes: int"]
        Seconds["seconds: int"]
        Microseconds["microseconds: int"]
    end
    
    subgraph "Validation Logic"
        CheckDuration{"Is pendulum.Duration?"}
        CheckTimedelta{"Is timedelta?"}
        ParseISO["pendulum.parse(value, exact=True)"]
        HandleNegative["Handle negative prefix<br/>Parse without '-', then negate"]
    end
    
    PendulumDur --> CheckDuration
    Timedelta --> CheckTimedelta
    ISOString --> ParseISO
    NegativeISO --> HandleNegative
    
    CheckDuration -->|Yes| Years
    CheckTimedelta -->|Yes| Days
    ParseISO --> Years
    HandleNegative --> ParseISO
    
    Years --> Months
    Months --> Weeks
    Weeks --> Days
    Days --> Hours
    Hours --> Minutes
    Minutes --> Seconds
    Seconds --> Microseconds
```

**Sources:** [pydantic_extra_types/pendulum_dt.py:313-366]()

### Key Features

1. **Component preservation**: Unlike timedelta conversion, months and years are preserved exactly [tests/test_pendulum_dt.py:511-514]()
2. **Negative duration support**: Handles negative durations via string prefix handling [pydantic_extra_types/pendulum_dt.py:346-353]()
3. **ISO 8601 serialization**: Custom `to_iso8601_string()` method for JSON output [pydantic_extra_types/pendulum_dt.py:260-310]()
4. **Zero duration handling**: Serializes as `"P0D"` and validates correctly [tests/test_pendulum_dt.py:517-547]()

### ISO 8601 Serialization Logic

The `Duration.to_iso8601_string()` method [pydantic_extra_types/pendulum_dt.py:260-310]() constructs ISO 8601 strings with the following logic:

1. Start with `"P"` prefix
2. Add date components: years (`Y`), months (`M`), days (`D`)
3. Add `"T"` separator if time components exist
4. Add time components: hours (`H`), minutes (`M`), seconds (`.fractional`S)
5. Prefix with `"-"` if total_seconds < 0
6. Return `"P0D"` for zero durations

**Example serialization outputs:**
- `Duration(days=1, hours=25)` → `"P1DT25H"`
- `Duration(years=2, months=3)` → `"P2Y3M"`
- `Duration(seconds=30, milliseconds=500)` → `"PT30.500S"`
- `Duration()` → `"P0D"`

**Sources:** [pydantic_extra_types/pendulum_dt.py:260-310](), [tests/test_pendulum_dt.py:290-316]()

## Epoch Types (Unix Timestamps)

The `epoch` module provides two types for Unix timestamp validation:

### epoch.Integer

Validates integer Unix timestamps and generates JSON schema with `format: "date-time"`:

```json
{
  "properties": {
    "x": {
      "title": "X",
      "type": "integer",
      "format": "date-time"
    }
  }
}
```

**Sources:** [tests/test_json_schema.py:499-514]()

### epoch.Number

Validates floating-point Unix timestamps with fractional seconds:

```json
{
  "properties": {
    "x": {
      "title": "X",
      "type": "number",
      "format": "date-time"
    }
  }
}
```

**Sources:** [tests/test_json_schema.py:516-531]()

Both types use the `date-time` format annotation to indicate they represent temporal data, enabling proper OpenAPI documentation and client code generation.

## Pydantic Integration Pattern

All temporal types implement the standard Pydantic integration pattern through two key methods:

```mermaid
graph TB
    subgraph "User Model"
        Model["class MyModel(BaseModel):<br/>    dt: DateTime<br/>    d: Date<br/>    t: Time<br/>    dur: Duration"]
    end
    
    subgraph "Pydantic Schema Generation"
        SchemaRequest["Pydantic requests schema<br/>for DateTime type"]
        GetCoreSchema["DateTime.__get_pydantic_core_schema__()"]
        
        WrapSchema["core_schema.no_info_wrap_validator_function(<br/>    DateTime._validate,<br/>    core_schema.datetime_schema()<br/>)"]
    end
    
    subgraph "Validation Execution"
        InputValue["User provides value"]
        CoreValidation["Core datetime_schema()<br/>validates standard formats"]
        CustomValidation["DateTime._validate()<br/>handles Pendulum-specific formats"]
        FinalValue["Returns DateTime instance"]
    end
    
    subgraph "JSON Schema Generation"
        JSONSchemaRequest["model_json_schema() called"]
        ImplicitSchema["Implicit from core_schema<br/>type: string, format: date-time"]
    end
    
    Model --> SchemaRequest
    SchemaRequest --> GetCoreSchema
    GetCoreSchema --> WrapSchema
    
    Model --> InputValue
    InputValue --> CoreValidation
    CoreValidation --> CustomValidation
    CustomValidation --> FinalValue
    
    Model --> JSONSchemaRequest
    JSONSchemaRequest --> ImplicitSchema
```

**Sources:** [pydantic_extra_types/pendulum_dt.py:56-66](), [pydantic_extra_types/pendulum_dt.py:69-96]()

### Implementation Pattern

Each temporal type follows this pattern:

1. **Schema Definition**: `__get_pydantic_core_schema__` returns a wrapped validator combining Pydantic's native schema with custom validation [pydantic_extra_types/pendulum_dt.py:56-66]()
2. **Validation Logic**: `_validate` classmethod handles the custom parsing and conversion [pydantic_extra_types/pendulum_dt.py:69-96]()
3. **Serialization** (Duration only): Custom serialization schema for JSON output [pydantic_extra_types/pendulum_dt.py:252-258]()

## Usage Examples and Common Patterns

### Basic Model Definition

```python
from pydantic import BaseModel
from pydantic_extra_types.pendulum_dt import DateTime, Date, Time, Duration

class EventModel(BaseModel):
    start: DateTime
    end: DateTime
    date: Date
    time: Time
    duration: Duration
```

### Strict vs Non-Strict Mode

```python
# Default strict mode
class StrictModel(BaseModel):
    dt: DateTime  # Only accepts RFC 3339/ISO 8601

# Non-strict mode via inheritance
class DateTimeNonStrict(DateTime, strict=False):
    pass

class LenientModel(BaseModel):
    dt: DateTimeNonStrict  # Accepts dateutil-parseable formats
```

**Sources:** [tests/test_pendulum_dt.py:23-28]()

### Type Adapter Usage

For standalone validation without models:

```python
from pydantic import TypeAdapter

adapter = TypeAdapter(Duration)
duration = adapter.validate_python("P1DT25H")
json_str = adapter.dump_json(duration)  # Returns b'"P1DT25H"'
```

**Sources:** [tests/test_pendulum_dt.py:309-313](), [tests/test_pendulum_dt.py:504-508]()

## Error Handling

All temporal types raise `PydanticCustomError` with code `'value_error'` for invalid inputs:

| Type | Error Condition | Message |
|------|----------------|---------|
| DateTime | Not parseable as datetime | `"value is not a valid datetime"` |
| Date | Not parseable as date | `"value is not a valid date"` |
| Time | Not parseable as time | `"value is not a valid time"` |
| Duration | Not parseable as duration | `"value is not a valid duration"` |

Invalid inputs include:
- `None` values
- Malformed strings
- Special float values: `inf`, `-inf`, `nan`
- Wrong type strings (e.g., duration string for DateTime)

**Sources:** [pydantic_extra_types/pendulum_dt.py:96](), [pydantic_extra_types/pendulum_dt.py:158](), [pydantic_extra_types/pendulum_dt.py:217](), [pydantic_extra_types/pendulum_dt.py:366](), [tests/test_pendulum_dt.py:318-367]()

---

