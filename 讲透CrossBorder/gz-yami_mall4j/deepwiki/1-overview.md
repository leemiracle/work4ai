<!-- source: DeepWiki mcp.deepwiki.com · repo gz-yami/mall4j · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshot/33333333333333333333.png](screenshot/33333333333333333333.png)
- [screenshot/miniInfo.png](screenshot/miniInfo.png)
- [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/adapter/MallWebSecurityConfigurerAdapter.java](yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/adapter/MallWebSecurityConfigurerAdapter.java)

</details>



Mall4j is a comprehensive open-source e-commerce system designed for small to medium-sized businesses. Built on a modern tech stack with a microservices architecture, it provides a complete solution for online retail operations, implementing a B2C (Business to Customer) single-merchant model in the open-source version.

This document provides a high-level overview of the Mall4j system, explaining its architecture, components, and how they interact. For detailed information about specific subsystems, please refer to their dedicated pages in this wiki.

## System Purpose and Capabilities

Mall4j delivers a full-featured e-commerce platform with:

- Product management with complete SKU support
- Order processing workflow
- User account management
- Shopping cart functionality
- Payment integration
- Content management
- Administrator backend
- Multi-frontend applications (admin panel, mini program, H5)

The system is designed with front-end and back-end separation, follows best practices for security (including XSS protection), and incorporates distributed locking for multi-instance production environments.

Sources: [README.md:1-28]()

## Architecture Overview

Mall4j follows a modular architecture pattern with clear separation of concerns:

```mermaid
flowchart TD
    subgraph "Frontend Applications"
        mall4v["mall4v (Vue Admin Panel)"]
        mall4m["mall4m (Mini Program)"]
        mall4uni["mall4uni (Uni-App H5)"]
    end
    
    subgraph "Backend Services"
        yapi["yami-shop-api
        API Gateway (Port 8086)"]
        yadmin["yami-shop-admin
        Admin API (Port 8085)"]
        
        subgraph "Core Components"
            service["yami-shop-service
            Business Logic Layer"]
            bean["yami-shop-bean
            Data Models"]
            security["yami-shop-security
            Authentication & Authorization"]
            common["yami-shop-common
            Shared Utilities"]
            quartz["yami-shop-quartz
            Scheduled Tasks"]
        end
    end
    
    subgraph "Data Layer"
        db["MySQL Database
        Product, Order, User Data"]
        redis["Redis Cache
        Session & Frequent Access Data"]
        storage["Storage
        Images & Resources"]
    end

    mall4v -->|"Admin API Calls"| yadmin
    mall4m -->|"Customer API Calls"| yapi
    mall4uni -->|"Customer API Calls"| yapi
    
    yadmin --> service
    yapi --> service
    
    service --> bean
    service --> common
    service --> security
    
    yadmin --> security
    yapi --> security
    
    service -->|"Data Access"| db
    service -->|"Caching"| redis
    service -->|"File Storage"| storage
    
    yadmin -->|"Scheduled Jobs"| quartz
```

The architecture consists of three main layers:

1. **Frontend Applications**: Multiple client applications for different user interfaces
2. **Backend Services**: API gateways and core business logic components
3. **Data Layer**: Persistence, caching, and file storage

This design promotes scalability, maintainability, and separation of concerns.

Sources: [README.md:46-63]()

## Technical Stack

Mall4j leverages modern technologies for robust e-commerce operations:

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Backend Framework** | Spring Boot 3.0.4 | Core application framework |
| **Security** | Spring Security, Sa-Token 1.34.0 | Authentication and authorization |
| **Database Access** | MyBatis 3.5.10, MyBatisPlus 3.5.3.1 | ORM and data access |
| **Documentation** | Spring-doc 2.0.0, Knife4j 4.0.0 | API documentation |
| **Validation** | Jakarta Validation 3.0.2 | Data validation |
| **Cache & Distributed Locks** | Redisson 3.19.3 | Redis client with distributed features |
| **Connection Pool** | Hikari 5.0.1 | Database connection management |
| **Logging** | Logback 1.4.5 | Application logging |
| **Utilities** | Lombok 1.18.26, Hutool 5.8.15 | Development utilities |

Sources: [README.md:48-63]()

## Core Components

Mall4j's backend is organized into several key modules that serve specific functions:

```mermaid
graph TD
    subgraph "API Gateways"
        shopApi["yami-shop-api
        Customer-facing APIs"]
        shopAdmin["yami-shop-admin
        Administrator APIs"]
    end

    subgraph "Core Modules"
        service["yami-shop-service
        Business Logic"]
        bean["yami-shop-bean
        Data Models"]
        security["yami-shop-security
        Authentication"]
        common["yami-shop-common
        Shared Utilities"]
        quartz["yami-shop-quartz
        Scheduled Tasks"]
    end

    shopApi --> service
    shopAdmin --> service
    shopApi --> security
    shopAdmin --> security
    service --> bean
    service --> common
    shopAdmin --> quartz
```

Key components include:

1. **yami-shop-api**: Gateway for customer-facing functionalities (port 8086)
2. **yami-shop-admin**: Gateway for administrative operations (port 8085)
3. **yami-shop-service**: Contains business logic and service implementations
4. **yami-shop-bean**: Defines data models and DTOs
5. **yami-shop-security**: Implements authentication and authorization
6. **yami-shop-common**: Provides utility functions and common tools
7. **yami-shop-quartz**: Manages scheduled tasks and background jobs

Each module has a specific responsibility, enabling modular development and maintenance.

Sources: [README.md:31-38](), [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/adapter/MallWebSecurityConfigurerAdapter.java:1-30]()

## Primary Business Domains

The system implements several key business domains that form the core of the e-commerce platform:

```mermaid
graph LR
    subgraph "Product Domain"
        PM["Product Management"] --- CM["Category Management"]
        PM --- PI["Product Inventory"]
        PM --- PP["Product Properties"]
    end

    subgraph "Order Domain"
        SC["Shopping Cart"] --- CO["Checkout"]
        CO --- OP["Order Processing"]
        OP --- SP["Shipping"]
    end

    subgraph "User Domain"
        UA["User Accounts"] --- UP["User Profiles"]
        UA --- AA["Authentication"]
    end

    subgraph "Content Domain"
        BN["Banner Management"] --- CM2["Content Management"]
    end

    subgraph "Payment Domain"
        PG["Payment Gateway"] --- PR["Payment Records"]
    end

    PM --> SC
    SC --> CO
    UA --> SC
    UA --> CO
    PG --> OP
```

Each domain contains specific business logic that addresses different aspects of e-commerce operations:

1. **Product Domain**: Manages product information, categories, and inventory
2. **Order Domain**: Handles the order lifecycle from cart to fulfillment
3. **User Domain**: Manages customer accounts and authentication
4. **Content Domain**: Controls the storefront content and appearance
5. **Payment Domain**: Processes and tracks payments

These domains interact to deliver a cohesive e-commerce experience.

Sources: [README.md:8-9]()

## Database Model

The Mall4j database follows a B2C e-commerce design with these core entities:

```mermaid
erDiagram
    USERS {
        string user_id PK
        string nick_name
        string user_mobile
        string status
    }
    
    PRODUCTS {
        bigint prod_id PK
        bigint shop_id FK
        string prod_name
        decimal price
        int status
        bigint category_id FK
        int sold_num
        int total_stocks
    }
    
    CATEGORIES {
        bigint category_id PK
        bigint parent_id FK
        string category_name
        int status
        int seq
    }
    
    ORDERS {
        string order_number PK
        string user_id FK
        decimal actual_total
        decimal freight_amount
        int status
        date create_time
    }
    
    ORDER_ITEMS {
        bigint order_item_id PK
        string order_number FK
        bigint prod_id FK
        bigint sku_id FK
        int prod_count
        decimal product_total_amount
    }
    
    BASKET {
        bigint basket_id PK
        string user_id FK
        bigint prod_id FK
        bigint sku_id FK
        int basket_count
        date create_time
    }
    
    USERS ||--o{ ORDERS : places
    USERS ||--o{ BASKET : has
    PRODUCTS }o--|| CATEGORIES : belongs_to
    PRODUCTS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ BASKET : added_to
    ORDERS ||--o{ ORDER_ITEMS : includes
```

The schema enables:
- Product management with categorization
- User account tracking
- Shopping cart functionality
- Order processing with line items
- Inventory management

Sources: [README.md:8-9]()

## Security Implementation

Mall4j employs a comprehensive security approach:

```mermaid
sequenceDiagram
    participant User
    participant API as "API Gateway"
    participant Auth as "Security Module"
    participant Token as "Token Store"
    participant Redis
    participant Service
    
    User->>API: Authentication Request
    API->>Auth: Process Authentication
    Auth->>Token: Generate Token
    Token->>Redis: Store User Session
    Token-->>Auth: Return Token
    Auth-->>API: Authentication Response
    API-->>User: Return Token to User
    
    User->>API: API Request with Token
    API->>Auth: Validate Token
    Auth->>Redis: Verify Session
    Redis-->>Auth: Session Data
    Auth-->>API: Authorization Result
    API->>Service: Process Request
    Service-->>API: Response
    API-->>User: API Response
```

Key security features:
- Token-based authentication
- Redis-based session storage
- Stateless API design
- XSS attack prevention
- Role-based access control

The system utilizes Spring Security Web for general web security and Sa-Token for lightweight Java authorization.

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/adapter/MallWebSecurityConfigurerAdapter.java:1-30](), [README.md:52-53]()

## Frontend Applications

Mall4j provides three different frontend applications to cater to various user needs:

| Application | Technology | Purpose | Users |
|-------------|------------|---------|-------|
| **mall4v** | Vue.js | Admin Panel | Store administrators |
| **mall4m** | WeChat Mini Program | Mobile Shopping | Customers on WeChat |
| **mall4uni** | Uni-App | H5/App Shopping | Customers on web/mobile |

Each frontend application consumes APIs from the backend services:
- mall4v communicates with yami-shop-admin
- mall4m and mall4uni communicate with yami-shop-api

The frontend applications are developed separately from the backend, enabling independent updates and maintenance.

Sources: [README.md:32-38](), [README.md:94-95]()

## Deployment Architecture

Mall4j supports containerized deployment through Docker:

```mermaid
graph TD
    subgraph "Docker Environment"
        mall4j-api["mall4j-api
        Customer API (Port 8086)"]
        mall4j-admin["mall4j-admin
        Admin API (Port 8085)"]
        mall4j-mysql["mall4j-mysql
        Database (Port 3306)"]
        mall4j-redis["mall4j-redis
        Cache (Port 6379)"]
    end
    
    subgraph "Web Server"
        nginx["Nginx
        Reverse Proxy"]
    end
    
    subgraph "Storage"
        localFiles["Local Storage
        (Default)"]
        qiniuCloud["Qiniu Cloud Storage
        (Optional)"]
    end
    
    clients["Client Applications
    (mall4v, mall4m, mall4uni)"]
    
    clients -->|"HTTP/HTTPS"| nginx
    nginx -->|"API Requests"| mall4j-api
    nginx -->|"Admin Requests"| mall4j-admin
    
    mall4j-api --> mall4j-mysql
    mall4j-api --> mall4j-redis
    mall4j-admin --> mall4j-mysql
    mall4j-admin --> mall4j-redis
    
    mall4j-api -->|"File Storage"| localFiles
    mall4j-api -->|"Cloud Storage"| qiniuCloud
    mall4j-admin -->|"File Storage"| localFiles
    mall4j-admin -->|"Cloud Storage"| qiniuCloud
```

This containerized approach enables:
- Consistent environments across deployments
- Scalability for handling increased load
- Easier management and updates
- Flexible deployment options (development, staging, production)

Sources: [README.md:70-78]()

## Getting Started

To get started with Mall4j:

1. **Prerequisites**: 
   - JDK 17+
   - MySQL 5.7+
   - Redis 5+
   - Maven 3.6+
   - Node.js 14+ (for frontend development)

2. **Backend Setup**:
   - Clone the repository
   - Configure database credentials in application properties
   - Build the project with Maven
   - Run the application

3. **Frontend Setup**:
   - Clone the respective frontend repositories (mall4v, mall4m, or mall4uni)
   - Install dependencies
   - Configure API endpoints
   - Build and run the applications

Detailed setup instructions are available in the project documentation and through video tutorials.

Sources: [README.md:70-78](), [README.md:17-20]()

## Related Pages

For more detailed information about specific aspects of Mall4j, refer to the following pages:

- [Architecture](#2) - Detailed system architecture
- [Frontend Applications](#2.1) - Frontend application details
- [Backend Services](#2.2) - Backend service components
- [Product Management](#3) - Product features and management
- [Order System](#4) - Order processing workflow
- [User System](#5) - User management and authentication
- [Payment System](#6) - Payment processing
- [Developer Setup](#9) - Complete setup guide for developers

---

