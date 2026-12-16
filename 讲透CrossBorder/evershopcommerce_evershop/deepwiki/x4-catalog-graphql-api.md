<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · extra page Catalog GraphQL API · fetched 2026-11-17 -->

# Catalog GraphQL API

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



The Catalog module exposes a GraphQL API for querying products, categories, and collections. The API is defined through `.graphql` schema files and implemented in resolver files located in [packages/evershop/src/modules/catalog/graphql/types]().

## Overview

The Catalog GraphQL API consists of three main entity types: `Product`, `Category`, and `Collection`. Each entity has corresponding Query resolvers for fetching data and Type resolvers for computing derived fields.

**API Architecture Diagram**

```mermaid
graph TB
    Client["GraphQL Client"]
    
    subgraph "Query Resolvers"
        CategoryQuery["Query.category<br/>Query.categories<br/>Query.currentCategory"]
        ProductQuery["Query.product<br/>Query.products"]
        CollectionQuery["Query.collection<br/>Query.collections"]
    end
    
    subgraph "Collection Classes"
        CategoryCollection["CategoryCollection"]
        ProductCollection["ProductCollection"]
        CollectionCollection["CollectionCollection"]
    end
    
    subgraph "Base Query Builders"
        GetCategoriesBaseQuery["getCategoriesBaseQuery()"]
        GetProductsBaseQuery["getProductsBaseQuery()"]
        GetCollectionsBaseQuery["getCollectionsBaseQuery()"]
        GetProductsByCategoryBaseQuery["getProductsByCategoryBaseQuery()"]
        GetProductsByCollectionBaseQuery["getProductsByCollectionBaseQuery()"]
    end
    
    Client --> CategoryQuery
    Client --> ProductQuery
    Client --> CollectionQuery
    
    CategoryQuery --> CategoryCollection
    ProductQuery --> ProductCollection
    CollectionQuery --> CollectionCollection
    
    CategoryCollection --> GetCategoriesBaseQuery
    ProductCollection --> GetProductsBaseQuery
    ProductCollection --> GetProductsByCategoryBaseQuery
    ProductCollection --> GetProductsByCollectionBaseQuery
    CollectionCollection --> GetCollectionsBaseQuery
    
    GetCategoriesBaseQuery --> DB[("PostgreSQL<br/>category table")]
    GetProductsBaseQuery --> DB2[("PostgreSQL<br/>product table")]
    GetCollectionsBaseQuery --> DB3[("PostgreSQL<br/>collection table")]
```

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:14-55]()
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:10-22]()
- [packages/evershop/src/modules/catalog/services/CategoryCollection.js]()
- [packages/evershop/src/modules/catalog/services/ProductCollection.js]()
- [packages/evershop/src/modules/catalog/services/CollectionCollection.js]()

## GraphQL Schema Definitions

The GraphQL schema is defined across three files:

| Schema File | Defines |
|-------------|---------|
| [Category.graphql]() | `Category` type, `CategoryCollection` type, `CategoryImage` type, `FilterInput` input, `FilterAttribute` type, `PriceRange` type |
| [Product.graphql]() | `Product` type, `ProductCollection` type (see page 4.1.1) |
| [Collection.graphql]() | `Collection` type, `CollectionCollection` type |

**Entity Relationships**

```mermaid
erDiagram
    Product }o--|| Category : "belongs to (category_id)"
    Product }o--o{ Collection : "product_collection join table"
    Category ||--o{ Category : "hierarchical (parent_id)"
    
    Product {
        int product_id PK
        int category_id FK
        string uuid
        string name
        string sku
    }
    
    Category {
        int category_id PK
        int parent_id FK
        string uuid
        string name
    }
    
    Collection {
        int collection_id PK
        string uuid
        string code
        string name
    }
    
    product_collection {
        int product_id FK
        int collection_id FK
    }
```

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:1-109]()
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql:1-31]()

## Category Type and Queries

### Category Schema

The `Category` type represents a product category with hierarchical structure support.

| Field | Type | Description |
|-------|------|-------------|
| `categoryId` | `Int!` | Primary key |
| `uuid` | `String!` | UUID identifier |
| `name` | `String!` | Category name |
| `status` | `Int!` | Status flag (0=disabled, 1=enabled) |
| `includeInNav` | `Int!` | Whether to include in navigation |
| `showProducts` | `Int!` | Whether to show products directly |
| `description` | `JSON` | Rich text description |
| `urlKey` | `String` | URL-friendly key |
| `metaTitle` | `String` | SEO meta title |
| `metaDescription` | `String` | SEO meta description |
| `metaKeywords` | `String` | SEO keywords |
| `image` | `CategoryImage` | Category image |
| `products(filters)` | `ProductCollection` | Products in category |
| `children` | `[Category]` | Immediate child categories |
| `parent` | `Category` | Parent category |
| `path` | `[Category]` | Full path from root to current |
| `url` | `String` | Resolved URL with rewrite |
| `availableAttributes` | `[FilterAttribute]` | Filterable attributes |
| `priceRange` | `PriceRange` | Min/max price range |
| `hasChildren` | `Boolean!` | Whether category has children |

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:4-25]()

### Category Query Resolvers

The Category resolvers are defined in [Category.resolvers.js:14-55]().

**Query.category**

```javascript
category: async (_, { id }, { pool }) => {
  const query = getCategoriesBaseQuery();
  query.where('category.category_id', '=', id);
  const result = await query.load(pool);
  return result ? camelCase(result) : null;
}
```

Fetches a single category by `category_id`.

**Query.categories**

```javascript
categories: async (_, { filters = [] }, { user }) => {
  const query = getCategoriesBaseQuery();
  const root = new CategoryCollection(query);
  await root.init(filters, !!user);
  return root;
}
```

Returns a `CategoryCollection` with filtering and pagination support. Uses `CategoryCollection` class to handle filter application.

**Query.currentCategory**

```javascript
currentCategory: async (_, args, { currentUrl, currentRoute, pool }) => {
  if (currentRoute?.id !== 'categoryView') {
    return null;
  }
  const { params } = currentRoute;
  if (!params || !params.uuid) {
    return null;
  }
  const query = getCategoriesBaseQuery();
  query.where('uuid', '=', params.uuid);
  // ...
}
```

Returns the category being viewed on the current route. Only resolves when `currentRoute.id === 'categoryView'`. Extracts filters from URL query parameters via `buildFilterFromUrl()`.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:14-55]()
- [packages/evershop/src/modules/catalog/services/getCategoriesBaseQuery.js]()
- [packages/evershop/src/modules/catalog/services/CategoryCollection.js]()

### Category Type Resolvers

The `Category` type has multiple field resolvers defined in [Category.resolvers.js:57-213]().

**Category Field Resolver Flow**

```mermaid
graph TD
    CategoryType["Category Type"]
    
    ProductsResolver["products(filters)<br/>Line 58-69"]
    AvailableAttributesResolver["availableAttributes()<br/>Line 71-73"]
    PriceRangeResolver["priceRange()<br/>Line 75-89"]
    UrlResolver["url()<br/>Line 91-102"]
    ImageResolver["image()<br/>Line 104-113"]
    HasChildrenResolver["hasChildren()<br/>Line 115-119"]
    ChildrenResolver["children()<br/>Line 121-132"]
    PathResolver["path()<br/>Line 134-163"]
    ParentResolver["parent()<br/>Line 165-178"]
    DescriptionResolver["description()<br/>Line 180-211"]
    
    CategoryType --> ProductsResolver
    CategoryType --> AvailableAttributesResolver
    CategoryType --> PriceRangeResolver
    CategoryType --> UrlResolver
    CategoryType --> ImageResolver
    CategoryType --> HasChildrenResolver
    CategoryType --> ChildrenResolver
    CategoryType --> PathResolver
    CategoryType --> ParentResolver
    CategoryType --> DescriptionResolver
    
    ProductsResolver --> GetProductsByCategoryBaseQuery["getProductsByCategoryBaseQuery()"]
    ProductsResolver --> ProductCollection["ProductCollection.init()"]
    
    AvailableAttributesResolver --> GetFilterableAttributes["getFilterableAttributes()"]
    
    PriceRangeResolver --> MinMaxQuery["MIN/MAX price query"]
    
    UrlResolver --> UrlRewriteTable[("url_rewrite table")]
    
    PathResolver --> RecursiveCTE["Recursive CTE query"]
```

**Key Field Resolvers:**

| Field | Implementation | Description |
|-------|----------------|-------------|
| `products` | [Line 58-69]() | Calls `getProductsByCategoryBaseQuery()` and returns `ProductCollection` |
| `availableAttributes` | [Line 71-73]() | Calls `getFilterableAttributes(category.categoryId)` |
| `priceRange` | [Line 75-89]() | Executes MIN/MAX query on product prices, returns `{min, minText, max, maxText}` |
| `url` | [Line 91-102]() | Checks `url_rewrite` table for SEO-friendly URL, falls back to `buildUrl('categoryView')` |
| `image` | [Line 104-113]() | Returns `{alt, url}` object if image exists |
| `hasChildren` | [Line 115-119]() | Queries for categories where `parent_id = category.categoryId` |
| `children` | [Line 121-132]() | Returns array of child categories |
| `path` | [Line 134-163]() | Uses recursive CTE to build full category path from root to current |
| `parent` | [Line 165-178]() | Fetches parent category by `parentId` |
| `description` | [Line 180-211]() | Parses JSON description, converts legacy HTML to JSON format |

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:57-213]()
- [packages/evershop/src/modules/catalog/services/getProductsByCategoryBaseQuery.js]()
- [packages/evershop/src/modules/catalog/services/getFilterableAttributes.js]()

## Collection Type and Queries

### Collection Schema

The `Collection` type represents a curated group of products.

| Field | Type | Description |
|-------|------|-------------|
| `collectionId` | `Int!` | Primary key |
| `uuid` | `String!` | UUID identifier |
| `name` | `String!` | Collection name |
| `description` | `JSON` | Rich text description |
| `code` | `String!` | Unique code identifier |
| `products(filters)` | `ProductCollection` | Products in collection |

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql:4-11]()

### Collection Query Resolvers

**Query.collection**

```javascript
collection: async (_, { code }, { pool }) => {
  const query = select().from('collection');
  query.where('code', '=', code);
  const result = await query.load(pool);
  return result ? camelCase(result) : null;
}
```

Fetches a single collection by its unique `code` field.

**Query.collections**

```javascript
collections: async (_, { filters = [] }) => {
  const query = getCollectionsBaseQuery();
  const root = new CollectionCollection(query);
  await root.init(filters);
  return root;
}
```

Returns a `CollectionCollection` with filtering and pagination.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:10-22]()

### Collection Type Resolvers

**Collection.products**

```javascript
products: async (collection, { filters = [] }, { user }) => {
  const query = getProductsByCollectionBaseQuery(collection.collectionId);
  const root = new ProductCollection(query);
  await root.init(filters, !!user);
  return root;
}
```

Returns products belonging to the collection via the `product_collection` join table. Uses `getProductsByCollectionBaseQuery()` which joins `product`, `product_collection`, and `product_description` tables.

**Collection.description**

Parses JSON description or converts legacy HTML to JSON format (same logic as Category.description).

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:24-63]()
- [packages/evershop/src/modules/catalog/services/getProductsByCollectionBaseQuery.js]()

### Product.collections Resolver

The `Product` type is extended with a `collections` field:

```javascript
Product: {
  collections: async (product, _, { pool }) => {
    const query = getCollectionsBaseQuery();
    query
      .leftJoin('product_collection')
      .on('collection.collection_id', '=', 'product_collection.collection_id');
    query.where('product_id', '=', product.productId);
    return (await query.execute(pool)).map((row) => camelCase(row));
  }
}
```

Returns all collections that contain the product.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:65-78]()

## Product Type Extension

The Catalog module extends the `Product` type with a `category` field resolver:

```javascript
Product: {
  category: async (product, _, { pool }) => {
    if (!product.categoryId) {
      return null;
    } else {
      const categoryQuery = getCategoriesBaseQuery();
      categoryQuery.where('category_id', '=', product.categoryId);
      const category = await categoryQuery.load(pool);
      return camelCase(category);
    }
  }
}
```

Returns the category that the product belongs to, or `null` if not assigned to a category.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:214-225]()

## Filtering System

All collection queries accept a `filters` parameter of type `[FilterInput]`:

```graphql
input FilterInput {
  key: String!
  operation: FilterOperation!
  value: ID
}

enum FilterOperation {
  eq
  neq
  gt
  gteq
  lt
  lteq
  like
  nlike
  in
  nin
}
```

### Filter Processing Flow

**Filter Application Architecture**

```mermaid
graph TB
    QueryWithFilters["GraphQL Query<br/>filters: [{key, operation, value}]"]
    
    CollectionClass["Collection Class<br/>(ProductCollection/<br/>CategoryCollection/<br/>CollectionCollection)"]
    
    InitMethod["init(filters, isAdmin)"]
    
    ApplyFilters["Apply each filter to<br/>base query"]
    
    ExecuteQuery["Execute query<br/>with WHERE clauses"]
    
    BuildResponse["Build response:<br/>{items, total, currentPage,<br/>currentFilters}"]
    
    QueryWithFilters --> CollectionClass
    CollectionClass --> InitMethod
    InitMethod --> ApplyFilters
    ApplyFilters --> ExecuteQuery
    ExecuteQuery --> BuildResponse
```

### Collection Class Pattern

Each collection type (`ProductCollection`, `CategoryCollection`, `CollectionCollection`) follows the same pattern:

1. Constructor receives a base query object
2. `init(filters, isAdmin)` method:
   - Applies each filter to the query
   - Handles pagination (`page`, `limit` filters)
   - Executes query to get total count
   - Executes query to get items
   - Returns collection object with `items`, `total`, `currentFilters`

**Example from CategoryCollection:**

```javascript
async init(filters, isAdmin = false) {
  // Apply filters to this.query
  filters.forEach(filter => {
    // Apply WHERE conditions based on filter.key and filter.operation
  });
  
  // Get total count
  const totalQuery = this.query.clone();
  this.total = await totalQuery.count();
  
  // Apply pagination and get items
  const items = await this.query.execute(pool);
  
  return {
    items: items.map(row => camelCase(row)),
    total: this.total,
    currentPage: this.page,
    currentFilters: this.currentFilters
  };
}
```

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:36-64]()
- [packages/evershop/src/modules/catalog/services/CategoryCollection.js]()
- [packages/evershop/src/modules/catalog/services/ProductCollection.js]()
- [packages/evershop/src/modules/catalog/services/CollectionCollection.js]()

### FilterAttribute Type

Categories expose available filter attributes through the `availableAttributes` field:

```graphql
type FilterAttribute {
  attributeName: String!
  attributeCode: String!
  attributeId: Int!
  options: [FilterOption]
}

type FilterOption {
  optionId: Int!
  optionText: String!
}
```

This is resolved by `getFilterableAttributes(categoryId)` which queries product attributes that are marked as filterable for products in the category.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:74-82]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:71-73]()
- [packages/evershop/src/modules/catalog/services/getFilterableAttributes.js]()

### PriceRange Type

Categories provide price range information:

```graphql
type PriceRange {
  min: Float!
  minText: String!
  max: Float!
  maxText: String!
}
```

Resolved by executing a MIN/MAX aggregation query on product prices in the category.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:94-99]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:75-89]()

## Common Use Cases

### Retrieving Products for a Category

```graphql
query {
  category(id: 123) {
    name
    products(filters: [
      {key: "status", operation: "=", value: "1"}
    ]) {
      items {
        productId
        name
        price
        url
      }
      total
      currentPage
    }
  }
}
```

### Getting Product Details with Related Products

```graphql
query {
  product(id: 456) {
    name
    sku
    price
    description
    category {
      name
      url
      products(filters: [{key: "status", operation: "=", value: "1"}]) {
        items {
          productId
          name
        }
      }
    }
    collections {
      collectionId
      name
    }
  }
}
```

### Retrieving Collection Products

```graphql
query {
  collection(code: "new-arrivals") {
    name
    products(filters: [
      {key: "status", operation: "=", value: "1"},
      {key: "price", operation: "BETWEEN", value: ["10", "100"]}
    ]) {
      items {
        productId
        name
        price
      }
      total
    }
  }
}
```

## Integration with Frontend Components

The Catalog API is used by various frontend components to display product information. Key components include:

1. **Product Description**: Renders rich product descriptions using the Editor component
2. **Product Variants**: Allows selection of product variations (size, color, etc.)
3. **Product Options**: Provides custom product options (checkboxes, selects, etc.)

Sources:
- [packages/evershop/src/modules/catalog/pages/frontStore/productView/Description.jsx:1-43]()
- [packages/evershop/src/modules/catalog/pages/frontStore/productView/Variants.jsx:1-272]()
- [packages/evershop/src/modules/catalog/pages/frontStore/productView/Options.jsx:1-110]()

---

