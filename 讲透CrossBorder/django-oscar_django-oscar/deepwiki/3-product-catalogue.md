<!-- source: DeepWiki mcp.deepwiki.com · repo django-oscar/django-oscar · page 3 Product Catalogue · fetched 2026-11-17 -->

# Product Catalogue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/ref/glossary.rst](docs/source/ref/glossary.rst)
- [docs/source/ref/signals.rst](docs/source/ref/signals.rst)
- [docs/source/releases/v0.7.rst](docs/source/releases/v0.7.rst)
- [docs/source/topics/modelling_your_catalogue.rst](docs/source/topics/modelling_your_catalogue.rst)
- [src/oscar/apps/catalogue/abstract_models.py](src/oscar/apps/catalogue/abstract_models.py)
- [src/oscar/apps/catalogue/managers.py](src/oscar/apps/catalogue/managers.py)
- [src/oscar/apps/catalogue/migrations/0012_auto_20170609_1902.py](src/oscar/apps/catalogue/migrations/0012_auto_20170609_1902.py)
- [src/oscar/apps/catalogue/product_attributes.py](src/oscar/apps/catalogue/product_attributes.py)
- [src/oscar/templates/oscar/catalogue/detail.html](src/oscar/templates/oscar/catalogue/detail.html)
- [tests/integration/catalogue/test_attributes.py](tests/integration/catalogue/test_attributes.py)
- [tests/integration/catalogue/test_product.py](tests/integration/catalogue/test_product.py)
- [tests/unit/catalogue/test_managers.py](tests/unit/catalogue/test_managers.py)
- [tests/unit/catalogue/test_product_attributes.py](tests/unit/catalogue/test_product_attributes.py)
- [tests/unit/fixtures/productattributes.json](tests/unit/fixtures/productattributes.json)

</details>



The Product Catalogue system is the core component of Django Oscar that manages all product data, including product information, categorization, and attributes. It provides a flexible foundation for modeling various types of products in an e-commerce store. The catalogue system is designed to handle complex product structures, rich attributes, and efficient categorization.

For information about how products are priced and made available for purchase, see the Partner and Strategy system ([Partners and Fulfillment](#7)).

## Core Models

The catalogue system revolves around several key models that work together to represent products and their organization.

```mermaid
graph TD
    subgraph "Core Catalogue Models"
        ProductClass["AbstractProductClass
        - name, slug
        - requires_shipping
        - track_stock"]

        Product["AbstractProduct
        - title, description
        - structure
        - product_class
        - parent
        - categories
        - attributes"]

        Category["AbstractCategory
        - name, description
        - image
        - slug, is_public
        - ancestors_are_public"]

        ProductCategory["ProductCategory
        - product
        - category"]

        ProductAttribute["AbstractProductAttribute
        - name, code
        - product_class
        - type
        - required"]

        ProductAttributeValue["AbstractProductAttributeValue
        - product
        - attribute
        - value_*"]

        ProductRecommendation["AbstractProductRecommendation
        - primary
        - recommendation
        - ranking"]

        AttributeOption["AbstractAttributeOption
        - group
        - option"]

        AttributeOptionGroup["AbstractAttributeOptionGroup
        - name"]

        ProductClass --"has many"-->ProductAttribute
        ProductClass --"has many products"-->Product
        Product --"has many"-->ProductAttributeValue
        ProductAttributeValue --"belongs to"-->ProductAttribute
        ProductAttributeValue --"belongs to"-->Product
        Product --"has many"-->ProductCategory
        ProductCategory --"belongs to"-->Category
        Product --"has many"-->ProductRecommendation
        ProductAttribute --"may use"-->AttributeOptionGroup
        AttributeOptionGroup --"has many"-->AttributeOption
    end
```

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:82-126]()
- [src/oscar/apps/catalogue/abstract_models.py:127-332]()
- [src/oscar/apps/catalogue/abstract_models.py:334-355]()
- [src/oscar/apps/catalogue/abstract_models.py:358-921]()
- [src/oscar/apps/catalogue/abstract_models.py:922-954]()
- [src/oscar/apps/catalogue/abstract_models.py:957-1057]()

### ProductClass

The `AbstractProductClass` defines a type of product (e.g., Books, DVDs, Clothing) and determines which attributes can be associated with products of this class [src/oscar/apps/catalogue/abstract_models.py:82-91]().

```
Key fields:
- name: Name of the product class
- slug: URL-friendly name [src/oscar/apps/catalogue/abstract_models.py:94-94]()
- requires_shipping: Whether products require shipping [src/oscar/apps/catalogue/abstract_models.py:98-98]()
- track_stock: Whether stock levels should be tracked [src/oscar/apps/catalogue/abstract_models.py:102-102]()
- options: Product options (e.g., size, color) [src/oscar/apps/catalogue/abstract_models.py:108-110]()
```

At least one product class must be created when setting up a new Oscar deployment [src/oscar/apps/catalogue/abstract_models.py:87-88](). For details, see [Product Models](#3.1).

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:82-124]()

### Product

The `AbstractProduct` model is the core of the catalogue, representing individual products that can be purchased [src/oscar/apps/catalogue/abstract_models.py:358-360]().

```
Key fields:
- structure: Whether standalone, parent, or child [src/oscar/apps/catalogue/abstract_models.py:408-413]()
- title: Product name [src/oscar/apps/catalogue/abstract_models.py:417-417]()
- upc: Universal Product Code [src/oscar/apps/catalogue/abstract_models.py:415-415]()
- product_class: Type of product [src/oscar/apps/catalogue/abstract_models.py:422-424]()
- parent: Parent product (for child products) [src/oscar/apps/catalogue/abstract_models.py:426-429]()
```

Products have a flexible structure that allows for complex relationships, such as parent-child variations. For details, see [Product Models](#3.1).

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:358-921]()

### Category

The `AbstractCategory` model provides a hierarchical organization for products using `django-treebeard` [src/oscar/apps/catalogue/abstract_models.py:127-133]().

```
Key fields:
- name: Category name [src/oscar/apps/catalogue/abstract_models.py:140-140]()
- slug: URL-friendly name [src/oscar/apps/catalogue/abstract_models.py:157-157]()
- is_public: Whether this category appears in search/catalogue [src/oscar/apps/catalogue/abstract_models.py:166-171]()
```

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:127-332]()

## Product Structure

Django Oscar supports three types of product structures to handle various e-commerce scenarios [src/oscar/apps/catalogue/abstract_models.py:373-395]():

```mermaid
graph TD
    subgraph "Product Structure Logic"
        Standalone["STANDALONE
        - Title & Class required
        - No parent"]

        Parent["PARENT
        - Title & Class required
        - Has children
        - No stock records"]

        Child["CHILD
        - Has parent
        - Inherits Class
        - Has stock records"]

        Standalone --"is type of"--> AbstractProduct
        Parent --"is type of"--> AbstractProduct
        Child --"is type of"--> AbstractProduct
        Parent --"has many"--> Child
        Child --"belongs to"--> Parent
    end
```

1. **Standalone Products**: Independent products with no variants.
2. **Parent Products**: Represent a group of related products; cannot have stock records [src/oscar/apps/catalogue/abstract_models.py:381-381]().
3. **Child Products**: Specific versions of a parent product; inherit product class from parent [src/oscar/apps/catalogue/abstract_models.py:586-588]().

For details, see [Product Models](#3.1).

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:373-395]()
- [tests/integration/catalogue/test_product.py:81-191]()

## Attribute System

The attribute system enables flexible product specifications using an EAV (Entity-Attribute-Value) pattern [src/oscar/apps/catalogue/product_attributes.py:61-64]().

```mermaid
graph TD
    subgraph "Attribute Code Space"
        ProductClass["AbstractProductClass"]
        ProductAttribute["AbstractProductAttribute
        - type (text, integer, etc)"]
        ProductAttributeValue["AbstractProductAttributeValue
        - value_{type}"]
        
        Product["AbstractProduct
        - attr (ProductAttributesContainer)"]

        ProductClass --"defines"--> ProductAttribute
        Product --"has values via"--> ProductAttributeValue
        ProductAttributeValue --"maps to"--> ProductAttribute
        Product --"accesses via"--> Product["product.attr.code"]
    end
```

1. **Attribute Definition**: Attributes are defined at the `ProductClass` level [src/oscar/apps/catalogue/abstract_models.py:123-124]().
2. **Attribute Access**: Products access attributes through the `attr` property, managed by `ProductAttributesContainer` [src/oscar/apps/catalogue/product_attributes.py:61-72]().
3. **Inheritance**: Child products can access and override parent attribute values [src/oscar/apps/catalogue/abstract_models.py:644-647]().

For details, see [Product Attributes](#3.2).

Sources:
- [src/oscar/apps/catalogue/product_attributes.py:61-325]()
- [src/oscar/apps/catalogue/abstract_models.py:957-1057]()

## Query Optimization and Search

The catalogue system includes specialized query methods in `ProductQuerySet` to optimize database access [src/oscar/apps/catalogue/managers.py:73-74]().

- **`browsable()`**: Excludes non-canonical (child) and non-public products [src/oscar/apps/catalogue/managers.py:117-121]().
- **`prefetch_attribute_values()`**: Prefetches attribute values for products and their parents in a single pass [src/oscar/apps/catalogue/managers.py:174-200]().
- **`filter_by_attributes()`**: Allows querying products by attribute values as if they were fields [src/oscar/apps/catalogue/managers.py:74-90]().

Search integration is typically handled via `django-haystack`. For details, see [Product Views and Search](#3.3).

Sources:
- [src/oscar/apps/catalogue/managers.py:73-241]()
- [tests/unit/catalogue/test_managers.py:20-106]()

## Child Pages
- [Product Models](#3.1) — Detail the product data models, structure, and categories.
- [Product Attributes](#3.2) — Explain the EAV attribute system and custom types.
- [Product Views and Search](#3.3) — Detail storefront display and search integration.

---

