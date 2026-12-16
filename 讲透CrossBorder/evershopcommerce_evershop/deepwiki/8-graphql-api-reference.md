<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · page 8 GraphQL API Reference · fetched 2026-11-17 -->

# GraphQL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/frontStore/cart/CartContext.tsx](packages/evershop/src/components/frontStore/cart/CartContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx](packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx](packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx)
- [packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx](packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx)
- [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx](packages/evershop/src/components/frontStore/customer/CustomerContext.tsx)
- [packages/evershop/src/components/frontStore/customer/LoginForm.tsx](packages/evershop/src/components/frontStore/customer/LoginForm.tsx)
- [packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx](packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx)
- [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx](packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx)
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
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts)
- [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx](packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx)
- [packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts](packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts)
- [packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts](packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql)
- [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx](packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx)
- [packages/evershop/src/types/customerAddress.ts](packages/evershop/src/types/customerAddress.ts)

</details>



The GraphQL API is the primary data access layer for EverShop, providing a flexible interface for both frontend and admin applications to interact with the e-commerce platform's data and services. This document explains the GraphQL schema structure, core types, resolvers, and common operations in EverShop's GraphQL API.

For information about implementing specific GraphQL queries in modules like the catalog or order management systems, see the [Catalog API](#7.1) and [Order API](#7.2) documentation pages.

## Architecture Overview

EverShop implements GraphQL as the primary interface for data access throughout the application. The GraphQL API sits between the frontend/admin interfaces and the backend services, providing a unified entry point for data operations.

```mermaid
flowchart TD
    subgraph "Clients"
        FrontStore["Front Store UI"]
        AdminUI["Admin UI"]
    end

    subgraph "GraphQL API Layer"
        Schema["GraphQL Schema"]
        Resolvers["GraphQL Resolvers"]
        Middleware["API Middleware"]
    end

    subgraph "Core Services"
        CatalogService["Catalog Service"]
        OrderService["Order Service"]
        CustomerService["Customer Service"]
        CMSService["CMS Service"]
    end

    subgraph "Database Layer"
        QueryBuilder["Postgres Query Builder"]
        PostgreSQL[(PostgreSQL Database)]
    end

    FrontStore -->|GraphQL Queries| Schema
    AdminUI -->|GraphQL Queries| Schema
    
    Schema --> Resolvers
    Resolvers --> Middleware
    
    Middleware --> CatalogService
    Middleware --> OrderService
    Middleware --> CustomerService
    Middleware --> CMSService
    
    CatalogService --> QueryBuilder
    OrderService --> QueryBuilder
    CustomerService --> QueryBuilder
    CMSService --> QueryBuilder
    
    QueryBuilder --> PostgreSQL
```

Sources: [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js](), [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js]()

## Schema Structure

The GraphQL schema in EverShop is modular, with each domain (catalog, checkout, order management, CMS) providing its own types and resolvers. These are combined to form the complete API schema.

```mermaid
classDiagram
    class Product {
        +Int productId
        +String uuid
        +String name
        +String sku
        +Float price
        +String description
        +String url
        +Category category
        +Collection[] collections
    }

    class Category {
        +Int categoryId
        +String uuid
        +String name
        +String description
        +String url
        +Product[] products
        +Category[] children
        +Category parent
    }

    class Collection {
        +Int collectionId
        +String uuid
        +String name
        +String description
        +Product[] products
    }

    class Cart {
        +Int cartId
        +String uuid
        +CartItem[] items
        +CartAddress shippingAddress
        +CartAddress billingAddress
        +String shippingMethod
        +String paymentMethod
        +Float grandTotal
    }

    class Order {
        +Int orderId
        +String uuid
        +String orderNumber
        +Status status
        +ShipmentStatus shipmentStatus
        +PaymentStatus paymentStatus
        +OrderItem[] items
        +OrderAddress shippingAddress
        +OrderAddress billingAddress
        +Float grandTotal
        +Activity[] activities
    }

    class Query {
        +Product product(id)
        +ProductCollection products(filters)
        +Category category(id)
        +CategoryCollection categories(filters)
        +Collection collection(code)
        +CollectionCollection collections(filters)
        +Cart cart(id)
        +Order order(uuid)
        +OrderCollection orders(filters)
    }

    Product --> Category : belongs to
    Product --> Collection : belongs to many
    Category --> Product : has many
    Category --> Category : has children
    Collection --> Product : has many
    Cart --> CartItem : has many
    Order --> OrderItem : has many
    Order --> Activity : has many
```

Sources: [packages/evershop/src/modules/catalog/graphql/types/Product/Product.graphql](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql](), [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql]()

## Core Types

EverShop's GraphQL API includes these core type categories:

### Entity Types

These represent the main business entities in the e-commerce platform:

| Type | Description | Key Fields |
|------|-------------|------------|
| Product | Represents a product in the catalog | productId, name, sku, price, description |
| Category | Represents a product category | categoryId, name, products |
| Collection | Represents a product collection | collectionId, name, products |
| Order | Represents a customer order | orderId, orderNumber, status, items |
| Cart | Represents a shopping cart | cartId, items, totals |
| Customer | Represents a registered customer | customerId, email, orders |
| CmsPage | Represents a content management page | cmsPageId, content |

Sources: [packages/evershop/src/modules/catalog/graphql/types/Product/Product.resolvers.js](), [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js]()

### Collection Types

These types represent collections of entities and include pagination and filtering information:

| Type | Description | Key Fields |
|------|-------------|------------|
| ProductCollection | Collection of products | items, currentPage, total, currentFilters |
| CategoryCollection | Collection of categories | items, currentPage, total, currentFilters |
| OrderCollection | Collection of orders | items, currentPage, total, currentFilters |
| CollectionCollection | Collection of product collections | items, currentPage, total, currentFilters |

Sources: [packages/evershop/src/modules/catalog/graphql/types/Product/Product.resolvers.js:70-76](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:7-14]()

### Interface Types

EverShop uses interfaces to establish common patterns across similar types:

| Interface | Description | Implementing Types |
|-----------|-------------|-------------------|
| ShoppingCart | Common interface for shopping carts | Cart, Order |
| ShoppingCartItem | Common interface for cart items | CartItem, OrderItem |
| Address | Common interface for addresses | CartAddress, OrderAddress |

Sources: [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:1-31](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql:1-69]()

## Resolvers

Resolvers connect GraphQL queries with data sources. EverShop uses a pattern where resolvers interact with service layers that handle business logic.

### Resolver Structure

EverShop separates resolvers into multiple files by domain:

```mermaid
flowchart TD
    subgraph "GraphQL Types & Resolvers"
        Product["Product.resolvers.js"]
        Category["Category.resolvers.js"]
        Collection["Collection.resolvers.js"]
        Cart["Cart.resolvers.js"]
        Order["Order.resolvers.js"]
        OrderAdmin["Order.admin.resolvers.js"]
        Status["Status.resolvers.js"]
    end

    subgraph "Services"
        ProductService["ProductCollection.js
        getProductsBaseQuery.js"]
        CategoryService["CategoryCollection.js
        getCategoriesBaseQuery.js"]
        CollectionService["CollectionCollection.js
        getCollectionsBaseQuery.js"]
        OrderService["OrderCollection.js
        getOrdersBaseQuery.js"]
    end

    subgraph "Database Access"
        PostgresQueryBuilder["Postgres Query Builder"]
    end

    Product --> ProductService
    Category --> CategoryService
    Category --> ProductService
    Collection --> CollectionService
    Collection --> ProductService
    Order --> OrderService
    OrderAdmin --> OrderService
    
    ProductService --> PostgresQueryBuilder
    CategoryService --> PostgresQueryBuilder
    CollectionService --> PostgresQueryBuilder
    OrderService --> PostgresQueryBuilder
```

Sources: [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js](), [packages/evershop/src/modules/catalog/graphql/types/Product/Product.resolvers.js](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js]()

### Example Resolver

Here's an example of a product resolver that retrieves a product by ID:

```javascript
// From Product.resolvers.js
module.exports = {
  Query: {
    product: async (_, { id }, { pool }) => {
      const query = getProductsBaseQuery();
      query.where('product.product_id', '=', id);
      const result = await query.load(pool);
      if (!result) {
        return null;
      } else {
        return camelCase(result);
      }
    },
    // ...
  }
  // ...
}
```

The resolver follows a pattern of:
1. Using a base query builder function
2. Adding filters (like where conditions)
3. Executing the query
4. Transforming the result (camelCasing keys)
5. Returning the data

Sources: [packages/evershop/src/modules/catalog/graphql/types/Product/Product.resolvers.js:59-76]()

## Query Collections and Filtering

EverShop implements collection patterns for querying lists of entities with filtering and pagination.

### Collection Classes

Collection classes provide a consistent interface for working with lists of entities:

```mermaid
classDiagram
    class BaseCollection {
        -query
        -currentFilters
        -currentPage
        -itemsPerPage
        -total
        -items
        +init(filters, withDisabled)
        +getData()
    }

    class ProductCollection {
        +init(filters, withDisabled)
    }

    class CategoryCollection {
        +init(filters, withDisabled)
    }

    class OrderCollection {
        +init(filters)
    }

    class CollectionCollection {
        +init(filters)
    }

    BaseCollection <|-- ProductCollection
    BaseCollection <|-- CategoryCollection
    BaseCollection <|-- OrderCollection
    BaseCollection <|-- CollectionCollection
```

The collection pattern allows for consistent filtering and pagination across different entity types.

Sources: [packages/evershop/src/modules/catalog/graphql/types/Product/Product.resolvers.js:70-76](), [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:32-37](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:7-14]()

## Cart and Checkout GraphQL

The Cart GraphQL API enables shopping cart operations for the store frontend.

### Cart Types

The Cart schema defines several important types:

```mermaid
classDiagram
    class ShoppingCart {
        <<interface>>
        +String currency
        +Int customerId
        +String customerEmail
        +Price shippingFeeExclTax
        +Price discountAmount
        +Price subTotal
        +Price grandTotal
        +Int totalQty
        +String shippingMethod
        +String paymentMethod
        +Address shippingAddress
        +Address billingAddress
    }

    class Cart {
        +ID cartId
        +String uuid
        +CartItem[] items
        +CartAddress shippingAddress
        +CartAddress billingAddress
        +String addItemApi
        +String addPaymentMethodApi
        +String addShippingMethodApi
    }

    class ShoppingCartItem {
        <<interface>>
        +ID productId
        +String productSku
        +String productName
        +Price productPrice
        +Int qty
        +Price finalPrice
        +Price discountAmount
        +Price lineTotal
    }

    class CartItem {
        +ID cartItemId
        +String uuid
        +ID cartId
        +String removeApi
        +String updateQtyApi
    }

    class Address {
        <<interface>>
        +String fullName
        +String postcode
        +String telephone
        +Country country
        +String city
        +String address1
    }

    class CartAddress {
        +Int cartAddressId
        +String uuid
    }

    ShoppingCart <|.. Cart
    ShoppingCartItem <|.. CartItem
    Address <|.. CartAddress
    Cart "1" *-- "many" CartItem
    Cart "1" *-- "0..2" CartAddress
```

Sources: [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql]()

## Order Management GraphQL

The Order Management GraphQL API provides functionality for viewing and managing orders.

### Order Types

```mermaid
classDiagram
    class Order {
        +ID orderId
        +String uuid
        +String orderNumber
        +Status status
        +OrderItem[] items
        +OrderAddress shippingAddress
        +OrderAddress billingAddress
        +String currency
        +Price grandTotal
        +ShipmentStatus shipmentStatus
        +PaymentStatus paymentStatus
        +Activity[] activities
        +Shipment shipment
    }

    class Status {
        +String name
        +String code
        +String badge
        +String progress
    }

    class ShipmentStatus {
        +String name
        +String code
        +String badge
        +String progress
        +Boolean isDefault
        +Boolean isCancelable
    }

    class PaymentStatus {
        +String name
        +String code
        +String badge
        +String progress
        +Boolean isDefault
        +Boolean isCancelable
    }

    class OrderItem {
        +ID orderItemId
        +String uuid
        +ID orderId
        +ID productId
        +String productSku
        +String productName
        +Price productPrice
        +Int qty
        +Price finalPrice
        +Price discountAmount
        +Price lineTotal
    }

    class Activity {
        +Int orderActivityId
        +String comment
        +Int customerNotified
        +DateTime createdAt
    }

    class Shipment {
        +Int shipmentId
        +String uuid
        +String carrier
        +String trackingNumber
    }

    Order "1" *-- "many" OrderItem
    Order "1" *-- "many" Activity
    Order "1" *-- "0..1" Shipment
    Order "1" *-- "1" Status
    Order "1" *-- "1" ShipmentStatus
    Order "1" *-- "1" PaymentStatus
```

Sources: [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql](), [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql]()

## Admin-specific GraphQL Extensions

The Admin interface extends the base GraphQL API with additional functionality:

### Admin Order Extensions

```javascript
// From Order.admin.resolvers.js
module.exports = {
  Query: {
    orders: async (_, { filters = [] }) => {
      const query = getOrdersBaseQuery();
      const root = new OrderCollection(query);
      await root.init(filters);
      return root;
    }
  },
  Order: {
    editUrl: ({ uuid }) => buildUrl('orderEdit', { id: uuid }),
    createShipmentApi: ({ uuid }) => buildUrl('createShipment', { id: uuid }),
    cancelApi: ({ uuid }) => buildUrl('cancelOrder', { id: uuid }),
    // ...
  }
  // ...
}
```

These extensions provide admin-specific URLs, often corresponding to API endpoints for CRUD operations.

Sources: [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql]()

## Using GraphQL in React Components

The GraphQL API is used extensively in React components through a special export pattern. Components can define their data requirements using the `query` export:

```jsx
export const query = `
  query Query {
    order(uuid: getContextValue("orderId")) {
      shipmentStatus {
        code
        isCancelable
      }
      createShipmentApi
    },
    carriers {
      text: name
      value: code
    }
  }
`;
```

This query is processed by EverShop's build system and injected as props into the component.

Sources: [packages/evershop/src/modules/oms/pages/admin/orderEdit/ShipButton.jsx:133-152](), [packages/evershop/src/modules/catalog/pages/frontStore/productView/Variants.jsx:246-272]()

## Extending the GraphQL API

To extend the GraphQL API, you need to:

1. Create GraphQL type definitions (`.graphql` files)
2. Implement resolvers for those types
3. Export the resolvers module

For example, to add a new product-related type:

```graphql
# YourModule.graphql
type ProductAttribute {
  attributeId: ID!
  name: String!
  value: String!
}

extend type Product {
  attributes: [ProductAttribute]
}
```

```javascript
// YourModule.resolvers.js
module.exports = {
  Product: {
    attributes: async (product, _, { pool }) => {
      // Query implementation
      // ...
      return attributes;
    }
  }
};
```

## Working with Rich Text Content

EverShop uses a structured content format for rich text stored in the database. The GraphQL resolvers handle parsing this content:

```javascript
description: ({ description }) => {
  try {
    return JSON.parse(description);
  } catch (e) {
    // For backward compatibility, handle raw HTML
    const rowId = `r__${uuidv4()}`;
    return [
      {
        size: 1,
        id: rowId,
        columns: [
          {
            id: 'c__c5d90067-c786-4324-8e24-8e30520ac3d7',
            size: 1,
            data: {
              time: 1723347125344,
              blocks: [
                {
                  id: 'AU89ItzUa7',
                  type: 'raw',
                  data: {
                    html: description
                  }
                }
              ],
              version: '2.30.2'
            }
          }
        ]
      }
    ];
  }
}
```

This pattern is used consistently across product, category, collection, and CMS page descriptions.

Sources: [packages/evershop/src/modules/catalog/graphql/types/Product/Product.resolvers.js:25-57](), [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:150-182](), [packages/evershop/src/modules/cms/graphql/types/CmsPage/CmsPage.resolvers.js:29-61]()

## Error Handling

GraphQL errors are handled at multiple levels in the EverShop architecture:

1. **Resolver Level**: Resolvers catch and format errors
2. **API Middleware**: Middleware processes errors from resolvers
3. **Frontend Components**: React components handle error states

For example, the order cancellation API handles errors like this:

```javascript
// From cancelOrder.js
try {
  const { reason } = request.body;
  await cancelOrder(request.params.id, reason);
  response.status(OK);
  response.json({
    data: {}
  });
} catch (err) {
  response.status(INTERNAL_SERVER_ERROR);
  response.json({
    error: {
      status: INTERNAL_SERVER_ERROR,
      message: err.message
    }
  });
}
```

Sources: [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js]()

## Conclusion

The GraphQL API is a core component of EverShop's architecture, providing a flexible, efficient, and standardized way to access data across the application. It powers both the frontend store and admin interfaces, handling everything from product listings to order management.

By understanding the structure and patterns of the GraphQL API, developers can effectively work with existing functionality and extend the platform to meet custom requirements.

---

