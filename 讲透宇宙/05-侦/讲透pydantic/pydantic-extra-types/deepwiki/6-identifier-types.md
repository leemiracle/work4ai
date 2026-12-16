<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-extra-types · page 6 Identifier Types · fetched 2026-11-25 -->

# Identifier Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/isbn.py](pydantic_extra_types/isbn.py)
- [pydantic_extra_types/ulid.py](pydantic_extra_types/ulid.py)
- [tests/test_isbn.py](tests/test_isbn.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_ulid.py](tests/test_ulid.py)

</details>



This page documents the identifier validation types provided by pydantic-extra-types for validating various unique identifier formats including ISBN, ULID, Semantic Versions, and MongoDB Object IDs. These types ensure that identifiers used in your data models conform to their respective standards and specifications.

For detailed information about specific identifier types, see:
- [ISBN Validation](#6.1) - International Standard Book Numbers with automatic ISBN-10 to ISBN-13 conversion
- [ULID Type](#6.2) - Universally Unique Lexicographically Sortable Identifiers

For other unique identifiers like payment card numbers and routing numbers, see [Financial Types](#4).

## Overview of Identifier Types

The pydantic-extra-types library provides four primary identifier validation types, each designed to validate and normalize identifiers used in specific domains:

| Type | Purpose | Input Formats | Output Format | Optional Dependency |
|------|---------|---------------|---------------|---------------------|
| `ISBN` | Validates International Standard Book Numbers | ISBN-10, ISBN-13 strings | ISBN-13 string | None |
| `ULID` | Validates Universally Unique Lexicographically Sortable Identifiers | str, bytes, int, UUID | ULID object | `python-ulid` |
| `SemanticVersion` | Validates semantic version strings (e.g., 1.2.3) | Version string | Version string | `semver` |
| `MongoObjectId` | Validates MongoDB ObjectId format | 24-character hex string | 24-character hex string | None |

Sources: [pydantic_extra_types/isbn.py:46-63](), [pydantic_extra_types/ulid.py:26-32](), [tests/test_json_schema.py:16-28]()

## Identifier Type Architecture

```mermaid
graph TB
    subgraph "Identifier Types Package Structure"
        ISBN["ISBN<br/>(pydantic_extra_types/isbn.py)"]
        ULID["ULID<br/>(pydantic_extra_types/ulid.py)"]
        SemanticVersion["SemanticVersion<br/>(pydantic_extra_types/semantic_version.py)"]
        MongoObjectId["MongoObjectId<br/>(pydantic_extra_types/mongo_object_id.py)"]
    end
    
    subgraph "External Dependencies"
        PythonULID["python-ulid<br/>_ULID class"]
        Semver["semver library<br/>Version parsing"]
    end
    
    subgraph "Pydantic Integration"
        CoreSchema["pydantic_core.core_schema<br/>Schema definitions"]
        ValidationEngine["Pydantic Validation Engine"]
    end
    
    subgraph "Validation Methods"
        ISBNValidation["ISBN Validation<br/>• isbn10_digit_calc<br/>• isbn13_digit_calc<br/>• validate_isbn_format<br/>• convert_isbn10_to_isbn13"]
        ULIDValidation["ULID Validation<br/>• _validate_ulid<br/>• from_int/from_str/from_uuid/from_bytes"]
        SemanticValidation["Semantic Version<br/>• Regex pattern validation"]
        MongoValidation["MongoDB ObjectId<br/>• Length validation<br/>• Hex character validation"]
    end
    
    ISBN --> ISBNValidation
    ULID --> ULIDValidation
    SemanticVersion --> SemanticValidation
    MongoObjectId --> MongoValidation
    
    ULIDValidation --> PythonULID
    SemanticValidation --> Semver
    
    ISBN --> CoreSchema
    ULID --> CoreSchema
    SemanticVersion --> CoreSchema
    MongoObjectId --> CoreSchema
    
    CoreSchema --> ValidationEngine
    
    ISBNValidation --> ValidationEngine
    ULIDValidation --> ValidationEngine
    SemanticValidation --> ValidationEngine
    MongoValidation --> ValidationEngine
```

Sources: [pydantic_extra_types/isbn.py:1-147](), [pydantic_extra_types/ulid.py:1-68](), [tests/test_json_schema.py:236-267](), [tests/test_json_schema.py:382-394](), [tests/test_json_schema.py:533-547]()

## Common Integration Pattern

All identifier types follow the same Pydantic integration pattern by implementing the `__get_pydantic_core_schema__` class method. This method defines how Pydantic validates and processes the identifier during model construction:

```python
@classmethod
def __get_pydantic_core_schema__(cls, source: type[Any], handler: GetCoreSchemaHandler) -> core_schema.CoreSchema:
    # Returns a CoreSchema that defines validation logic
```

The validation typically follows this flow:

```mermaid
graph LR
    Input["Input Value<br/>(str, int, bytes, etc.)"]
    Schema["CoreSchema<br/>Type definitions"]
    Validator["Custom Validator<br/>_validate method"]
    DomainLogic["Domain-Specific Logic<br/>Check digits, format validation"]
    Output["Validated Identifier<br/>Normalized format"]
    Error["PydanticCustomError<br/>Validation failure"]
    
    Input --> Schema
    Schema --> Validator
    Validator --> DomainLogic
    DomainLogic --> Output
    DomainLogic --> Error
```

Sources: [pydantic_extra_types/isbn.py:66-80](), [pydantic_extra_types/ulid.py:34-47]()

## ISBN - International Standard Book Number

The `ISBN` type validates and normalizes International Standard Book Numbers, automatically converting ISBN-10 format to ISBN-13 format. The implementation is located in [pydantic_extra_types/isbn.py]().

### Key Features

- **Automatic Conversion**: ISBN-10 inputs are automatically converted to ISBN-13 format
- **Check Digit Validation**: Validates the check digit using the Luhn-like algorithms for both ISBN-10 and ISBN-13
- **Format Validation**: Ensures proper length and character composition

### Validation Process

```mermaid
graph TD
    Input["Input ISBN String"]
    LengthCheck{"Length == 10 or 13?"}
    ISBN10Path["ISBN-10 Validation Path"]
    ISBN13Path["ISBN-13 Validation Path"]
    
    ISBN10Digits["Validate first 9 digits<br/>Last digit can be 'X'"]
    ISBN10Check["Calculate check digit<br/>isbn10_digit_calc"]
    ISBN10Match{"Check digit matches?"}
    Convert["Convert to ISBN-13<br/>convert_isbn10_to_isbn13"]
    
    ISBN13Digits["Validate all 13 digits"]
    ISBN13Prefix{"Starts with 978 or 979?"}
    ISBN13Check["Calculate check digit<br/>isbn13_digit_calc"]
    ISBN13Match{"Check digit matches?"}
    
    Success["Return ISBN-13"]
    Error["PydanticCustomError"]
    
    Input --> LengthCheck
    LengthCheck -->|"10"| ISBN10Path
    LengthCheck -->|"13"| ISBN13Path
    LengthCheck -->|"other"| Error
    
    ISBN10Path --> ISBN10Digits
    ISBN10Digits --> ISBN10Check
    ISBN10Check --> ISBN10Match
    ISBN10Match -->|"yes"| Convert
    ISBN10Match -->|"no"| Error
    Convert --> Success
    
    ISBN13Path --> ISBN13Digits
    ISBN13Digits --> ISBN13Prefix
    ISBN13Prefix -->|"yes"| ISBN13Check
    ISBN13Prefix -->|"no"| Error
    ISBN13Check --> ISBN13Match
    ISBN13Match -->|"yes"| Success
    ISBN13Match -->|"no"| Error
```

Sources: [pydantic_extra_types/isbn.py:15-147](), [tests/test_isbn.py:13-156]()

### Example Usage

```python
from pydantic import BaseModel
from pydantic_extra_types.isbn import ISBN

class Book(BaseModel):
    isbn: ISBN

# ISBN-10 is automatically converted to ISBN-13
book = Book(isbn='8537809667')
print(book.isbn)  # Output: 9788537809662

# ISBN-13 is validated and preserved
book = Book(isbn='9788537809662')
print(book.isbn)  # Output: 9788537809662
```

Sources: [pydantic_extra_types/isbn.py:49-62](), [tests/test_isbn.py:9-11]()

For comprehensive documentation including check digit algorithms and error handling, see [ISBN Validation](#6.1).

## ULID - Universally Unique Lexicographically Sortable Identifier

The `ULID` type wraps the `python-ulid` library to provide validation and conversion for ULIDs. The implementation is located in [pydantic_extra_types/ulid.py]().

### Key Features

- **Multiple Input Formats**: Accepts `str`, `bytes`, `int`, `uuid.UUID`, or `_ULID` objects
- **Lexicographic Sorting**: ULIDs are lexicographically sortable when encoded as strings
- **Timestamp Embedded**: Contains a timestamp component for temporal ordering
- **128-bit Identifiers**: Provides the same size as UUIDs with better properties

### Input Format Support

```mermaid
graph LR
    subgraph "Input Formats"
        StrInput["String<br/>'01BTGNYV6HRNK8K8VKZASZCFPE'"]
        IntInput["Integer<br/>109667145845879622871206540411193812282"]
        BytesInput["Bytes<br/>16-byte binary"]
        UUIDInput["UUID<br/>uuid.UUID object"]
        ULIDInput["_ULID<br/>python-ulid object"]
        BoolInput["Boolean<br/>(rejected)"]
    end
    
    subgraph "Conversion Methods"
        FromStr["_ULID.from_str()"]
        FromInt["_ULID.from_int()"]
        FromBytes["_ULID.from_bytes()"]
        FromUUID["_ULID.from_uuid()"]
        Direct["Direct passthrough"]
    end
    
    ValidatedULID["Validated ULID Object<br/>pydantic_extra_types.ulid.ULID"]
    Error["PydanticCustomError<br/>ulid_format"]
    
    StrInput --> FromStr
    IntInput --> FromInt
    BytesInput --> FromBytes
    UUIDInput --> FromUUID
    ULIDInput --> Direct
    BoolInput --> Error
    
    FromStr --> ValidatedULID
    FromInt --> ValidatedULID
    FromBytes --> ValidatedULID
    FromUUID --> ValidatedULID
    Direct --> ValidatedULID
```

Sources: [pydantic_extra_types/ulid.py:49-68](), [tests/test_ulid.py:22-54]()

### Example Usage

```python
from pydantic import BaseModel
from pydantic_extra_types.ulid import ULID

class Something(BaseModel):
    ulid: ULID

# String format
obj = Something(ulid='01BTGNYV6HRNK8K8VKZASZCFPE')

# Integer format
obj = Something(ulid=109667145845879622871206540411193812282)

# UUID format
import uuid
obj = Something(ulid=uuid.UUID('0196FEB3-9C99-8D8C-B3F3-4301C5E9DCE1'))
```

Sources: [tests/test_ulid.py:18-20](), [tests/test_ulid.py:22-54]()

For detailed information about ULID properties, timestamp extraction, and integration patterns, see [ULID Type](#6.2).

## SemanticVersion - Semantic Versioning

The `SemanticVersion` type validates version strings according to the Semantic Versioning 2.0.0 specification. The implementation uses the `semver` library for parsing and validation.

### Validation Pattern

SemanticVersion uses a comprehensive regular expression pattern to validate version strings:

```
^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$
```

This pattern validates:
- **Major.Minor.Patch**: Three numeric components (e.g., `1.2.3`)
- **Pre-release versions**: Optional pre-release identifiers after a hyphen (e.g., `1.2.3-alpha.1`)
- **Build metadata**: Optional build metadata after a plus sign (e.g., `1.2.3+build.123`)

Sources: [tests/test_json_schema.py:381-394](), [pydantic_extra_types/semantic_version.py]()

### Example Usage

```python
from pydantic import BaseModel
from pydantic_extra_types.semantic_version import SemanticVersion

class Release(BaseModel):
    version: SemanticVersion

# Valid versions
release = Release(version='1.0.0')
release = Release(version='2.1.3-alpha.1')
release = Release(version='1.0.0+build.456')
```

## MongoObjectId - MongoDB Object Identifier

The `MongoObjectId` type validates MongoDB ObjectId strings, which are 24-character hexadecimal strings used as unique identifiers in MongoDB databases.

### Validation Rules

- **Fixed Length**: Must be exactly 24 characters
- **Hexadecimal**: All characters must be valid hexadecimal digits (0-9, a-f, A-F)

### JSON Schema

The `MongoObjectId` type generates JSON schema with strict length constraints:

```json
{
  "type": "string",
  "minLength": 24,
  "maxLength": 24
}
```

Sources: [tests/test_json_schema.py:533-547](), [pydantic_extra_types/mongo_object_id.py]()

### Example Usage

```python
from pydantic import BaseModel
from pydantic_extra_types.mongo_object_id import MongoObjectId

class Document(BaseModel):
    id: MongoObjectId

# Valid ObjectId (24 hex characters)
doc = Document(id='507f1f77bcf86cd799439011')
```

## JSON Schema Generation

All identifier types implement `__get_pydantic_json_schema__` to generate appropriate JSON schemas for API documentation and validation:

| Type | JSON Schema Format | Additional Properties |
|------|-------------------|----------------------|
| `ISBN` | `{"type": "string"}` | No specific format annotation |
| `ULID` | `{"anyOf": [...]}` | Multiple formats: integer, binary string, string, UUID |
| `SemanticVersion` | `{"type": "string", "pattern": "..."}` | Regex pattern validation |
| `MongoObjectId` | `{"type": "string", "minLength": 24, "maxLength": 24}` | Fixed length constraint |

### ULID JSON Schema Example

The `ULID` type generates a union schema supporting all input formats:

```json
{
  "anyOf": [
    {"type": "integer"},
    {"type": "string", "format": "binary"},
    {"type": "string"},
    {"type": "string", "format": "uuid"}
  ]
}
```

Sources: [tests/test_json_schema.py:236-253](), [tests/test_ulid.py:65-98]()

## Error Handling

Each identifier type raises specific `PydanticCustomError` instances with descriptive error codes:

| Type | Error Codes | Description |
|------|-------------|-------------|
| `ISBN` | `isbn_length` | Length must be 10 or 13 digits |
| | `isbn10_invalid_characters` | First 9 digits must be integers |
| | `isbn13_invalid_characters` | All 13 digits must be integers |
| | `isbn_invalid_early_characters` | ISBN-13 must start with 978 or 979 |
| | `isbn_invalid_digit_check_isbn10/isbn13` | Check digit validation failed |
| `ULID` | `ulid_format` | Unrecognized format or invalid value |

Sources: [pydantic_extra_types/isbn.py:113-129](), [pydantic_extra_types/ulid.py:53-66]()

## Usage in Models

All identifier types can be used directly as field annotations in Pydantic models:

```python
from pydantic import BaseModel
from pydantic_extra_types.isbn import ISBN
from pydantic_extra_types.ulid import ULID
from pydantic_extra_types.semantic_version import SemanticVersion
from pydantic_extra_types.mongo_object_id import MongoObjectId

class Product(BaseModel):
    id: ULID
    version: SemanticVersion
    isbn: ISBN | None = None
    mongo_id: MongoObjectId | None = None
```

The types integrate seamlessly with Pydantic's validation pipeline, serialization, and JSON schema generation.

Sources: [tests/test_isbn.py:9-11](), [tests/test_ulid.py:18-20](), [tests/test_json_schema.py:553-556]()

---

