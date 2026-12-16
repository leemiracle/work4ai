<!-- source: DeepWiki mcp.deepwiki.com · repo unopim/unopim · page 8 API · fetched 2026-11-17 -->

# API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php)
- [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php)
- [packages/Webkul/AdminApi/src/Config/api.php](packages/Webkul/AdminApi/src/Config/api.php)
- [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php)
- [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ConfigurableProductController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ConfigurableProductController.php)
- [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ProductController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ProductController.php)
- [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php)
- [packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php](packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php)
- [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php](packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php)
- [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryTest.php](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryTest.php)
- [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiConfigurableProductTest.php](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiConfigurableProductTest.php)
- [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiProductTest.php](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiProductTest.php)
- [packages/Webkul/Product/src/Validator/ProductValuesValidator.php](packages/Webkul/Product/src/Validator/ProductValuesValidator.php)
- [packages/Webkul/Product/src/Validator/Rule/AttributeValueRule.php](packages/Webkul/Product/src/Validator/Rule/AttributeValueRule.php)

</details>



This page documents the REST API of the UnoPim system, which provides programmatic access to manage product information, categories, attributes, and other resources. The API follows RESTful practices and uses JSON for request and response formats.

For information about the Admin UI interface, see [Admin Interface](#4).

## API Architecture

The UnoPim API is built using a layered architecture that provides a clear separation of concerns and promotes maintainability. The API follows a controller-datasource-repository pattern where controllers handle HTTP requests, data sources manage data transformation, and repositories interact with the database.

```mermaid
graph TD
    subgraph "API Clients"
        Client["External Client"]
    end

    subgraph "API Layer"
        Router["Laravel Router"]
        Middleware["API Middleware<br/>- Authentication<br/>- JSON Acceptance<br/>- Locale"]
        Controllers["API Controllers<br/>(SimpleProductController,<br/>CategoryController, etc.)"]
    end

    subgraph "Data Processing"
        DataSources["ApiDataSource Classes<br/>(SimpleProductDataSource,<br/>CategoryDataSource, etc.)"]
        Validators["Validators<br/>(ProductValuesValidator,<br/>AttributeValueRule, etc.)"]
    end

    subgraph "Data Access"
        Repositories["Repositories<br/>(ProductRepository,<br/>CategoryRepository, etc.)"]
        Models["Models<br/>(Product, Category, etc.)"]
        DB[("Database")]
    end

    Client --> Router
    Router --> Middleware
    Middleware --> Controllers
    Controllers --> DataSources
    Controllers --> Validators
    DataSources --> Repositories
    Validators --> Repositories
    Repositories --> Models
    Models --> DB
```

Sources: [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php](packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ProductController.php](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ProductController.php), [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php)

### API Request Flow

1. **Client sends request**: External systems make HTTP requests to the API endpoints
2. **Middleware processing**: Requests pass through middleware for authentication, JSON validation, and locale handling
3. **Controller action**: The appropriate controller method processes the request
4. **Validation**: Input data is validated using custom validators
5. **Data retrieval/manipulation**: Controllers use repositories to interact with database models
6. **Response formatting**: Data is formatted by data sources and returned as JSON

## Authentication

The UnoPim API uses OAuth 2.0 via Laravel Passport for authentication. API clients need to obtain access tokens to make authenticated requests.

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Auth as "OAuth Server"
    participant API as "API Endpoints"
    
    Client->>Auth: Request access token with credentials
    Auth->>Client: Return access_token and refresh_token
    Client->>API: Request with Authorization: Bearer {access_token}
    API->>Client: Return requested resource
    
    Note over Client, API: When token expires
    
    Client->>Auth: Request new token with refresh_token
    Auth->>Client: Return new access_token
```

Token configuration is defined in the environment settings:

- `ACCESS_TOKEN_TTL`: Default 3600 seconds (1 hour)
- `REFRESH_TOKEN_TTL`: Default 3600 seconds (1 hour)

Sources: [.env.example:63-64](.env.example:63-64), [packages/Webkul/AdminApi/src/Config/api.php](packages/Webkul/AdminApi/src/Config/api.php), [packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php:103-117](packages/Webkul/AdminApi/src/Providers/AdminApiServiceProvider.php:103-117)

## API Resources and Endpoints

The API provides access to various resources through dedicated endpoints. All endpoints are prefixed with `/api` and require authentication.

### Catalog Resources

| Resource | Description |
|----------|-------------|
| Products | Manage simple and configurable products |
| Categories | Manage product categories |
| Attributes | Manage product attributes |
| Attribute Families | Manage attribute families |
| Attribute Groups | Manage attribute groups |
| Category Fields | Manage category fields and options |
| Media Files | Upload and manage product and category media |

### Product Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products` | List simple products |
| GET | `/api/products/{code}` | Get a simple product by SKU |
| POST | `/api/products` | Create a simple product |
| PUT | `/api/products/{code}` | Update a simple product |
| PATCH | `/api/products/{sku}` | Partially update a simple product |
| DELETE | `/api/products/{code}` | Delete a simple product |
| GET | `/api/configrable-products` | List configurable products |
| GET | `/api/configrable-products/{code}` | Get a configurable product by SKU |
| POST | `/api/configrable-products` | Create a configurable product |
| PUT | `/api/configrable-products/{code}` | Update a configurable product |
| PATCH | `/api/configrable-products/{code}` | Partially update a configurable product |

### Category Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/categories` | List categories |
| GET | `/api/categories/{code}` | Get a category by code |
| POST | `/api/categories` | Create a category |
| PUT | `/api/categories/{code}` | Update a category |
| PATCH | `/api/categories/{code}` | Partially update a category |
| DELETE | `/api/categories/{code}` | Delete a category |

Sources: [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:81-89](packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:81-89), [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:59-66](packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:59-66), [packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:93-99](packages/Webkul/AdminApi/src/Routes/V1/catalog-routes.php:93-99)

## Request and Response Format

### Request Format

Requests to the API should use JSON format and include the appropriate HTTP headers:

```
Accept: application/json
Content-Type: application/json
Authorization: Bearer {access_token}
```

### Response Format

API responses are in JSON format and follow a consistent structure:

#### Success Response

```json
{
  "success": true,
  "message": "Operation successful message",
  "data": { ... }  // For GET requests
}
```

#### Error Response

```json
{
  "success": false,
  "message": "Error message",
  "errors": { ... }  // Validation errors
}
```

#### Pagination

List endpoints return paginated results with metadata:

```json
{
  "data": [ ... ],
  "current_page": 1,
  "last_page": 10,
  "total": 100,
  "links": {
    "first": "...",
    "last": "...",
    "next": "...",
    "prev": "..."
  }
}
```

## Working with Products

The API allows for managing different product types, primarily simple products and configurable products (with variants).

### Product Data Structure

```mermaid
graph TD
    subgraph "Product Structure"
        Product["Product"]
        sku["sku: string"]
        status["status: boolean"]
        type["type: string<br/>(simple, configurable)"]
        family["family: string<br/>(attribute family code)"]
        values["values: object"]
        additional["additional: object"]
    end
    
    subgraph "Product Values"
        common["common: object<br/>(sku, name, etc.)"]
        categories["categories: array"]
        locale_specific["locale_specific: object"]
        channel_specific["channel_specific: object"]
        channel_locale_specific["channel_locale_specific: object"]
        associations["associations: object"]
    end
    
    Product --> sku
    Product --> status
    Product --> type
    Product --> family
    Product --> values
    Product --> additional
    
    values --> common
    values --> categories
    values --> locale_specific
    values --> channel_specific
    values --> channel_locale_specific
    values --> associations
```

Sources: [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php:235-257](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php:235-257), [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiProductTest.php:18-64](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiProductTest.php:18-64)

### Creating a Simple Product

To create a simple product, send a POST request to `/api/products` with the product data:

```json
{
  "status": true,
  "family": "default",
  "values": {
    "common": {
      "sku": "simple-product-123",
      "name": "Simple Product",
      "price": {
        "USD": "19.99"
      }
    },
    "categories": ["category-code-1", "category-code-2"]
  }
}
```

### Working with Configurable Products

Configurable products have multiple variants with different attribute combinations:

```json
{
  "status": true,
  "family": "default",
  "values": {
    "common": {
      "sku": "config-product-123",
      "name": "Configurable Product"
    }
  },
  "super_attributes": ["size", "color"]
}
```

Once the configurable product is created, you can add variants to it:

```json
{
  "parent": "config-product-123",
  "family": "default",
  "values": {
    "common": {
      "sku": "variant-123"
    }
  },
  "variant": {
    "attributes": {
      "size": "small",
      "color": "blue"
    }
  }
}
```

Sources: [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php:69-136](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php:69-136), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ConfigurableProductController.php:44-100](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/ConfigurableProductController.php:44-100)

## Working with Categories

The API provides endpoints to manage product categories, which can be hierarchical.

### Category Data Structure

```mermaid
graph TD
    subgraph "Category Structure"
        Category["Category"]
        code["code: string"]
        parent["parent: string<br/>(parent category code)"]
        additional_data["additional_data: object"]
    end
    
    subgraph "Additional Data"
        common["common: object"]
        locale_specific["locale_specific: object<br/>{locale_code: {name: string, ...}}"]
    end
    
    Category --> code
    Category --> parent
    Category --> additional_data
    
    additional_data --> common
    additional_data --> locale_specific
```

Sources: [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php:54-65](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php:54-65), [packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryTest.php:14-39](packages/Webkul/AdminApi/tests/Feature/Catalog/ApiCategoryTest.php:14-39)

### Creating a Category

To create a category, send a POST request to `/api/categories` with the category data:

```json
{
  "code": "new-category",
  "parent": "parent-category-code",
  "additional_data": {
    "locale_specific": {
      "en_US": {
        "name": "New Category"
      }
    }
  }
}
```

### Updating a Category

To update a category, send a PUT request to `/api/categories/{code}` with the updated data. For partial updates, use PATCH:

```json
{
  "parent": "new-parent-category",
  "additional_data": {
    "locale_specific": {
      "en_US": {
        "name": "Updated Category Name"
      }
    }
  }
}
```

Sources: [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:97-132](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:97-132), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:206-264](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:206-264)

## Validation

The API uses validation to ensure data integrity. Validation errors are returned with appropriate error messages.

### Product Validation

Products are validated for:
- Required fields (SKU, attribute family)
- Unique fields (SKU, other unique attributes)
- Attribute-specific validations (data types, formats)
- Super attributes (for configurable products)

### Category Validation

Categories are validated for:
- Required fields (code)
- Unique fields (code)
- Parent-child relationships (preventing circular references)
- Root category constraints (categories linked to channels)

```mermaid
graph TD
    subgraph "Validation Process"
        Request["API Request"]
        Controller["Controller"]
        Validation["Validation Layer"]
        ValidationRules["Validation Rules<br/>- Required Fields<br/>- Unique Values<br/>- Type Checking<br/>- Relationships"]
        Repository["Repository"]
        
        Request --> Controller
        Controller --> Validation
        Validation --> ValidationRules
        Validation -->|Valid| Repository
        Validation -->|Invalid| ErrorResponse["Error Response<br/>(422 Unprocessable Entity)"]
    end
```

Sources: [packages/Webkul/Product/src/Validator/ProductValuesValidator.php](packages/Webkul/Product/src/Validator/ProductValuesValidator.php), [packages/Webkul/Product/src/Validator/Rule/AttributeValueRule.php](packages/Webkul/Product/src/Validator/Rule/AttributeValueRule.php)

## Error Handling

The API uses standard HTTP status codes and consistent error responses:

| Status Code | Description |
|-------------|-------------|
| 200 | OK - Request succeeded |
| 201 | Created - Resource was successfully created |
| 400 | Bad Request - Invalid request format or parameters |
| 401 | Unauthorized - Authentication failure |
| 404 | Not Found - Resource not found |
| 422 | Unprocessable Entity - Validation errors |
| 500 | Internal Server Error - Server-side error |

Error responses include detailed messages to help diagnose and fix issues:

```json
{
  "success": false,
  "message": "The given data was invalid.",
  "errors": {
    "values.common.sku": ["The sku field is required."],
    "family": ["The selected family is invalid."]
  }
}
```

Sources: [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php:22-36](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/SimpleProductController.php:22-36), [packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:56-88](packages/Webkul/AdminApi/src/Http/Controllers/API/Catalog/CategoryController.php:56-88)

## Filtering and Pagination

The API supports filtering data by various parameters and paginating results for list endpoints.

### Filtering

The data sources implement filtering capabilities through the `operatorByFilter` method, which supports various operators:

- Equals (`=`)
- In List (`IN`)
- Not In List (`NOT IN`)

Filters can be applied to different fields depending on the resource.

### Pagination

List endpoints return paginated results with metadata for navigation:

```json
{
  "data": [...],
  "current_page": 1,
  "last_page": 5,
  "total": 100,
  "links": {
    "first": "...",
    "last": "...",
    "next": "...",
    "prev": "..."
  }
}
```

Sources: [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php:148-168](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/ProductDataSource.php:148-168), [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php:113-138](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/CategoryDataSource.php:113-138)

---

