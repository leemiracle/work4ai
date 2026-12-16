<!-- source: DeepWiki mcp.deepwiki.com · repo unopim/unopim · page 6 Category Management · fetched 2026-11-17 -->

# Category Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/elasticsearch.php](config/elasticsearch.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/CategoryController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/CategoryController.php)
- [packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php](packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php)
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php](packages/Webkul/Admin/tests/Feature/Catalog/ProductValuesTest.php)
- [packages/Webkul/AdminApi/src/Config/api-acl.php](packages/Webkul/AdminApi/src/Config/api-acl.php)
- [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryFieldTest.php](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryFieldTest.php)
- [packages/Webkul/Core/src/ElasticSearch.php](packages/Webkul/Core/src/ElasticSearch.php)
- [packages/Webkul/DataGrid/src/DataGrid.php](packages/Webkul/DataGrid/src/DataGrid.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php](packages/Webkul/ElasticSearch/src/Console/Command/ProductIndexer.php)
- [packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php](packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php)
- [packages/Webkul/ElasticSearch/src/Observers/Category.php](packages/Webkul/ElasticSearch/src/Observers/Category.php)
- [packages/Webkul/ElasticSearch/src/Observers/Product.php](packages/Webkul/ElasticSearch/src/Observers/Product.php)
- [packages/Webkul/Installer/src/Console/Commands/Installer.php](packages/Webkul/Installer/src/Console/Commands/Installer.php)

</details>



The Category Management system in UnoPim enables the creation, organization, and management of hierarchical product categories. This document covers the structure of categories, their storage, associated fields, and integration with ElasticSearch for efficient searching and filtering.

For information about products and how they relate to categories, see [Product Management](#5).

## Overview

Categories in UnoPim provide the organizational structure for products with the following key features:

- Hierarchical tree structure with unlimited nesting levels
- Custom category fields for storing additional metadata
- Locale-specific category information for multilingual support
- ElasticSearch integration for high-performance search
- Administrative interface through CategoryDataGrid

## Category Data Model

Categories are structured hierarchically, with each category optionally having a parent category, creating a tree structure.

### Category Structure Diagram

```mermaid
graph TD
    Category -->|"parent_id"| Category
    Category -->|"has"| AdditionalData["additional_data (JSON)"]
    AdditionalData -->|"contains"| LocaleSpecific["locale_specific values"]
    AdditionalData -->|"contains"| Common["common values"]
    Category -->|"uses"| CategoryField["CategoryField"]
    CategoryField -->|"has"| FieldOptions["CategoryFieldOption"]
```

Sources:
- `packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php`

### Category Data Storage

Category data is stored in several related tables:

| Table | Purpose |
|-------|---------|
| categories | Core category data (ID, code, parent ID, additional_data) |
| category_fields | Custom fields that can be added to categories |
| category_field_options | Options for select-type category fields |
| category_field_translations | Translated names for category fields |
| category_field_option_translations | Translated labels for field options |

The `additional_data` column in the categories table is a JSON field with the following structure:

```json
{
  "common": {
    "field_code_1": "value",
    "field_code_2": "value"
  },
  "locale_specific": {
    "en_US": {
      "name": "English Name",
      "field_code_3": "English Value"
    },
    "fr_FR": {
      "name": "French Name",
      "field_code_3": "French Value"
    }
  }
}
```

Sources:
- `packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php:1-46`

## Category Fields

Category fields allow administrators to define custom attributes for categories, similar to product attributes but specific to categories.

### Supported Field Types

UnoPim supports multiple field types for categories:

| Field Type | Description |
|------------|-------------|
| text | Single-line text field |
| textarea | Multi-line text field (with optional WYSIWYG) |
| boolean | True/false field |
| select | Dropdown selection field with options |
| multiselect | Multiple selection field with options |
| datetime | Date and time field |
| date | Date-only field |
| image | Image upload field |
| file | File upload field |
| checkbox | Multiple checkbox field with options |

### Field Configuration Options

Each category field can be configured with the following properties:

- `code`: Unique identifier for the field
- `type`: Field type from the supported types
- `validation`: Optional validation rules (email, number, url, decimal, regex)
- `regex_pattern`: Custom regex pattern when validation is set to "regex"
- `is_required`: Whether the field is required
- `is_unique`: Whether the field value must be unique across categories
- `value_per_locale`: Whether the field stores different values per locale
- `enable_wysiwyg`: For textarea fields, enables rich text editing
- `section`: Where to display the field in the admin UI (left or right)

Sources:
- `packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryFieldTest.php:133-159`
- `packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php:92-246`

## Category DataGrid

The CategoryDataGrid provides the interface for viewing and managing categories in the admin UI, offering:

- Tabular display of categories
- Search functionality by name or code
- Filtering and sorting capabilities
- Actions for editing and deleting categories
- Mass actions for bulk operations

### DataGrid Implementation

The CategoryDataGrid is configured with the following properties:

```php
protected $primaryColumn = 'category_id';
protected $sortColumn = 'name';
protected $sortOrder = 'asc';
protected $extraFilters = ['locales'];
```

The grid displays three main columns:
- Display name (showing full hierarchical path)
- Category name
- Category code

Sources:
- `packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:12-107`
- `packages/Webkul/DataGrid/src/DataGrid.php`

## ElasticSearch Integration

Categories are indexed in ElasticSearch for improved search performance, especially with large category sets.

### Category ElasticSearch Integration Flow

```mermaid
graph TD
    CategoryController -->|"create/update/delete"| CategoryRepository
    CategoryRepository -->|"save"| CategoryModel["Category Model"]
    CategoryModel -->|"fires events"| CategoryObserver
    CategoryObserver -->|"index document"| ElasticSearch["ElasticSearch Index"]
    IndexCommand["unopim:category:index"] -->|"rebuild index"| ElasticSearch
    ClearCommand["unopim:elastic:clear"] -->|"delete index"| ElasticSearch
    CategoryDataGrid -->|"search"| ElasticSearch
    ElasticSearch -->|"results"| CategoryDataGrid
```

Sources:
- `packages/Webkul/ElasticSearch/src/Observers/Category.php`
- `packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php`
- `packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php`

### Indexing Process

Categories are indexed in ElasticSearch through three mechanisms:

1. **Automatic Indexing**: When categories are created, updated, or deleted, observers automatically update the ElasticSearch index
2. **Bulk Indexing**: The `unopim:category:index` command performs full indexing of all categories
3. **Index Clearing**: The `unopim:elastic:clear` command removes existing indices

The ElasticSearch category index includes:
- Basic category data (id, code)
- Locale-specific category names
- Additional data in the correct structure for efficient searching
- Parent-child relationships

Sources:
- `packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php:25-249`
- `packages/Webkul/ElasticSearch/src/Observers/Category.php:10-73`

### Search Implementation

When ElasticSearch is enabled, the CategoryDataGrid uses it for searching and filtering:

```php
public function processRequest(): void
{
    if (! config('elasticsearch.enabled')) {
        parent::processRequest();
        return;
    }
    
    // ElasticSearch query processing
    // ...
}
```

The implementation provides:
- Filtering by category name and code
- Full-text search capability
- Proper handling of locale-specific data
- Fallback to database queries when ElasticSearch is disabled

Sources:
- `packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:160-219`
- `packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php:224-335`

## Category Management Operations

### Database Operations

The CategoryController (`CategoryController.php`) handles all CRUD operations:

- **List Categories**: `index()` method displays the category DataGrid
- **Create Category**: `create()` and `store()` methods handle category creation
- **Edit Category**: `edit()` and `update()` methods handle category editing
- **Delete Category**: `destroy()` method handles single category deletion
- **Mass Delete**: `massDestroy()` method handles bulk deletion

### Category Validation

Categories are validated during creation and updates with these rules:

- Category codes must be unique
- Required fields must have values
- Field values must match their validation rules
- Unique fields must have unique values across categories
- Locale-specific values are properly stored and don't overwrite values in other locales
- File and image uploads must meet security requirements
- Root categories for channels cannot be deleted or have parents changed

Sources:
- `packages/Webkul/Admin/src/Http/Controllers/Catalog/CategoryController.php:32-255`
- `packages/Webkul/Admin/tests/Feature/Catalog/CategoryValuesTest.php:48-67`

## Command Line Tools

UnoPim provides several CLI commands for category management:

| Command | Purpose |
|---------|---------|
| `unopim:category:index` | Index all categories into ElasticSearch |
| `unopim:elastic:clear` | Clear the ElasticSearch index |
| `unopim:install` | Initial setup including category indexing |

Sources:
- `packages/Webkul/ElasticSearch/src/Console/Command/CategoryIndexer.php:17-252`
- `packages/Webkul/ElasticSearch/src/Console/Command/Reindexer.php:11-87`
- `packages/Webkul/Installer/src/Console/Commands/Installer.php:139-144`

## API Integration

Category Management provides API endpoints with access controlled by the ACL system:

| Permission | Description |
|------------|-------------|
| `api.catalog.categories` | General category access |
| `api.catalog.categories.create` | Create categories |
| `api.catalog.categories.edit` | Edit categories |

Sources:
- `packages/Webkul/AdminApi/src/Config/api-acl.php:86-98`

## Configuration

ElasticSearch integration is configured through environment variables and the `elasticsearch.php` configuration file:

```php
'enabled'    => env('ELASTICSEARCH_ENABLED', false) == 'true' ? true : false,
'prefix'     => env('ELASTICSEARCH_INDEX_PREFIX', env('APP_NAME')),
```

When enabled, category operations automatically use ElasticSearch for improved performance.

Sources:
- `config/elasticsearch.php:1-77`
- `packages/Webkul/Core/src/ElasticSearch.php`

The Category Management system provides a flexible and powerful way to organize products, with support for hierarchical structures, custom fields, multi-language content, and efficient search capabilities through ElasticSearch integration.

---

