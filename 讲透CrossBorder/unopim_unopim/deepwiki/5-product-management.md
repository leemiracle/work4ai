<!-- source: DeepWiki mcp.deepwiki.com · repo unopim/unopim · page 5 Product Management · fetched 2026-11-17 -->

# Product Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php)
- [packages/Webkul/Admin/src/Http/Middleware/EnsureChannelLocaleIsValid.php](packages/Webkul/Admin/src/Http/Middleware/EnsureChannelLocaleIsValid.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar.blade.php)
- [packages/Webkul/Admin/src/Routes/catalog-routes.php](packages/Webkul/Admin/src/Routes/catalog-routes.php)
- [packages/Webkul/Admin/tests/Feature/Acl/Catalog/ProductAclTest.php](packages/Webkul/Admin/tests/Feature/Acl/Catalog/ProductAclTest.php)
- [packages/Webkul/Admin/tests/Feature/Catalog/ProductTest.php](packages/Webkul/Admin/tests/Feature/Catalog/ProductTest.php)
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/Product/Exporter.php](packages/Webkul/DataTransfer/src/Helpers/Exporters/Product/Exporter.php)
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Category/Importer.php](packages/Webkul/DataTransfer/src/Helpers/Importers/Category/Importer.php)
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php](packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php)
- [packages/Webkul/HistoryControl/src/Presenters/BooleanPresenter.php](packages/Webkul/HistoryControl/src/Presenters/BooleanPresenter.php)
- [packages/Webkul/Product/src/Models/Product.php](packages/Webkul/Product/src/Models/Product.php)

</details>



This document details the Product Management module of UnoPim, a core component that handles all product-related operations including creation, modification, categorization, and attribute management. For information about configurable products specifically, see [Product Types](#5.1).

## 1. Product Management Architecture

The Product Management module allows users to create, update, search, and manage products through both the Admin UI and API interfaces. It integrates with several other UnoPim components including Category Management, Attribute Management, and ElasticSearch.

```mermaid
flowchart TB
    subgraph "Admin Interface"
        AdminUI["Admin UI"]
        ProductDataGrid["Product DataGrid"]
        ProductForms["Product Forms"]
    end

    subgraph "Product Management Core"
        ProductController["ProductController"]
        ProductRepository["ProductRepository"]
        ProductValidator["ProductValuesValidator"]
        ProductModel["Product Model"]
        ProductType["Product Type Classes"]
    end

    subgraph "Supporting Systems"
        AttributeFamily["Attribute Family"]
        ES["ElasticSearch"]
        ImportExport["Data Transfer"]
        Categories["Category Management"]
    end

    AdminUI --> ProductDataGrid
    AdminUI --> ProductForms
    ProductDataGrid --> ProductController
    ProductForms --> ProductController
    
    ProductController --> ProductRepository
    ProductController --> ProductValidator
    ProductRepository --> ProductModel
    ProductModel --> ProductType
    
    ProductModel --> AttributeFamily
    ProductModel <--> ES
    ProductRepository <--> ImportExport
    ProductModel <--> Categories
```

Sources: 
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php:1-389]()
- [packages/Webkul/Product/src/Models/Product.php:1-333]()

## 2. Product Data Structure

Products in UnoPim are designed with a flexible attribute system, allowing for different product types and variations.

```mermaid
classDiagram
    class Product {
        +id: int
        +type: string
        +attribute_family_id: int
        +sku: string
        +parent_id: int
        +status: boolean
        +values: array
        +created_at: datetime
        +updated_at: datetime
    }
    
    class AttributeFamily {
        +id: int
        +code: string
        +name: string
    }
    
    class Attribute {
        +id: int
        +code: string
        +name: string
        +type: string
        +validation: string
    }
    
    class SuperAttribute {
        +product_id: int
        +attribute_id: int
    }
    
    class ProductImage {
        +id: int
        +product_id: int
        +path: string
        +position: int
    }
    
    Product "1" --> "1" AttributeFamily: belongs to
    Product "1" --> "0..1" Product: parent
    Product "1" --> "*" Product: variants
    Product "1" --> "*" ProductImage: has
    Product "*" --> "*" Attribute: super_attributes
    SuperAttribute --* Product: belongs to
    SuperAttribute --* Attribute: references
```

Sources: 
- [packages/Webkul/Product/src/Models/Product.php:32-333]()
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php:23-49]()

### 2.1 Product Types

UnoPim supports multiple product types, each with different behaviors and attributes:

| Type | Description | Characteristics |
|------|-------------|-----------------|
| Simple | Basic product type | Standard product with no variants |
| Configurable | Products with variants | Has child products as variants, with super attributes |
| Virtual | Non-physical items | Similar to simple but without shipping requirements |
| Downloadable | Digital products | Includes downloadable files |

The type system is extensible through configuration in `product_types`.

Sources:
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php:32-59]()
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php:242-252]()

### 2.2 Product Values Structure

Product attributes and values are stored in a structured format that handles:

- Common values (shared across all channels and locales)
- Channel-specific values
- Locale-specific values
- Channel-locale-specific values

```mermaid
flowchart TD
    ProductValues["Product Values"]
    
    CommonValues["Common Values"]
    ChannelValues["Channel Specific Values"]
    LocaleValues["Locale Specific Values"]
    ChannelLocaleValues["Channel-Locale Specific Values"]
    
    ProductValues --> CommonValues
    ProductValues --> ChannelValues
    ProductValues --> LocaleValues
    ProductValues --> ChannelLocaleValues
    
    subgraph "Example"
        Common["name: 'Basic T-Shirt'
        sku: 'BTS-001'
        status: true"]
        
        Channel["price: 
        - USD: 19.99 (default_channel)
        - USD: 24.99 (alternate_channel)"]
        
        Locale["description:
        - 'Cotton T-Shirt...' (en)
        - 'Camiseta de algodón...' (es)"]
    end
    
    CommonValues -.-> Common
    ChannelValues -.-> Channel
    LocaleValues -.-> Locale
```

Sources:
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/Product/Exporter.php:215-278]()
- [packages/Webkul/Product/src/Models/Product.php:184-241]()

## 3. Product Management Operations

### 3.1 Creating Products

Creating a product in UnoPim involves multiple steps:

1. Selecting a product type (simple, configurable, etc.)
2. Selecting an attribute family
3. Providing a unique SKU
4. For configurable products, selecting super attributes
5. Creating the base product, then filling in attribute values

The creation process differs based on the product type, with configurable products requiring additional steps to define variants.

```mermaid
sequenceDiagram
    participant User
    participant AdminUI as Admin UI
    participant Controller as ProductController
    participant Repo as ProductRepository
    
    User->>AdminUI: Select product type & family
    User->>AdminUI: Enter SKU
    
    alt Is Configurable Product
        AdminUI->>Controller: Request configurable attributes
        Controller->>AdminUI: Return available attributes
        User->>AdminUI: Select configurable attributes
    end
    
    User->>AdminUI: Submit create form
    AdminUI->>Controller: store() request
    Controller->>Repo: create() with basic data
    Repo-->>Controller: Return new product
    Controller-->>AdminUI: Redirect to edit page
    AdminUI->>User: Display edit form for details
```

Sources:
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php:73-145]()
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php:194-384]()

### 3.2 Updating Products

The update process includes:

1. Validation of product data
2. Checking uniqueness constraints for configurable variants
3. Special handling for different product types
4. Updating associated data (images, variants, etc.)

For configurable products, the system validates that variant attribute combinations are unique.

Sources:
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php:160-226]()
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php:1-545]()

### 3.3 Product Search and Listing

Products are displayed and managed through a DataGrid component that provides:

- Pagination
- Sorting
- Filtering
- Mass actions (deletion, status update)
- Export functionality

ElasticSearch integration provides efficient searching and filtering capabilities.

Sources:
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php:1-62]()
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php:34-189]()

## 4. Product Import/Export

UnoPim provides robust import and export functionality for products through the Data Transfer module.

### 4.1 Product Import

The import process handles:

1. Parsing of CSV/Excel data
2. Validation of product data
3. Creation of new products or updating existing ones
4. Handling of configurable products and their variants
5. Error reporting

```mermaid
flowchart TB
    Import["Import File"]
    Validation["Data Validation"]
    Batching["Batching"]
    Processing["Batch Processing"]
    Products["Product Database"]
    
    Import --> Validation
    Validation --> Batching
    Batching --> Processing
    Processing --> Products
    
    subgraph "Validation Steps"
        ValidateSKU["Validate SKU"]
        ValidateType["Validate Product Type"]
        ValidateFamily["Validate Attribute Family"]
        ValidateAttributes["Validate Attributes"]
        ValidateUniqueness["Validate Uniqueness"]
    end
    
    Validation --> ValidateSKU
    Validation --> ValidateType
    Validation --> ValidateFamily
    Validation --> ValidateAttributes
    Validation --> ValidateUniqueness
```

Sources:
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Product/Importer.php:216-901]()

### 4.2 Product Export

The export process:

1. Retrieves products with related data
2. Formats data according to export options
3. Handles multi-locale and multi-channel data
4. Includes attribute values, category information, and product relationships
5. Generates downloadable files

Sources:
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/Product/Exporter.php:51-319]()

## 5. Product Management UI

The Admin UI provides a comprehensive interface for managing products:

### 5.1 Product Listing

The product listing page shows:
- Product ID, SKU, and attribute family
- Product type and status
- Action buttons for edit, copy, and delete operations
- Mass action capabilities (delete, status update)
- Filter and search functionality

Sources:
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php:1-400]()

### 5.2 Product Creation Form

The product creation form includes:
1. Product type selection
2. Attribute family selection
3. SKU input with validation
4. For configurable products, selection of configurable attributes

Sources:
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php:194-377]()

### 5.3 Product Edit Form

The product edit interface varies by product type:

- For simple products: Basic attribute form
- For configurable products: Variant management interface
- For all products: Shared sections (categories, attributes, images)

For configurable products, the UI allows:
- Creating new variants
- Editing variant attributes
- Mass updating variants
- Removing variants

Sources:
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php:1-545]()

## 6. API Endpoints

The system provides REST API endpoints for product management:

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admin/catalog/products` | List products |
| POST | `/admin/catalog/products/create` | Create a product |
| GET | `/admin/catalog/products/edit/{id}` | Get product for editing |
| PUT | `/admin/catalog/products/edit/{id}` | Update a product |
| DELETE | `/admin/catalog/products/edit/{id}` | Delete a product |
| POST | `/admin/catalog/products/copy/{id}` | Copy a product |
| POST | `/admin/catalog/products/mass-update` | Update multiple products |
| POST | `/admin/catalog/products/mass-delete` | Delete multiple products |
| GET | `/admin/catalog/products/search` | Search products |
| POST | `/admin/catalog/products/check-variant` | Check variant uniqueness |

Sources:
- [packages/Webkul/Admin/src/Routes/catalog-routes.php:139-159]()
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php:337-388]()

## 7. Security and Permissions

Product management operations are protected by permissions:

- `catalog.products`: View products
- `catalog.products.create`: Create products
- `catalog.products.edit`: Edit products
- `catalog.products.delete`: Delete products
- `catalog.products.copy`: Copy products

Access control checks are performed on all product management routes.

Sources:
- [packages/Webkul/Admin/tests/Feature/Acl/Catalog/ProductAclTest.php:3-99]()
- [packages/Webkul/Admin/src/Resources/views/catalog/products/index.blade.php:17-27]()

## 8. Integration with Other Systems

The Product Management module integrates with several other UnoPim components:

### 8.1 Category Integration

Products can be assigned to multiple categories. The system maintains relationships between products and categories.

### 8.2 Attribute Management Integration

Products use attribute families and attribute sets defined in the Attribute Management system. Product validation and structure depend on these attributes.

### 8.3 ElasticSearch Integration

Products are indexed in ElasticSearch for efficient searching and filtering. The system maintains synchronization between the database and the search index.

### 8.4 Channel and Locale Integration

Product data supports multiple channels and locales, with specific values for each combination as needed.

```mermaid
flowchart TD
    ProductMgmt["Product Management"]
    
    CategoryMgmt["Category Management"]
    AttributeMgmt["Attribute Management"]
    ElasticSearch["ElasticSearch"]
    ChannelMgmt["Channel Management"]
    LocaleMgmt["Locale Management"]
    DataTransfer["Data Transfer"]
    
    ProductMgmt <--> CategoryMgmt
    ProductMgmt <--> AttributeMgmt
    ProductMgmt <--> ElasticSearch
    ProductMgmt <--> ChannelMgmt
    ProductMgmt <--> LocaleMgmt
    ProductMgmt <--> DataTransfer
    
    subgraph "Integration Points"
        CatAssignment["Category Assignment"]
        AttrValidation["Attribute Validation"]
        SearchIndex["Search Indexing"]
        LocalizedContent["Localized Content"]
        ChannelPricing["Channel-specific Pricing"]
        ImportExport["Import/Export"]
    end
    
    ProductMgmt --> CatAssignment
    ProductMgmt --> AttrValidation
    ProductMgmt --> SearchIndex
    ProductMgmt --> LocalizedContent
    ProductMgmt --> ChannelPricing
    ProductMgmt --> ImportExport
```

Sources:
- [packages/Webkul/Admin/src/Http/Middleware/EnsureChannelLocaleIsValid.php:1-48]()
- [packages/Webkul/DataTransfer/src/Helpers/Exporters/Product/Exporter.php:215-278]()

---

