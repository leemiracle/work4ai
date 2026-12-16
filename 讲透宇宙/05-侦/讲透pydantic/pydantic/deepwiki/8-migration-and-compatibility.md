<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic · page 8 Migration and Compatibility · fetched 2026-11-25 -->

# Migration and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/models.md](docs/concepts/models.md)
- [docs/concepts/performance.md](docs/concepts/performance.md)
- [docs/concepts/pydantic_settings.md](docs/concepts/pydantic_settings.md)
- [docs/concepts/validators.md](docs/concepts/validators.md)
- [docs/errors/troubleshooting.md](docs/errors/troubleshooting.md)
- [docs/integrations/logfire.md](docs/integrations/logfire.md)
- [docs/migration.md](docs/migration.md)

</details>



This document covers the migration process from Pydantic V1 to V2, key breaking changes, and backward compatibility mechanisms. It provides guidance on upgrading existing codebases and using compatibility layers when needed.

For information about version management and dependencies, see [Versioning and Dependencies](#7.4). For details on configuring Pydantic behavior, see [Model Configuration](#2.3).

## Migration Overview

Pydantic V2 represents a major rewrite with significant API changes and performance improvements. The migration process involves updating method names, configuration patterns, and validation behavior to align with V2's design.

### Migration Process Flow

```mermaid
flowchart TB
    V1["Pydantic V1 Codebase"]
    BP["bump-pydantic Tool"]
    Manual["Manual Changes"]
    V1NS["pydantic.v1 Namespace"]
    V2["Pydantic V2 Codebase"]
    
    V1 --> BP
    BP --> Manual
    Manual --> V2
    
    V1 -.->|"Temporary Bridge"| V1NS
    V1NS -.-> V2
    
    BP -.->|"Automated Transformations"| CodeChanges["- Method renames\n- Config migration\n- Import updates"]
    Manual -.->|"Required Review"| ManualChanges["- Validator signatures\n- Error handling\n- Type changes"]
```

Sources: [docs/migration.md:1-127]()

### Installation and Tool Support

**Install Pydantic V2:**
```bash
pip install -U pydantic
```

**Install migration tool:**
```bash
pip install bump-pydantic
```

**Use migration tool:**
```bash
cd /path/to/repo_folder
bump-pydantic my_package
```

The `bump-pydantic` tool automates common transformations but requires manual review for complex changes [docs/migration.md:25-47]().

Sources: [docs/migration.md:10-47]()

## Backward Compatibility Layer

Pydantic V2 includes a `pydantic.v1` namespace that provides access to Pydantic V1 APIs, enabling gradual migration.

### V1 Namespace Architecture

```mermaid
graph TB
    subgraph "Pydantic V2 Package"
        V2API["V2 API<br/>pydantic.BaseModel<br/>pydantic.Field"]
        V1NS["V1 Namespace<br/>pydantic.v1"]
        
        subgraph "V1 Compatibility Layer"
            V1BM["pydantic.v1.BaseModel"]
            V1Utils["pydantic.v1.utils"]
            V1Fields["pydantic.v1.fields.ModelField"]
            V1Settings["pydantic.v1.env_settings"]
        end
    end
    
    UserV2["V2 User Code"] --> V2API
    UserV1["V1 User Code"] --> V1NS
    V1NS --> V1BM
    V1NS --> V1Utils
    V1NS --> V1Fields
    V1NS --> V1Settings
```

Sources: [docs/migration.md:49-124]()

### Using the V1 Namespace

The `pydantic.v1` namespace is available in Pydantic V1 versions >= 1.10.17 and all Pydantic V2 versions [docs/migration.md:78-81]().

**Import pattern (V2 or V1 >= 1.10.17):**
```python
from pydantic.v1 import BaseModel
from pydantic.v1.utils import lenient_isinstance
```

**Import pattern (compatible with all versions):**
```python
try:
    from pydantic.v1.fields import ModelField
except ImportError:
    from pydantic.fields import ModelField
```

**Important notes:**
- In V1 >= 1.10.17, `pydantic.v1.fields is not pydantic.fields` (different module objects) [docs/migration.md:118-123]().
- However, `pydantic.v1.fields.ModelField is pydantic.fields.ModelField` (same class) [docs/migration.md:121-122]().

Sources: [docs/migration.md:78-124]()

## Key Breaking Changes

### BaseModel Method Renames

All non-deprecated `BaseModel` methods now follow the `model_.*` or `__.*pydantic.*__` naming pattern [docs/migration.md:131-132]().

| Pydantic V1 | Pydantic V2 | Purpose |
|-------------|-------------|---------|
| `__fields__` | `model_fields` | Field definitions mapping [docs/migration.md:137]() |
| `__private_attributes__` | `__pydantic_private__` | Private attributes storage [docs/migration.md:138]() |
| `__validators__` | `__pydantic_validator__` | Validator functions [docs/migration.md:139]() |
| `construct()` | `model_construct()` | Create without validation [docs/migration.md:140]() |
| `copy()` | `model_copy()` | Copy model instance [docs/migration.md:141]() |
| `dict()` | `model_dump()` | Export to dictionary [docs/migration.md:142]() |
| `json_schema()` | `model_json_schema()` | Generate JSON schema [docs/migration.md:143]() |
| `json()` | `model_dump_json()` | Export to JSON string [docs/migration.md:144]() |
| `parse_obj()` | `model_validate()` | Validate Python object [docs/migration.md:145]() |
| `parse_raw()` | Deprecated | Use `model_validate_json()` [docs/migration.md:149]() |
| `parse_file()` | Deprecated | Load data manually, then validate [docs/migration.md:149]() |
| `from_orm()` | Use `model_validate()` | Set `from_attributes=True` in config [docs/migration.md:150-151]() |
| `update_forward_refs()` | `model_rebuild()` | Rebuild forward references [docs/migration.md:146]() |

Sources: [docs/migration.md:129-147]()

### Configuration Changes

Configuration moved from a nested `Config` class to the `model_config` attribute using `ConfigDict` [docs/concepts/models.md:71-72]().

**V2 Pattern:**
```python
from pydantic import ConfigDict, BaseModel

class Model(BaseModel):
    model_config = ConfigDict(extra='allow', frozen=True)
```

#### Removed and Renamed Config Options

Many configuration options were removed or renamed for clarity. For example, `allow_mutation` was replaced by `frozen` [docs/migration.md:323](). Options like `orm_mode` were renamed to `from_attributes` [docs/migration.md:354]().

Sources: [docs/migration.md:319-357](), [docs/concepts/models.md:71-75]()

### Validator Changes

#### Decorator Migration

V1 `@validator` and `@root_validator` are deprecated in favor of `@field_validator` and `@model_validator` [docs/migration.md:358-360]().

```mermaid
graph LR
    subgraph "V1 Validators"
        V1V["@validator"]
        V1RV["@root_validator"]
    end
    
    subgraph "V2 Validators"
        V2FV["@field_validator"]
        V2MV["@model_validator"]
    end
    
    V1V -->|"Deprecated<br/>Use instead"| V2FV
    V1RV -->|"Deprecated<br/>Use instead"| V2MV
    
    V2FV --> Modes["Modes:<br/>- before<br/>- after<br/>- wrap<br/>- plain"]
```

Sources: [docs/migration.md:358-404](), [docs/concepts/validators.md:31-44]()

### Field Changes

V2 discourages the use of `f: str = Field(...)` for required fields in favor of the `Annotated` pattern [docs/concepts/fields.md:31-48](). Constraints like `regex` have been renamed to `pattern` [docs/api/standard_library_types.md:76]().

Sources: [docs/concepts/fields.md:31-64](), [docs/api/standard_library_types.md:74-84]()

## Type System Changes

### RootModel Replaces `__root__`

V2 introduces `RootModel` to replace the `__root__` field pattern for custom root types [docs/migration.md:163-166]().

```mermaid
graph TB
    subgraph "V1 Custom Root"
        V1Root["class Model(BaseModel):<br/>    __root__: list[int]"]
    end
    
    subgraph "V2 RootModel"
        V2Root["class Model(RootModel[list[int]]):<br/>    pass"]
        V2Access["Access via .root"]
    end
    
    V1Root -->|"Migrates to"| V2Root
    V2Root --> V2Access
```

Sources: [docs/migration.md:163-166](), [docs/concepts/serialization.md:179]()

### Generic Models

Generic models no longer require the `GenericModel` base class; they can inherit directly from `BaseModel` [docs/migration.md:255-260]().

Sources: [docs/migration.md:255-274]()

### Union Validation (Smart Mode)

Pydantic V2 defaults to `union_mode='smart'`, which attempts to find the "best" match rather than just the first successful match [docs/concepts/unions.md:83-88]().

Sources: [docs/concepts/unions.md:1-15](), [docs/concepts/unions.md:83-140]()

## TypeAdapter Introduction

`TypeAdapter` is a new core class in V2 used to validate and serialize arbitrary types that are not `BaseModel` subclasses [docs/concepts/json_schema.md:161-164](). It replaces V1 functions like `parse_obj_as` and `schema_of` [docs/migration.md:736-745]().

```mermaid
graph LR
    V1["V1 Functions"]
    V2["V2 TypeAdapter"]
    
    V1 --> POA["parse_obj_as()"]
    V1 --> SO["schema_of()"]
    
    POA -->|"Replaced by"| V2
    SO -->|"Replaced by"| V2
    
    V2 --> Methods["Methods:<br/>- validate_python()<br/>- validate_json()<br/>- json_schema()<br/>- dump_python()<br/>- dump_json()"]
```

Sources: [docs/migration.md:736-769](), [docs/concepts/json_schema.md:161-174](), [docs/concepts/performance.md:18-46]()

## Internal Redirects and Backports

The `pydantic._migration` module contains mapping logic for symbols that were moved, renamed, or removed in V2 [pydantic/_migration.py:9-183]().

- **MOVED_IN_V2**: Maps old paths to new V2 paths (e.g., `pydantic.utils:to_camel` to `pydantic.alias_generators:to_camel`) [pydantic/_migration.py:9-17]().
- **REDIRECT_TO_V1**: Redirects legacy utility imports to the `pydantic.v1` namespace [pydantic/_migration.py:34-49]().
- **REMOVED_IN_V2**: A comprehensive list of symbols that no longer exist in V2 [pydantic/_migration.py:52-183]().

Sources: [pydantic/_migration.py:1-183]()

## Child Pages

For more detailed information, please refer to the following sub-pages:

- [V1 to V2 Migration](#8.1) — Detailed migration guide, breaking changes, and `bump-pydantic` usage.
- [Backported Modules](#8.2) — Technical details on `pydantic.v1`, backported stubs, and the `getattr_migration` mechanism.

---

