<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · extra page Products and Categories · fetched 2026-11-17 -->

# Products and Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json](packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/route.json](packages/evershop/src/modules/catalog/api/addProductToCategory/route.json)
- [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json](packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json)
- [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql](packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js)
- [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx](packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx)

</details>



## Overview

Products and categories form the core data models of the EverShop catalog system. Products represent items available for purchase, while categories organize products into a hierarchical structure for navigation and filtering. This document details the data models, database relationships, and hierarchical category structure that power the catalog module.

## Product Data Model

Products in EverShop are stored in the `product` table with the following key fields:

| Field | Type | Description |
|-------|------|-------------|
| `product_id` | Integer | Primary key |
| `uuid` | String | Unique identifier for API operations |
| `type` | String | Product type (simple, configurable) |
| `variant_group_id` | Integer | Links product variants together |
| `visibility` | Integer | Product visibility status |
| `group_id` | Integer | Attribute group ID |
| `sku` | String | Stock Keeping Unit |
| `price` | Decimal | Product price |
| `weight` | Decimal | Product weight |
| `status` | Integer | Product status (enabled/disabled) |
| `category_id` | Integer | Foreign key to category table |
| `tax_class` | Integer | Tax class for calculations |

The product model uses a UUID for external references and integrations, while the integer `product_id` serves as the internal primary key.

```mermaid
erDiagram
    product {
        int product_id PK
        string uuid UK
        string type
        int variant_group_id FK
        int visibility
        int group_id FK
        string sku
        decimal price
        decimal weight
        int status
        int category_id FK
        int tax_class
    }
    
    product_description {
        int product_description_id PK
        int product_description_product_id FK
        string name
        text description
        string short_description
        string url_key
        string meta_title
        text meta_description
        text meta_keywords
    }
    
    category {
        int category_id PK
        string uuid UK
        int parent_id FK
        int include_in_nav
        int position
        int status
        int show_products
    }
    
    product ||--o| category : "belongs to"
    product ||--|| product_description : "has"
```

Sources:
- [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js:28-39]()
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js:28-39]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:215-224]()

## Category Data Model

Categories provide hierarchical organization for products. The `category` table structure:

| Field | Type | Description |
|-------|------|-------------|
| `category_id` | Integer | Primary key |
| `uuid` | String | Unique identifier for URL operations |
| `parent_id` | Integer | Foreign key to parent category (self-referencing) |
| `include_in_nav` | Integer | Whether to show in navigation |
| `position` | Integer | Sort order within parent |
| `status` | Integer | Category status (enabled/disabled) |
| `show_products` | Integer | Whether to display products on category page |

Category descriptions are stored separately in the `category_description` table:

| Field | Type | Description |
|-------|------|-------------|
| `category_description_category_id` | Integer | Foreign key to category |
| `name` | String | Category name |
| `description` | JSON | Rich content description |
| `short_description` | String | Brief description |
| `url_key` | String | URL path segment |
| `meta_title` | String | SEO title |
| `meta_description` | Text | SEO description |
| `meta_keywords` | Text | SEO keywords |

```mermaid
erDiagram
    category {
        int category_id PK
        string uuid UK
        int parent_id FK
        int include_in_nav
        int position
        int status
        int show_products
    }
    
    category_description {
        int category_description_id PK
        int category_description_category_id FK
        string name
        json description
        string short_description
        string url_key
        string meta_title
        text meta_description
        text meta_keywords
    }
    
    url_rewrite {
        string entity_uuid FK
        string entity_type
        string request_path
    }
    
    category ||--|| category_description : "has"
    category ||--o| category : "parent_id"
    category ||--o{ url_rewrite : "has"
```

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:15-19]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:116-133]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:91-103]()

## Hierarchical Category Structure

Categories form a tree structure using the self-referencing `parent_id` field. The system supports unlimited nesting depth.

### Category Tree Navigation

The `path` resolver in the GraphQL API computes the full path from root to a given category using a recursive Common Table Expression (CTE):

```mermaid
graph TD
    Root1["Root Category 1<br>parent_id: NULL"] --> Child1A["Child 1A<br>parent_id: Root1"]
    Root1 --> Child1B["Child 1B<br>parent_id: Root1"]
    Child1A --> GrandChild1A1["GrandChild 1A1<br>parent_id: Child1A"]
    Child1A --> GrandChild1A2["GrandChild 1A2<br>parent_id: Child1A"]
    Child1B --> GrandChild1B1["GrandChild 1B1<br>parent_id: Child1B"]
    
    Root2["Root Category 2<br>parent_id: NULL"] --> Child2A["Child 2A<br>parent_id: Root2"]
```

The `getCategoriesBaseQuery()` function constructs the base query for category retrieval:

```mermaid
flowchart LR
    getCategoriesBaseQuery["getCategoriesBaseQuery()"] --> query["select()<br>.from('category')"]
    query --> join1[".leftJoin('category_description')"]
    join1 --> where["WHERE conditions"]
    where --> result["CategoryCollection"]
```

Category relationships are resolved through several GraphQL resolvers:

| Resolver | Purpose | Implementation |
|----------|---------|----------------|
| `children` | Returns direct child categories | Queries where `parent_id` = current category ID |
| `parent` | Returns parent category | Queries by `parent_id` field |
| `path` | Returns full path from root | Uses recursive CTE to traverse hierarchy |
| `hasChildren` | Checks if category has children | Count query on child categories |

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:134-164]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:115-120]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:121-133]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:165-179]()

## Product-Category Relationships

### One-to-One Relationship

Products have a **one-to-one** relationship with categories through the `category_id` foreign key in the `product` table. Each product can belong to only one primary category.

```mermaid
erDiagram
    product ||--o| category : "category_id"
    
    product {
        int product_id PK
        int category_id FK
    }
    
    category {
        int category_id PK
    }
```

### Assignment and Removal APIs

The catalog module provides REST APIs for managing product-category assignments:

**Add Product to Category:**
- Endpoint: `POST /categories/:category_id/products`
- Validates category and product existence
- Updates the product's `category_id` field
- Implementation: [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js:11-79]()

**Remove Product from Category:**
- Endpoint: `DELETE /categories/:category_id/products/:product_id`
- Sets product's `category_id` to `null`
- Implementation: [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js:10-58]()

Both operations use the `updateProduct` service function to modify the product record.

```mermaid
sequenceDiagram
    participant API as REST API
    participant Service as updateProduct
    participant DB as PostgreSQL
    
    API->>DB: SELECT category WHERE uuid = :id
    API->>DB: SELECT product WHERE uuid = :id
    API->>Service: updateProduct(product_id, {category_id})
    Service->>DB: UPDATE product SET category_id
    DB->>Service: Confirm update
    Service->>API: Return success
```

Sources:
- [packages/evershop/src/modules/catalog/api/addProductToCategory/route.json:1-5]()
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json:1-5]()
- [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js:11-79]()
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js:10-58]()

## Collections

Collections provide an alternative organizational structure for products, implementing a **many-to-many** relationship through the `product_collection` junction table.

```mermaid
erDiagram
    product }o--o{ collection : "product_collection"
    
    product {
        int product_id PK
    }
    
    collection {
        int collection_id PK
        string uuid UK
        string name
        string code UK
        json description
    }
    
    product_collection {
        int collection_id FK
        int product_id FK
    }
```

### Collection Data Model

Collections are stored in the `collection` table:

| Field | Type | Description |
|-------|------|-------------|
| `collection_id` | Integer | Primary key |
| `uuid` | String | Unique identifier |
| `name` | String | Collection name |
| `code` | String | Unique code for programmatic access |
| `description` | JSON | Rich content description |

The `code` field allows collections to be referenced programmatically, making them useful for features like "Featured Products" or "New Arrivals".

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql:1-31]()
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:10-16]()

## Product-Collection Relationships

### Many-to-Many Assignment

Products can belong to multiple collections simultaneously through the `product_collection` junction table. This relationship has special handling for variant products:

**Variant Group Behavior:**
When a product with a `variant_group_id` is added to or removed from a collection, all products in that variant group are automatically included or excluded.

```mermaid
flowchart TD
    P1["Product 1<br>variant_group_id: 100"] --> VG["Variant Group 100"]
    P2["Product 2<br>variant_group_id: 100"] --> VG
    P3["Product 3<br>variant_group_id: 100"] --> VG
    
    Action["Add Product 1<br>to Collection A"] --> Check{Has variant_group_id?}
    Check -->|Yes| AllVariants["Add all products<br>with variant_group_id = 100"]
    Check -->|No| SingleProduct["Add only Product 1"]
    
    AllVariants --> C1["Collection A"]
    SingleProduct --> C1
```

### Collection Assignment APIs

**Add Product to Collection:**
- Endpoint: `POST /collections/:collection_id/products`
- Uses `insertOnUpdate` to handle duplicate entries
- Auto-assigns all variants if product is part of variant group
- Implementation: [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:16-99]()

**Remove Product from Collection:**
- Endpoint: `DELETE /collections/:collection_id/products/:product_id`
- Removes all variants if product is part of variant group
- Uses `del()` query builder method
- Implementation: [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js:15-85]()

```mermaid
sequenceDiagram
    participant API as REST API
    participant DB as PostgreSQL
    
    API->>DB: SELECT collection WHERE uuid
    API->>DB: SELECT product WHERE uuid
    alt Product has variant_group_id
        API->>DB: SELECT all variants
        loop Each variant
            API->>DB: INSERT INTO product_collection
        end
    else Simple product
        API->>DB: INSERT INTO product_collection
    end
    API->>DB: COMMIT
```

Sources:
- [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:48-79]()
- [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js:48-67]()

## GraphQL API

### Category Queries

The GraphQL API exposes category data through several query types:

**Single Category Query:**
```graphql
query {
  category(id: Int) {
    categoryId
    uuid
    name
    status
    products(filters: [FilterInput]) { ... }
    children
    parent
    path
    url
    availableAttributes
    priceRange
    hasChildren
  }
}
```

**Current Category Query:**
Returns the category being viewed on the storefront, only available on `categoryView` route:

```graphql
query {
  currentCategory {
    categoryId
    name
    products(filters: [FilterInput]) { ... }
  }
}
```

**Category Collection Query:**
Returns a paginated collection of categories with filtering:

```graphql
query {
  categories(filters: [FilterInput]) {
    items { ... }
    currentPage
    total
    currentFilters
  }
}
```

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:105-109]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:14-56]()

### Product-Category Resolvers

The `Product` type is extended with a `category` field that resolves the product's primary category:

```mermaid
flowchart LR
    Product["Product GraphQL Type"] --> category["category field"]
    category --> resolver["Category.resolvers.js<br>Product.category"]
    resolver --> query["getCategoriesBaseQuery()"]
    query --> db[(PostgreSQL)]
    db --> result["Category object"]
```

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:214-225]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:101-103]()

### Collection Queries

Collections are queried through similar patterns:

```graphql
query {
  collection(code: String) {
    collectionId
    uuid
    name
    description
    code
    products(filters: [FilterInput]) { ... }
  }
}

query {
  collections(filters: [FilterInput]) {
    items { ... }
    currentPage
    total
  }
}
```

The `Product` type includes a `collections` field that returns all collections containing the product:

```graphql
extend type Product {
  collections: [Collection]
}
```

This resolver performs a join on the `product_collection` table to fetch all associated collections.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql:27-30]()
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql:23-25]()
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:65-78]()

## Data Flow in Product Management

The product management interface uses GraphQL for data retrieval and mutations. Here's how data flows through the system:

```mermaid
sequenceDiagram
    participant A as Admin User
    participant UI as Product Form
    participant GQL as GraphQL Layer
    participant DB as PostgreSQL Database
    
    A->>UI: Navigate to Product Edit
    UI->>GQL: Query Product Data
    GQL->>DB: Execute Query
    DB->>GQL: Return Product Data
    GQL->>UI: Populate Form
    A->>UI: Edit Product Fields
    A->>UI: Submit Form
    UI->>GQL: Execute Mutation
    GQL->>DB: Update Product Data
    DB->>GQL: Confirm Update
    GQL->>UI: Show Success Message
```

Sources:
- [packages/evershop/src/modules/catalog/pages/admin/productEdit+productNew/General.jsx:381-421]()
- [packages/evershop/src/modules/catalog/pages/admin/productEdit+productNew/Attributes.jsx:256-292]()

## Form Components and Architecture

The product form uses several reusable components:

1. **Field Component**:
   - Generic form field with validation
   - Supports various input types
   - Handles error states and messages

2. **Card Component**:
   - Visual container for form sections
   - Supports titles and sessions

3. **Area Component**:
   - Extensible layout component
   - Allows for dynamic addition of form fields through plugins

```mermaid
classDiagram
    class Area {
        +id: String
        +coreComponents: Array
    }
    
    class Card {
        +title: String
        +subdued: Boolean
    }
    
    class CardSession {
        +title: String
        +subdued: Boolean
    }
    
    class Field {
        +id: String
        +name: String
        +label: String
        +value: Any
        +type: String
        +validationRules: Array
        +options: Array
    }
    
    Card --> CardSession: contains
    Area --> Field: can contain
    Area --> Card: can contain
```

Sources:
- [packages/evershop/src/modules/catalog/pages/admin/productEdit+productNew/General.jsx:235-314]()

## Implementation Details

The product management interface is implemented using React components with GraphQL for data fetching. Key implementation features include:

1. **GraphQL Queries**:
   - Each component defines its own GraphQL query for data fetching
   - Queries are co-located with their respective components

2. **Layout Configuration**:
   - Components specify their position in the layout using `layout` export
   - The `areaId` determines which section the component appears in
   - The `sortOrder` determines the order within that section

3. **Form Validation**:
   - Individual fields specify validation rules
   - Client-side validation is performed before submission

Sources:
- [packages/evershop/src/modules/catalog/pages/admin/productEdit+productNew/General.jsx:376-421]()
- [packages/evershop/src/modules/catalog/pages/admin/productEdit+productNew/Attributes.jsx:251-292]()

## Conclusion

The Admin Product Management interface provides a comprehensive set of tools for creating and managing products in the EverShop platform. It integrates with other catalog components like categories, attributes, and collections to offer a complete product management solution.

The modular architecture allows for extensions and customizations while maintaining a coherent user experience. The use of modern technologies like React and GraphQL enables a responsive and efficient interface for administrators.

---

