<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-extra-types · page 7 Internationalization Types · fetched 2026-11-25 -->

# Internationalization Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [pydantic_extra_types/__init__.py](pydantic_extra_types/__init__.py)
- [pydantic_extra_types/currency_code.py](pydantic_extra_types/currency_code.py)
- [tests/test_currency_code.py](tests/test_currency_code.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)

</details>



## Purpose and Scope

This document covers the internationalization type validators provided by pydantic-extra-types for validating international standards including country codes, language codes, currency codes, and script codes. All types in this category depend on the `pycountry` library for accessing standardized ISO data.

For currency and banking-specific types like `ABARoutingNumber`, see [Financial Types](#4). For temporal timezone validation, see [Geographic and Location Types](#3).

---

## Overview

The internationalization types provide validation for standard international codes defined by various ISO specifications. These types leverage the `pycountry` library to access authoritative data from ISO standards and provide both validation and JSON schema generation with enumerated values.

### Type Categories

| Category | Types | ISO Standard | Purpose |
|----------|-------|--------------|---------|
| **Country Codes** | `CountryAlpha2`, `CountryAlpha3`, `CountryNumericCode`, `CountryShortName` | ISO 3166 | Validate country identifiers |
| **Language Codes** | `LanguageAlpha2`, `LanguageName`, `ISO639_3`, `ISO639_5` | ISO 639 | Validate language identifiers |
| **Currency Codes** | `ISO4217`, `Currency` | ISO 4217 | Validate currency codes |
| **Script Codes** | `ISO_15924` | ISO 15924 | Validate writing system codes |

Sources: [tests/test_json_schema.py:1-557]()

---

## Architecture and Integration

### Dependency on pycountry

All internationalization types require the `pycountry` package, which provides access to ISO standard databases. The types fail at import time if `pycountry` is not installed.

```mermaid
graph TB
    subgraph "pydantic-extra-types i18n Types"
        CountryTypes["Country Types<br/>CountryAlpha2<br/>CountryAlpha3<br/>CountryNumericCode<br/>CountryShortName"]
        
        LanguageTypes["Language Types<br/>LanguageAlpha2<br/>LanguageName<br/>ISO639_3<br/>ISO639_5"]
        
        CurrencyTypes["Currency Types<br/>ISO4217<br/>Currency"]
        
        ScriptTypes["Script Types<br/>ISO_15924"]
    end
    
    subgraph "pycountry Library"
        PyCountryDB["pycountry.countries"]
        PyLangDB["pycountry.languages"]
        PyLangFamDB["pycountry.language_families"]
        PyCurrDB["pycountry.currencies"]
        PyScriptDB["pycountry.scripts"]
    end
    
    subgraph "ISO Standards Data"
        ISO3166["ISO 3166<br/>Country Codes"]
        ISO639["ISO 639<br/>Language Codes"]
        ISO4217["ISO 4217<br/>Currency Codes"]
        ISO15924["ISO 15924<br/>Script Codes"]
    end
    
    CountryTypes -->|queries| PyCountryDB
    LanguageTypes -->|queries| PyLangDB
    LanguageTypes -->|queries| PyLangFamDB
    CurrencyTypes -->|queries| PyCurrDB
    ScriptTypes -->|queries| PyScriptDB
    
    PyCountryDB -->|implements| ISO3166
    PyLangDB -->|implements| ISO639
    PyLangFamDB -->|implements| ISO639
    PyCurrDB -->|implements| ISO4217
    PyScriptDB -->|implements| ISO15924
```

**Diagram: Internationalization Type Integration with pycountry**

The integration follows a consistent pattern: each type queries the appropriate `pycountry` database during initialization to build allowed value sets, then validates input against these sets at runtime.

Sources: [pydantic_extra_types/currency_code.py:10-16]()

---

## Validation Flow

### Common Validation Pattern

All internationalization types follow a similar validation pattern:

```mermaid
graph LR
    Input["Input String"] --> Normalize["Normalize<br/>uppercase/lowercase"]
    Normalize --> Validate["_validate()<br/>Check against<br/>pycountry data"]
    Validate -->|valid| Return["Return<br/>Normalized Value"]
    Validate -->|invalid| Error["PydanticCustomError"]
    
    Init["Class Initialization"] --> BuildSet["Build Allowed Set<br/>from pycountry"]
    BuildSet --> AllowedSet["allowed_currencies<br/>allowed_countries_list"]
    AllowedSet --> Validate
```

**Diagram: Common Validation Flow for i18n Types**

The validation process consists of:
1. **Initialization**: Build allowed value sets from `pycountry` databases
2. **Normalization**: Convert input to standard case (usually uppercase)
3. **Validation**: Check against allowed set
4. **Error or Return**: Either raise `PydanticCustomError` or return normalized value

Sources: [pydantic_extra_types/currency_code.py:56-75]()

---

## Country Types

Country types validate ISO 3166 country codes and names. The types map to the `pycountry.countries` database.

### Available Types

| Type | Pattern/Format | Example | Description |
|------|----------------|---------|-------------|
| `CountryAlpha2` | `^\\w{2}$` | `"US"` | Two-letter country code |
| `CountryAlpha3` | `^\\w{3}$` | `"USA"` | Three-letter country code |
| `CountryNumericCode` | `^[0-9]{3}$` | `"840"` | Three-digit numeric code |
| `CountryShortName` | string | `"United States"` | Country name |

### JSON Schema Generation

The country types generate JSON schemas with pattern validation:

```mermaid
graph TB
    subgraph "Country Type Schema Generation"
        CountryAlpha2Schema["CountryAlpha2<br/>__get_pydantic_json_schema__"]
        CountryAlpha3Schema["CountryAlpha3<br/>__get_pydantic_json_schema__"]
        CountryNumericSchema["CountryNumericCode<br/>__get_pydantic_json_schema__"]
        
        Schema2["type: string<br/>pattern: ^\\w{2}$"]
        Schema3["type: string<br/>pattern: ^\\w{3}$"]
        SchemaN["type: string<br/>pattern: ^[0-9]{3}$"]
    end
    
    CountryAlpha2Schema --> Schema2
    CountryAlpha3Schema --> Schema3
    CountryNumericSchema --> SchemaN
```

**Diagram: Country Type Schema Generation**

Sources: [tests/test_json_schema.py:88-136]()

---

## Language Types

Language types validate ISO 639 language codes and names. Different types map to different parts of the ISO 639 standard.

### Available Types

| Type | Format | Source Database | Example | Description |
|------|--------|-----------------|---------|-------------|
| `LanguageAlpha2` | 2 chars | `pycountry.languages` | `"en"` | ISO 639-1 two-letter code |
| `LanguageName` | string | `pycountry.languages` | `"English"` | Language name |
| `ISO639_3` | 3 chars | `pycountry.languages` | `"eng"` | ISO 639-3 three-letter code |
| `ISO639_5` | 3 chars | `pycountry.language_families` | `"afa"` | Language family code |

### ISO639_3 and ISO639_5 Implementation

The `ISO639_3` and `ISO639_5` types generate JSON schemas with enumerated valid values:

```mermaid
graph TB
    subgraph "Language Type Initialization"
        Init["Module Import"]
        
        BuildLangs["languages = [lang.alpha_3<br/>for lang in pycountry.languages]"]
        BuildFams["language_families = [lang.alpha_3<br/>for lang in pycountry.language_families]"]
        
        SortLangs["languages.sort()"]
        SortFams["language_families.sort()"]
    end
    
    subgraph "JSON Schema"
        ISO639_3Schema["ISO639_3 Schema:<br/>enum: languages<br/>minLength: 3<br/>maxLength: 3"]
        ISO639_5Schema["ISO639_5 Schema:<br/>enum: language_families<br/>minLength: 3<br/>maxLength: 3"]
    end
    
    Init --> BuildLangs
    Init --> BuildFams
    BuildLangs --> SortLangs
    BuildFams --> SortFams
    SortLangs --> ISO639_3Schema
    SortFams --> ISO639_5Schema
```

**Diagram: Language Type Enum Generation**

The language lists are built at module import time and sorted alphabetically for consistent JSON schema output.

Sources: [tests/test_json_schema.py:30-33](), [tests/test_json_schema.py:278-327]()

---

## Currency Types

Currency types validate ISO 4217 currency codes. Two variants are provided: one for all currencies and one for everyday use.

### Type Comparison

```mermaid
graph TB
    subgraph "ISO4217 Type"
        ISO4217Class["ISO4217<br/>pydantic_extra_types/currency_code.py"]
        AllCurrencies["allowed_currencies<br/>All ISO 4217 codes<br/>including XTS, XAU, etc."]
    end
    
    subgraph "Currency Type"
        CurrencyClass["Currency<br/>pydantic_extra_types/currency_code.py"]
        EverydayCurrencies["allowed_currencies<br/>Excludes:<br/>_CODES_FOR_BONDS_METAL_TESTING"]
    end
    
    subgraph "Excluded from Currency"
        ExcludedCodes["XTS - testing<br/>XAU - gold<br/>XAG - silver<br/>XPD - palladium<br/>XPT - platinum<br/>XBA/XBB/XBC/XBD - bonds<br/>XXX - no currency<br/>XDR - SDR"]
    end
    
    ISO4217Class --> AllCurrencies
    CurrencyClass --> EverydayCurrencies
    CurrencyClass -.excludes.-> ExcludedCodes
```

**Diagram: ISO4217 vs Currency Type Comparison**

### Implementation Details

The `Currency` type filters the full ISO 4217 list to exclude special codes:

| Code | Description | Category |
|------|-------------|----------|
| `XTS` | Testing | Testing |
| `XAU` | Gold | Precious Metal |
| `XAG` | Silver | Precious Metal |
| `XPD` | Palladium | Precious Metal |
| `XPT` | Platinum | Precious Metal |
| `XBA`-`XBD` | Bond Market Units | Bonds |
| `XXX` | No Currency | Special |
| `XDR` | Special Drawing Right | Special |

Sources: [pydantic_extra_types/currency_code.py:18-31](), [pydantic_extra_types/currency_code.py:112-115]()

### Validation Implementation

```mermaid
graph LR
    Input["currency_code: str"] --> Upper["currency_code.upper()"]
    Upper --> Check{"code in<br/>allowed_currencies?"}
    Check -->|Yes| Return["return currency_code"]
    Check -->|No| Error["PydanticCustomError:<br/>'ISO4217' or 'InvalidCurrency'"]
    
    Init["Class Init"] --> BuildList["allowed_countries_list =<br/>[country.alpha_3 for country<br/>in pycountry.currencies]"]
    BuildList --> Filter["Currency: filter out<br/>_CODES_FOR_BONDS_METAL_TESTING"]
    Filter --> MakeSet["allowed_currencies =<br/>set(allowed_countries_list)"]
    MakeSet --> Check
```

**Diagram: Currency Code Validation Flow**

The validation normalizes input to uppercase and checks against a pre-built set of allowed codes. The `Currency` type applies additional filtering during initialization.

Sources: [pydantic_extra_types/currency_code.py:56-75](), [pydantic_extra_types/currency_code.py:117-140]()

### Case Insensitivity

Both currency types normalize input to uppercase, allowing case-insensitive validation:

```python
# All these validate to 'USD'
model = Model(currency='USD')  # uppercase
model = Model(currency='usd')  # lowercase  
model = Model(currency='UsD')  # mixed
```

Sources: [tests/test_currency_code.py:28-31](), [tests/test_currency_code.py:47-50]()

---

## Script Types

The `ISO_15924` type validates ISO 15924 script codes (writing system codes).

### ISO_15924 Type

| Property | Value |
|----------|-------|
| **Standard** | ISO 15924 |
| **Format** | 4-character alphabetic code |
| **Example** | `"Latn"` (Latin), `"Cyrl"` (Cyrillic), `"Arab"` (Arabic) |
| **Source** | `pycountry.scripts` |
| **Schema** | Enum with all valid scripts, minLength=4, maxLength=4 |

### Script Code Initialization

```mermaid
graph TB
    Import["Module Import"] --> Query["scripts = [script.alpha_4<br/>for script in pycountry.scripts]"]
    Query --> Schema["JSON Schema:<br/>type: string<br/>enum: scripts<br/>minLength: 4<br/>maxLength: 4"]
    
    Schema --> Examples["Examples:<br/>'Latn' - Latin<br/>'Cyrl' - Cyrillic<br/>'Arab' - Arabic<br/>'Hani' - Han ideographs<br/>'Deva' - Devanagari"]
```

**Diagram: ISO_15924 Script Code Type**

The script list is built from `pycountry.scripts` at module import time and used to generate an enumerated JSON schema.

Sources: [tests/test_json_schema.py:43](), [tests/test_json_schema.py:363-378]()

---

## Pydantic Integration

### Core Schema Implementation

All internationalization types implement the standard Pydantic integration hooks:

```mermaid
graph TB
    subgraph "Type Class Implementation"
        ClassDef["class ISO4217(str)"]
        
        Validate["@classmethod<br/>_validate(cls, value, info)"]
        
        CoreSchema["@classmethod<br/>__get_pydantic_core_schema__(cls, source, handler)"]
        
        JSONSchema["@classmethod<br/>__get_pydantic_json_schema__(cls, schema, handler)"]
    end
    
    subgraph "Pydantic Core Integration"
        WithInfo["core_schema.with_info_after_validator_function"]
        StrSchema["core_schema.str_schema"]
    end
    
    subgraph "Schema Output"
        ValidationSchema["Validation Schema:<br/>str + length constraints + validator"]
        
        JSONSchemaOut["JSON Schema:<br/>type: string<br/>enum: [allowed values]<br/>minLength/maxLength"]
    end
    
    Validate --> WithInfo
    CoreSchema --> WithInfo
    CoreSchema --> StrSchema
    
    WithInfo --> ValidationSchema
    JSONSchema --> JSONSchemaOut
```

**Diagram: Pydantic Integration Pattern for i18n Types**

Sources: [pydantic_extra_types/currency_code.py:78-82](), [pydantic_extra_types/currency_code.py:84-90]()

### Core Schema Patterns

The types use `core_schema.with_info_after_validator_function` to wrap a base string schema with custom validation:

```python
# Pattern used by ISO4217, Currency, and similar types
@classmethod
def __get_pydantic_core_schema__(cls, _: type[Any], __: GetCoreSchemaHandler) -> core_schema.CoreSchema:
    return core_schema.with_info_after_validator_function(
        cls._validate,  # Custom validator method
        core_schema.str_schema(min_length=3, max_length=3),  # Base constraint
    )
```

This pattern:
1. Defines base constraints (string with length limits)
2. Applies custom validation logic via `_validate` method
3. Receives `ValidationInfo` for context-aware validation

Sources: [pydantic_extra_types/currency_code.py:78-82](), [pydantic_extra_types/currency_code.py:143-160]()

---

## JSON Schema Generation

### Schema Generation Strategy

The internationalization types generate JSON schemas that include enumerated valid values, making them ideal for API documentation and client code generation:

| Type Category | Schema Strategy | Example Properties |
|---------------|----------------|-------------------|
| **Pattern-based** | `CountryAlpha2`, `CountryAlpha3` | `pattern`, `minLength`, `maxLength` |
| **Enum-based** | `ISO639_3`, `ISO4217`, `ISO_15924` | `enum`, `minLength`, `maxLength` |
| **String-based** | `CountryShortName`, `LanguageName` | `type: string` only |

### Enum Schema Example

For types that expose complete enumerations:

```mermaid
graph LR
    Type["ISO639_3 Type"] --> Handler["handler(schema)"]
    Handler --> BaseSchema["Base JSON Schema:<br/>type: string"]
    
    ClassData["cls.allowed_countries_list<br/>(sorted list of codes)"] --> Update["json_schema.update()"]
    
    BaseSchema --> Update
    Update --> FinalSchema["Final Schema:<br/>type: string<br/>enum: [list of codes]<br/>minLength: 3<br/>maxLength: 3"]
```

**Diagram: Enum-based JSON Schema Generation**

The `__get_pydantic_json_schema__` method:
1. Calls the base handler to get initial schema
2. Updates schema with `enum` field containing all valid values
3. Returns complete schema for API documentation

Sources: [pydantic_extra_types/currency_code.py:84-90](), [pydantic_extra_types/currency_code.py:163-180]()

---

## Usage Examples

### Basic Country Validation

```python
from pydantic import BaseModel
from pydantic_extra_types.country import CountryAlpha2, CountryAlpha3

class Location(BaseModel):
    country_code: CountryAlpha2
    country_alpha3: CountryAlpha3

# Valid
loc = Location(country_code="US", country_alpha3="USA")

# Invalid - raises ValidationError
loc = Location(country_code="XX", country_alpha3="XYZ")
```

### Currency Code Validation

```python
from pydantic import BaseModel
from pydantic_extra_types.currency_code import ISO4217, Currency

class Transaction(BaseModel):
    amount: float
    currency: Currency  # Excludes precious metals and bonds

# Valid
txn = Transaction(amount=100.00, currency="USD")

# Invalid - XAU (gold) not allowed in Currency type
txn = Transaction(amount=100.00, currency="XAU")  # ValidationError
```

Sources: [pydantic_extra_types/currency_code.py:37-50](), [pydantic_extra_types/currency_code.py:96-109]()

### Language Code Validation

```python
from pydantic import BaseModel
from pydantic_extra_types.language_code import ISO639_3, LanguageAlpha2

class Content(BaseModel):
    language: LanguageAlpha2
    language_code: ISO639_3

# Valid
content = Content(language="en", language_code="eng")
```

### Script Code Validation

```python
from pydantic import BaseModel
from pydantic_extra_types.script_code import ISO_15924

class Text(BaseModel):
    content: str
    script: ISO_15924

# Valid
text = Text(content="Hello", script="Latn")  # Latin script
text = Text(content="Привет", script="Cyrl")  # Cyrillic script
```

---

## Error Handling

### Error Types

Each internationalization type raises `PydanticCustomError` with specific error codes:

| Type | Error Code | Message Template |
|------|-----------|------------------|
| `ISO4217` | `'ISO4217'` | "Invalid ISO 4217 currency code. See https://en.wikipedia.org/wiki/ISO_4217" |
| `Currency` | `'InvalidCurrency'` | "Invalid currency code. See https://en.wikipedia.org/wiki/ISO_4217 . Bonds, testing and precious metals codes are not allowed." |

### Error Example

```python
from pydantic import ValidationError

try:
    model = ISO4217CheckingModel(currency='OMG')
except ValidationError as e:
    # Error details include:
    # - type: 'ISO4217'
    # - input_value: 'OMG'
    # - input_type: str
    pass
```

Sources: [pydantic_extra_types/currency_code.py:72-74](), [tests/test_currency_code.py:53-62]()

---

## Installation Requirements

All internationalization types require the `pycountry` optional dependency:

```bash
# Install with pycountry support
pip install pydantic-extra-types[pycountry]

# Or install all optional dependencies
pip install pydantic-extra-types[all]
```

If `pycountry` is not installed, attempting to import these types will raise a `RuntimeError` with installation instructions.

Sources: [pydantic_extra_types/currency_code.py:10-16]()

---

## Testing and Schema Validation

The internationalization types have comprehensive test coverage including:

1. **Validation Tests**: Test all valid codes from `pycountry` databases
2. **Case Sensitivity Tests**: Verify uppercase normalization
3. **Error Tests**: Verify proper error messages for invalid codes
4. **Schema Tests**: Verify JSON schema generation matches expected patterns
5. **Forbidden Code Tests**: For `Currency` type, verify exclusion of special codes

Sources: [tests/test_currency_code.py:1-77](), [tests/test_json_schema.py:60-557]()

---

