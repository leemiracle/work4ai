<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-extra-types · page 4 Financial Types · fetched 2026-11-25 -->

# Financial Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/currency_code.py](pydantic_extra_types/currency_code.py)
- [pydantic_extra_types/payment.py](pydantic_extra_types/payment.py)
- [tests/test_currency_code.py](tests/test_currency_code.py)
- [tests/test_phone_numbers.py](tests/test_phone_numbers.py)
- [tests/test_phone_numbers_validator.py](tests/test_phone_numbers_validator.py)
- [tests/test_routing_number.py](tests/test_routing_number.py)
- [tests/test_types_payment.py](tests/test_types_payment.py)

</details>



This document provides an overview of the financial validation types available in pydantic-extra-types. These types enable validation of payment cards, currency codes, and banking identifiers within Pydantic models.

For detailed information on specific financial types, see:
- Payment card validation: [Payment Card Validation](#4.1)
- Currency codes and routing numbers: [Currency and Banking Codes](#4.2)

## Purpose and Scope

The financial types module provides specialized Pydantic field types for validating financial data with industry-standard algorithms and specifications. These types handle:

- **Payment card numbers** with Luhn algorithm validation and brand detection
- **Currency codes** conforming to ISO 4217 standards
- **ABA routing numbers** with checksum validation for US banking

All financial types inherit from `str` and integrate seamlessly with Pydantic's validation framework, providing automatic validation, serialization, and JSON schema generation.

## Available Financial Types

| Type | Module | Purpose | Key Validation |
|------|--------|---------|----------------|
| `PaymentCardNumber` | `pydantic_extra_types.payment` | Credit/debit card numbers | Luhn algorithm, brand detection, length validation |
| `PaymentCardBrand` | `pydantic_extra_types.payment` | Card brand enumeration | 13 supported card brands |
| `ISO4217` | `pydantic_extra_types.currency_code` | ISO 4217 currency codes | All valid ISO 4217 codes including bonds/metals |
| `Currency` | `pydantic_extra_types.currency_code` | Common currency codes | ISO 4217 excluding bonds, testing codes, precious metals |
| `ABARoutingNumber` | `pydantic_extra_types.routing_number` | US bank routing numbers | Checksum validation per ABA standard |

Sources: [pydantic_extra_types/payment.py:1-228](), [pydantic_extra_types/currency_code.py:1-181]()

## Financial Types Architecture

```mermaid
graph TB
    subgraph "Financial Type Categories"
        Payment["Payment Card Types<br/>pydantic_extra_types.payment"]
        Currency["Currency Types<br/>pydantic_extra_types.currency_code"]
        Banking["Banking Identifiers<br/>pydantic_extra_types.routing_number"]
    end
    
    subgraph "Payment Card Components"
        PaymentCardNumber["PaymentCardNumber<br/>str subclass"]
        PaymentCardBrand["PaymentCardBrand<br/>Enum"]
        
        PaymentCardNumber --> PaymentCardBrand
    end
    
    subgraph "Currency Components"
        ISO4217["ISO4217<br/>str subclass<br/>All ISO 4217 codes"]
        CurrencyType["Currency<br/>str subclass<br/>Filtered subset"]
        
        CurrencyType -.->|"filters"| ISO4217
    end
    
    subgraph "Banking Components"
        ABARoutingNumber["ABARoutingNumber<br/>str subclass<br/>9-digit validation"]
    end
    
    subgraph "External Dependencies"
        PyCurrency["pycountry library<br/>ISO 4217 data"]
    end
    
    subgraph "Validation Algorithms"
        Luhn["Luhn Algorithm<br/>Card validation"]
        ABAChecksum["ABA Checksum<br/>Routing number validation"]
        BrandDetection["Brand Detection<br/>BIN pattern matching"]
    end
    
    Payment --> PaymentCardNumber
    Currency --> ISO4217
    Currency --> CurrencyType
    Banking --> ABARoutingNumber
    
    PaymentCardNumber --> Luhn
    PaymentCardNumber --> BrandDetection
    ABARoutingNumber --> ABAChecksum
    
    ISO4217 --> PyCurrency
    CurrencyType --> PyCurrency
    
    style Payment fill:#f9f9f9
    style Currency fill:#f9f9f9
    style Banking fill:#f9f9f9
```

**Diagram: Financial Types Module Structure**

This diagram shows the organization of financial types into three main categories: payment card types, currency types, and banking identifiers. Each type implements domain-specific validation algorithms and integrates with external data sources where applicable.

Sources: [pydantic_extra_types/payment.py:14-33](), [pydantic_extra_types/payment.py:35-50](), [pydantic_extra_types/currency_code.py:34-91](), [pydantic_extra_types/currency_code.py:93-181]()

## Validation Flow and Pydantic Integration

```mermaid
graph LR
    subgraph "User Input"
        RawInput["Raw String Input<br/>'4050000000000001'<br/>'USD'<br/>'122105155'"]
    end
    
    subgraph "Pydantic Validation Layer"
        CoreSchema["core_schema.str_schema<br/>Basic constraints"]
        AfterValidator["with_info_after_validator_function<br/>Custom validation"]
    end
    
    subgraph "Financial Type Classes"
        PaymentCard["PaymentCardNumber.validate()"]
        ISO4217Val["ISO4217._validate()"]
        CurrencyVal["Currency._validate()"]
        ABAVal["ABARoutingNumber.validate()"]
    end
    
    subgraph "Domain Validation Methods"
        ValidateDigits["validate_digits()<br/>All numeric check"]
        ValidateLuhn["validate_luhn_check_digit()<br/>Luhn algorithm"]
        ValidateBrand["validate_brand()<br/>BIN pattern + length"]
        CurrencyLookup["pycountry.currencies<br/>ISO code lookup"]
        ABAChecksum["Checksum calculation<br/>ABA algorithm"]
    end
    
    subgraph "Result"
        ValidInstance["Valid Typed Instance<br/>with metadata"]
        ValidationError["PydanticCustomError<br/>with error context"]
    end
    
    RawInput --> CoreSchema
    CoreSchema --> AfterValidator
    
    AfterValidator --> PaymentCard
    AfterValidator --> ISO4217Val
    AfterValidator --> CurrencyVal
    AfterValidator --> ABAVal
    
    PaymentCard --> ValidateDigits
    PaymentCard --> ValidateLuhn
    PaymentCard --> ValidateBrand
    
    ISO4217Val --> CurrencyLookup
    CurrencyVal --> CurrencyLookup
    
    ABAVal --> ABAChecksum
    
    ValidateDigits --> ValidInstance
    ValidateLuhn --> ValidInstance
    ValidateBrand --> ValidInstance
    CurrencyLookup --> ValidInstance
    ABAChecksum --> ValidInstance
    
    ValidateDigits -.->|"failure"| ValidationError
    ValidateLuhn -.->|"failure"| ValidationError
    ValidateBrand -.->|"failure"| ValidationError
    CurrencyLookup -.->|"failure"| ValidationError
    ABAChecksum -.->|"failure"| ValidationError
```

**Diagram: Financial Type Validation Flow**

This diagram illustrates the validation pipeline for financial types. All types follow a consistent pattern: basic string constraints enforced by Pydantic core schema, followed by domain-specific validation through custom validator functions.

Sources: [pydantic_extra_types/payment.py:61-67](), [pydantic_extra_types/payment.py:88-128](), [pydantic_extra_types/currency_code.py:56-75](), [pydantic_extra_types/currency_code.py:117-140]()

## Common Validation Patterns

### Luhn Algorithm Implementation

The `PaymentCardNumber` type implements the Luhn algorithm for card number validation. This checksum validation is performed in [pydantic_extra_types/payment.py:102-128]():

| Step | Operation | Purpose |
|------|-----------|---------|
| 1 | Extract check digit | Last digit used as checksum |
| 2 | Double alternate digits | Based on parity of card length |
| 3 | Subtract 9 if > 9 | Normalize doubled values |
| 4 | Sum all digits | Calculate total |
| 5 | Verify modulo 10 | Sum must be divisible by 10 |

The implementation processes digits from right to left, doubling every other digit based on the card length parity. Any doubled digit exceeding 9 has 9 subtracted from it, effectively summing the individual digits.

Sources: [pydantic_extra_types/payment.py:102-128]()

### BIN-Based Brand Detection

Payment card brands are identified through Bank Identification Number (BIN) pattern matching in [pydantic_extra_types/payment.py:131-199](). The detection logic examines:

- **First 1-6 digits**: Brand identification
- **Card length**: Brand-specific length requirements
- **Pattern matching**: Prefix ranges for each brand

Supported brands include Visa, Mastercard, American Express, Discover, JCB, Diners Club, Maestro, Mir, UnionPay, Verve, Dankort, Troy, and a generic "other" category.

Sources: [pydantic_extra_types/payment.py:131-227]()

### ABA Routing Number Checksum

ABA routing numbers use a weighted checksum algorithm. The 9-digit routing number must satisfy a specific mathematical formula where weighted sums of digits produce a result divisible by 10.

Sources: [tests/test_routing_number.py:27-36]()

### ISO 4217 Currency Validation

Currency code validation leverages the `pycountry` library for accurate ISO 4217 data:

```mermaid
graph TB
    subgraph "Currency Type Hierarchy"
        ISO4217Type["ISO4217<br/>allowed_currencies: set"]
        CurrencyType["Currency<br/>allowed_currencies: set"]
    end
    
    subgraph "pycountry Integration"
        PycountryCurrencies["pycountry.currencies<br/>Official ISO 4217 data"]
    end
    
    subgraph "Filtering Logic"
        AllCodes["All ISO 4217 codes<br/>~180 codes"]
        ExcludedCodes["_CODES_FOR_BONDS_METAL_TESTING<br/>XTS, XAU, XAG, XPD, XPT<br/>XBA, XBB, XBC, XBD<br/>XXX, XDR"]
        FilteredCodes["Common currency codes<br/>~170 codes"]
    end
    
    PycountryCurrencies --> AllCodes
    AllCodes --> ISO4217Type
    
    AllCodes --> FilteredCodes
    ExcludedCodes -.->|"excluded from"| FilteredCodes
    FilteredCodes --> CurrencyType
    
    style ExcludedCodes fill:#f9f9f9
```

**Diagram: Currency Code Validation Strategy**

The `ISO4217` type accepts all valid currency codes, while `Currency` excludes codes for bonds, precious metals, and testing purposes.

Sources: [pydantic_extra_types/currency_code.py:19-31](), [pydantic_extra_types/currency_code.py:53-54](), [pydantic_extra_types/currency_code.py:112-115]()

## Code Entity Reference

### Payment Card Classes and Methods

| Entity | Location | Purpose |
|--------|----------|---------|
| `PaymentCardNumber` | [pydantic_extra_types/payment.py:35-228]() | Main validation class |
| `PaymentCardBrand` | [pydantic_extra_types/payment.py:14-33]() | Brand enumeration |
| `validate_digits()` | [pydantic_extra_types/payment.py:88-99]() | Numeric character validation |
| `validate_luhn_check_digit()` | [pydantic_extra_types/payment.py:102-128]() | Luhn algorithm implementation |
| `_identify_brand()` | [pydantic_extra_types/payment.py:131-199]() | BIN pattern matching |
| `validate_brand()` | [pydantic_extra_types/payment.py:202-227]() | Brand-specific length validation |
| `masked` | [pydantic_extra_types/payment.py:82-86]() | Masked card number property |
| `bin` | [pydantic_extra_types/payment.py:44-45]() | First 6 digits |
| `last4` | [pydantic_extra_types/payment.py:46-47]() | Last 4 digits |
| `brand` | [pydantic_extra_types/payment.py:48-49]() | Detected brand |

### Currency Code Classes and Methods

| Entity | Location | Purpose |
|--------|----------|---------|
| `ISO4217` | [pydantic_extra_types/currency_code.py:34-91]() | Complete ISO 4217 validation |
| `Currency` | [pydantic_extra_types/currency_code.py:93-181]() | Filtered currency validation |
| `ISO4217._validate()` | [pydantic_extra_types/currency_code.py:56-75]() | ISO 4217 validation logic |
| `Currency._validate()` | [pydantic_extra_types/currency_code.py:117-140]() | Currency filtering logic |
| `allowed_currencies` | [pydantic_extra_types/currency_code.py:54](), [115]() | Valid code sets |
| `_CODES_FOR_BONDS_METAL_TESTING` | [pydantic_extra_types/currency_code.py:19-31]() | Exclusion list |

### Pydantic Integration Hooks

All financial types implement standard Pydantic integration methods:

| Method | Purpose | Example Location |
|--------|---------|------------------|
| `__get_pydantic_core_schema__` | Define validation schema | [pydantic_extra_types/payment.py:61-67]() |
| `__get_pydantic_json_schema__` | Generate JSON schema | [pydantic_extra_types/currency_code.py:84-90]() |

Sources: [pydantic_extra_types/payment.py:61-67](), [pydantic_extra_types/currency_code.py:78-82](), [pydantic_extra_types/currency_code.py:143-160]()

## Basic Usage Examples

### Payment Card Validation

```python
from pydantic import BaseModel
from pydantic_extra_types.payment import PaymentCardNumber

class Payment(BaseModel):
    card_number: PaymentCardNumber

# Valid card with automatic brand detection
payment = Payment(card_number='4050000000000001')
print(payment.card_number.brand)  # PaymentCardBrand.visa
print(payment.card_number.masked)  # '405000******0001'
print(payment.card_number.bin)     # '405000'
print(payment.card_number.last4)   # '0001'
```

The `PaymentCardNumber` instance provides automatic masking for secure display and exposes card metadata through properties.

Sources: [tests/test_types_payment.py:165-169](), [pydantic_extra_types/payment.py:44-49](), [pydantic_extra_types/payment.py:82-86]()

### Currency Code Validation

```python
from pydantic import BaseModel
from pydantic_extra_types.currency_code import Currency, ISO4217

class Transaction(BaseModel):
    currency: Currency
    all_codes: ISO4217

# Currency excludes testing/metals codes
transaction = Transaction(currency='USD', all_codes='XAU')  # XAU only valid for all_codes

# Case-insensitive validation
transaction = Transaction(currency='usd', all_codes='EUR')
print(transaction.currency)  # 'USD' (normalized to uppercase)
```

Both types normalize input to uppercase and validate against `pycountry` data.

Sources: [tests/test_currency_code.py:28-31](), [tests/test_currency_code.py:47-50](), [pydantic_extra_types/currency_code.py:70-75]()

### ABA Routing Number Validation

```python
from pydantic import BaseModel
from pydantic_extra_types.routing_number import ABARoutingNumber

class BankAccount(BaseModel):
    routing_number: ABARoutingNumber

# Valid routing numbers pass checksum validation
account = BankAccount(routing_number='122105155')
```

The routing number must be exactly 9 digits and pass the ABA checksum algorithm.

Sources: [tests/test_routing_number.py:34-36]()

## Error Handling

Financial types generate specific error types for different validation failures:

| Error Type | Raised By | Condition |
|------------|-----------|-----------|
| `payment_card_number_digits` | `PaymentCardNumber` | Non-numeric characters |
| `payment_card_number_luhn` | `PaymentCardNumber` | Failed Luhn validation |
| `payment_card_number_brand` | `PaymentCardNumber` | Invalid length for detected brand |
| `ISO4217` | `ISO4217` | Invalid currency code |
| `InvalidCurrency` | `Currency` | Invalid or excluded currency code |
| `string_too_short` / `string_too_long` | All types | Length constraint violation |

These custom error types provide clear feedback about validation failures and integrate with Pydantic's error reporting system.

Sources: [pydantic_extra_types/payment.py:99](), [pydantic_extra_types/payment.py:127](), [pydantic_extra_types/payment.py:221-225](), [pydantic_extra_types/currency_code.py:72-74](), [pydantic_extra_types/currency_code.py:134-139](), [tests/test_types_payment.py:171-184]()

## Dependencies

Financial types have the following dependency requirements:

| Type | Required Dependencies | Purpose |
|------|----------------------|---------|
| `PaymentCardNumber` | None (Pydantic core only) | Self-contained validation |
| `PaymentCardBrand` | None (Pydantic core only) | Enumeration |
| `ISO4217` | `pycountry` | ISO 4217 data |
| `Currency` | `pycountry` | ISO 4217 data |
| `ABARoutingNumber` | None (Pydantic core only) | Self-contained validation |

Install currency validation support with:
```bash
pip install pydantic-extra-types[pycountry]
```

Sources: [pydantic_extra_types/currency_code.py:10-16]()

## JSON Schema Generation

All financial types generate appropriate JSON schemas for API documentation:

- **PaymentCardNumber**: String with `minLength: 12`, `maxLength: 19`
- **ISO4217**: String enum with all valid currency codes
- **Currency**: String enum with filtered currency codes
- **ABARoutingNumber**: String with `minLength: 9`, `maxLength: 9`

The currency types include complete enumerations of valid codes in their JSON schemas, providing clear API contracts.

Sources: [pydantic_extra_types/payment.py:61-67](), [pydantic_extra_types/currency_code.py:84-90](), [pydantic_extra_types/currency_code.py:163-180]()

---

