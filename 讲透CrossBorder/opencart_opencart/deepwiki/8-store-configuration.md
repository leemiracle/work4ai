<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 8 Store Configuration · fetched 2026-11-17 -->

# Store Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/localisation/country.php](upload/admin/controller/localisation/country.php)
- [upload/admin/controller/localisation/currency.php](upload/admin/controller/localisation/currency.php)
- [upload/admin/controller/localisation/language.php](upload/admin/controller/localisation/language.php)
- [upload/admin/controller/localisation/length_class.php](upload/admin/controller/localisation/length_class.php)
- [upload/admin/controller/localisation/location.php](upload/admin/controller/localisation/location.php)
- [upload/admin/controller/localisation/order_status.php](upload/admin/controller/localisation/order_status.php)
- [upload/admin/controller/localisation/return_action.php](upload/admin/controller/localisation/return_action.php)
- [upload/admin/controller/localisation/return_reason.php](upload/admin/controller/localisation/return_reason.php)
- [upload/admin/controller/localisation/return_status.php](upload/admin/controller/localisation/return_status.php)
- [upload/admin/controller/localisation/stock_status.php](upload/admin/controller/localisation/stock_status.php)
- [upload/admin/controller/localisation/tax_class.php](upload/admin/controller/localisation/tax_class.php)
- [upload/admin/controller/localisation/tax_rate.php](upload/admin/controller/localisation/tax_rate.php)
- [upload/admin/controller/localisation/weight_class.php](upload/admin/controller/localisation/weight_class.php)
- [upload/admin/controller/localisation/zone.php](upload/admin/controller/localisation/zone.php)
- [upload/admin/controller/setting/setting.php](upload/admin/controller/setting/setting.php)
- [upload/admin/controller/setting/store.php](upload/admin/controller/setting/store.php)
- [upload/admin/language/en-gb/setting/setting.php](upload/admin/language/en-gb/setting/setting.php)
- [upload/admin/language/en-gb/setting/store.php](upload/admin/language/en-gb/setting/store.php)
- [upload/admin/model/localisation/country.php](upload/admin/model/localisation/country.php)
- [upload/admin/model/localisation/currency.php](upload/admin/model/localisation/currency.php)
- [upload/admin/model/localisation/geo_zone.php](upload/admin/model/localisation/geo_zone.php)
- [upload/admin/model/localisation/language.php](upload/admin/model/localisation/language.php)
- [upload/admin/model/localisation/length_class.php](upload/admin/model/localisation/length_class.php)
- [upload/admin/model/localisation/location.php](upload/admin/model/localisation/location.php)
- [upload/admin/model/localisation/order_status.php](upload/admin/model/localisation/order_status.php)
- [upload/admin/model/localisation/return_action.php](upload/admin/model/localisation/return_action.php)
- [upload/admin/model/localisation/return_reason.php](upload/admin/model/localisation/return_reason.php)
- [upload/admin/model/localisation/return_status.php](upload/admin/model/localisation/return_status.php)
- [upload/admin/model/localisation/stock_status.php](upload/admin/model/localisation/stock_status.php)
- [upload/admin/model/localisation/subscription_status.php](upload/admin/model/localisation/subscription_status.php)
- [upload/admin/model/localisation/tax_class.php](upload/admin/model/localisation/tax_class.php)
- [upload/admin/model/localisation/tax_rate.php](upload/admin/model/localisation/tax_rate.php)
- [upload/admin/model/localisation/weight_class.php](upload/admin/model/localisation/weight_class.php)
- [upload/admin/model/localisation/zone.php](upload/admin/model/localisation/zone.php)
- [upload/admin/model/marketing/affiliate.php](upload/admin/model/marketing/affiliate.php)
- [upload/admin/model/marketing/coupon.php](upload/admin/model/marketing/coupon.php)
- [upload/admin/model/marketing/marketing.php](upload/admin/model/marketing/marketing.php)
- [upload/admin/model/setting/store.php](upload/admin/model/setting/store.php)
- [upload/admin/model/tool/backup.php](upload/admin/model/tool/backup.php)
- [upload/admin/view/template/setting/setting.twig](upload/admin/view/template/setting/setting.twig)
- [upload/admin/view/template/setting/store_form.twig](upload/admin/view/template/setting/store_form.twig)
- [upload/catalog/model/localisation/address_format.php](upload/catalog/model/localisation/address_format.php)
- [upload/catalog/model/localisation/country.php](upload/catalog/model/localisation/country.php)
- [upload/catalog/model/localisation/currency.php](upload/catalog/model/localisation/currency.php)
- [upload/catalog/model/localisation/geo_zone.php](upload/catalog/model/localisation/geo_zone.php)
- [upload/catalog/model/localisation/language.php](upload/catalog/model/localisation/language.php)
- [upload/catalog/model/localisation/location.php](upload/catalog/model/localisation/location.php)
- [upload/catalog/model/localisation/order_status.php](upload/catalog/model/localisation/order_status.php)
- [upload/catalog/model/localisation/return_reason.php](upload/catalog/model/localisation/return_reason.php)
- [upload/catalog/model/localisation/stock_status.php](upload/catalog/model/localisation/stock_status.php)
- [upload/catalog/model/localisation/subscription_status.php](upload/catalog/model/localisation/subscription_status.php)
- [upload/catalog/model/localisation/zone.php](upload/catalog/model/localisation/zone.php)
- [upload/catalog/model/marketing/coupon.php](upload/catalog/model/marketing/coupon.php)
- [upload/catalog/model/marketing/marketing.php](upload/catalog/model/marketing/marketing.php)

</details>



The Store Configuration system in OpenCart serves as the central hub for managing all settings that control store operation, appearance, and behavior. It implements a hierarchical design allowing for global default settings and store-specific overrides, enabling multi-store functionality from a single installation.

## Configuration Architecture

The architecture bridges the database storage layer with the core framework's `Registry` and `Config` classes.

### Configuration Data Flow

The following diagram illustrates how settings move from the database to the admin interface and into the system's runtime configuration.

```mermaid
graph TB
    subgraph "Database Layer"
        SettingTable["db_table: oc_setting"]
        StoreTable["db_table: oc_store"]
    end
    
    subgraph "Model Layer"
        SettingModel["Opencart\\Admin\\Model\\Setting\\Setting"]
        StoreModel["Opencart\\Admin\\Model\\Setting\\Store"]
    end
    
    subgraph "Core Engine"
        Config["Opencart\\System\\Library\\Config"]
        Registry["Opencart\\System\\Engine\\Registry"]
    end
    
    subgraph "Controller Layer"
        SettingController["Opencart\\Admin\\Controller\\Setting\\Setting"]
        StoreController["Opencart\\Admin\\Controller\\Setting\\Store"]
    end
    
    subgraph "View Layer"
        SettingView["setting/setting.twig"]
        StoreFormView["setting/store_form.twig"]
    end
    
    SettingTable --> SettingModel
    StoreTable --> StoreModel
    
    SettingModel --> Config
    StoreModel --> Config
    
    Config --> Registry
    
    Registry --> SettingController
    Registry --> StoreController
    
    SettingController --> SettingView
    StoreController --> StoreFormView
```
Sources: [upload/admin/controller/setting/setting.php:8-14](), [upload/admin/controller/setting/store.php:8-14](), [upload/admin/model/setting/store.php:10-14]()

### Settings Storage and Localisation

Configuration settings are stored in the `oc_setting` table. Settings are grouped by a `code` (usually `config`) and identified by a `key`. Localisation settings (Languages, Currencies, Countries) are managed via specific localisation models and controllers.

| Entity | Admin Controller | Admin Model |
| :--- | :--- | :--- |
| **Settings** | `setting/setting` | `setting/setting` |
| **Stores** | `setting/store` | `setting/store` |
| **Languages** | `localisation/language` | `localisation/language` |
| **Currencies** | `localisation/currency` | `localisation/currency` |
| **Countries** | `localisation/country` | `localisation/country` |
| **Zones** | `localisation/zone` | `localisation/zone` |

Sources: [upload/admin/controller/setting/setting.php:132-134](), [upload/admin/controller/localisation/country.php:2-8](), [upload/admin/model/localisation/language.php:10-14]()

## Core Controller Implementation

### Setting Controller (`setting/setting.php`)
The `Setting` controller manages the primary store configuration. It loads various models to populate dropdowns for themes, layouts, countries, and languages.

*   **index()**: Loads current configuration values into the `$data` array for the Twig template. It retrieves themes via `model_setting_extension->getExtensionsByType('theme')` [upload/admin/controller/setting/setting.php:53-55]() and languages via `model_localisation_language->getLanguages()` [upload/admin/controller/setting/setting.php:132-134]().
*   **save()**: Validates POST data and updates the database. It checks for required fields like `config_meta_title` [upload/admin/controller/setting/setting.php:500-506]() and `config_name` [upload/admin/controller/setting/setting.php:518-520]().

### Localisation Management
Localisation is handled by a suite of models that manage the geographical and linguistic context of the store.

```mermaid
sequenceDiagram
    participant C as "Setting Controller (admin/controller/setting/setting.php)"
    participant MLL as "Model Localisation Language (admin/model/localisation/language.php)"
    participant MLC as "Model Localisation Currency (admin/model/localisation/currency.php)"
    participant MLCO as "Model Localisation Country (admin/model/localisation/country.php)"
    participant DB as "Database"

    C->>MLL: getLanguages() [upload/admin/controller/setting/setting.php:132]()
    MLL->>DB: SELECT * FROM oc_language
    C->>MLC: getCurrencies() [upload/admin/controller/setting/setting.php:144]()
    MLC->>DB: SELECT * FROM oc_currency
    C->>MLCO: getCountries() [upload/admin/controller/setting/setting.php:104]()
    MLCO->>DB: SELECT * FROM oc_country
```
Sources: [upload/admin/controller/setting/setting.php:132-134](), [upload/admin/model/localisation/language.php:35-40](), [upload/admin/model/localisation/country.php:146-150](), [upload/admin/controller/setting/setting.php:144](), [upload/admin/controller/setting/setting.php:104]()

## Multi-Store Setup

OpenCart allows multiple frontend stores to be managed from one admin panel. Each store has its own entry in the `oc_store` table and its own set of configuration overrides in `oc_setting` where `store_id > 0`.

### Store Model Functions (`setting/store.php`)
*   **addStore(array $data)**: Creates a new store record and clones default layout routes and SEO URLs from the default store (ID 0) to the new store [upload/admin/model/setting/store.php:31-53]().
*   **deleteStore(int $store_id)**: Performs a cascading delete, removing layouts, store assignments for products/categories, and all related settings [upload/admin/model/setting/store.php:101-152]().

### Data Structure for Store Overrides
When a setting is saved for a specific store, the `store_id` column in the `oc_setting` table differentiates it from the default.
Sources: [upload/admin/model/setting/store.php:177-183](), [upload/admin/controller/setting/store.php:157-166]()

## Localisation Implementation Detail

### Language System
Adding a new language triggers a massive data duplication process to ensure that all translatable entities (categories, products, attributes, etc.) have a record for the new language ID.
*   **addLanguage()**: Iterates through models like `catalog/attribute`, `catalog/category`, and `localisation/country` to add descriptions for the new language [upload/admin/model/localisation/language.php:35-186]().

### Currency System
Currencies include a `code`, `symbol_left`, `symbol_right`, and `decimal_place`.
*   **Currency Engines**: The system supports external engines for automatic rate updates, retrieved via extension type `currency` [upload/admin/controller/setting/setting.php:144-159]().

### Geography (Countries and Zones)
*   **Countries**: Managed via `Model\Localisation\Country`. Stores ISO codes (2 and 3) and whether a postcode is required [upload/admin/model/localisation/country.php:35-38]().
*   **Zones**: Managed via `Model\Localisation\Zone`. Linked to countries via `country_id` [upload/admin/model/localisation/zone.php:33-36]().

Sources: [upload/admin/model/localisation/language.php:35-186](), [upload/admin/model/localisation/country.php:35-47](), [upload/admin/model/localisation/zone.php:33-45]()

## Summary of Configuration Keys

The `Setting` controller handles hundreds of keys. Significant groups include:
*   **General**: `config_name`, `config_owner`, `config_address`, `config_email` [upload/admin/controller/setting/setting.php:75-78]().
*   **Tax**: `config_tax` (display prices with tax), `config_tax_default` (store/shipping/payment address) [upload/admin/language/en-gb/setting/setting.php:107-109]().
*   **Account/Checkout**: `config_customer_group_id`, `config_checkout_guest`, `config_order_status_id` [upload/admin/controller/setting/setting.php:224-250]().
*   **Stock**: `config_stock_display`, `config_stock_checkout` [upload/admin/controller/setting/setting.php:285-288]().

Sources: [upload/admin/controller/setting/setting.php:75-288](), [upload/admin/language/en-gb/setting/setting.php:107-127]()

---

