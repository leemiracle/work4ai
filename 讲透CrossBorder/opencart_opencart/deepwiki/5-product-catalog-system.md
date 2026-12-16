<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 5 Product Catalog System · fetched 2026-11-17 -->

# Product Catalog System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/catalog/product.php](upload/admin/controller/catalog/product.php)
- [upload/admin/model/catalog/attribute.php](upload/admin/model/catalog/attribute.php)
- [upload/admin/model/catalog/category.php](upload/admin/model/catalog/category.php)
- [upload/admin/model/catalog/download.php](upload/admin/model/catalog/download.php)
- [upload/admin/model/catalog/filter.php](upload/admin/model/catalog/filter.php)
- [upload/admin/model/catalog/information.php](upload/admin/model/catalog/information.php)
- [upload/admin/model/catalog/manufacturer.php](upload/admin/model/catalog/manufacturer.php)
- [upload/admin/model/catalog/option.php](upload/admin/model/catalog/option.php)
- [upload/admin/model/catalog/product.php](upload/admin/model/catalog/product.php)
- [upload/admin/model/catalog/subscription_plan.php](upload/admin/model/catalog/subscription_plan.php)
- [upload/admin/model/cms/article.php](upload/admin/model/cms/article.php)
- [upload/admin/model/cms/topic.php](upload/admin/model/cms/topic.php)
- [upload/admin/model/customer/custom_field.php](upload/admin/model/customer/custom_field.php)
- [upload/admin/model/customer/customer_group.php](upload/admin/model/customer/customer_group.php)
- [upload/admin/view/template/catalog/product_form.twig](upload/admin/view/template/catalog/product_form.twig)
- [upload/catalog/controller/information/contact.php](upload/catalog/controller/information/contact.php)
- [upload/catalog/controller/product/category.php](upload/catalog/controller/product/category.php)
- [upload/catalog/controller/product/compare.php](upload/catalog/controller/product/compare.php)
- [upload/catalog/controller/product/manufacturer.php](upload/catalog/controller/product/manufacturer.php)
- [upload/catalog/controller/product/product.php](upload/catalog/controller/product/product.php)
- [upload/catalog/controller/product/search.php](upload/catalog/controller/product/search.php)
- [upload/catalog/controller/product/special.php](upload/catalog/controller/product/special.php)
- [upload/catalog/model/catalog/product.php](upload/catalog/model/catalog/product.php)
- [upload/system/library/cart/cart.php](upload/system/library/cart/cart.php)

</details>



The Product Catalog System is the central engine of OpenCart, responsible for managing the lifecycle of products, categories, manufacturers, and attributes. It provides the administrative tools to define complex product structures and the frontend logic to display them to customers.

## System Overview

The system bridges the administrative backend with the customer-facing storefront through a series of specialized models and controllers.

### Code-to-Entity Mapping
The following diagram maps high-level catalog concepts to their primary implementing classes in the codebase.

```mermaid
flowchart LR
    subgraph "Natural Language Concepts"
        Product["Products"]
        Category["Categories"]
        Brand["Manufacturers"]
        Spec["Attributes"]
        Choice["Options"]
        Filter["Filters"]
    end

    subgraph "Code Entity Space (Admin)"
        A_Prod["Opencart\\Admin\\Model\\Catalog\\Product"]
        A_Cat["Opencart\\Admin\\Model\\Catalog\\Category"]
        A_Man["Opencart\\Admin\\Model\\Catalog\\Manufacturer"]
        A_Attr["Opencart\\Admin\\Model\\Catalog\\Attribute"]
        A_Opt["Opencart\\Admin\\Model\\Catalog\\Option"]
        A_Filter["Opencart\\Admin\\Model\\Catalog\\Filter"]
    end

    subgraph "Code Entity Space (Catalog)"
        C_Prod["Opencart\\Catalog\\Model\\Catalog\\Product"]
        C_Cat["Opencart\\Catalog\\Model\\Catalog\\Category"]
        C_Man["Opencart\\Catalog\\Model\\Catalog\\Manufacturer"]
    end

    Product <--> A_Prod
    Category <--> A_Cat
    Brand <--> A_Man
    Spec <--> A_Attr
    Choice <--> A_Opt
    Filter <--> A_Filter

    A_Prod -.-> C_Prod
    A_Cat -.-> C_Cat
    A_Man -.-> C_Man
```
Sources: 
- [upload/admin/model/catalog/product.php:10-10]()
- [upload/catalog/model/catalog/product.php:10-10]()
- [upload/admin/model/catalog/category.php:10-10]()
- [upload/catalog/model/catalog/category.php:62-62]()
- [upload/admin/model/catalog/manufacturer.php]()
- [upload/catalog/model/catalog/manufacturer.php]()
- [upload/admin/model/catalog/attribute.php]()
- [upload/admin/model/catalog/option.php]()
- [upload/admin/model/catalog/filter.php:10-10]()

---

## Core Components

### 1. Admin Product Management
The admin system handles the creation and complex relationships of products. This includes the "Master/Variant" system where a master product acts as a template for multiple variations (e.g., different sizes or colors), each having its own SKU and stock level [upload/admin/model/catalog/product.php:58-61]().

**Key Features:**
*   **Data Persistence:** Managed via `addProduct` [upload/admin/model/catalog/product.php:58-58]() and `editProduct`.
*   **Relationship Mapping:** Links products to categories [upload/admin/model/catalog/product.php:81-86](), filters [upload/admin/model/catalog/product.php:89-93](), and stores [upload/admin/model/catalog/product.php:96-100]().
*   **Variant Overrides:** Uses JSON fields `variant` and `override` in the database to manage differences between master and variant products [upload/admin/model/catalog/product.php:59-59]().

For details, see [Admin Product Management](#5.1).

### 2. Frontend Product Display
The storefront controllers aggregate data from various models to render product pages and listing grids. The `Opencart\Catalog\Controller\Product\Product` class handles the main product view [upload/catalog/controller/product/product.php:8-8](), while `Opencart\Catalog\Controller\Product\Category` manages listing pages [upload/catalog/controller/product/category.php:8-8]().

**Key Features:**
*   **Price Pipeline:** Calculates final prices by checking for discounts [upload/catalog/model/catalog/product.php:25-25]() and specials [upload/catalog/model/catalog/product.php:27-38]().
*   **Breadcrumbs:** Dynamically generated based on the category path [upload/catalog/controller/product/product.php:51-102]().
*   **Stock Validation:** Performed during the display and "Add to Cart" actions [upload/system/library/cart/cart.php:82-85]().

For details, see [Frontend Product Display](#5.2).

### 3. CMS — Blog and Articles
OpenCart includes a built-in CMS for content marketing. It utilizes a similar MVC structure to the product catalog, allowing for hierarchical "Topics" (similar to categories) and "Articles" (similar to products) [upload/admin/model/cms/article.php:2-2]().

**Key Features:**
*   **Content Organization:** Articles can be assigned to multiple topics [upload/admin/controller/cms/article.php:2-2]().
*   **Engagement:** Supports a comment system with moderation [upload/admin/model/cms/article.php:2-2]().

For details, see [CMS — Blog and Articles](#5.3).

---

## Data Interaction Flow

The following diagram illustrates how a product request is fulfilled in the storefront, showing the interaction between the controller, models, and system libraries.

```mermaid
sequenceDiagram
    participant C as "Catalog\\Controller\\Product\\Product"
    participant M as "Catalog\\Model\\Catalog\\Product"
    participant DB as "Database"
    participant L as "System\\Library\\Cart\\Cart"

    C->>M: getProduct(product_id) [upload/catalog/controller/product/product.php:26-26]
    M->>DB: SELECT DISTINCT ... FROM product [upload/catalog/model/catalog/product.php:81-81]
    DB-->>M: Raw Row Data
    M->>M: Parse JSON variant/override [upload/catalog/model/catalog/product.php:86-87]
    M-->>C: Formatted Product Array
    
    Note over C,L: When Customer adds to cart
    C->>L: add(product_id, quantity, option) [upload/catalog/controller/checkout/cart.php:100-100]
    L->>DB: SELECT * FROM product_to_store [upload/system/library/cart/cart.php:82-82]
    L->>L: Calculate Option Price Prefixes [upload/system/library/cart/cart.php:118-134]
    L->>DB: INSERT INTO cart [upload/system/library/cart/cart.php:200-200]
```
Sources:
- [upload/catalog/model/catalog/product.php:80-96]()
- [upload/system/library/cart/cart.php:75-145]()
- [upload/catalog/controller/product/product.php:26-26]()

---

## Category Hierarchy and Paths
OpenCart uses a **Closure Table** pattern to manage hierarchical category data efficiently. This allows for complex nesting while maintaining fast retrieval of full paths for breadcrumbs and SEO URLs.

| Method | Purpose | File |
| :--- | :--- | :--- |
| `addPath()` | Inserts ancestor-descendant relationships | [upload/admin/model/catalog/category.php:49-49]() |
| `repairCategories()` | Rebuilds the path table to fix hierarchy errors | [upload/admin/model/catalog/category.php:182-182]() |
| `getCategory()` | Retrieves category details including meta tags | [upload/catalog/model/catalog/category.php:64-64]() |

Sources:
- [upload/admin/model/catalog/category.php:45-54]()
- [upload/catalog/controller/product/category.php:64-72]()

---

