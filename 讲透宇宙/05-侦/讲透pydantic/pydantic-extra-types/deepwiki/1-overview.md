<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-extra-types · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [HISTORY.md](HISTORY.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [pydantic_extra_types/__init__.py](pydantic_extra_types/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive overview of the pydantic-extra-types library, covering its purpose, architecture, type categories, and integration patterns with Pydantic. For detailed information about specific type categories, see the dedicated pages: [Temporal Types](#2), [Geographic Types](#3), [Financial Types](#4), [Network Types](#5), [Identifier Types](#6), [Internationalization Types](#7), and [Format Validators](#8). For installation instructions, see [Installation and Setup](#1.1). For development information, see [Development Guide](#10).

## Purpose and Scope

The pydantic-extra-types library provides specialized Pydantic field types for domain-specific validation that extend beyond the core Pydantic type system. The library is designed to be a "place for pydantic types that probably shouldn't exist in the main pydantic lib" due to their specialized nature and external dependencies.

The library serves three primary purposes:

1. **Domain-Specific Validation**: Provides types for specialized domains such as financial identifiers, geographic coordinates, international standards, and network addresses
2. **Optional Dependency Management**: Allows users to install only the dependencies they need through a modular extras system
3. **Standards Compliance**: Implements validation logic based on international standards (ISO codes, RFC specifications, etc.)

**Sources**: [README.md:1-25](), [pyproject.toml:8-43]()

## What is pydantic-extra-types?

pydantic-extra-types is a production-stable Python package (version 2.10.6) that extends Pydantic v2.5.2+ with specialized validation types. The package requires Python 3.8 or higher and is licensed under MIT.

The library bridges the gap between Pydantic's core type system and domain-specific validation requirements by providing types that:
- Integrate seamlessly with Pydantic `BaseModel` definitions
- Generate proper JSON schemas with appropriate format annotations
- Delegate validation logic to specialized external libraries
- Support serialization and deserialization with appropriate type conversions

**Sources**: [pydantic_extra_types/__init__.py:1](), [pyproject.toml:17-43]()

## Package Structure and Code Organization

The following diagram maps the type categories to their actual file locations in the codebase:

```mermaid
graph TB
    subgraph "pydantic_extra_types/ Package Root"
        Init["__init__.py<br/>(version: 2.10.6)"]
        
        subgraph "Type Implementation Files"
            GeoFiles["coordinate.py<br/>• Latitude<br/>• Longitude<br/>• Coordinate"]
            
            TemporalFiles["pendulum_dt.py<br/>• DateTime<br/>• Date<br/>• Duration<br/><br/>epoch.py<br/>• Epoch"]
            
            FinancialFiles["payment.py<br/>• PaymentCardNumber<br/><br/>routing_number.py<br/>• ABARoutingNumber<br/><br/>currency_code.py<br/>• ISO4217<br/>• Currency"]
            
            NetworkFiles["phone_numbers.py<br/>• PhoneNumber<br/>• PhoneNumberValidator<br/><br/>mac_address.py<br/>• MacAddress<br/><br/>domain.py<br/>• DomainStr<br/><br/>s3.py<br/>• S3Path"]
            
            IdentifierFiles["isbn.py<br/>• ISBN<br/><br/>ulid.py<br/>• ULID<br/><br/>semantic_version.py<br/>• SemanticVersion"]
            
            I18nFiles["country.py<br/>• CountryAlpha2/3/Numeric<br/><br/>language.py<br/>• LanguageAlpha2/Name<br/>• ISO639_3/5<br/><br/>script_code.py<br/>• ISO_15924"]
            
            FormatFiles["color.py<br/>• Color<br/><br/>cron.py<br/>• CronStr<br/><br/>timezone_name.py<br/>• TimezoneName"]
        end
    end
    
    Init --> GeoFiles
    Init --> TemporalFiles
    Init --> FinancialFiles
    Init --> NetworkFiles
    Init --> IdentifierFiles
    Init --> I18nFiles
    Init --> FormatFiles
    
    style Init fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Each implementation file defines one or more type classes that integrate with Pydantic through the `__get_pydantic_core_schema__` and `__get_pydantic_json_schema__` hooks.

**Sources**: [pyproject.toml:5-6](), [pydantic_extra_types/__init__.py:1]()

## Design Philosophy

The library follows four core design principles:

| Principle | Implementation | Rationale |
|-----------|----------------|-----------|
| **Minimal Core Footprint** | Only requires `pydantic>=2.5.2` and `typing-extensions` | Users should not be forced to install dependencies for features they don't use |
| **Modular Optional Dependencies** | 6 separate optional dependency groups (`[phonenumbers]`, `[pendulum]`, etc.) | Enables targeted installation like `pip install pydantic-extra-types[phonenumbers]` |
| **Standards-Based Validation** | Delegates to authoritative libraries (e.g., `phonenumbers`, `pycountry`) | Ensures correctness and reduces maintenance burden |
| **Full Pydantic Integration** | Implements both schema hooks for validation and JSON schema generation | Types work seamlessly in Pydantic models, FastAPI applications, and OpenAPI documentation |

**Sources**: [pyproject.toml:42-67](), [README.md:12-24]()

## Type Categories

The library provides 7 major categories of types, each targeting specific validation domains:

```mermaid
graph LR
    subgraph "Type Categories with Dependencies"
        Geographic["Geographic Types<br/>coordinate.py<br/>timezone_name.py<br/><br/>Dependencies: None"]
        
        Temporal["Temporal Types<br/>pendulum_dt.py<br/>epoch.py<br/><br/>Dependencies: pendulum"]
        
        Financial["Financial Types<br/>payment.py<br/>routing_number.py<br/>currency_code.py<br/><br/>Dependencies: None"]
        
        Network["Network Types<br/>phone_numbers.py<br/>mac_address.py<br/>domain.py<br/>s3.py<br/><br/>Dependencies: phonenumbers"]
        
        Identifiers["Identifier Types<br/>isbn.py<br/>ulid.py<br/>semantic_version.py<br/><br/>Dependencies: python-ulid, semver"]
        
        I18n["i18n Types<br/>country.py<br/>language.py<br/>script_code.py<br/><br/>Dependencies: pycountry"]
        
        Format["Format Types<br/>color.py<br/>cron.py<br/><br/>Dependencies: cron-converter"]
    end
```

**Type Category Summary**:

| Category | Types | Primary Use Cases | Optional Dependency |
|----------|-------|-------------------|---------------------|
| Geographic | `Latitude`, `Longitude`, `Coordinate`, `TimezoneName` | Location data, timezone validation | None |
| Temporal | `DateTime`, `Date`, `Duration`, `Epoch` | Pendulum datetime handling, Unix timestamps | `pendulum>=3.0.0,<4.0.0` |
| Financial | `PaymentCardNumber`, `ABARoutingNumber`, `ISO4217`, `Currency` | Payment processing, banking identifiers | None |
| Network | `PhoneNumber`, `MacAddress`, `DomainStr`, `S3Path` | Communication identifiers, network addresses | `phonenumbers>=8,<10` |
| Identifiers | `ISBN`, `ULID`, `SemanticVersion` | Unique identifiers, versioning | `python-ulid`, `semver>=3.0.2` |
| Internationalization | `CountryAlpha2/3/Numeric`, `LanguageAlpha2/Name`, `ISO639_3/5`, `ISO_15924` | ISO standard codes | `pycountry>=23` |
| Format | `Color`, `CronStr` | Format validation and conversion | `cron-converter>=1.2.2` |

For detailed information about each category, see the dedicated wiki pages listed in the table of contents.

**Sources**: [pyproject.toml:45-67](), [HISTORY.md:1-193]()

## Pydantic Integration Architecture

The library integrates with Pydantic through a standardized pattern that all types implement:

```mermaid
graph TB
    subgraph "User Application"
        UserModel["BaseModel Definition<br/>class User(BaseModel):<br/>    phone: PhoneNumber<br/>    color: Color"]
    end
    
    subgraph "pydantic-extra-types Type Implementation"
        TypeClass["Type Class<br/>(e.g., PhoneNumber)"]
        
        CoreSchemaHook["__get_pydantic_core_schema__<br/>Returns: core_schema.with_info_plain_validator_function"]
        
        JSONSchemaHook["__get_pydantic_json_schema__<br/>Returns: handler(schema) with format annotations"]
        
        ValidateMethod["_validate classmethod<br/>Domain-specific validation logic"]
    end
    
    subgraph "Pydantic Core Framework"
        SchemaBuilder["pydantic_core.core_schema<br/>Schema construction"]
        
        ValidationEngine["Validation Engine<br/>Runtime type checking"]
        
        SchemaGenerator["JSON Schema Generator<br/>model_json_schema()"]
    end
    
    subgraph "External Validation Libraries"
        PhoneLib["phonenumbers.parse()<br/>phonenumbers.is_valid_number()"]
        
        ColorLib["Standard library<br/>Color space conversions"]
        
        OtherLibs["pycountry, pendulum, etc.<br/>Domain-specific logic"]
    end
    
    UserModel -->|"Field annotation"| TypeClass
    TypeClass --> CoreSchemaHook
    TypeClass --> JSONSchemaHook
    CoreSchemaHook --> SchemaBuilder
    JSONSchemaHook --> SchemaGenerator
    SchemaBuilder --> ValidationEngine
    ValidationEngine --> ValidateMethod
    ValidateMethod --> PhoneLib
    ValidateMethod --> ColorLib
    ValidateMethod --> OtherLibs
    ValidationEngine -->|"Valid"| UserModel
    ValidationEngine -->|"Invalid"| ValidationError["ValidationError"]
```

### Integration Pattern

All types in the library follow this pattern:

1. **Schema Definition**: The `__get_pydantic_core_schema__` class method returns a `core_schema` object that specifies validation behavior
2. **Validation Logic**: A `_validate` class method implements domain-specific validation, often delegating to external libraries
3. **JSON Schema Generation**: The `__get_pydantic_json_schema__` method adds appropriate format annotations (e.g., `"format": "tel"` for phone numbers)
4. **Type Conversion**: Validation methods accept multiple input types and return the canonical representation

This architecture ensures clean separation between:
- Pydantic integration patterns (schema hooks)
- Domain validation logic (external libraries)
- Type representation (Python classes)

**Sources**: [pyproject.toml:42]()

## Dependency Management Strategy

The library implements a sophisticated optional dependency system:

```mermaid
graph TB
    subgraph "Installation Options"
        CoreInstall["pip install pydantic-extra-types<br/><br/>Installs:<br/>• pydantic>=2.5.2<br/>• typing-extensions"]
        
        SingleExtra["pip install pydantic-extra-types[phonenumbers]<br/><br/>Adds:<br/>• phonenumbers>=8,<10"]
        
        AllExtras["pip install pydantic-extra-types[all]<br/><br/>Adds all optional dependencies:<br/>• phonenumbers, pycountry, semver<br/>• python-ulid, pendulum, cron-converter"]
        
        DevInstall["uv sync --all-extras<br/><br/>Development installation:<br/>• All extras<br/>• dev group (pytest, coverage)<br/>• lint group (ruff, mypy)"]
    end
    
    subgraph "pyproject.toml Configuration"
        ProjectOptional["[project.optional-dependencies]<br/>Lines 45-67"]
        
        DependencyGroups["[dependency-groups]<br/>Lines 69-85<br/>dev, lint, extra groups"]
    end
    
    CoreInstall -.->|"Defined in"| ProjectOptional
    SingleExtra -.->|"Defined in"| ProjectOptional
    AllExtras -.->|"Defined in"| ProjectOptional
    DevInstall -.->|"Uses"| DependencyGroups
```

### Dependency Groups

The library defines three categories of dependencies:

**Core Dependencies** (always installed):
- `pydantic>=2.5.2`: Core validation framework
- `typing-extensions`: Backport of typing features

**Optional Dependencies** (user choice):
- `[phonenumbers]`: For `PhoneNumber` type
- `[pycountry]`: For country, language, and script code types
- `[semver]`: For `SemanticVersion` type
- `[python_ulid]`: For `ULID` type (version-dependent on Python version)
- `[pendulum]`: For `DateTime`, `Date`, and `Duration` types
- `[cron]`: For `CronStr` type
- `[all]`: Convenience group that includes all optional dependencies

**Development Dependencies** (contributor use):
- `dev` group: Testing tools (`pytest`, `coverage`, `dirty-equals`)
- `lint` group: Code quality tools (`ruff`, `mypy`, type stubs)

This design allows users to maintain minimal dependency footprints while providing convenience for common use cases.

**Sources**: [pyproject.toml:42-85](), [README.md:14-24]()

## Quality Assurance and Development Status

The library maintains production-stable status (Development Status: 5 - Production/Stable) through a comprehensive quality assurance pipeline:

| Quality Metric | Requirement | Implementation |
|----------------|-------------|----------------|
| **Test Coverage** | 100% coverage target | [pyproject.toml:132-142]() - Branch coverage enabled, 100% threshold |
| **Python Version Support** | Python 3.8-3.13 | CI matrix testing across all versions |
| **Linting** | Ruff compliance | [pyproject.toml:96-115]() - Format and lint checks |
| **Type Checking** | Mypy strict mode | [pyproject.toml:144-146]() - Strict typing enforced |
| **Documentation** | Comprehensive JSON schema | All types implement `__get_pydantic_json_schema__` |

### CI/CD Pipeline Structure

The CI/CD pipeline enforces quality through a multi-stage process:

1. **Lint Job**: Code formatting (`ruff format --check`) and linting (`ruff check`)
2. **Test Matrix**: Parallel execution across Python 3.8-3.13
3. **Coverage Job**: Aggregates coverage from matrix, enforces 100% threshold
4. **Check Job**: Gate-keeper job using `alls-green` pattern for branch protection
5. **Release Job**: Triggered on git tag push, validates version and publishes to PyPI

For detailed information about development workflows, see [Development Guide](#10) and [Testing and CI/CD](#10.2).

**Sources**: [pyproject.toml:17-40](), [pyproject.toml:120-156]()

## Version and Release Information

Current version: **2.10.6**

The version is dynamically determined from [pydantic_extra_types/__init__.py:1](). The package uses `hatchling` as the build backend with version configuration at [pyproject.toml:5-6]().

Release history and changelogs are maintained in [HISTORY.md]() and published at https://github.com/pydantic/pydantic-extra-types/releases.

**Sources**: [pydantic_extra_types/__init__.py:1](), [pyproject.toml:1-6](), [pyproject.toml:87-91](), [HISTORY.md:1-193]()

---

