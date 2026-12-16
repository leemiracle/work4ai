# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [pydantic_extra_types/cron.py](pydantic_extra_types/cron.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_cron.py](tests/test_cron.py)
- [uv.lock](uv.lock)

</details>



This document explains how to install the `pydantic-extra-types` package and configure its optional dependencies. The package uses a modular dependency system that allows users to install only the external libraries they need for specific type categories.

For information about the available type categories and their functionality, see [Type Categories Overview](#1.2). For development environment setup, see [Development Environment Setup](#10.1).

---

## Core Requirements

The package requires Python 3.8 or later and has two mandatory dependencies that are always installed:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `pydantic` | `>=2.5.2` | Core validation framework |
| `typing-extensions` | (any version) | Backport of typing features for older Python versions |

**Sources:** [pyproject.toml:41-42]()

### Python Version Support

The package officially supports Python 3.8 through 3.13, with classifiers declared for each version. The CI pipeline tests against all six versions to ensure compatibility.

**Sources:** [pyproject.toml:22-27](), [pyproject.toml:41]()

---

## Basic Installation

### Installing Core Package Only

To install the package with only the core dependencies (no optional external libraries):

```bash
# Using pip
pip install pydantic-extra-types

# Using uv
uv add pydantic-extra-types
```

This minimal installation provides access to all type definitions, but attempting to use types that require optional dependencies will raise a `RuntimeError` at import time.

**Sources:** [README.md:19-24]()

---

## Optional Dependency Groups

The package provides six optional dependency groups, each enabling specific type categories. Users install only the dependencies they need.

### Available Dependency Groups

| Group Name | Required Package(s) | Enabled Types | Install Command |
|-----------|-------------------|---------------|-----------------|
| `phonenumbers` | `phonenumbers>=8,<10` | `PhoneNumber`, `PhoneNumberValidator` | `pip install pydantic-extra-types[phonenumbers]` |
| `pycountry` | `pycountry>=23` | Country codes, language codes, ISO standards types | `pip install pydantic-extra-types[pycountry]` |
| `semver` | `semver>=3.0.2` | `SemanticVersion` | `pip install pydantic-extra-types[semver]` |
| `python_ulid` | `python-ulid>=1,<2` (py<3.9)<br>`python-ulid>=1,<4` (py>=3.9) | `ULID` | `pip install pydantic-extra-types[python_ulid]` |
| `pendulum` | `pendulum>=3.0.0,<4.0.0` | `DateTime`, `Date`, `Duration` (pendulum-based) | `pip install pydantic-extra-types[pendulum]` |
| `cron` | `cron-converter>=1.2.2` | `CronStr` | `pip install pydantic-extra-types[cron]` |
| `all` | All of the above | All types | `pip install pydantic-extra-types[all]` |

**Sources:** [pyproject.toml:45-67]()

### Installation Examples

```bash
# Install with pendulum support only
pip install pydantic-extra-types[pendulum]

# Install with multiple specific dependencies
pip install pydantic-extra-types[phonenumbers,pycountry]

# Install all optional dependencies
pip install pydantic-extra-types[all]
```

**Sources:** [README.md:16-24]()

---

## Dependency Resolution Diagram

```mermaid
graph TB
    User["User Application"]
    
    subgraph "Core Installation"
        PET["pydantic-extra-types<br/>(core package)"]
        Pydantic["pydantic>=2.5.2"]
        TypingExt["typing-extensions"]
    end
    
    subgraph "Optional Groups"
        PhoneGroup["[phonenumbers]<br/>phonenumbers>=8,<10"]
        CountryGroup["[pycountry]<br/>pycountry>=23"]
        SemverGroup["[semver]<br/>semver>=3.0.2"]
        ULIDGroup["[python_ulid]<br/>version-dependent"]
        PendulumGroup["[pendulum]<br/>pendulum>=3.0.0,<4.0.0"]
        CronGroup["[cron]<br/>cron-converter>=1.2.2"]
        AllGroup["[all]<br/>aggregates all groups"]
    end
    
    subgraph "Enabled Type Imports"
        PhoneTypes["PhoneNumber<br/>PhoneNumberValidator"]
        CountryTypes["Country<br/>Language codes<br/>ISO standards"]
        SemverType["SemanticVersion"]
        ULIDType["ULID"]
        PendulumTypes["DateTime<br/>Date<br/>Duration"]
        CronType["CronStr"]
    end
    
    User -->|"pip install"| PET
    PET --> Pydantic
    PET --> TypingExt
    
    User -.->|"[phonenumbers]"| PhoneGroup
    User -.->|"[pycountry]"| CountryGroup
    User -.->|"[semver]"| SemverGroup
    User -.->|"[python_ulid]"| ULIDGroup
    User -.->|"[pendulum]"| PendulumGroup
    User -.->|"[cron]"| CronGroup
    User -.->|"[all]"| AllGroup
    
    PhoneGroup -.-> PhoneTypes
    CountryGroup -.-> CountryTypes
    SemverGroup -.-> SemverType
    ULIDGroup -.-> ULIDType
    PendulumGroup -.-> PendulumTypes
    CronGroup -.-> CronType
    
    AllGroup -.-> PhoneGroup
    AllGroup -.-> CountryGroup
    AllGroup -.-> SemverGroup
    AllGroup -.-> ULIDGroup
    AllGroup -.-> PendulumGroup
    AllGroup -.-> CronGroup
```

**Diagram: Dependency Installation Architecture**

This diagram shows how the core installation relates to optional dependency groups and the types they enable. Solid lines indicate required dependencies, dashed lines indicate optional installations.

**Sources:** [pyproject.toml:45-67](), [pyproject.toml:41-42]()

---

## Development Installation

### Development Dependency Groups

The project defines separate dependency groups for development and linting, managed via PEP 735 dependency groups (not `project.optional-dependencies`):

**Development Group (`dev`):**
```toml
[dependency-groups]
dev = [
    "coverage[toml]>=7.6.1",
    "pytest-pretty>=1.2.0",
    "dirty-equals>=0.7.1",
    "pytest>=8.3.2",
]
```

**Linting Group (`lint`):**
```toml
lint = [
    "ruff>=0.7.4",
    "mypy>=0.910",
    "annotated-types>=0.7.0",
    "types-pytz>=2024.1.0.20240417",
]
```

**Sources:** [pyproject.toml:69-81]()

### Installing for Development

To set up a complete development environment:

```bash
# Using uv (recommended for development)
uv sync --all-extras

# This installs:
# - Core package with all optional dependencies
# - All development dependencies
# - All linting dependencies
```

The `uv sync` command uses the lock file at [uv.lock]() to ensure reproducible installations across all development environments.

**Sources:** [uv.lock:1-7]()

---

## Build System Configuration

### Build Backend

The package uses `hatchling` as its build backend, specified in the build system section:

```toml
[build-system]
requires = ['hatchling']
build-backend = 'hatchling.build'
```

**Sources:** [pyproject.toml:1-3]()

### Version Management

The package version is dynamically read from `pydantic_extra_types/__init__.py` at build time:

```toml
[tool.hatch.version]
path = 'pydantic_extra_types/__init__.py'
```

This configuration means the package version is defined once in the source code and automatically used during the build process, avoiding version duplication.

**Sources:** [pyproject.toml:5-6](), [pyproject.toml:43]()

---

## Installation Method Comparison

### pip vs uv

```mermaid
graph LR
    subgraph "pip Installation"
        PipUser["Developer/User"]
        PipCmd["pip install<br/>pydantic-extra-types[extras]"]
        PipResolve["Dependency Resolution<br/>(PyPI metadata)"]
        PipInstall["Install from PyPI"]
    end
    
    subgraph "uv Installation"
        UVUser["Developer"]
        UVCmd["uv sync --all-extras"]
        UVLock["uv.lock<br/>(pinned versions)"]
        UVInstall["Reproducible Install"]
    end
    
    PipUser --> PipCmd
    PipCmd --> PipResolve
    PipResolve --> PipInstall
    
    UVUser --> UVCmd
    UVCmd --> UVLock
    UVLock --> UVInstall
```

**Diagram: Installation Method Workflows**

**Sources:** [uv.lock:1-7](), [README.md:19-24]()

### When to Use Each Method

| Method | Use Case | Advantages |
|--------|----------|------------|
| `pip` | Production deployments, simple installations | Universal availability, straightforward |
| `uv add` | Adding package to existing uv-managed project | Integrates with uv's dependency management |
| `uv sync` | Development environment setup | Reproducible builds via lock file, faster resolution |

---

## Package Metadata and Distribution

### PyPI Package Information

The package is published to PyPI as `pydantic-extra-types` with metadata defined in the project section:

| Field | Value |
|-------|-------|
| Name | `pydantic-extra-types` |
| License | MIT |
| Authors | Samuel Colvin, Yasser Tahiri |
| Development Status | Production/Stable |
| Framework | Pydantic 2 |

**Sources:** [pyproject.toml:8-40]()

### Supported Platforms

The package targets multiple operating systems and environments:

- **Operating Systems:** Unix, POSIX Linux, MacOS X
- **Environments:** Console
- **Intended Audience:** Developers, Information Technology, System Administrators

**Sources:** [pyproject.toml:32-35](), [pyproject.toml:28-30]()

---

## Installation Decision Tree

```mermaid
graph TD
    Start["Need pydantic-extra-types"]
    
    ProdOrDev{"Production or<br/>Development?"}
    
    AllTypes{"Need all<br/>type categories?"}
    SpecificTypes{"Which types<br/>needed?"}
    
    DevSetup["Development Setup"]
    UseLock{"Have uv.lock?"}
    
    PipAll["pip install<br/>pydantic-extra-types[all]"]
    PipSpecific["pip install<br/>pydantic-extra-types[extras]"]
    PipCore["pip install<br/>pydantic-extra-types"]
    
    UVSync["uv sync --all-extras"]
    UVAdd["uv add<br/>pydantic-extra-types[extras]"]
    
    Phone["phonenumbers"]
    Country["pycountry"]
    Time["pendulum"]
    Other["semver, python_ulid, cron"]
    
    Start --> ProdOrDev
    
    ProdOrDev -->|"Production"| AllTypes
    ProdOrDev -->|"Development"| DevSetup
    
    AllTypes -->|"Yes"| PipAll
    AllTypes -->|"No"| SpecificTypes
    
    SpecificTypes -->|"Phone validation"| Phone
    SpecificTypes -->|"Country/Language codes"| Country
    SpecificTypes -->|"DateTime handling"| Time
    SpecificTypes -->|"Other identifiers"| Other
    
    Phone --> PipSpecific
    Country --> PipSpecific
    Time --> PipSpecific
    Other --> PipSpecific
    
    SpecificTypes -->|"None (core only)"| PipCore
    
    DevSetup --> UseLock
    UseLock -->|"Yes (contributor)"| UVSync
    UseLock -->|"No (user project)"| UVAdd
```

**Diagram: Installation Decision Guide**

This flowchart helps users determine the appropriate installation command based on their use case.

**Sources:** [README.md:12-24](), [pyproject.toml:45-67]()

---

## Runtime Dependency Validation

The package implements runtime checks for optional dependencies. When a type requiring an optional dependency is imported, the module raises a `RuntimeError` if the dependency is not installed.

### Example: CronStr Import Check

The `CronStr` type checks for `cron-converter` at import time:

```python
try:
    from cron_converter import Cron
except ModuleNotFoundError as e:
    raise RuntimeError(
        'The `cron` module requires "cron-converter" to be installed. '
        'You can install it with "pip install cron-converter".'
    ) from e
```

**Sources:** [pydantic_extra_types/cron.py:8-13]()

This pattern ensures users receive clear error messages when they attempt to use functionality without installing the required dependencies, directing them to the specific package and installation command needed.

---

## Summary of Installation Commands

| Scenario | Command | Result |
|----------|---------|--------|
| Minimal installation | `pip install pydantic-extra-types` | Core only |
| Single optional group | `pip install pydantic-extra-types[pendulum]` | Core + pendulum |
| Multiple groups | `pip install pydantic-extra-types[phonenumbers,pycountry]` | Core + specified groups |
| All optional groups | `pip install pydantic-extra-types[all]` | Core + all optional |
| Development setup | `uv sync --all-extras` | Everything + dev tools |
| Add to uv project | `uv add pydantic-extra-types[pendulum]` | Integrates with uv |

**Sources:** [README.md:12-24](), [pyproject.toml:45-67](), [pyproject.toml:69-85]()

---

# Page: Type Categories Overview

# Type Categories Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [pydantic_extra_types/__init__.py](pydantic_extra_types/__init__.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)

</details>



## Purpose and Scope

This document provides a comprehensive map of all type categories available in the `pydantic-extra-types` library. Each category represents a domain of specialized validation types that extend Pydantic's built-in capabilities. This overview helps users understand the organizational structure and quickly locate the types they need for their validation requirements.

For installation instructions and dependency management, see [Installation and Setup](#1.1). For detailed documentation of individual types within each category, see the category-specific pages ([#2](#2) through [#8](#8)). For information on how types integrate with JSON schemas and OpenAPI, see [JSON Schema and API Integration](#9).

## Type Category Architecture

The library organizes 40+ specialized types into 7 distinct categories based on their validation domains. Each category is implemented in dedicated modules within [pydantic_extra_types/]() and may require specific optional dependencies.

### Category Organization Diagram

```mermaid
graph TB
    subgraph "pydantic_extra_types Package"
        Temporal["Temporal Types<br/>pendulum_dt.py<br/>epoch.py"]
        Geographic["Geographic Types<br/>coordinate.py<br/>timezone_name.py"]
        Financial["Financial Types<br/>payment.py<br/>routing_number.py<br/>currency_code.py"]
        Network["Network Types<br/>phone_numbers.py<br/>mac_address.py<br/>domain.py<br/>s3.py"]
        Identifiers["Identifier Types<br/>ulid.py<br/>isbn.py<br/>semantic_version.py<br/>mongo_object_id.py"]
        International["i18n Types<br/>country.py<br/>language_code.py<br/>script_code.py"]
        Format["Format Types<br/>color.py<br/>cron.py"]
    end
    
    subgraph "Optional Dependencies"
        PendulumLib["pendulum<br/>datetime handling"]
        PhoneLib["phonenumbers<br/>phone validation"]
        PyCountryLib["pycountry<br/>ISO data"]
        ULIDLib["python-ulid<br/>ULID support"]
        CronLib["cron-converter<br/>cron parsing"]
        SemverLib["semver<br/>version parsing"]
    end
    
    Temporal -.->|requires| PendulumLib
    Network -.->|requires| PhoneLib
    International -.->|requires| PyCountryLib
    Identifiers -.->|requires| ULIDLib
    Identifiers -.->|requires| SemverLib
    Format -.->|requires| CronLib
```

**Sources:** [pydantic_extra_types/__init__.py:1-2](), [tests/test_json_schema.py:1-29]()

## Complete Type Catalog

The following table maps each type to its module, category, and primary use case:

| Type | Module | Category | Primary Use Case | Optional Dependency |
|------|--------|----------|------------------|-------------------|
| `DateTime` | `pendulum_dt.py` | Temporal | Timezone-aware datetime with Pendulum | `pendulum` |
| `Date` | `pendulum_dt.py` | Temporal | Date values with Pendulum | `pendulum` |
| `Duration` | `pendulum_dt.py` | Temporal | Time intervals with Pendulum | `pendulum` |
| `epoch.Integer` | `epoch.py` | Temporal | Unix timestamps (integer) | None |
| `epoch.Number` | `epoch.py` | Temporal | Unix timestamps (float) | None |
| `Latitude` | `coordinate.py` | Geographic | Latitude values (-90 to 90) | None |
| `Longitude` | `coordinate.py` | Geographic | Longitude values (-180 to 180) | None |
| `Coordinate` | `coordinate.py` | Geographic | Lat/long pairs | None |
| `TimeZoneName` | `timezone_name.py` | Geographic | IANA timezone names | None |
| `PaymentCardNumber` | `payment.py` | Financial | Credit/debit card validation | None |
| `ABARoutingNumber` | `routing_number.py` | Financial | US bank routing numbers | None |
| `ISO4217` | `currency_code.py` | Financial | All ISO currency codes | `pycountry` |
| `Currency` | `currency_code.py` | Financial | Everyday currencies only | `pycountry` |
| `PhoneNumber` | `phone_numbers.py` | Network | International phone numbers | `phonenumbers` |
| `MacAddress` | `mac_address.py` | Network | MAC addresses (IEEE 802) | None |
| `DomainStr` | `domain.py` | Network | Domain names | None |
| `S3Path` | `s3.py` | Network | AWS S3 paths | None |
| `ULID` | `ulid.py` | Identifiers | Sortable unique identifiers | `python-ulid` |
| `ISBN` | `isbn.py` | Identifiers | Book ISBN-10/13 | None |
| `SemanticVersion` | `semantic_version.py` | Identifiers | Semver version strings | `semver` |
| `MongoObjectId` | `mongo_object_id.py` | Identifiers | MongoDB ObjectIds | None |
| `CountryAlpha2` | `country.py` | International | ISO 3166-1 alpha-2 codes | `pycountry` |
| `CountryAlpha3` | `country.py` | International | ISO 3166-1 alpha-3 codes | `pycountry` |
| `CountryNumericCode` | `country.py` | International | ISO 3166-1 numeric codes | `pycountry` |
| `CountryShortName` | `country.py` | International | Country names | `pycountry` |
| `LanguageAlpha2` | `language_code.py` | International | ISO 639-1 language codes | `pycountry` |
| `LanguageName` | `language_code.py` | International | Language names | `pycountry` |
| `ISO639_3` | `language_code.py` | International | ISO 639-3 language codes | `pycountry` |
| `ISO639_5` | `language_code.py` | International | ISO 639-5 language families | `pycountry` |
| `ISO_15924` | `script_code.py` | International | ISO 15924 script codes | `pycountry` |
| `Color` | `color.py` | Format | Color validation/conversion | None |
| `CronStr` | `cron.py` | Format | Cron expression validation | `cron-converter` |

**Sources:** [tests/test_json_schema.py:60-549]()

## Category Details

### 1. Temporal Types

Temporal types handle date, time, and duration validation using the Pendulum library for enhanced timezone support and the native Python datetime for epoch timestamps.

```mermaid
graph LR
    subgraph "Temporal Module Structure"
        PendulumDT["pendulum_dt.py<br/>DateTime, Date, Duration"]
        EpochMod["epoch.py<br/>Integer, Number"]
    end
    
    subgraph "External Integration"
        PendulumLib["pendulum library<br/>Timezone-aware operations"]
        NativeDT["datetime.datetime<br/>Standard library"]
    end
    
    PendulumDT --> PendulumLib
    EpochMod --> NativeDT
```

**Types:**
- `DateTime` - Timezone-aware datetime values (Pendulum-based)
- `Date` - Date values without time component
- `Duration` - Time intervals preserving months/days
- `epoch.Integer` - Unix timestamp as integer seconds
- `epoch.Number` - Unix timestamp with fractional seconds

**Sources:** [tests/test_json_schema.py:269-276](), [tests/test_json_schema.py:499-531]()

### 2. Geographic and Location Types

Geographic types validate spatial coordinates and timezone identifiers.

```mermaid
graph TB
    CoordMod["coordinate.py"]
    TZMod["timezone_name.py"]
    
    CoordMod --> Latitude["Latitude<br/>-90 to 90"]
    CoordMod --> Longitude["Longitude<br/>-180 to 180"]
    CoordMod --> Coordinate["Coordinate<br/>lat/long pair"]
    
    TZMod --> TimeZoneName["TimeZoneName<br/>IANA timezone enum"]
```

**Types:**
- `Latitude` - Validates range [-90, 90], accepts float or string
- `Longitude` - Validates range [-180, 180], accepts float or string  
- `Coordinate` - Composite type for latitude/longitude pairs
- `TimeZoneName` - IANA timezone names (e.g., "America/New_York")

**Sources:** [tests/test_json_schema.py:153-234](), [tests/test_json_schema.py:396-410]()

### 3. Financial Types

Financial types handle payment card validation, banking identifiers, and currency codes.

```mermaid
graph TB
    subgraph "Financial Modules"
        PaymentMod["payment.py<br/>PaymentCardNumber"]
        RoutingMod["routing_number.py<br/>ABARoutingNumber"]
        CurrencyMod["currency_code.py<br/>ISO4217, Currency"]
    end
    
    subgraph "Validation Features"
        Luhn["Luhn algorithm<br/>checksum validation"]
        Brand["Brand detection<br/>Visa, MC, Amex, etc"]
        ABACheck["ABA checksum<br/>9-digit validation"]
        ISOData["pycountry.currencies<br/>ISO standard data"]
    end
    
    PaymentMod --> Luhn
    PaymentMod --> Brand
    RoutingMod --> ABACheck
    CurrencyMod --> ISOData
```

**Types:**
- `PaymentCardNumber` - Credit/debit cards with Luhn validation and brand detection
- `ABARoutingNumber` - US bank routing numbers (9-digit with checksum)
- `ISO4217` - All ISO currency codes (includes bonds, metals, testing codes)
- `Currency` - Subset excluding non-everyday currencies

**Sources:** [tests/test_json_schema.py:73-87](), [tests/test_json_schema.py:330-362]()

### 4. Network and Infrastructure Types

Network types validate communication addresses, infrastructure paths, and network identifiers.

```mermaid
graph TB
    subgraph "Network Modules"
        PhoneMod["phone_numbers.py<br/>PhoneNumber<br/>PhoneNumberValidator"]
        MacMod["mac_address.py<br/>MacAddress"]
        DomainMod["domain.py<br/>DomainStr"]
        S3Mod["s3.py<br/>S3Path"]
    end
    
    subgraph "External Libraries"
        PhoneLib["phonenumbers library<br/>libphonenumber port"]
    end
    
    subgraph "Validation Patterns"
        IEEE["IEEE 802 formats<br/>EUI-48, EUI-64"]
        DomainRegex["Domain regex<br/>TLD validation"]
        S3Regex["S3 URL pattern<br/>s3://bucket/key"]
    end
    
    PhoneMod --> PhoneLib
    MacMod --> IEEE
    DomainMod --> DomainRegex
    S3Mod --> S3Regex
```

**Types:**
- `PhoneNumber` - International phone numbers with region support and formatting
- `PhoneNumberValidator` - Configurable validator for phone numbers (regions, formats)
- `MacAddress` - MAC addresses supporting multiple separator formats
- `DomainStr` - Domain name validation with TLD checking
- `S3Path` - AWS S3 URL validation (s3://bucket/key format)

**Sources:** [tests/test_json_schema.py:421-464](), [tests/test_json_schema.py:139-151](), [tests/test_json_schema.py:466-497]()

### 5. Identifier Types

Identifier types validate various unique identifier formats used across systems.

```mermaid
graph LR
    subgraph "Identifier Modules"
        ULIDMod["ulid.py<br/>ULID"]
        ISBNMod["isbn.py<br/>ISBN"]
        SemverMod["semantic_version.py<br/>SemanticVersion"]
        MongoMod["mongo_object_id.py<br/>MongoObjectId"]
    end
    
    subgraph "Format Support"
        ULIDFormats["str, int, bytes, UUID"]
        ISBNFormats["ISBN-10, ISBN-13"]
        SemverPattern["major.minor.patch<br/>prerelease, metadata"]
        MongoHex["24-char hex string"]
    end
    
    ULIDMod --> ULIDFormats
    ISBNMod --> ISBNFormats
    SemverMod --> SemverPattern
    MongoMod --> MongoHex
```

**Types:**
- `ULID` - Universally Unique Lexicographically Sortable Identifiers
- `ISBN` - International Standard Book Numbers (converts ISBN-10 to ISBN-13)
- `SemanticVersion` - Semantic versioning (major.minor.patch format)
- `MongoObjectId` - MongoDB ObjectId (24-character hex strings)

**Sources:** [tests/test_json_schema.py:236-267](), [tests/test_json_schema.py:381-394](), [tests/test_json_schema.py:533-547]()

### 6. Internationalization Types

Internationalization types provide validation for ISO standard codes using the `pycountry` library as the data source.

```mermaid
graph TB
    subgraph "i18n Modules"
        CountryMod["country.py<br/>CountryAlpha2/3<br/>CountryNumericCode<br/>CountryShortName"]
        LangMod["language_code.py<br/>LanguageAlpha2<br/>LanguageName<br/>ISO639_3/5"]
        ScriptMod["script_code.py<br/>ISO_15924"]
    end
    
    subgraph "pycountry Data Source"
        PyCountry["pycountry library"]
        Countries["pycountry.countries"]
        Languages["pycountry.languages"]
        Families["pycountry.language_families"]
        Scripts["pycountry.scripts"]
    end
    
    CountryMod --> Countries
    LangMod --> Languages
    LangMod --> Families
    ScriptMod --> Scripts
    
    Countries --> PyCountry
    Languages --> PyCountry
    Families --> PyCountry
    Scripts --> PyCountry
```

**Types:**
- `CountryAlpha2` - Two-letter country codes (US, GB, etc.)
- `CountryAlpha3` - Three-letter country codes (USA, GBR, etc.)
- `CountryNumericCode` - Three-digit numeric codes (840, 826, etc.)
- `CountryShortName` - Country names (United States, United Kingdom, etc.)
- `LanguageAlpha2` - Two-letter language codes (en, fr, etc.)
- `LanguageName` - Language names (English, French, etc.)
- `ISO639_3` - Three-letter language codes with enum validation
- `ISO639_5` - Three-letter language family codes with enum validation
- `ISO_15924` - Four-letter script codes (Latn, Cyrl, Arab, etc.)

**Sources:** [tests/test_json_schema.py:89-137](), [tests/test_json_schema.py:278-328](), [tests/test_json_schema.py:364-379]()

### 7. Format Validators

Format validators handle specialized string formats with parsing and conversion capabilities.

```mermaid
graph LR
    subgraph "Format Modules"
        ColorMod["color.py<br/>Color"]
        CronMod["cron.py<br/>CronStr"]
    end
    
    subgraph "Format Support"
        ColorFormats["Named colors<br/>Hex: #RGB, #RRGGBB<br/>RGB/RGBA<br/>HSL/HSLA"]
        CronFormat["Standard cron<br/>5-field format<br/>cron-converter"]
    end
    
    subgraph "Capabilities"
        ColorConvert["Color space conversion<br/>to_rgb, as_hex, etc"]
        CronSchedule["Schedule calculation<br/>next execution times"]
    end
    
    ColorMod --> ColorFormats
    ColorMod --> ColorConvert
    CronMod --> CronFormat
    CronMod --> CronSchedule
```

**Types:**
- `Color` - Color validation with multiple format support and conversion methods
- `CronStr` - Cron expression validation and schedule calculation

**Sources:** [tests/test_json_schema.py:64-71](), [tests/test_json_schema.py:98-110]()

## Type-to-Module Mapping

The following diagram shows the precise file locations for all type implementations:

```mermaid
graph TB
    subgraph "pydantic_extra_types/"
        pendulum_dt.py
        epoch.py
        coordinate.py
        timezone_name.py
        payment.py
        routing_number.py
        currency_code.py
        phone_numbers.py
        mac_address.py
        domain.py
        s3.py
        ulid.py
        isbn.py
        semantic_version.py
        mongo_object_id.py
        country.py
        language_code.py
        script_code.py
        color.py
        cron.py
    end
    
    pendulum_dt.py --> DT["DateTime<br/>Date<br/>Duration"]
    epoch.py --> EP["epoch.Integer<br/>epoch.Number"]
    coordinate.py --> CO["Latitude<br/>Longitude<br/>Coordinate"]
    timezone_name.py --> TZ["TimeZoneName"]
    payment.py --> PY["PaymentCardNumber"]
    routing_number.py --> RT["ABARoutingNumber"]
    currency_code.py --> CR["ISO4217<br/>Currency"]
    phone_numbers.py --> PH["PhoneNumber<br/>PhoneNumberValidator"]
    mac_address.py --> MAC["MacAddress"]
    domain.py --> DOM["DomainStr"]
    s3.py --> S3["S3Path"]
    ulid.py --> UL["ULID"]
    isbn.py --> IS["ISBN"]
    semantic_version.py --> SV["SemanticVersion"]
    mongo_object_id.py --> MO["MongoObjectId"]
    country.py --> CT["CountryAlpha2<br/>CountryAlpha3<br/>CountryNumericCode<br/>CountryShortName"]
    language_code.py --> LC["LanguageAlpha2<br/>LanguageName<br/>ISO639_3<br/>ISO639_5"]
    script_code.py --> SC["ISO_15924"]
    color.py --> CL["Color"]
    cron.py --> CN["CronStr"]
```

**Sources:** [tests/test_json_schema.py:8-28]()

## Dependency Requirements by Category

Understanding which categories require optional dependencies helps with targeted installation:

| Category | Required Dependencies | Installation Command |
|----------|---------------------|---------------------|
| Temporal (Pendulum types) | `pendulum>=3.0.0,<4.0.0` | `pip install pydantic-extra-types[pendulum]` |
| Temporal (Epoch types) | None | `pip install pydantic-extra-types` |
| Geographic | None | `pip install pydantic-extra-types` |
| Financial (PaymentCard, ABA) | None | `pip install pydantic-extra-types` |
| Financial (Currency) | `pycountry>=23` | `pip install pydantic-extra-types[pycountry]` |
| Network (PhoneNumber) | `phonenumbers>=8,<10` | `pip install pydantic-extra-types[phonenumbers]` |
| Network (Others) | None | `pip install pydantic-extra-types` |
| Identifiers (ULID) | `python-ulid` | `pip install pydantic-extra-types[python_ulid]` |
| Identifiers (SemanticVersion) | `semver>=3.0.2` | `pip install pydantic-extra-types[semver]` |
| Identifiers (Others) | None | `pip install pydantic-extra-types` |
| International | `pycountry>=23` | `pip install pydantic-extra-types[pycountry]` |
| Format (Color) | None | `pip install pydantic-extra-types` |
| Format (CronStr) | `cron-converter>=1.2.2` | `pip install pydantic-extra-types[cron]` |

To install all optional dependencies: `pip install pydantic-extra-types[all]`

**Sources:** [tests/test_json_schema.py:1-7]()

## Usage Patterns

All types follow a consistent integration pattern with Pydantic models:

```python
from pydantic import BaseModel
from pydantic_extra_types.phone_numbers import PhoneNumber
from pydantic_extra_types.color import Color
from pydantic_extra_types.coordinate import Coordinate

class UserProfile(BaseModel):
    phone: PhoneNumber
    favorite_color: Color
    location: Coordinate
```

Each type implements the Pydantic integration hooks:
- `__get_pydantic_core_schema__` for validation logic
- `__get_pydantic_json_schema__` for OpenAPI/JSON schema generation

For detailed integration patterns, see [Pydantic Integration Patterns](#11.1).

**Sources:** [tests/test_json_schema.py:553-556]()

---

# Page: Temporal Types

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

# Page: Geographic and Location Types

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

# Page: Financial Types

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

# Page: Payment Card Validation

# Payment Card Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/payment.py](pydantic_extra_types/payment.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_types_payment.py](tests/test_types_payment.py)

</details>



## Purpose and Scope

This document describes the `PaymentCardNumber` type, which validates payment card numbers using the Luhn algorithm, detects card brands based on Bank Identification Numbers (BIN), and provides secure masking capabilities. This type is part of the Financial Types category in pydantic-extra-types.

For information about other financial validation types such as ABA routing numbers and currency codes, see [Currency and Banking Codes](#4.2).

**Sources:** [pydantic_extra_types/payment.py:1-4]()

---

## Overview

The `PaymentCardNumber` type provides comprehensive payment card validation through three sequential validation stages:

1. **Digit validation** - ensures the input contains only numeric characters
2. **Luhn algorithm validation** - verifies the card number passes the Luhn checksum
3. **Brand-specific length validation** - validates the length matches the detected card brand

Once validated, the type automatically extracts the BIN (first 6 digits), last 4 digits, and identifies the card brand. It also provides a `masked` property for secure display.

**Sources:** [pydantic_extra_types/payment.py:35-59]()

---

## PaymentCardNumber Class Architecture

```mermaid
graph TB
    subgraph "PaymentCardNumber Type"
        PCN["PaymentCardNumber<br/>(str subclass)"]
        
        subgraph "Class Variables"
            StripWS["strip_whitespace: bool = True"]
            MinLen["min_length: int = 12"]
            MaxLen["max_length: int = 19"]
        end
        
        subgraph "Instance Attributes"
            BIN["bin: str<br/>(first 6 digits)"]
            Last4["last4: str<br/>(last 4 digits)"]
            Brand["brand: PaymentCardBrand<br/>(detected brand)"]
        end
        
        subgraph "Validation Methods"
            Init["__init__(card_number: str)"]
            ValidateDigits["validate_digits(card_number)"]
            ValidateLuhn["validate_luhn_check_digit(card_number)"]
            IdentifyBrand["_identify_brand(card_number)"]
            ValidateBrand["validate_brand(card_number)"]
        end
        
        subgraph "Pydantic Integration"
            CoreSchema["__get_pydantic_core_schema__()"]
            Validate["validate(__input_value, _)"]
        end
        
        subgraph "Properties"
            Masked["masked: str<br/>(bin + asterisks + last4)"]
        end
    end
    
    subgraph "PaymentCardBrand Enum"
        BrandEnum["PaymentCardBrand"]
        Visa["visa = 'Visa'"]
        MC["mastercard = 'Mastercard'"]
        Amex["amex = 'American Express'"]
        Other["...11 other brands"]
    end
    
    PCN --> StripWS
    PCN --> MinLen
    PCN --> MaxLen
    PCN --> BIN
    PCN --> Last4
    PCN --> Brand
    PCN --> Init
    PCN --> CoreSchema
    PCN --> Masked
    
    Init --> ValidateDigits
    Init --> ValidateLuhn
    Init --> ValidateBrand
    ValidateBrand --> IdentifyBrand
    
    CoreSchema --> Validate
    Validate --> Init
    
    Brand --> BrandEnum
    BrandEnum --> Visa
    BrandEnum --> MC
    BrandEnum --> Amex
    BrandEnum --> Other
    
    style PCN fill:#e1f5ff,stroke:#333,stroke-width:3px
    style BrandEnum fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Diagram: PaymentCardNumber Class Structure and Component Relationships**

This diagram shows how `PaymentCardNumber` inherits from `str` and organizes its functionality into class variables (validation constraints), instance attributes (extracted card data), validation methods (multi-stage verification), and Pydantic integration hooks.

**Sources:** [pydantic_extra_types/payment.py:14-59](), [pydantic_extra_types/payment.py:82-86]()

---

## Validation Flow

The validation process follows a strict sequence, with each stage building on the previous one:

```mermaid
graph TD
    Input["Input: str<br/>(user-provided card number)"]
    
    CoreSchema["core_schema.str_schema<br/>(min_length=12, max_length=19,<br/>strip_whitespace=True)"]
    
    Validate["PaymentCardNumber.validate()<br/>[payment.py:70-80]"]
    
    Init["PaymentCardNumber.__init__()<br/>[payment.py:51-58]"]
    
    Stage1["validate_digits(card_number)<br/>[payment.py:89-99]"]
    Stage1Check{{"All characters<br/>are digits?"}}
    
    Stage2["validate_luhn_check_digit(card_number)<br/>[payment.py:102-128]"]
    Stage2Check{{"Luhn checksum<br/>valid?"}}
    
    Stage3Extract["Extract bin, last4<br/>[payment.py:56-57]"]
    
    Stage4["validate_brand(card_number)<br/>[payment.py:202-227]"]
    Stage4a["_identify_brand(card_number)<br/>[payment.py:131-199]"]
    Stage4Check{{"Length matches<br/>brand requirements?"}}
    
    Success["PaymentCardNumber instance<br/>with bin, last4, brand"]
    
    Error1["PydanticCustomError<br/>payment_card_number_digits"]
    Error2["PydanticCustomError<br/>payment_card_number_luhn"]
    Error3["PydanticCustomError<br/>payment_card_number_brand"]
    
    Input --> CoreSchema
    CoreSchema --> Validate
    Validate --> Init
    
    Init --> Stage1
    Stage1 --> Stage1Check
    Stage1Check -->|"No"| Error1
    Stage1Check -->|"Yes"| Stage2
    
    Stage2 --> Stage2Check
    Stage2Check -->|"No"| Error2
    Stage2Check -->|"Yes"| Stage3Extract
    
    Stage3Extract --> Stage4
    Stage4 --> Stage4a
    Stage4a --> Stage4Check
    Stage4Check -->|"No"| Error3
    Stage4Check -->|"Yes"| Success
    
    style Input fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Success fill:#d4edda,stroke:#333,stroke-width:2px
    style Error1 fill:#f8d7da,stroke:#333,stroke-width:2px
    style Error2 fill:#f8d7da,stroke:#333,stroke-width:2px
    style Error3 fill:#f8d7da,stroke:#333,stroke-width:2px
```

**Diagram: PaymentCardNumber Validation Pipeline**

This diagram illustrates the complete validation flow from input to validated instance. The process is fail-fast: each stage must pass before proceeding to the next. The three custom error types provide specific feedback about which validation stage failed.

**Sources:** [pydantic_extra_types/payment.py:51-80](), [pydantic_extra_types/payment.py:89-227]()

---

## Supported Card Brands

The `PaymentCardBrand` enum defines 14 supported card brands, each identified by specific BIN ranges:

| Brand | Enum Value | BIN Pattern | Valid Lengths | Detection Logic |
|-------|-----------|-------------|---------------|-----------------|
| **Visa** | `visa` | Starts with `4` | 13, 16, 19 | [payment.py:141-142]() |
| **Mastercard** | `mastercard` | `51-55` or `2221-2720` | 16 | [payment.py:145-146]() |
| **American Express** | `amex` | `34` or `37` | 15 | [payment.py:149-150]() |
| **Mir** | `mir` | `2200-2204` | 16-19 | [payment.py:153-154]() |
| **Maestro** | `maestro` | `5018`, `5020`, `5038`, `5893`, `6304`, `6759`, `6761-6763`, `676770`, `676774` | 12-19 | [payment.py:157-160]() |
| **Discover** | `discover` | Starts with `65`, `644-649`, or `6011` | 16-19 | [payment.py:163-164]() |
| **Verve** | `verve` | `506099-506198`, `650002-650027`, `507865-507964` | 16, 18, 19 | [payment.py:167-172]() |
| **Dankort** | `dankort` | `5019` or `4571` | 16 | [payment.py:175-176]() |
| **Troy** | `troy` | Starts with `9792` | 16 | [payment.py:179-180]() |
| **UnionPay** | `unionpay` | `62` or `81` | 16, 19 | [payment.py:183-184]() |
| **JCB** | `jcb` | `3528-3589` | 16, 19 | [payment.py:187-188]() |
| **Diners Club** | `diners_club` | `30`, `36`, `38`, `39`, or `55` | 14-19 (varies) | [payment.py:191-196]() |
| **Other** | `other` | Any pattern not matching above | Any length | [payment.py:199]() |

The brand detection uses a waterfall pattern: the first matching pattern determines the brand. If no pattern matches, the brand is classified as `other` and no length validation is performed.

**Sources:** [pydantic_extra_types/payment.py:14-30](), [pydantic_extra_types/payment.py:131-199]()

---

## Brand Identification Algorithm

```mermaid
graph TD
    Start["_identify_brand(card_number)<br/>[payment.py:131]"]
    
    CheckVisa{{"card_number[0] == '4'?"}}
    ReturnVisa["Return:<br/>(PaymentCardBrand.visa,<br/>[13, 16, 19])"]
    
    CheckMC{{"51 <= first_2_digits <= 55<br/>OR<br/>2221 <= first_4_digits <= 2720?"}}
    ReturnMC["Return:<br/>(PaymentCardBrand.mastercard,<br/>[16])"]
    
    CheckAmex{{"card_number[:2] in<br/>{'34', '37'}?"}}
    ReturnAmex["Return:<br/>(PaymentCardBrand.amex,<br/>[15])"]
    
    CheckMir{{"2200 <= first_4_digits <= 2204?"}}
    ReturnMir["Return:<br/>(PaymentCardBrand.mir,<br/>list(range(16, 20)))"]
    
    CheckMaestro{{"card_number[:4] in<br/>{'5018', '5020', ...}<br/>OR specific 6-digit prefixes?"}}
    ReturnMaestro["Return:<br/>(PaymentCardBrand.maestro,<br/>list(range(12, 20)))"]
    
    CheckDiscover{{"Starts with '65' OR<br/>644 <= first_3_digits <= 649<br/>OR starts with '6011'?"}}
    ReturnDiscover["Return:<br/>(PaymentCardBrand.discover,<br/>list(range(16, 20)))"]
    
    CheckVerve{{"506099 <= first_6_digits <= 506198<br/>OR other Verve ranges?"}}
    ReturnVerve["Return:<br/>(PaymentCardBrand.verve,<br/>[16, 18, 19])"]
    
    MoreChecks["Continue checking:<br/>Dankort, Troy, UnionPay,<br/>JCB, Diners Club"]
    
    FallbackOther["Return:<br/>(PaymentCardBrand.other,<br/>[])"]
    
    Start --> CheckVisa
    CheckVisa -->|"Yes"| ReturnVisa
    CheckVisa -->|"No"| CheckMC
    CheckMC -->|"Yes"| ReturnMC
    CheckMC -->|"No"| CheckAmex
    CheckAmex -->|"Yes"| ReturnAmex
    CheckAmex -->|"No"| CheckMir
    CheckMir -->|"Yes"| ReturnMir
    CheckMir -->|"No"| CheckMaestro
    CheckMaestro -->|"Yes"| ReturnMaestro
    CheckMaestro -->|"No"| CheckDiscover
    CheckDiscover -->|"Yes"| ReturnDiscover
    CheckDiscover -->|"No"| CheckVerve
    CheckVerve -->|"Yes"| ReturnVerve
    CheckVerve -->|"No"| MoreChecks
    MoreChecks --> FallbackOther
    
    style Start fill:#e1f5ff,stroke:#333,stroke-width:2px
    style FallbackOther fill:#fff3cd,stroke:#333,stroke-width:2px
```

**Diagram: Brand Detection Decision Tree**

The `_identify_brand` method uses a sequential pattern-matching approach. Each check examines specific digit positions (first digit, first 2 digits, first 4 digits, or first 6 digits) to identify the card brand. The method returns both the brand and the valid length list for that brand.

**Sources:** [pydantic_extra_types/payment.py:131-199]()

---

## Luhn Algorithm Implementation

The Luhn algorithm validation is implemented in `validate_luhn_check_digit()`:

```python
# Simplified representation of the algorithm
sum_ = int(card_number[-1])  # Start with check digit
length = len(card_number)
parity = length % 2

for i in range(length - 1):
    digit = int(card_number[i])
    if i % 2 == parity:
        digit *= 2
    if digit > 9:
        digit -= 9
    sum_ += digit

valid = sum_ % 10 == 0
```

The implementation processes digits from left to right, doubling every other digit based on the card length parity. If a doubled digit exceeds 9, it subtracts 9 (equivalent to adding the digits). The card is valid if the sum modulo 10 equals zero.

**Sources:** [pydantic_extra_types/payment.py:102-128]()

---

## Usage in Pydantic Models

### Basic Usage

```python
from pydantic import BaseModel
from pydantic_extra_types.payment import PaymentCardNumber

class PaymentCard(BaseModel):
    card_number: PaymentCardNumber

# Valid card
card = PaymentCard(card_number="4050000000000001")
print(card.card_number.brand)  # PaymentCardBrand.visa
print(card.card_number.bin)    # "405000"
print(card.card_number.last4)  # "0001"
print(card.card_number.masked) # "405000******0001"

# Validation errors occur for:
# - Non-digit characters
# - Invalid Luhn checksum
# - Incorrect length for detected brand
```

### Accessing Card Information

The validated `PaymentCardNumber` instance provides four key pieces of information:

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `bin` | `str` | First 6 digits (Bank Identification Number) | `"405000"` |
| `last4` | `str` | Last 4 digits | `"0001"` |
| `brand` | `PaymentCardBrand` | Detected card brand | `PaymentCardBrand.visa` |
| `masked` | `str` | Masked display format (property) | `"405000******0001"` |

The `masked` property is calculated as: `bin + ('*' * (len(card) - 10)) + last4`, ensuring the BIN and last 4 digits are visible while masking the middle digits.

**Sources:** [pydantic_extra_types/payment.py:44-49](), [pydantic_extra_types/payment.py:82-86](), [tests/test_types_payment.py:165-169]()

---

## Pydantic Integration

The `PaymentCardNumber` type integrates with Pydantic through the `__get_pydantic_core_schema__` hook:

```mermaid
graph LR
    subgraph "User Model Definition"
        UserModel["class PaymentCard(BaseModel):<br/>    card_number: PaymentCardNumber"]
    end
    
    subgraph "Pydantic Core Schema Generation"
        GetSchema["PaymentCardNumber.<br/>__get_pydantic_core_schema__()<br/>[payment.py:61-67]"]
        
        StrSchema["core_schema.str_schema(<br/>    min_length=12,<br/>    max_length=19,<br/>    strip_whitespace=True<br/>)"]
        
        Wrapper["core_schema.with_info_after_<br/>validator_function(<br/>    PaymentCardNumber.validate,<br/>    str_schema<br/>)"]
    end
    
    subgraph "Validation Runtime"
        Input["Input String"]
        StrValidation["String Schema<br/>Validation"]
        CustomValidation["PaymentCardNumber.validate()<br/>[payment.py:70-80]"]
        Output["PaymentCardNumber<br/>Instance"]
    end
    
    UserModel --> GetSchema
    GetSchema --> StrSchema
    StrSchema --> Wrapper
    
    Input --> StrValidation
    StrValidation --> CustomValidation
    CustomValidation --> Output
    
    Wrapper -.->|"defines"| StrValidation
    Wrapper -.->|"defines"| CustomValidation
    
    style UserModel fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Output fill:#d4edda,stroke:#333,stroke-width:2px
```

**Diagram: Pydantic Schema Integration Flow**

The schema definition creates a two-stage validation: first, Pydantic's core validates the string constraints (length, whitespace stripping), then the custom `validate` method performs payment card-specific validation.

**Sources:** [pydantic_extra_types/payment.py:61-80]()

---

## JSON Schema Generation

When `model_json_schema()` is called, `PaymentCardNumber` generates the following JSON schema:

```json
{
    "type": "string",
    "minLength": 12,
    "maxLength": 19
}
```

The schema does not include a `format` field or pattern constraint, as payment card validation requires the Luhn algorithm which cannot be expressed in JSON Schema regex patterns. The length constraints reflect the minimum (12 digits for some Maestro cards) and maximum (19 digits for some Visa and other cards) valid card lengths.

**Sources:** [tests/test_json_schema.py:73-87]()

---

## Error Handling

The `PaymentCardNumber` type raises three specific error types during validation:

### Error Types Table

| Error Type | Raised By | Condition | Error Message |
|-----------|-----------|-----------|---------------|
| `payment_card_number_digits` | `validate_digits()` | Input contains non-digit characters | `"Card number is not all digits"` |
| `payment_card_number_luhn` | `validate_luhn_check_digit()` | Luhn checksum fails | `"Card number is not luhn valid"` |
| `payment_card_number_brand` | `validate_brand()` | Length doesn't match detected brand | `"Length for a {brand} card must be {required_length}"` |

Additionally, Pydantic's core string validation can raise:
- `string_type` - if input is not a string
- `string_too_short` - if input has fewer than 12 characters
- `string_too_long` - if input has more than 19 characters

All errors are raised as `PydanticCustomError` instances, which integrate with Pydantic's error handling system and can be caught with `ValidationError`.

**Sources:** [pydantic_extra_types/payment.py:89-227](), [tests/test_types_payment.py:171-184]()

---

## Class Variables and Configuration

The `PaymentCardNumber` class defines three class variables that control validation behavior:

```python
class PaymentCardNumber(str):
    strip_whitespace: ClassVar[bool] = True  # Remove leading/trailing whitespace
    min_length: ClassVar[int] = 12          # Minimum card number length
    max_length: ClassVar[int] = 19          # Maximum card number length
```

These class variables are passed to Pydantic's `core_schema.str_schema()` during schema generation and cannot be overridden per-field. The values are:

- **`strip_whitespace=True`**: Automatically removes leading and trailing whitespace before validation, allowing users to input card numbers with accidental spaces
- **`min_length=12`**: Reflects the shortest valid card numbers (some Maestro cards)
- **`max_length=19`**: Reflects the longest valid card numbers (some Visa, Discover, JCB, and Diners Club cards)

**Sources:** [pydantic_extra_types/payment.py:38-42](), [pydantic_extra_types/payment.py:61-67]()

---

## Test Coverage

The payment card validation is comprehensively tested across multiple dimensions:

### Test Categories

| Test File | Focus | Key Test Cases |
|-----------|-------|----------------|
| `test_types_payment.py` | Validation logic | 90+ test cases covering all brands, Luhn validation, error cases |
| `test_json_schema.py` | Schema generation | Verifies correct minLength/maxLength in JSON schema |

### Brand-Specific Test Coverage

The test suite includes valid card numbers for all 14 supported brands:

```python
# Sample test constants from test_types_payment.py
VALID_AMEX = '370000000000002'           # 15 digits
VALID_MC = '5100000000000003'            # 16 digits
VALID_VISA_13 = '4050000000001'          # 13 digits
VALID_VISA_16 = '4050000000000001'       # 16 digits
VALID_VISA_19 = '4050000000000000001'    # 19 digits
VALID_MIR_16 = '2200000000000004'        # 16 digits (MIR)
# ... and 20+ more constants
```

Each brand is tested for:
- Correct brand identification
- Valid length acceptance
- Luhn algorithm compliance
- Rejection of invalid lengths

**Sources:** [tests/test_types_payment.py:10-36](), [tests/test_types_payment.py:100-163](), [tests/test_json_schema.py:73-87]()

---

# Page: Currency and Banking Codes

# Currency and Banking Codes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/currency_code.py](pydantic_extra_types/currency_code.py)
- [tests/test_currency_code.py](tests/test_currency_code.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_phone_numbers.py](tests/test_phone_numbers.py)
- [tests/test_phone_numbers_validator.py](tests/test_phone_numbers_validator.py)
- [tests/test_routing_number.py](tests/test_routing_number.py)

</details>



## Purpose and Scope

This document covers the financial identifier validation types provided by pydantic-extra-types, specifically for validating international currency codes according to the ISO 4217 standard and US banking routing numbers. These types enable type-safe handling of financial identifiers in Pydantic models with automatic validation against official registries.

For validation of payment card numbers, see [Payment Card Validation](#4.1). For other financial and network validation types, see the [Financial Types](#4) overview.

## Overview

The pydantic-extra-types package provides three primary types for financial identifiers:

| Type | Standard | Purpose | Dependencies |
|------|----------|---------|--------------|
| `ISO4217` | ISO 4217 | Validates all ISO 4217 currency codes including bonds, metals, and test codes | `pycountry` |
| `Currency` | ISO 4217 (filtered) | Validates everyday currency codes, excluding bonds, precious metals, and testing codes | `pycountry` |
| `ABARoutingNumber` | ABA Standard | Validates US bank routing transit numbers using checksum validation | None |

All types are implemented as string subclasses that integrate with Pydantic's validation system through the `__get_pydantic_core_schema__` hook pattern.

**Sources:** [pydantic_extra_types/currency_code.py:1-181](), [tests/test_routing_number.py:1-42]()

## Type Relationships and Architecture

```mermaid
graph TB
    subgraph "Currency Code Types"
        ISO4217["ISO4217<br/>(str subclass)<br/>pydantic_extra_types/currency_code.py"]
        Currency["Currency<br/>(str subclass)<br/>pydantic_extra_types/currency_code.py"]
        FilterSet["_CODES_FOR_BONDS_METAL_TESTING<br/>(set of excluded codes)"]
    end
    
    subgraph "Banking Types"
        ABARoutingNumber["ABARoutingNumber<br/>(str subclass)<br/>pydantic_extra_types/routing_number.py"]
    end
    
    subgraph "External Dependencies"
        pycountry["pycountry.currencies<br/>(ISO 4217 data source)"]
    end
    
    subgraph "Pydantic Integration"
        CoreSchema["core_schema.with_info_after_validator_function"]
        JSONSchema["__get_pydantic_json_schema__"]
        ValidationInfo["core_schema.ValidationInfo"]
    end
    
    pycountry -->|"provides currency data"| ISO4217
    ISO4217 -->|"allowed_countries_list"| Currency
    FilterSet -->|"excludes codes"| Currency
    
    ISO4217 --> CoreSchema
    Currency --> CoreSchema
    ABARoutingNumber --> CoreSchema
    
    ISO4217 --> JSONSchema
    Currency --> JSONSchema
    
    CoreSchema --> ValidationInfo
    
    style ISO4217 fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Currency fill:#e1f5ff,stroke:#333,stroke-width:2px
    style ABARoutingNumber fill:#e1f5ff,stroke:#333,stroke-width:2px
    style pycountry fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [pydantic_extra_types/currency_code.py:1-181]()

## ISO4217: Full Currency Code Validation

The `ISO4217` class validates currency codes according to the complete ISO 4217 standard, including all registered codes.

### Implementation Details

The `ISO4217` class is defined at [pydantic_extra_types/currency_code.py:34-91]() and provides:

- **Data Source**: Uses `pycountry.currencies` to obtain the authoritative list of currency codes
- **Allowed Values**: Stored in `allowed_countries_list` (class attribute) and `allowed_currencies` (set for O(1) lookup)
- **Normalization**: Converts input to uppercase automatically
- **String Length**: Enforces exactly 3 characters (min_length=3, max_length=3)

### Validation Flow

```mermaid
graph LR
    Input["Input String<br/>(e.g., 'usd')"]
    Schema["core_schema.str_schema<br/>(min_length=3, max_length=3)"]
    Normalize["_validate method<br/>uppercase conversion"]
    Lookup["Check in allowed_currencies set"]
    Success["Return validated code<br/>(e.g., 'USD')"]
    Error["PydanticCustomError<br/>'ISO4217'"]
    
    Input --> Schema
    Schema --> Normalize
    Normalize --> Lookup
    Lookup -->|"valid"| Success
    Lookup -->|"invalid"| Error
```

### Usage Example

```python
from pydantic import BaseModel
from pydantic_extra_types.currency_code import ISO4217

class Transaction(BaseModel):
    currency: ISO4217

# Valid codes (including special codes)
Transaction(currency='USD')  # US Dollar
Transaction(currency='eur')  # Normalized to 'EUR'
Transaction(currency='XAU')  # Gold (precious metal code)
Transaction(currency='XTS')  # Test currency code
```

### Included Code Categories

The `ISO4217` type accepts all standard categories:

- **National Currencies**: USD, EUR, GBP, JPY, etc.
- **Precious Metals**: XAU (gold), XAG (silver), XPD (palladium), XPT (platinum)
- **Special Drawing Rights**: XDR
- **Bond Market Units**: XBA, XBB, XBC, XBD
- **Testing Codes**: XTS
- **No Currency**: XXX

**Sources:** [pydantic_extra_types/currency_code.py:34-91](), [tests/test_currency_code.py:10-32]()

## Currency: Everyday Currencies Only

The `Currency` class provides a filtered subset of ISO 4217 codes, excluding codes not typically used in regular transactions.

### Excluded Codes

The following codes from `_CODES_FOR_BONDS_METAL_TESTING` are excluded:

```python
_CODES_FOR_BONDS_METAL_TESTING = {
    'XTS',  # testing
    'XAU',  # gold
    'XAG',  # silver
    'XPD',  # palladium
    'XPT',  # platinum
    'XBA',  # Bond Markets Unit European Composite Unit (EURCO)
    'XBB',  # Bond Markets Unit European Monetary Unit (E.M.U.-6)
    'XBC',  # Bond Markets Unit European Unit of Account 9 (E.U.A.-9)
    'XBD',  # Bond Markets Unit European Unit of Account 17 (E.U.A.-17)
    'XXX',  # no currency
    'XDR',  # SDR (Special Drawing Right)
}
```

### Implementation Pattern

```mermaid
graph TB
    ISO4217List["ISO4217.allowed_countries_list<br/>(all currency codes)"]
    FilterFunc["filter() function<br/>excludes _CODES_FOR_BONDS_METAL_TESTING"]
    CurrencyList["Currency.allowed_countries_list<br/>(everyday currencies only)"]
    CurrencySet["Currency.allowed_currencies<br/>(set for validation)"]
    
    ISO4217List --> FilterFunc
    FilterFunc --> CurrencyList
    CurrencyList --> CurrencySet
    
    Validate["_validate method"]
    Input["Input currency code"]
    Check["Check in allowed_currencies"]
    Success["Return uppercase code"]
    Error["PydanticCustomError<br/>'InvalidCurrency'"]
    
    Input --> Validate
    Validate --> Check
    CurrencySet -.->|"used by"| Check
    Check -->|"valid"| Success
    Check -->|"invalid or excluded"| Error
```

### Validation Logic

The `Currency._validate` method at [pydantic_extra_types/currency_code.py:118-140]() performs:

1. **Uppercase Normalization**: Converts input to uppercase
2. **Set Membership Check**: Validates against `allowed_currencies`
3. **Error Handling**: Raises `PydanticCustomError` with type `'InvalidCurrency'` for invalid or excluded codes

### Usage Example

```python
from pydantic import BaseModel
from pydantic_extra_types.currency_code import Currency

class PaymentRequest(BaseModel):
    amount: float
    currency: Currency

# Valid everyday currencies
PaymentRequest(amount=100.0, currency='USD')  # ✓
PaymentRequest(amount=50.0, currency='eur')   # ✓ Normalized to 'EUR'

# Excluded codes raise validation errors
PaymentRequest(amount=1.0, currency='XAU')    # ✗ Gold not allowed
PaymentRequest(amount=1.0, currency='XTS')    # ✗ Test code not allowed
```

**Sources:** [pydantic_extra_types/currency_code.py:93-181](), [tests/test_currency_code.py:14-77]()

## JSON Schema Generation

Both currency types implement custom JSON schema generation for API documentation and OpenAPI integration.

### Schema Characteristics

| Type | Schema Feature | Value |
|------|----------------|-------|
| `ISO4217` | `type` | `"string"` |
| `ISO4217` | `enum` | All ISO 4217 codes (sorted alphabetically) |
| `ISO4217` | `minLength` | `3` |
| `ISO4217` | `maxLength` | `3` |
| `Currency` | `type` | `"string"` |
| `Currency` | `enum` | Everyday currencies only (sorted) |
| `Currency` | `minLength` | `3` |
| `Currency` | `maxLength` | `3` |

### JSON Schema Output Example

The test at [tests/test_json_schema.py:330-362]() validates the generated schemas:

```python
# ISO4217 generates:
{
    'properties': {
        'x': {
            'title': 'X',
            'type': 'string',
            'enum': currencies,  # All pycountry.currencies
            'maxLength': 3,
            'minLength': 3,
        }
    },
    'required': ['x'],
    'title': 'Model',
    'type': 'object',
}

# Currency generates:
{
    'properties': {
        'x': {
            'title': 'X',
            'type': 'string',
            'enum': everyday_currencies,  # Filtered list
            'maxLength': 3,
            'minLength': 3,
        }
    },
    'required': ['x'],
    'title': 'Model',
    'type': 'object',
}
```

### Enum Generation Logic

```mermaid
graph TB
    subgraph "ISO4217 Schema Generation"
        ISO4217Schema["__get_pydantic_json_schema__"]
        ISO4217Handler["handler(schema)"]
        ISO4217List["allowed_countries_list"]
        ISO4217Update["json_schema.update<br/>({'enum': allowed_countries_list})"]
        ISO4217Out["JSON Schema with all codes"]
        
        ISO4217Schema --> ISO4217Handler
        ISO4217Handler --> ISO4217Update
        ISO4217List --> ISO4217Update
        ISO4217Update --> ISO4217Out
    end
    
    subgraph "Currency Schema Generation"
        CurrencySchema["__get_pydantic_json_schema__"]
        CurrencyHandler["handler(schema)"]
        CurrencyList["allowed_countries_list<br/>(filtered)"]
        CurrencyUpdate["json_schema.update<br/>({'enum': allowed_countries_list})"]
        CurrencyOut["JSON Schema with filtered codes"]
        
        CurrencySchema --> CurrencyHandler
        CurrencyHandler --> CurrencyUpdate
        CurrencyList --> CurrencyUpdate
        CurrencyUpdate --> CurrencyOut
    end
```

**Sources:** [pydantic_extra_types/currency_code.py:84-91](), [pydantic_extra_types/currency_code.py:162-180](), [tests/test_json_schema.py:330-362]()

## ABA Routing Number Validation

The `ABARoutingNumber` type validates US bank routing transit numbers using the ABA checksum algorithm.

### Validation Requirements

Based on tests at [tests/test_routing_number.py:1-42](), the `ABARoutingNumber` validates:

1. **String Type**: Input must be a string
2. **Length**: Exactly 9 characters
3. **Numeric**: All characters must be digits
4. **Checksum**: Must pass ABA routing number checksum validation

### Checksum Algorithm

```mermaid
graph TB
    Input["9-digit routing number<br/>(e.g., '122105155')"]
    LengthCheck["Length == 9?"]
    DigitCheck["All digits?"]
    ChecksumCalc["Calculate ABA checksum:<br/>3(d1+d4+d7) + 7(d2+d5+d8) + (d3+d6+d9)"]
    ModuloCheck["Result % 10 == 0?"]
    Success["Valid routing number"]
    Error["Validation error"]
    
    Input --> LengthCheck
    LengthCheck -->|"No"| Error
    LengthCheck -->|"Yes"| DigitCheck
    DigitCheck -->|"No"| Error
    DigitCheck -->|"Yes"| ChecksumCalc
    ChecksumCalc --> ModuloCheck
    ModuloCheck -->|"Yes"| Success
    ModuloCheck -->|"No"| Error
```

### Valid and Invalid Examples

From [tests/test_routing_number.py:27-36]():

**Valid Routing Numbers** (pass checksum):
- `122105155`
- `122235821`
- `123103729`
- `074900783`

**Invalid Routing Numbers** (fail checksum):
- `122105154`
- `122235822`
- `123103723`
- `074900781`

### Error Messages

The implementation provides specific error messages for different failure modes:

| Error Condition | Error Message Pattern |
|----------------|----------------------|
| Non-string input | `Input should be a valid string` |
| Wrong length | `String should have at (most\|least) 9 characters` |
| Non-numeric | `routing number is not all digits` |
| Checksum failure | `Incorrect ABA routing transit number` |

**Sources:** [tests/test_routing_number.py:1-42]()

## Code Entity Map: Validation Pipeline

This diagram maps the validation flow to specific code entities:

```mermaid
graph TB
    subgraph "User Model Definition"
        UserModel["class MyModel(BaseModel):<br/>    currency: ISO4217"]
    end
    
    subgraph "pydantic_extra_types/currency_code.py"
        GetCoreSchema["ISO4217.__get_pydantic_core_schema__<br/>(lines 78-82)"]
        ValidateMethod["ISO4217._validate<br/>(lines 57-75)"]
        AllowedSet["ISO4217.allowed_currencies<br/>(line 54)"]
        AllowedList["ISO4217.allowed_countries_list<br/>(line 53)"]
    end
    
    subgraph "pycountry"
        PycountryCurrencies["pycountry.currencies<br/>(iterator)"]
    end
    
    subgraph "pydantic_core"
        StrSchema["core_schema.str_schema<br/>(min_length=3, max_length=3)"]
        WithInfoValidator["core_schema.with_info_after_validator_function"]
        ValidationInfo["core_schema.ValidationInfo"]
    end
    
    subgraph "Runtime Validation"
        Input["Input: 'usd'"]
        StrValidation["String length check"]
        CustomValidation["_validate call"]
        UpperCase["Uppercase: 'USD'"]
        SetLookup["'USD' in allowed_currencies?"]
        Output["Output: 'USD'"]
    end
    
    PycountryCurrencies -->|"list comprehension"| AllowedList
    AllowedList -->|"converted to set"| AllowedSet
    
    UserModel --> GetCoreSchema
    GetCoreSchema --> StrSchema
    GetCoreSchema --> WithInfoValidator
    WithInfoValidator -->|"wraps"| ValidateMethod
    
    Input --> StrValidation
    StrValidation --> CustomValidation
    CustomValidation --> UpperCase
    UpperCase --> SetLookup
    AllowedSet -.->|"used by"| SetLookup
    SetLookup --> Output
    
    ValidationInfo -.->|"passed to"| ValidateMethod
```

**Sources:** [pydantic_extra_types/currency_code.py:34-91]()

## Integration Patterns

### Using Currency Types in Models

```python
from pydantic import BaseModel
from pydantic_extra_types.currency_code import ISO4217, Currency

class InternationalTransaction(BaseModel):
    amount: float
    currency: ISO4217  # Allows all ISO 4217 codes
    
class RetailTransaction(BaseModel):
    amount: float
    currency: Currency  # Everyday currencies only
```

### Case-Insensitive Input

Both types normalize input to uppercase:

```python
# These are equivalent:
Transaction(currency='usd')
Transaction(currency='USD')
Transaction(currency='UsD')
# All validate to 'USD'
```

### Serialization Behavior

Currency types serialize as uppercase strings:

```python
model = Transaction(currency='eur')
model.model_dump()
# {'currency': 'EUR'}

model.model_dump_json()
# '{"currency":"EUR"}'
```

**Sources:** [tests/test_currency_code.py:28-50]()

## Dependency Requirements

### Required Installation

Currency validation requires the `pycountry` package:

```bash
pip install pydantic-extra-types[pycountry]
```

The module checks for `pycountry` at import time and raises a descriptive error if missing:

```python
try:
    import pycountry
except ModuleNotFoundError as e:
    raise RuntimeError(
        'The `currency_code` module requires "pycountry" to be installed. '
        'You can install it with "pip install pycountry".'
    ) from e
```

### ABA Routing Number

The `ABARoutingNumber` type has no external dependencies beyond Pydantic core.

**Sources:** [pydantic_extra_types/currency_code.py:10-16]()

## Error Handling

### ISO4217 Validation Errors

```python
from pydantic import ValidationError

try:
    model = Transaction(currency='OMG')  # Invalid code
except ValidationError as e:
    # Error message:
    # "Invalid ISO 4217 currency code. 
    #  See https://en.wikipedia.org/wiki/ISO_4217"
    # Error type: 'ISO4217'
    pass
```

### Currency Validation Errors

```python
try:
    model = PaymentRequest(amount=100, currency='XAU')  # Gold excluded
except ValidationError as e:
    # Error message:
    # "Invalid currency code. 
    #  See https://en.wikipedia.org/wiki/ISO_4217. 
    #  Bonds, testing and precious metals codes are not allowed."
    # Error type: 'InvalidCurrency'
    pass
```

### ABA Routing Number Errors

Different error types based on failure mode:

```python
# Length error
Model(routing_number='12345')  
# "String should have at least 9 characters"

# Non-digit error
Model(routing_number='A12345678')  
# "routing number is not all digits"

# Checksum error
Model(routing_number='122105154')  
# "Incorrect ABA routing transit number"
```

**Sources:** [tests/test_currency_code.py:53-77](), [tests/test_routing_number.py:13-42]()

---

# Page: Network and Infrastructure Types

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

# Page: Phone Number Validation

# Phone Number Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/phone_numbers.py](pydantic_extra_types/phone_numbers.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_phone_numbers.py](tests/test_phone_numbers.py)
- [tests/test_phone_numbers_validator.py](tests/test_phone_numbers_validator.py)
- [tests/test_routing_number.py](tests/test_routing_number.py)

</details>



## Purpose and Scope

This document describes the phone number validation types provided by pydantic-extra-types, which enable validation, parsing, and formatting of international phone numbers within Pydantic models. The implementation uses Google's libphonenumber library (via the `phonenumbers` Python package) to ensure comprehensive validation against global phone number standards.

For other network infrastructure types such as MAC addresses, see [MAC Address Validation](#5.2). For domain validation, see [Domain and Path Types](#5.3).

**Sources:** [pydantic_extra_types/phone_numbers.py:1-6]()

## Overview and Architecture

The phone number validation system provides two distinct approaches for validating phone numbers in Pydantic models:

1. **`PhoneNumber`** - A string subclass with class-level configuration
2. **`PhoneNumberValidator`** - A frozen dataclass for annotation-based configuration

Both approaches integrate with Pydantic's validation system and delegate phone number parsing and validation to the `phonenumbers` library.

```mermaid
graph TB
    subgraph "User Code"
        UserModel["BaseModel with<br/>PhoneNumber field"]
    end
    
    subgraph "pydantic_extra_types.phone_numbers"
        PhoneNumberClass["PhoneNumber<br/>(str subclass)"]
        PhoneNumberValidatorClass["PhoneNumberValidator<br/>(dataclass)"]
        
        subgraph "Configuration"
            ClassConfig["Class-level config:<br/>default_region_code<br/>supported_regions<br/>phone_format"]
            AnnotationConfig["Annotation config:<br/>default_region<br/>supported_regions<br/>number_format"]
        end
        
        subgraph "Validation Methods"
            ValidateMethod["PhoneNumber._validate()"]
            ParseMethod["PhoneNumberValidator._parse()"]
        end
        
        subgraph "Pydantic Integration"
            CoreSchema["__get_pydantic_core_schema__()<br/>Defines validation logic"]
            JSONSchema["__get_pydantic_json_schema__()<br/>Returns format: 'phone'"]
        end
    end
    
    subgraph "phonenumbers Library"
        ParseFunc["phonenumbers.parse()"]
        ValidateFunc["phonenumbers.is_valid_number()"]
        RegionFunc["phonenumbers.is_valid_number_for_region()"]
        FormatFunc["phonenumbers.format_number()"]
        PhoneNumberFormat["PhoneNumberFormat<br/>E164, RFC3966, NATIONAL, etc."]
    end
    
    UserModel --> PhoneNumberClass
    UserModel --> PhoneNumberValidatorClass
    
    PhoneNumberClass --> ClassConfig
    PhoneNumberClass --> ValidateMethod
    PhoneNumberClass --> CoreSchema
    PhoneNumberClass --> JSONSchema
    
    PhoneNumberValidatorClass --> AnnotationConfig
    PhoneNumberValidatorClass --> ParseMethod
    PhoneNumberValidatorClass --> CoreSchema
    PhoneNumberValidatorClass --> JSONSchema
    
    ValidateMethod --> ParseFunc
    ValidateMethod --> ValidateFunc
    ValidateMethod --> RegionFunc
    ValidateMethod --> FormatFunc
    
    ParseMethod --> ParseFunc
    ParseMethod --> ValidateFunc
    ParseMethod --> RegionFunc
    ParseMethod --> FormatFunc
    
    FormatFunc --> PhoneNumberFormat
    
    style PhoneNumberClass fill:#e1f5ff
    style PhoneNumberValidatorClass fill:#e1f5ff
    style CoreSchema fill:#ffe1e1
    style JSONSchema fill:#ffe1e1
```

**Sources:** [pydantic_extra_types/phone_numbers.py:28-138](), [pydantic_extra_types/phone_numbers.py:140-246]()

## PhoneNumber Class

The `PhoneNumber` class is a string subclass that provides phone number validation with class-level configuration. It is suitable when you want to create reusable custom phone number types by subclassing.

### Class Structure

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `default_region_code` | `str \| None` | `None` | Default region for parsing numbers without international prefix |
| `supported_regions` | `list[str]` | `[]` | List of allowed region codes; empty list means all regions allowed |
| `phone_format` | `str` | `'RFC3966'` | Output format (see Phone Number Formats section) |

### Basic Usage Pattern

```python
from pydantic import BaseModel
from pydantic_extra_types.phone_numbers import PhoneNumber

class Contact(BaseModel):
    name: str
    phone: PhoneNumber

c = Contact(name='Alice', phone='+1 650-253-0000')
print(c.phone)  # Output: tel:+1-650-253-0000
```

### Subclassing for Custom Behavior

```python
class USPhone(PhoneNumber):
    default_region_code = 'US'
    supported_regions = ['US']
    phone_format = 'NATIONAL'

# Accepts national format without country code
p = USPhone('650-253-0000')
print(p)  # Output: 650-253-0000
```

**Sources:** [pydantic_extra_types/phone_numbers.py:28-100](), [tests/test_phone_numbers.py:9-11]()

## PhoneNumberValidator Annotation

The `PhoneNumberValidator` is a frozen dataclass that provides annotation-based configuration. This approach is more flexible for defining multiple phone number types with different validation rules within the same model.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `default_region` | `str \| None` | `None` | Default region for parsing; `None` requires international prefix |
| `number_format` | `str` | `'RFC3966'` | Output format string |
| `supported_regions` | `Sequence[str] \| None` | `None` | Allowed region codes; `None` allows all regions |

### Usage Pattern with Annotations

```python
from typing import Annotated, Union
import phonenumbers
from pydantic import BaseModel
from pydantic_extra_types.phone_numbers import PhoneNumberValidator

# Define custom types
E164Number = Annotated[
    Union[str, phonenumbers.PhoneNumber], 
    PhoneNumberValidator(number_format='E164')
]

USNumber = Annotated[
    Union[str, phonenumbers.PhoneNumber],
    PhoneNumberValidator(
        supported_regions=['US'],
        default_region='US',
        number_format='E164'
    )
]

class Model(BaseModel):
    international_phone: E164Number
    us_phone: USNumber
```

### Input Type Support

The validator accepts two input types:
1. **String** - Parsed using `phonenumbers.parse()`
2. **`phonenumbers.PhoneNumber`** - Direct PhoneNumber objects (still validated)

**Sources:** [pydantic_extra_types/phone_numbers.py:140-192](), [tests/test_phone_numbers_validator.py:11-34]()

## Validation Flow

The following diagram shows the detailed validation process for both approaches:

```mermaid
graph TB
    Input["Input Value<br/>(str or PhoneNumber)"]
    
    subgraph "PhoneNumber._validate()"
        PN_Parse["phonenumbers.parse()<br/>with default_region_code"]
        PN_CheckValid["phonenumbers.is_valid_number()"]
        PN_CheckRegion{"supported_regions<br/>configured?"}
        PN_RegionValid["phonenumbers.is_valid_number_for_region()<br/>for each supported region"]
        PN_Format["phonenumbers.format_number()<br/>using phone_format"]
    end
    
    subgraph "PhoneNumberValidator._parse()"
        PNV_TypeCheck{"Input is<br/>PhoneNumber instance?"}
        PNV_Parse["phonenumbers.parse()<br/>with default_region"]
        PNV_UseInstance["Use PhoneNumber instance"]
        PNV_CheckValid["phonenumbers.is_valid_number()"]
        PNV_CheckRegion{"supported_regions<br/>configured?"}
        PNV_RegionValid["phonenumbers.is_valid_number_for_region()<br/>for each supported region"]
        PNV_Format["phonenumbers.format_number()<br/>using number_format"]
    end
    
    Output["Formatted Phone Number String"]
    Error1["PydanticCustomError:<br/>not a valid phone number"]
    Error2["PydanticCustomError:<br/>not from supported region"]
    
    Input --> PN_Parse
    Input --> PNV_TypeCheck
    
    PN_Parse -->|"Parse successful"| PN_CheckValid
    PN_Parse -->|"NumberParseException"| Error1
    PN_CheckValid -->|"Valid"| PN_CheckRegion
    PN_CheckValid -->|"Invalid"| Error1
    PN_CheckRegion -->|"Yes"| PN_RegionValid
    PN_CheckRegion -->|"No or empty"| PN_Format
    PN_RegionValid -->|"Valid for region"| PN_Format
    PN_RegionValid -->|"Invalid for all regions"| Error2
    PN_Format --> Output
    
    PNV_TypeCheck -->|"Yes"| PNV_UseInstance
    PNV_TypeCheck -->|"No"| PNV_Parse
    PNV_Parse -->|"Parse successful"| PNV_CheckValid
    PNV_Parse -->|"NumberParseException"| Error1
    PNV_UseInstance --> PNV_CheckValid
    PNV_CheckValid -->|"Valid"| PNV_CheckRegion
    PNV_CheckValid -->|"Invalid"| Error1
    PNV_CheckRegion -->|"Yes"| PNV_RegionValid
    PNV_CheckRegion -->|"No or None"| PNV_Format
    PNV_RegionValid -->|"Valid for region"| PNV_Format
    PNV_RegionValid -->|"Invalid for all regions"| Error2
    PNV_Format --> Output
    
    style Error1 fill:#ffcccc
    style Error2 fill:#ffcccc
    style Output fill:#ccffcc
```

**Sources:** [pydantic_extra_types/phone_numbers.py:116-131](), [pydantic_extra_types/phone_numbers.py:193-223]()

## Phone Number Formats

Both validation approaches support multiple output formats via the `phonenumbers.PhoneNumberFormat` enumeration. The format determines how the validated phone number is serialized as a string.

### Available Formats

| Format | Description | Example |
|--------|-------------|---------|
| `E164` | International format without separators | `+16502530000` |
| `INTERNATIONAL` | International format with separators | `+1 650-253-0000` |
| `NATIONAL` | National format (country-specific) | `(650) 253-0000` |
| `RFC3966` | URI format according to RFC 3966 | `tel:+1-650-253-0000` |

### Format Configuration

For `PhoneNumber` class:
```python
class E164Phone(PhoneNumber):
    phone_format = 'E164'
```

For `PhoneNumberValidator`:
```python
E164Type = Annotated[
    Union[str, phonenumbers.PhoneNumber],
    PhoneNumberValidator(number_format='E164')
]
```

**Sources:** [pydantic_extra_types/phone_numbers.py:98-99](), [pydantic_extra_types/phone_numbers.py:171-172](), [tests/test_phone_numbers_validator.py:19-26]()

## Regional Validation

Regional validation allows you to restrict phone numbers to specific countries or regions. This is useful for applications that only operate in certain geographic areas.

### Configuration

**Class-based approach:**
```python
class NAPhone(PhoneNumber):
    default_region_code = 'US'
    supported_regions = ['US', 'CA']  # North America only
```

**Annotation-based approach:**
```python
NANumber = Annotated[
    Union[str, phonenumbers.PhoneNumber],
    PhoneNumberValidator(
        supported_regions=['US', 'CA'],
        default_region='US'
    )
]
```

### Default Region Behavior

When a `default_region` (or `default_region_code`) is specified, phone numbers can be parsed without an international prefix:

- **Without default region:** `'650-253-0000'` → Validation error
- **With default region `'US'`:** `'650-253-0000'` → Successfully parsed as US number

### Region Validation Logic

The validation uses `phonenumbers.is_valid_number_for_region()` to check if the parsed number is valid for any of the supported regions. If `supported_regions` is empty or `None`, all regions are accepted.

**Sources:** [pydantic_extra_types/phone_numbers.py:92-96](), [pydantic_extra_types/phone_numbers.py:125-129](), [pydantic_extra_types/phone_numbers.py:218-221](), [tests/test_phone_numbers.py:33-49](), [tests/test_phone_numbers_validator.py:88-93]()

## Pydantic Integration

Both `PhoneNumber` and `PhoneNumberValidator` implement two key methods for Pydantic integration:

### Core Schema Generation

```mermaid
graph LR
    subgraph "PhoneNumber"
        PN_GetSchema["__get_pydantic_core_schema__()"]
        PN_Schema["with_info_after_validator_function<br/>_validate method<br/>str_schema()"]
    end
    
    subgraph "PhoneNumberValidator"
        PNV_GetSchema["__get_pydantic_core_schema__()"]
        PNV_Schema["no_info_before_validator_function<br/>_parse method (partial)<br/>str_schema()"]
    end
    
    subgraph "Pydantic Core"
        ValidationEngine["Validation Engine"]
    end
    
    PN_GetSchema --> PN_Schema
    PNV_GetSchema --> PNV_Schema
    
    PN_Schema --> ValidationEngine
    PNV_Schema --> ValidationEngine
    
    ValidationEngine --> ValidatedModel["Validated BaseModel<br/>with formatted phone string"]
```

### Implementation Details

**PhoneNumber uses `with_info_after_validator_function`:**
- Validates after string parsing
- Has access to `ValidationInfo`
- Method: `_validate(cls, phone_number: str, _: ValidationInfo) -> str`

**PhoneNumberValidator uses `no_info_before_validator_function`:**
- Validates before schema processing
- No `ValidationInfo` access needed
- Method: `_parse(region, number_format, supported_regions, phone_number) -> str`
- Uses `functools.partial` to bind configuration parameters

**Sources:** [pydantic_extra_types/phone_numbers.py:109-114](), [pydantic_extra_types/phone_numbers.py:116-131](), [pydantic_extra_types/phone_numbers.py:225-234]()

## JSON Schema Generation

Both approaches generate consistent JSON schemas with the `phone` format annotation, enabling proper OpenAPI documentation.

### Schema Structure

```json
{
  "type": "string",
  "format": "phone"
}
```

### Implementation

Both classes implement `__get_pydantic_json_schema__` identically:

```python
@classmethod
def __get_pydantic_json_schema__(
    cls, schema: core_schema.CoreSchema, handler: GetJsonSchemaHandler
) -> dict[str, Any]:
    json_schema = handler(schema)
    json_schema.update({'format': 'phone'})
    return json_schema
```

This ensures that generated OpenAPI schemas properly document phone number fields with the `phone` format, regardless of which validation approach is used.

**Sources:** [pydantic_extra_types/phone_numbers.py:101-107](), [pydantic_extra_types/phone_numbers.py:236-242](), [tests/test_json_schema.py:421-464]()

## Error Handling

The phone number validation system raises `PydanticCustomError` exceptions with specific error types:

### Error Types

| Error Message | Trigger Condition | Raised By |
|--------------|-------------------|-----------|
| `"value is not a valid phone number"` | Parse failure or invalid number | `_validate()`, `_parse()` |
| `"value is not from a supported region"` | Number not valid for any supported region | `_validate()`, `_parse()` |

### Validation Error Flow

```mermaid
graph TB
    Input["Input Value"]
    
    TypeCheck{"Is string or<br/>PhoneNumber?"}
    ParseAttempt["Attempt phonenumbers.parse()"]
    ParseSuccess{"Parse<br/>successful?"}
    ValidNumber{"is_valid_number()?"}
    RegionCheck{"supported_regions<br/>configured?"}
    RegionValid{"Valid for<br/>any region?"}
    
    Success["Return formatted string"]
    
    Error1["PydanticCustomError:<br/>value_error<br/>'value is not a valid phone number'"]
    Error2["PydanticCustomError:<br/>value_error<br/>'value is not from a supported region'"]
    
    Input --> TypeCheck
    TypeCheck -->|"No"| Error1
    TypeCheck -->|"Yes"| ParseAttempt
    ParseAttempt --> ParseSuccess
    ParseSuccess -->|"NumberParseException"| Error1
    ParseSuccess -->|"Yes"| ValidNumber
    ValidNumber -->|"No"| Error1
    ValidNumber -->|"Yes"| RegionCheck
    RegionCheck -->|"No/Empty"| Success
    RegionCheck -->|"Yes"| RegionValid
    RegionValid -->|"No"| Error2
    RegionValid -->|"Yes"| Success
    
    style Error1 fill:#ffcccc
    style Error2 fill:#ffcccc
    style Success fill:#ccffcc
```

### Example Error Messages

```python
# Invalid format
Contact(phone='555 1212')
# ValidationError: value is not a valid phone number

# Invalid number (parsed but not valid)
Contact(phone='+1 555-1212')
# ValidationError: value is not a valid phone number

# Valid number, wrong region
USContact(phone='+44 20 7946 0958')  # UK number in US-only field
# ValidationError: value is not from a supported region
```

**Sources:** [pydantic_extra_types/phone_numbers.py:120-129](), [pydantic_extra_types/phone_numbers.py:200-221](), [tests/test_phone_numbers.py:51-59](), [tests/test_phone_numbers_validator.py:95-103]()

## Validator Constructor Validation

The `PhoneNumberValidator` dataclass includes `__post_init__` validation to ensure configuration parameters are valid at construction time:

### Configuration Validation

```mermaid
graph TB
    Init["PhoneNumberValidator<br/>constructor called"]
    PostInit["__post_init__()"]
    
    CheckRegion{"default_region<br/>provided?"}
    ValidRegion{"In SUPPORTED_REGIONS?"}
    
    CheckFormat{"number_format<br/>valid?"}
    ValidFormat{"In PhoneNumberFormat<br/>enum values?"}
    
    CheckSupported{"supported_regions<br/>provided?"}
    ValidSupported{"All in SUPPORTED_REGIONS?"}
    
    Success["Validator instance created"]
    
    ErrorRegion["ValueError:<br/>'Invalid default region code'"]
    ErrorFormat["ValueError:<br/>'Invalid number format'"]
    ErrorSupported["ValueError:<br/>'Invalid supported region code'"]
    
    Init --> PostInit
    PostInit --> CheckRegion
    CheckRegion -->|"Yes"| ValidRegion
    CheckRegion -->|"No"| CheckFormat
    ValidRegion -->|"No"| ErrorRegion
    ValidRegion -->|"Yes"| CheckFormat
    
    CheckFormat --> ValidFormat
    ValidFormat -->|"No"| ErrorFormat
    ValidFormat -->|"Yes"| CheckSupported
    
    CheckSupported -->|"Yes"| ValidSupported
    CheckSupported -->|"No"| Success
    ValidSupported -->|"No"| ErrorSupported
    ValidSupported -->|"Yes"| Success
    
    style ErrorRegion fill:#ffcccc
    style ErrorFormat fill:#ffcccc
    style ErrorSupported fill:#ffcccc
    style Success fill:#ccffcc
```

### Validated Parameters

1. **`default_region`** - Must be in `phonenumbers.SUPPORTED_REGIONS`
2. **`number_format`** - Must be a valid `PhoneNumberFormat` attribute (uppercase, non-private)
3. **`supported_regions`** - Each region must be in `phonenumbers.SUPPORTED_REGIONS`

This early validation prevents runtime errors from misconfiguration.

**Sources:** [pydantic_extra_types/phone_numbers.py:177-191](), [tests/test_phone_numbers_validator.py:37-46]()

## Test Coverage

The phone number validation system has comprehensive test coverage across multiple test files:

### Test File Organization

| Test File | Focus | Key Test Cases |
|-----------|-------|----------------|
| `tests/test_phone_numbers.py` | `PhoneNumber` class behavior | Valid numbers, extensions, formatting, regions, hashing, equality |
| `tests/test_phone_numbers_validator.py` | `PhoneNumberValidator` annotation | Constructor validation, region support, format options, PhoneNumber instances |
| `tests/test_json_schema.py` | JSON schema generation | Schema format for both approaches |

### Coverage Areas

**Functional Tests:**
- Valid phone numbers with international prefix
- Phone numbers with extensions
- Invalid inputs (empty, numeric, objects, incomplete)
- Regional validation and restrictions
- Default region parsing
- Multiple output formats
- PhoneNumber instance inputs

**Integration Tests:**
- Pydantic BaseModel integration
- Serialization round-trips
- JSON schema generation
- TypeAdapter usage for optional fields

**Edge Cases:**
- Parsed but invalid numbers (e.g., 555 area code)
- Regional boundary conditions
- Configuration validation at construction time

**Sources:** [tests/test_phone_numbers.py:1-73](), [tests/test_phone_numbers_validator.py:1-103](), [tests/test_json_schema.py:421-464]()

## Dependencies

The phone number validation system requires the `phonenumbers` package, which must be installed separately:

```bash
pip install pydantic-extra-types[phonenumbers]
```

### Version Requirements

- `phonenumbers>=8,<10` - Google's libphonenumber Python port

### Import Handling

The module includes a try-except block to provide a clear error message if the dependency is missing:

```python
try:
    import phonenumbers
    from phonenumbers import PhoneNumber as BasePhoneNumber
    from phonenumbers.phonenumberutil import NumberParseException
except ModuleNotFoundError as e:
    raise RuntimeError(
        '`PhoneNumber` requires "phonenumbers" to be installed. '
        'You can install it with "pip install phonenumbers"'
    ) from e
```

**Sources:** [pydantic_extra_types/phone_numbers.py:18-25]()

## Usage Comparison

### When to Use PhoneNumber Class

- Creating domain-specific phone types by subclassing
- Need class-level defaults that apply to all instances
- Want simple type annotations without Union types
- Prefer object-oriented approach

### When to Use PhoneNumberValidator

- Need multiple phone types with different rules in one model
- Want annotation-based configuration
- Need to accept both strings and PhoneNumber instances
- Prefer functional/annotation-based approach
- Want more explicit type hints with Union types

### Feature Comparison Table

| Feature | PhoneNumber | PhoneNumberValidator |
|---------|-------------|---------------------|
| Configuration style | Class attributes | Constructor parameters |
| Subclassing | Yes | No (frozen dataclass) |
| Type annotation | Direct type | Annotated Union |
| Accepts PhoneNumber instances | No | Yes |
| Default region | `default_region_code` | `default_region` |
| Format parameter | `phone_format` | `number_format` |
| Validation timing | After string schema | Before string schema |

**Sources:** [pydantic_extra_types/phone_numbers.py:28-138](), [pydantic_extra_types/phone_numbers.py:140-246]()

---

# Page: MAC Address Validation

# MAC Address Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/mac_address.py](pydantic_extra_types/mac_address.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_mac_address.py](tests/test_mac_address.py)

</details>



## Purpose and Scope

This document covers the `MacAddress` type, which validates and normalizes MAC (Media Access Control) addresses in various standard formats. The implementation supports IEEE 802 MAC-48, EUI-48, EUI-64, and 20-octet format addresses with multiple separator conventions. The validated addresses are automatically normalized to a canonical colon-separated hexadecimal format.

For phone number validation, see [Phone Number Validation](#5.1). For other network types like domain names and S3 paths, see [Domain and Path Types](#5.3).

**Sources:** [pydantic_extra_types/mac_address.py:1-3]()

## MacAddress Type Overview

The `MacAddress` class extends Python's `str` type and provides automatic validation and normalization of MAC addresses. It accepts three separator styles and three different address lengths, then outputs a standardized colon-separated format.

| Property | Details |
|----------|---------|
| **Base Class** | `str` |
| **Module** | `pydantic_extra_types.mac_address` |
| **Primary Method** | `validate_mac_address()` |
| **Output Format** | Colon-separated hexadecimal (e.g., `00:00:5e:00:53:01`) |
| **Minimum Length** | 14 characters |

**Sources:** [pydantic_extra_types/mac_address.py:16-33]()

## Supported Formats

### Separator Styles

The `MacAddress` type accepts three standard separator conventions:

| Separator | Chunk Length | Example | Common Usage |
|-----------|--------------|---------|--------------|
| `:` (colon) | 2 characters | `00:00:5e:00:53:01` | IEEE 802, Linux, Unix systems |
| `-` (hyphen) | 2 characters | `00-00-5e-00-53-01` | Windows, Microsoft documentation |
| `.` (dot) | 4 characters | `0000.5e00.5301` | Cisco networking equipment |

### Address Lengths

The validator supports three standard MAC address lengths defined in `ALLOWED_CHUNK_COUNTS`:

| Format | Octets | Hex Pairs | Purpose |
|--------|--------|-----------|---------|
| MAC-48 / EUI-48 | 6 | 12 digits | Standard Ethernet MAC addresses |
| EUI-64 | 8 | 16 digits | IPv6 modified EUI-64 addresses |
| 20-octet | 20 | 40 digits | Extended addressing formats |

**Sources:** [pydantic_extra_types/mac_address.py:12-13](), [pydantic_extra_types/mac_address.py:77-94](), [tests/test_mac_address.py:13-67]()

## Validation Process

### Validation Flow Diagram

```mermaid
flowchart TD
    Input["Input String<br/>(e.g., '00-00-5e-00-53-01')"]
    Encode["Encode to bytes<br/>_validate()"]
    Decode["Decode to string<br/>validate_mac_address()"]
    LenCheck{"Length >= 14?"}
    LenError["PydanticCustomError:<br/>mac_address_len"]
    
    FindSep{"Find separator<br/>: - or ."}
    NoSepError["PydanticCustomError:<br/>Unrecognized format"]
    
    Split["Split by separator"]
    ChunkCheck{"All chunks<br/>correct length?"}
    ChunkError["PydanticCustomError:<br/>mac_address_format"]
    
    ByteCount{"Total bytes<br/>in (6, 8, 20)?"}
    CountError["PydanticCustomError:<br/>Invalid length"]
    
    ParseHex["Parse hex pairs<br/>to integers"]
    HexError["PydanticCustomError:<br/>from ValueError"]
    
    Normalize["Format as<br/>xx:xx:xx:xx:xx:xx"]
    Output["Normalized MAC<br/>(colon-separated)"]
    
    Input --> Encode
    Encode --> Decode
    Decode --> LenCheck
    LenCheck -->|"< 14"| LenError
    LenCheck -->|">= 14"| FindSep
    FindSep -->|"None found"| NoSepError
    FindSep -->|"Found"| Split
    Split --> ChunkCheck
    ChunkCheck -->|"No"| ChunkError
    ChunkCheck -->|"Yes"| ByteCount
    ByteCount -->|"No"| CountError
    ByteCount -->|"Yes"| ParseHex
    ParseHex -->|"Error"| HexError
    ParseHex -->|"Success"| Normalize
    Normalize --> Output
```

**Sources:** [pydantic_extra_types/mac_address.py:53-106]()

### Validation Algorithm

The validation process follows this sequence:

1. **Length Validation**: Input must be at least `MINIMUM_LENGTH` (14 characters) to accommodate the smallest valid format
2. **Separator Detection**: Iterates through separator candidates (`:`=2-char, `-`=2-char, `.`=4-char chunks)
3. **Format Verification**: Splits the input and verifies each chunk has the expected length
4. **Byte Count Validation**: Calculates total bytes and validates against `ALLOWED_CHUNK_COUNTS` (6, 8, or 20)
5. **Hexadecimal Parsing**: Converts each chunk to integer bytes with base-16 parsing
6. **Normalization**: Outputs in canonical format: lowercase hexadecimal pairs separated by colons

**Sources:** [pydantic_extra_types/mac_address.py:66-106]()

## Pydantic Integration

### Schema Registration

The `MacAddress` type integrates with Pydantic through the `__get_pydantic_core_schema__` hook:

```mermaid
flowchart LR
    Source["Type Annotation<br/>mac_address: MacAddress"]
    GetSchema["__get_pydantic_core_schema__<br/>(classmethod)"]
    BeforeValidator["with_info_before_validator_function"]
    Validate["_validate<br/>(classmethod)"]
    StrSchema["str_schema()"]
    CoreSchema["CoreSchema<br/>validation pipeline"]
    
    Source --> GetSchema
    GetSchema --> BeforeValidator
    BeforeValidator --> Validate
    BeforeValidator --> StrSchema
    Validate --> CoreSchema
    StrSchema --> CoreSchema
```

The integration creates a validation pipeline that:
- Registers `_validate` as a before-validator function
- Applies validation before the standard string schema
- Passes validation context through the `_info` parameter
- Returns the normalized string result

**Sources:** [pydantic_extra_types/mac_address.py:35-50]()

### Usage in Models

```python
from pydantic import BaseModel
from pydantic_extra_types.mac_address import MacAddress

class Network(BaseModel):
    mac_address: MacAddress

# Valid inputs - all normalize to colon format
network1 = Network(mac_address='00:00:5e:00:53:01')  # -> '00:00:5e:00:53:01'
network2 = Network(mac_address='00-00-5e-00-53-01')  # -> '00:00:5e:00:53:01'
network3 = Network(mac_address='0000.5e00.5301')     # -> '00:00:5e:00:53:01'

# EUI-64 format (8 octets)
network4 = Network(mac_address='02:00:5e:10:00:00:00:01')  # -> '02:00:5e:10:00:00:00:01'

# 20-octet format
network5 = Network(mac_address='00:00:00:00:fe:80:00:00:00:00:00:00:02:00:5e:10:00:00:00:01')
```

**Sources:** [pydantic_extra_types/mac_address.py:19-32](), [tests/test_mac_address.py:9-11](), [tests/test_mac_address.py:128-144]()

## JSON Schema Generation

The `MacAddress` type generates minimal JSON schema without format-specific constraints, allowing client-side flexibility:

```json
{
  "properties": {
    "x": {
      "title": "X",
      "type": "string"
    }
  },
  "required": ["x"],
  "title": "Model",
  "type": "object"
}
```

The schema specifies only `"type": "string"` without additional `format`, `pattern`, or length constraints. This design choice provides maximum compatibility with various MAC address formats and separators while delegating validation to the Pydantic runtime.

**Sources:** [tests/test_json_schema.py:138-151]()

## Validation Examples

### Valid Inputs by Format

The following table shows valid MAC address inputs and their normalized outputs:

| Input Format | Example Input | Normalized Output | Octet Count |
|--------------|---------------|-------------------|-------------|
| Colon (MAC-48) | `00:00:5e:00:53:01` | `00:00:5e:00:53:01` | 6 |
| Hyphen (MAC-48) | `00-00-5e-00-53-01` | `00:00:5e:00:53:01` | 6 |
| Dot (MAC-48) | `0000.5e00.5301` | `00:00:5e:00:53:01` | 6 |
| Colon (EUI-64) | `02:00:5e:10:00:00:00:01` | `02:00:5e:10:00:00:00:01` | 8 |
| Hyphen (EUI-64) | `02-00-5e-10-00-00-00-01` | `02:00:5e:10:00:00:00:01` | 8 |
| Dot (EUI-64) | `0200.5e10.0000.0001` | `02:00:5e:10:00:00:00:01` | 8 |
| Colon (20-octet) | `00:00:00:00:fe:80:00:00:00:00:00:00:02:00:5e:10:00:00:00:01` | `00:00:00:00:fe:80:00:00:00:00:00:00:02:00:5e:10:00:00:00:01` | 20 |

**Sources:** [tests/test_mac_address.py:13-67]()

### Invalid Inputs

Common validation failures include:

| Invalid Input | Error Type | Reason |
|---------------|------------|--------|
| `00:00:5e:00:53:1` | `mac_address_format` | Missing leading zero in last octet |
| `00-00-5e-00-53-0` | `mac_address_format` | Incomplete chunk |
| `00:00:5g:00:53:01` | `mac_address_format` | Invalid hexadecimal character |
| `1234` | `mac_address_len` | Length < 14 characters |
| `00-00-5e-00-53-01-01` | `mac_address_len` | Too many octets (7, not in allowed set) |
| `00:00:5e:00:53:01:` | `mac_address_format` | Trailing separator |

**Sources:** [tests/test_mac_address.py:38-66](), [tests/test_mac_address.py:94-106]()

## Error Handling

### Error Types

The `MacAddress` validator raises `PydanticCustomError` exceptions with specific error codes:

```mermaid
flowchart TD
    Input["MAC Address Input"]
    
    subgraph "Error Cases"
        LenErr["mac_address_len<br/>Length < 14 chars"]
        FmtErr["mac_address_format<br/>Invalid format/structure"]
        HexErr["mac_address_format<br/>Invalid hex digits"]
    end
    
    LenCheck{"Length check"}
    FmtCheck{"Format check"}
    HexParse{"Hex parse"}
    
    Success["Normalized MAC<br/>(str)"]
    
    Input --> LenCheck
    LenCheck -->|"Fail"| LenErr
    LenCheck -->|"Pass"| FmtCheck
    FmtCheck -->|"Fail"| FmtErr
    FmtCheck -->|"Pass"| HexParse
    HexParse -->|"Fail"| HexErr
    HexParse -->|"Pass"| Success
```

### Error Context

Each error type provides context for debugging:

**`mac_address_len`**: Raised when input is shorter than `MINIMUM_LENGTH`
- Context: `{'mac_address': <input>, 'required_length': 14}`
- Message: "Length for a {mac_address} MAC address must be {required_length}"

**`mac_address_format`**: Raised for structural or parsing issues
- Separator mismatch: "Must have the format xx{separator}xx{separator}..."
- Invalid octet count: Context includes `{'mac_address': <input>, 'required_length': (6, 8, 20)}`
- Hex parsing failure: "Unrecognized format"

**Sources:** [pydantic_extra_types/mac_address.py:71-106](), [tests/test_mac_address.py:136-144]()

## Implementation Details

### Key Constants and Variables

| Constant/Variable | Value | Purpose |
|-------------------|-------|---------|
| `MINIMUM_LENGTH` | `14` | Minimum character length for any valid MAC address |
| `ALLOWED_CHUNK_COUNTS` | `(6, 8, 20)` | Valid octet counts for MAC-48, EUI-64, and 20-octet formats |
| Separator tuples | `(':', 2), ('-', 2), ('.', 4)` | Separator character and corresponding chunk length |

**Sources:** [pydantic_extra_types/mac_address.py:12-13]()

### Normalization Logic

The normalization process in `validate_mac_address` converts all valid formats to lowercase colon-separated hexadecimal:

1. Parse input by detected separator
2. Extract hex pairs from each chunk (accounting for chunk length)
3. Convert each hex pair to integer byte value
4. Format each byte as 2-digit lowercase hex: `f'{b:02x}'`
5. Join with colons: `':'.join(formatted_bytes)`

**Sources:** [pydantic_extra_types/mac_address.py:96-104]()

## Code Entity Reference

### Class Hierarchy

```mermaid
classDiagram
    class str {
        <<builtin>>
    }
    
    class MacAddress {
        +__get_pydantic_core_schema__(cls, source, handler) CoreSchema
        +_validate(cls, __input_value, _) str
        +validate_mac_address(value: bytes) str
    }
    
    class BaseModel {
        <<pydantic>>
    }
    
    class Network {
        +mac_address: MacAddress
    }
    
    str <|-- MacAddress
    BaseModel <|-- Network
    Network --> MacAddress : uses
```

### Method Call Flow

```mermaid
sequenceDiagram
    participant User
    participant Pydantic as "Pydantic Validator"
    participant GetSchema as "__get_pydantic_core_schema__"
    participant Validate as "_validate"
    participant ValidateMAC as "validate_mac_address"
    
    User->>Pydantic: Network(mac_address="00-00-5e-00-53-01")
    Pydantic->>GetSchema: Get validation schema
    GetSchema-->>Pydantic: with_info_before_validator_function
    Pydantic->>Validate: _validate(input, info)
    Validate->>ValidateMAC: validate_mac_address(encoded_bytes)
    
    ValidateMAC->>ValidateMAC: Check length >= 14
    ValidateMAC->>ValidateMAC: Detect separator (-)
    ValidateMAC->>ValidateMAC: Split and validate chunks
    ValidateMAC->>ValidateMAC: Verify byte count = 6
    ValidateMAC->>ValidateMAC: Parse hex to integers
    ValidateMAC->>ValidateMAC: Format as "xx:xx:xx:xx:xx:xx"
    
    ValidateMAC-->>Validate: "00:00:5e:00:53:01"
    Validate-->>Pydantic: validated string
    Pydantic-->>User: Network(mac_address="00:00:5e:00:53:01")
```

**Sources:** [pydantic_extra_types/mac_address.py:35-106]()

---

# Page: Domain and Path Types

# Domain and Path Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/domain.py](pydantic_extra_types/domain.py)
- [pydantic_extra_types/s3.py](pydantic_extra_types/s3.py)
- [tests/test_coordinate.py](tests/test_coordinate.py)
- [tests/test_domain.py](tests/test_domain.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_s3.py](tests/test_s3.py)

</details>



This document covers types for validating domain names and infrastructure paths, specifically `DomainStr` and `S3Path`. These types are part of the Network and Infrastructure category (see [Network and Infrastructure Types](#5)) and provide validation for web domains and AWS S3 URLs.

For phone number validation, see [Phone Number Validation](#5.1). For MAC address validation, see [MAC Address Validation](#5.2).

## Overview

The domain and path types provide specialized validation for:
- **DomainStr**: Internet domain names with proper format validation
- **S3Path**: AWS S3 URLs with component extraction (bucket, key, last_key)

Both types are implemented as string subclasses with custom Pydantic integration hooks for validation and schema generation.

Sources: [pydantic_extra_types/domain.py:1-62](), [pydantic_extra_types/s3.py:1-70]()

## Type Architecture

```mermaid
graph TB
    subgraph "Domain and Path Types"
        DomainStr["DomainStr<br/>(str subclass)"]
        S3Path["S3Path<br/>(str subclass)"]
    end
    
    subgraph "Validation Components"
        DomainValidate["DomainStr.validate()<br/>DomainStr._validate()"]
        DomainRegex["_domain_re_pattern<br/>Regex validation"]
        S3Validate["S3Path._validate()"]
        S3Pattern["patt: ClassVar[str]<br/>s3:// URL pattern"]
    end
    
    subgraph "Parsed Components (S3Path only)"
        Bucket["bucket: str"]
        Key["key: str"]
        LastKey["last_key: str"]
    end
    
    subgraph "Pydantic Integration"
        CoreSchema["__get_pydantic_core_schema__"]
        JSONSchema["__get_pydantic_json_schema__"]
    end
    
    subgraph "Validation Results"
        ValidDomain["Valid domain string<br/>(lowercase, stripped)"]
        ValidS3["Valid S3Path object<br/>with component access"]
        Errors["PydanticCustomError<br/>ValidationError"]
    end
    
    DomainStr --> DomainValidate
    DomainValidate --> DomainRegex
    DomainRegex --> ValidDomain
    DomainRegex --> Errors
    
    S3Path --> S3Validate
    S3Validate --> S3Pattern
    S3Pattern --> ValidS3
    S3Pattern --> Errors
    
    ValidS3 --> Bucket
    ValidS3 --> Key
    ValidS3 --> LastKey
    
    DomainStr --> CoreSchema
    DomainStr --> JSONSchema
    S3Path --> CoreSchema
    
    CoreSchema --> "core_schema.with_info_before_validator_function"
    CoreSchema --> "core_schema.str_schema(pattern=...)"
```

Sources: [pydantic_extra_types/domain.py:14-62](), [pydantic_extra_types/s3.py:17-70]()

## DomainStr Type

The `DomainStr` type validates internet domain names according to standard domain name rules. It ensures proper format, length constraints, and supports internationalized domain names (IDN) via punycode.

### Validation Rules

```mermaid
graph TB
    Input["Input Value"]
    TypeCheck{"Is string?"}
    StripLower["Strip whitespace<br/>Convert to lowercase"]
    LengthCheck{"1 <= length <= 253?"}
    RegexCheck{"Matches<br/>_domain_re_pattern?"}
    Valid["Valid DomainStr"]
    
    Input --> TypeCheck
    TypeCheck -->|No| Error1["PydanticCustomError:<br/>'domain_type'"]
    TypeCheck -->|Yes| StripLower
    StripLower --> LengthCheck
    LengthCheck -->|No| Error2["PydanticCustomError:<br/>'domain_length'"]
    LengthCheck -->|Yes| RegexCheck
    RegexCheck -->|No| Error3["PydanticCustomError:<br/>'domain_format'"]
    RegexCheck -->|Yes| Valid
```

The domain regex pattern [pydantic_extra_types/domain.py:17-19]() enforces:
- Total length: 1-253 characters
- Label format: alphanumeric and hyphens, not starting/ending with hyphen
- Label length: 1-63 characters per label
- TLD: 2-63 characters (a-z) or punycode (xn--[alphanumeric]{2,59})

Sources: [pydantic_extra_types/domain.py:14-48](), [tests/test_domain.py:13-41]()

### Domain Validation Implementation

| Validation Stage | Implementation | Error Code |
|-----------------|----------------|------------|
| Type check | `isinstance(v, str)` | `domain_type` |
| Normalization | `v.strip().lower()` | N/A |
| Length check | `1 <= len(v) <= 253` | `domain_length` |
| Format check | `re.match(_domain_re_pattern, v)` | `domain_format` |

Sources: [pydantic_extra_types/domain.py:36-47]()

### Usage Examples

Valid domain examples:
```python
from pydantic import BaseModel
from pydantic_extra_types.domain import DomainStr

class WebsiteConfig(BaseModel):
    domain: DomainStr

# Valid domains
WebsiteConfig(domain='example.com')            # Simple domain
WebsiteConfig(domain='sub.example.com')        # Subdomain
WebsiteConfig(domain='sub-domain.example-site.co.uk')  # Multiple labels with hyphens
WebsiteConfig(domain='xn--7-7sbirhro.xn--80ahmohdapg.xn--80asehdb')  # Punycode/IDN

# The domain is normalized (lowercase, stripped)
model = WebsiteConfig(domain='  Example.COM  ')
assert model.domain == 'example.com'
```

Invalid domain examples from [tests/test_domain.py:22-32]():
- Empty string: `''`
- Missing TLD: `'example'`
- Leading/trailing dots: `'.com'`, `'example.'`, `'example.com.'`
- Spaces: `'exam ple.com'`
- Underscores: `'exa_mple.com'`
- IP addresses: `'192.168.1.23'`
- CIDR notation: `'192.168.1.0/23'`

Sources: [tests/test_domain.py:9-99](), [pydantic_extra_types/domain.py:21-47]()

### JSON Schema Generation

The `DomainStr` type generates a simple string schema without additional constraints in JSON Schema:

```python
from pydantic import BaseModel
from pydantic_extra_types.domain import DomainStr

class Model(BaseModel):
    domain: DomainStr

schema = Model.model_json_schema()
# {
#     'type': 'object',
#     'properties': {
#         'domain': {
#             'title': 'Domain',
#             'type': 'string'
#         }
#     },
#     'required': ['domain']
# }
```

The JSON schema does not include the regex pattern, as the pattern is complex and validation is primarily handled server-side.

Sources: [tests/test_json_schema.py:483-497](), [pydantic_extra_types/domain.py:56-61]()

## S3Path Type

The `S3Path` type validates and parses AWS S3 URLs in the format `s3://bucket-name/path/to/object`. It provides convenient access to the bucket name, full key, and last component of the path.

### Path Component Extraction

```mermaid
graph LR
    Input["s3://my-data-bucket/2023/08/29/sales-report.csv"]
    Regex["Pattern Match<br/>^s3://([^/]+)/(.*?([^/]+)/?)$"]
    
    subgraph "Extracted Components"
        Bucket["bucket<br/>'my-data-bucket'"]
        Key["key<br/>'2023/08/29/sales-report.csv'"]
        LastKey["last_key<br/>'sales-report.csv'"]
    end
    
    Input --> Regex
    Regex -->|groups[0]| Bucket
    Regex -->|groups[1]| Key
    Regex -->|groups[2]| LastKey
```

The regex pattern [pydantic_extra_types/s3.py:43]() captures three groups:
1. **Bucket** (`[^/]+`): Everything between `s3://` and the first `/`
2. **Key** (`.*?([^/]+)/?`): Everything after the bucket until end
3. **Last key** (`[^/]+`): The final path component (typically filename)

Sources: [pydantic_extra_types/s3.py:17-51](), [tests/test_s3.py:11-148]()

### S3Path Components

| Component | Type | Description | Example |
|-----------|------|-------------|---------|
| `value` | `str` | Full S3 URL | `s3://bucket/path/file.csv` |
| `bucket` | `str` | S3 bucket name | `bucket` |
| `key` | `str` | Full object key path | `path/file.csv` |
| `last_key` | `str` | Last path component | `file.csv` |

Sources: [pydantic_extra_types/s3.py:45-50]()

### Usage Example

```python
from pydantic import BaseModel
from pydantic_extra_types.s3 import S3Path

class DataConfig(BaseModel):
    path: S3Path

# Parse S3 path
config = DataConfig(path='s3://my-data-bucket/2023/08/29/sales-report.csv')

# Access components
assert config.path.bucket == 'my-data-bucket'
assert config.path.key == '2023/08/29/sales-report.csv'
assert config.path.last_key == 'sales-report.csv'

# String representation
assert str(config.path) == 's3://my-data-bucket/2023/08/29/sales-report.csv'
assert repr(config.path) == "S3Path('s3://my-data-bucket/2023/08/29/sales-report.csv')"
```

Valid S3 paths from [tests/test_s3.py:11-141]():
- Deep paths: `s3://logs-bucket/app-logs/production/2024/07/01/application-log.txt`
- Directories: `s3://data-warehouse/financials/quarterly/2024/Q1`
- Various extensions: `.csv`, `.pdf`, `.mp3`, `.jpg`, `.zip`, etc.

Invalid S3 paths:
- Missing scheme: `'s3/ok'` (raises `ValidationError`)
- Missing bucket or key components

Sources: [tests/test_s3.py:7-153](), [pydantic_extra_types/s3.py:22-56]()

### JSON Schema Generation

The `S3Path` type includes the validation pattern in its JSON schema:

```python
from pydantic import BaseModel
from pydantic_extra_types.s3 import S3Path

class Model(BaseModel):
    path: S3Path

schema = Model.model_json_schema()
# {
#     'type': 'object',
#     'properties': {
#         'path': {
#             'pattern': '^s3://([^/]+)/(.*?([^/]+)/?)$',
#             'title': 'Path',
#             'type': 'string'
#         }
#     },
#     'required': ['path']
# }
```

The pattern is included in the JSON schema, enabling client-side validation in API documentation and form generation tools.

Sources: [tests/test_json_schema.py:466-481](), [pydantic_extra_types/s3.py:63-69]()

## Pydantic Integration Patterns

Both types implement standard Pydantic integration hooks for custom validation and schema generation.

### Core Schema Implementation

```mermaid
graph TB
    subgraph "DomainStr Integration"
        DS_CoreSchema["__get_pydantic_core_schema__"]
        DS_BeforeValidator["core_schema.with_info_before_validator_function"]
        DS_Validate["DomainStr.validate()"]
        DS_StrSchema["core_schema.str_schema()"]
    end
    
    subgraph "S3Path Integration"
        S3_CoreSchema["__get_pydantic_core_schema__"]
        S3_AfterValidator["core_schema.with_info_after_validator_function"]
        S3_Validate["S3Path._validate()"]
        S3_PatternSchema["core_schema.str_schema(pattern=patt)"]
    end
    
    DS_CoreSchema --> DS_BeforeValidator
    DS_BeforeValidator --> DS_Validate
    DS_BeforeValidator --> DS_StrSchema
    
    S3_CoreSchema --> S3_AfterValidator
    S3_AfterValidator --> S3_Validate
    S3_AfterValidator --> S3_PatternSchema
```

**DomainStr** uses `with_info_before_validator_function` [pydantic_extra_types/domain.py:51-54]():
- Validates input before converting to string
- Performs normalization (strip, lowercase)
- Returns validated `DomainStr` instance

**S3Path** uses `with_info_after_validator_function` [pydantic_extra_types/s3.py:63-69]():
- First validates against regex pattern in `str_schema`
- Then creates `S3Path` instance with component extraction
- Pattern matching ensures valid format before object creation

Sources: [pydantic_extra_types/domain.py:49-54](), [pydantic_extra_types/s3.py:58-69]()

## Implementation Comparison

| Aspect | DomainStr | S3Path |
|--------|-----------|---------|
| **Base class** | `str` | `str` |
| **Validation hook** | `with_info_before_validator_function` | `with_info_after_validator_function` |
| **Pattern location** | Class attribute `_domain_re_pattern` | Class attribute `patt` (ClassVar) |
| **Pattern in schema** | `str_schema()` only | `str_schema(pattern=cls.patt)` |
| **Normalization** | Yes (strip, lowercase) | No |
| **Component extraction** | No | Yes (bucket, key, last_key) |
| **Custom init** | No | Yes (`__init__` with regex parsing) |
| **Error types** | `PydanticCustomError` (3 types) | Pattern validation error |
| **JSON schema pattern** | Not included | Included |

Sources: [pydantic_extra_types/domain.py:14-62](), [pydantic_extra_types/s3.py:17-70]()

## Error Handling

### DomainStr Error Cases

The `DomainStr` type raises `PydanticCustomError` with specific error codes:

| Error Code | Condition | Example Input |
|------------|-----------|---------------|
| `domain_type` | Input is not a string | `123`, `None`, `[]` |
| `domain_length` | Length < 1 or > 253 characters | `''`, `'a' * 254 + '.com'` |
| `domain_format` | Invalid format | `'example'`, `'exam ple.com'`, `'192.168.1.1'` |

Sources: [pydantic_extra_types/domain.py:36-47](), [tests/test_domain.py:75-78]()

### S3Path Error Cases

The `S3Path` type validation fails when the input doesn't match the required pattern:
- Missing `s3://` scheme
- No bucket component
- No key component (must have at least one path segment after bucket)

```python
from pydantic import BaseModel, ValidationError
from pydantic_extra_types.s3 import S3Path

class Model(BaseModel):
    path: S3Path

try:
    Model(path='s3/invalid')  # Missing ://
except ValidationError as e:
    print(e)  # String should match pattern '^s3://([^/]+)/(.*?([^/]+)/?)$'
```

Sources: [tests/test_s3.py:150-153]()

## Use Cases

### DomainStr Use Cases

- **API Configuration**: Validate allowed domains for CORS or webhooks
- **Email Validation**: Extract and validate domain from email addresses
- **DNS Configuration**: Validate domain names before DNS operations
- **Certificate Management**: Validate domains for SSL certificate generation
- **Multi-tenancy**: Validate tenant-specific domains

### S3Path Use Cases

- **Data Pipeline Configuration**: Specify input/output paths for data processing
- **Backup Management**: Track backup locations with bucket/key extraction
- **Asset Management**: Validate and parse S3 URLs for static assets
- **Log Aggregation**: Parse S3 log paths with automatic component extraction
- **File Upload Handling**: Validate destination S3 paths before upload

Sources: [pydantic_extra_types/s3.py:1-6](), [pydantic_extra_types/domain.py:1-3]()

---

# Page: Identifier Types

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

# Page: ISBN Validation

# ISBN Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/isbn.py](pydantic_extra_types/isbn.py)
- [tests/test_isbn.py](tests/test_isbn.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)

</details>



## Purpose and Scope

This document describes the ISBN (International Standard Book Number) validation type provided by pydantic-extra-types. The `ISBN` class validates both ISBN-10 and ISBN-13 formats, performs check digit validation according to the ISBN standard, and automatically converts ISBN-10 values to ISBN-13 format.

For information about other identifier types like ULID, see [ULID Type](#6.2). For semantic versioning, see [Identifier Types](#6).

## Overview

The ISBN type validates International Standard Book Numbers, which are unique numeric identifiers for commercial books. The implementation supports:

- **ISBN-10 format**: 10-digit identifiers with check digit validation
- **ISBN-13 format**: 13-digit identifiers starting with 978 or 979
- **Automatic conversion**: ISBN-10 values are automatically converted to ISBN-13
- **Check digit validation**: Both formats validate the final check digit according to the ISBN algorithm

Sources: [pydantic_extra_types/isbn.py:1-147]()

## ISBN Class Structure

### Class Definition

The `ISBN` class is implemented as a string subclass that integrates with Pydantic's validation system:

```mermaid
classDiagram
    class ISBN {
        +__get_pydantic_core_schema__()
        +_validate()
        +validate_isbn_format()
        +convert_isbn10_to_isbn13()
    }
    
    class str {
        <<Python Built-in>>
    }
    
    class Helper_Functions {
        +isbn10_digit_calc()
        +isbn13_digit_calc()
    }
    
    str <|-- ISBN
    ISBN ..> Helper_Functions : uses
```

**Key Methods**

| Method | Purpose | Location |
|--------|---------|----------|
| `__get_pydantic_core_schema__` | Integrates with Pydantic validation system | [pydantic_extra_types/isbn.py:66-80]() |
| `_validate` | Main validation entry point | [pydantic_extra_types/isbn.py:83-98]() |
| `validate_isbn_format` | Validates ISBN format and check digit | [pydantic_extra_types/isbn.py:101-129]() |
| `convert_isbn10_to_isbn13` | Converts ISBN-10 to ISBN-13 | [pydantic_extra_types/isbn.py:132-146]() |
| `isbn10_digit_calc` | Calculates ISBN-10 check digit | [pydantic_extra_types/isbn.py:15-27]() |
| `isbn13_digit_calc` | Calculates ISBN-13 check digit | [pydantic_extra_types/isbn.py:30-43]() |

Sources: [pydantic_extra_types/isbn.py:46-147]()

## Validation Flow

The validation process follows a structured pipeline:

```mermaid
flowchart TD
    Input["Input Value (str)"]
    Validate["validate_isbn_format()"]
    LengthCheck{"Length == 10 or 13?"}
    ISBN10Path["ISBN-10 Validation Path"]
    ISBN13Path["ISBN-13 Validation Path"]
    
    ISBN10CharCheck["Check: First 9 digits<br/>Last char: digit or 'X'"]
    ISBN10CheckDigit["Verify: isbn10_digit_calc()"]
    
    ISBN13CharCheck["Check: All 13 digits"]
    ISBN13PrefixCheck["Check: Prefix 978 or 979"]
    ISBN13CheckDigit["Verify: isbn13_digit_calc()"]
    
    Convert["convert_isbn10_to_isbn13()"]
    ConversionPath{"Length == 10?"}
    CalculateISBN13["Calculate new check digit<br/>for 978 + first 9 digits"]
    
    Output["Return ISBN-13 string"]
    Error["Raise PydanticCustomError"]
    
    Input --> Validate
    Validate --> LengthCheck
    
    LengthCheck -->|"10"| ISBN10Path
    LengthCheck -->|"13"| ISBN13Path
    LengthCheck -->|"other"| Error
    
    ISBN10Path --> ISBN10CharCheck
    ISBN10CharCheck -->|"invalid"| Error
    ISBN10CharCheck -->|"valid"| ISBN10CheckDigit
    ISBN10CheckDigit -->|"invalid"| Error
    ISBN10CheckDigit -->|"valid"| Convert
    
    ISBN13Path --> ISBN13CharCheck
    ISBN13CharCheck -->|"invalid"| Error
    ISBN13CharCheck -->|"valid"| ISBN13PrefixCheck
    ISBN13PrefixCheck -->|"invalid"| Error
    ISBN13PrefixCheck -->|"valid"| ISBN13CheckDigit
    ISBN13CheckDigit -->|"invalid"| Error
    ISBN13CheckDigit -->|"valid"| Convert
    
    Convert --> ConversionPath
    ConversionPath -->|"Yes"| CalculateISBN13
    ConversionPath -->|"No"| Output
    CalculateISBN13 --> Output
```

**Validation Steps:**

1. **Length Check**: Validates input is exactly 10 or 13 characters
2. **Character Validation**: Ensures proper digit composition for each format
3. **Check Digit Validation**: Verifies the check digit using format-specific algorithms
4. **Conversion**: Automatically converts ISBN-10 to ISBN-13 format

Sources: [pydantic_extra_types/isbn.py:83-146]()

## Check Digit Algorithms

### ISBN-10 Check Digit Calculation

The ISBN-10 check digit is calculated using a weighted sum modulo 11:

```mermaid
flowchart LR
    subgraph Input["ISBN-10: d₁d₂d₃d₄d₅d₆d₇d₈d₉ ?"]
    end
    
    subgraph Calculation["Calculation"]
        Sum["Sum = 10×d₁ + 9×d₂ + 8×d₃ + ... + 2×d₉"]
        Mod["Remainder = (11 - Sum) mod 11"]
        Check{"Remainder == 10?"}
        ResultX["Check Digit = 'X'"]
        ResultDigit["Check Digit = Remainder"]
    end
    
    Input --> Sum
    Sum --> Mod
    Mod --> Check
    Check -->|"Yes"| ResultX
    Check -->|"No"| ResultDigit
```

**Implementation**: The `isbn10_digit_calc()` function at [pydantic_extra_types/isbn.py:15-27]() implements this algorithm by:
- Multiplying each of the first 9 digits by its position weight (10, 9, 8, ..., 2)
- Computing `(11 - total) % 11`
- Returning 'X' for a result of 10, otherwise returning the digit as a string

Sources: [pydantic_extra_types/isbn.py:15-27](), [tests/test_isbn.py:118-141]()

### ISBN-13 Check Digit Calculation

The ISBN-13 check digit uses an alternating weight pattern:

```mermaid
flowchart LR
    subgraph Input["ISBN-13: d₁d₂d₃d₄d₅d₆d₇d₈d₉d₁₀d₁₁d₁₂ ?"]
    end
    
    subgraph Calculation["Calculation"]
        Sum["Sum = 1×d₁ + 3×d₂ + 1×d₃ + 3×d₄ + ... + 3×d₁₂"]
        Mod["Check Digit = (10 - Sum) mod 10"]
    end
    
    subgraph Weights["Weight Pattern: 1, 3, 1, 3, 1, 3, ..."]
    end
    
    Input --> Sum
    Weights -.-> Sum
    Sum --> Mod
```

**Implementation**: The `isbn13_digit_calc()` function at [pydantic_extra_types/isbn.py:30-43]() uses `itertools.cycle((1, 3))` to alternate weights and computes `(10 - total) % 10`.

Sources: [pydantic_extra_types/isbn.py:30-43](), [tests/test_isbn.py:118-141]()

## ISBN-10 to ISBN-13 Conversion

The conversion process transforms a valid ISBN-10 into ISBN-13 format:

```mermaid
flowchart TD
    Input10["ISBN-10: 8537809667"]
    Extract["Extract first 9 digits: 853780966"]
    Prepend["Prepend '978': 978853780966"]
    Calculate["Calculate new check digit<br/>using isbn13_digit_calc()"]
    Result["Result: 9788537809662"]
    
    Input10 --> Extract
    Extract --> Prepend
    Prepend --> Calculate
    Calculate --> Result
    
    style Input10 fill:#f9f9f9
    style Result fill:#f9f9f9
```

**Conversion Rules:**

| Step | Action | Code Reference |
|------|--------|----------------|
| 1. Detect Format | Check if length is 10 | [pydantic_extra_types/isbn.py:141]() |
| 2. Build Base | Prepend "978" to first 9 digits | [pydantic_extra_types/isbn.py:142]() |
| 3. Calculate Check Digit | Use `isbn13_digit_calc()` | [pydantic_extra_types/isbn.py:143]() |
| 4. Return ISBN-13 | Combine base + check digit | [pydantic_extra_types/isbn.py:144]() |

**Note**: If the input is already ISBN-13, the value is returned unchanged at [pydantic_extra_types/isbn.py:146]().

Sources: [pydantic_extra_types/isbn.py:132-146](), [tests/test_isbn.py:144-155]()

## Validation Rules and Error Types

The `validate_isbn_format()` method enforces multiple validation rules:

### Validation Rule Table

| Rule Category | ISBN-10 | ISBN-13 | Error Type |
|---------------|---------|---------|------------|
| **Length** | Must be exactly 10 characters | Must be exactly 13 characters | `isbn_length` |
| **Character Composition** | First 9 must be digits, last can be digit or 'X' | All 13 must be digits | `isbn10_invalid_characters` or `isbn13_invalid_characters` |
| **Prefix** | N/A | Must start with "978" or "979" | `isbn_invalid_early_characters` |
| **Check Digit** | Must match calculated value | Must match calculated value | `isbn_invalid_digit_check_isbn10` or `isbn_invalid_digit_check_isbn13` |

### Error Handling Flow

```mermaid
flowchart TD
    Start["validate_isbn_format(value)"]
    LenCheck{"len(value) in (10, 13)?"}
    ISBN10{"len == 10?"}
    ISBN13{"len == 13?"}
    
    Char10Check["First 9 digits?<br/>Last: digit or 'X'?"]
    Char13Check["All digits?"]
    PrefixCheck["Starts with<br/>978 or 979?"]
    
    Check10["isbn10_digit_calc(value)<br/>== value[-1]?"]
    Check13["isbn13_digit_calc(value)<br/>== value[-1]?"]
    
    Success["Validation Passed"]
    
    ErrLen["PydanticCustomError<br/>'isbn_length'"]
    ErrChar10["PydanticCustomError<br/>'isbn10_invalid_characters'"]
    ErrChar13["PydanticCustomError<br/>'isbn13_invalid_characters'"]
    ErrPrefix["PydanticCustomError<br/>'isbn_invalid_early_characters'"]
    ErrCheck10["PydanticCustomError<br/>'isbn_invalid_digit_check_isbn10'"]
    ErrCheck13["PydanticCustomError<br/>'isbn_invalid_digit_check_isbn13'"]
    
    Start --> LenCheck
    LenCheck -->|"No"| ErrLen
    LenCheck -->|"Yes"| ISBN10
    
    ISBN10 -->|"Yes"| Char10Check
    ISBN10 -->|"No"| ISBN13
    
    Char10Check -->|"Invalid"| ErrChar10
    Char10Check -->|"Valid"| Check10
    Check10 -->|"Invalid"| ErrCheck10
    Check10 -->|"Valid"| Success
    
    ISBN13 -->|"Yes"| Char13Check
    Char13Check -->|"Invalid"| ErrChar13
    Char13Check -->|"Valid"| PrefixCheck
    PrefixCheck -->|"Invalid"| ErrPrefix
    PrefixCheck -->|"Valid"| Check13
    Check13 -->|"Invalid"| ErrCheck13
    Check13 -->|"Valid"| Success
```

Sources: [pydantic_extra_types/isbn.py:101-129](), [tests/test_isbn.py:13-141]()

## Pydantic Integration

The ISBN type integrates with Pydantic through the core schema system:

```mermaid
flowchart TB
    subgraph UserCode["User Code"]
        Model["class Book(BaseModel):<br/>    isbn: ISBN"]
        Instantiate["book = Book(isbn='8537809667')"]
    end
    
    subgraph PydanticCore["Pydantic Core System"]
        GetSchema["ISBN.__get_pydantic_core_schema__()"]
        CoreSchema["core_schema.with_info_before_validator_function()"]
        ValidationEngine["Pydantic Validation Engine"]
    end
    
    subgraph ISBNValidation["ISBN Validation Logic"]
        ValidateMethod["ISBN._validate()"]
        FormatValidation["ISBN.validate_isbn_format()"]
        Conversion["ISBN.convert_isbn10_to_isbn13()"]
    end
    
    Model --> GetSchema
    GetSchema --> CoreSchema
    CoreSchema --> ValidationEngine
    
    Instantiate --> ValidationEngine
    ValidationEngine --> ValidateMethod
    ValidateMethod --> FormatValidation
    ValidateMethod --> Conversion
    
    Conversion --> Result["ISBN-13 String Result:<br/>'9788537809662'"]
```

**Integration Components:**

1. **Schema Registration**: `__get_pydantic_core_schema__()` at [pydantic_extra_types/isbn.py:66-80]() registers the validation function with Pydantic
2. **Validator Function**: `_validate()` at [pydantic_extra_types/isbn.py:83-98]() is called during model instantiation
3. **Core Schema**: Uses `core_schema.with_info_before_validator_function()` with `core_schema.str_schema()` as the base type

Sources: [pydantic_extra_types/isbn.py:66-98]()

## Usage Examples

### Basic Model Usage

```python
from pydantic import BaseModel
from pydantic_extra_types.isbn import ISBN

class Book(BaseModel):
    isbn: ISBN

# ISBN-10 input is automatically converted to ISBN-13
book = Book(isbn='8537809667')
print(book.isbn)  # Output: '9788537809662'

# ISBN-13 input is validated and returned as-is
book = Book(isbn='9788537809662')
print(book.isbn)  # Output: '9788537809662'

# ISBN-10 with 'X' check digit
book = Book(isbn='080442957X')
print(book.isbn)  # Output: '9780804429573'
```

**Test Coverage**: The test file [tests/test_isbn.py:9-10]() defines a `Book` model that is used throughout the test suite to validate behavior.

Sources: [pydantic_extra_types/isbn.py:49-62](), [tests/test_isbn.py:9-10]()

### Validation Error Examples

```python
# Length validation error
try:
    Book(isbn='123')  # Too short
except ValidationError as e:
    # Error type: 'isbn_length'
    pass

# Character validation error
try:
    Book(isbn='85378@9667')  # Invalid character
except ValidationError as e:
    # Error type: 'isbn10_invalid_characters'
    pass

# Check digit error
try:
    Book(isbn='8537809663')  # Wrong check digit
except ValidationError as e:
    # Error type: 'isbn_invalid_digit_check_isbn10'
    pass

# Prefix error
try:
    Book(isbn='9738584390670')  # Invalid prefix
except ValidationError as e:
    # Error type: 'isbn_invalid_early_characters'
    pass
```

Sources: [tests/test_isbn.py:13-141]()

## JSON Schema Generation

The ISBN type generates a simple string schema without format annotations:

```mermaid
flowchart LR
    subgraph ISBNType["ISBN Type"]
        Class["ISBN Class"]
    end
    
    subgraph JSONSchema["Generated JSON Schema"]
        Schema["type: 'string'<br/>No format annotation<br/>No pattern constraint"]
    end
    
    subgraph Reason["Design Rationale"]
        Note["Validation happens<br/>at runtime via Pydantic,<br/>not via JSON schema"]
    end
    
    Class --> Schema
    Schema -.-> Note
```

**Schema Output:**

```json
{
    "properties": {
        "x": {
            "title": "X",
            "type": "string"
        }
    },
    "required": ["x"],
    "title": "Model",
    "type": "object"
}
```

The schema does not include pattern constraints or format annotations because:
- ISBN validation logic is complex (check digit algorithms)
- Automatic conversion behavior cannot be expressed in JSON Schema
- Runtime validation via Pydantic provides more accurate validation

Sources: [tests/test_json_schema.py:254-267]()

## Test Coverage

The ISBN validation has comprehensive test coverage across multiple dimensions:

### Test Suite Structure

| Test Category | Test Function | Coverage | File Reference |
|---------------|--------------|----------|----------------|
| Length Validation | `test_isbn_length` | 10, 13, and invalid lengths | [tests/test_isbn.py:29-35]() |
| ISBN-10 Character Validation | `test_isbn10_digits` | Valid digits and 'X', invalid characters | [tests/test_isbn.py:56-62]() |
| ISBN-13 Character Validation | `test_isbn13_digits` | All digit positions, non-digit characters | [tests/test_isbn.py:88-94]() |
| ISBN-13 Prefix Validation | `test_isbn13_early_digits` | Valid prefixes (978, 979), invalid prefixes | [tests/test_isbn.py:109-115]() |
| Check Digit Validation | `test_isbn_last_digit` | Valid and invalid check digits for both formats | [tests/test_isbn.py:135-141]() |
| Conversion Behavior | `test_isbn_conversion` | ISBN-10 to ISBN-13 conversion, ISBN-13 passthrough | [tests/test_isbn.py:153-155]() |

### Test Data Examples

The test suite includes parametrized test cases covering:

- **Valid ISBN-10**: `'8537809667'`, `'080442957X'` (with 'X' check digit)
- **Valid ISBN-13**: `'9788537809662'`, `'9790306406156'` (979 prefix)
- **Length errors**: Empty strings, 9 digits, 11 digits, 12 digits, 14 digits
- **Character errors**: Non-digit characters in each position
- **Check digit errors**: Valid format but incorrect check digit
- **Prefix errors**: ISBN-13 not starting with 978 or 979

Sources: [tests/test_isbn.py:13-155]()

## Implementation Notes

### Design Decisions

1. **Automatic Conversion**: ISBN-10 inputs are always converted to ISBN-13 to standardize the output format. The conversion happens at [pydantic_extra_types/isbn.py:98]() after validation.

2. **String Subclass**: The `ISBN` class extends `str` rather than being a separate type, allowing it to be used directly as a string value.

3. **Validation Before Conversion**: The `_validate()` method calls `validate_isbn_format()` first at [pydantic_extra_types/isbn.py:96](), ensuring the input is a valid ISBN before attempting conversion.

4. **Check Digit Algorithms**: Both algorithms are implemented as standalone functions (`isbn10_digit_calc()` and `isbn13_digit_calc()`) to allow testing and reuse.

### Performance Considerations

- The validation is performed once during model instantiation
- Check digit calculations use simple arithmetic operations
- No external dependencies are required
- String operations are minimal (slicing, concatenation)

Sources: [pydantic_extra_types/isbn.py:1-147]()

---

# Page: ULID Type

# ULID Type

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/ulid.py](pydantic_extra_types/ulid.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_ulid.py](tests/test_ulid.py)

</details>



## Purpose and Scope

The `ULID` type provides Pydantic validation for Universally Unique Lexicographically Sortable Identifiers (ULIDs). This type wraps the `python-ulid` library to integrate ULID validation into Pydantic models, supporting multiple input formats (string, integer, bytes, UUID) with automatic conversion to the canonical ULID representation.

For other identifier types, see [ISBN Validation](#6.1). For general information about identifier types, see [Identifier Types](#6).

**Sources:** [pydantic_extra_types/ulid.py:1-4]()

## ULID Format Overview

ULIDs are 128-bit identifiers that combine a timestamp and random component, making them both unique and sortable by creation time. The canonical string representation is 26 characters using Crockford's Base32 encoding (e.g., `01BTGNYV6HRNK8K8VKZASZCFPE`).

### ULID Structure

```mermaid
graph LR
    subgraph "ULID Components (128 bits)"
        Timestamp["Timestamp<br/>48 bits<br/>(millisecond precision)"]
        Random["Randomness<br/>80 bits<br/>(cryptographically random)"]
    end
    
    subgraph "String Representation"
        TimestampStr["10 characters<br/>Base32 encoded timestamp"]
        RandomStr["16 characters<br/>Base32 encoded random"]
    end
    
    Timestamp --> TimestampStr
    Random --> RandomStr
    TimestampStr --> CanonicalULID["Canonical ULID String<br/>26 characters total<br/>Example: 01BTGNYV6HRNK8K8VKZASZCFPE"]
    RandomStr --> CanonicalULID
```

**Sources:** [pydantic_extra_types/ulid.py:1-4](), [tests/test_ulid.py:22-54]()

## Implementation Architecture

The `ULID` class in [pydantic_extra_types/ulid.py]() implements a dataclass wrapper around the `python-ulid` library's `_ULID` class. It integrates with Pydantic's validation system through the core schema hooks.

### Class Structure and Validation Flow

```mermaid
graph TB
    subgraph "User Model"
        UserModel["BaseModel<br/>with ulid: ULID field"]
    end
    
    subgraph "ULID Class (ulid.py:26-68)"
        ULIDWrapper["ULID dataclass<br/>@dataclass<br/>ulid: _ULID"]
        GetSchema["__get_pydantic_core_schema__<br/>(lines 35-47)"]
        ValidateMethod["_validate_ulid<br/>(lines 50-67)"]
    end
    
    subgraph "Conversion Methods (_ULID)"
        FromInt["_ULID.from_int()<br/>Convert integer to ULID"]
        FromStr["_ULID.from_str()<br/>Convert string to ULID"]
        FromUUID["_ULID.from_uuid()<br/>Convert UUID to ULID"]
        FromBytes["_ULID.from_bytes()<br/>Convert bytes to ULID"]
    end
    
    subgraph "Pydantic Core"
        CoreSchema["core_schema.union_schema<br/>int | bytes | str | uuid"]
        Validator["no_info_wrap_validator_function"]
    end
    
    UserModel -->|"Field annotation"| ULIDWrapper
    ULIDWrapper --> GetSchema
    GetSchema --> CoreSchema
    GetSchema --> Validator
    Validator -->|"Calls"| ValidateMethod
    
    ValidateMethod -->|"isinstance(value, int)"| FromInt
    ValidateMethod -->|"isinstance(value, str)"| FromStr
    ValidateMethod -->|"isinstance(value, uuid.UUID)"| FromUUID
    ValidateMethod -->|"else (bytes)"| FromBytes
    
    FromInt --> ULIDResult["_ULID instance"]
    FromStr --> ULIDResult
    FromUUID --> ULIDResult
    FromBytes --> ULIDResult
    
    ULIDResult -->|"Wrapped in"| ULIDWrapper
```

**Sources:** [pydantic_extra_types/ulid.py:26-67]()

## Input Format Support

The `ULID` type accepts four distinct input formats, each handled by specific conversion methods in the `_validate_ulid` function [pydantic_extra_types/ulid.py:50-67]().

| Input Type | Example | Conversion Method | Valid |
|------------|---------|-------------------|-------|
| String | `'01BTGNYV6HRNK8K8VKZASZCFPE'` | `_ULID.from_str()` | ✓ |
| Integer | `109667145845879622871206540411193812282` | `_ULID.from_int()` | ✓ |
| UUID | `uuid.UUID('0196FEB3-9C99-8D8C-B3F3-4301C5E9DCE1')` | `_ULID.from_uuid()` | ✓ |
| Bytes | `b'\x01\xba\x1e\xb2\x8a\x9f\xfay\x10\xd5\xa5k\xc8\xb6\x00'` (16 bytes) | `_ULID.from_bytes()` | ✓ |
| `_ULID` instance | `_ULID.from_str('01BTGNYV6HRNK8K8VKZASZCFPE')` | Direct pass-through | ✓ |
| Boolean | `True` or `False` | N/A | ✗ |

### Format Validation Rules

```mermaid
graph TB
    Input["Input Value"]
    
    BoolCheck{"isinstance(value, bool)"}
    TypeCheck{"Determine Type"}
    
    IntConvert["int:<br/>_ULID.from_int(value)"]
    StrConvert["str:<br/>_ULID.from_str(value)"]
    UUIDConvert["uuid.UUID:<br/>_ULID.from_uuid(value)"]
    ULIDPass["_ULID:<br/>Pass through"]
    BytesConvert["bytes:<br/>_ULID.from_bytes(value)"]
    
    Success["Return _ULID instance"]
    ErrorBool["PydanticCustomError<br/>'ulid_format'<br/>'Unrecognized format'"]
    ErrorValue["ValueError caught<br/>→ PydanticCustomError"]
    
    Input --> BoolCheck
    BoolCheck -->|"True"| ErrorBool
    BoolCheck -->|"False"| TypeCheck
    
    TypeCheck -->|"int"| IntConvert
    TypeCheck -->|"str"| StrConvert
    TypeCheck -->|"uuid.UUID"| UUIDConvert
    TypeCheck -->|"_ULID"| ULIDPass
    TypeCheck -->|"else"| BytesConvert
    
    IntConvert -->|"Valid"| Success
    StrConvert -->|"Valid"| Success
    UUIDConvert -->|"Valid"| Success
    ULIDPass --> Success
    BytesConvert -->|"Valid"| Success
    
    IntConvert -.->|"Invalid"| ErrorValue
    StrConvert -.->|"Invalid"| ErrorValue
    UUIDConvert -.->|"Invalid"| ErrorValue
    BytesConvert -.->|"Invalid"| ErrorValue
```

**Sources:** [pydantic_extra_types/ulid.py:50-67](), [tests/test_ulid.py:22-54]()

## Core Schema Definition

The `__get_pydantic_core_schema__` method [pydantic_extra_types/ulid.py:35-47]() defines a union schema that accepts multiple input types:

```mermaid
graph LR
    subgraph "Union Schema Components"
        Instance["is_instance_schema(_ULID)<br/>Already a _ULID object"]
        Int["int_schema()<br/>128-bit integer"]
        Bytes["bytes_schema()<br/>16-byte sequence"]
        Str["str_schema()<br/>26-character string"]
        UUID["uuid_schema()<br/>Standard UUID format"]
    end
    
    subgraph "Validation Wrapper"
        Wrapper["no_info_wrap_validator_function<br/>Wraps union with _validate_ulid"]
    end
    
    Instance --> Wrapper
    Int --> Wrapper
    Bytes --> Wrapper
    Str --> Wrapper
    UUID --> Wrapper
    
    Wrapper --> Output["CoreSchema<br/>Passed to Pydantic"]
```

**Sources:** [pydantic_extra_types/ulid.py:35-47]()

## ULID Properties and Methods

The validated `ULID` wrapper exposes properties from the underlying `_ULID` instance through the `ulid` attribute [pydantic_extra_types/ulid.py:32]().

### Available Properties

```mermaid
graph TB
    subgraph "ULID Wrapper"
        Wrapper["ULID(ulid=_ULID_instance)"]
    end
    
    subgraph "Exposed Properties (from _ULID)"
        Hex["hex property<br/>Returns: str<br/>Example: '015ea15f6cd1c56689a373fab3f63ece'"]
        DateTime["datetime property<br/>Returns: datetime<br/>With timezone info<br/>Example: 2017-09-20 22:18:59.153000+00:00"]
        Timestamp["timestamp property<br/>Returns: float<br/>Unix timestamp with ms<br/>Example: 1505945939.153"]
        StrRep["__str__() method<br/>Returns: str<br/>Canonical 26-char format<br/>Example: '01BTGNYV6HRNK8K8VKZASZCFPE'"]
    end
    
    Wrapper -->|"Access via .ulid.hex"| Hex
    Wrapper -->|"Access via .ulid.datetime"| DateTime
    Wrapper -->|"Access via .ulid.timestamp"| Timestamp
    Wrapper -->|"Access via str(instance.ulid)"| StrRep
```

**Sources:** [tests/test_ulid.py:57-63]()

### Example Property Access

```python
# From tests/test_ulid.py:57-63
ulid = Something(ulid='01BTGNYV6HRNK8K8VKZASZCFPE').ulid

# Hexadecimal representation
ulid.hex  # '015ea15f6cd1c56689a373fab3f63ece'

# Datetime extraction (with timezone)
ulid.datetime  # datetime(2017, 9, 20, 22, 18, 59, 153000, tzinfo=timezone.utc)

# Unix timestamp with millisecond precision
ulid.timestamp  # 1505945939.153

# String comparison
ulid == '01BTGNYV6HRNK8K8VKZASZCFPE'  # True
```

**Sources:** [tests/test_ulid.py:57-63]()

## JSON Schema Generation

The `ULID` type generates a JSON schema that reflects all supported input formats using an `anyOf` construct.

### Generated Schema Structure

```mermaid
graph TB
    subgraph "JSON Schema (test_json_schema.py:236-253)"
        Schema["ULID Field Schema"]
        
        AnyOf["anyOf: Array of 4 schemas"]
        
        IntSchema["{'type': 'integer'}<br/>For integer inputs"]
        BinarySchema["{'type': 'string',<br/>'format': 'binary'}<br/>For bytes inputs"]
        StrSchema["{'type': 'string'}<br/>For ULID string inputs"]
        UUIDSchema["{'type': 'string',<br/>'format': 'uuid'}<br/>For UUID inputs"]
    end
    
    Schema --> AnyOf
    AnyOf --> IntSchema
    AnyOf --> BinarySchema
    AnyOf --> StrSchema
    AnyOf --> UUIDSchema
```

Example schema output from [tests/test_json_schema.py:236-253]():

```json
{
  "properties": {
    "x": {
      "anyOf": [
        {"type": "integer"},
        {"format": "binary", "type": "string"},
        {"type": "string"},
        {"format": "uuid", "type": "string"}
      ],
      "title": "X"
    }
  },
  "required": ["x"],
  "title": "Model",
  "type": "object"
}
```

**Sources:** [tests/test_json_schema.py:236-253](), [tests/test_ulid.py:65-97]()

## Validation and Error Handling

The validation logic [pydantic_extra_types/ulid.py:50-67]() implements strict type checking and error reporting.

### Error Conditions

| Condition | Error Type | Error Message | Line Reference |
|-----------|------------|---------------|----------------|
| Boolean input | `PydanticCustomError` | `'ulid_format', 'Unrecognized format'` | Line 53 |
| Invalid string length | `PydanticCustomError` | `'ulid_format', 'Unrecognized format'` | Line 66 |
| Invalid bytes length | `PydanticCustomError` | `'ulid_format', 'Unrecognized format'` | Line 66 |
| Invalid integer value | `PydanticCustomError` | `'ulid_format', 'Unrecognized format'` | Line 66 |

### Error Handling Flow

```mermaid
graph TB
    Validate["_validate_ulid<br/>(lines 50-67)"]
    
    BoolCheck{"value is bool?"}
    
    TryBlock["try:<br/>Convert using appropriate<br/>_ULID.from_* method"]
    
    ExceptBlock["except ValueError:<br/>Catch conversion errors"]
    
    BoolError["raise PydanticCustomError(<br/>'ulid_format',<br/>'Unrecognized format'<br/>)"]
    
    ConversionError["raise PydanticCustomError(<br/>'ulid_format',<br/>'Unrecognized format'<br/>) from e"]
    
    Success["Return handler(ulid)"]
    
    Validate --> BoolCheck
    BoolCheck -->|"Yes"| BoolError
    BoolCheck -->|"No"| TryBlock
    TryBlock -->|"Conversion fails"| ExceptBlock
    TryBlock -->|"Conversion succeeds"| Success
    ExceptBlock --> ConversionError
```

**Sources:** [pydantic_extra_types/ulid.py:50-67]()

## Usage Examples

### Basic Model Integration

```python
# From tests/test_ulid.py:18-20
from pydantic import BaseModel
from pydantic_extra_types.ulid import ULID

class Something(BaseModel):
    ulid: ULID

# Valid inputs (tests/test_ulid.py:22-54)
model1 = Something(ulid='01BTGNYV6HRNK8K8VKZASZCFPE')
model2 = Something(ulid=109667145845879622871206540411193812282)
model3 = Something(ulid=uuid.UUID('0196FEB3-9C99-8D8C-B3F3-4301C5E9DCE1'))
```

### Testing Valid Formats

From [tests/test_ulid.py:22-54](), the following formats are validated:

| Input Format | Test Case | Expected Output |
|--------------|-----------|-----------------|
| String ULID | `'01BTGNYV6HRNK8K8VKZASZCFPE'` | `'01BTGNYV6HRNK8K8VKZASZCFPE'` |
| Integer | `109667145845879622871206540411193812282` | `'2JG4FVY7N8XS4GFVHPXGJZ8S9T'` |
| UUID | `uuid.UUID('0196FEB3-9C99-8D8C-B3F3-4301C5E9DCE1')` | `'01JVZB774SHP6B7WT3072YKQ71'` |

### Invalid Input Handling

From [tests/test_ulid.py:22-54]():

```python
# Invalid: Too short
Something(ulid='01BTGNYV6HRNK8K8VKZASZCFP')  # ValidationError: format

# Invalid: Too long
Something(ulid='01BTGNYV6HRNK8K8VKZASZCFPEA')  # ValidationError: format

# Invalid: Boolean values
Something(ulid=True)  # ValidationError: format
Something(ulid=False)  # ValidationError: format
```

**Sources:** [tests/test_ulid.py:18-54]()

## Dependencies

The `ULID` type requires the `python-ulid` package as a runtime dependency. The module imports are protected with error handling [pydantic_extra_types/ulid.py:16-21]():

```python
try:
    from ulid import ULID as _ULID
except ModuleNotFoundError as e:
    raise RuntimeError(
        'The `ulid` module requires "python-ulid" to be installed. '
        'You can install it with "pip install python-ulid".'
    ) from e
```

Install with:
```bash
pip install pydantic-extra-types[python_ulid]
# or
pip install python-ulid
```

**Sources:** [pydantic_extra_types/ulid.py:16-21]()

## Comparison with UUID

ULIDs offer several advantages over standard UUIDs:

| Feature | ULID | UUID (v4) |
|---------|------|-----------|
| Lexicographic sorting | ✓ Sortable by timestamp | ✗ Random |
| String length | 26 characters (Base32) | 36 characters (hex with dashes) |
| Timestamp extraction | ✓ Built-in | ✗ Not available |
| Canonicalization | Single format | Multiple variants |
| Compatibility | Can convert from UUID | Cannot convert to ULID |

The `ULID` type supports UUID input [pydantic_extra_types/ulid.py:44]() through `_ULID.from_uuid()`, allowing migration from UUID-based systems.

**Sources:** [pydantic_extra_types/ulid.py:35-67](), [tests/test_ulid.py:32-33]()

---

# Page: Internationalization Types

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

# Page: Format Validators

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

# Page: Color Type

# Color Type

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/color.py](pydantic_extra_types/color.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_types_color.py](tests/test_types_color.py)

</details>



The `Color` type provides comprehensive validation and conversion for color values in multiple formats. It supports CSS3-compliant named colors, hexadecimal notation, RGB/RGBA, and HSL/HSLA color spaces with optional alpha channel handling.

This page documents the color validation and conversion functionality. For other format validators, see [Format Validators](#8). For JSON schema integration patterns, see [JSON Schema and API Integration](#9).

## Overview

The `Color` class is implemented in [pydantic_extra_types/color.py](). It accepts color values in multiple string and tuple formats, validates them, stores an internal RGBA representation, and provides methods to convert to various output formats. The implementation follows the [CSS Color Module Level 3](http://www.w3.org/TR/css3-color/#svg-color) specification.

**Key Features:**
- Named color support (140+ CSS3 color names)
- Multiple hex formats (3, 4, 6, or 8 character)
- RGB/RGBA parsing (CSS3 and CSS4 syntax)
- HSL/HSLA parsing (CSS3 and CSS4 syntax)
- Tuple input (RGB and RGBA)
- Color space conversions (RGB ↔ HSL)
- Alpha channel handling

Sources: [pydantic_extra_types/color.py:1-599]()

## Core Classes and Data Structures

```mermaid
graph TB
    subgraph "Color Type Implementation"
        Color["Color<br/>(Main Class)<br/>pydantic_extra_types/color.py:66"]
        RGBA["RGBA<br/>(Internal Representation)<br/>color.py:27"]
        COLORS_BY_NAME["COLORS_BY_NAME<br/>(Named Color Dict)<br/>color.py:448"]
        COLORS_BY_VALUE["COLORS_BY_VALUE<br/>(RGB to Name Dict)<br/>color.py:598"]
    end
    
    subgraph "Type Definitions"
        ColorType["ColorType = Union[ColorTuple, str, Color]<br/>color.py:23"]
        ColorTuple["ColorTuple = Union[Tuple[int,int,int], Tuple[int,int,int,float]]<br/>color.py:22"]
        HslColorTuple["HslColorTuple<br/>color.py:24"]
    end
    
    Color --> RGBA
    Color --> ColorType
    ColorType --> ColorTuple
    ColorType --> Color
    COLORS_BY_NAME -.->|"lookup"| Color
    COLORS_BY_VALUE -.->|"reverse lookup"| Color
```

Sources: [pydantic_extra_types/color.py:22-24](), [pydantic_extra_types/color.py:27-42](), [pydantic_extra_types/color.py:66-236](), [pydantic_extra_types/color.py:448-599]()

## Supported Input Formats

The `Color` type accepts input in the following formats:

### Named Colors

140+ CSS3 named colors are supported via the `COLORS_BY_NAME` dictionary. When multiple names refer to the same color (e.g., `grey`/`gray`, `aqua`/`cyan`), the alphabetically last name takes precedence.

| Input Format | Example | Result |
|--------------|---------|--------|
| Named color | `"aliceblue"` | RGB(240, 248, 255) |
| Case-insensitive | `"Antiquewhite"` | RGB(250, 235, 215) |
| Special keyword | `"transparent"` | RGBA(0, 0, 0, 0) |

Sources: [pydantic_extra_types/color.py:448-599](), [tests/test_types_color.py:13-16]()

### Hexadecimal Formats

```mermaid
graph LR
    subgraph "Hex Format Parsing"
        Input["Input String"]
        ShortHex["r_hex_short<br/>(3-4 chars)<br/>color.py:50"]
        LongHex["r_hex_long<br/>(6-8 chars)<br/>color.py:51"]
        ParseShort["parse short hex<br/>color.py:286-291"]
        ParseLong["parse long hex<br/>color.py:293-298"]
        RGBA_Output["RGBA Result"]
    end
    
    Input -->|"matches"| ShortHex
    Input -->|"matches"| LongHex
    ShortHex --> ParseShort
    LongHex --> ParseLong
    ParseShort --> RGBA_Output
    ParseLong --> RGBA_Output
```

| Format | Prefix Options | Example | Alpha Support |
|--------|---------------|---------|---------------|
| Short (3 chars) | `#`, `0x`, or none | `#DAB`, `0x777`, `777` | Yes (4th char) |
| Long (6 chars) | `#`, `0x`, or none | `#000000`, `0x797979` | Yes (7th-8th chars) |

Sources: [pydantic_extra_types/color.py:50-51](), [pydantic_extra_types/color.py:286-298](), [tests/test_types_color.py:17-29]()

### RGB/RGBA Formats

The `Color` type supports both CSS3 comma-separated and CSS4 space-separated syntax:

**CSS3 Syntax (Comma-Separated):**
```python
"rgb(0, 0, 205)"
"rgba(0, 0, 128, 0.6)"
"rgba(0, 0, 128, 60%)"  # percentage alpha
```

**CSS4 Syntax (Space-Separated):**
```python
"rgb(0 0 205)"
"rgb(0 0 205 / 0.6)"
"rgba(0 0 128 / 60%)"
```

The regex patterns used for parsing are defined at [pydantic_extra_types/color.py:45-59]():
- `r_rgb`: CSS3 comma-separated format
- `r_rgb_v4_style`: CSS4 space-separated format

Sources: [pydantic_extra_types/color.py:45-59](), [pydantic_extra_types/color.py:300-302](), [tests/test_types_color.py:34-49]()

### HSL/HSLA Formats

HSL (Hue, Saturation, Lightness) color space is supported with multiple unit options for hue:

| Hue Unit | Range | Example |
|----------|-------|---------|
| Degrees (default) | 0-360° | `hsl(270, 60%, 70%)` |
| Degrees explicit | 0-360° | `hsl(270deg, 60%, 70%)` |
| Radians | 0-2π | `hsl(4.71238rad, 60%, 70%)` |
| Turns | 0-1 | `hsl(.75turn, 60%, 70%)` |

Both CSS3 and CSS4 syntax are supported:
```python
# CSS3: comma-separated
"hsl(270, 60%, 70%)"
"hsla(270, 60%, 50%, 0.15)"

# CSS4: space-separated
"hsl(270 60% 70%)"
"hsl(270 60% 50% / .15)"
```

Sources: [pydantic_extra_types/color.py:54-59](), [pydantic_extra_types/color.py:408-433](), [tests/test_types_color.py:50-65]()

### Tuple Formats

Direct tuple or list input is supported:

| Format | Example | Notes |
|--------|---------|-------|
| RGB tuple | `(0, 0, 128)` | Integer values 0-255 |
| RGBA tuple | `(0, 0, 205, 0.5)` | Alpha as float 0-1 |
| RGB list | `[0, 0, 128]` | Lists treated same as tuples |

Sources: [pydantic_extra_types/color.py:238-257](), [tests/test_types_color.py:30-33]()

## Input Validation and Parsing Flow

```mermaid
graph TB
    ColorInit["Color.__init__(value)<br/>color.py:71"]
    CheckType{"Type Check"}
    ParseTuple["parse_tuple()<br/>color.py:238"]
    ParseStr["parse_str()<br/>color.py:260"]
    CopyColor["Copy existing Color"]
    
    CheckName{"Check COLORS_BY_NAME<br/>color.py:282"}
    CheckHexShort{"Match r_hex_short<br/>color.py:286"}
    CheckHexLong{"Match r_hex_long<br/>color.py:293"}
    CheckRGB{"Match RGB patterns<br/>color.py:300"}
    CheckHSL{"Match HSL patterns<br/>color.py:304"}
    CheckTransparent{"Check 'transparent'<br/>color.py:308"}
    RaiseError["Raise PydanticCustomError<br/>color.py:311"]
    
    RGBA_Result["RGBA instance<br/>stored in _rgba"]
    
    ColorInit --> CheckType
    CheckType -->|"tuple/list"| ParseTuple
    CheckType -->|"str"| ParseStr
    CheckType -->|"Color"| CopyColor
    CheckType -->|"other"| RaiseError
    
    ParseStr --> CheckName
    CheckName -->|"found"| RGBA_Result
    CheckName -->|"not found"| CheckHexShort
    CheckHexShort -->|"match"| RGBA_Result
    CheckHexShort -->|"no match"| CheckHexLong
    CheckHexLong -->|"match"| RGBA_Result
    CheckHexLong -->|"no match"| CheckRGB
    CheckRGB -->|"match"| RGBA_Result
    CheckRGB -->|"no match"| CheckHSL
    CheckHSL -->|"match"| RGBA_Result
    CheckHSL -->|"no match"| CheckTransparent
    CheckTransparent -->|"match"| RGBA_Result
    CheckTransparent -->|"no match"| RaiseError
    
    ParseTuple --> RGBA_Result
    CopyColor --> RGBA_Result
```

Sources: [pydantic_extra_types/color.py:71-88](), [pydantic_extra_types/color.py:238-314]()

## Output and Conversion Methods

The `Color` class provides multiple methods for converting the internal RGBA representation to different output formats:

### Conversion Method Summary

| Method | Return Type | Description | Line Reference |
|--------|-------------|-------------|----------------|
| `as_named()` | `str` | Named color or hex fallback | [color.py:102-126]() |
| `as_hex()` | `str` | Hexadecimal notation | [color.py:128-144]() |
| `as_rgb()` | `str` | RGB/RGBA string | [color.py:146-154]() |
| `as_rgb_tuple()` | `ColorTuple` | RGB/RGBA tuple | [color.py:156-174]() |
| `as_hsl()` | `str` | HSL/HSLA string | [color.py:176-183]() |
| `as_hsl_tuple()` | `HslColorTuple` | HSL/HSLA tuple | [color.py:185-208]() |
| `original()` | `ColorType` | Original input value | [color.py:98-100]() |

Sources: [pydantic_extra_types/color.py:98-208]()

### Named Color Output

The `as_named()` method attempts to find a named color match:

```python
Color((0, 255, 255)).as_named()  # Returns: 'cyan'
Color('#808000').as_named()      # Returns: 'olive'

# With fallback for non-named colors
Color((1, 2, 3)).as_named(fallback=True)  # Returns: '#010203'
```

**Behavior:**
- Uses `COLORS_BY_VALUE` reverse lookup dictionary
- Returns hex if alpha channel is present
- Raises `ValueError` if no match and `fallback=False`

Sources: [pydantic_extra_types/color.py:102-126](), [tests/test_types_color.py:198-210]()

### Hexadecimal Output

The `as_hex()` method generates hexadecimal notation with automatic short format detection:

```python
Color((119, 119, 119)).as_hex()  # Returns: '#777' (short)
Color((1, 2, 3)).as_hex()        # Returns: '#010203' (long)
Color((1, 2, 3)).as_hex(format='long')  # Returns: '#010203' (force long)

# With alpha channel
Color((1, 2, 3, 0.1)).as_hex()   # Returns: '#0102031a'
```

The short format is used when all RGB(A) values can be represented as repeated hex digits (defined in `repeat_colors` set at [color.py:62]()).

Sources: [pydantic_extra_types/color.py:128-144](), [pydantic_extra_types/color.py:436-445](), [tests/test_types_color.py:181-196]()

### RGB/RGBA Output

```python
Color('bad').as_rgb()                    # Returns: 'rgb(187, 170, 221)'
Color((1, 2, 3, 0.123456)).as_rgb()      # Returns: 'rgba(1, 2, 3, 0.12)'

# Tuple output with alpha control
Color((1, 2, 3)).as_rgb_tuple(alpha=None)    # Returns: (1, 2, 3)
Color((1, 2, 3)).as_rgb_tuple(alpha=True)    # Returns: (1, 2, 3, 1)
Color((1, 2, 3, 0.3)).as_rgb_tuple(alpha=False)  # Returns: (1, 2, 3)
```

Sources: [pydantic_extra_types/color.py:146-174](), [tests/test_types_color.py:140-157]()

### HSL/HSLA Output

The HSL conversion uses Python's `colorsys` module via `rgb_to_hls()` and `hls_to_rgb()`:

```python
Color('bad').as_hsl()                    # Returns: 'hsl(260, 43%, 77%)'
Color((1, 2, 3, 0.123456)).as_hsl()      # Returns: 'hsl(210, 50%, 1%, 0.12)'

# Tuple output
h, s, l = Color('016997').as_hsl_tuple(alpha=False)
# h ≈ 0.551, s ≈ 0.986, l ≈ 0.298
```

**Note:** This is HSL as used in HTML (hue, saturation, lightness), not HLS as used in Python's `colorsys` module. The conversion swaps the S and L parameters accordingly.

Sources: [pydantic_extra_types/color.py:14](), [pydantic_extra_types/color.py:176-208](), [tests/test_types_color.py:159-179]()

## Pydantic Integration

```mermaid
graph TB
    subgraph "Pydantic Core Schema"
        GetCoreSchema["Color.__get_pydantic_core_schema__()<br/>color.py:214-219"]
        ValidatorFunc["_validate() classmethod<br/>color.py:222-223"]
        PlainValidator["core_schema.with_info_plain_validator_function()"]
        Serializer["core_schema.to_string_ser_schema()"]
    end
    
    subgraph "JSON Schema"
        GetJSONSchema["Color.__get_pydantic_json_schema__()<br/>color.py:91-96"]
        SchemaDict["{'type': 'string', 'format': 'color'}"]
    end
    
    subgraph "Validation Flow"
        Input["Input Value"]
        ColorInit["Color.__init__()"]
        ParseLogic["Parsing Logic"]
        Valid["Valid Color Instance"]
    end
    
    GetCoreSchema --> PlainValidator
    PlainValidator --> ValidatorFunc
    PlainValidator --> Serializer
    ValidatorFunc --> ColorInit
    ColorInit --> ParseLogic
    ParseLogic --> Valid
    
    GetJSONSchema --> SchemaDict
    
    Input --> ValidatorFunc
```

Sources: [pydantic_extra_types/color.py:91-96](), [pydantic_extra_types/color.py:214-223]()

### Core Schema Definition

The `__get_pydantic_core_schema__()` method configures Pydantic's validation:

```python
@classmethod
def __get_pydantic_core_schema__(
    cls, source: type[Any], handler: Callable[[Any], CoreSchema]
) -> core_schema.CoreSchema:
    return core_schema.with_info_plain_validator_function(
        cls._validate, serialization=core_schema.to_string_ser_schema()
    )
```

**Key aspects:**
- Uses `with_info_plain_validator_function` for validation
- Validation delegates to `_validate()` classmethod
- Serialization uses `to_string_ser_schema()`, which calls `__str__()`
- `__str__()` returns `as_named(fallback=True)` for string representation

Sources: [pydantic_extra_types/color.py:214-223](), [pydantic_extra_types/color.py:225-226]()

### JSON Schema Generation

The `__get_pydantic_json_schema__()` method produces OpenAPI-compatible schemas:

```python
@classmethod
def __get_pydantic_json_schema__(
    cls, core_schema: core_schema.CoreSchema, handler: GetJsonSchemaHandler
) -> JsonSchemaValue:
    field_schema: dict[str, Any] = {}
    field_schema.update(type='string', format='color')
    return field_schema
```

**Generated JSON Schema:**
```json
{
  "type": "string",
  "format": "color"
}
```

The `format: 'color'` annotation signals to API documentation tools and validators that this field expects color values.

Sources: [pydantic_extra_types/color.py:91-96](), [tests/test_json_schema.py:64-71]()

### Usage in BaseModel

```python
from pydantic import BaseModel
from pydantic_extra_types.color import Color

class Product(BaseModel):
    name: str
    primary_color: Color
    
# Validation
product = Product(name="Widget", primary_color="red")
print(product.primary_color.as_hex())  # Output: '#f00'

# Serialization
product.model_dump()  
# Output: {'name': 'Widget', 'primary_color': 'red'}

product.model_dump_json()
# Output: '{"name":"Widget","primary_color":"red"}'
```

Sources: [tests/test_types_color.py:121-138]()

## Internal Architecture

```mermaid
graph TB
    subgraph "Color Instance Structure"
        Color["Color object"]
        Original["_original: ColorType<br/>Stores input value<br/>color.py:73"]
        RGBA["_rgba: RGBA<br/>Normalized representation<br/>color.py:72"]
    end
    
    subgraph "RGBA Class"
        RGBAClass["RGBA<br/>color.py:27-42"]
        R["r: float (0-1)"]
        G["g: float (0-1)"]
        B["b: float (0-1)"]
        Alpha["alpha: float | None (0-1)"]
        Tuple["_tuple: tuple[float, float, float, float | None]"]
    end
    
    subgraph "Helper Functions"
        FloatTo255["float_to_255()<br/>color.py:436"]
        ParseColorValue["parse_color_value()<br/>color.py:342"]
        ParseFloatAlpha["parse_float_alpha()<br/>color.py:372"]
        IntsToRGBA["ints_to_rgba()<br/>color.py:317"]
        ParseHSL["parse_hsl()<br/>color.py:408"]
    end
    
    Color --> Original
    Color --> RGBA
    RGBA --> RGBAClass
    RGBAClass --> R
    RGBAClass --> G
    RGBAClass --> B
    RGBAClass --> Alpha
    RGBAClass --> Tuple
    
    ParseColorValue -.->|"used by"| IntsToRGBA
    ParseFloatAlpha -.->|"used by"| IntsToRGBA
    ParseHSL -.->|"creates"| RGBA
    FloatTo255 -.->|"converts from"| RGBA
```

Sources: [pydantic_extra_types/color.py:27-42](), [pydantic_extra_types/color.py:66-89](), [pydantic_extra_types/color.py:317-445]()

### RGBA Internal Representation

The `RGBA` class stores normalized color values:

**Attributes:**
- `r`, `g`, `b`: float values in range [0, 1]
- `alpha`: float in range [0, 1] or `None` (for fully opaque)
- `_tuple`: cached tuple representation

**Design rationale:**
- Internal storage as floats [0-1] provides precision
- Alpha `None` represents fully opaque (no alpha channel)
- Alpha value close to 1.0 is normalized to `None` via `math.isclose()` check

Sources: [pydantic_extra_types/color.py:27-42](), [pydantic_extra_types/color.py:397-398]()

### Parsing Helper Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `parse_color_value()` | Normalize color channel | int/str (0-255) | float (0-1) |
| `parse_float_alpha()` | Parse alpha value | str/float/int/None | float/None |
| `ints_to_rgba()` | Convert RGB ints to RGBA | int/str × 3, optional alpha | RGBA |
| `parse_hsl()` | Parse HSL components | h, h_units, s, l, alpha | RGBA |
| `float_to_255()` | Convert to int | float (0-1) | int (0-255) |

Sources: [pydantic_extra_types/color.py:317-445]()

### Color Name Dictionaries

Two dictionaries enable bidirectional named color lookup:

**`COLORS_BY_NAME`** (lines 448-596):
- Maps 140+ color names to RGB tuples
- Key: lowercase color name (e.g., `'aliceblue'`)
- Value: tuple of integers (e.g., `(240, 248, 255)`)

**`COLORS_BY_VALUE`** (line 598):
- Reverse mapping for `as_named()` method
- Generated as: `{v: k for k, v in COLORS_BY_NAME.items()}`
- When duplicate RGB values exist, last alphabetical name wins

Sources: [pydantic_extra_types/color.py:448-599]()

## Equality and Hashing

The `Color` class implements value-based equality and hashing:

```python
Color('red') == Color('red')          # True
Color('red') == Color((255, 0, 0))    # True (same RGB)
Color('red') != Color('blue')         # True

# Hashable for use in sets/dicts
{Color('red'), Color('blue'), Color('red')}  # Set with 2 elements

hash(Color('red')) == hash(Color((255, 0, 0)))  # True
```

**Implementation:**
- `__eq__()`: Compares RGB tuples (ignores original input format)
- `__hash__()`: Hashes the RGB tuple result
- Alpha channel is included in equality/hashing

Sources: [pydantic_extra_types/color.py:231-235](), [tests/test_types_color.py:219-232]()

## Error Handling

All validation errors raise `PydanticCustomError` with type `'color_error'`:

```python
from pydantic import ValidationError
from pydantic_extra_types.color import Color

# Direct validation error
try:
    Color('nosuchcolor')
except PydanticCustomError as e:
    print(e.type)  # 'color_error'

# In BaseModel context
class Model(BaseModel):
    color: Color

try:
    Model(color='invalid')
except ValidationError as e:
    print(e.errors())
    # [{'type': 'color_error', 
    #   'loc': ('color',),
    #   'msg': 'value is not a valid color: string not recognised as a valid color',
    #   'input': 'invalid'}]
```

**Error conditions:**
- Invalid tuple length (not 3 or 4)
- Color values out of range (not 0-255 for RGB)
- Alpha values out of range (not 0-1)
- Unrecognized string format
- Invalid type (not tuple/list/str/Color)

Sources: [pydantic_extra_types/color.py:82-85](), [pydantic_extra_types/color.py:257](), [pydantic_extra_types/color.py:311-314](), [tests/test_types_color.py:115-138]()

## Performance Considerations

The implementation uses several optimizations:

1. **Lazy regex compilation**: Patterns are defined as raw strings and compiled on first use
2. **Short-circuit parsing**: Named colors checked before regex matching
3. **Cached tuple**: RGBA stores `_tuple` to avoid repeated creation
4. **Alpha normalization**: Values close to 1.0 become `None` to simplify logic

Sources: [pydantic_extra_types/color.py:44-59](), [pydantic_extra_types/color.py:38](), [pydantic_extra_types/color.py:397-398]()

---

# Page: Cron Expression Validation

# Cron Expression Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/cron.py](pydantic_extra_types/cron.py)
- [tests/test_cron.py](tests/test_cron.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [uv.lock](uv.lock)

</details>



The `CronStr` type provides validation for cron expressions using the `cron-converter` library. It validates the format and ranges of cron expressions (five space-separated components: minute, hour, day of month, month, day of week) and provides scheduling utilities to calculate next execution times. For general format validation types, see [Format Validators](#8). For temporal types like DateTime, see [Temporal Types](#2).

## Overview

The `CronStr` class is a specialized string subclass that validates cron expressions at Pydantic model initialization time and exposes the parsed components and scheduling functionality. It requires the optional `cron` dependency group to be installed.

```mermaid
graph TB
    CronStr["CronStr<br/>(str subclass)"]
    CronConverter["cron-converter library<br/>Cron class"]
    PydanticModel["User BaseModel<br/>with CronStr field"]
    
    PydanticModel -->|"field validation"| CronStr
    CronStr -->|"delegates to"| CronConverter
    CronConverter -->|"provides"| Validation["Expression Validation"]
    CronConverter -->|"provides"| Scheduling["Schedule Calculation"]
    
    CronStr -->|"exposes"| Components["Component Properties<br/>minute, hour, etc."]
    CronStr -->|"exposes"| Methods["Scheduling Methods<br/>schedule(), next_after()"]
```

**Diagram: CronStr Type Architecture**

Sources: [pydantic_extra_types/cron.py:1-135]()

## Core Components

The `CronStr` type consists of several key elements:

| Component | Type | Purpose |
|-----------|------|---------|
| `minute` | `str` | Minute field (0-59) of the cron expression |
| `hour` | `str` | Hour field (0-23) of the cron expression |
| `day_of_the_month` | `str` | Day of month field (1-31) |
| `month` | `str` | Month field (1-12) |
| `day_of_the_week` | `str` | Day of week field (0-6, where 0 is Sunday) |
| `cron_obj` | `Cron` | Internal `cron-converter.Cron` instance |
| `_component_names` | `tuple[str, ...]` | Class-level tuple defining expected component names |
| `strip_whitespace` | `bool` | Class-level flag (True) to strip surrounding whitespace |

Sources: [pydantic_extra_types/cron.py:45-61]()

## Validation Process

```mermaid
graph TD
    Input["Input: cron string"]
    TypeCheck["Type Check<br/>isinstance(value, str)"]
    StripWS["Strip Whitespace<br/>value.strip()"]
    EmptyCheck["Empty Check"]
    SplitParts["Split on Spaces<br/>parts = expression.split()"]
    CountCheck["Component Count Check<br/>len(parts) == 5"]
    CronInstantiate["Cron(cron_expression)<br/>from cron-converter"]
    ParseValidate["Parse & Validate Ranges<br/>handled by cron-converter"]
    Normalize["Normalize Expression<br/>cron_obj.to_string()"]
    CreateCronStr["Create CronStr Instance<br/>with cron_obj"]
    Error["Raise PydanticCustomError"]
    
    Input --> TypeCheck
    TypeCheck -->|"not str"| Error
    TypeCheck -->|"is str"| StripWS
    StripWS --> EmptyCheck
    EmptyCheck -->|"empty"| Error
    EmptyCheck -->|"not empty"| SplitParts
    SplitParts --> CountCheck
    CountCheck -->|"!= 5"| Error
    CountCheck -->|"== 5"| CronInstantiate
    CronInstantiate -->|"TypeError, ValueError"| Error
    CronInstantiate -->|"success"| ParseValidate
    ParseValidate --> Normalize
    Normalize --> CreateCronStr
```

**Diagram: CronStr Validation Flow**

The validation process is implemented in `_validate()` and follows this sequence:

1. **Type Verification**: Checks that input is a string via [pydantic_extra_types/cron.py:80-81]()
2. **Whitespace Handling**: Strips surrounding whitespace via [pydantic_extra_types/cron.py:83]()
3. **Empty Check**: Rejects empty strings via [pydantic_extra_types/cron.py:84-85]()
4. **Component Count Validation**: Ensures exactly 5 space-separated parts via [pydantic_extra_types/cron.py:87-93]()
5. **Range Validation**: Delegates to `cron-converter.Cron` constructor via [pydantic_extra_types/cron.py:95-98]()
6. **Normalization**: Uses canonical string representation from `cron-converter` via [pydantic_extra_types/cron.py:100-102]()

### Error Cases

The validation raises `PydanticCustomError` with specific error codes:

| Error Code | Condition | Example |
|------------|-----------|---------|
| `cron_str_type` | Non-string input | `CronStr(123)` |
| `cron_str_empty` | Empty string after stripping | `CronStr("   ")` |
| `cron_str_components` | Wrong number of components | `CronStr("* * * *")` (4 instead of 5) |
| `cron_str_invalid` | Invalid component values | `CronStr("60 0 * * *")` (minute out of range) |

Sources: [pydantic_extra_types/cron.py:79-102](), [tests/test_cron.py:27-36]()

## Instance Construction

```mermaid
graph LR
    UserCall["User: CronStr('*/5 * * * *')"]
    New["__new__(cls, cron_expression, _cron=None)"]
    ValidateMethod["_validate(cron_expression)"]
    CronObj["cron-converter.Cron instance"]
    SuperNew["super().__new__(cls, normalized_str)"]
    ApplyCron["_apply_cron(cron_obj)"]
    SetComponents["Set minute, hour, etc.<br/>from cron_obj.to_string().split()"]
    Return["Return CronStr instance"]
    
    UserCall --> New
    New -->|"_cron is None"| ValidateMethod
    ValidateMethod --> CronObj
    CronObj --> SuperNew
    SuperNew --> ApplyCron
    ApplyCron --> SetComponents
    SetComponents --> Return
    
    New -->|"_cron provided"| SuperNew
```

**Diagram: CronStr Construction Flow**

The `__new__` method at [pydantic_extra_types/cron.py:63-72]() handles two construction paths:

1. **Normal Construction**: Validates input and creates `Cron` object
2. **Internal Construction**: Reuses pre-validated `Cron` object (used by `validate()` classmethod)

After constructing the string parent class, `_apply_cron()` at [pydantic_extra_types/cron.py:74-76]() sets the component attributes by splitting the normalized string representation.

Sources: [pydantic_extra_types/cron.py:63-76]()

## Scheduling Features

The `CronStr` type exposes scheduling functionality from `cron-converter`:

### Methods

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `schedule()` | `start_date: datetime \| None`<br/>`timezone_str: str \| None` | `CronSeeker` | Returns iterator for scheduled executions |
| `next_after()` | `start_date: datetime \| None`<br/>`timezone_str: str \| None` | `datetime` | Returns first execution after start_date |

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `next_run` | `str` | ISO-formatted string of next execution (convenience property) |

```mermaid
graph TB
    CronStrInstance["CronStr instance<br/>'15 8 * * 1-5'"]
    ScheduleMethod["schedule(start_date, timezone_str)"]
    CronObjSchedule["self.cron_obj.schedule()"]
    Seeker["CronSeeker iterator"]
    NextAfterMethod["next_after(start_date, timezone_str)"]
    SeekerNext["seeker.next()"]
    DateTime["datetime object"]
    NextRunProperty["next_run property"]
    NextAfterCall["next_after() call"]
    ISOFormat["isoformat() string"]
    
    CronStrInstance --> ScheduleMethod
    ScheduleMethod --> CronObjSchedule
    CronObjSchedule --> Seeker
    
    CronStrInstance --> NextAfterMethod
    NextAfterMethod --> ScheduleMethod
    ScheduleMethod --> Seeker
    Seeker --> SeekerNext
    SeekerNext --> DateTime
    
    CronStrInstance --> NextRunProperty
    NextRunProperty --> NextAfterCall
    NextAfterCall --> DateTime
    DateTime --> ISOFormat
```

**Diagram: Scheduling API Structure**

The scheduling methods delegate to the underlying `cron_obj` at [pydantic_extra_types/cron.py:122-134](). The `next_run` property is a convenience accessor that returns the ISO-formatted next execution time.

Sources: [pydantic_extra_types/cron.py:122-134](), [tests/test_cron.py:39-44]()

## Pydantic Integration

### Core Schema

The `__get_pydantic_core_schema__()` method at [pydantic_extra_types/cron.py:110-114]() creates a validation schema that:

1. Uses `core_schema.str_schema(strip_whitespace=True)` as the base
2. Applies `core_schema.with_info_after_validator_function()` to run `CronStr.validate()`
3. The `validate()` classmethod at [pydantic_extra_types/cron.py:105-107]() performs validation and returns a `CronStr` instance

```mermaid
graph TD
    PydanticValidator["Pydantic Validator"]
    StrSchema["core_schema.str_schema<br/>strip_whitespace=True"]
    AfterValidator["with_info_after_validator_function"]
    ValidateMethod["CronStr.validate()"]
    InternalValidate["CronStr._validate()"]
    Constructor["CronStr.__new__()"]
    Instance["CronStr instance"]
    
    PydanticValidator --> StrSchema
    StrSchema -->|"produces str"| AfterValidator
    AfterValidator -->|"calls"| ValidateMethod
    ValidateMethod --> InternalValidate
    InternalValidate -->|"returns (str, Cron)"| ValidateMethod
    ValidateMethod --> Constructor
    Constructor --> Instance
```

**Diagram: Pydantic Validation Hook Integration**

Sources: [pydantic_extra_types/cron.py:105-114]()

### JSON Schema Generation

The `__get_pydantic_json_schema__()` method at [pydantic_extra_types/cron.py:117-120]() generates a minimal JSON schema:

```json
{
    "type": "string",
    "title": "X"
}
```

Unlike some other types that add format constraints or patterns, `CronStr` generates a plain string schema without additional constraints. This is validated by [tests/test_json_schema.py:98-110]():

```python
(
    CronStr,
    {
        'title': 'Model',
        'type': 'object',
        'properties': {
            'x': {
                'title': 'X',
                'type': 'string',
            }
        },
        'required': ['x'],
    },
)
```

The minimal schema is intentional because cron expression format validation is complex and not easily expressed as a JSON Schema pattern.

Sources: [pydantic_extra_types/cron.py:117-120](), [tests/test_json_schema.py:98-110]()

## Usage Examples

### Basic Validation

```python
from pydantic import BaseModel
from pydantic_extra_types.cron import CronStr

class Schedule(BaseModel):
    cron: CronStr

# Valid cron expression
schedule = Schedule(cron="*/5 * * * *")
print(schedule.cron)  # */5 * * * *
```

Sources: [tests/test_cron.py:10-25]()

### Accessing Components

```python
schedule = Schedule(cron="*/5 0 * * 1-5")
print(schedule.cron.minute)            # */5
print(schedule.cron.hour)              # 0
print(schedule.cron.day_of_the_month) # *
print(schedule.cron.month)             # *
print(schedule.cron.day_of_the_week)  # 1-5
```

Sources: [tests/test_cron.py:14-24]()

### Calculating Next Execution

```python
from datetime import datetime

cron = CronStr("15 8 * * 1-5")
next_execution = cron.next_after(datetime(2024, 1, 1, 7, 0))
# Returns: datetime(2024, 1, 1, 8, 15)

# Or use the convenience property
print(cron.next_run)  # 2024-01-01T08:15:00+00:00 (ISO format)
```

Sources: [tests/test_cron.py:39-44]()

### Whitespace Handling

```python
# Leading/trailing whitespace is automatically stripped
schedule = Schedule(cron=" 0 12 * * * ")
print(str(schedule.cron))  # 0 12 * * *
```

Sources: [tests/test_cron.py:47-49]()

## Error Handling

### Component Count Errors

```python
from pydantic import ValidationError

try:
    Schedule(cron="* * * *")  # Only 4 components
except ValidationError as e:
    print(e)  # "Cron expression must contain 5 space separated components"
```

Sources: [tests/test_cron.py:27-30]()

### Range Validation Errors

```python
try:
    Schedule(cron="60 0 * * *")  # Minute 60 is out of range (0-59)
except ValidationError as e:
    print(e)  # "Value 60 out of range for 'minute'"
```

Sources: [tests/test_cron.py:33-36]()

## Dependency Requirements

The `CronStr` type requires the `cron-converter` library. If the library is not installed, a `RuntimeError` is raised at import time:

```python
RuntimeError: The `cron` module requires "cron-converter" to be installed. 
You can install it with "pip install cron-converter".
```

Install via:
```bash
pip install pydantic-extra-types[cron]
# or
pip install cron-converter>=1.2.2
```

Sources: [pydantic_extra_types/cron.py:8-13](), [pyproject.toml]() (dependency specification)

## Implementation Details

### Type Protocols

The `CronSeeker` protocol at [pydantic_extra_types/cron.py:17-22]() provides type hints for the iterator returned by `cron-converter` without requiring the import at type-checking time:

```python
if TYPE_CHECKING:
    from cron_converter.sub_modules.seeker import Seeker as CronSeeker
else:
    class CronSeeker(Protocol):
        def next(self) -> datetime: ...
```

This pattern avoids runtime dependency on `cron-converter` internals while providing type safety.

### String Normalization

The `cron-converter` library may normalize the input expression (e.g., removing duplicate spaces). The `CronStr` implementation uses the normalized representation from `cron_obj.to_string()` at [pydantic_extra_types/cron.py:100-102]() to ensure consistency between the string value and parsed components.

Sources: [pydantic_extra_types/cron.py:17-22](), [pydantic_extra_types/cron.py:100-102]()

---

# Page: JSON Schema and API Integration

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

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive guide for contributors to the pydantic-extra-types project. It covers the development workflow, quality assurance processes, and continuous integration pipeline that ensures code quality and reliability.

For detailed environment setup instructions, see [Development Environment Setup](#10.1). For in-depth coverage of testing infrastructure and CI/CD pipelines, see [Testing and CI/CD](#10.2). For architectural patterns used in implementing types, see [Architecture and Design Patterns](#11).

## Development Overview

The pydantic-extra-types project uses modern Python tooling to maintain high code quality standards:

- **Package Manager**: `uv` for fast, reproducible dependency management
- **Code Quality**: `ruff` for linting and formatting, `mypy` for type checking
- **Testing**: `pytest` with `coverage.py` enforcing 85% minimum coverage
- **Automation**: `Makefile` for local development, GitHub Actions for CI/CD
- **Pre-commit Hooks**: Automated quality checks before each commit

The development workflow enforces strict quality gates through both local tooling and continuous integration.

## Local Development Workflow

### Development Task Automation

The project provides a `Makefile` with standardized commands for common development tasks:

```mermaid
graph TD
    subgraph "Local Development Commands"
        MakeInstall["make install<br/>• uv sync --all-groups --all-extras<br/>• Install pre-commit hooks"]
        MakeFormat["make format<br/>• ruff format<br/>• ruff check --fix"]
        MakeLint["make lint<br/>• ruff format --check<br/>• ruff check"]
        MakeTypecheck["make typecheck<br/>• mypy pydantic_extra_types"]
        MakeTest["make test<br/>• pytest"]
        MakeTestcov["make testcov<br/>• coverage run -m pytest<br/>• coverage report<br/>• coverage html"]
        MakeTestAllPython["make test-all-python<br/>• Test on Python 3.9-3.13<br/>• Combine coverage"]
        MakeAll["make all<br/>• format + lint + testcov"]
    end
    
    subgraph "Underlying Tools"
        UV["uv<br/>Package Manager"]
        Ruff["ruff<br/>Linter & Formatter"]
        MyPy["mypy<br/>Type Checker"]
        Pytest["pytest<br/>Test Runner"]
        Coverage["coverage.py<br/>Coverage Tracker"]
    end
    
    subgraph "Configuration Files"
        PyProject["pyproject.toml<br/>• tool.ruff config<br/>• tool.mypy config<br/>• tool.pytest.ini_options<br/>• tool.coverage.run/report"]
        UVLock["uv.lock<br/>Reproducible Builds"]
    end
    
    MakeInstall --> UV
    MakeFormat --> Ruff
    MakeLint --> Ruff
    MakeTypecheck --> MyPy
    MakeTest --> Pytest
    MakeTestcov --> Coverage
    MakeTestcov --> Pytest
    MakeTestAllPython --> Coverage
    MakeTestAllPython --> Pytest
    MakeAll --> Ruff
    MakeAll --> Coverage
    MakeAll --> Pytest
    
    Ruff --> PyProject
    MyPy --> PyProject
    Pytest --> PyProject
    Coverage --> PyProject
    UV --> UVLock
```

**Sources**: [Makefile:1-54](), [pyproject.toml:93-162]()

### Core Development Commands

| Command | Purpose | Key Actions |
|---------|---------|-------------|
| `make install` | Initial setup | Installs all dependencies and configures pre-commit hooks |
| `make format` | Auto-format code | Runs `ruff format` and `ruff check --fix` |
| `make lint` | Check code quality | Verifies formatting and runs linting checks |
| `make typecheck` | Type validation | Runs mypy on the codebase |
| `make test` | Run tests | Executes pytest test suite |
| `make testcov` | Test with coverage | Runs tests, generates coverage report and HTML |
| `make test-all-python` | Multi-version testing | Tests on Python 3.9-3.13, combines coverage |
| `make all` | Full quality check | Runs format + lint + testcov |

**Sources**: [Makefile:8-53]()

## Pre-commit Hook Integration

The project uses pre-commit hooks to enforce quality checks before code is committed:

```mermaid
graph LR
    subgraph "Git Commit Trigger"
        GitCommit["git commit"]
    end
    
    subgraph "Pre-commit Hooks Sequence"
        StandardHooks["Standard Hooks<br/>• no-commit-to-branch<br/>• check-yaml<br/>• check-toml<br/>• end-of-file-fixer<br/>• trailing-whitespace"]
        FormatHook["Format Hook<br/>make format"]
        LintHook["Lint Hook<br/>make lint"]
        TypecheckHook["Typecheck Hook<br/>make typecheck"]
    end
    
    subgraph "Hook Results"
        Pass["All Checks Pass<br/>Commit Succeeds"]
        Fail["Check Fails<br/>Commit Blocked"]
    end
    
    GitCommit --> StandardHooks
    StandardHooks --> FormatHook
    FormatHook --> LintHook
    LintHook --> TypecheckHook
    TypecheckHook --> Pass
    TypecheckHook --> Fail
```

**Sources**: [.pre-commit-config.yaml:1-34](), [Makefile:8-12]()

### Pre-commit Configuration

The hooks are defined in `.pre-commit-config.yaml`:

- **Standard Hooks**: Prevent commits to main, validate YAML/TOML, fix file endings
- **Format Hook**: Automatically formats code using `ruff`
- **Lint Hook**: Validates code style and quality
- **Typecheck Hook**: Ensures type correctness with `mypy`

All hooks run on Python files only and call `make` targets for consistency with manual development commands.

**Sources**: [.pre-commit-config.yaml:1-34]()

## Code Quality Tools Configuration

### Ruff Configuration

Ruff serves dual purposes as both linter and formatter, configured in `pyproject.toml`:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `line-length` | 120 | Maximum line length |
| `target-version` | py38 | Minimum supported Python version |
| `quote-style` | single | Use single quotes for strings |
| `extend-select` | Q, RUF100, C90, UP, I | Enable quote checks, complexity, upgrades, imports |
| `max-complexity` | 14 | McCabe complexity threshold |
| `inline-quotes` | single | Enforce single quotes |
| `multiline-quotes` | double | Enforce double quotes for docstrings |

**Sources**: [pyproject.toml:93-115]()

### MyPy Configuration

Type checking is enforced with strict mode enabled:

```toml
[tool.mypy]
strict = true
plugins = 'pydantic.mypy'
```

This ensures complete type annotation coverage and catches type inconsistencies. The Pydantic plugin provides enhanced validation for Pydantic-specific patterns.

**Sources**: [pyproject.toml:144-146]()

### Pytest Configuration

Test execution is configured with strict warning handling:

```toml
[tool.pytest.ini_options]
filterwarnings = [
    'error',  # Treat warnings as errors
    # Specific ignores for known third-party issues
]
```

This configuration treats all warnings as errors by default, forcing resolution of deprecation warnings and other issues, with specific exceptions for known third-party library warnings.

**Sources**: [pyproject.toml:148-156]()

## Continuous Integration Pipeline

The CI/CD pipeline is implemented in GitHub Actions with multiple stages:

```mermaid
graph TB
    subgraph "Triggers"
        PushMain["push to main"]
        PushTag["push tag"]
        PullRequest["pull_request"]
    end
    
    subgraph "CI Pipeline Jobs"
        LintJob["lint<br/>Job ID: lint<br/>• Setup uv<br/>• uv sync --python 3.12 --group lint<br/>• pre-commit run --all-files"]
        
        TestJob["test<br/>Job ID: test<br/>Matrix: Python 3.8-3.13<br/>• Setup uv<br/>• uv sync --extra all<br/>• coverage run -m pytest<br/>• Upload coverage artifact"]
        
        CoverageJob["coverage<br/>Job ID: coverage<br/>Needs: test<br/>• Download coverage artifacts<br/>• coverage combine<br/>• coverage report --fail-under 85"]
        
        CheckJob["check<br/>Job ID: check<br/>Needs: lint, test, coverage<br/>• alls-green gate<br/>• Required for branch protection"]
        
        ReleaseJob["release<br/>Job ID: release<br/>Needs: check<br/>Condition: startsWith tag<br/>• Validate version<br/>• uv build<br/>• Publish to PyPI"]
    end
    
    subgraph "External Services"
        PyPI["PyPI<br/>Package Registry"]
    end
    
    PushMain --> LintJob
    PushMain --> TestJob
    PushTag --> LintJob
    PushTag --> TestJob
    PullRequest --> LintJob
    PullRequest --> TestJob
    
    LintJob --> CheckJob
    TestJob --> CoverageJob
    CoverageJob --> CheckJob
    
    CheckJob -->|"Tag push only"| ReleaseJob
    ReleaseJob --> PyPI
```

**Sources**: [.github/workflows/ci.yml:1-129]()

### CI Job Breakdown

#### Lint Job

The lint job validates code quality using pre-commit hooks:

- **Runner**: `ubuntu-latest`
- **Python Version**: 3.12
- **Key Steps**:
  1. Setup uv with cache enabled
  2. Install dependencies: `uv sync --python 3.12 --group lint --all-extras`
  3. Run pre-commit: `pre-commit/action@v3.0.1` with all files
  4. Skip `no-commit-to-branch` check in CI

**Sources**: [.github/workflows/ci.yml:15-33]()

#### Test Job

The test job runs a matrix of tests across Python versions:

- **Strategy**: Matrix across Python 3.8, 3.9, 3.10, 3.11, 3.12, 3.13
- **Key Steps**:
  1. Setup uv with cache
  2. Install all extras: `uv sync --extra all`
  3. Run tests with coverage: `uv run --frozen coverage run -m pytest`
  4. Store coverage artifact per Python version

Each Python version generates a separate coverage file named `coverage/.coverage.${{ runner.os }}-py${{ matrix.python-version }}`.

**Sources**: [.github/workflows/ci.yml:35-69]()

#### Coverage Job

The coverage job aggregates results from all Python versions:

- **Depends On**: `test` job completion
- **Key Steps**:
  1. Download all coverage artifacts with `merge-multiple: true`
  2. Combine coverage files: `uv run --frozen coverage combine coverage`
  3. Enforce threshold: `uv run --frozen coverage report --fail-under 85`

This ensures at least 85% code coverage across all supported Python versions.

**Sources**: [.github/workflows/ci.yml:71-89]()

#### Check Job

The check job serves as a final gate for branch protection:

- **Depends On**: `lint`, `test`, `coverage`
- **Purpose**: Uses `alls-green` action to verify all required jobs passed
- **Always Runs**: Uses `if: always()` to run even if previous jobs fail
- **Branch Protection**: This job is configured as the required status check

This pattern allows a single status check in GitHub branch protection rules instead of maintaining multiple checks.

**Sources**: [.github/workflows/ci.yml:92-100]()

#### Release Job

The release job publishes packages to PyPI:

- **Condition**: Only runs on tag pushes after all checks pass
- **Environment**: `release` with OIDC permissions
- **Key Steps**:
  1. Validate `GITHUB_REF` matches package version in `__init__.py`
  2. Build packages: `uv build`
  3. Publish to PyPI using trusted publishing (no manual credentials)

**Sources**: [.github/workflows/ci.yml:102-129]()

## Coverage Requirements

The project maintains strict coverage standards:

```mermaid
graph TD
    subgraph "Coverage Configuration"
        RunConfig["[tool.coverage.run]<br/>• source = pydantic_extra_types<br/>• branch = true<br/>• context = env variable"]
        
        ReportConfig["[tool.coverage.report]<br/>• precision = 2<br/>• fail_under = 100 (local)<br/>• show_missing = true<br/>• skip_covered = true"]
        
        PathConfig["[tool.coverage.paths]<br/>• Map CI paths to local<br/>• Support Windows/Mac/Linux"]
        
        ExcludeLines["Exclude Lines<br/>• pragma: no cover<br/>• raise NotImplementedError<br/>• if TYPE_CHECKING:<br/>• @overload"]
    end
    
    subgraph "Coverage Targets"
        LocalTarget["Local Development<br/>100% coverage required"]
        CITarget["CI Pipeline<br/>85% coverage required"]
    end
    
    RunConfig --> LocalTarget
    RunConfig --> CITarget
    ReportConfig --> LocalTarget
    PathConfig --> CITarget
    ExcludeLines --> LocalTarget
    ExcludeLines --> CITarget
```

**Sources**: [pyproject.toml:120-142]()

### Coverage Configuration Details

- **Local Development**: Enforces 100% coverage via `fail_under = 100` in `pyproject.toml`
- **CI Pipeline**: Enforces 85% coverage via `--fail-under 85` flag in GitHub Actions
- **Branch Coverage**: Enabled to ensure all code paths are tested
- **Path Mapping**: Normalizes paths across Windows, macOS, and Linux CI runners
- **Exclusions**: Pragmatic exclusions for defensive code, type checking blocks, and overloads

The dual threshold approach allows strict local development while accommodating cross-platform variations in CI.

**Sources**: [pyproject.toml:120-142](), [.github/workflows/ci.yml:89]()

## Dependency Management

The project uses a modular dependency structure:

```mermaid
graph TB
    subgraph "Core Dependencies (Always Installed)"
        Pydantic["pydantic>=2.5.2"]
        TypingExt["typing-extensions"]
    end
    
    subgraph "Optional Dependency Groups"
        All["[all]<br/>Includes all optional deps"]
        Phone["[phonenumbers]<br/>phonenumbers>=8,<10"]
        Country["[pycountry]<br/>pycountry>=23"]
        Semver["[semver]<br/>semver>=3.0.2"]
        ULID["[python_ulid]<br/>python-ulid (version-specific)"]
        Pend["[pendulum]<br/>pendulum>=3.0.0,<4.0.0"]
        Cron["[cron]<br/>cron-converter>=1.2.2"]
    end
    
    subgraph "Development Dependency Groups"
        Dev["[dev] (dependency-groups)<br/>• coverage[toml]>=7.6.1<br/>• pytest>=8.3.2<br/>• pytest-pretty>=1.2.0<br/>• dirty-equals>=0.7.1"]
        
        Lint["[lint] (dependency-groups)<br/>• ruff>=0.7.4<br/>• mypy>=0.910<br/>• annotated-types>=0.7.0<br/>• types-pytz"]
        
        Extra["[extra] (dependency-groups)<br/>Includes dev + lint"]
    end
    
    subgraph "Build System"
        Hatchling["hatchling<br/>Build Backend"]
    end
    
    All --> Phone
    All --> Country
    All --> Semver
    All --> ULID
    All --> Pend
    All --> Cron
    
    Extra --> Dev
    Extra --> Lint
```

**Sources**: [pyproject.toml:42-85]()

### Dependency Group Types

The project uses two dependency systems:

1. **Optional Dependencies** (`[project.optional-dependencies]`): Runtime features users can install
2. **Dependency Groups** (`[dependency-groups]`): Development dependencies managed by uv

This separation ensures:
- End users only install runtime dependencies they need
- Developers get consistent development tooling
- CI can selectively install what each job requires

**Sources**: [pyproject.toml:45-85]()

## Release Process

Releases are fully automated through GitHub Actions:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant CI as GitHub Actions
    participant Check as Version Check
    participant Build as Build Process
    participant PyPI as PyPI Registry
    
    Dev->>Git: Update __init__.py version
    Dev->>Git: git tag v1.2.3
    Dev->>Git: git push --tags
    
    Git->>CI: Trigger release workflow
    CI->>CI: Run lint, test, coverage jobs
    CI->>CI: Run check job (alls-green)
    
    CI->>Check: samuelcolvin/check-python-version@v5
    Check->>Check: Validate GITHUB_REF matches __init__.py
    
    Check-->>CI: Version validated
    CI->>Build: uv build
    Build->>Build: Generate wheel and sdist
    
    Build-->>CI: Build artifacts ready
    CI->>PyPI: pypa/gh-action-pypi-publish
    PyPI->>PyPI: Publish packages (OIDC auth)
    
    PyPI-->>Dev: Package published
```

**Sources**: [.github/workflows/ci.yml:102-129]()

### Release Workflow Steps

1. **Version Update**: Update `__version__` in [pydantic_extra_types/__init__.py]()
2. **Tag Creation**: Create and push a git tag matching the version
3. **CI Validation**: All quality checks must pass (lint, test, coverage, check)
4. **Version Validation**: Action validates tag matches `__init__.py` version
5. **Build**: `uv build` generates wheel and source distribution
6. **Publish**: Trusted publishing (OIDC) uploads to PyPI without manual credentials

The release job only runs when:
- A tag is pushed (format: `refs/tags/*`)
- All quality checks pass (`needs: [check]`)
- The tag matches the package version

**Sources**: [.github/workflows/ci.yml:102-129]()

## Local Testing Workflow

Developers can replicate CI testing locally:

| Scenario | Command | Purpose |
|----------|---------|---------|
| Quick test | `make test` | Run pytest on current Python version |
| Test with coverage | `make testcov` | Run tests, generate coverage report and HTML |
| Multi-version test | `make test-all-python` | Test on Python 3.9-3.13 locally |
| Pre-commit simulation | `pre-commit run --all-files` | Run all pre-commit hooks manually |
| Full CI simulation | `make all` | Run format + lint + testcov |

The `make test-all-python` target creates separate virtual environments for each Python version, runs tests with coverage tracking, then combines and reports the results. This closely mirrors the CI matrix strategy.

**Sources**: [Makefile:32-50]()

## Quality Enforcement Summary

The development workflow enforces quality through multiple layers:

| Layer | Enforcement Point | Tools | Threshold |
|-------|-------------------|-------|-----------|
| Pre-commit | Before each commit | ruff, mypy, standard hooks | Must pass |
| Local Development | On-demand | make targets | 100% coverage |
| CI: Lint | On push/PR | ruff via pre-commit | Must pass |
| CI: Test Matrix | On push/PR | pytest on Python 3.8-3.13 | Must pass |
| CI: Coverage | After tests | coverage.py | ≥85% coverage |
| CI: Check | Branch protection | alls-green gate | All jobs pass |
| Release | On tag push | Version validation, build | All checks + version match |

This multi-layered approach ensures code quality, test coverage, and compatibility across Python versions before any code reaches production.

**Sources**: [.github/workflows/ci.yml:1-129](), [Makefile:1-54](), [.pre-commit-config.yaml:1-34](), [pyproject.toml:93-162]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides technical instructions for setting up a local development environment for contributing to pydantic-extra-types. It covers installation of development dependencies using `uv`, configuration of pre-commit hooks, and usage of quality assurance tools through Make targets.

For information about the CI/CD pipeline and automated testing infrastructure, see [Testing and CI/CD](#10.2). For end-user installation instructions, see [Installation and Setup](#1.1).

---

## Prerequisites

The development environment requires:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.8 - 3.13 | Primary language runtime |
| uv | Latest | Fast Python package and project manager |
| Git | Any recent | Version control and pre-commit hooks |

The project uses `uv` as its primary package manager and development tool. The [Makefile:5-6]() checks for `uv` availability and directs users to installation instructions if not present.

---

## Initial Setup

### Installation Command

The complete development environment setup is automated through a single Make target:

```bash
make install
```

This command executes three sequential operations defined in [Makefile:8-12]():

```mermaid
graph LR
    Start["make install"] --> Check["uv --version check"]
    Check --> Sync["uv sync --frozen<br/>--all-groups<br/>--all-extras"]
    Sync --> PreCommitInstall["uv pip install pre-commit"]
    PreCommitInstall --> HooksInstall["uv run pre-commit install<br/>--install-hooks"]
    HooksInstall --> Complete["Development Environment Ready"]
```

**Sources:** [Makefile:8-12]()

### Setup Process Breakdown

#### Step 1: Dependency Installation

The `uv sync` command installs all dependencies as defined in [pyproject.toml:69-85]():

```mermaid
graph TB
    subgraph "Dependency Groups"
        Dev["dev group<br/>coverage, pytest,<br/>dirty-equals,<br/>pytest-pretty"]
        Lint["lint group<br/>ruff, mypy,<br/>annotated-types,<br/>types-pytz"]
        Extra["extra group<br/>(includes dev + lint)"]
    end
    
    subgraph "Optional Dependencies"
        Phone["phonenumbers extra"]
        Country["pycountry extra"]
        Pendulum["pendulum extra"]
        Semver["semver extra"]
        ULID["python_ulid extra"]
        Cron["cron extra"]
    end
    
    UVSync["uv sync --all-groups<br/>--all-extras"] --> Dev
    UVSync --> Lint
    UVSync --> Extra
    UVSync --> Phone
    UVSync --> Country
    UVSync --> Pendulum
    UVSync --> Semver
    UVSync --> ULID
    UVSync --> Cron
```

**Sources:** [Makefile:10](), [pyproject.toml:69-85](), [pyproject.toml:45-67]()

The `--frozen` flag ensures dependency versions match [uv.lock]() exactly, preventing unexpected version changes during development.

#### Step 2: Pre-commit Installation

Pre-commit hooks are installed as a separate pip package, then configured to run on every commit via [Makefile:11-12]():

- `uv pip install pre-commit`: Installs the pre-commit framework
- `uv run pre-commit install --install-hooks`: Registers hooks with Git and downloads all hook dependencies

**Sources:** [Makefile:11-12]()

---

## Development Dependency Architecture

### Dependency Group Structure

The project defines dependencies in two systems within [pyproject.toml]():

```mermaid
graph TB
    subgraph "PEP 735 Dependency Groups"
        DevGroup["[dependency-groups]<br/>dev: testing tools"]
        LintGroup["[dependency-groups]<br/>lint: code quality tools"]
        ExtraGroup["[dependency-groups]<br/>extra: includes dev + lint"]
    end
    
    subgraph "Optional Dependencies (for runtime)"
        AllExtra["[project.optional-dependencies]<br/>all: all optional runtime deps"]
        Phonenumbers["phonenumbers extra"]
        Pycountry["pycountry extra"]
        PendulumExtra["pendulum extra"]
        OtherExtras["semver, python_ulid, cron extras"]
    end
    
    subgraph "Core Dependencies"
        Core["pydantic>=2.5.2<br/>typing-extensions"]
    end
    
    ExtraGroup -.includes.-> DevGroup
    ExtraGroup -.includes.-> LintGroup
    AllExtra -.includes.-> Phonenumbers
    AllExtra -.includes.-> Pycountry
    AllExtra -.includes.-> PendulumExtra
    AllExtra -.includes.-> OtherExtras
```

**Sources:** [pyproject.toml:42](), [pyproject.toml:45-67](), [pyproject.toml:69-85]()

### Development Dependencies

The `dev` dependency group defined in [pyproject.toml:70-75]() includes:

| Package | Version | Purpose |
|---------|---------|---------|
| `coverage[toml]` | >=7.6.1 | Code coverage measurement with TOML config support |
| `pytest` | >=8.3.2 | Test framework |
| `pytest-pretty` | >=1.2.0 | Enhanced test output formatting |
| `dirty-equals` | >=0.7.1 | Flexible assertion matching for tests |

The `lint` dependency group defined in [pyproject.toml:76-81]() includes:

| Package | Version | Purpose |
|---------|---------|---------|
| `ruff` | >=0.7.4 | Fast Python linter and formatter |
| `mypy` | >=0.910 | Static type checker |
| `annotated-types` | >=0.7.0 | Runtime support for PEP 593 annotations |
| `types-pytz` | >=2024.1.0.20240417 | Type stubs for pytz library |

**Sources:** [pyproject.toml:70-81]()

---

## Quality Tools Configuration

### Ruff Configuration

Ruff serves as both linter and formatter, configured in [pyproject.toml:93-118]():

```mermaid
graph LR
    RuffConfig["[tool.ruff]"] --> LineLength["line-length = 120"]
    RuffConfig --> Target["target-version = py38"]
    RuffConfig --> Lint["[tool.ruff.lint]"]
    RuffConfig --> Format["[tool.ruff.format]"]
    
    Lint --> ExtendSelect["extend-select:<br/>Q, RUF100, C90, UP, I"]
    Lint --> Flake8["flake8-quotes:<br/>inline = single"]
    Lint --> ISort["isort: known-first-party"]
    Lint --> McCabe["mccabe: max-complexity = 14"]
    
    Format --> DocstringFormat["docstring-code-format = true"]
    Format --> QuoteStyle["quote-style = single"]
```

**Sources:** [pyproject.toml:93-118]()

Key configuration elements:

- **Line length**: 120 characters ([pyproject.toml:97]())
- **Target version**: Python 3.8 for maximum compatibility ([pyproject.toml:98]())
- **Quote style**: Single quotes for inline strings ([pyproject.toml:108](), [pyproject.toml:115]())
- **Import sorting**: Recognizes `pydantic_extra_types` and `tests` as first-party modules ([pyproject.toml:109]())
- **Complexity limit**: Maximum McCabe complexity of 14 ([pyproject.toml:110]())

### MyPy Configuration

Type checking is configured in [pyproject.toml:144-146]():

```python
[tool.mypy]
strict = true
plugins = 'pydantic.mypy'
```

The `strict` mode enables all optional checks, ensuring maximum type safety. The Pydantic plugin provides enhanced type checking for Pydantic models.

**Sources:** [pyproject.toml:144-146]()

### Coverage Configuration

Code coverage measurement is configured in [pyproject.toml:120-142]():

```mermaid
graph TB
    CoverageRun["[tool.coverage.run]"] --> Source["source = pydantic_extra_types"]
    CoverageRun --> Branch["branch = true"]
    CoverageRun --> Context["context = $CONTEXT"]
    
    CoverageReport["[tool.coverage.report]"] --> Precision["precision = 2"]
    CoverageReport --> Threshold["fail_under = 100"]
    CoverageReport --> ShowMissing["show_missing = true"]
    CoverageReport --> SkipCovered["skip_covered = true"]
    CoverageReport --> Excludes["exclude_lines:<br/>pragma: no cover,<br/>NotImplementedError,<br/>TYPE_CHECKING,<br/>@overload"]
    
    CoveragePaths["[tool.coverage.paths]"] --> PathMap["Maps different OS paths<br/>to canonical source"]
```

**Sources:** [pyproject.toml:120-142]()

Important settings:

- **Coverage target**: 100% coverage required ([pyproject.toml:134]())
- **Branch coverage**: Enabled to ensure all conditional paths are tested ([pyproject.toml:122]())
- **Excluded lines**: Common patterns like `pragma: no cover`, `TYPE_CHECKING` blocks, and `@overload` decorators ([pyproject.toml:137-142]())

### Pytest Configuration

Test execution is configured in [pyproject.toml:148-156]():

```python
[tool.pytest.ini_options]
filterwarnings = [
    'error',  # Treat warnings as errors
    'ignore:::pkg_resources',  # pycountry compatibility
    'ignore:datetime.datetime.utcfromtimestamp.*:DeprecationWarning',  # pendulum issue
]
```

The `error` filter ensures that any warnings during test execution cause test failures, enforcing strict code quality.

**Sources:** [pyproject.toml:148-156]()

---

## Makefile Task Automation

The [Makefile]() provides convenient targets for common development tasks:

```mermaid
graph TB
    subgraph "Quality Targets"
        Format["make format<br/>ruff format<br/>ruff check --fix"]
        Lint["make lint<br/>ruff format --check<br/>ruff check"]
        Typecheck["make typecheck<br/>mypy pydantic_extra_types"]
    end
    
    subgraph "Testing Targets"
        Test["make test<br/>pytest"]
        Testcov["make testcov<br/>coverage run -m pytest"]
        TestAll["make test-all-python<br/>test on Python 3.9-3.13"]
    end
    
    subgraph "Setup Targets"
        Install["make install<br/>uv sync + pre-commit"]
        Rebuild["make rebuild-lockfiles<br/>uv lock --upgrade"]
    end
    
    All["make all"] --> Format
    All --> Lint
    All --> Testcov
    
    TestAll --> CoverageCombine["coverage combine"]
    TestAll --> CoverageReport["coverage report"]
```

**Sources:** [Makefile:1-54]()

### Core Development Tasks

#### Code Formatting

```bash
make format
```

Executes two commands defined in [Makefile:18-21]():
1. `uv run ruff format`: Automatically formats code
2. `uv run ruff check --fix --fix-only`: Applies safe automatic fixes

**Sources:** [Makefile:18-21]()

#### Linting

```bash
make lint
```

Runs validation checks without modifying files ([Makefile:23-26]()):
1. `uv run ruff format --check`: Verifies code formatting
2. `uv run ruff check`: Runs linting rules

**Sources:** [Makefile:23-26]()

#### Type Checking

```bash
make typecheck
```

Runs MyPy type checker on the source package ([Makefile:28-30]()):

```bash
uv run mypy pydantic_extra_types
```

**Sources:** [Makefile:28-30]()

#### Testing

```bash
make test        # Run tests with current Python
make testcov     # Run tests with coverage report
make test-all-python  # Run tests on Python 3.9-3.13
```

The `test-all-python` target ([Makefile:36-44]()) executes tests across multiple Python versions using separate virtual environments:

```mermaid
graph TB
    TestAll["make test-all-python"] --> Py39["UV_PROJECT_ENVIRONMENT=.venv39<br/>Python 3.9 tests"]
    TestAll --> Py310["UV_PROJECT_ENVIRONMENT=.venv310<br/>Python 3.10 tests"]
    TestAll --> Py311["UV_PROJECT_ENVIRONMENT=.venv311<br/>Python 3.11 tests"]
    TestAll --> Py312["UV_PROJECT_ENVIRONMENT=.venv312<br/>Python 3.12 tests"]
    TestAll --> Py313["UV_PROJECT_ENVIRONMENT=.venv313<br/>Python 3.13 tests"]
    
    Py39 --> Combine["coverage combine"]
    Py310 --> Combine
    Py311 --> Combine
    Py312 --> Combine
    Py313 --> Combine
    
    Combine --> Report["coverage report"]
```

**Sources:** [Makefile:32-50]()

#### Complete Quality Check

```bash
make all
```

Runs the full quality pipeline: format → lint → testcov ([Makefile:52-53]())

**Sources:** [Makefile:52-53]()

---

## Pre-commit Hooks

### Hook Configuration

Pre-commit hooks are defined in [.pre-commit-config.yaml]() and execute automatically on `git commit`:

```mermaid
graph TB
    GitCommit["git commit"] --> PreCommitHooks["Pre-commit Framework"]
    
    subgraph "Standard Hooks"
        PreCommitHooks --> NoBranch["no-commit-to-branch<br/>Prevents direct main commits"]
        PreCommitHooks --> CheckYAML["check-yaml<br/>Validates YAML syntax"]
        PreCommitHooks --> CheckTOML["check-toml<br/>Validates TOML syntax"]
        PreCommitHooks --> EOF["end-of-file-fixer<br/>Ensures newline at EOF"]
        PreCommitHooks --> Trailing["trailing-whitespace<br/>Removes trailing spaces"]
    end
    
    subgraph "Local Hooks via Makefile"
        PreCommitHooks --> FormatHook["make format<br/>Auto-format code"]
        PreCommitHooks --> LintHook["make lint<br/>Check linting"]
        PreCommitHooks --> TypecheckHook["make typecheck<br/>Check types"]
    end
    
    NoBranch --> Pass{All Pass?}
    CheckYAML --> Pass
    CheckTOML --> Pass
    EOF --> Pass
    Trailing --> Pass
    FormatHook --> Pass
    LintHook --> Pass
    TypecheckHook --> Pass
    
    Pass -->|Yes| CommitSuccess["Commit Succeeds"]
    Pass -->|No| CommitBlocked["Commit Blocked"]
```

**Sources:** [.pre-commit-config.yaml:1-34]()

### Standard Hooks

Defined in [.pre-commit-config.yaml:2-9]():

| Hook | Purpose |
|------|---------|
| `no-commit-to-branch` | Prevents direct commits to `main` branch |
| `check-yaml` | Validates YAML file syntax |
| `check-toml` | Validates TOML file syntax (e.g., pyproject.toml) |
| `end-of-file-fixer` | Ensures files end with newline |
| `trailing-whitespace` | Removes trailing whitespace |

**Sources:** [.pre-commit-config.yaml:2-9]()

### Local Hooks

Defined in [.pre-commit-config.yaml:11-33]() as delegations to Makefile targets:

```yaml
- repo: local
  hooks:
    - id: format
      name: Format
      entry: make
      args: [format]
      language: system
      types: [python]
      pass_filenames: false
```

Each hook executes the corresponding Make target:
- **format**: Runs `make format` to auto-format code
- **lint**: Runs `make lint` to check code quality
- **Typecheck**: Runs `make typecheck` to verify types

The `pass_filenames: false` setting means hooks run on the entire codebase, not just staged files.

**Sources:** [.pre-commit-config.yaml:11-33]()

---

## Local Development Workflow

### Typical Development Cycle

```mermaid
graph TB
    Start["Clone Repository"] --> Install["make install"]
    Install --> Branch["Create Feature Branch<br/>git checkout -b feature-name"]
    
    Branch --> Code["Write Code"]
    Code --> LocalTest["make test<br/>Verify functionality"]
    
    LocalTest --> Pass1{Tests Pass?}
    Pass1 -->|No| Debug["Debug Issues"]
    Debug --> Code
    Pass1 -->|Yes| LocalAll["make all<br/>Full quality check"]
    
    LocalAll --> Pass2{All Checks Pass?}
    Pass2 -->|No| Fix["Fix Issues"]
    Fix --> Code
    Pass2 -->|Yes| Commit["git commit"]
    
    Commit --> PreCommit["Pre-commit Hooks Execute"]
    PreCommit --> Pass3{Hooks Pass?}
    Pass3 -->|No| FixHooks["Fix Hook Failures"]
    FixHooks --> Commit
    Pass3 -->|Yes| Push["git push"]
    
    Push --> PR["Create Pull Request"]
    PR --> CI["CI Pipeline Executes"]
```

**Sources:** [Makefile:8-53](), [.pre-commit-config.yaml:1-34]()

### Iterative Development Commands

During active development, use these commands frequently:

1. **Quick test iteration:**
   ```bash
   make test
   ```
   Runs tests without coverage overhead for fast feedback.

2. **Format and fix issues:**
   ```bash
   make format
   ```
   Auto-fixes formatting and safe linting issues.

3. **Pre-commit validation:**
   ```bash
   make all
   ```
   Runs complete quality pipeline before committing.

**Sources:** [Makefile:18-53]()

### Dependency Updates

To update all dependencies to latest compatible versions:

```bash
make rebuild-lockfiles
```

This command ([Makefile:14-16]()) executes:
```bash
uv lock --upgrade
```

This regenerates `uv.lock` with updated dependency versions while respecting constraints in [pyproject.toml]().

**Sources:** [Makefile:14-16]()

---

## Environment Variables and Configuration

### UV Environment Variables

The `test-all-python` target uses `UV_PROJECT_ENVIRONMENT` to isolate Python version environments ([Makefile:38-42]()):

```bash
UV_PROJECT_ENVIRONMENT=.venv39 uv run --python 3.9 coverage run -p -m pytest
UV_PROJECT_ENVIRONMENT=.venv310 uv run --python 3.10 coverage run -p -m pytest
```

This creates separate virtual environments per Python version, preventing version conflicts.

**Sources:** [Makefile:38-42]()

### Coverage Context

The coverage configuration uses a `CONTEXT` environment variable ([pyproject.toml:123]()) to track which environment produced coverage data:

```toml
[tool.coverage.run]
context = '${CONTEXT}'
```

This enables combining coverage from multiple test runs (e.g., different Python versions or platforms).

**Sources:** [pyproject.toml:123]()

---

## Troubleshooting

### Common Setup Issues

**Issue: `uv: command not found`**

Solution: Install uv following instructions at https://docs.astral.sh/uv/getting-started/installation/ (referenced in [Makefile:6]())

**Issue: Pre-commit hooks fail on commit**

Solution: Run `make all` before committing to catch issues early. Pre-commit hooks mirror CI checks.

**Issue: Coverage below 100%**

Solution: Add tests for uncovered code paths or add legitimate exclusions to [pyproject.toml:137-142](). The project enforces 100% coverage ([pyproject.toml:134]()).

**Issue: Type checking fails**

Solution: Review MyPy errors carefully. The project uses strict mode ([pyproject.toml:145]()), requiring all types to be properly annotated.

**Sources:** [Makefile:6](), [pyproject.toml:134](), [pyproject.toml:137-142](), [pyproject.toml:145]()

---

## Development Environment Architecture Summary

The complete development environment integrates multiple tools through a unified interface:

```mermaid
graph TB
    subgraph "Developer Interface"
        Makefile["Makefile<br/>Task Automation"]
        PreCommit["pre-commit<br/>Git Hooks"]
    end
    
    subgraph "Package Manager"
        UV["uv<br/>Dependency Management"]
        UVLock["uv.lock<br/>Version Lock File"]
    end
    
    subgraph "Configuration"
        PyProject["pyproject.toml<br/>Central Configuration"]
        PreCommitYAML[".pre-commit-config.yaml<br/>Hook Configuration"]
    end
    
    subgraph "Quality Tools"
        Ruff["ruff<br/>Linting + Formatting"]
        MyPy["mypy<br/>Type Checking"]
        Pytest["pytest<br/>Test Execution"]
        Coverage["coverage<br/>Code Coverage"]
    end
    
    Makefile --> UV
    PreCommit --> Makefile
    
    UV --> UVLock
    UV --> PyProject
    
    PyProject --> Ruff
    PyProject --> MyPy
    PyProject --> Pytest
    PyProject --> Coverage
    
    PreCommitYAML --> PreCommit
    
    Makefile --> Ruff
    Makefile --> MyPy
    Makefile --> Pytest
    Makefile --> Coverage
```

**Sources:** [Makefile:1-54](), [pyproject.toml:1-162](), [.pre-commit-config.yaml:1-34]()

This architecture provides a consistent development experience where all quality checks are accessible through simple Make targets, automatically enforced via pre-commit hooks, and replicated in CI/CD (see [Testing and CI/CD](#10.2)).

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [tests/test_json_schema.py](tests/test_json_schema.py)

</details>



## Purpose and Scope

This document describes the testing infrastructure, continuous integration pipeline, and release process for the pydantic-extra-types package. It covers the test framework configuration, local development workflows, GitHub Actions CI/CD jobs, coverage enforcement, and the automated release pipeline to PyPI.

For information about setting up the local development environment, see [Development Environment Setup](#10.1). For architectural patterns and how types are implemented, see [Architecture and Design Patterns](#11).

## Testing Infrastructure

### Test Framework and Tools

The package uses the following testing tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `pytest` | Test framework and runner | [pyproject.toml:84-89]() |
| `coverage` | Code coverage measurement | [pyproject.toml:91-96]() |
| `dirty-equals` | Flexible assertion helpers | Test dependency |
| `pytest-pretty` | Enhanced test output formatting | Test dependency |

The pytest configuration enforces strict quality standards:

```toml
[tool.pytest.ini_options]
testpaths = "tests"
filterwarnings = ["error"]
```

**Sources:** [pyproject.toml:84-89](), [.github/workflows/ci.yml:60-62]()

### Test Organization

Tests are organized by functionality in the `tests/` directory. The test suite includes:

- **Type-specific tests**: Individual files testing each custom type (e.g., `test_phone_numbers.py`, `test_color.py`, `test_isbn.py`)
- **JSON schema tests**: [tests/test_json_schema.py:1-557]() validates that all types generate correct JSON schemas for OpenAPI integration
- **Validator tests**: Tests for configurable validators like `PhoneNumberValidator`
- **Integration tests**: Tests validating types within Pydantic `BaseModel` instances

The JSON schema test suite uses parametrized testing to validate 30+ type schemas in a single test function [tests/test_json_schema.py:60-556]().

**Sources:** [tests/test_json_schema.py:1-557](), [.github/workflows/ci.yml:60]()

### Coverage Requirements

The project enforces an **85% minimum coverage threshold** [.github/workflows/ci.yml:89]():

```yaml
- run: uv run --frozen coverage report --fail-under 85
```

Coverage configuration includes:

```toml
[tool.coverage.run]
source = ['pydantic_extra_types']
branch = true

[tool.coverage.report]
precision = 2
exclude_lines = [
    'pragma: no cover',
    'raise NotImplementedError',
    'if TYPE_CHECKING:',
    '@overload',
]
```

The CI pipeline combines coverage from all Python versions and fails if the threshold is not met.

**Sources:** [.github/workflows/ci.yml:71-89](), [pyproject.toml:91-96]()

## Local Development Testing

### Running Tests Locally

The `Makefile` provides convenient targets for running tests:

| Make Target | Command | Description |
|-------------|---------|-------------|
| `make test` | `uv run pytest` | Run full test suite once |
| `make testcov` | `uv run coverage run -m pytest` | Run tests with coverage reporting |
| `make test-all-python` | Matrix execution across Python 3.9-3.13 | Run tests on all supported Python versions |

The `test-all-python` target creates separate virtual environments for each Python version and combines coverage results [Makefile:36-44]():

```makefile
test-all-python:
	UV_PROJECT_ENVIRONMENT=.venv39 uv run --python 3.9 coverage run -p -m pytest
	UV_PROJECT_ENVIRONMENT=.venv310 uv run --python 3.10 coverage run -p -m pytest
	UV_PROJECT_ENVIRONMENT=.venv311 uv run --python 3.11 coverage run -p -m pytest
	UV_PROJECT_ENVIRONMENT=.venv312 uv run --python 3.12 coverage run -p -m pytest
	UV_PROJECT_ENVIRONMENT=.venv313 uv run --python 3.13 coverage run -p -m pytest
	@uv run coverage combine
	@uv run coverage report
```

**Sources:** [Makefile:32-50]()

### Pre-commit Hooks

Pre-commit hooks run automatically before each commit [.pre-commit-config.yaml:1-33](). The hooks execute:

1. **Standard checks**: YAML/TOML validation, file formatting, no direct commits to `main` [.pre-commit-config.yaml:2-9]()
2. **Format check**: `make format` - runs `ruff format` and `ruff check --fix` [.pre-commit-config.yaml:13-19]()
3. **Lint check**: `make lint` - runs `ruff format --check` and `ruff check` [.pre-commit-config.yaml:20-26]()
4. **Type check**: `make typecheck` - runs `mypy` on `pydantic_extra_types` [.pre-commit-config.yaml:27-33]()

Install hooks with: `uv run pre-commit install --install-hooks` [Makefile:12]()

**Sources:** [.pre-commit-config.yaml:1-33](), [Makefile:8-12]()

## CI/CD Pipeline Architecture

### CI/CD Workflow Overview

The GitHub Actions workflow [.github/workflows/ci.yml:1-129]() implements a multi-stage pipeline with strict quality gates.

```mermaid
graph TD
    PR["Pull Request / Push"]
    
    subgraph "Parallel Quality Checks"
        Lint["Lint Job<br/>ubuntu-latest<br/>Python 3.12"]
        Test38["Test Job<br/>Python 3.8"]
        Test39["Test Job<br/>Python 3.9"]
        Test310["Test Job<br/>Python 3.10"]
        Test311["Test Job<br/>Python 3.11"]
        Test312["Test Job<br/>Python 3.12"]
        Test313["Test Job<br/>Python 3.13"]
    end
    
    Coverage["Coverage Job<br/>Combines all test results<br/>Enforces 85% threshold"]
    
    Check["Check Job<br/>alls-green gate<br/>Required for merge"]
    
    Release["Release Job<br/>On tag push only<br/>Publishes to PyPI"]
    
    PR --> Lint
    PR --> Test38
    PR --> Test39
    PR --> Test310
    PR --> Test311
    PR --> Test312
    PR --> Test313
    
    Test38 --> Coverage
    Test39 --> Coverage
    Test310 --> Coverage
    Test311 --> Coverage
    Test312 --> Coverage
    Test313 --> Coverage
    
    Lint --> Check
    Coverage --> Check
    
    Check -->|"Tag push"| Release
```

**Diagram: GitHub Actions CI/CD Pipeline Structure**

The pipeline uses job dependencies (`needs:`) to enforce execution order and a final gate-keeper (`check` job) that must pass before merging [.github/workflows/ci.yml:92-100]().

**Sources:** [.github/workflows/ci.yml:1-129]()

### Lint Job Details

The `lint` job runs code quality checks [.github/workflows/ci.yml:15-33]():

```yaml
lint:
  runs-on: ubuntu-latest
  steps:
    - uses: actions/checkout@v5
    - uses: astral-sh/setup-uv@v6
      with:
        enable-cache: true
    - name: Install dependencies
      run: uv sync --python 3.12 --group lint --all-extras
    - uses: pre-commit/action@v3.0.1
      with:
        extra_args: --all-files --verbose
      env:
        SKIP: no-commit-to-branch
```

The job:
1. Installs Python 3.12 with `uv`
2. Installs lint dependencies (`--group lint`) and all optional extras
3. Runs all pre-commit hooks except `no-commit-to-branch` [.github/workflows/ci.yml:33]()
4. Enables caching for faster subsequent runs [.github/workflows/ci.yml:24]()

**Sources:** [.github/workflows/ci.yml:15-33]()

### Test Job Matrix

The `test` job executes in parallel across 6 Python versions [.github/workflows/ci.yml:35-69]():

```yaml
test:
  name: test py${{ matrix.python-version }}
  runs-on: ubuntu-latest
  strategy:
    fail-fast: false
    matrix:
      python-version: ['3.8', '3.9', '3.10', '3.11', '3.12', '3.13']
  env:
    UV_PYTHON: ${{ matrix.python-version }}
```

Each matrix job:
1. Checks out the repository
2. Installs the specified Python version via `uv`
3. Installs all optional dependencies (`--extra all`) [.github/workflows/ci.yml:55]()
4. Runs tests with coverage: `uv run --frozen coverage run -m pytest` [.github/workflows/ci.yml:60]()
5. Generates a version-specific coverage file [.github/workflows/ci.yml:62]()
6. Uploads coverage as an artifact [.github/workflows/ci.yml:64-69]()

The `fail-fast: false` strategy ensures all Python versions complete testing even if one fails [.github/workflows/ci.yml:40]().

**Sources:** [.github/workflows/ci.yml:35-69]()

### Coverage Job

The `coverage` job aggregates results from all test matrix jobs [.github/workflows/ci.yml:71-89]():

```yaml
coverage:
  runs-on: ubuntu-latest
  needs: [test]
  steps:
    - uses: actions/checkout@v5
    - uses: astral-sh/setup-uv@v6
      with:
        enable-cache: true
    - name: get coverage files
      uses: actions/download-artifact@v5
      with:
        merge-multiple: true
        path: coverage
    - run: uv run --frozen coverage combine coverage
    - run: uv run --frozen coverage report --fail-under 85
```

The job:
1. Downloads all coverage artifacts from the 6 test jobs [.github/workflows/ci.yml:81-85]()
2. Merges coverage data: `coverage combine coverage` [.github/workflows/ci.yml:87]()
3. Enforces the 85% threshold with `--fail-under 85` [.github/workflows/ci.yml:89]()

**Sources:** [.github/workflows/ci.yml:71-89]()

### Check Job (Gate Keeper)

The `check` job serves as the final quality gate for branch protection [.github/workflows/ci.yml:91-100]():

```yaml
check:
  if: always()
  needs: [lint, test, coverage]
  runs-on: ubuntu-latest
  steps:
    - name: Decide whether the needed jobs succeeded or failed
      uses: re-actors/alls-green@release/v1
      with:
        jobs: ${{ toJSON(needs) }}
```

This job:
- Runs `if: always()` even if previous jobs fail [.github/workflows/ci.yml:93]()
- Depends on `lint`, `test`, and `coverage` jobs [.github/workflows/ci.yml:94]()
- Uses `alls-green` action to evaluate all dependencies [.github/workflows/ci.yml:98]()
- Provides a single status check for branch protection rules

The `alls-green` action ensures all required jobs succeeded, making it suitable for GitHub's branch protection requirements.

**Sources:** [.github/workflows/ci.yml:91-100]()

## Release Process

### Release Pipeline Workflow

```mermaid
graph LR
    TagPush["Git Tag Push<br/>refs/tags/*"]
    
    Check["Check Job<br/>Gate Keeper"]
    
    subgraph "Release Job Environment"
        VersionCheck["Version Validation<br/>check-python-version@v5"]
        Build["Build Packages<br/>uv build"]
        Publish["Publish to PyPI<br/>gh-action-pypi-publish@release/v1"]
    end
    
    PyPI["PyPI Registry<br/>pydantic-extra-types"]
    
    TagPush --> Check
    Check -->|"success()"| VersionCheck
    VersionCheck --> Build
    Build --> Publish
    Publish --> PyPI
```

**Diagram: Release Pipeline Flow**

**Sources:** [.github/workflows/ci.yml:102-129]()

### Release Job Configuration

The `release` job only runs when a git tag is pushed [.github/workflows/ci.yml:102-129]():

```yaml
release:
  needs: [check]
  if: "success() && startsWith(github.ref, 'refs/tags/')"
  runs-on: ubuntu-latest
  environment: release
  permissions:
    id-token: write
```

Key aspects:
- **Conditional execution**: Only runs on tag pushes to `refs/tags/*` [.github/workflows/ci.yml:104]()
- **Depends on check**: Requires all quality gates to pass [.github/workflows/ci.yml:103]()
- **GitHub Environment**: Uses `release` environment for deployment protection [.github/workflows/ci.yml:106]()
- **OIDC Publishing**: Uses `id-token: write` permission for trusted publishing [.github/workflows/ci.yml:108-109]()

**Sources:** [.github/workflows/ci.yml:102-109]()

### Version Validation

Before building, the workflow validates that the git tag matches the package version [.github/workflows/ci.yml:118-121]():

```yaml
- name: check GITHUB_REF matches package version
  uses: samuelcolvin/check-python-version@v5
  with:
    version_file_path: pydantic_extra_types/__init__.py
```

This step:
- Reads the version from [pydantic_extra_types/__init__.py]()
- Compares it against the git tag (e.g., `v1.2.3`)
- Fails if versions don't match, preventing accidental releases

**Sources:** [.github/workflows/ci.yml:118-121]()

### Package Building and Publishing

After version validation, the workflow builds and publishes [.github/workflows/ci.yml:123-128]():

```yaml
- run: uv build

- name: Publish to PyPI
  uses: pypa/gh-action-pypi-publish@release/v1
  with:
    skip-existing: true
```

The build process:
1. **Build**: `uv build` creates wheel and source distributions using `hatchling` backend
2. **Publish**: Uses PyPI's trusted publishing with OIDC (no API tokens required)
3. **Skip existing**: `skip-existing: true` prevents errors if version already published [.github/workflows/ci.yml:128]()

**Sources:** [.github/workflows/ci.yml:123-128]()

## Testing Infrastructure Details

### Test Execution Flow

```mermaid
graph TB
    Developer["Developer<br/>Local Machine"]
    
    subgraph "Local Execution Paths"
        MakeTest["make test"]
        MakeTestcov["make testcov"]
        MakeTestAll["make test-all-python"]
        PreCommit["pre-commit hooks"]
    end
    
    subgraph "Test Tools"
        Pytest["pytest<br/>Test runner"]
        Coverage["coverage[toml]<br/>Coverage measurement"]
        UV["uv<br/>Package manager"]
    end
    
    subgraph "Test Suite"
        TypeTests["Type-specific tests<br/>test_phone_numbers.py<br/>test_color.py<br/>test_isbn.py<br/>etc."]
        JSONTests["JSON schema tests<br/>test_json_schema.py<br/>30+ parametrized cases"]
        ValidatorTests["Validator tests<br/>test_phone_numbers_validator.py"]
    end
    
    CoverageReport["Coverage Report<br/>HTML + Terminal<br/>85% threshold"]
    
    Developer --> MakeTest
    Developer --> MakeTestcov
    Developer --> MakeTestAll
    Developer --> PreCommit
    
    MakeTest --> UV
    MakeTestcov --> UV
    MakeTestAll --> UV
    PreCommit --> UV
    
    UV --> Pytest
    UV --> Coverage
    
    Pytest --> TypeTests
    Pytest --> JSONTests
    Pytest --> ValidatorTests
    
    Coverage --> TypeTests
    Coverage --> JSONTests
    Coverage --> ValidatorTests
    
    Coverage --> CoverageReport
```

**Diagram: Local Testing Infrastructure**

**Sources:** [Makefile:32-50](), [tests/test_json_schema.py:1-557]()

### Coverage Configuration

The coverage tool tracks both line and branch coverage [pyproject.toml:91-96]():

```toml
[tool.coverage.run]
source = ['pydantic_extra_types']
branch = true

[tool.coverage.report]
precision = 2
exclude_lines = [
    'pragma: no cover',
    'raise NotImplementedError',
    'if TYPE_CHECKING:',
    '@overload',
]
```

Excluded lines:
- `pragma: no cover` - Explicit coverage exclusions
- `raise NotImplementedError` - Abstract method stubs
- `if TYPE_CHECKING:` - Type-checking-only imports
- `@overload` - Type stub definitions

**Sources:** [pyproject.toml:91-96]()

## Quality Metrics Summary

| Metric | Requirement | Enforcement Point |
|--------|-------------|-------------------|
| Code Coverage | ≥ 85% | CI Coverage Job [.github/workflows/ci.yml:89]() |
| Python Versions | 3.8 - 3.13 | CI Test Matrix [.github/workflows/ci.yml:42]() |
| Linting | ruff format + check | CI Lint Job [.github/workflows/ci.yml:15-33]() |
| Type Checking | mypy validation | Pre-commit + CI [.pre-commit-config.yaml:27-33]() |
| Branch Protection | All jobs must pass | Check Job [.github/workflows/ci.yml:92-100]() |

**Sources:** [.github/workflows/ci.yml:1-129](), [.pre-commit-config.yaml:1-33]()

---

# Page: Architecture and Design Patterns

# Architecture and Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [pydantic_extra_types/__init__.py](pydantic_extra_types/__init__.py)
- [pydantic_extra_types/color.py](pydantic_extra_types/color.py)
- [pydantic_extra_types/phone_numbers.py](pydantic_extra_types/phone_numbers.py)
- [tests/test_types_color.py](tests/test_types_color.py)

</details>



## Purpose and Scope

This document describes the high-level architectural principles and design patterns used throughout the `pydantic-extra-types` package. It covers the overall system structure, separation of concerns, common patterns for type validation, and how custom types integrate with Pydantic's validation framework.

For specific implementation details of Pydantic integration hooks, see [Pydantic Integration Patterns](#11.1). For information about the modular dependency system, see [Dependency Management Strategy](#11.2).

## Architectural Overview

The `pydantic-extra-types` package follows a **modular, plugin-based architecture** where each type is self-contained and depends only on Pydantic core plus its specific external library. The architecture emphasizes:

- **Separation of concerns**: Domain validation logic is separated from Pydantic integration
- **Optional dependencies**: Types requiring external libraries are isolated with clear import boundaries
- **Flat module structure**: Each type category lives in its own module file
- **Zero central registry**: Types are exposed directly through package imports without a central registration system

### High-Level Structure

```mermaid
graph TB
    subgraph "Package Root"
        Init["__init__.py<br/>Version Only"]
    end
    
    subgraph "Type Modules (Self-Contained)"
        PhoneModule["phone_numbers.py<br/>PhoneNumber<br/>PhoneNumberValidator"]
        ColorModule["color.py<br/>Color<br/>RGBA"]
        CoordinateModule["coordinate.py<br/>Latitude, Longitude<br/>Coordinate"]
        PaymentModule["payment_card_number.py<br/>PaymentCardNumber"]
        PendulumModule["pendulum_dt.py<br/>DateTime, Date<br/>Duration"]
        CountryModule["country.py<br/>CountryAlpha2<br/>CountryAlpha3"]
        OtherModules["isbn.py, ulid.py<br/>mac_address.py, etc."]
    end
    
    subgraph "External Dependencies"
        Pydantic["pydantic<br/>Core Framework"]
        PydanticCore["pydantic_core<br/>core_schema<br/>PydanticCustomError"]
        DomainLibs["phonenumbers<br/>pendulum<br/>pycountry<br/>etc."]
    end
    
    Init -.->|"No imports"| PhoneModule
    Init -.->|"No imports"| ColorModule
    
    PhoneModule --> Pydantic
    PhoneModule --> PydanticCore
    PhoneModule --> DomainLibs
    
    ColorModule --> Pydantic
    ColorModule --> PydanticCore
    
    CoordinateModule --> Pydantic
    CoordinateModule --> PydanticCore
    
    PaymentModule --> Pydantic
    PaymentModule --> PydanticCore
    
    PendulumModule --> Pydantic
    PendulumModule --> PydanticCore
    PendulumModule --> DomainLibs
    
    CountryModule --> Pydantic
    CountryModule --> PydanticCore
    CountryModule --> DomainLibs
```

**Sources**: [pydantic_extra_types/__init__.py:1-2](), [pydantic_extra_types/phone_numbers.py:1-26](), [pydantic_extra_types/color.py:1-21]()

## Core Design Patterns

### 1. Type Wrapper Pattern

Each custom type acts as a **wrapper** around either a primitive type (typically `str`) or a domain-specific object. The wrapper provides Pydantic integration while delegating validation to specialized logic.

**Pattern Structure:**
- Inherit from base type (`str`, `int`, or custom class)
- Implement `__get_pydantic_core_schema__` for validation
- Implement `__get_pydantic_json_schema__` for schema generation
- Provide class-level configuration through class variables or dataclass fields

```mermaid
graph LR
    subgraph "Type Wrapper Pattern"
        UserInput["User Input<br/>str, int, tuple, etc."]
        Wrapper["Type Wrapper<br/>e.g., PhoneNumber(str)"]
        Validator["_validate()<br/>Domain Logic"]
        ExternalLib["External Library<br/>phonenumbers.parse()"]
        Output["Validated Value<br/>Formatted String"]
    end
    
    UserInput -->|"During model validation"| Wrapper
    Wrapper -->|"Calls"| Validator
    Validator -->|"Delegates to"| ExternalLib
    ExternalLib -->|"Returns validated"| Validator
    Validator -->|"Formats and returns"| Output
```

**Example Implementation:**

[pydantic_extra_types/phone_numbers.py:28-114]() demonstrates this pattern:
- `PhoneNumber` inherits from `str`
- `default_region_code`, `supported_regions`, `phone_format` provide configuration
- `__get_pydantic_core_schema__` returns validation schema
- `_validate` method delegates to `phonenumbers` library

**Sources**: [pydantic_extra_types/phone_numbers.py:28-138](), [pydantic_extra_types/color.py:66-236]()

### 2. Dual-Interface Pattern

Many types provide **two interfaces** for different use cases:
1. **Class-based interface**: Subclass the type to configure defaults
2. **Annotation-based interface**: Use `Annotated` with a validator dataclass

```mermaid
graph TB
    subgraph "Class-Based Interface"
        BaseType["PhoneNumber"]
        Subclass["class USPhone(PhoneNumber):<br/>default_region_code = 'US'<br/>supported_regions = ['US']"]
        Usage1["phone: USPhone"]
    end
    
    subgraph "Annotation-Based Interface"
        Validator["@dataclass<br/>PhoneNumberValidator<br/>default_region: str<br/>supported_regions: list"]
        Annotated["Annotated[str,<br/>PhoneNumberValidator(default_region='US')]"]
        Usage2["phone: MyNumberType"]
    end
    
    BaseType -->|"Subclass"| Subclass
    Subclass -->|"Used in"| Usage1
    
    Validator -->|"Applied via"| Annotated
    Annotated -->|"Type alias"| Usage2
    
    style BaseType fill:#f9f9f9
    style Validator fill:#f9f9f9
```

**Example:**

[pydantic_extra_types/phone_numbers.py:54-68]() shows class-based configuration:
```python
class USPhone(PhoneNumber):
    default_region_code = 'US'
    supported_regions = ['US']
    phone_format = 'NATIONAL'
```

[pydantic_extra_types/phone_numbers.py:140-243]() shows annotation-based with `PhoneNumberValidator`:
```python
USNumberType = Annotated[
    Union[str, phonenumbers.PhoneNumber], 
    PhoneNumberValidator(supported_regions=['US'], default_region='US')
]
```

**Sources**: [pydantic_extra_types/phone_numbers.py:28-243]()

### 3. Internal Representation Pattern

Complex types use an **internal representation class** to separate parsing logic from the public API. This follows the **Bridge pattern** to decouple abstraction from implementation.

```mermaid
graph TB
    subgraph "Public API Layer"
        Color["Color<br/>Public API<br/>as_hex(), as_rgb()<br/>as_named()"]
    end
    
    subgraph "Internal Representation Layer"
        RGBA["RGBA<br/>Internal Representation<br/>r, g, b, alpha<br/>_tuple"]
    end
    
    subgraph "Parsing Layer"
        ParseStr["parse_str()<br/>Handles strings"]
        ParseTuple["parse_tuple()<br/>Handles tuples"]
        ParseHex["Regex patterns<br/>r_hex_short<br/>r_hex_long"]
        ParseRGB["Regex patterns<br/>r_rgb<br/>r_rgb_v4_style"]
        ParseHSL["parse_hsl()<br/>HSL conversion"]
    end
    
    Color -->|"Contains"| RGBA
    
    ParseStr --> RGBA
    ParseTuple --> RGBA
    
    ParseStr --> ParseHex
    ParseStr --> ParseRGB
    ParseStr --> ParseHSL
```

**Example:**

[pydantic_extra_types/color.py:27-42]() defines the `RGBA` internal representation:
```python
class RGBA:
    __slots__ = 'r', 'g', 'b', 'alpha', '_tuple'
```

[pydantic_extra_types/color.py:66-89]() shows how `Color` uses `RGBA`:
- Constructor dispatches to `parse_tuple` or `parse_str`
- Results stored in `_rgba` field
- Public methods (`as_hex`, `as_rgb`, etc.) read from `_rgba`

**Sources**: [pydantic_extra_types/color.py:27-315]()

### 4. Validation Schema Builder Pattern

Types construct their validation schemas using **pydantic_core.core_schema** builder functions. This follows the **Builder pattern** to create complex schema configurations.

| Schema Type | Use Case | Example |
|-------------|----------|---------|
| `str_schema()` | Base string validation | Most string-based types |
| `with_info_after_validator_function` | Validator needs ValidationInfo | PhoneNumber |
| `no_info_before_validator_function` | Validator doesn't need info | PhoneNumberValidator |
| `with_info_plain_validator_function` | Custom validation and serialization | Color |
| `union_schema()` | Multiple input formats | Types accepting multiple formats |

```mermaid
graph LR
    subgraph "Schema Construction"
        GetSchema["__get_pydantic_core_schema__<br/>(source, handler)"]
        BaseSchema["core_schema.str_schema()"]
        Wrapper["core_schema.<br/>with_info_after_validator_function"]
        Validator["cls._validate"]
        FinalSchema["CoreSchema<br/>Object"]
    end
    
    GetSchema -->|"1. Create base"| BaseSchema
    GetSchema -->|"2. Wrap with validator"| Wrapper
    Wrapper -->|"3. Reference"| Validator
    Wrapper -->|"Returns"| FinalSchema
```

**Example:**

[pydantic_extra_types/phone_numbers.py:109-114]() shows schema construction:
```python
@classmethod
def __get_pydantic_core_schema__(cls, source, handler):
    return core_schema.with_info_after_validator_function(
        cls._validate,
        core_schema.str_schema(),
    )
```

**Sources**: [pydantic_extra_types/phone_numbers.py:109-234](), [pydantic_extra_types/color.py:214-219]()

### 5. Error Generation Pattern

All validation errors use `PydanticCustomError` with consistent error types and contextual information. This ensures errors integrate properly with Pydantic's error handling system.

**Error Pattern:**
```python
raise PydanticCustomError(
    'error_type',  # Consistent error type string
    'error message with {context}',  # Message template
    {'context': value}  # Context dictionary (optional)
)
```

**Common Error Types:**

| Error Type | Domain | Example Usage |
|------------|--------|---------------|
| `value_error` | Generic validation | Phone number parsing failures |
| `color_error` | Color validation | Invalid color format |
| `coordinate_error` | Geographic | Latitude/longitude bounds |
| `payment_card_error` | Financial | Invalid card number |

```mermaid
graph TB
    Validator["Validation Function<br/>_validate()"]
    ExternalLib["External Library<br/>phonenumbers.parse()"]
    LibException["Library Exception<br/>NumberParseException"]
    CustomError["PydanticCustomError<br/>type='value_error'<br/>msg='...'"]
    PydanticEngine["Pydantic<br/>Validation Engine"]
    ValidationError["ValidationError<br/>with location context"]
    
    Validator -->|"Calls"| ExternalLib
    ExternalLib -.->|"Raises"| LibException
    Validator -->|"Catches and converts"| CustomError
    CustomError -->|"Propagates to"| PydanticEngine
    PydanticEngine -->|"Wraps in"| ValidationError
```

**Example:**

[pydantic_extra_types/phone_numbers.py:117-130]() demonstrates error handling:
```python
try:
    parsed_number = phonenumbers.parse(phone_number, cls.default_region_code)
except phonenumbers.phonenumberutil.NumberParseException as exc:
    raise PydanticCustomError('value_error', 'value is not a valid phone number') from exc

if not phonenumbers.is_valid_number(parsed_number):
    raise PydanticCustomError('value_error', 'value is not a valid phone number')
```

**Sources**: [pydantic_extra_types/phone_numbers.py:117-130](), [pydantic_extra_types/color.py:82-85](), [pydantic_extra_types/color.py:311-314]()

## Integration Architecture

### Validation Flow

The validation flow follows a consistent pattern across all types:

```mermaid
sequenceDiagram
    participant User
    participant Model as "BaseModel"
    participant PydanticCore as "Pydantic Core<br/>Validation Engine"
    participant Schema as "CoreSchema"
    participant CustomType as "Custom Type<br/>e.g., PhoneNumber"
    participant Validator as "_validate()<br/>method"
    participant ExternalLib as "External Library<br/>e.g., phonenumbers"
    
    User->>Model: Create instance with data
    Model->>PydanticCore: Validate fields
    PydanticCore->>Schema: Get validation schema
    Schema->>CustomType: __get_pydantic_core_schema__()
    CustomType-->>Schema: Return CoreSchema with validator
    Schema-->>PydanticCore: CoreSchema object
    PydanticCore->>Validator: Call validation function
    Validator->>ExternalLib: Parse/validate using domain logic
    ExternalLib-->>Validator: Return validated value
    Validator->>Validator: Format output
    Validator-->>PydanticCore: Return formatted string
    PydanticCore-->>Model: Validated field value
    Model-->>User: Model instance
```

**Sources**: [pydantic_extra_types/phone_numbers.py:109-131]()

### JSON Schema Generation Flow

Schema generation is decoupled from validation, allowing types to provide rich OpenAPI/JSON Schema metadata:

```mermaid
graph LR
    subgraph "Schema Generation"
        Request["model_json_schema()<br/>Request"]
        SchemaGen["Pydantic<br/>Schema Generator"]
        CustomHook["__get_pydantic_json_schema__<br/>Hook"]
        BaseSchema["handler(schema)<br/>Base JSON Schema"]
        Enhance["Update with<br/>format, pattern, etc."]
        FinalSchema["JSON Schema<br/>with metadata"]
    end
    
    Request --> SchemaGen
    SchemaGen --> CustomHook
    CustomHook --> BaseSchema
    BaseSchema --> Enhance
    Enhance --> FinalSchema
```

**Example:**

[pydantic_extra_types/phone_numbers.py:102-107]() adds format metadata:
```python
@classmethod
def __get_pydantic_json_schema__(cls, schema, handler):
    json_schema = handler(schema)
    json_schema.update({'format': 'phone'})
    return json_schema
```

[pydantic_extra_types/color.py:91-96]() adds color format:
```python
@classmethod
def __get_pydantic_json_schema__(cls, core_schema, handler):
    field_schema = {}
    field_schema.update(type='string', format='color')
    return field_schema
```

**Sources**: [pydantic_extra_types/phone_numbers.py:102-107](), [pydantic_extra_types/color.py:91-96]()

## Extension and Customization Patterns

### Configuration Through Inheritance

Types can be customized by subclassing and overriding class variables:

| Configuration Point | Type | Purpose |
|--------------------|------|---------|
| `default_region_code` | `ClassVar[str \| None]` | Default region for phone parsing |
| `supported_regions` | `list[str]` | Restrict to specific regions |
| `phone_format` | `str` | Output format (RFC3966, E164, etc.) |

**Example from tests:**

[pydantic_extra_types/phone_numbers.py:58-67]() demonstrates:
```python
class USPhone(PhoneNumber):
    default_region_code = 'US'
    supported_regions = ['US']
    phone_format = 'NATIONAL'
```

### Configuration Through Validators

Dataclass validators provide fine-grained configuration without subclassing:

```mermaid
graph TB
    subgraph "Validator Configuration"
        Dataclass["@dataclass(frozen=True)<br/>PhoneNumberValidator"]
        Fields["default_region: str<br/>number_format: str<br/>supported_regions: list"]
        PostInit["__post_init__()<br/>Validate configuration"]
        Schema["__get_pydantic_core_schema__()<br/>Build with partial()"]
    end
    
    subgraph "Usage"
        TypeAlias["USNumberType = Annotated[<br/>str, PhoneNumberValidator(...)]"]
        Model["class Model(BaseModel):<br/>phone: USNumberType"]
    end
    
    Dataclass --> Fields
    Fields --> PostInit
    PostInit --> Schema
    Schema -.->|"Used by"| TypeAlias
    TypeAlias --> Model
```

[pydantic_extra_types/phone_numbers.py:140-192]() shows validator configuration:
- Frozen dataclass ensures immutability
- `__post_init__` validates configuration at creation time
- `__get_pydantic_core_schema__` uses `functools.partial` to bind configuration

**Sources**: [pydantic_extra_types/phone_numbers.py:140-243]()

## Serialization Architecture

### Serialization Strategy Pattern

Types control their serialization through the `serialization` parameter in core schemas:

```mermaid
graph LR
    subgraph "Serialization Strategies"
        Default["Default<br/>Use validated value as-is"]
        ToString["to_string_ser_schema()<br/>Convert to string"]
        ToJSON["to_jsonable_python_ser_schema()<br/>Convert to JSON-safe type"]
        Custom["plain_serializer_function_ser_schema()<br/>Custom serialization"]
    end
    
    subgraph "Examples"
        Phone["PhoneNumber<br/>Uses default (str)"]
        Color["Color<br/>Uses to_string_ser_schema()"]
        ULID["ULID<br/>Uses custom serializer"]
    end
    
    Default -.->|"No conversion"| Phone
    ToString -.->|"Always serialize as str"| Color
    Custom -.->|"Custom logic"| ULID
```

[pydantic_extra_types/color.py:217-219]() shows string serialization:
```python
return core_schema.with_info_plain_validator_function(
    cls._validate, 
    serialization=core_schema.to_string_ser_schema()
)
```

**Sources**: [pydantic_extra_types/color.py:214-223]()

### Multiple Representation Support

Types like `Color` provide multiple output formats through public methods:

| Method | Output Format | Use Case |
|--------|--------------|----------|
| `as_hex()` | `#RGB` or `#RRGGBB` | Web/CSS |
| `as_rgb()` | `rgb(r, g, b)` | CSS |
| `as_hsl()` | `hsl(h, s%, l%)` | CSS color space |
| `as_named()` | Color name | Human-readable |
| `as_rgb_tuple()` | `(r, g, b)` or `(r, g, b, a)` | Programmatic |
| `as_hsl_tuple()` | `(h, s, l)` or `(h, s, l, a)` | Color calculations |

[pydantic_extra_types/color.py:128-236]() implements these conversion methods.

**Sources**: [pydantic_extra_types/color.py:98-236]()

## Dependency Isolation Pattern

### Lazy Import with Clear Error Messages

Types requiring optional dependencies use a **try-import pattern** with helpful error messages:

```mermaid
graph TB
    Import["try:<br/>import phonenumbers"]
    Success["phonenumbers available<br/>Define PhoneNumber class"]
    Error["ModuleNotFoundError"]
    RuntimeError["raise RuntimeError(<br/>'PhoneNumber requires phonenumbers...'<br/>'pip install phonenumbers')"]
    
    Import -->|"Success"| Success
    Import -.->|"Failure"| Error
    Error --> RuntimeError
```

[pydantic_extra_types/phone_numbers.py:18-25]() demonstrates:
```python
try:
    import phonenumbers
    from phonenumbers import PhoneNumber as BasePhoneNumber
    from phonenumbers.phonenumberutil import NumberParseException
except ModuleNotFoundError as e:
    raise RuntimeError(
        '`PhoneNumber` requires "phonenumbers" to be installed. '
        'You can install it with "pip install phonenumbers"'
    ) from e
```

This pattern:
- Fails fast with clear instructions
- Provides exact installation command
- Chains exceptions for debugging (`from e`)
- Uses `# pragma: no cover` to exclude from coverage

**Sources**: [pydantic_extra_types/phone_numbers.py:18-25]()

## Testing Architecture Patterns

### Type-Specific Test Organization

Tests are organized by type with consistent structure:

```mermaid
graph TB
    subgraph "Test Structure"
        TestFile["test_phone_numbers.py"]
        
        subgraph "Test Categories"
            ValidInput["test_phone_number_success<br/>Parametrized valid inputs"]
            InvalidInput["test_phone_number_failure<br/>Parametrized invalid inputs"]
            Configuration["test_phone_number_subclass<br/>Configuration testing"]
            Integration["test_phone_number_model<br/>BaseModel integration"]
            Serialization["test_phone_number_serialization<br/>Dump/load testing"]
        end
        
        Schema["test_json_schema.py<br/>Centralized schema tests"]
    end
    
    TestFile --> ValidInput
    TestFile --> InvalidInput
    TestFile --> Configuration
    TestFile --> Integration
    TestFile --> Serialization
    
    Integration -.->|"Also covered by"| Schema
```

[tests/test_types_color.py:10-232]() shows the pattern:
- Lines 10-72: Parametrized success cases
- Lines 74-119: Parametrized failure cases
- Lines 121-138: Model integration tests
- Lines 140-232: Specific method tests

**Sources**: [tests/test_types_color.py:1-232](), [HISTORY.md:1-193]()

## Summary: Key Architectural Principles

The `pydantic-extra-types` architecture follows these core principles:

1. **Single Responsibility**: Each type handles one validation domain
2. **Open/Closed**: Types are open for extension (subclassing) but closed for modification
3. **Dependency Inversion**: Depend on Pydantic abstractions, not concrete implementations
4. **Interface Segregation**: Provide both class-based and annotation-based interfaces
5. **Separation of Concerns**: Validation logic is separate from Pydantic integration
6. **Fail-Fast**: Invalid configurations are caught at import or initialization time
7. **Clear Error Messages**: All errors provide actionable guidance

These patterns enable the package to be:
- **Extensible**: Easy to add new types
- **Maintainable**: Each type is self-contained
- **Testable**: Clear boundaries for unit testing
- **User-Friendly**: Multiple configuration options for different use cases

**Sources**: [pydantic_extra_types/phone_numbers.py:1-246](), [pydantic_extra_types/color.py:1-599](), [pydantic_extra_types/__init__.py:1-2]()

---

# Page: Pydantic Integration Patterns

# Pydantic Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_extra_types/color.py](pydantic_extra_types/color.py)
- [pydantic_extra_types/mac_address.py](pydantic_extra_types/mac_address.py)
- [pydantic_extra_types/phone_numbers.py](pydantic_extra_types/phone_numbers.py)
- [tests/test_mac_address.py](tests/test_mac_address.py)
- [tests/test_types_color.py](tests/test_types_color.py)

</details>



This document explains the architectural patterns used to integrate custom types with Pydantic's validation system in pydantic-extra-types. It covers the two core integration hooks (`__get_pydantic_core_schema__` and `__get_pydantic_json_schema__`), validator function patterns, serialization strategies, and error handling approaches.

For information about specific type implementations, see the type category pages ([#1.2](#1.2)). For JSON schema generation specifics, see [JSON Schema and API Integration](#9).

---

## Core Integration Hooks

Every custom type in pydantic-extra-types integrates with Pydantic through two class methods that define validation and schema generation behavior.

### Schema Definition Hook

The `__get_pydantic_core_schema__` method is the primary integration point. It returns a `core_schema.CoreSchema` object that tells Pydantic how to validate input values.

**Signature Pattern:**
```python
@classmethod
def __get_pydantic_core_schema__(
    cls, 
    source: type[Any], 
    handler: GetCoreSchemaHandler
) -> core_schema.CoreSchema
```

**Parameters:**
- `source`: The type being validated (usually `cls` itself)
- `handler`: A callable that can generate schemas for other types

The method must return a `CoreSchema` that defines the validation strategy.

### JSON Schema Hook

The `__get_pydantic_json_schema__` method customizes how the type appears in JSON Schema and OpenAPI documentation.

**Signature Pattern:**
```python
@classmethod
def __get_pydantic_json_schema__(
    cls, 
    core_schema: core_schema.CoreSchema, 
    handler: GetJsonSchemaHandler
) -> dict[str, Any]
```

This method modifies the JSON schema dictionary to add format annotations, examples, or other metadata.

Sources: [pydantic_extra_types/phone_numbers.py:102-114](), [pydantic_extra_types/color.py:91-96](), [pydantic_extra_types/mac_address.py:36-50]()

---

## Validator Function Patterns

Pydantic provides multiple validator schemas depending on when validation occurs and what information the validator needs.

```mermaid
graph TB
    Input["Input Value"]
    
    subgraph "Validator Timing"
        BeforeValidator["before_validator_function<br/>Validates before type coercion"]
        AfterValidator["after_validator_function<br/>Validates after type coercion"]
        PlainValidator["plain_validator_function<br/>Handles all validation"]
    end
    
    subgraph "Validator Context"
        WithInfo["with_info_*<br/>Receives ValidationInfo"]
        NoInfo["no_info_*<br/>No extra context"]
    end
    
    subgraph "Base Schema"
        StrSchema["str_schema()"]
        OtherSchema["Other base schemas"]
    end
    
    Input --> BeforeValidator
    Input --> AfterValidator
    Input --> PlainValidator
    
    BeforeValidator --> StrSchema
    AfterValidator --> StrSchema
    
    BeforeValidator -.can be.-> WithInfo
    BeforeValidator -.can be.-> NoInfo
    AfterValidator -.can be.-> WithInfo
    PlainValidator -.can be.-> WithInfo
    
    style Input fill:#f9f9f9
    style BeforeValidator fill:#e8f4f8
    style AfterValidator fill:#e8f4f8
    style PlainValidator fill:#e8f4f8
```

### Before Validator Pattern

Validates the input before it's coerced to the base type. Used when you need to transform or validate raw input.

**Example from MacAddress:**

[pydantic_extra_types/mac_address.py:47-50]() returns:
```python
core_schema.with_info_before_validator_function(
    cls._validate,
    core_schema.str_schema(),
)
```

The validator receives the raw input and validates it before string coercion. The `with_info` variant provides access to `ValidationInfo`.

**Example from PhoneNumberValidator:**

[pydantic_extra_types/phone_numbers.py:225-234]() uses `no_info_before_validator_function`:
```python
core_schema.no_info_before_validator_function(
    partial(
        self._parse,
        self.default_region,
        self.number_format,
        self.supported_regions,
    ),
    core_schema.str_schema(),
)
```

This pattern is used when the validator doesn't need `ValidationInfo`.

### After Validator Pattern

Validates after the input has been coerced to the base type. Used when you want Pydantic to handle basic type conversion first.

**Example from PhoneNumber:**

[pydantic_extra_types/phone_numbers.py:111-114]():
```python
core_schema.with_info_after_validator_function(
    cls._validate,
    core_schema.str_schema(),
)
```

The validator receives a string (already coerced) and performs domain-specific validation.

### Plain Validator Pattern

Handles all validation logic without delegation to a base schema. Used for types with complex validation requirements.

**Example from Color:**

[pydantic_extra_types/color.py:217-219]():
```python
core_schema.with_info_plain_validator_function(
    cls._validate, 
    serialization=core_schema.to_string_ser_schema()
)
```

This pattern combines validation and serialization configuration in one schema.

Sources: [pydantic_extra_types/phone_numbers.py:109-114](), [pydantic_extra_types/phone_numbers.py:225-234](), [pydantic_extra_types/mac_address.py:36-50](), [pydantic_extra_types/color.py:214-219]()

---

## Validator Function Signatures

The validator function signature depends on whether it uses the `with_info` or `no_info` variant.

| Validator Type | Signature Pattern | Use Case |
|---------------|-------------------|----------|
| `with_info_before_validator_function` | `(cls, value: Any, info: ValidationInfo) -> Any` | Need access to field name, context, or config |
| `no_info_before_validator_function` | `(value: Any) -> Any` | Simple validation without context |
| `with_info_after_validator_function` | `(cls, value: str, info: ValidationInfo) -> str` | Validate after coercion with context |
| `with_info_plain_validator_function` | `(cls, value: Any, info: Any) -> Type` | Complete control over validation |

**Example: with_info validator**

[pydantic_extra_types/phone_numbers.py:116-131]():
```python
@classmethod
def _validate(cls, phone_number: str, _: core_schema.ValidationInfo) -> str:
    try:
        parsed_number = phonenumbers.parse(phone_number, cls.default_region_code)
    except phonenumbers.phonenumberutil.NumberParseException as exc:
        raise PydanticCustomError('value_error', 'value is not a valid phone number') from exc
    # ... validation logic
    return phonenumbers.format_number(parsed_number, ...)
```

**Example: no_info validator**

[pydantic_extra_types/phone_numbers.py:193-223]():
```python
@staticmethod
def _parse(
    region: str | None,
    number_format: str,
    supported_regions: Sequence[str] | None,
    phone_number: Any,
) -> str:
    # Validation logic using pre-bound parameters
    # No ValidationInfo needed
```

Sources: [pydantic_extra_types/phone_numbers.py:116-131](), [pydantic_extra_types/phone_numbers.py:193-223]()

---

## Serialization Patterns

Types must specify how they serialize to JSON/dict format. Pydantic provides several serialization schemas.

```mermaid
graph LR
    Type["Custom Type Instance"]
    
    subgraph "Serialization Schemas"
        ToStringSer["to_string_ser_schema()<br/>Serialize to string"]
        CustomSer["Custom Serialization<br/>Via __str__ or custom method"]
        DefaultSer["Default Serialization<br/>Use base type serialization"]
    end
    
    JSON["JSON Output"]
    Dict["Dict Output"]
    
    Type --> ToStringSer
    Type --> CustomSer
    Type --> DefaultSer
    
    ToStringSer --> JSON
    ToStringSer --> Dict
    CustomSer --> JSON
    CustomSer --> Dict
    DefaultSer --> JSON
    DefaultSer --> Dict
    
    style Type fill:#f9f9f9
    style JSON fill:#e8f4f8
    style Dict fill:#e8f4f8
```

### String Serialization

Most types serialize to strings using `to_string_ser_schema()`.

**Example from Color:**

[pydantic_extra_types/color.py:217-219]():
```python
core_schema.with_info_plain_validator_function(
    cls._validate, 
    serialization=core_schema.to_string_ser_schema()
)
```

This causes the type to serialize using its `__str__` method: [pydantic_extra_types/color.py:225-226]()

### Implicit Serialization

Types inheriting from `str` automatically serialize to strings without explicit serialization schema.

**Example from PhoneNumber:**

[pydantic_extra_types/phone_numbers.py:28]() - `class PhoneNumber(str)` inherits string serialization automatically.

**Example from MacAddress:**

[pydantic_extra_types/mac_address.py:16]() - `class MacAddress(str)` also inherits string serialization.

Sources: [pydantic_extra_types/color.py:214-226](), [pydantic_extra_types/phone_numbers.py:28](), [pydantic_extra_types/mac_address.py:16]()

---

## Error Handling Pattern

All validators use `PydanticCustomError` to report validation failures with structured error information.

**Error Structure:**
```python
PydanticCustomError(
    error_type: str,           # Error identifier (e.g., 'value_error', 'mac_address_len')
    message_template: str,     # Template string with placeholders
    context: dict | None       # Values for template placeholders
)
```

**Example from PhoneNumber:**

[pydantic_extra_types/phone_numbers.py:120-123]():
```python
except phonenumbers.phonenumberutil.NumberParseException as exc:
    raise PydanticCustomError('value_error', 'value is not a valid phone number') from exc

if not phonenumbers.is_valid_number(parsed_number):
    raise PydanticCustomError('value_error', 'value is not a valid phone number')
```

**Example from MacAddress with context:**

[pydantic_extra_types/mac_address.py:71-75]():
```python
raise PydanticCustomError(
    'mac_address_len',
    'Length for a {mac_address} MAC address must be {required_length}',
    {'mac_address': raw, 'required_length': MINIMUM_LENGTH},
)
```

The context dictionary provides values that are interpolated into the message template.

Sources: [pydantic_extra_types/phone_numbers.py:120-129](), [pydantic_extra_types/mac_address.py:71-75](), [pydantic_extra_types/mac_address.py:83-86]()

---

## JSON Schema Customization

The `__get_pydantic_json_schema__` hook modifies the JSON schema output to add format annotations.

```mermaid
graph TB
    CoreSchema["CoreSchema<br/>from __get_pydantic_core_schema__"]
    Handler["GetJsonSchemaHandler<br/>Generates base JSON schema"]
    
    BaseSchema["Base JSON Schema<br/>{type: 'string'}"]
    CustomSchema["Customized JSON Schema<br/>{type: 'string', format: 'phone'}"]
    
    OpenAPI["OpenAPI Documentation"]
    JSONSchemaDoc["JSON Schema Output"]
    
    CoreSchema --> Handler
    Handler --> BaseSchema
    BaseSchema --> CustomSchema
    
    CustomSchema --> OpenAPI
    CustomSchema --> JSONSchemaDoc
    
    style CoreSchema fill:#f9f9f9
    style CustomSchema fill:#e8f4f8
```

**Example from PhoneNumber:**

[pydantic_extra_types/phone_numbers.py:102-107]():
```python
@classmethod
def __get_pydantic_json_schema__(
    cls, schema: core_schema.CoreSchema, handler: GetJsonSchemaHandler
) -> dict[str, Any]:
    json_schema = handler(schema)
    json_schema.update({'format': 'phone'})
    return json_schema
```

**Example from Color:**

[pydantic_extra_types/color.py:91-96]():
```python
@classmethod
def __get_pydantic_json_schema__(
    cls, core_schema: core_schema.CoreSchema, handler: GetJsonSchemaHandler
) -> JsonSchemaValue:
    field_schema: dict[str, Any] = {}
    field_schema.update(type='string', format='color')
    return field_schema
```

The `format` field provides semantic meaning for API documentation tools.

Sources: [pydantic_extra_types/phone_numbers.py:102-107](), [pydantic_extra_types/color.py:91-96](), [pydantic_extra_types/phone_numbers.py:236-242]()

---

## Two Integration Approaches

The library uses two patterns for creating validatable types: class-based types and annotated validators.

```mermaid
graph TB
    subgraph "Class-Based Pattern"
        ClassType["class PhoneNumber(str):<br/>Subclass with validation"]
        ClassSchema["__get_pydantic_core_schema__<br/>on the class"]
        ClassUsage["class Model(BaseModel):<br/>    phone: PhoneNumber"]
    end
    
    subgraph "Annotated Validator Pattern"
        DataClass["@dataclass<br/>class PhoneNumberValidator"]
        DataClassSchema["__get_pydantic_core_schema__<br/>on the validator"]
        AnnotatedUsage["MyType = Annotated[str, PhoneNumberValidator()]<br/>class Model(BaseModel):<br/>    phone: MyType"]
    end
    
    ClassType --> ClassSchema
    ClassSchema --> ClassUsage
    
    DataClass --> DataClassSchema
    DataClassSchema --> AnnotatedUsage
    
    style ClassType fill:#e8f4f8
    style DataClass fill:#e8f4f8
```

### Class-Based Pattern

Types defined as classes that directly inherit from base types (usually `str`).

**Example: PhoneNumber class**

[pydantic_extra_types/phone_numbers.py:28-29]():
```python
class PhoneNumber(str):
    """A wrapper around the `phonenumbers.PhoneNumber` object."""
```

Configuration through class variables:
- [pydantic_extra_types/phone_numbers.py:92-99](): `default_region_code`, `supported_regions`, `phone_format`

**Usage:**
```python
class Contact(BaseModel):
    phone: PhoneNumber
```

**Customization via subclassing:**

[pydantic_extra_types/phone_numbers.py:54-68]():
```python
class USPhone(PhoneNumber):
    default_region_code = 'US'
    supported_regions = ['US']
    phone_format = 'NATIONAL'
```

### Annotated Validator Pattern

Uses `dataclass` instances as validation metadata with `Annotated`.

**Example: PhoneNumberValidator**

[pydantic_extra_types/phone_numbers.py:140-163]():
```python
@dataclass(frozen=True)
class PhoneNumberValidator:
    default_region: str | None = None
    number_format: str = 'RFC3966'
    supported_regions: Sequence[str] | None = None
```

The validator is a frozen dataclass that stores configuration:
- [pydantic_extra_types/phone_numbers.py:165-169](): Configuration parameters
- [pydantic_extra_types/phone_numbers.py:177-191](): `__post_init__` validates configuration at creation time

**Usage:**

[pydantic_extra_types/phone_numbers.py:72-88]():
```python
E164NumberType = Annotated[
    Union[str, phonenumbers.PhoneNumber], 
    PhoneNumberValidator(number_format='E164')
]

class Model(BaseModel):
    phone: E164NumberType
```

The validator's `__get_pydantic_core_schema__` uses `partial` to bind configuration:

[pydantic_extra_types/phone_numbers.py:225-234]():
```python
def __get_pydantic_core_schema__(...) -> core_schema.CoreSchema:
    return core_schema.no_info_before_validator_function(
        partial(
            self._parse,
            self.default_region,
            self.number_format,
            self.supported_regions,
        ),
        core_schema.str_schema(),
    )
```

### Pattern Comparison

| Aspect | Class-Based | Annotated Validator |
|--------|-------------|---------------------|
| Definition | Subclass of base type | Frozen dataclass |
| Configuration | Class variables | Constructor parameters |
| Customization | Subclassing | Pass different parameters |
| Type hint | Direct class name | `Annotated[BaseType, Validator()]` |
| Reusability | Create subclasses | Create instances with different configs |
| Example | `PhoneNumber` | `PhoneNumberValidator` |

Sources: [pydantic_extra_types/phone_numbers.py:28-138](), [pydantic_extra_types/phone_numbers.py:140-245]()

---

## Complete Integration Example

This diagram shows the complete flow from user model definition to validated instance.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Pydantic as "Pydantic Engine"
    participant Schema as "__get_pydantic_core_schema__"
    participant Validator as "_validate Method"
    participant External as "External Library<br/>(phonenumbers, etc.)"
    
    User->>Pydantic: "Define BaseModel with PhoneNumber field"
    Pydantic->>Schema: "Get validation schema"
    Schema-->>Pydantic: "Returns with_info_after_validator_function<br/>wrapping str_schema()"
    
    User->>Pydantic: "Instantiate model with data"
    Pydantic->>Pydantic: "Coerce to str via str_schema()"
    Pydantic->>Validator: "Call _validate(value, info)"
    Validator->>External: "Parse and validate with domain logic"
    
    alt Valid
        External-->>Validator: "Return formatted result"
        Validator-->>Pydantic: "Return validated value"
        Pydantic-->>User: "Return model instance"
    else Invalid
        External-->>Validator: "Raise exception"
        Validator->>Validator: "Catch and raise PydanticCustomError"
        Validator-->>Pydantic: "Validation error"
        Pydantic-->>User: "Raise ValidationError"
    end
```

**Step 1: Schema Generation**

When Pydantic encounters a custom type in a model:
1. Calls `__get_pydantic_core_schema__` to get validation strategy
2. The method returns a `CoreSchema` (e.g., `with_info_after_validator_function`)
3. Pydantic stores this schema for the field

**Step 2: Validation**

When instantiating a model with data:
1. Pydantic coerces input to base type if using before/after validators
2. Calls the validator function with the value (and optionally `ValidationInfo`)
3. Validator delegates to external library for domain-specific logic
4. On success, returns formatted value
5. On failure, raises `PydanticCustomError`

**Step 3: Serialization**

When serializing the model:
1. If type specifies serialization schema (e.g., `to_string_ser_schema()`), uses it
2. Otherwise, uses default serialization for the base type
3. For string types, typically calls `__str__` method

Sources: [pydantic_extra_types/phone_numbers.py:102-131](), [pydantic_extra_types/color.py:214-223]()

---

## Key Integration Principles

### Separation of Concerns

Types handle Pydantic integration while delegating domain logic to specialized libraries:

- **PhoneNumber**: Integration at [pydantic_extra_types/phone_numbers.py:110-114](), domain logic via `phonenumbers` at [pydantic_extra_types/phone_numbers.py:119-131]()
- **Color**: Integration at [pydantic_extra_types/color.py:214-219](), domain logic via `colorsys` at [pydantic_extra_types/color.py:14]() and internal parsing at [pydantic_extra_types/color.py:260-314]()
- **MacAddress**: Integration at [pydantic_extra_types/mac_address.py:36-50](), domain logic in [pydantic_extra_types/mac_address.py:67-106]()

### Type Safety

All validators return the expected type:
- String-based types (`PhoneNumber`, `MacAddress`) return `str`
- Object types (`Color`) return the class instance

### Error Context

Errors include context for debugging:
- [pydantic_extra_types/mac_address.py:71-75]() - Includes actual value and expected length
- [pydantic_extra_types/mac_address.py:91-94]() - Includes allowed chunk counts

### Configuration Flexibility

Types support configuration via:
- **Class variables**: [pydantic_extra_types/phone_numbers.py:92-99]()
- **Subclassing**: [pydantic_extra_types/phone_numbers.py:58-61]()
- **Annotated validators**: [pydantic_extra_types/phone_numbers.py:165-175]()

Sources: [pydantic_extra_types/phone_numbers.py:1-246](), [pydantic_extra_types/color.py:1-599](), [pydantic_extra_types/mac_address.py:1-107]()

---

# Page: Dependency Management Strategy

# Dependency Management Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [pydantic_extra_types/__init__.py](pydantic_extra_types/__init__.py)
- [pydantic_extra_types/cron.py](pydantic_extra_types/cron.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_cron.py](tests/test_cron.py)
- [uv.lock](uv.lock)

</details>



This document explains how pydantic-extra-types implements a modular dependency architecture that allows users to install only the external libraries they need. The system uses optional dependency groups to minimize the core installation footprint while providing convenient installation patterns for different use cases.

For information about the overall package architecture, see [Architecture and Design Patterns](#11). For integration with Pydantic's validation system, see [Pydantic Integration Patterns](#11.1).

## Core Dependency Model

The package distinguishes between core dependencies (always installed) and optional dependencies (installed only when specific type categories are used). This allows the base package to remain lightweight while supporting specialized validation types.

### Minimal Core Dependencies

The base installation requires only two packages:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `pydantic` | `>=2.5.2` | Core validation framework and schema generation |
| `typing-extensions` | (no constraint) | Backports of typing features for older Python versions |

These dependencies are specified in [pyproject.toml:42]() and are automatically installed with any installation method:

```bash
pip install pydantic-extra-types
```

Sources: [pyproject.toml:41-42]()

### Optional Dependency Groups

The package defines six optional dependency groups, each corresponding to specific type categories:

```mermaid
graph TB
    subgraph "Core Installation"
        Core["pydantic-extra-types<br/>(base package)"]
        Pydantic["pydantic>=2.5.2"]
        TypingExt["typing-extensions"]
    end
    
    subgraph "Optional Groups"
        PhoneNumbers["[phonenumbers]<br/>phonenumbers>=8,<10"]
        PyCountry["[pycountry]<br/>pycountry>=23"]
        Semver["[semver]<br/>semver>=3.0.2"]
        PythonUlid["[python_ulid]<br/>version-dependent"]
        Pendulum["[pendulum]<br/>pendulum>=3.0.0,<4.0.0"]
        Cron["[cron]<br/>cron-converter>=1.2.2"]
        All["[all]<br/>aggregates all optionals"]
    end
    
    subgraph "Type Categories"
        PhoneType["PhoneNumber<br/>PhoneNumberValidator"]
        CountryTypes["Country types<br/>Language types<br/>Currency types"]
        SemverType["SemanticVersion"]
        UlidType["ULID"]
        PendulumTypes["DateTime<br/>Date<br/>Duration"]
        CronType["CronStr"]
    end
    
    Core --> Pydantic
    Core --> TypingExt
    
    PhoneNumbers -.->|enables| PhoneType
    PyCountry -.->|enables| CountryTypes
    Semver -.->|enables| SemverType
    PythonUlid -.->|enables| UlidType
    Pendulum -.->|enables| PendulumTypes
    Cron -.->|enables| CronType
    
    All -.->|includes| PhoneNumbers
    All -.->|includes| PyCountry
    All -.->|includes| Semver
    All -.->|includes| PythonUlid
    All -.->|includes| Pendulum
    All -.->|includes| Cron
```

**Optional Dependency Groups in pyproject.toml**

Sources: [pyproject.toml:45-67]()

## Version Constraint Patterns

### Standard Version Constraints

Most optional dependencies use standard semantic versioning constraints:

| Group | Package | Constraint | Rationale |
|-------|---------|------------|-----------|
| `phonenumbers` | `phonenumbers` | `>=8,<10` | Pins to major version 8 or 9, excludes breaking changes in v10 |
| `pycountry` | `pycountry` | `>=23` | No upper bound, follows calendar versioning |
| `semver` | `semver` | `>=3.0.2` | Specific minimum version for required features |
| `pendulum` | `pendulum` | `>=3.0.0,<4.0.0` | Pins to major version 3, excludes v4 breaking changes |
| `cron` | `cron-converter` | `>=1.2.2` | Specific minimum version |

Sources: [pyproject.toml:46-67]()

### Python Version-Dependent Constraints

The `python_ulid` group uses conditional dependencies based on Python version:

```toml
python_ulid = [
    'python-ulid>=1,<2; python_version<"3.9"',
    'python-ulid>=1,<4; python_version>="3.9"',
]
```

This pattern allows newer `python-ulid` versions (up to 3.x) on Python 3.9+ while maintaining compatibility with older Python versions using the 1.x series.

Sources: [pyproject.toml:62-65]()

## Development Dependencies

The project uses PEP 735 dependency groups for development tooling, separate from the optional runtime dependencies:

```mermaid
graph LR
    subgraph "PEP 735 Dependency Groups"
        Dev["[dev]<br/>Testing & Coverage"]
        Lint["[lint]<br/>Code Quality"]
        Extra["[extra]<br/>Convenience Group"]
    end
    
    subgraph "Dev Dependencies"
        Coverage["coverage[toml]>=7.6.1"]
        Pytest["pytest>=8.3.2"]
        PytestPretty["pytest-pretty>=1.2.0"]
        DirtyEquals["dirty-equals>=0.7.1"]
    end
    
    subgraph "Lint Dependencies"
        Ruff["ruff>=0.7.4"]
        Mypy["mypy>=0.910"]
        AnnotatedTypes["annotated-types>=0.7.0"]
        TypesPytz["types-pytz>=2024.1.0"]
    end
    
    Dev --> Coverage
    Dev --> Pytest
    Dev --> PytestPretty
    Dev --> DirtyEquals
    
    Lint --> Ruff
    Lint --> Mypy
    Lint --> AnnotatedTypes
    Lint --> TypesPytz
    
    Extra -.->|includes| Dev
    Extra -.->|includes| Lint
```

**Development Dependency Groups**

These groups are defined using the `[dependency-groups]` table (PEP 735 standard) rather than `[project.optional-dependencies]`, allowing modern package managers like `uv` to handle them separately.

Sources: [pyproject.toml:69-85]()

## Optional Import Pattern

Type implementations use a defensive import pattern that raises helpful errors when optional dependencies are missing:

### Import Guard Pattern

```python
try:
    from cron_converter import Cron  # type: ignore[import-untyped]
except ModuleNotFoundError as e:  # pragma: no cover
    raise RuntimeError(
        'The `cron` module requires "cron-converter" to be installed. '
        'You can install it with "pip install cron-converter".'
    ) from e
```

This pattern:
1. Attempts to import the optional dependency
2. Catches `ModuleNotFoundError` if the package is not installed
3. Raises `RuntimeError` with installation instructions
4. Uses `pragma: no cover` to exclude from coverage since it only runs when dependency is missing
5. Chains the original exception for debugging

**Key Implementation Files:**
- [pydantic_extra_types/cron.py:8-13]()

Sources: [pydantic_extra_types/cron.py:8-13]()

### Type Module to Dependency Mapping

```mermaid
graph TB
    subgraph "Type Modules with Optional Imports"
        CronModule["pydantic_extra_types/cron.py"]
        PhoneModule["pydantic_extra_types/phone_numbers.py"]
        PendulumModule["pydantic_extra_types/pendulum_dt.py"]
        CountryModule["pydantic_extra_types/country.py"]
        UlidModule["pydantic_extra_types/ulid.py"]
        SemverModule["pydantic_extra_types/semantic_version.py"]
    end
    
    subgraph "Optional Dependencies"
        CronConverter["cron-converter"]
        PhoneNumbers["phonenumbers"]
        PendulumLib["pendulum"]
        PyCountry["pycountry"]
        PythonUlid["python-ulid"]
        SemverLib["semver"]
    end
    
    subgraph "Import Guard Pattern"
        TryImport["try:<br/>    import dependency"]
        CatchError["except ModuleNotFoundError:<br/>    raise RuntimeError"]
        HelpMessage["Installation instructions<br/>in error message"]
    end
    
    CronModule --> TryImport
    PhoneModule --> TryImport
    PendulumModule --> TryImport
    CountryModule --> TryImport
    UlidModule --> TryImport
    SemverModule --> TryImport
    
    TryImport -.->|"import fails"| CatchError
    CatchError --> HelpMessage
    
    TryImport -.->|"import succeeds"| CronConverter
    TryImport -.->|"import succeeds"| PhoneNumbers
    TryImport -.->|"import succeeds"| PendulumLib
    TryImport -.->|"import succeeds"| PyCountry
    TryImport -.->|"import succeeds"| PythonUlid
    TryImport -.->|"import succeeds"| SemverLib
```

**Type Modules Using Optional Import Guard**

Sources: [pydantic_extra_types/cron.py:8-13]()

## Installation Patterns

### Basic Installation (Minimal Dependencies)

Install only core dependencies:
```bash
pip install pydantic-extra-types
```

This installs `pydantic` and `typing-extensions` only. Types requiring optional dependencies will raise `RuntimeError` with installation instructions when used.

### Single Optional Group Installation

Install with specific optional dependency:
```bash
pip install pydantic-extra-types[phonenumbers]
pip install pydantic-extra-types[pendulum]
pip install pydantic-extra-types[cron]
```

### Multiple Optional Groups

Install multiple groups:
```bash
pip install pydantic-extra-types[phonenumbers,pycountry]
```

### All Optional Dependencies

Install all optional dependencies:
```bash
pip install pydantic-extra-types[all]
```

The `[all]` group aggregates all six optional dependency groups, defined in [pyproject.toml:46-58]().

### Development Installation with uv

Using `uv` (the project's package manager):
```bash
# Install with all optional dependencies
uv sync --all-extras

# Install with development tools
uv sync --group dev --group lint
```

The `uv` package manager uses `uv.lock` for reproducible installations across environments.

Sources: [pyproject.toml:45-85]()

## Build System Configuration

### Hatchling Build Backend

The package uses `hatchling` as its PEP 517 build backend:

```toml
[build-system]
requires = ['hatchling']
build-backend = 'hatchling.build'
```

### Dynamic Version Management

Version information is dynamically extracted from [pydantic_extra_types/__init__.py:1]():

```toml
[tool.hatch.version]
path = 'pydantic_extra_types/__init__.py'
```

The `__version__` attribute in the package's `__init__.py` serves as the single source of truth for version information.

Sources: [pyproject.toml:1-6](), [pydantic_extra_types/__init__.py:1]()

## Testing Optional Dependencies

The test suite handles optional dependencies through targeted test modules:

### Test File Organization

| Test Module | Tests Type | Requires Dependency Group |
|-------------|-----------|---------------------------|
| `test_cron.py` | `CronStr` | `[cron]` |
| `test_phone_numbers.py` | `PhoneNumber` | `[phonenumbers]` |
| `test_pendulum_dt.py` | Pendulum types | `[pendulum]` |
| `test_country.py` | Country types | `[pycountry]` |
| `test_ulid.py` | `ULID` | `[python_ulid]` |
| `test_semantic_version.py` | `SemanticVersion` | `[semver]` |

### CI Matrix Testing

The CI pipeline installs all optional dependencies for comprehensive testing:

```yaml
# In GitHub Actions workflow
pip install -e .[all]
```

This ensures all type implementations are tested across the Python version matrix (3.8-3.13).

Sources: [tests/test_cron.py:1-50]()

## Dependency Resolution Strategy

```mermaid
graph TD
    UserInstall["User Installation<br/>pip install pydantic-extra-types[...]"]
    
    ResolveDeps["Package Manager<br/>Resolves Dependencies"]
    
    CoreInstalled["Core Installed:<br/>pydantic, typing-extensions"]
    
    CheckOptional{"Optional<br/>Group<br/>Specified?"}
    
    InstallOptional["Install Optional<br/>Dependencies"]
    
    RuntimeImport["Runtime:<br/>User imports type"]
    
    TryLoad{"Try Load<br/>Optional<br/>Dependency"}
    
    TypeWorks["Type Functions<br/>Normally"]
    
    RaiseError["Raise RuntimeError<br/>with install instructions"]
    
    UserInstall --> ResolveDeps
    ResolveDeps --> CoreInstalled
    CoreInstalled --> CheckOptional
    
    CheckOptional -->|Yes| InstallOptional
    CheckOptional -->|No| RuntimeImport
    InstallOptional --> RuntimeImport
    
    RuntimeImport --> TryLoad
    TryLoad -->|Success| TypeWorks
    TryLoad -->|Fail| RaiseError
```

**Dependency Resolution Flow**

This diagram illustrates how the package handles optional dependencies from installation through runtime:

1. **Installation Phase**: Package manager installs core dependencies and any requested optional groups
2. **Runtime Phase**: Type modules attempt to import their dependencies using the import guard pattern
3. **Error Handling**: Missing dependencies raise `RuntimeError` with helpful messages rather than obscure import errors

Sources: [pyproject.toml:41-67](), [pydantic_extra_types/cron.py:8-13]()

## Version Pinning Philosophy

The package uses different pinning strategies based on dependency characteristics:

### Tight Version Pins

Dependencies with frequent breaking changes use upper bounds:
- `phonenumbers>=8,<10`: Excludes v10 breaking changes
- `pendulum>=3.0.0,<4.0.0`: Excludes v4 breaking changes
- `python-ulid>=1,<2` (Python 3.8): Stays on 1.x series

### Loose Version Pins  

Stable dependencies use minimum versions only:
- `pycountry>=23`: Calendar versioning, backward compatible updates
- `semver>=3.0.2`: Stable API

### Core Dependency Pin

`pydantic>=2.5.2` establishes the minimum Pydantic version required for the validation patterns used throughout the package. This version introduced stable support for custom schema generation hooks used extensively in the type implementations.

Sources: [pyproject.toml:42](), [pyproject.toml:46-67]()

## Lock File Management

The project uses `uv.lock` for reproducible development environments:

- **Format**: Universal lock file format (PEP 751)
- **Purpose**: Ensures consistent dependency versions across development machines and CI
- **Scope**: Includes all optional dependencies and development tools
- **Update Strategy**: Lock file is committed to version control and updated when dependencies change

The lock file contains resolution markers for Python version-specific dependencies:

```
resolution-markers = [
    "python_full_version >= '3.9'",
    "python_full_version < '3.9'",
]
```

This allows the lock file to encode different dependency versions for different Python versions.

Sources: [uv.lock:1-7]()