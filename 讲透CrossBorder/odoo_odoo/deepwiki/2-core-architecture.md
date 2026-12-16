<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/html_builder/models/ir_ui_view.py](addons/html_builder/models/ir_ui_view.py)
- [addons/spreadsheet/tests/test_currency_rate.py](addons/spreadsheet/tests/test_currency_rate.py)
- [addons/test_website/tests/test_views_during_module_operation.py](addons/test_website/tests/test_views_during_module_operation.py)
- [addons/web/controllers/dataset.py](addons/web/controllers/dataset.py)
- [addons/website/models/ir_binary.py](addons/website/models/ir_binary.py)
- [addons/website/models/ir_model_data.py](addons/website/models/ir_model_data.py)
- [addons/website/models/ir_module_module.py](addons/website/models/ir_module_module.py)
- [addons/website/models/theme_models.py](addons/website/models/theme_models.py)
- [addons/website/tests/test_custom_snippets.py](addons/website/tests/test_custom_snippets.py)
- [addons/website/tests/test_page_manager.py](addons/website/tests/test_page_manager.py)
- [addons/website/tests/test_redirect.py](addons/website/tests/test_redirect.py)
- [addons/website/tests/test_theme.py](addons/website/tests/test_theme.py)
- [addons/website/tests/test_views_inherit_module_update.py](addons/website/tests/test_views_inherit_module_update.py)
- [addons/website/tests/test_website_favicon.py](addons/website/tests/test_website_favicon.py)
- [odoo/addons/base/models/ir_model.py](odoo/addons/base/models/ir_model.py)
- [odoo/addons/base/tests/test_ir_model.py](odoo/addons/base/tests/test_ir_model.py)
- [odoo/addons/base/views/ir_model_views.xml](odoo/addons/base/views/ir_model_views.xml)
- [odoo/addons/base/views/res_groups_views.xml](odoo/addons/base/views/res_groups_views.xml)
- [odoo/addons/test_base/tests/test_orm/test_fields.py](odoo/addons/test_base/tests/test_orm/test_fields.py)
- [odoo/addons/test_http/tests/test_echo_reply.py](odoo/addons/test_http/tests/test_echo_reply.py)
- [odoo/addons/test_translation/tests/test_related_translation.py](odoo/addons/test_translation/tests/test_related_translation.py)
- [odoo/addons/test_web/tests/test_read_group_formatted.py](odoo/addons/test_web/tests/test_read_group_formatted.py)
- [odoo/addons/test_web/tests/test_web_fill_temporal.py](odoo/addons/test_web/tests/test_web_fill_temporal.py)
- [odoo/http/server.py](odoo/http/server.py)
- [odoo/orm/environments.py](odoo/orm/environments.py)
- [odoo/orm/fields.py](odoo/orm/fields.py)
- [odoo/orm/fields_binary.py](odoo/orm/fields_binary.py)
- [odoo/orm/fields_relational.py](odoo/orm/fields_relational.py)
- [odoo/orm/fields_textual.py](odoo/orm/fields_textual.py)
- [odoo/orm/model_classes.py](odoo/orm/model_classes.py)
- [odoo/orm/models.py](odoo/orm/models.py)
- [odoo/orm/registry.py](odoo/orm/registry.py)
- [odoo/service/model.py](odoo/service/model.py)
- [odoo/service/server.py](odoo/service/server.py)
- [odoo/tests/common.py](odoo/tests/common.py)

</details>



## Purpose and Scope

This page documents the foundational architecture of Odoo, covering three main pillars: the **ORM system**, the **web framework**, and the **web views layer**. These components provide the infrastructure upon which all Odoo business applications are built.

For detailed information about specific subsystems:
- ORM internals (BaseModel, fields, domains, queries) are covered in [ORM System](#2.1).
- Web views architecture (RelationalModel, controllers, renderers) is covered in [Web Views & Data Layer](#2.2).
- Templating, reports, and file attachments are covered in [QWeb, Reports & Attachments](#2.3).

Sources: [`odoo/orm/models.py:1-21`]()

## System Overview

Odoo's core architecture is composed of three tightly integrated layers bridging HTTP request handling, ORM persistence, and the PostgreSQL database.

### Core Framework and Request Lifecycle

```mermaid
graph TB
    subgraph "Code Entity Space - WSGI & HTTP Layer"
        Application["Application.__call__ (odoo/http.py:22)"]
        RequestServeDB["Request._serve_db (odoo/http.py:36)"]
        IRHttpMatch["ir.http._match (odoo/http.py:89)"]
    end

    subgraph "Code Entity Space - ORM & Registry"
        Registry["Registry (odoo/orm/registry.py:86-113)"]
        BaseModel["BaseModel (odoo/orm/models.py:161-180)"]
        Field["Field (odoo/orm/fields.py:90-150)"]
    end

    subgraph "Database Layer - PostgreSQL"
        PostgresDB["PostgreSQL Database"]
    end

    Application -->|"routes HTTP requests"| RequestServeDB
    RequestServeDB -->|"queries model registry"| Registry
    Registry -->|"instantiates model classes"| BaseModel
    BaseModel -->|"defines fields and columns via"| Field
    BaseModel -->|"executes SQL on"| PostgresDB
```

Sources: [`odoo/http.py:22-52`](), [`odoo/orm/registry.py:86-113`](), [`odoo/orm/models.py:161-180`](), [`odoo/orm/fields.py:90-150`]()

## ORM Core

The Object-Relational Mapping layer is the backbone of Odoo's backend. Business models inherit from `BaseModel`, which provides CRUD operations, field management, query building, and caching.

### BaseModel Class

`BaseModel` ([odoo/orm/models.py:161-180]()) defines the foundational interface for all Odoo models:

| Attribute / Method | Role | Code Reference |
|-------------------|------|----------------|
| `_name` | Unique technical identifier of the model | [`odoo/orm/models.py`](odoo/orm/models.py:139-142) |
| `_table` | PostgreSQL table name mapped to model | [`odoo/orm/models.py`](odoo/orm/models.py:5-15) |
| `_inherit` | Inheritance mechanism (class or delegation) | [`odoo/orm/models.py`](odoo/orm/models.py:15-18) |
| `browse()` | Create recordset for given IDs | [`odoo/orm/models.py`](odoo/orm/models.py:159-166) |

Models provide declarative metadata and runtime methods that the ORM uses to reflect on persistence and behavior.

### Model Metaclass and Registry

Models are registered at server startup through a metaclass mechanism, creating a global model registry per database instance, managed by the `Registry` class. This registry maps model names to Python classes:

```mermaid
graph LR
    subgraph "Code Entity Space"
        ModelClassDef["Model Class Definition"]
        MetaModel["MetaModel.__new__ (odoo/orm/models.py:200-230)"]
        RegistryClass["Registry (odoo/orm/registry.py:86-113)"]
        ModelsMap["Registry.models mapping"]
    end

    ModelClassDef -->|Defines class| MetaModel
    MetaModel -->|Registers model class| RegistryClass
    RegistryClass -->|Stores model in registry| ModelsMap
```

This ensures fast lookup and instantiation of models on request.

Sources: [`odoo/orm/models.py:200-230`](), [`odoo/orm/registry.py:86-113`]()

### Field System

Fields are Python descriptors implemented in `odoo/orm/fields.py` managing validation, conversion, caching, and database schema logic. They come in several types:

- **Classical Fields**: Basic data types like `Char`, `Integer`, `Boolean`, `Text`, `Html`.
- **Relational Fields**: `Many2one`, `One2many`, `Many2many` defining cross-model relations.
- **Company-Dependent Fields**: Fields storing JSONB dictionaries keyed by company IDs to support multi-company values.

The descriptor protocol allows transparent access to field values on records, managing lazy loading and change tracking.

Sources: [`odoo/orm/fields.py:90-151`]()

### Domain Query Language

Domains are lists of triplets specifying conditions to filter recordsets, e.g. `[('field', '=', value)]`. They can compose boolean logic operators `'&'`, `'|'`, `'!'` for AND, OR, and NOT. The domain AST is compiled into SQL queries safely and efficiently by the ORM engine.

Key points:
- Operators include `=`, `!=`, `in`, `not in`, `like`, `ilike`, `<`, `>`, etc.
- Logical connectors combine conditions.
- Domains are compiled at query time, including access rights and company filtering.

Sources: [`odoo/orm/domains.py:1-50`](), [`odoo/orm/domains.py:196-205`]()

## Web Views & Data Layer

The Odoo web client synchronizes UI components with backend ORM data through a flexible view architecture stored in records called `ir.ui.view`.

### View Architecture

- Views are XML documents defining the presentation of data — lists, forms, kanban, calendars.
- Views support inheritance and composition.
- The client uses a relational model (`RelationalModel`) to control data flow, leveraging Owl for rendering.
- Backend models (`ir.ui.view` and related) store view metadata and handle inheritance resolution and transformations.

| Component       | Role                            | Reference                             |
|-----------------|--------------------------------|-------------------------------------|
| Backend Model   | Store view definitions and logic | [`addons/base/models/ir_ui_view.py:139-170`](odoo/addons/base/models/ir_ui_view.py:139-170) |
| List View       | Tabular data display             | See [Web Views & Data Layer](#2.2)  |
| Form View       | Detailed record editing          | See [Web Views & Data Layer](#2.2)  |
| Search View     | Filter and search domain builder | See [Web Views & Data Layer](#2.2)  |

The backend and frontend collaborate closely to offer dynamic, extensible UI.

Sources: [`odoo/addons/base/models/ir_ui_view.py:139-170`]()

## Summary of Core Subsystems

Odoo's foundational architecture integrates these subsystems to provide a coherent developer and user experience:

| Subsystem           | Role                                            | Reference                   |
|---------------------|-------------------------------------------------|-----------------------------|
| HTTP & WSGI Layer   | Handles incoming HTTP requests and sessions     | [`odoo/http.py:22-52`]()    |
| ORM Registry        | Manages per-database model registrations        | [`odoo/orm/registry.py:86-113`]() |
| ORM Core            | Implements models, fields, queries, domains     | [`odoo/orm/models.py`](odoo/orm/models.py:1-180) |
| Domain Engine       | Parses and compiles search domains               | [`odoo/orm/domains.py`](odoo/orm/domains.py:1-50) |
| View System         | Stores and renders XML views for web client      | [`odoo/addons/base/models/ir_ui_view.py`](odoo/addons/base/models/ir_ui_view.py:139-170) |

For detailed implementation guides, consult the child pages:
- [ORM System](#2.1)
- [Web Views & Data Layer](#2.2)
- [QWeb, Reports & Attachments](#2.3)

Sources: [`odoo/http.py:1-128`](), [`odoo/orm/models.py:1-180`](), [`odoo/orm/registry.py:86-113`](), [`odoo/orm/domains.py:1-50`](), [`odoo/addons/base/models/ir_ui_view.py:139-170`]()

---

