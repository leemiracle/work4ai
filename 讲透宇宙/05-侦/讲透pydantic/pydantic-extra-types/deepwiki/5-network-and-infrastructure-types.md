<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-extra-types · page 5 Network and Infrastructure Types · fetched 2026-11-25 -->

# Network and Infrastructure Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/domain.py](pydantic_extra_types/domain.py)
- [pydantic_extra_types/mac_address.py](pydantic_extra_types/mac_address.py)
- [pydantic_extra_types/phone_numbers.py](pydantic_extra_types/phone_numbers.py)
- [tests/test_domain.py](tests/test_domain.py)
- [tests/test_mac_address.py](tests/test_mac_address.py)

</details>



This page provides an overview of types for validating network addresses, infrastructure paths, and communication identifiers. These types enable validation of phone numbers, MAC addresses, domain names, and cloud storage paths within Pydantic models.

**Scope**: This page covers the architecture, common patterns, and integration of all network and infrastructure types. For detailed documentation of specific types, see:
- [Phone Number Validation](#5.1) - PhoneNumber type and regional validators
- [MAC Address Validation](#5.2) - MacAddress type for hardware addresses  
- [Domain and Path Types](#5.3) - DomainStr and S3Path types

## Type Overview

The network and infrastructure category provides four main types, each handling a distinct validation domain:

| Type | Purpose | External Dependency | Module |
|------|---------|---------------------|--------|
| `PhoneNumber` | International phone number validation with regional support | `phonenumbers` | `pydantic_extra_types.phone_numbers` |
| `PhoneNumberValidator` | Annotated validator for phone numbers with configurable formatting | `phonenumbers` | `pydantic_extra_types.phone_numbers` |
| `MacAddress` | Hardware address validation (IEEE 802, EUI-48, EUI-64) | None | `pydantic_extra_types.mac_address` |
| `DomainStr` | Domain name validation with internationalized domain support | None | `pydantic_extra_types.domain` |

Sources: [pydantic_extra_types/phone_numbers.py:1-246](), [pydantic_extra_types/mac_address.py:1-107](), [pydantic_extra_types/domain.py:1-62]()

## Architecture

### Type Category Structure

```mermaid
graph TB
    subgraph NetworkTypes["Network and Infrastructure Types"]
        PhoneNumber["PhoneNumber<br/>(phone_numbers.py:28-138)"]
        PhoneNumberValidator["PhoneNumberValidator<br/>(phone_numbers.py:140-246)"]
        MacAddress["MacAddress<br/>(mac_address.py:16-107)"]
        DomainStr["DomainStr<br/>(domain.py:14-62)"]
    end
    
    subgraph ExternalLibs["External Dependencies"]
        Phonenumbers["phonenumbers<br/>Google libphonenumber port"]
        NoExternal["No external dependencies"]
    end
    
    subgraph PydanticCore["Pydantic Integration"]
        CoreSchema["core_schema.with_info_after_validator_function<br/>core_schema.no_info_before_validator_function<br/>core_schema.str_schema"]
        JSONSchema["__get_pydantic_json_schema__<br/>format annotations"]
    end
    
    PhoneNumber --> Phonenumbers
    PhoneNumberValidator --> Phonenumbers
    MacAddress --> NoExternal
    DomainStr --> NoExternal
    
    PhoneNumber --> CoreSchema
    PhoneNumberValidator --> CoreSchema
    MacAddress --> CoreSchema
    DomainStr --> CoreSchema
    
    PhoneNumber --> JSONSchema
    PhoneNumberValidator --> JSONSchema
    MacAddress -.->|"no custom JSON schema"| JSONSchema
    DomainStr -.->|"no custom JSON schema"| JSONSchema
```

Sources: [pydantic_extra_types/phone_numbers.py:18-25](), [pydantic_extra_types/mac_address.py:1-3](), [pydantic_extra_types/domain.py:1-3]()

### Validation Pipeline Architecture

Each network type follows a consistent validation pattern, though implementation details vary. The following diagram shows how validation flows through the Pydantic integration layer:

```mermaid
graph LR
    subgraph UserCode["User Model"]
        Model["BaseModel with<br/>phone: PhoneNumber<br/>mac: MacAddress<br/>domain: DomainStr"]
    end
    
    subgraph ValidationLayer["Validation Layer"]
        CoreSchema["__get_pydantic_core_schema__"]
        Validator["_validate or validate"]
        
        subgraph TypeSpecific["Type-Specific Logic"]
            PhoneLogic["PhoneNumber._validate<br/>(phone_numbers.py:117-131)"]
            MacLogic["MacAddress._validate<br/>(mac_address.py:53-64)"]
            DomainLogic["DomainStr._validate<br/>(domain.py:36-47)"]
        end
    end
    
    subgraph DomainValidation["Domain Validation"]
        PhoneParse["phonenumbers.parse<br/>phonenumbers.is_valid_number<br/>phonenumbers.format_number"]
        MacParse["MacAddress.validate_mac_address<br/>(mac_address.py:67-106)"]
        DomainRegex["Regex pattern match<br/>_domain_re_pattern"]
    end
    
    Model --> CoreSchema
    CoreSchema --> Validator
    Validator --> PhoneLogic
    Validator --> MacLogic
    Validator --> DomainLogic
    
    PhoneLogic --> PhoneParse
    MacLogic --> MacParse
    DomainLogic --> DomainRegex
    
    PhoneParse -->|"formatted string"| Model
    MacParse -->|"normalized MAC"| Model
    DomainRegex -->|"validated domain"| Model
```

Sources: [pydantic_extra_types/phone_numbers.py:110-131](), [pydantic_extra_types/mac_address.py:36-64](), [pydantic_extra_types/domain.py:50-54]()

## PhoneNumber Types

The phone number validation system provides two complementary approaches: a class-based type with configurable defaults through subclassing, and an annotation-based validator for flexible configuration per field.

### PhoneNumber Class

The `PhoneNumber` class [pydantic_extra_types/phone_numbers.py:28-138]() extends `str` and provides class-level configuration:

| Configuration | Default | Purpose |
|---------------|---------|---------|
| `default_region_code` | `None` | Region for parsing numbers without international prefix |
| `supported_regions` | `[]` | Allowed regions (empty = all regions) |
| `phone_format` | `'RFC3966'` | Output format (RFC3966, E164, NATIONAL, INTERNATIONAL) |

The validation process [pydantic_extra_types/phone_numbers.py:117-131]():
1. Parse input using `phonenumbers.parse()` with `default_region_code`
2. Validate using `phonenumbers.is_valid_number()`
3. Check region support if `supported_regions` is specified
4. Format output using `phonenumbers.format_number()` with `phone_format`

### PhoneNumberValidator Annotation

The `PhoneNumberValidator` dataclass [pydantic_extra_types/phone_numbers.py:140-246]() provides an `Annotated` approach with per-field configuration:

```python
# Example from documentation
Annotated[Union[str, phonenumbers.PhoneNumber], PhoneNumberValidator(
    default_region='US',
    number_format='E164',
    supported_regions=['US', 'CA']
)]
```

Key differences from `PhoneNumber` class:
- Accepts both `str` and `phonenumbers.PhoneNumber` objects [pydantic_extra_types/phone_numbers.py:203-208]()
- Uses `core_schema.no_info_before_validator_function` instead of `with_info_after_validator_function`
- Validation occurs in `_parse` static method [pydantic_extra_types/phone_numbers.py:193-223]()
- Validates configuration in `__post_init__` [pydantic_extra_types/phone_numbers.py:177-191]()

Both approaches add `{'format': 'phone'}` to JSON schema [pydantic_extra_types/phone_numbers.py:102-107](), [pydantic_extra_types/phone_numbers.py:236-242]().

Sources: [pydantic_extra_types/phone_numbers.py:28-246]()

## MacAddress Type

The `MacAddress` type [pydantic_extra_types/mac_address.py:16-107]() validates and normalizes hardware addresses in multiple formats.

### Supported Formats

The validator [pydantic_extra_types/mac_address.py:67-106]() supports three separator styles:

| Separator | Chunk Length | Example | Format Name |
|-----------|--------------|---------|-------------|
| `:` (colon) | 2 hex chars | `00:00:5e:00:53:01` | IEEE 802 MAC-48 |
| `-` (hyphen) | 2 hex chars | `00-00-5e-00-53-01` | Windows style |
| `.` (dot) | 4 hex chars | `0000.5e00.5301` | Cisco style |

### Validation Logic

The `validate_mac_address` method [pydantic_extra_types/mac_address.py:67-106]() implements:

1. **Length check**: Minimum 14 characters [pydantic_extra_types/mac_address.py:70-75]()
2. **Separator detection**: Identifies format by finding `:`, `-`, or `.` [pydantic_extra_types/mac_address.py:77-79]()
3. **Chunk validation**: Verifies consistent chunk lengths [pydantic_extra_types/mac_address.py:81-86]()
4. **Byte count validation**: Checks total bytes against `ALLOWED_CHUNK_COUNTS = (6, 8, 20)` [pydantic_extra_types/mac_address.py:13]()
5. **Hex parsing**: Converts chunks to hex bytes [pydantic_extra_types/mac_address.py:96-102]()
6. **Normalization**: Returns colon-separated format [pydantic_extra_types/mac_address.py:104]()

The constant `ALLOWED_CHUNK_COUNTS` [pydantic_extra_types/mac_address.py:13]() enforces:
- 6 bytes: Standard MAC-48 / EUI-48
- 8 bytes: EUI-64
- 20 bytes: 20-octet format

Sources: [pydantic_extra_types/mac_address.py:16-107]()

## DomainStr Type

The `DomainStr` type [pydantic_extra_types/domain.py:14-62]() validates internet domain names using regex pattern matching.

### Validation Pattern

The regex pattern [pydantic_extra_types/domain.py:17-19]() enforces:

```python
_domain_re_pattern = (
    r'(?=^.{1,253}$)'  # Total length 1-253 characters
    r'(^((?!-)[a-zA-Z0-9-]{1,63}(?<!-)\.)+' # Labels: no leading/trailing hyphens, max 63 chars
    r'([a-zA-Z]{2,63}|xn--[a-zA-Z0-9]{2,59})$)'  # TLD: alphabetic or internationalized (punycode)
)
```

### Validation Steps

The `_validate` method [pydantic_extra_types/domain.py:36-47]() performs:

1. **Type check**: Must be string [pydantic_extra_types/domain.py:37-38]()
2. **Normalization**: Strip whitespace and convert to lowercase [pydantic_extra_types/domain.py:40]()
3. **Length check**: 1-253 characters total [pydantic_extra_types/domain.py:41-42]()
4. **Pattern match**: Validate against `_domain_re_pattern` [pydantic_extra_types/domain.py:44-45]()

The pattern supports internationalized domains via punycode (`xn--` prefix), as tested in [tests/test_domain.py:81-87]().

Sources: [pydantic_extra_types/domain.py:14-62](), [tests/test_domain.py:81-87]()

## Common Integration Patterns

All network types implement the core Pydantic integration hooks, though with variations:

```mermaid
graph TB
    subgraph PydanticHooks["Pydantic Integration Hooks"]
        GetCoreSchema["__get_pydantic_core_schema__"]
        GetJSONSchema["__get_pydantic_json_schema__"]
    end
    
    subgraph ValidatorTypes["Validator Function Types"]
        WithInfo["core_schema.with_info_after_validator_function<br/>Used by: PhoneNumber"]
        BeforeInfo["core_schema.with_info_before_validator_function<br/>Used by: MacAddress, DomainStr"]
        NoInfo["core_schema.no_info_before_validator_function<br/>Used by: PhoneNumberValidator"]
    end
    
    subgraph BaseSchema["Base Schema"]
        StrSchema["core_schema.str_schema()<br/>All types validate to/from string"]
    end
    
    GetCoreSchema --> WithInfo
    GetCoreSchema --> BeforeInfo
    GetCoreSchema --> NoInfo
    
    WithInfo --> StrSchema
    BeforeInfo --> StrSchema
    NoInfo --> StrSchema
    
    GetJSONSchema -->|"PhoneNumber types"| FormatPhone["format: 'phone'"]
    GetJSONSchema -->|"MacAddress, DomainStr"| NoCustom["No custom JSON schema"]
```

### Validator Function Selection

The choice of validator function type depends on whether validation needs access to `ValidationInfo`:

| Validator Type | Needs ValidationInfo | Info Parameter Position | Used By |
|----------------|---------------------|-------------------------|---------|
| `with_info_after_validator_function` | Yes | After value parameter | `PhoneNumber._validate` [pydantic_extra_types/phone_numbers.py:111-114]() |
| `with_info_before_validator_function` | Yes | After value parameter | `MacAddress._validate` [pydantic_extra_types/mac_address.py:47-50]() |
| `no_info_before_validator_function` | No | Not provided | `PhoneNumberValidator._parse` [pydantic_extra_types/phone_numbers.py:226-234]() |

All network types use `core_schema.str_schema()` as their base schema since they validate string representations.

Sources: [pydantic_extra_types/phone_numbers.py:110-114](), [pydantic_extra_types/mac_address.py:47-50](), [pydantic_extra_types/domain.py:50-54]()

## Error Handling Patterns

Network types use `PydanticCustomError` for validation failures with consistent error codes:

```mermaid
graph LR
    subgraph ErrorTypes["Error Categories"]
        ValueErrors["value_error<br/>Generic validation failure"]
        FormatErrors["Format-specific errors"]
        LengthErrors["Length validation errors"]
    end
    
    subgraph PhoneErrors["PhoneNumber Errors"]
        PhoneValue["value_error:<br/>'not a valid phone number'"]
        PhoneRegion["value_error:<br/>'not from supported region'"]
    end
    
    subgraph MacErrors["MacAddress Errors"]
        MacLen["mac_address_len:<br/>Length requirements"]
        MacFormat["mac_address_format:<br/>Format requirements"]
    end
    
    subgraph DomainErrors["DomainStr Errors"]
        DomainType["domain_type:<br/>'Value must be string'"]
        DomainLength["domain_length:<br/>'Between 1-253 chars'"]
        DomainFormat["domain_format:<br/>'Invalid domain format'"]
    end
    
    ValueErrors -.-> PhoneValue
    ValueErrors -.-> PhoneRegion
    LengthErrors -.-> MacLen
    FormatErrors -.-> MacFormat
    ValueErrors -.-> DomainType
    LengthErrors -.-> DomainLength
    FormatErrors -.-> DomainFormat
```

### Error Context

Some error types include context data for detailed error messages:

- `MacAddress` length errors include `mac_address` and `required_length` context [pydantic_extra_types/mac_address.py:71-75]()
- Test verification shows error structure: [tests/test_mac_address.py:136-144]()

Sources: [pydantic_extra_types/phone_numbers.py:121-129](), [pydantic_extra_types/mac_address.py:71-106](), [pydantic_extra_types/domain.py:38-45]()

## Usage Examples

### Basic Model Definition

All network types can be used directly as field types:

```python
# Example pattern (not new code)
class Contact(BaseModel):
    phone: PhoneNumber           # Uses default configuration
    mac: MacAddress              # Validates hardware address
    website: DomainStr           # Validates domain name
```

### Customization Through Subclassing

Network types that extend `str` can be customized via subclassing:

```python
# PhoneNumber subclass pattern from documentation
class USPhone(PhoneNumber):
    default_region_code = 'US'
    supported_regions = ['US']
    phone_format = 'NATIONAL'
```

This pattern is demonstrated in [pydantic_extra_types/phone_numbers.py:54-68]().

### Customization Through Annotation

The `PhoneNumberValidator` enables per-field configuration:

```python
# Annotation pattern from documentation
from typing import Annotated, Union
import phonenumbers

E164NumberType = Annotated[
    Union[str, phonenumbers.PhoneNumber], 
    PhoneNumberValidator(number_format='E164')
]
```

This pattern is shown in [pydantic_extra_types/phone_numbers.py:72-88]().

Sources: [pydantic_extra_types/phone_numbers.py:36-88](), [pydantic_extra_types/mac_address.py:19-32](), [pydantic_extra_types/domain.py:14-62]()

## Testing Coverage

The network types have comprehensive test suites covering format variations and edge cases:

| Type | Test File | Key Test Areas |
|------|-----------|----------------|
| PhoneNumber | Not provided in files | Regional validation, formatting |
| MacAddress | [tests/test_mac_address.py:1-145]() | Format variations, length validation, type checking |
| DomainStr | [tests/test_domain.py:1-99]() | Valid domains, punycode, length limits, invalid formats |

### MacAddress Test Coverage

The MAC address tests [tests/test_mac_address.py:13-67]() verify:
- Three separator formats (`:`, `-`, `.`)
- Three length variants (6, 8, 20 bytes)
- Format normalization to colon-separated output
- Invalid character detection
- Length boundary conditions

Test parametrization covers 59 test cases across format, length, and type validation.

### DomainStr Test Coverage  

The domain tests [tests/test_domain.py:13-99]() verify:
- Valid domain formats including multiple subdomains [tests/test_domain.py:13-20]()
- Invalid formats (missing TLD, trailing dots, special characters) [tests/test_domain.py:22-32]()
- Length boundary testing around 253-character limit [tests/test_domain.py:34-39]()
- Internationalized domains with punycode [tests/test_domain.py:81-87]()
- Type validation for non-string inputs [tests/test_domain.py:75-78]()

Sources: [tests/test_mac_address.py:1-145](), [tests/test_domain.py:1-99]()

## Related Types

The network and infrastructure category is related to but distinct from other type categories:

- For geographic types like coordinates and timezones, see [Geographic and Location Types](#3)
- For identifier types like ULID and ISBN, see [Identifier Types](#6)
- For string format validators like Color, see [Format Validators](#8)

These categories share similar Pydantic integration patterns but serve different validation domains.

---

