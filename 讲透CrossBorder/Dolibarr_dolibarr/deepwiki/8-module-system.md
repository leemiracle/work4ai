<!-- source: DeepWiki mcp.deepwiki.com · repo Dolibarr/dolibarr · page 8 Module System · fetched 2026-11-17 -->

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/accountancy/class/accountancyimport.class.php](htdocs/accountancy/class/accountancyimport.class.php)
- [htdocs/accountancy/index.php](htdocs/accountancy/index.php)
- [htdocs/adherents/admin/member.php](htdocs/adherents/admin/member.php)
- [htdocs/adherents/admin/member_emails.php](htdocs/adherents/admin/member_emails.php)
- [htdocs/adherents/admin/member_extrafields.php](htdocs/adherents/admin/member_extrafields.php)
- [htdocs/adherents/admin/member_type_extrafields.php](htdocs/adherents/admin/member_type_extrafields.php)
- [htdocs/admin/accounting.php](htdocs/admin/accounting.php)
- [htdocs/admin/modulehelp.php](htdocs/admin/modulehelp.php)
- [htdocs/admin/modules.php](htdocs/admin/modules.php)
- [htdocs/asset/admin/asset_extrafields.php](htdocs/asset/admin/asset_extrafields.php)
- [htdocs/asset/admin/assetmodel_extrafields.php](htdocs/asset/admin/assetmodel_extrafields.php)
- [htdocs/core/lib/admin.lib.php](htdocs/core/lib/admin.lib.php)
- [htdocs/core/modules/DolibarrModules.class.php](htdocs/core/modules/DolibarrModules.class.php)
- [htdocs/core/modules/import/import_csv.modules.php](htdocs/core/modules/import/import_csv.modules.php)
- [htdocs/core/modules/import/import_xlsx.modules.php](htdocs/core/modules/import/import_xlsx.modules.php)
- [htdocs/core/modules/import/modules_import.class.php](htdocs/core/modules/import/modules_import.class.php)
- [htdocs/core/modules/modAccounting.class.php](htdocs/core/modules/modAccounting.class.php)
- [htdocs/core/modules/modAdherent.class.php](htdocs/core/modules/modAdherent.class.php)
- [htdocs/core/modules/modAgenda.class.php](htdocs/core/modules/modAgenda.class.php)
- [htdocs/core/modules/modAsset.class.php](htdocs/core/modules/modAsset.class.php)
- [htdocs/core/modules/modCategorie.class.php](htdocs/core/modules/modCategorie.class.php)
- [htdocs/core/modules/modCommande.class.php](htdocs/core/modules/modCommande.class.php)
- [htdocs/core/modules/modDeplacement.class.php](htdocs/core/modules/modDeplacement.class.php)
- [htdocs/core/modules/modDon.class.php](htdocs/core/modules/modDon.class.php)
- [htdocs/core/modules/modExpedition.class.php](htdocs/core/modules/modExpedition.class.php)
- [htdocs/core/modules/modFacture.class.php](htdocs/core/modules/modFacture.class.php)
- [htdocs/core/modules/modFournisseur.class.php](htdocs/core/modules/modFournisseur.class.php)
- [htdocs/core/modules/modProduct.class.php](htdocs/core/modules/modProduct.class.php)
- [htdocs/core/modules/modProjet.class.php](htdocs/core/modules/modProjet.class.php)
- [htdocs/core/modules/modPropale.class.php](htdocs/core/modules/modPropale.class.php)
- [htdocs/core/modules/modReception.class.php](htdocs/core/modules/modReception.class.php)
- [htdocs/core/modules/modResource.class.php](htdocs/core/modules/modResource.class.php)
- [htdocs/core/modules/modService.class.php](htdocs/core/modules/modService.class.php)
- [htdocs/core/modules/modSociete.class.php](htdocs/core/modules/modSociete.class.php)
- [htdocs/core/modules/modUser.class.php](htdocs/core/modules/modUser.class.php)
- [htdocs/exports/class/export.class.php](htdocs/exports/class/export.class.php)
- [htdocs/exports/export.php](htdocs/exports/export.php)
- [htdocs/imports/class/import.class.php](htdocs/imports/class/import.class.php)
- [htdocs/imports/import.php](htdocs/imports/import.php)
- [htdocs/imports/index.php](htdocs/imports/index.php)
- [htdocs/index.php](htdocs/index.php)
- [htdocs/langs/en_US/assets.lang](htdocs/langs/en_US/assets.lang)
- [htdocs/langs/en_US/exports.lang](htdocs/langs/en_US/exports.lang)
- [htdocs/langs/en_US/resource.lang](htdocs/langs/en_US/resource.lang)
- [htdocs/langs/fr_FR/exports.lang](htdocs/langs/fr_FR/exports.lang)
- [htdocs/langs/fr_FR/resource.lang](htdocs/langs/fr_FR/resource.lang)
- [htdocs/theme/eldy/info-box.inc.php](htdocs/theme/eldy/info-box.inc.php)
- [htdocs/theme/md/info-box.inc.php](htdocs/theme/md/info-box.inc.php)

</details>



The Module System in Dolibarr is the core architectural framework for extending application functionality. It follows a plugin-based pattern where each feature set (e.g., Invoices, Products, Third Parties) is encapsulated in a module that can be independently activated, configured, and updated.

This page provides a high-level overview of the architecture. For implementation details, refer to the child pages:
*   [Module Structure](#8.1) — Details on `DolibarrModules` base class, descriptors, and directory layouts.
*   [Module Builder](#8.2) — Documentation on the code generation tool for creating new modules.
*   [Hooks and Triggers](#8.3) — Extension mechanisms for injecting logic into core execution flows.

## Module Architecture

Every module in Dolibarr is defined by a descriptor class inheriting from `DolibarrModules`. This class acts as the manifest, defining metadata, database requirements, permissions, and menu entries.

### Code-to-System Mapping
The following diagram bridges the natural language concepts of the module system to their specific PHP class entities.

**Module Entity Mapping**
```mermaid
classDiagram
    class DolibarrModules {
        <<Base Class>>
        +int numero
        +string name
        +array dirs
        +array const
        +array tabs
        +array rights
        +array menu
        +init()
        +load_tables()
    }
    
    class modSociete {
        +__construct()
    }
    
    class modProduct {
        +__construct()
    }

    class modFacture {
        +__construct()
    }

    DolibarrModules <|-- modSociete : "ID 1"
    DolibarrModules <|-- modProduct : "ID 50"
    DolibarrModules <|-- modFacture : "ID 30"

    note for modSociete "htdocs/core/modules/modSociete.class.php"
    note for modProduct "htdocs/core/modules/modProduct.class.php"
    note for modFacture "htdocs/core/modules/modFacture.class.php"
```
Sources:
- [htdocs/core/modules/DolibarrModules.class.php:38-196]()
- [htdocs/core/modules/modSociete.class.php:39-56]()
- [htdocs/core/modules/modProduct.class.php:42-59]()
- [htdocs/core/modules/modFacture.class.php:38-55]()

## Module Descriptor Properties

The descriptor file (typically `modXxx.class.php`) defines how the module integrates with the global `$conf` object. Key properties include:

| Property | Role | Example (from modProduct) |
| :--- | :--- | :--- |
| `numero` | Unique integer ID for the module. | `50` [htdocs/core/modules/modProduct.class.php:54]() |
| `family` | Category in the Setup -> Modules list. | `"products"` [htdocs/core/modules/modProduct.class.php:56]() |
| `const` | Configuration variables stored in `llx_const`. | `PRODUCT_CODEPRODUCT_ADDON` [htdocs/core/modules/modProduct.class.php:85]() |
| `rights` | Permissions definitions for the module. | `31` (Read products) [htdocs/core/modules/modProduct.class.php:120]() |
| `depends` | Modules that must be active for this one to work. | `array('always' => "modSociete")` [htdocs/core/modules/modFacture.class.php:68]() |

Sources:
- [htdocs/core/modules/DolibarrModules.class.php:49-156]()
- [htdocs/core/modules/modProduct.class.php:54-125]()
- [htdocs/core/modules/modFacture.class.php:50-68]()

## Activation and Initialization

The management of modules is handled via `htdocs/admin/modules.php`. When a module is activated, the system executes the `init()` method of the descriptor, which handles:
1.  Creating necessary directories defined in `$this->dirs`.
2.  Executing SQL files to create tables or insert reference data.
3.  Registering default permissions and configuration constants.

**Module Activation Flow**
```mermaid
sequenceDiagram
    participant Admin as admin/modules.php
    participant Desc as modProduct.class.php
    participant Base as DolibarrModules.class.php
    participant DB as DoliDB

    Admin->>Desc: __construct($db)
    Admin->>Base: init()
    Base->>Base: load_tables()
    Base->>DB: run_sql(table.sql)
    Base->>DB: INSERT INTO llx_const
    Base->>Base: Create $this->dirs
```
Sources:
- [htdocs/admin/modules.php:30-59]()
- [htdocs/core/modules/DolibarrModules.class.php:826-900]() (init logic)
- [htdocs/core/lib/admin.lib.php:173-200]() (run_sql)

## Extension Capabilities

Modules extend Dolibarr through several defined "parts" declared in the `$module_parts` array.

*   **Menus**: Registration of top and left menu entries [htdocs/core/modules/DolibarrModules.class.php:154-156]().
*   **Triggers**: Logic executed on business events (e.g., after an invoice is validated) [htdocs/core/modules/DolibarrModules.class.php:161]().
*   **Hooks**: UI or logic injection points in existing pages [htdocs/core/modules/DolibarrModules.class.php:182]().
*   **Cron Jobs**: Scheduled tasks managed by the `Cron` module [htdocs/core/modules/modFacture.class.php:115-146]().

For more information on these mechanisms, see [Hooks and Triggers](#8.3).

## Import and Export Integration

Modules often register themselves with the Import/Export framework to allow data portability. This is handled by specialized classes like `Export` and `Import` which scan for module-defined datasets.

*   **Exports**: Defined in `htdocs/exports/export.php` using `ModeleExports` [htdocs/exports/export.php:41-169]().
*   **Imports**: Handled via `htdocs/imports/import.php`, supporting formats like CSV and XLSX [htdocs/core/modules/import/import_csv.modules.php:37-136]().

Sources:
- [htdocs/exports/export.php:40-41]()
- [htdocs/imports/import.php:39-43]()
- [htdocs/core/modules/import/import_xlsx.modules.php:41-163]()

---

