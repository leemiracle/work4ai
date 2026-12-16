<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/base_import_module/models/ir_module.py](addons/base_import_module/models/ir_module.py)
- [addons/html_builder/models/ir_ui_view.py](addons/html_builder/models/ir_ui_view.py)
- [addons/mail/controllers/poll.py](addons/mail/controllers/poll.py)
- [addons/mail/models/discuss/bus_sync_mixin.py](addons/mail/models/discuss/bus_sync_mixin.py)
- [addons/mail/models/discuss/discuss_category.py](addons/mail/models/discuss/discuss_category.py)
- [addons/mail/models/discuss/discuss_channel_rtc_session.py](addons/mail/models/discuss/discuss_channel_rtc_session.py)
- [addons/mail/models/mail_canned_response.py](addons/mail/models/mail_canned_response.py)
- [addons/mail/models/mail_poll.py](addons/mail/models/mail_poll.py)
- [addons/mail/tests/test_mail_poll.py](addons/mail/tests/test_mail_poll.py)
- [addons/spreadsheet/tests/test_currency_rate.py](addons/spreadsheet/tests/test_currency_rate.py)
- [addons/test_website/tests/test_session.py](addons/test_website/tests/test_session.py)
- [addons/test_website/tests/test_views_during_module_operation.py](addons/test_website/tests/test_views_during_module_operation.py)
- [addons/web/controllers/dataset.py](addons/web/controllers/dataset.py)
- [addons/website/controllers/binary.py](addons/website/controllers/binary.py)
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
- [odoo/addons/base/data/base_data.sql](odoo/addons/base/data/base_data.sql)
- [odoo/addons/base/data/base_data_test.sql](odoo/addons/base/data/base_data_test.sql)
- [odoo/addons/base/data/neutralize.sql](odoo/addons/base/data/neutralize.sql)
- [odoo/addons/base/models/ir_model.py](odoo/addons/base/models/ir_model.py)
- [odoo/addons/base/models/ir_module.py](odoo/addons/base/models/ir_module.py)
- [odoo/addons/base/models/res_lang.py](odoo/addons/base/models/res_lang.py)
- [odoo/addons/base/tests/test_ir_model.py](odoo/addons/base/tests/test_ir_model.py)
- [odoo/addons/base/views/ir_model_views.xml](odoo/addons/base/views/ir_model_views.xml)
- [odoo/addons/base/views/res_groups_views.xml](odoo/addons/base/views/res_groups_views.xml)
- [odoo/addons/base/wizard/base_export_language.py](odoo/addons/base/wizard/base_export_language.py)
- [odoo/addons/base/wizard/base_language_install.py](odoo/addons/base/wizard/base_language_install.py)
- [odoo/addons/base/wizard/base_module_update.py](odoo/addons/base/wizard/base_module_update.py)
- [odoo/addons/test_base/tests/test_orm/test_fields.py](odoo/addons/test_base/tests/test_orm/test_fields.py)
- [odoo/addons/test_base/tests/test_tools/test_misc.py](odoo/addons/test_base/tests/test_tools/test_misc.py)
- [odoo/addons/test_http/tests/test_echo_reply.py](odoo/addons/test_http/tests/test_echo_reply.py)
- [odoo/addons/test_translation/data/files/test_spreadsheet_v16_dashboard.json](odoo/addons/test_translation/data/files/test_spreadsheet_v16_dashboard.json)
- [odoo/addons/test_translation/data/test_translation_data.xml](odoo/addons/test_translation/data/test_translation_data.xml)
- [odoo/addons/test_translation/i18n/fr.po](odoo/addons/test_translation/i18n/fr.po)
- [odoo/addons/test_translation/i18n/fr_BE.po](odoo/addons/test_translation/i18n/fr_BE.po)
- [odoo/addons/test_translation/i18n/fr_CA.po](odoo/addons/test_translation/i18n/fr_CA.po)
- [odoo/addons/test_translation/i18n/test_translation.pot](odoo/addons/test_translation/i18n/test_translation.pot)
- [odoo/addons/test_translation/i18n/tlh.po](odoo/addons/test_translation/i18n/tlh.po)
- [odoo/addons/test_translation/tests/__init__.py](odoo/addons/test_translation/tests/__init__.py)
- [odoo/addons/test_translation/tests/test_load_manifest_translations.py](odoo/addons/test_translation/tests/test_load_manifest_translations.py)
- [odoo/addons/test_translation/tests/test_related_translation.py](odoo/addons/test_translation/tests/test_related_translation.py)
- [odoo/addons/test_translation/tests/test_term_count.py](odoo/addons/test_translation/tests/test_term_count.py)
- [odoo/addons/test_web/tests/test_read_group_formatted.py](odoo/addons/test_web/tests/test_read_group_formatted.py)
- [odoo/addons/test_web/tests/test_web_fill_temporal.py](odoo/addons/test_web/tests/test_web_fill_temporal.py)
- [odoo/http/server.py](odoo/http/server.py)
- [odoo/modules/db.py](odoo/modules/db.py)
- [odoo/modules/loading.py](odoo/modules/loading.py)
- [odoo/orm/environments.py](odoo/orm/environments.py)
- [odoo/orm/fields.py](odoo/orm/fields.py)
- [odoo/orm/fields_binary.py](odoo/orm/fields_binary.py)
- [odoo/orm/fields_relational.py](odoo/orm/fields_relational.py)
- [odoo/orm/fields_textual.py](odoo/orm/fields_textual.py)
- [odoo/orm/model_classes.py](odoo/orm/model_classes.py)
- [odoo/orm/models.py](odoo/orm/models.py)
- [odoo/orm/models_cached.py](odoo/orm/models_cached.py)
- [odoo/orm/registry.py](odoo/orm/registry.py)
- [odoo/service/model.py](odoo/service/model.py)
- [odoo/service/server.py](odoo/service/server.py)
- [odoo/tests/common.py](odoo/tests/common.py)
- [odoo/tools/misc.py](odoo/tools/misc.py)
- [odoo/tools/translate.py](odoo/tools/translate.py)

</details>



## Purpose and Scope

This page provides a high-level introduction to the Odoo ERP system architecture, summarizing its main components and how they relate. It serves as a structural map of the framework without diving into detailed implementation, which is covered in child pages.

Key high-level topics include the core framework modules (ORM, registries, modules), infrastructure setup, and localization systems. For more granular technical coverage, refer to these child pages:

- **Getting Started & Infrastructure** — covers server setup, module loading, configuration, CLI tools, and the HTTP/WSGI application layer [Getting Started & Infrastructure](#1.1).
- **Localization & Translation** — covers localization modules (l10n_*), fiscal localizations, and the translation pipeline (.pot/.po workflows) [Localization & Translation](#1.2).

Sources: [odoo/service/server.py:1-191](), [odoo/tools/config.py:157-183]()

---

## System Architecture

Odoo is a modular business application platform with a layered architecture consisting of:

- **Data Layer**: Manages persistent storage through PostgreSQL.
- **Application Server**: Includes the ORM system, business logic, module registry and management, caching, and web controllers.
- **Client Layer**: The web client built primarily with Owl components, communicating with the server via RPC and service registries.

Below is a conceptual overview depicting the roles and some key code artifacts:

```mermaid
graph TB
    subgraph ClientLayer["Client Layer"]
        OwlComponents["OwlComponents (JS)"]
        ServiceRegistry["ServiceRegistry (JS)"]
        RPCClient["JSON-RPC Client"]
    end
    
    subgraph ApplicationServer["Application Server Layer"]
        Controllers["HTTP Controllers (e.g. odoo/http/controllers)"]
        Models["ORM Models: BaseModel Subclasses"]
        ORMEngine["ORM Engine (odoo/orm/models.py)"]
        CacheSystem["ORM Cache & Environment (odoo/orm/environments.py)"]
        ModuleRegistry["Registry (odoo/orm/registry.py)"]
    end
    
    subgraph DataLayer["Data Layer"]
        PostgreSQL["PostgreSQL Database"]
    end

    OwlComponents --> ServiceRegistry
    ServiceRegistry --> RPCClient
    RPCClient --> Controllers

    Controllers --> Models
    Models --> ORMEngine
    ORMEngine --> CacheSystem
    CacheSystem --> ModuleRegistry
    ModuleRegistry --> PostgreSQL
```

This layering facilitates modular extension via apps, supports multi-company and multi-user architectures, and delivers efficient data caching and transactional isolation at API level.

Sources: [odoo/orm/registry.py:85-110](), [odoo/service/server.py:1-190]()

---

## Core Components

The core Odoo framework is centered around a few key Python components:

| Component          | Key Classes / Modules                  | Purpose                                                                                                 |
|--------------------|-------------------------------------|---------------------------------------------------------------------------------------------------------|
| **ORM Base**       | `BaseModel` (in `odoo/orm/models.py`) | Core recordset abstraction, CRUD operations, fields management, inheritance, and SQL queries.           |
| **Model Registry** | `Registry` (in `odoo/orm/registry.py`) | Handles database-specific model mappings, module loading, caching invalidation, and concurrency control.|
| **Module Management** | `IrModuleModule` (in `odoo/addons/base/models/ir_module.py`) | Manages module installation, upgrades, states, dependencies, and lifecycle management.                    |
| **Configuration Management** | `config` (in `odoo/tools/config.py`) | Parses and manages CLI flags, the server config, and runtime environment settings.                       |
| **View Architecture** | `IrUiView` (in `odoo/addons/base/models/ir_ui_view.py`) | Defines XML-based UI views and templates processed by the web client.                                   |

These components integrate to provide the extensible business platform foundation. Models declare fields and inherit ORM behaviors. Registries load these models dynamically while preserving thread safety through locks. Modules extend the registry by adding business logic and views. Configuration influences behavior at startup and runtime.

Sources: [odoo/orm/models.py:1-198](), [odoo/orm/registry.py:85-110](), [odoo/addons/base/models/ir_module.py:150-185](), [odoo/tools/config.py:157-183]()

---

## Request Flow and Initialization

When the Odoo server starts:

1. The CLI tool invokes the registry constructor `Registry(db_name)`.
2. The registry loads all installed modules and their model definitions.
3. During loading, dependencies resolve, and model inheritance trees build.
4. The registry becomes ready to serve database queries, register HTTP routes, and manage cache invalidations.
5. The server listens for incoming requests, routing them to appropriate controllers and models through the ORM.

This initialization process ensures the system is transaction-safe and concurrency-aware.

```mermaid
sequenceDiagram
    participant CLI as "Odoo CLI"
    participant Registry as "Registry (odoo/orm/registry.py)"
    participant DB as "PostgreSQL Database"

    CLI->>Registry: Registry(db_name)
    Registry->>DB: Check if db ready
    Registry->>Registry: Load modules and models
    Registry-->>CLI: Registry ready
```

Sources: [odoo/orm/registry.py:99-127](), [odoo/service/server.py:1-191]()

---

## Summary of Child Topics

For further exploration of Odoo sub-systems, consult these child pages:

- **[Getting Started & Infrastructure](#1.1)**: Setup instructions, internal server lifecycle, module loading, WSGI server, CLI commands, and deployment best practices.
- **[Localization & Translation](#1.2)**: Mechanisms for localizing Odoo with `l10n_*` modules, translation pipelines using `.pot`/`.po` files, and support for region-specific fiscal rules.

Both child pages expand on foundational concepts here to help onboarding engineers navigate and extend Odoo effectively.

---

# Links to child pages:

- [Getting Started & Infrastructure](#1.1)
- [Localization & Translation](#1.2)

---

