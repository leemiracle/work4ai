<!-- source: DeepWiki mcp.deepwiki.com · repo gz-yami/mall4j · page 3 Product Management · fetched 2026-11-17 -->

# Product Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yami-shop-admin/src/main/java/com/yami/shop/admin/config/SwaggerConfiguration.java](yami-shop-admin/src/main/java/com/yami/shop/admin/config/SwaggerConfiguration.java)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/UserController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/UserController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/config/SwaggerConfiguration.java](yami-shop-api/src/main/java/com/yami/shop/api/config/SwaggerConfiguration.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/ProdCommDto.java](yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/ProdCommDto.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/model/User.java](yami-shop-bean/src/main/java/com/yami/shop/bean/model/User.java)
- [yami-shop-service/src/main/resources/mapper/CategoryMapper.xml](yami-shop-service/src/main/resources/mapper/CategoryMapper.xml)
- [yami-shop-service/src/main/resources/mapper/MessageMapper.xml](yami-shop-service/src/main/resources/mapper/MessageMapper.xml)
- [yami-shop-service/src/main/resources/mapper/UserAddrOrderMapper.xml](yami-shop-service/src/main/resources/mapper/UserAddrOrderMapper.xml)
- [yami-shop-sys/src/main/java/com/yami/shop/sys/dao/SysConfigMapper.java](yami-shop-sys/src/main/java/com/yami/shop/sys/dao/SysConfigMapper.java)

</details>



## Purpose and Scope

This document provides technical documentation on the product management system in Mall4j. It covers how products and categories are organized, stored, and managed within the e-commerce platform. This includes the data models, API endpoints, and workflows for maintaining product information.

For information about order processing and shopping cart functionality, see [Order System](#4).

## Overview

The product management system is a core component of Mall4j that allows merchants to organize, create, and manage their product catalog. It handles product categorization, product information storage, and product listings.

```mermaid
graph TD
    subgraph "Product Management System"
        ProdCat["Category Management"]
        ProdInfo["Product Information"]
        ProdList["Product Listing"]
        ProdSearch["Product Search"]
        ProdProp["Product Properties"]
    end
    
    Admin["Admin User"]
    Customer["Customer"]
    
    Admin -->|"Create/Update/Delete"| ProdCat
    Admin -->|"Create/Update/Delete"| ProdInfo
    Admin -->|"Manage"| ProdProp
    
    ProdCat -->|"Organizes"| ProdInfo
    ProdInfo -->|"Displayed in"| ProdList
    ProdList -->|"Viewed by"| Customer
    Customer -->|"Searches"| ProdSearch
    ProdSearch -->|"Finds"| ProdInfo
    ProdProp -->|"Enhances"| ProdInfo
```

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:30-144]()

## Category System

Products in Mall4j are organized using a hierarchical category system. Categories can have parent-child relationships, forming a tree structure that helps organize products logically.

### Category Data Model

The category system uses a hierarchical structure where each category can have a parent category and multiple child categories.

```mermaid
classDiagram
    class Category {
        +Long categoryId
        +Long parentId
        +String categoryName
        +String pic
        +Integer status
        +Integer seq
        +Long shopId
        +Date recTime
        +Integer grade
    }
    
    Category "1" --> "0..*" Category : parent-child
```

Sources: [yami-shop-service/src/main/resources/mapper/CategoryMapper.xml:5-52]()

### Category Operations

The system supports the following operations for category management:

| Operation | Endpoint | Description |
|-----------|----------|-------------|
| List Categories | GET /prod/category/table | Returns all categories for display in menu pages |
| Get Category | GET /prod/category/info/{categoryId} | Retrieves details of a specific category |
| Create Category | POST /prod/category | Creates a new product category |
| Update Category | PUT /prod/category | Updates an existing category |
| Delete Category | DELETE /prod/category/{categoryId} | Deletes a category (only if it has no children) |
| List All Categories | GET /prod/category/listCategory | Lists all categories (up to grade 2) |
| List Product Categories | GET /prod/category/listProdCategory | Returns a tree structure of product categories |

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:35-144]()

### Category Hierarchy

Categories in Mall4j are organized in a tree structure with a maximum of 3 levels (grades). This allows for efficient product organization and navigation.

```mermaid
graph TD
    subgraph "Category Hierarchy"
        RootCat["Root Category (grade 0)"]
        MainCat1["Main Category (grade 1)"]
        MainCat2["Main Category (grade 1)"]
        SubCat1["Sub Category (grade 2)"]
        SubCat2["Sub Category (grade 2)"]
        SubCat3["Sub Category (grade 2)"]
    end
    
    RootCat --> MainCat1
    RootCat --> MainCat2
    MainCat1 --> SubCat1
    MainCat1 --> SubCat2
    MainCat2 --> SubCat3
```

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:129-144]()

## Category Management Workflow

The following diagram illustrates the workflow for managing categories in the system:

```mermaid
sequenceDiagram
    participant Admin as "Admin User"
    participant Controller as "CategoryController"
    participant Service as "CategoryService"
    participant Mapper as "CategoryMapper"
    participant Database as "Database"
    
    Admin->>Controller: Request Category List
    Controller->>Service: tableCategory(shopId)
    Service->>Mapper: Query Categories
    Mapper->>Database: SQL Query
    Database-->>Mapper: Category Data
    Mapper-->>Service: Category List
    Service-->>Controller: Processed Category List
    Controller-->>Admin: Display Categories
    
    Admin->>Controller: Create/Update Category
    Controller->>Service: saveCategory/updateCategory
    Service->>Controller: Validation Result
    alt Validation Failed
        Controller-->>Admin: Error Message
    else Validation Passed
        Service->>Mapper: Insert/Update Query
        Mapper->>Database: Execute SQL
        Database-->>Mapper: Confirmation
        Mapper-->>Service: Operation Result
        Service-->>Controller: Success/Failure
        Controller-->>Admin: Confirmation Message
    end
```

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:67-109]()

## Category Validation Rules

When creating or updating categories, the system enforces the following validation rules:

1. Category names must be unique within a shop
2. A category cannot have itself as a parent
3. When changing a category from inactive to active status, its parent category must also be active
4. A category cannot be deleted if it has child categories

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:73-123]()

## Product-Category Relationship

Products in Mall4j are associated with categories to enable organization and filtering. Each product belongs to exactly one category, and categories can contain multiple products.

```mermaid
erDiagram
    CATEGORIES {
        bigint category_id PK
        bigint parent_id FK
        string category_name
        string pic
        int status
        int seq
    }
    
    PRODUCTS {
        bigint prod_id PK
        bigint shop_id FK
        string prod_name
        decimal price
        text brief
        text content
        string imgs
        int status
        bigint category_id FK
        int sold_num
        int total_stocks
    }
    
    CATEGORIES ||--o{ PRODUCTS : "contains"
```

Sources: [yami-shop-service/src/main/resources/mapper/CategoryMapper.xml:5-43]()

## Security and Permission Control

The product management system implements role-based access control through Spring Security. Different operations require specific permissions:

| Operation | Required Permission |
|-----------|---------------------|
| View Categories | prod:category:page |
| Create Category | prod:category:save |
| Update Category | prod:category:update |
| Delete Category | prod:category:delete |

These permissions ensure that only authorized users can perform specific product management operations.

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:47-117]()

## API Documentation

The Mall4j system uses Swagger (OpenAPI 3.0) for API documentation. The product management APIs are documented and available at the API documentation endpoint.

```mermaid
graph LR
    subgraph "API Documentation"
        SwaggerConfig["SwaggerConfiguration"]
        OpenAPI["OpenAPI Definition"]
        Endpoints["Product/Category Endpoints"]
    end
    
    SwaggerConfig -->|"Configures"| OpenAPI
    OpenAPI -->|"Documents"| Endpoints
    Developer["Developer"] -->|"Accesses"| OpenAPI
```

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/config/SwaggerConfiguration.java:11-43](), [yami-shop-api/src/main/java/com/yami/shop/api/config/SwaggerConfiguration.java:11-43]()

## Multi-tenant Support

The product management system in Mall4j supports multi-tenancy, allowing different shops to manage their own product catalogs independently. Shop IDs are used to isolate data between different merchants.

```mermaid
graph TD
    subgraph "Multi-tenant Product Management"
        Shop1["Shop 1"]
        Shop2["Shop 2"]
        Shop1Cat["Shop 1 Categories"]
        Shop2Cat["Shop 2 Categories"]
        Shop1Prod["Shop 1 Products"]
        Shop2Prod["Shop 2 Products"]
    end
    
    Shop1 -->|"Manages"| Shop1Cat
    Shop1 -->|"Manages"| Shop1Prod
    Shop2 -->|"Manages"| Shop2Cat
    Shop2 -->|"Manages"| Shop2Prod
    
    Shop1Cat -->|"Contains"| Shop1Prod
    Shop2Cat -->|"Contains"| Shop2Prod
```

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:71-89]()

## Summary

The Product Management system in Mall4j provides a robust framework for organizing and managing products through a hierarchical category structure. It supports multi-tenancy, role-based access control, and comprehensive API documentation. The system allows administrators to create, update, and manage both categories and products, with validation rules to maintain data integrity.

The product management functionality is primarily implemented in the following components:

1. CategoryController: Handles HTTP requests for category operations
2. CategoryService: Provides business logic for category management
3. CategoryMapper: Manages database interactions for categories

By understanding these components and their interactions, developers can effectively work with and extend the product management functionality in Mall4j.

---

