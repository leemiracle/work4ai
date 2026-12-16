<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · extra page Database Models · fetched 2026-11-12 -->

# Database Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/db/base.py
- backend/app/models/admin_setting.py

</details>



## Purpose and Scope

This document details the SQLAlchemy ORM models that define the database schema for the Arboris application. These models serve as the primary data structures for all persistent storage, representing entities such as users, novels, chapters, and system configurations. Each model class maps to a database table and defines the structure, constraints, and relationships for that table.

For information about database session management and connection pooling, see [Session Management](#4.2.2). For details on database initialization and schema creation, see [Database Initialization](#4.2.3).

---

## Overview

The Arboris backend uses SQLAlchemy 2.0+ with the declarative mapping style to define database models. All models inherit from a common `Base` class that provides automatic table naming and SQLAlchemy's declarative base functionality. Models are organized in the `backend/app/models/` directory, with each model typically defined in its own Python module.

**Sources:** [backend/app/db/base.py:1-10]()

---

## Base Class Architecture

### The `Base` Declarative Class

All database models inherit from the `Base` class defined in `backend/app/db/base.py`. This class extends SQLAlchemy's `DeclarativeBase` and provides automatic table name generation based on the class name.

```mermaid
classDiagram
    class DeclarativeBase {
        <<SQLAlchemy>>
    }
    class Base {
        +__tablename__() str
    }
    class AdminSetting {
        +key: str
        +value: str
    }
    class User {
        <<model>>
    }
    class Novel {
        <<model>>
    }
    class Chapter {
        <<model>>
    }
    
    DeclarativeBase <|-- Base
    Base <|-- AdminSetting
    Base <|-- User
    Base <|-- Novel
    Base <|-- Chapter
```

**Diagram: Model Inheritance Hierarchy**

The `Base` class implements a `__tablename__` class attribute using SQLAlchemy's `declared_attr.directive` decorator. This automatically converts the class name to lowercase to generate the corresponding database table name. For example, a class named `AdminSetting` will map to a table named `adminsetting`.

Key implementation details:
- Located at [backend/app/db/base.py:4-9]()
- Uses `@declared_attr.directive` for dynamic table name generation
- Converts class names to lowercase for table names
- Provides a single inheritance point for all models

**Sources:** [backend/app/db/base.py:1-10]()

---

## Model Organization

Models are organized in the `backend/app/models/` directory with the following structure:

```mermaid
graph TD
    ModelsDir["backend/app/models/"]
    AdminSetting["admin_setting.py"]
    User["user.py"]
    Novel["novel.py"]
    Chapter["chapter.py"]
    Others["...other models"]
    
    ModelsDir --> AdminSetting
    ModelsDir --> User
    ModelsDir --> Novel
    ModelsDir --> Chapter
    ModelsDir --> Others
    
    AdminSetting --> AdminSettingClass["AdminSetting class"]
    User --> UserClass["User class"]
    Novel --> NovelClass["Novel class"]
    Chapter --> ChapterClass["Chapter class"]
```

**Diagram: Model File Organization**

Each model module typically contains:
- A single model class definition
- Column definitions using SQLAlchemy's `Mapped` type hints
- Relationship definitions (if applicable)
- Table-specific constraints and indexes

**Sources:** [backend/app/models/admin_setting.py:1-14]()

---

## Model Definition Patterns

### Column Definitions

Models use SQLAlchemy 2.0's type annotation style with `Mapped` and `mapped_column`:

| Pattern Element | Purpose | Example |
|----------------|---------|---------|
| `Mapped[type]` | Type hint for the column | `Mapped[str]`, `Mapped[int]` |
| `mapped_column()` | Column definition with constraints | `mapped_column(String(64), primary_key=True)` |
| Column types | SQLAlchemy types | `String`, `Text`, `Integer`, `DateTime` |
| Constraints | Database constraints | `primary_key`, `nullable`, `unique` |

### The `AdminSetting` Model

The `AdminSetting` model demonstrates a simple key-value store pattern used for system configuration:

```mermaid
erDiagram
    admin_settings {
        string key PK "Primary key, max 64 chars"
        text value "Configuration value, not null"
    }
```

**Diagram: AdminSetting Table Schema**

Key characteristics:
- **Table name:** `admin_settings` (explicitly set via `__tablename__` attribute at [backend/app/models/admin_setting.py:10]())
- **Primary key:** `key` field, constrained to 64 characters [backend/app/models/admin_setting.py:12]()
- **Value storage:** `Text` type for flexible content storage [backend/app/models/admin_setting.py:13]()
- **Purpose:** Simple key-value configuration storage for backend settings

Column definitions:
- `key`: `String(64)` type, serves as primary key for direct lookup
- `value`: `Text` type with `nullable=False`, stores configuration data as text

**Sources:** [backend/app/models/admin_setting.py:1-14]()

---

## Model Implementation Pattern

### Standard Model Structure

A typical model in Arboris follows this pattern:

```mermaid
flowchart TD
    Import["Import SQLAlchemy types<br/>(String, Text, Integer, etc.)"]
    ImportBase["Import Base from db.base"]
    DefineClass["Define model class<br/>inheriting from Base"]
    SetTableName["Set __tablename__<br/>(if overriding default)"]
    DefineColumns["Define columns using<br/>Mapped[] and mapped_column()"]
    DefineRelations["Define relationships<br/>(if applicable)"]
    
    Import --> ImportBase
    ImportBase --> DefineClass
    DefineClass --> SetTableName
    SetTableName --> DefineColumns
    DefineColumns --> DefineRelations
```

**Diagram: Model Definition Workflow**

### Code Mapping: AdminSetting Implementation

The `AdminSetting` model implementation maps to this pattern:

| Pattern Step | Code Location | Implementation |
|--------------|--------------|----------------|
| Import types | [backend/app/models/admin_setting.py:1-2]() | `from sqlalchemy import String, Text`<br/>`from sqlalchemy.orm import Mapped, mapped_column` |
| Import Base | [backend/app/models/admin_setting.py:4]() | `from ..db.base import Base` |
| Define class | [backend/app/models/admin_setting.py:7]() | `class AdminSetting(Base):` |
| Set table name | [backend/app/models/admin_setting.py:10]() | `__tablename__ = "admin_settings"` |
| Define columns | [backend/app/models/admin_setting.py:12-13]() | `key: Mapped[str] = mapped_column(...)`<br/>`value: Mapped[str] = mapped_column(...)` |

**Sources:** [backend/app/models/admin_setting.py:1-14](), [backend/app/db/base.py:1-10]()

---

## Common Model Patterns

### Primary Key Strategies

Based on the models in the codebase, Arboris uses different primary key strategies:

| Strategy | Use Case | Example |
|----------|----------|---------|
| String PK | Natural keys for configuration | `AdminSetting.key` |
| Integer PK | Auto-incrementing for entities | User IDs, Novel IDs (inferred) |
| Composite PK | Many-to-many relationships | Junction tables (inferred) |

### Nullable vs. Non-Nullable Fields

The `nullable` parameter on `mapped_column()` controls whether a column can contain NULL values:

- `nullable=False`: Required field, must have a value (e.g., `AdminSetting.value`)
- `nullable=True` (default): Optional field, can be NULL
- Primary keys are implicitly non-nullable

**Sources:** [backend/app/models/admin_setting.py:12-13]()

---

## Table Name Convention

### Automatic Table Naming

The `Base` class provides automatic table name generation:

```mermaid
flowchart LR
    ClassName["Class Name<br/>(PascalCase)"]
    Method["__tablename__ method"]
    TableName["Table Name<br/>(lowercase)"]
    
    ClassName -->|"cls.__name__"| Method
    Method -->|"lowercase()"| TableName
    
    Example1["AdminSetting"] -.->|becomes| Table1["adminsetting"]
    Example2["UserProfile"] -.->|becomes| Table2["userprofile"]
```

**Diagram: Automatic Table Name Generation**

### Manual Table Name Override

Models can override the automatic naming by explicitly setting `__tablename__`:

- `AdminSetting` explicitly sets `__tablename__ = "admin_settings"` [backend/app/models/admin_setting.py:10]()
- This allows for custom naming conventions (e.g., using underscores: `admin_settings` instead of `adminsetting`)

**Sources:** [backend/app/db/base.py:7-9](), [backend/app/models/admin_setting.py:10]()

---

## Type Safety and Modern SQLAlchemy Features

### Mapped Type Annotations

Arboris uses SQLAlchemy 2.0's type annotation system for improved type safety:

```mermaid
graph LR
    PythonType["Python Type Hint"]
    Mapped["Mapped[] wrapper"]
    Column["mapped_column()"]
    DBType["Database Column Type"]
    
    PythonType -->|"wrapped by"| Mapped
    Mapped -->|"combined with"| Column
    Column -->|"translates to"| DBType
    
    Example["Mapped[str]"] -.-> MappedCol["mapped_column(String(64))"]
    MappedCol -.-> SQL["VARCHAR(64)"]
```

**Diagram: Type Mapping from Python to Database**

Benefits of this approach:
- Type checkers (mypy, pyright) can validate model usage
- IDE autocomplete works correctly for model attributes
- Runtime type information available for SQLAlchemy
- Clear separation between Python type and database type

**Sources:** [backend/app/models/admin_setting.py:12-13]()

---

## Model Import and Usage

### Import Pattern

Models are imported from their individual modules and used in services and API routers:

```mermaid
flowchart TD
    ModelModule["backend/app/models/<br/>admin_setting.py"]
    ServiceLayer["Service Classes"]
    APIRouters["API Router Endpoints"]
    DBSession["Database Session"]
    
    ModelModule -->|"from models.admin_setting<br/>import AdminSetting"| ServiceLayer
    ModelModule -->|"import for type hints"| APIRouters
    ServiceLayer -->|"Query using model"| DBSession
    DBSession -->|"Returns model instances"| ServiceLayer
```

**Diagram: Model Usage Flow**

The models are typically imported in:
- Service classes for business logic
- API router modules for type hints and response schemas
- Database initialization scripts
- Background task modules

**Sources:** [backend/app/models/admin_setting.py:4]()

---

## Summary

The database models in Arboris provide a type-safe, maintainable abstraction over the relational database schema. Key characteristics include:

| Aspect | Implementation |
|--------|----------------|
| **Base class** | `Base` from `backend/app/db/base.py` |
| **SQLAlchemy version** | 2.0+ with modern type annotations |
| **Type system** | `Mapped[]` with `mapped_column()` |
| **Table naming** | Automatic lowercase conversion, overridable |
| **Organization** | One model per file in `backend/app/models/` |
| **Pattern** | Declarative mapping with class-based definitions |

All models inherit from `Base`, use SQLAlchemy 2.0 type annotations for type safety, and follow consistent patterns for column definitions and table naming. The `AdminSetting` model exemplifies the simple, clean approach used throughout the codebase for defining database structures.

**Sources:** [backend/app/db/base.py:1-10](), [backend/app/models/admin_setting.py:1-14]()

---

