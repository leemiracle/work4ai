<!-- source: DeepWiki mcp.deepwiki.com · repo gz-yami/mall4j · page 7 Administrative Features · fetched 2026-11-17 -->

# Administrative Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yami-shop-admin/src/main/java/com/yami/shop/admin/config/SwaggerConfiguration.java](yami-shop-admin/src/main/java/com/yami/shop/admin/config/SwaggerConfiguration.java)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/UserController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/UserController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/config/SwaggerConfiguration.java](yami-shop-api/src/main/java/com/yami/shop/api/config/SwaggerConfiguration.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayNoticeController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/PayNoticeController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/listener/ConfirmOrderListener.java](yami-shop-api/src/main/java/com/yami/shop/api/listener/ConfirmOrderListener.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/ProdCommDto.java](yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/ProdCommDto.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/model/User.java](yami-shop-bean/src/main/java/com/yami/shop/bean/model/User.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/SmsLogServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/SmsLogServiceImpl.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportManagerServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportManagerServiceImpl.java)

</details>



## Purpose and Scope

This document details the administrative backend functionalities of the Mall4j e-commerce system. It covers the management interfaces and operations available to system administrators for controlling product categories, orders, users, and technical settings. For customer-facing features, see [User System](#5) and for product-related operations, see [Product Management](#3).

## Overview of Admin Features

The Mall4j administrative system provides a comprehensive set of tools for e-commerce management. These features are primarily accessed through the admin API (`yami-shop-admin`) which is separate from the customer-facing API.

```mermaid
flowchart TD
    subgraph "Administrative System Components"
        Admin["Admin Panel<br>(mall4v)"]
        AdminAPI["Admin API<br>(yami-shop-admin)<br>Port: 8085"]
        
        subgraph "Key Admin Controllers"
            UserMgmt["User Management<br>(UserController)"]
            CategoryMgmt["Category Management<br>(CategoryController)"]
            OrderMgmt["Order Management<br>(OrderController)"]
            TransportMgmt["Transport Management<br>(TransportManagerService)"]
            SMSMgmt["SMS Management<br>(SmsLogService)"]
        end
        
        subgraph "Admin Infrastructure"
            Security["Security & Permissions<br>(PreAuthorize annotations)"]
            Logging["System Logging<br>(SysLog annotations)"]
            APIDoc["API Documentation<br>(Swagger)"]
        end
    end
    
    Admin -->|"Admin requests"| AdminAPI
    AdminAPI --> UserMgmt
    AdminAPI --> CategoryMgmt
    AdminAPI --> OrderMgmt
    AdminAPI --> TransportMgmt
    AdminAPI --> SMSMgmt
    
    UserMgmt & CategoryMgmt & OrderMgmt --> Security
    UserMgmt & CategoryMgmt & OrderMgmt --> Logging
    AdminAPI --> APIDoc
```

Sources:
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java]()
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java]()
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/UserController.java]()
- [yami-shop-admin/src/main/java/com/yami/shop/admin/config/SwaggerConfiguration.java]()

## Security and Permissions

The administrative system uses Spring Security for authentication and a custom permission system. Every administrative endpoint is protected with the `@PreAuthorize` annotation that checks for specific permissions.

```mermaid
sequenceDiagram
    participant Admin as "Administrator"
    participant API as "Admin API"
    participant Security as "Security Utils"
    participant PMS as "Permission Service (@pms)"
    participant Controller as "Admin Controller"
    participant Service as "Business Service"
    
    Admin->>API: Request with Admin Token
    API->>Security: SecurityUtils.getSysUser()
    Security-->>API: SysUser (with shopId, permissions)
    API->>PMS: @pms.hasPermission('permission:code')
    PMS->>PMS: Check user permissions
    alt Has Permission
        PMS-->>API: true
        API->>Controller: Execute request
        Controller->>Security: Get current user's shopId
        Controller->>Service: Execute business logic 
        Service-->>Controller: Response
        Controller-->>Admin: Success response
    else No Permission
        PMS-->>API: false
        API-->>Admin: Access Denied (403)
    end
```

Sources:
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:47-48]()
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java:73-74]()
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/UserController.java:42-43]()

## User Management

The user management functionality allows administrators to view and manage customer accounts in the system.

### Available Operations

| Operation | Endpoint | Permission Required | Description |
|-----------|----------|---------------------|-------------|
| List Users | GET /admin/user/page | admin:user:page | Get paginated list of users with optional filtering |
| View User | GET /admin/user/info/{userId} | admin:user:info | Get detailed information about a specific user |
| Update User | PUT /admin/user | admin:user:update | Update user information |
| Delete Users | DELETE /admin/user | admin:user:delete | Delete one or more users |

### User Management Workflow

```mermaid
stateDiagram-v2
    [*] --> "List Users"
    state "List Users" as listUsers
    state "View User Details" as viewUser
    state "Update User" as updateUser
    state "Delete User" as deleteUser
    
    listUsers --> viewUser: Select user
    viewUser --> updateUser: Edit
    viewUser --> deleteUser: Delete
    updateUser --> listUsers: Save changes
    deleteUser --> listUsers: Confirm deletion
    
    listUsers --> [*]
```

Sources:
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/UserController.java:41-84]()
- [yami-shop-bean/src/main/java/com/yami/shop/bean/model/User.java]()

## Category Management

The category management functionality allows administrators to organize products into a hierarchical category structure.

### Available Operations

| Operation | Endpoint | Permission Required | Description |
|-----------|----------|---------------------|-------------|
| Category Table | GET /prod/category/table | prod:category:page | Get all categories in a structured table format |
| Category Info | GET /prod/category/info/{categoryId} | (none) | Get detailed information about a specific category |
| Save Category | POST /prod/category | prod:category:save | Create a new category |
| Update Category | PUT /prod/category | prod:category:update | Update an existing category |
| Delete Category | DELETE /prod/category/{categoryId} | prod:category:delete | Delete a category (if it has no children) |
| List Categories | GET /prod/category/listCategory | (none) | Get a simple list of categories |
| List Product Categories | GET /prod/category/listProdCategory | (none) | Get a tree of product categories |

### Category Management Workflow

```mermaid
flowchart TD
    A["List Categories<br>(table view)"] --> B["View Category Details"]
    A --> C["Create New Category"]
    B --> D["Update Category"]
    B --> E["Delete Category"]
    
    subgraph "Validation Checks"
        V1["Check if category<br>name exists"]
        V2["Check if parent<br>is self"]
        V3["Check if parent<br>status is normal"]
        V4["Check if has<br>child categories"]
    end
    
    C --> V1
    D --> V1
    D --> V2
    D --> V3
    E --> V4
    
    V1 -->|"Name exists"| F["Error: Name exists"]
    V2 -->|"Parent is self"| G["Error: Invalid parent"]
    V3 -->|"Parent inactive"| H["Error: Parent inactive"]
    V4 -->|"Has children"| I["Error: Delete children first"]
    
    V1 -->|"Valid"| J["Save to Database"]
    V2 & V3 -->|"Valid"| J
    V4 -->|"No children"| K["Delete from Database"]
```

Sources:
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:35-145]()

## Order Management

The order management functionality allows administrators to view, process, and analyze customer orders.

### Available Operations

| Operation | Endpoint | Permission Required | Description |
|-----------|----------|---------------------|-------------|
| List Orders | GET /order/order/page | order:order:page | Get paginated list of orders with optional filtering |
| View Order | GET /order/order/orderInfo/{orderNumber} | order:order:info | Get detailed information about a specific order |
| Process Delivery | PUT /order/order/delivery | order:order:delivery | Mark an order as shipped and provide shipping information |
| Export Waiting Orders | GET /order/order/waitingConsignmentExcel | order:order:waitingConsignmentExcel | Export waiting orders to Excel for shipping processing |
| Export Sold Orders | GET /order/order/soldExcel | order:order:soldExcel | Export completed sales to Excel for analysis |

### Order Management Workflow

```mermaid
stateDiagram-v2
    [*] --> "List Orders"
    
    state "List Orders" as listOrders
    state "View Order Details" as viewOrder
    state "Process Delivery" as processDelivery
    state "Export Orders" as exportOrders
    
    listOrders --> viewOrder: Select order
    viewOrder --> processDelivery: Ship order
    listOrders --> exportOrders: Export data
    
    state exportOrders {
        [*] --> waitingOrders
        [*] --> soldOrders
        waitingOrders: Waiting for Shipment
        soldOrders: Completed Sales
    }
    
    processDelivery --> listOrders
    exportOrders --> listOrders
```

Sources:
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java:49-286]()

## Transport Management

The transport management system calculates shipping costs based on complex rules, including:

1. Weight-based calculation
2. Volume-based calculation
3. Count-based calculation
4. Free shipping thresholds based on:
   - Order amount
   - Product quantity
   - Combination of amount and quantity

### Shipping Cost Calculation Logic

```mermaid
flowchart TD
    Start[Start Calculation] --> CheckFree{Has Free<br>Shipping Condition?}
    
    CheckFree -->|Yes| CheckCity{City Matches<br>Free Shipping Area?}
    CheckFree -->|No| CalculateFee[Calculate Regular Fee]
    
    CheckCity -->|Yes| CheckType{Check Free<br>Shipping Type}
    CheckCity -->|No| CalculateFee
    
    CheckType -->|Type 0| CheckPiece{Pieces ≥<br>Required?}
    CheckType -->|Type 1| CheckAmount{Amount ≥<br>Required?}
    CheckType -->|Type 2| CheckBoth{Pieces ≥ Required<br>AND<br>Amount ≥ Required?}
    
    CheckPiece -->|Yes| ReturnZero[Return 0]
    CheckPiece -->|No| CalculateFee
    
    CheckAmount -->|Yes| ReturnZero
    CheckAmount -->|No| CalculateFee
    
    CheckBoth -->|Yes| ReturnZero
    CheckBoth -->|No| CalculateFee
    
    CalculateFee --> GetPiece[Calculate pieces<br>based on charge type]
    GetPiece --> SetFirstFee[Set base fee]
    
    SetFirstFee --> CheckExtraPieces{Pieces > First Piece?}
    CheckExtraPieces -->|No| ReturnFee[Return fee]
    
    CheckExtraPieces -->|Yes| CalculateExtraFee[Calculate extra fee]
    CalculateExtraFee --> AddFees[Add base + extra fees]
    AddFees --> ReturnFee
    
    ReturnFee --> End[End]
    ReturnZero --> End
```

Sources:
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportManagerServiceImpl.java:31-151]()

## SMS Management

The SMS management system handles the sending and tracking of text messages, particularly for verification codes and notifications.

### SMS Features

- Sends verification codes with configurable templates
- Enforces daily limits on verification code messages
- Tracks SMS delivery status
- Integrates with Aliyun SMS service

### SMS Sending Process

```mermaid
sequenceDiagram
    participant Admin as "Admin System"
    participant SMS as "SmsLogService"
    participant DB as "SMS Log Database"
    participant Aliyun as "Aliyun SMS API"
    
    Admin->>SMS: sendSms(type, userId, mobile, params)
    
    alt SMS Type is VALID
        SMS->>DB: Check today's SMS count
        alt Count >= 10
            SMS-->>Admin: Exception: Daily limit reached
        end
        SMS->>DB: Invalidate previous codes
        SMS->>SMS: Generate random 6-digit code
    end
    
    SMS->>DB: Insert SMS log
    SMS->>Aliyun: Send SMS request
    
    alt Send Successful
        Aliyun-->>SMS: Success response
        SMS-->>Admin: Success
    else Send Failed
        Aliyun-->>SMS: Error response
        SMS-->>Admin: Exception: SMS sending failed
    end
```

Sources:
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/SmsLogServiceImpl.java:49-153]()

## API Documentation

The administrative system provides comprehensive API documentation using Swagger/OpenAPI 3.0.

### Swagger Configuration

The system automatically generates API documentation for all admin endpoints, which is accessible through the Swagger UI when the system is running in a development environment.

Key configuration:
- Title: "Mall4j接口文档"
- Description: "Mall4j接口文档，openapi3.0 接口，用于前端对接"
- Version: "v0.0.1"
- License: AGPL3.0

This enables frontend developers to easily understand and integrate with the administrative API endpoints.

Sources:
- [yami-shop-admin/src/main/java/com/yami/shop/admin/config/SwaggerConfiguration.java:25-43]()
- [yami-shop-api/src/main/java/com/yami/shop/api/config/SwaggerConfiguration.java:25-43]()

## Data Export Features

For reporting and logistics management, Mall4j provides robust data export functionality.

### Excel Export Capabilities

The system can generate formatted Excel files for:

1. **Waiting Consignment Orders** - For logistics and shipping departments
   - Includes order numbers, recipient details, product information, and shipping instructions
   - Layout optimized for shipping label generation

2. **Sales Reports** - For business analysis
   - Includes order numbers, timestamps, product details, and financial information
   - Consolidated view of sales performance

The export features handle large datasets efficiently by using streamed writing to prevent memory issues.

Sources:
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java:139-253]()
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java:270-286]()

## Admin System Integration Points

The administrative system integrates with several other Mall4j subsystems:

| Subsystem | Integration Point | Purpose |
|-----------|-------------------|---------|
| Product Management | Category and product controllers | Managing product catalog |
| Order Processing | Order controller | Tracking and fulfilling orders |
| User Management | User controller | Customer account oversight |
| Shipping | Transport service | Configuring shipping rules and rates |
| Notifications | SMS service | Customer communication |
| Security | Permission annotations | Access control |
| Data Storage | Database services | Persistent data management |

This integration provides administrators with a centralized control system for the entire e-commerce platform.

---

