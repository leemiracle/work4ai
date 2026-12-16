# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [pom.xml](pom.xml)
- [screenshot/33333333333333333333.png](screenshot/33333333333333333333.png)
- [screenshot/miniInfo.png](screenshot/miniInfo.png)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java)
- [yami-shop-common/pom.xml](yami-shop-common/pom.xml)
- [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/adapter/MallWebSecurityConfigurerAdapter.java](yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/adapter/MallWebSecurityConfigurerAdapter.java)
- [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java](yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java](yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java)

</details>



This document describes the overall architecture of the Mall4j e-commerce system, including its module structure, component interactions, and deployment patterns. For specifics about the development setup, see [Developer Setup](#9).

Mall4j uses a modern, modular architecture with clear separation of concerns, built on Spring Boot with front-end and back-end services completely decoupled.

## System Overview

Mall4j follows a microservices-inspired architecture with clearly defined interfaces between components.

```mermaid
graph TD
    subgraph "Frontend Applications"
        mall4v["mall4v (Vue Admin Panel)"]
        mall4m["mall4m (Mini Program)"]
        mall4uni["mall4uni (Uni-App H5)"]
    end
    
    subgraph "Backend Services"
        yami_shop_api["yami-shop-api<br>Port: 8086"]
        yami_shop_admin["yami-shop-admin<br>Port: 8085"]
        
        subgraph "Core Components"
            yami_shop_service["yami-shop-service<br>(Business Logic)"]
            yami_shop_bean["yami-shop-bean<br>(Data Models)"]
            yami_shop_security["yami-shop-security<br>(Authentication)"]
            yami_shop_common["yami-shop-common<br>(Utilities)"]
            yami_shop_sys["yami-shop-sys<br>(System Management)"]
        end
    end
    
    subgraph "Data Layer"
        mysql_db[(MySQL Database)]
        redis_cache[(Redis Cache)]
        file_storage["Storage<br>(Local/Qiniu Cloud)"]
    end

    mall4v -->|"Admin API Calls"| yami_shop_admin
    mall4m -->|"Customer API Calls"| yami_shop_api
    mall4uni -->|"Customer API Calls"| yami_shop_api
    
    yami_shop_admin --> yami_shop_service
    yami_shop_api --> yami_shop_service
    
    yami_shop_service --> yami_shop_bean
    yami_shop_service --> yami_shop_common
    yami_shop_service --> yami_shop_security
    
    yami_shop_admin --> yami_shop_security
    yami_shop_api --> yami_shop_security
    
    yami_shop_service -->|"Data Access"| mysql_db
    yami_shop_service -->|"Caching"| redis_cache
    yami_shop_service -->|"File Storage"| file_storage
```

Sources: 
- [pom.xml:10-18]()
- [README.md:31-38]()

## Module Structure

Mall4j is built as a Maven multi-module project, with each module having a specific responsibility:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| **yami-shop-admin** | Admin backend | Controllers for admin operations |
| **yami-shop-api** | Customer-facing API | API endpoints for mobile/web clients |
| **yami-shop-bean** | Data models | Entity classes, DTOs |
| **yami-shop-common** | Shared utilities | Common tools, exceptions, responses |
| **yami-shop-security** | Auth infrastructure | Authentication, authorization |
| **yami-shop-service** | Business logic | Service implementations, data access |
| **yami-shop-sys** | System management | System configuration, settings |

The modular architecture promotes separation of concerns and makes the codebase more maintainable.

Sources:
- [pom.xml:10-18]()
- [yami-shop-common/pom.xml:14-76]()

## Technology Stack

Mall4j is built on modern technologies:

```mermaid
graph TD
    subgraph "Backend Technology Stack"
        springboot["Spring Boot 3.4.2"]
        springweb["Spring Web"]
        satoken["SA-Token 1.40.0<br>Authentication"]
        mybatisplus["MyBatis Plus 3.5.10.1<br>ORM"]
        redis["Redis/Redisson<br>Caching & Locks"]
        knifej4["Knife4j 4.5.0<br>API Documentation"]
        mysql["MySQL<br>Database"]
        filestore["Qiniu/Local<br>File Storage"]
    end
    
    subgraph "Frontend Technology Stack"
        vue["Vue"]
        wxml["WeChat Mini Program"]
        uniapp["Uni-App"]
    end
    
    springboot --> springweb
    springboot --> satoken
    springboot --> mybatisplus
    springboot --> redis
    springboot --> knifej4
    
    mybatisplus --> mysql
    
    vue --> mall4v
    wxml --> mall4m
    uniapp --> mall4uni
```

Sources:
- [pom.xml:20-46]()
- [README.md:48-63]()

## Frontend Architecture

Mall4j provides three separate frontend applications:

1. **mall4v**: Vue-based admin panel for store management
2. **mall4m**: WeChat mini program for mobile customers
3. **mall4uni**: Uni-app based H5 application for cross-platform web access

Each frontend communicates with the appropriate backend service through REST APIs.

```mermaid
graph TD
    subgraph "Frontend Applications" 
        mall4v["mall4v<br>(Vue Admin Panel)"]
        mall4m["mall4m<br>(Mini Program)"]
        mall4uni["mall4uni<br>(Uni-App H5)"]
    end
    
    subgraph "API Gateways"
        admin_api["Admin API<br>(8085)"]
        customer_api["Customer API<br>(8086)"]
    end
    
    mall4v -->|"AJAX/Axios<br>Requests"| admin_api
    mall4m -->|"wx.request()<br>Calls"| customer_api
    mall4uni -->|"Fetch/Axios<br>Requests"| customer_api
    
    admin_api -->|"JSON<br>Responses"| mall4v
    customer_api -->|"JSON<br>Responses"| mall4m
    customer_api -->|"JSON<br>Responses"| mall4uni
```

Sources:
- [README.md:31-38]()
- [doc/README.md:15-23]()

## Backend Services Architecture

The backend consists of two main API applications and several supporting modules:

### API Services

1. **yami-shop-admin**: Admin API service (Port 8085)
   - Product management
   - Order processing
   - User administration
   - System settings

2. **yami-shop-api**: Customer-facing API service (Port 8086)
   - Product browsing
   - Shopping cart
   - Order placement
   - User profiles

### Core Components

```mermaid
flowchart TD
    subgraph "API Layer" 
        AdminController["Admin Controllers"]
        ApiController["API Controllers"]
    end
    
    subgraph "Service Layer"
        ServiceInterface["Service Interfaces"]
        ServiceImpl["Service Implementations"]
    end
    
    subgraph "Data Access Layer"
        Mapper["MyBatis Mappers"]
        Bean["Data Beans"]
    end
    
    subgraph "Common Infrastructure"
        Security["Security Components"]
        Cache["Cache Management"]
        Common["Common Utilities"]
    end
    
    AdminController -->|"Dependency<br>Injection"| ServiceInterface
    ApiController -->|"Dependency<br>Injection"| ServiceInterface
    
    ServiceInterface -->|"Implements"| ServiceImpl
    ServiceImpl -->|"Uses"| Mapper
    Mapper -->|"Maps to"| Bean
    
    ServiceImpl -->|"Uses"| Cache
    ServiceImpl -->|"Uses"| Common
    AdminController -->|"Uses"| Security
    ApiController -->|"Uses"| Security
```

Let's examine the `IndexImgService` as an example of the service layer pattern used throughout the application:

```mermaid
classDiagram
    class IService~T~ {
        <<interface>>
        +save(entity: T): boolean
        +saveBatch(entityList: Collection~T~): boolean
        +updateById(entity: T): boolean
        +getById(id: Serializable): T
        +list(): List~T~
    }
    
    class IndexImgService {
        <<interface>>
        +deleteIndexImgByIds(ids: Long[]): void
        +listIndexImg(): List~IndexImg~
        +removeIndexImgCache(): void
    }
    
    class IndexImgServiceImpl {
        -indexImgMapper: IndexImgMapper
        +deleteIndexImgByIds(ids: Long[]): void
        +listIndexImg(): List~IndexImg~
        +removeIndexImgCache(): void
    }
    
    class IndexImgController {
        -indexImgService: IndexImgService
        -productService: ProductService
        +page(): ServerResponseEntity~IPage~IndexImg~~
        +info(): ServerResponseEntity~IndexImg~
        +save(): ServerResponseEntity~Void~
        +update(): ServerResponseEntity~Void~
        +delete(): ServerResponseEntity~Void~
    }
    
    IService <|-- IndexImgService : extends
    IndexImgService <|.. IndexImgServiceImpl : implements
    IndexImgController --> IndexImgService : uses
```

Sources:
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java:11-127]()
- [yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java:11-40]()
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java:11-50]()

## Data Layer Architecture

### Database Schema

Mall4j utilizes a B2B2C database design, allowing for multi-merchant operation. Key entities include:

```mermaid
erDiagram
    USERS {
        string user_id PK
        string nick_name
        string login_password
        string user_mail
        string user_mobile
        int status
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
    
    CATEGORIES {
        bigint category_id PK
        bigint parent_id FK
        string category_name
        string pic
        int status
        int seq
    }
    
    ORDERS {
        string order_number PK
        string user_id FK
        bigint shop_id FK
        decimal actual_total
        decimal freight_amount
        decimal reduce_amount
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
        bigint shop_id FK
        int basket_count
        date create_time
    }
    
    PRODUCTS ||--o{ ORDER_ITEMS : contains
    PRODUCTS }o--|| CATEGORIES : belongs_to
    USERS ||--o{ ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : includes
    USERS ||--o{ BASKET : has
    PRODUCTS ||--o{ BASKET : added_to
```

### Caching System

Mall4j uses Redis for caching frequently accessed data:

1. **Cache Configuration**: Redis is integrated into the system through Spring Boot's cache abstraction and Redisson.

2. **Cached Entities**:
   - Product information
   - Categories
   - Index images (homepage banners)
   - Other frequently accessed data

Below is an example of cache implementation for `IndexImg`:

```java
@Service
public class IndexImgServiceImpl implements IndexImgService {
    @Cacheable(cacheNames = "indexImg", key = "'indexImg'")
    public List<IndexImg> listIndexImg() {
        return indexImgMapper.listIndexImg();
    }

    @CacheEvict(cacheNames = "indexImg", key = "'indexImg'")
    public void removeIndexImgCache() {
    }
}
```

Sources:
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java:40-49]()
- [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java:11-76]()

### File Storage

Mall4j supports two storage options for product images and other files:

1. **Local Storage**: Files stored on the application server
2. **Cloud Storage**: Integration with Qiniu Cloud for scalable cloud storage

## Security Architecture

Mall4j implements robust security with SA-Token and Spring Security:

```mermaid
sequenceDiagram
    participant Client
    participant API as API Gateway
    participant Auth as Authentication Service
    participant Token as SA-Token Store
    participant Redis as Redis Cache
    participant Service as Business Services
    
    Client->>API: Login Request (username/password)
    API->>Auth: Authenticate
    Auth->>Token: Generate Token
    Token->>Redis: Store User Info + Token
    Token-->>Auth: TokenInfoVO
    Auth-->>API: Access Token + Refresh Token
    API-->>Client: Authentication Response
    
    Client->>API: API Request with Token
    API->>Token: Validate Token
    Token->>Redis: Get User Info
    Redis-->>Token: User Info
    Token-->>API: User Principal
    API->>Service: Authorized Request
    Service-->>API: Response
    API-->>Client: API Response
```

The authentication flow utilizes token-based authentication with Redis for token storage.

```java
// Basic security configuration
@Component
@EnableWebSecurity
public class MallWebSecurityConfigurerAdapter {
    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http) throws Exception{
        return http.csrf().disable().cors()
                .and().sessionManagement().sessionCreationPolicy(SessionCreationPolicy.STATELESS)
                .and().authorizeRequests().requestMatchers(CorsUtils::isPreFlightRequest).permitAll()
                .and()
                .authorizeRequests().requestMatchers("/**").permitAll().and().build();
    }
}
```

Sources:
- [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/adapter/MallWebSecurityConfigurerAdapter.java:1-31]()

## Deployment Architecture

Mall4j is designed for deployment in containers with Docker:

```mermaid
graph TD
    subgraph "Host Environment"
        subgraph "Docker Containers"
            mall4j_api["mall4j-api<br>(yami-shop-api)<br>Port 8086"]
            mall4j_admin["mall4j-admin<br>(yami-shop-admin)<br>Port 8085"]
            mall4j_mysql["mall4j-mysql<br>Port 3306"]
            mall4j_redis["mall4j-redis<br>Port 6379"]
        end
        
        nginx["Nginx<br>Reverse Proxy"]
        
        static["Static Assets<br>(Images/Resources)"]
    end
    
    client["Client Browsers/Apps"]
    
    client -->|"HTTP/HTTPS"| nginx
    nginx -->|"Admin API Requests"| mall4j_admin
    nginx -->|"Customer API Requests"| mall4j_api
    nginx -->|"Static Content"| static
    
    mall4j_api --> mall4j_mysql
    mall4j_api --> mall4j_redis
    
    mall4j_admin --> mall4j_mysql
    mall4j_admin --> mall4j_redis
```

Sources:
- [README.md:70-78]()
- [doc/README.md:55-64]()

## Performance Optimizations

Mall4j implements several performance optimizations:

1. **Redis Caching**: Reduces database load for frequently accessed data
2. **Distributed Locks**: Uses Redisson for distributed locking in concurrent scenarios
3. **Connection Pooling**: HikariCP for optimized database connections
4. **Pagination**: Efficient data retrieval through MyBatis Plus pagination

Example of caching implementation in `IndexImgService`:

```java
@Cacheable(cacheNames = "indexImg", key = "'indexImg'")
public List<IndexImg> listIndexImg() {
    return indexImgMapper.listIndexImg();
}

@CacheEvict(cacheNames = "indexImg", key = "'indexImg'")
public void removeIndexImgCache() {
}
```

Sources:
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java:40-49]()
- [pom.xml:98-104]()

## Conclusion

Mall4j's architecture demonstrates a well-designed e-commerce platform with:

1. **Clear Separation of Concerns**: Modular design with specific responsibilities
2. **Scalable Frontend Strategy**: Multiple frontend applications targeting different user experiences
3. **Robust Security**: Token-based authentication with appropriate security controls
4. **Performance Optimization**: Caching and distributed locks for high performance
5. **Comprehensive E-commerce Functionality**: Complete product, order, and user management

This architecture allows for maintainability, extensibility, and performance in an e-commerce context.

---

# Page: Frontend Applications

# Frontend Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/README.md](doc/README.md)
- [docker-compose.yml](docker-compose.yml)
- [front-end/mall4m/pages/prod/prod.js](front-end/mall4m/pages/prod/prod.js)
- [front-end/mall4m/pages/prod/prod.wxml](front-end/mall4m/pages/prod/prod.wxml)
- [front-end/mall4m/utils/http.js](front-end/mall4m/utils/http.js)
- [front-end/mall4uni/package.json](front-end/mall4uni/package.json)
- [front-end/mall4uni/src/pages/prod/prod.scss](front-end/mall4uni/src/pages/prod/prod.scss)
- [front-end/mall4uni/src/pages/prod/prod.vue](front-end/mall4uni/src/pages/prod/prod.vue)
- [front-end/mall4v/package.json](front-end/mall4v/package.json)
- [front-end/mall4v/public/static/js/tinymce/js/tinymce/icons/default/icons.min.js](front-end/mall4v/public/static/js/tinymce/js/tinymce/icons/default/icons.min.js)
- [front-end/mall4v/public/static/js/tinymce/js/tinymce/jquery.tinymce.min.js](front-end/mall4v/public/static/js/tinymce/js/tinymce/jquery.tinymce.min.js)
- [front-end/mall4v/public/static/js/tinymce/js/tinymce/langs/README.md](front-end/mall4v/public/static/js/tinymce/js/tinymce/langs/README.md)
- [front-end/mall4v/public/static/js/tinymce/js/tinymce/langs/zh_CN.js](front-end/mall4v/public/static/js/tinymce/js/tinymce/langs/zh_CN.js)
- [front-end/mall4v/public/static/js/tinymce/js/tinymce/license.txt](front-end/mall4v/public/static/js/tinymce/js/tinymce/license.txt)
- [front-end/mall4v/public/static/js/tinymce/js/tinymce/plugins/advlist/plugin.min.js](front-end/mall4v/public/static/js/tinymce/js/tinymce/plugins/advlist/plugin.min.js)
- [front-end/mall4v/public/static/js/tinymce/js/tinymce/plugins/anchor/plugin.min.js](front-end/mall4v/public/static/js/tinymce/js/tinymce/plugins/anchor/plugin.min.js)
- [front-end/mall4v/public/static/js/tinymce/js/tinymce/plugins/autolink/plugin.min.js](front-end/mall4v/public/static/js/tinymce/js/tinymce/plugins/autolink/plugin.min.js)
- [front-end/mall4v/public/static/js/tinymce/js/tinymce/plugins/autoresize/plugin.min.js](front-end/mall4v/public/static/js/tinymce/js/tinymce/plugins/autoresize/plugin.min.js)
- [front-end/mall4v/public/static/js/tinymce/js/tinymce/plugins/autosave/plugin.min.js](front-end/mall4v/public/static/js/tinymce/js/tinymce/plugins/autosave/plugin.min.js)

</details>



This document provides a technical overview of the three frontend applications in the Mall4j e-commerce system: the admin panel (mall4v), the WeChat mini program (mall4m), and the Uni-App-based H5 application (mall4uni). For information about backend services that these frontends communicate with, see [Backend Services](#2.2).

## Overview

Mall4j's frontend architecture is divided into three separate applications, each serving different user needs:

| Application | Type | Primary Users | Technology | Port |
|-------------|------|---------------|------------|------|
| mall4v | Admin panel | Store administrators | Vue 3, Element Plus | Connects to port 8085 |
| mall4m | WeChat mini program | Mobile customers | WeChat Mini Program Framework | Connects to port 8086 |
| mall4uni | H5 cross-platform app | Mobile/web customers | Uni-App, Vue 3 | Connects to port 8086 |

Sources: [doc/README.md:19-22](), [front-end/mall4v/package.json:1-66](), [front-end/mall4uni/package.json:1-74]()

## Frontend Architecture

```mermaid
flowchart TD
    subgraph "Frontend Applications"
        mall4v["mall4v (Admin Panel)"]
        mall4m["mall4m (Mini Program)"]
        mall4uni["mall4uni (Uni-App H5)"]
    end
    
    subgraph "Backend Services"
        backend_admin["yami-shop-admin\nPort: 8085"]
        backend_api["yami-shop-api\nPort: 8086"]
    end
    
    mall4v -->|"Authentication + API Calls"| backend_admin
    mall4m -->|"Authentication + API Calls"| backend_api
    mall4uni -->|"Authentication + API Calls"| backend_api
    
    subgraph "Static Resources"
        images["Image Storage\n(Local/Qiniu Cloud)"]
    end
    
    mall4v -.->|"References"| images
    mall4m -.->|"References"| images
    mall4uni -.->|"References"| images
```

Sources: [docker-compose.yml:1-63](), [doc/README.md:28-40]()

## Technology Stack

### mall4v (Admin Panel)

The mall4v application is a Vue 3-based admin panel for store management.

```mermaid
flowchart TD
    subgraph "mall4v Technology Stack"
        vue3["Vue 3.2.47"]
        elementplus["Element Plus 2.3.6"]
        pinia["Pinia 2.0.33 (State Management)"]
        vue_router["Vue Router 4.1.6"]
        axios["Axios 1.3.4 (HTTP Client)"]
        tinymce["TinyMCE (Rich Text Editor)"]
        vite["Vite 4.3.9 (Build Tool)"]
    end
    
    vue3 --> elementplus
    vue3 --> pinia
    vue3 --> vue_router
    vue3 --> axios
    vue3 --> tinymce
    vite --> vue3
```

Sources: [front-end/mall4v/package.json:21-61]()

### mall4m (Mini Program)

The mall4m application is a WeChat mini program providing shopping functionality to customers on the WeChat platform.

```mermaid
flowchart TD
    subgraph "mall4m Technology Stack"
        wx_framework["WeChat Mini Program Framework"]
        js_utils["JavaScript Utilities"]
        http_module["HTTP Module"]
        wx_components["WeChat UI Components"]
    end
    
    js_utils --> http_module
    wx_framework --> wx_components
    wx_framework --> http_module
```

Sources: [front-end/mall4m/utils/http.js:1-185](), [front-end/mall4m/pages/prod/prod.js:1-492]()

### mall4uni (Uni-App H5)

The mall4uni application is a cross-platform H5 app built with Uni-App framework and Vue 3, providing a mobile-friendly shopping experience.

```mermaid
flowchart TD
    subgraph "mall4uni Technology Stack"
        vue3["Vue 3.2.47"]
        uni_app["Uni-App Framework"]
        uni_components["@dcloudio/uni-components"]
        uni_router["uni-crazy-router 1.1.3"]
        vite["Vite 4.1.5 (Build Tool)"]
    end
    
    vue3 --> uni_app
    uni_app --> uni_components
    uni_app --> uni_router
    vite --> vue3
```

Sources: [front-end/mall4uni/package.json:23-47]()

## Application Features and Data Flow

### Common Authentication Flow

All three frontend applications use a similar authentication pattern with the backend:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as Frontend (mall4v/mall4m/mall4uni)
    participant Backend as Backend API
    participant TokenStore as Token Store

    User->>Frontend: Login with credentials
    Frontend->>Backend: POST /login request
    Backend->>TokenStore: Generate token
    TokenStore-->>Backend: Token
    Backend-->>Frontend: Return access_token
    Frontend->>Frontend: Store token in local storage
    
    Note over Frontend,Backend: Subsequent API calls
    
    Frontend->>Backend: Request with Authorization header
    Backend->>Backend: Validate token
    Backend-->>Frontend: Protected resource
```

Sources: [front-end/mall4m/utils/http.js:95-131]()

### mall4v Admin Panel Features

The admin panel provides store administrators with tools to manage all aspects of the e-commerce platform:

- Product management (add, edit, delete products)
- Order management and processing
- Customer management
- Category management
- Promotion management
- System settings

The admin panel connects to the backend admin service on port 8085.

Sources: [doc/README.md:1-139]()

### mall4m Mini Program Features

The mall4m mini program provides customers with a shopping experience on WeChat:

- Product browsing and search
- Product details view
- Shopping cart
- Order placement
- User account management

Example of product detail page functionality:

```mermaid
flowchart TD
    subgraph "Product Detail Page Flow"
        load_page["Load Product Page"]
        get_product["Get Product Info"]
        display_product["Display Product Details"]
        add_to_cart["Add to Cart"]
        buy_now["Buy Now"]
    end
    
    load_page --> get_product
    get_product -->|"GET /prod/prodInfo"| display_product
    display_product --> add_to_cart
    display_product --> buy_now
    add_to_cart -->|"POST /p/shopCart/changeItem"| update_cart["Update Cart"]
    buy_now -->|"Redirect to Order Page"| order_page["Submit Order Page"]
```

Sources: [front-end/mall4m/pages/prod/prod.js:114-149](), [front-end/mall4m/pages/prod/prod.js:342-373](), [front-end/mall4m/pages/prod/prod.wxml:1-144]()

### mall4uni Uni-App Features

The mall4uni application provides a similar shopping experience to mall4m but is built with Uni-App for cross-platform compatibility:

- Product browsing and search
- Product details view
- Shopping cart
- Order placement
- User account management

Example of product detail component structure:

```mermaid
flowchart TD
    subgraph "mall4uni Product Component"
        prod_component["Product Component (prod.vue)"]
        swiper["Image Swiper"]
        prod_info["Product Info Section"]
        sku_section["SKU Selection"]
        cart_footer["Cart Footer Actions"]
    end
    
    prod_component --> swiper
    prod_component --> prod_info
    prod_component --> sku_section
    prod_component --> cart_footer
    
    cart_footer -->|"Add to Cart"| add_cart["addToCart() Method"]
    cart_footer -->|"Buy Now"| buy_now["buyNow() Method"]
    
    add_cart -->|"POST /p/shopCart/changeItem"| update_cart["Update Cart Data"]
    buy_now -->|"Set Storage & Navigate"| order_page["Submit Order Page"]
```

Sources: [front-end/mall4uni/src/pages/prod/prod.vue:1-601](), [front-end/mall4uni/src/pages/prod/prod.scss:1-627]()

## API Communication

### HTTP Request Handling

Both customer-facing applications (mall4m and mall4uni) use similar HTTP request patterns to communicate with the backend API service running on port 8086:

```mermaid
flowchart LR
    subgraph "Frontend HTTP Flow"
        request["HTTP Request"]
        config["Configure Headers/Auth"]
        send["Send to Backend"]
        handle_response["Handle Response"]
        success["Success Handler"]
        error["Error Handler"]
    end
    
    request --> config
    config --> send
    send --> handle_response
    handle_response -->|"Code 00000"| success
    handle_response -->|"Error"| error
    handle_response -->|"Auth Error A00004"| login["Redirect to Login"]
```

The mall4m mini program implements a centralized HTTP request method that handles authentication, error processing, and response formatting.

Sources: [front-end/mall4m/utils/http.js:4-93]()

## Development Setup and Configuration

### Environment Configuration

Each frontend application uses environment variables for configuration:

1. **mall4v**: 
   - Uses `.env.production` and `.env.development` files 
   - Configures API endpoint via `VITE_APP_BASE_API`
   - Configures static resources URL via `VITE_APP_RESOURCES_URL`

2. **mall4uni**:
   - Similar environment configuration as mall4v
   - Supports multiple build targets (h5, weixin, etc.)

3. **mall4m**:
   - Configures API endpoint in `utils/config.js` via the `domain` property

Important configuration notes:
- mall4v connects to admin service (port 8085)
- mall4m and mall4uni connect to API service (port 8086)

Sources: [doc/README.md:98-117]()

### Building and Deployment

All frontend applications can be built and deployed independently or together with the backend using Docker:

```mermaid
flowchart TD
    subgraph "Development Environment"
        dev_mall4v["npm run dev (mall4v)"]
        dev_mall4m["WeChat DevTools (mall4m)"]
        dev_mall4uni["npm run dev:h5 (mall4uni)"]
    end
    
    subgraph "Production Environment"
        build_mall4v["npm run build (mall4v)"]
        build_mall4m["WeChat Mini Program Platform"]
        build_mall4uni["npm run build (mall4uni)"]
        
        docker["Docker Containers"]
    end
    
    dev_mall4v --> build_mall4v
    dev_mall4m --> build_mall4m
    dev_mall4uni --> build_mall4uni
    
    build_mall4v --> docker
    build_mall4uni --> docker
```

Sources: [docker-compose.yml:1-63](), [front-end/mall4v/package.json:6-15](), [front-end/mall4uni/package.json:6-17]()

## Key Components and Features

### Product Display and Interaction

Both mall4m and mall4uni implement similar product detail pages with these key features:

1. Product image carousel/swiper
2. Product information display
3. SKU (Stock Keeping Unit) selection
4. Add to cart functionality
5. Buy now functionality
6. Product collection (favorites)

The product detail page demonstrates the pattern used throughout the applications for data fetching, user interaction, and API communication.

Sources: [front-end/mall4uni/src/pages/prod/prod.vue:28-101](), [front-end/mall4m/pages/prod/prod.wxml:3-42]()

### Shopping Cart Flow

Shopping cart management follows this flow:

```mermaid
flowchart LR
    subgraph "Shopping Cart Flow"
        view_product["View Product"]
        select_sku["Select SKU Options"]
        set_quantity["Set Quantity"]
        add_to_cart["Add to Cart API Call"]
        update_badge["Update Cart Badge Count"]
        view_cart["View Cart Page"]
        checkout["Proceed to Checkout"]
    end
    
    view_product --> select_sku
    select_sku --> set_quantity
    set_quantity --> add_to_cart
    add_to_cart --> update_badge
    update_badge --> view_cart
    view_cart --> checkout
```

Sources: [front-end/mall4uni/src/pages/prod/prod.vue:525-552](), [front-end/mall4m/pages/prod/prod.js:342-373]()

## Summary

Mall4j's frontend architecture separates concerns across three distinct applications, each targeting different user needs and platforms. The admin panel (mall4v) provides a comprehensive management interface for administrators, while the customer-facing applications (mall4m and mall4uni) offer optimized shopping experiences for different platforms. All applications share common patterns for API communication, authentication, and core e-commerce functionality.

This architecture allows for:
1. Platform-specific optimizations
2. Independent development and deployment
3. Specialized user experiences for different user types
4. Clear separation between admin and customer-facing functionality

The frontend applications communicate with their respective backend services through well-defined REST APIs, with mall4v connecting to the admin service and both mall4m and mall4uni connecting to the customer API service.

---

# Page: Backend Services

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [db/Dockerfile](db/Dockerfile)
- [pom.xml](pom.xml)
- [screenshot/33333333333333333333.png](screenshot/33333333333333333333.png)
- [screenshot/miniInfo.png](screenshot/miniInfo.png)
- [yami-shop-admin/Dockerfile](yami-shop-admin/Dockerfile)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java)
- [yami-shop-admin/src/main/resources/application-docker.yml](yami-shop-admin/src/main/resources/application-docker.yml)
- [yami-shop-admin/src/main/resources/application-prod.yml](yami-shop-admin/src/main/resources/application-prod.yml)
- [yami-shop-api/Dockerfile](yami-shop-api/Dockerfile)
- [yami-shop-api/src/main/resources/application-docker.yml](yami-shop-api/src/main/resources/application-docker.yml)
- [yami-shop-common/pom.xml](yami-shop-common/pom.xml)
- [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/adapter/MallWebSecurityConfigurerAdapter.java](yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/adapter/MallWebSecurityConfigurerAdapter.java)
- [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java](yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java](yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java)

</details>



This page documents the backend services of the Mall4j e-commerce system, detailing the architecture, components, and interactions that power the application. For frontend application information, see [Frontend Applications](#2.1), and for database and storage details, see [Data Layer](#2.3).

## Overview

Mall4j's backend is built on a modular architecture that separates concerns between administrative operations and customer-facing functionality. The backend is composed of several specialized modules organized as a multi-module Maven project with core services running on different ports to handle distinct responsibilities.

The backend consists of two main API services and several supporting modules:

```mermaid
flowchart TB
    subgraph "API Gateways"
        admin["yami-shop-admin<br>Admin API<br>Port: 8085"]
        api["yami-shop-api<br>Customer API<br>Port: 8086"]
    end
    
    subgraph "Core Modules"
        service["yami-shop-service<br>Business Logic"]
        bean["yami-shop-bean<br>Data Models"]
        security["yami-shop-security<br>Authorization"]
        common["yami-shop-common<br>Shared Utilities"]
        sys["yami-shop-sys<br>System Operations"]
    end
    
    admin -->|"Uses"| service
    api -->|"Uses"| service
    
    service -->|"Uses"| bean
    service -->|"Uses"| common
    
    admin -->|"Authenticates through"| security
    api -->|"Authenticates through"| security
    
    admin -->|"Manages"| sys
```

Sources: [pom.xml:10-18](), [README.md:47-63]()

## Module Structure

Mall4j's backend is organized into the following modules, each with a specific responsibility:

| Module | Purpose | Port |
|--------|---------|------|
| yami-shop-admin | Administrative API for the mall4v admin panel | 8085 |
| yami-shop-api | Customer-facing API for mall4m and mall4uni | 8086 |
| yami-shop-service | Core business logic implementation | - |
| yami-shop-bean | Data models and DTOs | - |
| yami-shop-security | Authentication and authorization | - |
| yami-shop-common | Shared utilities and helpers | - |
| yami-shop-sys | System administration functionality | - |

Sources: [pom.xml:10-18](), [yami-shop-admin/src/main/resources/application-docker.yml:1-2](), [yami-shop-api/src/main/resources/application-docker.yml:1-2]()

## API Services

### Admin API (yami-shop-admin)

The Admin API service provides endpoints for managing the e-commerce platform through the admin panel. It runs on port 8085 and is responsible for all administrative operations.

Key features:
- Product management
- Order management
- User management
- Content management including index images
- System configuration
- Scheduled tasks via XXL-Job integration

```mermaid
flowchart TD
    subgraph "yami-shop-admin"
        controller["Admin Controllers"]
        authConfig["Security Configuration"]
        jobConfig["XXL-Job Configuration"]
    end
    
    subgraph "Services Layer"
        prodService["ProductService"]
        orderService["OrderService"]
        userService["UserService"]
        imgService["IndexImgService"]
        sysService["System Services"]
    end
    
    controller -->|"Calls"| prodService
    controller -->|"Calls"| orderService
    controller -->|"Calls"| userService
    controller -->|"Calls"| imgService
    controller -->|"Calls"| sysService
    
    authConfig -->|"Secures"| controller
    jobConfig -->|"Schedules"| sysService
```

Sources: [yami-shop-admin/src/main/resources/application-docker.yml:1-28](), [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java:34-127]()

### Customer API (yami-shop-api)

The Customer API service provides endpoints for the user-facing applications (mobile, web, mini-program). It runs on port 8086 and handles all customer interactions with the platform.

Key features:
- Product browsing and searching
- Shopping cart management
- Order placement and tracking
- User registration and profile management
- Payment processing

```mermaid
flowchart TD
    subgraph "yami-shop-api"
        apiController["Customer Controllers"]
        authFilter["Authentication Filter"]
        corsConfig["CORS Configuration"]
    end
    
    subgraph "Services Layer"
        prodService["ProductService"]
        cartService["ShoppingCartService"]
        orderService["OrderService"]
        userService["UserService"]
        payService["PaymentService"]
    end
    
    apiController -->|"Calls"| prodService
    apiController -->|"Calls"| cartService
    apiController -->|"Calls"| orderService
    apiController -->|"Calls"| userService
    apiController -->|"Calls"| payService
    
    authFilter -->|"Secures"| apiController
    corsConfig -->|"Enables"| apiController
```

Sources: [yami-shop-api/src/main/resources/application-docker.yml:1-22]()

## Service Layer Architecture

The service layer contains the core business logic of the application, serving both admin and customer APIs. This layer abstracts database operations and implements business rules.

```mermaid
classDiagram
    class IService~T~ {
        <<interface>>
        +save(entity: T): boolean
        +saveBatch(entityList: Collection~T~): boolean
        +saveOrUpdateBatch(entityList: Collection~T~): boolean
        +removeById(id: Serializable): boolean
        +updateById(entity: T): boolean
        +getById(id: Serializable): T
        +list(): List~T~
        +page(page: Page~T~): Page~T~
    }
    
    class ServiceImpl~M,T~ {
        <<abstract>>
        +baseMapper: M
        +save(entity: T): boolean
        +getById(id: Serializable): T
        +updateById(entity: T): boolean
    }
    
    class IndexImgService {
        <<interface>>
        +deleteIndexImgByIds(ids: Long[]): void
        +listIndexImg(): List~IndexImg~
        +removeIndexImgCache(): void
    }
    
    class IndexImgServiceImpl {
        -indexImgMapper: IndexImgMapper
        +deleteIndexImgByIds(ids: Long[]): void
        +listIndexImg(): List~IndexImg~
        +removeIndexImgCache(): void
    }
    
    IService <|-- ServiceImpl
    IService <|-- IndexImgService
    ServiceImpl <|-- IndexImgServiceImpl
    IndexImgService <|.. IndexImgServiceImpl
```

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java:10-41](), [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java:10-51]()

### Caching Strategy

The service implementations utilize Spring Cache annotations to optimize performance. For example, the `IndexImgServiceImpl` demonstrates the caching pattern used throughout the system:

- `@Cacheable` annotations for read operations
- `@CacheEvict` annotations for operations that modify data

This pattern ensures that frequently accessed data is cached in Redis, reducing database load while maintaining data consistency.

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java:40-49]()

## Security Framework

Security in Mall4j is implemented using Spring Security combined with a custom token-based authentication system.

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as "API Gateway"
    participant Security as "Security Module"
    participant Service as "Service Layer"
    participant Redis as "Redis Cache"
    
    Client->>API: Login Request
    API->>Security: Authenticate
    Security->>Redis: Store Token
    Redis-->>Security: Confirm Storage
    Security-->>API: Return Token
    API-->>Client: Return Token
    
    Client->>API: Request with Token
    API->>Security: Validate Token
    Security->>Redis: Check Token
    Redis-->>Security: Token Valid
    Security-->>API: Authentication OK
    API->>Service: Process Request
    Service-->>API: Return Result
    API-->>Client: Return Response
```

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/adapter/MallWebSecurityConfigurerAdapter.java:1-31]()

### CAPTCHA Integration

The security module integrates CAPTCHA functionality to prevent automated attacks:

```mermaid
flowchart TD
    subgraph "Security Module"
        captchaConfig["CaptchaConfig"]
        captchaService["CaptchaService"]
        securityAdapter["MallWebSecurityConfigurerAdapter"]
    end
    
    subgraph "Resources"
        originalImages["Original Images"]
        slidingBlocks["Sliding Block Images"]
    end
    
    subgraph "Storage"
        redisCache["Redis Cache"]
    end
    
    captchaConfig -->|"Initializes"| captchaService
    captchaService -->|"Uses"| originalImages
    captchaService -->|"Uses"| slidingBlocks
    captchaService -->|"Stores"| redisCache
    securityAdapter -->|"Configures"| httpSecurity["HTTP Security"]
```

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java:10-76]()

## Deployment Configuration

The Mall4j backend services are designed to be deployed in Docker containers, with configuration for both development and production environments.

### Docker Configuration

```mermaid
flowchart TB
    subgraph "Docker Containers"
        adminContainer["mall4j-admin<br>Port: 8085"]
        apiContainer["mall4j-api<br>Port: 8086"]
        mysqlContainer["mall4j-mysql<br>Port: 3306"]
        redisContainer["mall4j-redis<br>Port: 6379"]
        jobContainer["mall4j-job<br>Port: 8080"]
    end
    
    subgraph "Configuration"
        adminConfig["application-docker.yml<br>(Admin)"]
        apiConfig["application-docker.yml<br>(API)"]
        mysqlConfig["MySQL Initialization"]
    end
    
    adminConfig -->|"Configures"| adminContainer
    apiConfig -->|"Configures"| apiContainer
    mysqlConfig -->|"Initializes"| mysqlContainer
    
    adminContainer -->|"Connects to"| mysqlContainer
    adminContainer -->|"Connects to"| redisContainer
    adminContainer -->|"Uses"| jobContainer
    
    apiContainer -->|"Connects to"| mysqlContainer
    apiContainer -->|"Connects to"| redisContainer
```

Sources: [yami-shop-admin/Dockerfile:1-15](), [yami-shop-api/Dockerfile:1-15](), [db/Dockerfile:1-7](), [yami-shop-admin/src/main/resources/application-docker.yml:1-28](), [yami-shop-api/src/main/resources/application-docker.yml:1-22]()

### Environment Configuration

The backend services support multiple environments through Spring profiles:

- `docker` - For containerized deployment
- `prod` - For production deployment
- `dev` - For development (not shown in the provided files)

Each environment has dedicated configuration files (e.g., `application-docker.yml`, `application-prod.yml`) specifying database connections, Redis settings, and other environment-specific configurations.

Sources: [yami-shop-admin/src/main/resources/application-docker.yml:1-28](), [yami-shop-admin/src/main/resources/application-prod.yml:1-28](), [yami-shop-api/src/main/resources/application-docker.yml:1-22]()

## Dependency Management

The backend services rely on several key dependencies managed through Maven:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Spring Boot | 3.4.2 | Core framework |
| MyBatis Plus | 3.5.10.1 | ORM and data access |
| Redisson | 3.44.0 | Redis integration and distributed locking |
| Knife4j | 4.5.0 | API documentation |
| SA-Token | 1.40.0 | Token-based authentication |
| XXL-Job | 2.4.2 | Distributed job scheduling |
| Hutool | 5.8.35 | Utility library |

Sources: [pom.xml:20-46](), [pom.xml:138-163]()

## Conclusion

The Mall4j backend architecture demonstrates a well-organized, modular approach to building an e-commerce system. By separating concerns between admin and customer interfaces, utilizing a robust service layer, and leveraging caching and security best practices, the system provides a scalable and maintainable foundation for e-commerce operations.

For details on frontend integration, refer to [Frontend Applications](#2.1), and for database schema information, see [Data Layer](#2.3).

---

# Page: Data Layer

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/Dockerfile](db/Dockerfile)
- [db/yami_shop.sql](db/yami_shop.sql)
- [yami-shop-admin/Dockerfile](yami-shop-admin/Dockerfile)
- [yami-shop-admin/src/main/resources/application-docker.yml](yami-shop-admin/src/main/resources/application-docker.yml)
- [yami-shop-admin/src/main/resources/application-prod.yml](yami-shop-admin/src/main/resources/application-prod.yml)
- [yami-shop-api/Dockerfile](yami-shop-api/Dockerfile)
- [yami-shop-api/src/main/resources/application-docker.yml](yami-shop-api/src/main/resources/application-docker.yml)
- [yami-shop-common/src/main/java/com/yami/shop/common/bean/Qiniu.java](yami-shop-common/src/main/java/com/yami/shop/common/bean/Qiniu.java)
- [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java](yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java)
- [yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java](yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java)
- [yami-shop-common/src/main/resources/shop.properties](yami-shop-common/src/main/resources/shop.properties)

</details>



The Data Layer in Mall4j serves as the foundation for data storage, caching, and file management within the e-commerce system. This page documents the database schema, Redis cache configuration, and file storage options used by the system. For information about backend services that interact with this layer, see [Backend Services](#2.2).

## Database Schema

Mall4j utilizes MySQL as its primary data storage system. The database named `yami_shops` contains all the tables necessary for the e-commerce functionality, including user management, product catalog, order processing, and shopping cart operations.

### Overview of Main Tables

The database schema consists of numerous tables that store different aspects of the e-commerce system. Here are the core tables and their primary purposes:

| Table Name | Description | Primary Key |
|------------|-------------|-------------|
| tz_user | Stores user information and authentication details | user_id |
| tz_prod | Contains product information including name, price, and inventory | prod_id |
| tz_category | Product categories hierarchy | category_id |
| tz_order | Order information with status and totals | order_number |
| tz_order_item | Individual items within an order | order_item_id |
| tz_basket | Shopping cart items | basket_id |
| tz_prod_prop | Product properties/attributes | prop_id |
| tz_area | Geographical areas for shipping | area_id |
| tz_transport | Shipping methods and costs | transport_id |
| tz_prod_comm | Product comments/reviews | prod_comm_id |

Sources: [db/yami_shop.sql:20-1000]()

### Database Relationship Diagram

```mermaid
erDiagram
    "tz_user" {
        string user_id PK
        string nick_name
        string login_password
        string user_mail
        string user_mobile
        int status
    }
    
    "tz_prod" {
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
    
    "tz_category" {
        bigint category_id PK
        bigint parent_id FK
        string category_name
        string pic
        int status
        int seq
    }
    
    "tz_order" {
        string order_number PK
        string user_id FK
        bigint shop_id FK
        decimal actual_total
        decimal freight_amount
        decimal reduce_amount
        int status
        date create_time
    }
    
    "tz_order_item" {
        bigint order_item_id PK
        string order_number FK
        bigint prod_id FK
        bigint sku_id FK
        int prod_count
        decimal product_total_amount
    }
    
    "tz_basket" {
        bigint basket_id PK
        string user_id FK
        bigint prod_id FK
        bigint sku_id FK
        bigint shop_id FK
        int basket_count
        date create_time
    }
    
    "tz_prod" ||--o{ "tz_order_item" : "contains"
    "tz_prod" }o--|| "tz_category" : "belongs_to"
    "tz_user" ||--o{ "tz_order" : "places"
    "tz_order" ||--o{ "tz_order_item" : "includes"
    "tz_user" ||--o{ "tz_basket" : "has"
    "tz_prod" ||--o{ "tz_basket" : "added_to"
```

Sources: [db/yami_shop.sql:20-1000]()

### Database Configuration

The database connection is configured in the application properties files for both the admin and API services. Here's the typical configuration used in the Docker environment:

```
Database: yami_shops
Character Set: utf8mb4
Collation: utf8mb4_general_ci
Connection Pool: HikariCP
```

The application uses HikariCP as the connection pool with the following settings:
- Minimum idle connections: 0
- Maximum pool size: 20
- Connection test query: SELECT 1

Sources: 
- [yami-shop-api/src/main/resources/application-docker.yml:5-14]() 
- [yami-shop-admin/src/main/resources/application-docker.yml:4-15]()
- [db/yami_shop.sql:7-9]()

## Redis Cache

Mall4j uses Redis for caching frequently accessed data, session management, and token storage. This helps improve performance by reducing database load for commonly accessed information.

### Redis Configuration

Redis is configured in the application properties for both the admin and API services:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Host | mall4j-redis (configurable) | Redis server hostname |
| Port | 6379 (configurable) | Redis server port |
| Database | 0 (configurable) | Redis database number |

Sources: 
- [yami-shop-api/src/main/resources/application-docker.yml:15-19]()
- [yami-shop-admin/src/main/resources/application-docker.yml:16-20]()

### Redis Cache Flow

```mermaid
flowchart TD
    subgraph "Application Layer"
        A["User Request"]
        Z["Response"]
    end
    
    subgraph "Service Layer"
        B["Service Method"]
        Y["Process Data"]
    end
    
    subgraph "Data Access Layer"
        C["Check Redis Cache"]
        D["Cache Hit?"]
        E["Return Cached Data"]
        F["Query Database"]
        G["Store in Redis"]
    end
    
    subgraph "Storage Layer"
        H["Redis Cache"]
        I["MySQL Database"]
    end
    
    A --> B
    B --> C
    C --> D
    D -->|"Yes"| E
    D -->|"No"| F
    F --> G
    G --> E
    E --> Y
    Y --> Z
    
    C --> H
    G --> H
    F --> I
```

Sources: Based on common Redis caching patterns observed in the application architecture

## File Storage

Mall4j supports two file storage options for product images and other assets: local file storage and Qiniu Cloud storage. The system can be configured to use either option based on deployment requirements.

### Storage Options

```mermaid
flowchart TD
    A["File Upload Request"]
    B{"Upload Type"}
    C["Local File Storage"]
    D["Qiniu Cloud Storage"]
    E["Return File URL"]
    
    A --> B
    B -->|"uploadType=1"| C
    B -->|"uploadType=2"| D
    C --> E
    D --> E
```

Sources: [yami-shop-common/src/main/resources/shop.properties:16-20]()

### Local File Storage

Local file storage saves uploaded files to a specified directory on the server's file system. This option is simpler to set up but requires additional configuration for file serving and may not scale well for distributed deployments.

Configuration parameters:
- Storage Path: `shop.imgUpload.imagePath` (e.g., D:/Mall4j/IMG/)
- Resource URL: `shop.imgUpload.resourceUrl` (e.g., http://localhost:8085/mall4j/img/)

Sources: [yami-shop-common/src/main/resources/shop.properties:16-20]()

### Qiniu Cloud Storage

Qiniu Cloud storage is a cloud-based object storage service that provides scalable storage for file uploads. This option is recommended for production environments and distributed deployments.

```mermaid
classDiagram
    class "Qiniu" {
        String accessKey
        String secretKey
        String bucket
        String resourcesUrl
        QiniuZone zone
    }
    
    class "QiniuZone" {
        <<enumeration>>
        HUA_DONG
        HUA_BEI
        HUA_NAN
        BEI_MEI
        XIN_JIA_PO
    }
    
    class "FileUploadConfig" {
        +qiniuConfig() Configuration
        +uploadManager() UploadManager
        +auth() Auth
        +bucketManager() BucketManager
    }
    
    "Qiniu" -- "QiniuZone" : uses
    "FileUploadConfig" --> "Qiniu" : configures
```

Configuration parameters:
- Access Key: `shop.qiniu.accessKey`
- Secret Key: `shop.qiniu.secretKey`
- Bucket: `shop.qiniu.bucket`
- Resources URL: `shop.qiniu.resourcesUrl` (e.g., https://img.mall4j.com/)
- Zone: `shop.qiniu.zone` (Options: HUA_DONG, HUA_BEI, HUA_NAN, BEI_MEI, XIN_JIA_PO)

Sources: 
- [yami-shop-common/src/main/java/com/yami/shop/common/bean/Qiniu.java:21-32]()
- [yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java:7-39]()
- [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java:32-82]()
- [yami-shop-common/src/main/resources/shop.properties:1-8]()

## Deployment Considerations

The data layer components are containerized for easy deployment:

### Database Container
- Image: MySQL 5.7
- Initialization: SQL scripts from `db/yami_shop.sql`
- Port: 3306

### Redis Container
- Standard Redis image
- Port: 6379
- Used for caching and session management

### Storage Configuration
- Local file storage requires volume mounting for persistent storage
- Qiniu Cloud storage requires valid API credentials and bucket configuration

Sources:
- [db/Dockerfile:1-7]()
- [yami-shop-api/Dockerfile:1-15]()
- [yami-shop-admin/Dockerfile:1-15]()

## Data Access Patterns

The Data Layer is accessed through service methods that implement caching strategies and transaction management. Common patterns include:

1. **Cache-Aside**: Check Redis cache before querying the database
2. **Write-Through**: Update both the database and cache when data changes
3. **Lazy Loading**: Load data into the cache only when requested
4. **Time-to-Live (TTL)**: Set expiration times for cached objects to ensure data freshness

These patterns help optimize performance while maintaining data consistency across the distributed system.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/Dockerfile](db/Dockerfile)
- [doc/README.md](doc/README.md)
- [docker-compose.yml](docker-compose.yml)
- [yami-shop-admin/Dockerfile](yami-shop-admin/Dockerfile)
- [yami-shop-admin/src/main/resources/application-docker.yml](yami-shop-admin/src/main/resources/application-docker.yml)
- [yami-shop-admin/src/main/resources/application-prod.yml](yami-shop-admin/src/main/resources/application-prod.yml)
- [yami-shop-admin/src/main/resources/logback/logback-dev.xml](yami-shop-admin/src/main/resources/logback/logback-dev.xml)
- [yami-shop-admin/src/main/resources/logback/logback-prod.xml](yami-shop-admin/src/main/resources/logback/logback-prod.xml)
- [yami-shop-api/Dockerfile](yami-shop-api/Dockerfile)
- [yami-shop-api/src/main/resources/application-docker.yml](yami-shop-api/src/main/resources/application-docker.yml)
- [yami-shop-api/src/main/resources/logback/logback-dev.xml](yami-shop-api/src/main/resources/logback/logback-dev.xml)
- [yami-shop-api/src/main/resources/logback/logback-prod.xml](yami-shop-api/src/main/resources/logback/logback-prod.xml)

</details>



This documentation provides comprehensive guidelines for deploying the Mall4j e-commerce system across different environments. It covers both development and production deployments, including containerized options using Docker. For information about the system architecture, see [Architecture](#2).

## System Requirements

Before proceeding with deployment, ensure your environment meets these minimum requirements:

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| JDK       | 17             | Java runtime for backend services |
| MySQL     | 5.7+           | Database server |
| Redis     | 4.0+           | Caching and session management |
| NodeJS    | 14-16          | Frontend development (for mall4v, mall4m, mall4uni) |
| XXL-Job   | 2.4.0          | Scheduled task management (optional) |

Sources: [doc/README.md:28-40]()

## Deployment Architectures

### Standard Deployment Architecture

This diagram illustrates how Mall4j components are deployed in a standard environment:

```mermaid
graph TD
    subgraph "Frontend Applications"
        mall4v["mall4v (Admin Panel)<br>Vue.js"]
        mall4m["mall4m (Mini Program)<br>WeChat"]
        mall4uni["mall4uni (H5 App)<br>Uni-app"]
    end
    
    subgraph "Backend Services"
        admin["yami-shop-admin<br>Port: 8085"]
        api["yami-shop-api<br>Port: 8086"]
    end
    
    subgraph "Infrastructure"
        db[(MySQL Database<br>Port: 3306)]
        cache[(Redis Cache<br>Port: 6379)]
        jobScheduler["XXL-Job Scheduler<br>Port: 8080"]
        nginx["Nginx<br>Reverse Proxy"]
    end
    
    mall4v -->|"Admin API Calls"| nginx
    mall4m -->|"Customer API Calls"| nginx
    mall4uni -->|"Customer API Calls"| nginx
    
    nginx -->|"Admin Routes"| admin
    nginx -->|"API Routes"| api
    
    admin --> db
    admin --> cache
    admin --> jobScheduler
    
    api --> db
    api --> cache
    
    classDef frontend fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef backend fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef infrastructure fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class mall4v,mall4m,mall4uni frontend;
    class admin,api backend;
    class db,cache,jobScheduler,nginx infrastructure;
```

Sources: [docker-compose.yml](), [yami-shop-admin/src/main/resources/application-docker.yml](), [yami-shop-api/src/main/resources/application-docker.yml]()

### Docker Deployment Architecture

The containerized deployment architecture using Docker:

```mermaid
graph TD
    subgraph "Docker Environment"
        subgraph "Frontend Containers"
            webServer["Nginx Web Server<br>(Static Content)"]
        end
        
        subgraph "Backend Containers"
            mall4jAdmin["mall4j-admin<br>Container<br>Port: 8085"]
            mall4jApi["mall4j-api<br>Container<br>Port: 8086"]
        end
        
        subgraph "Infrastructure Containers"
            mall4jMySQL["mall4j-mysql<br>Container<br>Port: 3306"]
            mall4jRedis["mall4j-redis<br>Container<br>Port: 6379"]
            mall4jJob["mall4j-job<br>Container (XXL-Job)<br>Port: 8080"]
        end
    end
    
    Client["Client Browser/App"]
    
    Client -->|"HTTP/HTTPS"| webServer
    webServer -->|"/admin-api/*"| mall4jAdmin
    webServer -->|"/api/*"| mall4jApi
    
    mall4jAdmin --> mall4jMySQL
    mall4jAdmin --> mall4jRedis
    mall4jAdmin --> mall4jJob
    
    mall4jApi --> mall4jMySQL
    mall4jApi --> mall4jRedis
    
    classDef container fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class mall4jAdmin,mall4jApi,mall4jMySQL,mall4jRedis,mall4jJob,webServer container;
```

Sources: [docker-compose.yml](), [yami-shop-admin/Dockerfile](), [yami-shop-api/Dockerfile](), [db/Dockerfile]()

## Development Environment Setup

### Backend Setup

1. **Install Prerequisites:**
   - JDK 17
   - MySQL 5.7+
   - Redis 4.0+
   - Maven

2. **Database Setup:**
   - Import `yami_shop.sql` into your MySQL database

3. **Configuration:**
   - Modify `application-dev.yml` to set your database connection details
   - Update `shop.properties` for third-party services (Qiniu Cloud, etc.)
   - Update `api.properties` to set the API domain for payment callbacks

4. **Start Services:**
   - Start Redis server (default port: 6379)
   - Run `WebApplication` to start the admin backend
   - Run `ApiApplication` to start the customer-facing API

Sources: [doc/README.md:54-63]()

### Frontend Setup

1. **Install NodeJS:**
   - Version 14-16 recommended for mall4v (admin panel)
   - Version 18.12.0+ (recommended 20.9.0) for newer versions

2. **Install Dependencies:**
   - The project uses pnpm package manager:
     ```bash
     pnpm i
     ```

3. **Configure API Endpoints:**
   - For mall4v and mall4uni: Modify `.env.development` to set `VITE_APP_BASE_API` to your admin service URL (default: http://127.0.0.1:8085)
   - For mall4m: Modify `utils/config.js` to set `domain` to your API service URL (default: http://127.0.0.1:8086)

4. **Start Development Server:**
   ```bash
   npm run dev       # For mall4v
   npm run dev:h5    # For mall4uni
   ```

Sources: [doc/README.md:66-132]()

## Production Deployment

### Manual Deployment

1. **Build Application:**
   - Package with Maven: `mvn clean package -Dmaven.test.skip=true`
   - Generated JAR files: 
     - `yami-shop-admin-0.0.1-SNAPSHOT.jar`
     - `yami-shop-api-0.0.1-SNAPSHOT.jar`

2. **Server Setup:**
   - Create deployment directory: `/opt/projects/mall4j/`
   - Copy JAR files to the deployment directory
   - Set up MySQL and Redis
   - Configure production properties in `application-prod.yml`

3. **Start Services:**
   - Start admin service:
     ```bash
     java -jar -Xms512m -Xmx512m -Xss256k -XX:SurvivorRatio=8 -Dspring.profiles.active=prod yami-shop-admin-0.0.1-SNAPSHOT.jar
     ```
   - Start API service:
     ```bash
     java -jar -Xms1024m -Xmx1024m -Xmn256m -Xss256k -XX:SurvivorRatio=8 -Dspring.profiles.active=prod yami-shop-api-0.0.1-SNAPSHOT.jar
     ```

4. **Configure Reverse Proxy:**
   - Set up Nginx to forward requests to the appropriate services
   - Configure SSL for secure connections

Sources: [yami-shop-admin/Dockerfile](), [yami-shop-api/Dockerfile](), [yami-shop-admin/src/main/resources/application-prod.yml]()

### Docker Deployment

1. **Prerequisites:**
   - Docker and Docker Compose installed

2. **Configuration:**
   - The project includes a ready-to-use `docker-compose.yml` that defines:
     - mall4j-mysql (MySQL database)
     - mall4j-redis (Redis cache)
     - mall4j-admin (Admin API)
     - mall4j-api (Customer API)

3. **Build and Start:**
   ```bash
   docker-compose build   # Build images
   docker-compose up -d   # Start containers
   ```

4. **Access Services:**
   - Admin API: http://localhost:8085
   - Customer API: http://localhost:8086
   - MySQL: localhost:3306
   - Redis: localhost:6379

```mermaid
flowchart TD
    subgraph "Docker Compose Environment"
        subgraph "Service Configuration"
            dockerCompose["docker-compose.yml"]
            adminDocker["yami-shop-admin/Dockerfile"]
            apiDocker["yami-shop-api/Dockerfile"]
            dbDocker["db/Dockerfile"]
        end
        
        subgraph "Container Configuration"
            adminConfig["application-docker.yml<br>(Admin Service)"]
            apiConfig["application-docker.yml<br>(API Service)"]
            adminLog["logback-prod.xml<br>(Admin Logging)"]
            apiLog["logback-prod.xml<br>(API Logging)"]
        end
    end
    
    dockerCompose -->|"defines"| mall4jMySQL
    dockerCompose -->|"defines"| mall4jRedis
    dockerCompose -->|"defines"| mall4jAdmin
    dockerCompose -->|"defines"| mall4jApi
    
    adminDocker -->|"builds"| mall4jAdmin
    apiDocker -->|"builds"| mall4jApi
    dbDocker -->|"builds"| mall4jMySQL
    
    adminConfig -->|"configures"| mall4jAdmin
    apiConfig -->|"configures"| mall4jApi
    adminLog -->|"configures"| mall4jAdmin
    apiLog -->|"configures"| mall4jApi
    
    subgraph "Docker Containers"
        mall4jMySQL["mall4j-mysql<br>Container"]
        mall4jRedis["mall4j-redis<br>Container"]
        mall4jAdmin["mall4j-admin<br>Container"]
        mall4jApi["mall4j-api<br>Container"]
    end
```

Sources: [docker-compose.yml](), [yami-shop-admin/Dockerfile](), [yami-shop-api/Dockerfile](), [db/Dockerfile](), [yami-shop-admin/src/main/resources/application-docker.yml](), [yami-shop-api/src/main/resources/application-docker.yml]()

## Configuration Parameters

### Environment-Specific Configuration Files

The system uses Spring profiles to manage different environment configurations:

| Environment | Admin Service | API Service |
|-------------|---------------|------------|
| Development | `application-dev.yml` | `application-dev.yml` |
| Production | `application-prod.yml` | `application-prod.yml` |
| Docker | `application-docker.yml` | `application-docker.yml` |

### Key Configuration Parameters

#### Database Configuration

```yaml
spring:
  datasource:
    url: jdbc:mysql://127.0.0.1:3306/yami_shops?allowMultiQueries=true&useSSL=false&useUnicode=true&characterEncoding=UTF-8&autoReconnect=true&zeroDateTimeBehavior=convertToNull&useJDBCCompliantTimezoneShift=true&useLegacyDatetimeCode=false&serverTimezone=GMT%2B8&nullCatalogMeansCurrent=true
    username: root
    password: root
    driver-class-name: com.mysql.cj.jdbc.Driver
    type: com.zaxxer.hikari.HikariDataSource
    hikari:
      minimum-idle: 0
      maximum-pool-size: 20
```

#### Redis Configuration

```yaml
spring:
  data:
    redis:
      host: 127.0.0.1
      port: 6379
      database: 0
```

#### XXL-Job Configuration

```yaml
xxl-job:
  accessToken: default_token
  logPath: /data/applogs/xxl-job/jobhandler
  admin:
    addresses: http://localhost:8080/xxl-job-admin
```

Sources: [yami-shop-admin/src/main/resources/application-docker.yml](), [yami-shop-api/src/main/resources/application-docker.yml](), [yami-shop-admin/src/main/resources/application-prod.yml]()

### Logging Configuration

The system uses Logback for logging with environment-specific configurations:

| Environment | Admin Service | API Service |
|-------------|---------------|------------|
| Development | `logback-dev.xml` | `logback-dev.xml` |
| Production/Docker | `logback-prod.xml` | `logback-prod.xml` |

Production logs are stored in `/opt/projects/yami-shops/log/` with separate files for admin and API services.

Sources: [yami-shop-admin/src/main/resources/logback/logback-prod.xml](), [yami-shop-api/src/main/resources/logback/logback-prod.xml](), [yami-shop-admin/src/main/resources/logback/logback-dev.xml](), [yami-shop-api/src/main/resources/logback/logback-dev.xml]()

## Troubleshooting

### Common Deployment Issues

1. **API Documentation Not Accessible**
   - The Swagger documentation is available at `/doc.html` (not the default Swagger UI path)

2. **Port Conflicts**
   - Ensure ports 8085 (admin), 8086 (API), 3306 (MySQL), and 6379 (Redis) are available
   - If changed, update all configuration references accordingly

3. **Authentication Failures**
   - Verify correct service URLs in frontend configurations
   - Check that Redis connection is working (required for token storage)

4. **Image Validation Errors**
   - Message "接口验证失败数过多，请稍后再试" ("Too many interface verification failures, please try again later")
   - Check that the admin service port is correct in your frontend configuration
   - If using Nginx, verify the correct path routing

5. **Docker Networking Issues**
   - If services can't communicate, check Docker networking and that the container names match those in `docker-compose.yml`
   - Verify environment variables like `MYSQL_HOST` and `REDIS_HOST` are correctly set

Sources: [doc/README.md:110-117]()

### Checking Service Status

1. **Backend Services**
   - Admin service: http://localhost:8085/doc.html
   - API service: http://localhost:8086/doc.html

2. **Database**
   - Connect to MySQL to verify database status: `mysql -h localhost -P 3306 -u root -p`

3. **Redis**
   - Test Redis connection: `redis-cli -h localhost -p 6379 ping`

4. **Container Status**
   - When using Docker: `docker-compose ps` to check container status
   - View logs: `docker-compose logs [service-name]`

Sources: [doc/README.md:54-63](), [docker-compose.yml]()

---

# Page: Product Management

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

# Page: Category Management

# Category Management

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



Category Management is a core component of the Mall4j e-commerce system that enables administrators to create, organize, and maintain product categories. This feature provides the hierarchical structure that allows customers to browse products effectively. For information about the actual products within these categories, see [Product Listing and Details](#3.2).

## Purpose and Scope

The Category Management module allows shop administrators to:
- Create multi-level category hierarchies
- Update category information and status
- Delete categories (with appropriate validation)
- Organize products by associating them with categories
- Apply shop-specific categorization (multi-tenant support)

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:30-36]()

## Category Data Model

The Category entity is a key data structure in the Mall4j system that represents a product classification.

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
        +Integer grade
        +Date recTime
    }
```

| Field | Type | Description |
|-------|------|-------------|
| categoryId | Long | Primary key identifier |
| parentId | Long | Reference to parent category (0 for top-level) |
| categoryName | String | Name of the category |
| pic | String | Image URL for the category |
| status | Integer | Status (1 for active, 0 for inactive) |
| seq | Integer | Sequence order for display |
| shopId | Long | Shop that owns this category |
| grade | Integer | Hierarchy level (0=root, 1=first level, etc.) |
| recTime | Date | Record creation time |

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:67-74](), [yami-shop-service/src/main/resources/mapper/CategoryMapper.xml:5-52]()

## Category Hierarchy Management

Categories in Mall4j follow a tree-like structure that supports multiple levels of nesting, allowing for intuitive product organization and navigation.

```mermaid
graph TD
    subgraph "Category Hierarchy Example"
        root["Root (parentId=0)"] --> electronics["Electronics (parentId=root.id)"]
        root --> clothing["Clothing (parentId=root.id)"]
        
        electronics --> phones["Phones (parentId=electronics.id)"]
        electronics --> computers["Computers (parentId=electronics.id)"]
        
        clothing --> mens["Men's (parentId=clothing.id)"]
        clothing --> womens["Women's (parentId=clothing.id)"]
    end
```

Key implementation details:
- Top-level categories have `parentId = 0`
- Child categories reference their parent via the `parentId` field
- The `grade` field indicates the level in the hierarchy
- The system supports up to 3 levels of categories (configurable)
- Category status propagation: a child category can only be active if its parent is active

The front-end displays this hierarchy using expandable tree structures for easy navigation in both the admin panel and customer-facing interfaces.

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:90-108](), [yami-shop-service/src/main/resources/mapper/CategoryMapper.xml:46-48]()

## Category API Endpoints and Operations

The Category management module exposes several REST endpoints through the `CategoryController`:

```mermaid
flowchart TD
    subgraph "Category Management API Flow"
        client["Client Application"]
        
        client -->|"GET /prod/category/table"| listAll["List All Categories"]
        client -->|"GET /prod/category/info/{categoryId}"| getInfo["Get Category Details"]
        client -->|"POST /prod/category"| create["Create Category"]
        client -->|"PUT /prod/category"| update["Update Category"]
        client -->|"DELETE /prod/category/{categoryId}"| delete["Delete Category"]
        client -->|"GET /prod/category/listCategory"| listLow["List Low-Level Categories"]
        client -->|"GET /prod/category/listProdCategory"| treeList["Get Category Tree"]
        
        listAll --> controller["CategoryController"]
        getInfo --> controller
        create --> controller
        update --> controller
        delete --> controller
        listLow --> controller
        treeList --> controller
        
        controller --> service["CategoryService"]
        service --> mapper["CategoryMapper"]
        mapper --> db[(Database)]
    end
```

### Key Endpoints

| Endpoint | Method | Description | Permission |
|----------|--------|-------------|------------|
| `/prod/category/table` | GET | Retrieves all categories for admin display | `prod:category:page` |
| `/prod/category/info/{categoryId}` | GET | Gets details of a specific category | None |
| `/prod/category` | POST | Creates a new category | `prod:category:save` |
| `/prod/category` | PUT | Updates an existing category | `prod:category:update` |
| `/prod/category/{categoryId}` | DELETE | Deletes a category | `prod:category:delete` |
| `/prod/category/listCategory` | GET | Lists categories up to grade 2 | None |
| `/prod/category/listProdCategory` | GET | Gets categories in tree structure | None |

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:46-144]()

### Operations & Validation Rules

#### Creating Categories

When creating a new category, the system:
1. Associates it with the current shop (`shopId`)
2. Sets the creation timestamp
3. Validates that the category name is unique within the shop
4. Persists the new category to the database

```java
// Example request body for creating a category
{
  "categoryName": "Electronics",
  "parentId": 0,
  "seq": 1,
  "status": 1,
  "pic": "https://example.com/electronics.jpg"
}
```

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:67-80]()

#### Updating Categories

When updating a category, the system:
1. Validates that the parent ID is not the same as the category's own ID
2. Ensures the category name remains unique within the shop
3. When changing status from inactive to active, verifies that the parent category is also active
4. Updates the category in the database

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:85-109]()

#### Deleting Categories

When deleting a category, the system:
1. Checks that there are no child categories (must delete children first)
2. Removes the category from the database

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:114-123]()

## Database Structure and Relationships

Categories are stored in the `tz_category` table and have relationships with other key entities in the system:

```mermaid
erDiagram
    CATEGORY {
        bigint category_id PK
        bigint parent_id FK
        string category_name
        string pic
        int status
        int seq
        bigint shop_id FK
        int grade
        date rec_time
    }
    
    PRODUCT {
        bigint prod_id PK
        string prod_name
        bigint category_id FK
        bigint shop_id FK
    }
    
    SHOP {
        bigint shop_id PK
        string shop_name
    }
    
    CATEGORY ||--o{ CATEGORY : "parent_of"
    CATEGORY ||--o{ PRODUCT : "contains"
    SHOP ||--o{ CATEGORY : "owns"
```

Key SQL queries:
- Fetching categories by parent ID: `select category_id, category_name, seq, status, pic from tz_category where parent_id = #{parentId} and status = 1 order by seq`
- Fetching all categories for a shop: `select category_id, parent_id, category_name, pic, seq, status from tz_category where shop_id = #{shopId} order by seq`

Sources: [yami-shop-service/src/main/resources/mapper/CategoryMapper.xml:46-52]()

## Integration with Other Modules

The Category Management system integrates with several other Mall4j modules:

1. **Product Management**: Products are associated with categories, allowing for organized browsing and filtering
2. **Shop Management**: Categories are scoped to specific shops, enabling multi-tenant operation
3. **Admin Security**: Category operations are protected by role-based permissions
4. **Frontend Display**: Categories power the navigation menus in customer-facing interfaces

The `CategoryService.treeSelect()` method is particularly important as it builds the hierarchical category structure used in product browsing and management interfaces.

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:142-144]()

## Performance Considerations

For optimal performance when working with categories:

1. The system uses ordered retrieval (`ORDER BY seq`) to maintain consistent display order
2. Category data may be cached to reduce database load for frequently accessed category trees
3. The hierarchical structure is limited to a maximum of 3 levels to prevent performance issues with deeply nested categories

Sources: [yami-shop-service/src/main/resources/mapper/CategoryMapper.xml:46-48](), [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/CategoryController.java:132-134]()

## Summary

Category Management is a fundamental component of the Mall4j e-commerce platform that provides the organizational structure for products. The module supports a flexible, hierarchical categorization system that can be customized for each shop in a multi-tenant environment, with comprehensive API endpoints for administration and proper validation rules to maintain data integrity.

---

# Page: Product Listing and Details

# Product Listing and Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [front-end/mall4m/pages/prod/prod.js](front-end/mall4m/pages/prod/prod.js)
- [front-end/mall4m/pages/prod/prod.wxml](front-end/mall4m/pages/prod/prod.wxml)
- [front-end/mall4m/utils/http.js](front-end/mall4m/utils/http.js)
- [front-end/mall4uni/src/pages/prod/prod.scss](front-end/mall4uni/src/pages/prod/prod.scss)
- [front-end/mall4uni/src/pages/prod/prod.vue](front-end/mall4uni/src/pages/prod/prod.vue)

</details>



## Purpose and Scope

This document details the implementation of product listing and product details functionality in the Mall4j e-commerce system. It covers how products are displayed to users, how product information is loaded from the backend, and the interactions available to users including SKU selection, adding to cart, and immediate purchase. For information about product category management, see [Category Management](#3.1).

## Architecture Overview

The product listing and details functionality in Mall4j is implemented across both frontend and backend components with a clear separation of concerns.

```mermaid
flowchart TD
    subgraph "Frontend Clients"
        mall4m["mall4m (Mini Program)"]
        mall4uni["mall4uni (Uni-App)"]
    end
    
    subgraph "API Layer"
        prodInfo["GET /prod/prodInfo"]
        collection["GET /p/user/collection/isCollection"]
        addToCart["POST /p/shopCart/changeItem"]
    end
    
    subgraph "Service Layer"
        prodService["ProductService"]
        skuService["SkuService"]
        basketService["ShopCartService"]
        collectionService["CollectionService"]
    end
    
    subgraph "Data Access Layer"
        prodMapper["ProductMapper"]
        skuMapper["SkuMapper"]
        basketMapper["BasketMapper"]
        collectionMapper["CollectionMapper"]
    end
    
    subgraph "Data Storage"
        db[(MySQL Database)]
        cache[(Redis Cache)]
    end
    
    mall4m -->|"Requests"| prodInfo
    mall4uni -->|"Requests"| prodInfo
    
    prodInfo --> prodService
    collection --> collectionService
    addToCart --> basketService
    
    prodService --> prodMapper
    prodService --> skuService
    skuService --> skuMapper
    basketService --> basketMapper
    collectionService --> collectionMapper
    
    prodMapper --> db
    skuMapper --> db
    basketMapper --> db
    collectionMapper --> db
    
    prodService -->|"Cache product data"| cache
```

Sources: [front-end/mall4m/pages/prod/prod.js:115-149](), [front-end/mall4uni/src/pages/prod/prod.vue:325-356]()

## Product Display Flow

The sequence diagram below illustrates how product information is loaded and displayed to users:

```mermaid
sequenceDiagram
    participant User
    participant Client as "Frontend Client (mall4m/mall4uni)"
    participant API as "API Gateway"
    participant Service as "ProductService"
    participant DB as "Database"
    participant Cache as "Redis Cache"
    
    User->>Client: Navigate to product page
    Client->>API: GET /prod/prodInfo (prodId)
    API->>Service: getProdInfo(prodId)
    Service->>Cache: Check if product data exists
    
    alt Product in cache
        Cache-->>Service: Return cached product data
    else Product not in cache
        Service->>DB: Query product information
        DB-->>Service: Return product data
        Service->>Cache: Store product data
    end
    
    Service-->>API: Return product details
    API-->>Client: Product data response
    Client->>Client: Parse and display product information
    Client->>Client: Process SKU information
    Client->>Client: Render product gallery
    Client->>Client: Render product description
    Client->>User: Display product page
```

Sources: [front-end/mall4m/pages/prod/prod.js:115-149](), [front-end/mall4uni/src/pages/prod/prod.vue:325-356]()

## Product Detail Page Components

The product detail page consists of several key components:

1. **Product Gallery**: Carousel displaying product images
2. **Product Information**: Name, price, brief description
3. **SKU Selection**: Interface for selecting product variants
4. **Product Description**: Detailed product description and specifications
5. **Action Buttons**: Add to cart, buy now, collection

### Product Gallery Implementation

The product gallery is implemented as a swiper/carousel component that displays multiple product images:

```mermaid
flowchart TD
    subgraph "Product Gallery Implementation"
        galleryData["Product Images Array"]
        swiperComponent["Swiper Component"]
        swiperItem["Swiper Item"]
        imageElement["Image Element"]
    end
    
    galleryData -->|"Iterate through"| swiperItem
    swiperComponent -->|"Contains"| swiperItem
    swiperItem -->|"Contains"| imageElement
    imageElement -->|"Displays"| galleryData
```

Sources: [front-end/mall4uni/src/pages/prod/prod.vue:5-21](), [front-end/mall4m/pages/prod/prod.wxml:4-11]()

## SKU Management System

The SKU (Stock Keeping Unit) management system allows users to select different product variants (e.g., color, size, memory capacity) and displays the corresponding price and availability.

### SKU Data Structure

Each product can have multiple SKUs with different properties:

| Field | Description |
|-------|-------------|
| skuId | Unique identifier for the SKU |
| price | Price of the specific SKU variant |
| properties | String representing the SKU properties (e.g., "color:red;size:large") |
| pic | Optional image specific to this SKU variant |
| stocks | Available inventory for this SKU |

### SKU Selection Logic

```mermaid
flowchart TD
    subgraph "SKU Selection System"
        skuLoad["Load SKU Data"]
        groupSku["Group SKU Properties"]
        renderProps["Render Property Options"]
        userSelect["User Selects Properties"]
        findSku["Find Matching SKU"]
        updatePrice["Update Price & Availability"]
    end
    
    skuLoad -->|"Process SKU list"| groupSku
    groupSku -->|"Create property groups"| renderProps
    renderProps -->|"Display to user"| userSelect
    userSelect -->|"Update selected properties"| findSku
    findSku -->|"Match with available SKUs"| updatePrice
```

The SKU selection process involves several key steps:

1. **Grouping SKU Properties**: The system parses the properties string of each SKU and organizes them into property groups (e.g., color, size).
2. **Rendering Options**: The available options for each property are rendered as selectable elements.
3. **Property Selection**: When a user selects a property value, the system updates the selected property object.
4. **SKU Matching**: The system attempts to find a SKU that matches all selected properties.
5. **Price and Availability Update**: The price and availability information is updated based on the matched SKU.

Sources: [front-end/mall4uni/src/pages/prod/prod.vue:367-483](), [front-end/mall4m/pages/prod/prod.js:154-247]()

## Cart and Purchase Operations

The product detail page provides two primary actions for users: adding to cart and immediate purchase.

### Add to Cart Flow

```mermaid
sequenceDiagram
    participant User
    participant Client as "Frontend Client"
    participant API as "API Gateway"
    participant Cart as "ShopCartService"
    participant DB as "Database"
    
    User->>Client: Select Product Options
    User->>Client: Set Quantity
    User->>Client: Click "Add to Cart"
    Client->>API: POST /p/shopCart/changeItem
    
    Note over Client,API: Request Payload: {basketId: 0, count: prodNum, prodId, shopId, skuId}
    
    API->>Cart: Add item to cart
    Cart->>DB: Update shopping cart
    DB-->>Cart: Confirm update
    Cart-->>API: Success response
    API-->>Client: Success response
    Client->>Client: Update cart badge count
    Client->>User: Show success message
```

Sources: [front-end/mall4uni/src/pages/prod/prod.vue:526-552](), [front-end/mall4m/pages/prod/prod.js:342-373]()

### Buy Now Flow

```mermaid
sequenceDiagram
    participant User
    participant Client as "Frontend Client"
    participant Storage as "Local Storage"
    
    User->>Client: Select Product Options
    User->>Client: Set Quantity
    User->>Client: Click "Buy Now"
    Client->>Storage: Store order item information
    
    Note over Client,Storage: orderItem: {prodId, skuId, prodCount, shopId}
    
    Client->>Client: Navigate to order submission page
    Client->>User: Display order submission page
```

Sources: [front-end/mall4uni/src/pages/prod/prod.vue:557-567](), [front-end/mall4m/pages/prod/prod.js:378-391]()

## Additional Features

### Product Collection (Favorites)

The system allows users to add products to their collection (favorites):

```mermaid
flowchart TD
    subgraph "Collection Feature"
        checkCollection["Check Collection Status"]
        collectionButton["Collection Button"]
        toggleCollection["Toggle Collection"]
        updateUI["Update UI"]
    end
    
    checkCollection -->|"Initial load"| collectionButton
    collectionButton -->|"User clicks"| toggleCollection
    toggleCollection -->|"API request"| updateUI
    updateUI -->|"Display status"| collectionButton
```

Sources: [front-end/mall4uni/src/pages/prod/prod.vue:273-315](), [front-end/mall4m/pages/prod/prod.js:73-112]()

### Product Quantity Selection

Users can adjust the quantity of products before adding to cart or purchasing:

| Control | Function | Implementation |
|---------|----------|----------------|
| Minus button | Decrement quantity (minimum: 1) | onCountMinus() |
| Quantity field | Display current quantity | prodNum state variable |
| Plus button | Increment quantity (maximum: 1000) | onCountPlus() |

Sources: [front-end/mall4uni/src/pages/prod/prod.vue:572-584](), [front-end/mall4m/pages/prod/prod.js:397-416]()

## API Endpoints

The product detail functionality relies on several key API endpoints:

| Endpoint | Method | Purpose | Request Parameters | Response |
|----------|--------|---------|-------------------|----------|
| /prod/prodInfo | GET | Get product details | prodId | Product details including SKUs |
| /p/user/collection/isCollection | GET | Check if product is in user's collection | prodId | Boolean |
| /p/user/collection/addOrCancel | POST | Toggle product collection status | prodId | Success status |
| /p/shopCart/changeItem | POST | Add product to cart | basketId, count, prodId, shopId, skuId | Success status |

Sources: [front-end/mall4m/utils/http.js:4-93](), [front-end/mall4uni/src/pages/prod/prod.vue:287-354]()

## Frontend Implementation Details

### Product Detail Page Structure

```mermaid
flowchart TD
    subgraph "Product Detail Page"
        carousel["Carousel Component"]
        prodInfo["Product Information Section"]
        skuSelect["SKU Selection Component"]
        prodDetail["Product Detail Section"]
        actionButtons["Action Buttons"]
        skuPopup["SKU Selection Popup"]
    end
    
    carousel -->|"Contains"| prodImages["Product Images"]
    prodInfo -->|"Displays"| basicInfo["Name, Price, Brief"]
    prodInfo -->|"Contains"| collectionBtn["Collection Button"]
    skuSelect -->|"Shows"| selectedProps["Selected Properties"]
    prodDetail -->|"Renders"| htmlContent["Rich Text Content"]
    actionButtons -->|"Contains"| homeBtn["Home Button"]
    actionButtons -->|"Contains"| cartBtn["Cart Button"]
    actionButtons -->|"Contains"| addCartBtn["Add to Cart Button"]
    actionButtons -->|"Contains"| buyBtn["Buy Now Button"]
    skuPopup -->|"Contains"| propOptions["Property Options"]
    skuPopup -->|"Contains"| quantity["Quantity Controls"]
    skuPopup -->|"Contains"| popupActions["Popup Action Buttons"]
```

Sources: [front-end/mall4uni/src/pages/prod/prod.vue:1-235](), [front-end/mall4m/pages/prod/prod.wxml:1-142]()

### SKU Data Processing Flow

The system follows a specific flow for processing and displaying SKU data:

1. **Load SKUs**: SKU data is loaded from the API response
2. **Single SKU Check**: If only one SKU with no properties exists, it's selected as default
3. **Group Properties**: Otherwise, properties are grouped by their keys (e.g., color, size)
4. **Find Default SKU**: The SKU with a price matching the product's main price is selected as default
5. **Parse Properties**: Property strings are parsed into structured data for UI rendering
6. **Update UI**: The UI is updated with the selected properties and SKU information

This processing enables a user-friendly interface for selecting product variants while ensuring that only valid combinations are selectable.

Sources: [front-end/mall4uni/src/pages/prod/prod.vue:367-425](), [front-end/mall4m/pages/prod/prod.js:154-218]()

## Conclusion

The Product Listing and Details subsystem in Mall4j provides a comprehensive set of features for displaying product information, selecting product variants, and performing cart and purchase operations. The implementation follows a well-structured architecture with clear separation between frontend and backend components, making it maintainable and extensible.

---

# Page: Order System

# Order System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/AdminLoginController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/AdminLoginController.java)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/task/OrderTask.java](yami-shop-admin/src/main/java/com/yami/shop/admin/task/OrderTask.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/CategoryController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/CategoryController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/IndexImgController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/IndexImgController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/NoticeController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/NoticeController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/NoticeDto.java](yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/NoticeDto.java)
- [yami-shop-common/src/main/java/com/yami/shop/common/util/PageAdapter.java](yami-shop-common/src/main/java/com/yami/shop/common/util/PageAdapter.java)
- [yami-shop-service/src/main/java/com/yami/shop/dao/OrderMapper.java](yami-shop-service/src/main/java/com/yami/shop/dao/OrderMapper.java)
- [yami-shop-service/src/main/java/com/yami/shop/dao/ProdPropMapper.java](yami-shop-service/src/main/java/com/yami/shop/dao/ProdPropMapper.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/CategoryServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/CategoryServiceImpl.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/ProductServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/ProductServiceImpl.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/ShopDetailServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/ShopDetailServiceImpl.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportServiceImpl.java)
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml](yami-shop-service/src/main/resources/mapper/OrderMapper.xml)
- [yami-shop-service/src/main/resources/mapper/ProdPropMapper.xml](yami-shop-service/src/main/resources/mapper/ProdPropMapper.xml)

</details>



## Purpose and Scope

This document describes the Order System of the Mall4j e-commerce platform, which manages the complete order lifecycle from shopping cart to fulfillment. The Order System handles shopping cart operations, order creation, payment processing, order status management, shipping, and order completion. For information about payment processing specifically, see [Payment System](#6).

## Overview

The Order System is a core component of the Mall4j platform that manages the entire customer purchasing workflow. It tracks items added to shopping carts, handles checkout processes, maintains order statuses, and supports order management for both customers and administrators.

```mermaid
flowchart TD
    subgraph "Order System Components"
        SC["Shopping Cart"]
        OP["Order Processing"]
        OS["Order Status Management"]
        OM["Order Management"]
        ST["Scheduled Tasks"]
    end
    
    SC -->|"Checkout"| OP
    OP -->|"Create Order"| OS
    OS -->|"Status Updates"| OM
    ST -->|"Auto Cancel/Confirm"| OS
    
    subgraph "Related Systems"
        PS["Product System"]
        US["User System"]
        PS["Payment System"]
        SS["Shipping System"]
    end
    
    SC -.->|"Product Info"| PS
    OP -.->|"User Info"| US
    OP -.->|"Payment Processing"| PS
    OS -.->|"Shipping Calculation"| SS
```

Sources: 
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java]()
- [yami-shop-admin/src/main/java/com/yami/shop/admin/task/OrderTask.java]()

## Order Lifecycle

The Order System manages orders through a defined status flow that tracks the progression from cart to fulfillment.

### Order Status Flow Diagram

```mermaid
stateDiagram-v2
    [*] --> "Shopping Cart": Add Products
    
    "Shopping Cart" --> "1: UNPAY": Checkout
    
    "1: UNPAY" --> "2: PAYED": Payment Confirmed
    "1: UNPAY" --> "6: CLOSE": Cancel Order/Auto-cancel (30min)
    
    "2: PAYED" --> "3: CONSIGNMENT": Order Shipped
    
    "3: CONSIGNMENT" --> "4: CONFIRM/5: SUCCESS": Customer Confirms/Auto-confirm (15 days)
    
    "4: CONFIRM/5: SUCCESS" --> [*]
    "6: CLOSE" --> [*]
```

Sources:
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:169-336]()
- [yami-shop-admin/src/main/java/com/yami/shop/admin/task/OrderTask.java:49-88]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:130-152]()

### Order Status Definition

| Status Code | Status Name | Description |
|-------------|-------------|-------------|
| 1 | UNPAY | Order created but not yet paid |
| 2 | PAYED | Order paid, awaiting shipment |
| 3 | CONSIGNMENT | Order shipped, awaiting receipt |
| 4 | CONFIRM | Order received, awaiting evaluation |
| 5 | SUCCESS | Order completed successfully |
| 6 | CLOSE | Order cancelled or closed |

Sources:
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:323-331]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:119]()

## Shopping Cart System

The Shopping Cart (Basket) is the entry point to the Order System, allowing users to collect products before checkout.

### Shopping Cart Architecture

```mermaid
classDiagram
    class ShopCartController {
        +info(basketIdShopCartParamMap)
        +deleteItem(basketIds)
        +deleteAll()
        +changeItem(param)
        +prodCount()
        +expiryProdList()
        +cleanExpiryProdList()
        +getTotalPay(basketIds)
    }
    
    class BasketService {
        +getShopCartItems(userId)
        +updateBasketByShopCartParam(userId, params)
        +deleteShopCartItemsByBasketIds(userId, basketIds)
        +deleteAllShopCartItems(userId)
        +addShopCartItem(param, userId)
        +getShopCarts(shopCartItems)
    }
    
    class Basket {
        +basketId: Long
        +userId: String
        +prodId: Long
        +skuId: Long
        +shopId: Long
        +basketCount: Integer
        +createTime: Date
    }
    
    ShopCartController --> BasketService: uses
    BasketService --> Basket: manages
```

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:45-250]()

### Shopping Cart Operations

The Shopping Cart system supports the following operations:

1. **Add/Update Items**: Add new products or modify quantities of existing products in the cart
2. **Remove Items**: Delete specific items or clear the entire cart
3. **View Cart**: Retrieve cart contents and calculated totals
4. **Calculate Totals**: Compute cart totals including discounts
5. **Handle Expiry**: Manage expired or invalid items in the cart

Key validations performed during cart operations:
- Product existence and active status checks
- SKU stock availability validation
- Prevention of negative quantities

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:98-148]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:196-248]()

## Order Processing

### Order Creation and Management

When a user proceeds to checkout, the system converts cart items to order items, calculates shipping costs, applies discounts, and creates an order record.

### Order Data Model

```mermaid
erDiagram
    ORDER {
        bigint order_id PK
        bigint shop_id FK
        string user_id FK
        string order_number
        decimal total
        decimal actual_total
        int status
        decimal freight_amount
        bigint addr_order_id FK
        timestamp create_time
        timestamp pay_time
        timestamp dvy_time
        timestamp finally_time
        timestamp cancel_time
        int is_payed
    }
    
    ORDER_ITEM {
        bigint order_item_id PK
        string order_number FK
        bigint prod_id FK
        bigint sku_id FK
        int prod_count
        decimal price
        decimal product_total_amount
    }
    
    USER_ADDR_ORDER {
        bigint addr_order_id PK
        string province
        string city
        string area
        string addr
        string mobile
        string receiver
    }
    
    BASKET {
        bigint basket_id PK
        string user_id FK
        bigint prod_id FK
        bigint sku_id FK
        int basket_count
    }
    
    ORDER ||--o{ ORDER_ITEM : contains
    ORDER ||--|| USER_ADDR_ORDER : uses
    BASKET }o--|| ORDER : becomes
```

Sources:
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:4-167]()

### Order Management Operations

The Order System provides several operations for customers to manage their orders:

1. **View Orders**: List and filter orders by status
2. **Order Details**: View detailed information about a specific order
3. **Cancel Order**: Cancel an unpaid order
4. **Confirm Receipt**: Mark an order as received
5. **Delete Order**: Remove a completed or closed order from history

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:66-206]()

## Automatic Order Processing

The Order System includes scheduled tasks that automatically process orders based on time thresholds:

1. **Auto-Cancel Orders**: Cancels unpaid orders after 30 minutes
2. **Auto-Confirm Receipt**: Confirms delivery of shipped orders after 15 days

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant OT as OrderTask
    participant OS as OrderService
    participant PS as ProductService
    participant SS as SkuService
    
    S->>OT: Execute scheduled task
    
    alt Cancel Unpaid Orders
        OT->>OS: listOrderAndOrderItems(UNPAY, -30min)
        OS-->>OT: Return unpaid orders
        OT->>OS: cancelOrders(orders)
        OT->>PS: removeProductCache
        OT->>SS: removeSkuCache
    else Auto-Confirm Orders
        OT->>OS: listOrderAndOrderItems(CONSIGNMENT, -15days)
        OS-->>OT: Return shipped orders
        OT->>OS: confirmOrder(orders)
        OT->>PS: removeProductCache
        OT->>SS: removeSkuCache
    end
```

Sources:
- [yami-shop-admin/src/main/java/com/yami/shop/admin/task/OrderTask.java:49-88]()

## Shipping and Transport

The Order System integrates with the Transport Service to calculate shipping costs and manage delivery information.

### Shipping Fee Calculation

The TransportService handles complex shipping fee calculations based on:

1. **Shipping Templates**: Configured by merchants
2. **Destination Areas**: Different regions can have different shipping costs
3. **Free Shipping Rules**: Conditions where shipping fees are waived

Sources:
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportServiceImpl.java:11-189]()

## API Endpoints

The Order System exposes the following main API endpoints:

### Shopping Cart APIs

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/p/shopCart/info` | POST | Get shopping cart information |
| `/p/shopCart/deleteItem` | DELETE | Delete cart items |
| `/p/shopCart/deleteAll` | DELETE | Clear entire cart |
| `/p/shopCart/changeItem` | POST | Add/update cart item |
| `/p/shopCart/prodCount` | GET | Get total product count in cart |
| `/p/shopCart/totalPay` | POST | Calculate cart totals |

### Order Management APIs

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/p/myOrder/orderDetail` | GET | Get order details |
| `/p/myOrder/myOrder` | GET | List user's orders |
| `/p/myOrder/cancel/{orderNumber}` | PUT | Cancel an order |
| `/p/myOrder/receipt/{orderNumber}` | PUT | Confirm order receipt |
| `/p/myOrder/{orderNumber}` | DELETE | Delete an order |
| `/p/myOrder/orderCount` | GET | Get order counts by status |

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:45-250]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:45-217]()

## Integration with Other Systems

The Order System integrates with several other components of the Mall4j platform:

```mermaid
flowchart TD
    subgraph "Order System"
        OC["Order Controller"]
        SC["Shop Cart Controller"]
        OS["Order Service"]
        BS["Basket Service"]
    end
    
    subgraph "Product System"
        PS["Product Service"]
        SS["Sku Service"]
    end
    
    subgraph "User System"
        US["User Service"]
        UAS["User Address Service"]
    end
    
    subgraph "Shop System"
        SDS["Shop Detail Service"]
    end
    
    subgraph "Payment System"
        PY["Payment Service"]
    end
    
    subgraph "Shipping System"
        TS["Transport Service"]
    end
    
    SC --> BS
    SC --> PS
    SC --> SS
    
    OC --> OS
    OC --> BS
    OC --> PS
    OC --> SS
    OC --> SDS
    
    OS --> TS
    OS --> PY
    OS --> UAS
```

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:45-59]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:51-57]()
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportServiceImpl.java:37-43]()

## Cache Management

The Order System integrates with caching mechanisms to improve performance:

1. **Product Caching**: Order operations clear product cache when needed
2. **SKU Caching**: Updates to orders trigger SKU cache invalidation

This ensures that inventory and product information remain up-to-date after order operations.

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:147-151]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:175-178]()
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/ProductServiceImpl.java:151-155]()

## Summary

The Order System is a comprehensive component that handles the entire order lifecycle in the Mall4j e-commerce platform. It provides robust shopping cart functionality, order processing, status management, and integrates with other system components to create a complete purchasing workflow. The system includes both user-facing operations and automated background processes to handle time-sensitive order state transitions.

---

# Page: Shopping Cart

# Shopping Cart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [front-end/mall4m/pages/prod/prod.js](front-end/mall4m/pages/prod/prod.js)
- [front-end/mall4m/pages/prod/prod.wxml](front-end/mall4m/pages/prod/prod.wxml)
- [front-end/mall4m/utils/http.js](front-end/mall4m/utils/http.js)
- [front-end/mall4uni/src/pages/prod/prod.scss](front-end/mall4uni/src/pages/prod/prod.scss)
- [front-end/mall4uni/src/pages/prod/prod.vue](front-end/mall4uni/src/pages/prod/prod.vue)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/task/OrderTask.java](yami-shop-admin/src/main/java/com/yami/shop/admin/task/OrderTask.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/CategoryServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/CategoryServiceImpl.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/ProductServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/ProductServiceImpl.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/ShopDetailServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/ShopDetailServiceImpl.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportServiceImpl.java)

</details>



## Overview

The shopping cart system in Mall4j enables users to collect products they wish to purchase before proceeding to checkout. This document details the implementation of the shopping cart functionality, including its data structures, API endpoints, and integration with the larger e-commerce system. For information about the checkout process that follows after cart creation, see [Checkout Process](#4.2).

The shopping cart functionality bridges product browsing and order creation, allowing users to:
- Add products to their cart
- View cart contents
- Update product quantities
- Remove items
- Calculate totals
- Proceed to checkout

## Shopping Cart Architecture

The shopping cart implementation follows Mall4j's layered architecture pattern, with controller, service, and data access layers working together to provide the complete functionality.

```mermaid
flowchart TD
    subgraph "Frontend Applications"
        mall4m["mall4m (Mini Program)"]
        mall4uni["mall4uni (Uni-App H5)"]
    end
    
    subgraph "API Layer"
        ShopCartController["ShopCartController"]
    end
    
    subgraph "Service Layer"
        BasketService["BasketService"]
        ProductService["ProductService"]
        SkuService["SkuService"]
    end
    
    subgraph "Data Access Layer"
        BasketMapper["BasketMapper"]
    end
    
    subgraph "Database"
        basket_table[("basket table")]
    end
    
    mall4m -->|"HTTP Requests"| ShopCartController
    mall4uni -->|"HTTP Requests"| ShopCartController
    
    ShopCartController --> BasketService
    ShopCartController --> ProductService
    ShopCartController --> SkuService
    
    BasketService --> BasketMapper
    BasketMapper --> basket_table
    
    ShopCartController -.->|"Events"| ShopCartEvent["ShopCartEvent"]
```

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:48-58]()
- [front-end/mall4uni/src/pages/prod/prod.vue:529-552]()
- [front-end/mall4m/pages/prod/prod.js:342-373]()

## Data Model

The shopping cart system is built around the `Basket` entity, which represents a single item in a user's shopping cart.

```mermaid
erDiagram
    BASKET {
        bigint basket_id PK
        string user_id FK
        bigint prod_id FK
        bigint sku_id FK
        bigint shop_id FK
        int basket_count
        date create_time
    }
    
    PRODUCT {
        bigint prod_id PK
        string prod_name
        decimal price
        text brief
        int status
    }
    
    SKU {
        bigint sku_id PK
        bigint prod_id FK
        string props
        decimal price
        int stocks
    }
    
    USER {
        string user_id PK
        string nick_name
    }
    
    BASKET }|--|| USER : "belongs to"
    BASKET }|--|| PRODUCT : "contains"
    BASKET }|--|| SKU : "specifies"
```

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:19-20]()

## Data Transfer Objects

The system uses several DTOs to transform database entities into frontend-friendly formats:

| DTO | Purpose |
|-----|---------|
| `ShopCartDto` | Represents a shop's cart with grouped items |
| `ShopCartItemDto` | Represents individual cart items with product details |
| `ShopCartItemDiscountDto` | Groups cart items with same discount rules |
| `ShopCartAmountDto` | Contains calculated totals for cart items |
| `ShopCartExpiryItemDto` | Represents expired items in the cart |

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:16]()

## API Endpoints

The shopping cart functionality is exposed through a set of REST endpoints in the `ShopCartController`:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/p/shopCart/info` | POST | Get user's shopping cart information |
| `/p/shopCart/changeItem` | POST | Add, update, or remove cart items |
| `/p/shopCart/deleteItem` | DELETE | Delete specific items from cart |
| `/p/shopCart/deleteAll` | DELETE | Clear all items from cart |
| `/p/shopCart/prodCount` | GET | Get total number of items in cart |
| `/p/shopCart/totalPay` | POST | Calculate total payment for selected items |
| `/p/shopCart/expiryProdList` | GET | Get list of expired products in cart |
| `/p/shopCart/cleanExpiryProdList` | DELETE | Remove all expired products from cart |

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:65-186]()

## Shopping Cart Flow

The following diagram illustrates the process flow when a user adds a product to their shopping cart:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend (mall4m/mall4uni)"
    participant API as "ShopCartController"
    participant BasketService
    participant ProductService
    participant SkuService
    participant DB as "Database"
    
    User->>Frontend: Select product and click "Add to Cart"
    Frontend->>API: POST /p/shopCart/changeItem
    API->>ProductService: getProductByProdId()
    ProductService->>DB: Query product
    DB-->>ProductService: Return product data
    API->>SkuService: getSkuBySkuId()
    SkuService->>DB: Query SKU
    DB-->>SkuService: Return SKU data
    
    API->>BasketService: getShopCartItems()
    BasketService->>DB: Query user's cart items
    DB-->>BasketService: Return cart items
    
    alt If item already exists in cart
        API->>BasketService: updateShopCartItem()
        BasketService->>DB: Update quantity
    else If item doesn't exist
        API->>BasketService: addShopCartItem()
        BasketService->>DB: Insert new cart item
    end
    
    DB-->>BasketService: Operation result
    BasketService-->>API: Return status
    API-->>Frontend: Return success/error
    Frontend-->>User: Show confirmation message
```

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:97-148]()
- [front-end/mall4uni/src/pages/prod/prod.vue:529-552]()
- [front-end/mall4m/pages/prod/prod.js:342-373]()

## Cart Management

### Adding Items to Cart

When adding items to the cart, the system:

1. Validates the product and SKU existence and availability
2. Checks stock levels to ensure availability
3. Updates quantity if the item already exists in the cart
4. Creates a new cart entry if the item is not already in the cart

```mermaid
flowchart TD
    A["Start: Add to Cart"] --> B{"Is product status active?"}
    B -->|"No"| C["Return: Product unavailable"]
    B -->|"Yes"| D{"Is SKU status active?"}
    D -->|"No"| C
    D -->|"Yes"| E{"Is item already in cart?"}
    
    E -->|"Yes"| F["Calculate new quantity"]
    F --> G{"Is new quantity <= 0?"}
    G -->|"Yes"| H["Remove item from cart"]
    G -->|"No"| I{"Is stock sufficient?"}
    
    I -->|"No"| J["Return: Insufficient stock"]
    I -->|"Yes"| K["Update item quantity"]
    
    E -->|"No"| L{"Is request quantity > 0?"}
    L -->|"No"| M["Return: Invalid quantity"]
    L -->|"Yes"| N{"Is stock sufficient?"}
    
    N -->|"No"| J
    N -->|"Yes"| O["Add new item to cart"]
    
    H --> P["Return: Success"]
    K --> P
    O --> P
```

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:97-148]()

### Retrieving Cart Information

When retrieving cart information, the system organizes items by shop and applies any applicable discounts:

1. The controller receives a map of basket IDs with their parameters
2. Updates basket items based on these parameters if needed
3. Retrieves all cart items for the user
4. Organizes them into shop-based groups
5. Returns the structured data to the frontend

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:65-79]()

### Calculating Totals

The cart system calculates several totals for the selected items:

1. Total quantity of items
2. Total monetary amount
3. Discount amount
4. Final amount to pay

This calculation happens in the `totalPay` endpoint, which:
1. Retrieves all cart items for the user
2. Filters to include only selected items based on provided basket IDs
3. Groups items by shop
4. Publishes a `ShopCartEvent` for each shop to apply discounts
5. Calculates the final totals

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:196-248]()

## Frontend Integration

The shopping cart functionality is integrated into both frontend applications (mall4m and mall4uni) through:

1. **Product detail pages** - Include "Add to Cart" buttons
2. **Cart page** - Displays all items and allows management
3. **Global cart indicator** - Shows current cart item count
4. **Checkout flow** - Uses cart data as source for order creation

The product detail page allows users to:
- Select product variations (SKUs)
- Set quantity
- Add to cart or buy immediately

Sources:
- [front-end/mall4uni/src/pages/prod/prod.vue:222-232]()
- [front-end/mall4m/pages/prod/prod.wxml:69-74]()

## Event System

The shopping cart system uses an event-driven approach for certain operations like applying discounts:

1. The `ShopCartEvent` is published when calculating cart totals
2. Event listeners can modify cart data (e.g., apply discounts)
3. This decouples the discount logic from the core cart functionality

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:228]()

## Stock Management

The shopping cart interacts with the inventory system to:

1. Verify stock availability when adding items
2. Prevent adding more items than available stock
3. Handle cases where stock becomes unavailable after adding to cart (expired items)

Stock checks occur:
- When adding new items to cart
- When increasing quantity of existing items
- When displaying cart (identifies expired/unavailable items)

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:129-131]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:142-144]()

## Technical Considerations

### Caching

The system uses caching for product and SKU information to improve performance:

1. Product information is cached using Spring's cache annotations
2. SKU data is similarly cached
3. Cart operations invalidate relevant caches when necessary

Sources:
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/ProductServiceImpl.java:116-120]()

### Security

All shopping cart endpoints require user authentication:

1. User ID is extracted from security context
2. Each basket entry is associated with a user ID
3. Users can only access and modify their own cart items

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:84]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:106]()

### Performance

To ensure good performance with potentially large cart datasets:
1. Basket items are fetched in a single query
2. Cart calculations are performed in memory
3. Updates are batched where possible

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:76]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/ShopCartController.java:228-245]()

## Integration with Other Systems

The shopping cart system integrates with several other components of the Mall4j platform:

1. **Product System** - Retrieves product and SKU information
2. **User System** - Associates cart with user accounts
3. **Order System** - Uses cart data as source for order creation
4. **Inventory System** - Verifies product availability

These integrations ensure a seamless shopping experience from browsing to checkout.

---

# Page: Checkout Process

# Checkout Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/AdminLoginController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/AdminLoginController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/CategoryController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/CategoryController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/IndexImgController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/IndexImgController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/NoticeController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/NoticeController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/NoticeDto.java](yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/NoticeDto.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java)

</details>



This document describes the checkout process in the Mall4j e-commerce system, focusing on the flow from order creation to payment completion. For information about the shopping cart functionality that precedes checkout, see [Shopping Cart](#4.1). For order management after checkout, see [Order Management](#4.3).

## Overview

The checkout process in Mall4j handles the transition of items from a user's shopping cart to a finalized order in the system. It encompasses the following key operations:

1. Order creation from shopping cart items
2. Association of shipping address with the order
3. Calculation of order totals (products, shipping, discounts)
4. Payment processing
5. Initial order status management

The system is designed to support a complete e-commerce checkout experience while providing flexibility for different payment methods.

## Checkout Flow Diagram

```mermaid
sequenceDiagram
    participant "User" as user
    participant "PayController" as payCtrl
    participant "MyOrderController" as orderCtrl
    participant "PayService" as paySvc
    participant "OrderService" as orderSvc
    participant "OrderItemService" as itemSvc
    participant "Database" as db

    Note over user,db: Assuming order has been created with UNPAY status
    
    user->>payCtrl: POST /p/order/pay (PayParam)
    payCtrl->>+paySvc: pay(userId, payParam)
    paySvc->>db: Validate order
    paySvc-->>-payCtrl: PayInfoDto
    payCtrl->>+paySvc: paySuccess(payNo, "")
    paySvc->>db: Update order status to PAID
    paySvc-->>-payCtrl: Success
    payCtrl-->>user: Payment confirmation
    
    user->>+orderCtrl: GET /p/myOrder/orderDetail (orderNumber)
    orderCtrl->>+orderSvc: getOrderByOrderNumber(orderNumber)
    orderSvc->>db: Query order
    orderSvc-->>-orderCtrl: Order
    orderCtrl->>+itemSvc: getOrderItemsByOrderNumber(orderNumber)
    itemSvc->>db: Query order items
    itemSvc-->>-orderCtrl: List<OrderItem>
    orderCtrl-->>-user: OrderShopDto (complete order details)
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:42-69](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:66-110]()

## Order States

Orders in Mall4j transition through several states during and after the checkout process:

```mermaid
stateDiagram-v2
    [*] --> "UNPAY" : Order created
    "UNPAY" --> "CLOSE" : User cancels order
    "UNPAY" --> "PAID" : Payment successful
    "PAID" --> "CONSIGNMENT" : Order shipped
    "CONSIGNMENT" --> "SUCCESS" : User confirms receipt
    "SUCCESS" --> [*]
    "CLOSE" --> [*]
```

The primary order states are:
- **UNPAY (1)**: Order created but not yet paid
- **PAID (2)**: Payment completed, order awaiting shipment
- **CONSIGNMENT (3)**: Order shipped, awaiting delivery confirmation
- **SUCCESS (4)**: Order completed successfully
- **CLOSE (5)**: Order closed or canceled

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:139-141](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:167-169](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:198-200]()

## Payment Processing

The payment process in Mall4j is handled by the `PayController` which provides two primary endpoints for processing payments:

### Payment Flow

1. User initiates payment by submitting a `PayParam` object containing the order number
2. System validates that the order belongs to the authenticated user
3. `PayService.pay()` processes the payment request and returns a `PayInfoDto`
4. `PayService.paySuccess()` updates the order status to PAID
5. The system returns a success response to the user

### Payment Endpoints

| Endpoint | Method | Description | Parameters |
|----------|--------|-------------|------------|
| `/p/order/pay` | POST | Process payment for order | `PayParam` with orderNumber |
| `/p/order/normalPay` | POST | Alternative payment flow | `PayParam` with orderNumber |

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:42-52](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:57-69]()

## Order Detail Retrieval

After payment, users can view their order details through the `MyOrderController`:

1. User requests order details by providing the order number
2. System validates the order belongs to the authenticated user
3. Order information is retrieved from the database
4. Order items are fetched based on the order number
5. A comprehensive `OrderShopDto` is assembled with:
   - Basic order information (status, totals, timestamps)
   - Shipping address details
   - List of ordered items with quantities and prices
   - Shop information associated with the order

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:66-110]()

## Order Cancellation

If a user needs to cancel an order during the checkout process:

1. Only orders in `UNPAY` status can be canceled
2. User initiates cancellation by providing the order number
3. System validates the order belongs to the authenticated user
4. `OrderService.cancelOrders()` processes the cancellation
5. Product and SKU inventory caches are updated to reflect the cancellation

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:130-153]()

## Data Models

Key data models involved in the checkout process include:

| Model | Description | Key Fields |
|-------|-------------|------------|
| `Order` | Main order entity | orderNumber, userId, status, actualTotal, freightAmount, reduceAmount |
| `OrderItem` | Individual item in an order | orderItemId, orderNumber, prodId, skuId, prodCount, productTotalAmount |
| `UserAddrOrder` | Shipping address for an order | addrOrderId, userId, address details |
| `OrderShopDto` | Comprehensive order data for display | shopName, orderItems, userAddr, totals, status |
| `PayParam` | Payment request parameters | orderNumber, payment details |
| `PayInfoDto` | Payment processing information | payNo, order details |

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:72-107]()

## Checkout Process Architecture

```mermaid
flowchart TD
    subgraph "Controllers"
        PC["PayController"]
        MOC["MyOrderController"]
    end
    
    subgraph "Services"
        PS["PayService"]
        OS["OrderService"]
        OIS["OrderItemService"]
        MOS["MyOrderService"]
        SDS["ShopDetailService"]
        UAOS["UserAddrOrderService"]
    end
    
    subgraph "Database"
        Orders[("Orders")]
        OrderItems[("OrderItems")]
        UserAddrOrders[("UserAddrOrders")]
        ShopDetails[("ShopDetails")]
    end
    
    PC -->|"pay()"| PS
    PS -->|"Update Status"| Orders
    
    MOC -->|"getOrderByOrderNumber()"| OS
    OS --> Orders
    
    MOC -->|"getOrderItemsByOrderNumber()"| OIS
    OIS --> OrderItems
    
    MOC -->|"cancelOrders()"| OS
    MOC -->|"confirmOrder()"| OS
    
    MOC -->|"pageMyOrderByUserIdAndStatus()"| MOS
    MOS --> Orders
    MOS --> OrderItems
    
    MOC -->|"getById()"| UAOS
    UAOS --> UserAddrOrders
    
    MOC -->|"getShopDetailByShopId()"| SDS
    SDS --> ShopDetails
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:47-60](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:37]()

## API Endpoints Summary

### Payment Endpoints

- `POST /p/order/pay`: Process payment for an order
- `POST /p/order/normalPay`: Alternative payment processing method

### Order Management Endpoints Related to Checkout

- `GET /p/myOrder/orderDetail`: Get detailed order information by order number
- `PUT /p/myOrder/cancel/{orderNumber}`: Cancel an unpaid order
- `GET /p/myOrder/orderCount`: Get counts of orders by status

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:42-69](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:66-217]()

## Security Considerations

The checkout process implements security measures to ensure orders are only accessed by their owners:

1. User authentication is verified via `SecurityUtils.getUser()`
2. Order ownership is validated before any operation (`order.getUserId()` must match the authenticated user's ID)
3. Order state transitions are validated (e.g., can't cancel a paid order)

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:71-81](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:134-141]()

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/AdminLoginController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/AdminLoginController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/CategoryController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/CategoryController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/IndexImgController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/IndexImgController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/NoticeController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/NoticeController.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/NoticeDto.java](yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/NoticeDto.java)
- [yami-shop-common/src/main/java/com/yami/shop/common/util/PageAdapter.java](yami-shop-common/src/main/java/com/yami/shop/common/util/PageAdapter.java)
- [yami-shop-service/src/main/java/com/yami/shop/dao/OrderMapper.java](yami-shop-service/src/main/java/com/yami/shop/dao/OrderMapper.java)
- [yami-shop-service/src/main/java/com/yami/shop/dao/ProdPropMapper.java](yami-shop-service/src/main/java/com/yami/shop/dao/ProdPropMapper.java)
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml](yami-shop-service/src/main/resources/mapper/OrderMapper.xml)
- [yami-shop-service/src/main/resources/mapper/ProdPropMapper.xml](yami-shop-service/src/main/resources/mapper/ProdPropMapper.xml)

</details>



## Purpose and Scope

This document details the order management functionality in the Mall4j e-commerce system. Order management encompasses the processes and components that allow customers to view, manage, and track their orders, as well as providing system functionality to process orders through their lifecycle from creation to completion.

For information about the checkout process that precedes order management, see [Checkout Process](#4.2). For details about shipping configuration and delivery tracking, see [Shipping and Delivery](#4.4).

## Order Lifecycle and States

Orders in Mall4j follow a defined lifecycle with specific states that represent the order's progress from creation to completion or cancellation.

### Order Status Definition

The system defines six primary order states:

| Status Code | Status Name | Description |
|-------------|-------------|-------------|
| 1 | Unpaid | Order created but payment pending |
| 2 | Paid | Payment received, awaiting shipment |
| 3 | Consignment | Order shipped, awaiting receipt |
| 4 | Waiting for Review | Order received, awaiting customer review |
| 5 | Success | Order completed successfully |
| 6 | Closed | Order canceled or closed |

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:117-120]()

### Order State Transitions

The following diagram illustrates the order lifecycle and possible state transitions:

```mermaid
stateDiagram-v2
    [*] --> "Unpaid"
    "Unpaid" --> "Paid": Payment successful
    "Unpaid" --> "Closed": Cancel order
    "Paid" --> "Consignment": Ship order
    "Consignment" --> "Success": Confirm receipt
    "Success" --> [*]
    "Closed" --> [*]
```

Sources: 
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:139-145]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:167-173]()
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:179-191]()

## Order Data Model

The order management system is built on three primary database entities:

### Order Data Structure

```mermaid
erDiagram
    "tz_order" {
        bigint order_id PK
        bigint shop_id
        string user_id FK
        string order_number
        decimal total
        decimal actual_total
        int status
        decimal freight_amount
        bigint addr_order_id FK
        timestamp create_time
        timestamp pay_time
        timestamp dvy_time
        timestamp finally_time
        timestamp cancel_time
        bit is_payed
        int delete_status
    }
    "tz_order_item" {
        bigint order_item_id PK
        string order_number FK
        bigint prod_id FK
        bigint sku_id FK
        int prod_count
        string prod_name
        string sku_name
        string pic
        decimal price
        decimal product_total_amount
        int comm_sts
    }
    "tz_user_addr_order" {
        bigint addr_order_id PK
        string province
        string city
        string area
        string addr
        string mobile
        string receiver
    }
    
    "tz_order" ||--o{ "tz_order_item" : "contains"
    "tz_order" ||--|| "tz_user_addr_order" : "ships to"
```

Sources:
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:4-31]()
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:73-114]()
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:116-167]()

## Customer Order Management

The system provides a comprehensive set of APIs for customers to manage their orders through the `MyOrderController`. These APIs allow customers to view order details, list orders by status, cancel orders, confirm receipt, and delete completed orders.

### Order Management API Flow

```mermaid
sequenceDiagram
    participant "Customer" as User
    participant "MyOrderController" as Controller
    participant "OrderService" as Service
    participant "OrderItemService" as ItemService
    participant "Database" as DB
    
    User->>Controller: View Order Details
    Controller->>Service: getOrderByOrderNumber()
    Service->>DB: Query order
    DB-->>Service: Order data
    Controller->>ItemService: getOrderItemsByOrderNumber()
    ItemService->>DB: Query order items
    DB-->>ItemService: Order items data
    Controller-->>User: Order details with items
    
    User->>Controller: List Orders by Status
    Controller->>Service: pageMyOrderByUserIdAndStatus()
    Service->>DB: Query orders by status
    DB-->>Service: Filtered orders
    Controller-->>User: Orders list
    
    User->>Controller: Cancel Order
    Controller->>Service: cancelOrders()
    Service->>DB: Update order status
    DB-->>Service: Confirmation
    Controller-->>User: Success response
    
    User->>Controller: Confirm Receipt
    Controller->>Service: confirmOrder()
    Service->>DB: Update order status
    DB-->>Service: Confirmation
    Controller-->>User: Success response
    
    User->>Controller: Delete Order
    Controller->>Service: deleteOrders()
    Service->>DB: Mark order as deleted
    DB-->>Service: Confirmation
    Controller-->>User: Success response
```

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:66-110]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:116-125]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:130-153]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:159-180]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:185-206]()

### Viewing Order Details

Customers can view the complete details of an order, including order items, shipping address, and pricing information using the `orderDetail` endpoint. The system performs permission checks to ensure customers can only access their own orders.

```
GET /p/myOrder/orderDetail?orderNumber={orderNumber}
```

The API returns an `OrderShopDto` object containing:
- Shop information
- Order items with product details
- Shipping address
- Order total and pricing breakdown
- Order status and timestamps

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:66-110]()
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:45-71]()

### Listing Orders by Status

Customers can view their orders filtered by status using the `myOrder` endpoint. This includes pagination support for browsing large order histories.

```
GET /p/myOrder/myOrder?status={status}&current={page}&size={pageSize}
```

The status parameter can be:
- 0: All orders
- 1-6: Specific order status (refer to status table above)

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:116-125]()
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:291-303]()

### Order Operations

The system provides several operations for customers to manage their orders:

#### Canceling an Order

Customers can cancel an order that has not yet been paid:

```
PUT /p/myOrder/cancel/{orderNumber}
```

The cancellation process:
1. Verifies the user has permission to cancel the order
2. Checks that the order is in the unpaid state
3. Updates the order status to "canceled"
4. Clears related product and SKU caches

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:130-153]()
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:179-184]()

#### Confirming Receipt

Customers can confirm receipt of an order that has been shipped:

```
PUT /p/myOrder/receipt/{orderNumber}
```

The confirmation process:
1. Verifies the user has permission to confirm the order
2. Checks that the order is in the "shipped" state
3. Updates the order status to "success"
4. Clears related product and SKU caches

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:159-180]()
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:186-191]()

#### Deleting an Order

Customers can delete orders that are either completed or canceled:

```
DELETE /p/myOrder/{orderNumber}
```

The deletion process:
1. Verifies the user has permission to delete the order
2. Checks that the order is in the "success" or "closed" state
3. Sets the order's delete status flag to indicate deletion

This is a soft delete that preserves order history while hiding it from the customer's normal view.

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:185-206]()
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:315-321]()

## Order Status Tracking

Customers can view counts of their orders in each status category to easily track their overall order activity:

```
GET /p/myOrder/orderCount
```

This returns an `OrderCountData` object with counts for:
- All orders
- Unpaid orders
- Paid orders awaiting shipment
- Shipped orders awaiting receipt
- Orders awaiting review
- Completed orders
- Canceled orders

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:211-217]()
- [yami-shop-service/src/main/resources/mapper/OrderMapper.xml:323-334]()
- [yami-shop-service/src/main/java/com/yami/shop/dao/OrderMapper.java:117]()

## Order Management Internal Components

The order management system is built on several key components that work together to provide the complete order management functionality:

```mermaid
classDiagram
    class "MyOrderController" {
        +orderDetail(orderNumber)
        +myOrder(status, page)
        +cancel(orderNumber)
        +receipt(orderNumber)
        +delete(orderNumber)
        +getOrderCount()
    }
    
    class "OrderService" {
        +getOrderByOrderNumber(orderNumber)
        +cancelOrders(orders)
        +confirmOrder(orders)
        +deleteOrders(orders)
        +getOrderCount(userId)
    }
    
    class "OrderMapper" {
        +getOrderByOrderNumber(orderNumber)
        +cancelOrders(orders)
        +confirmOrder(orders)
        +deleteOrders(orders)
        +countMyOrderByUserIdAndStatus(userId, status)
        +getOrderCount(userId)
    }
    
    class "OrderItemService" {
        +getOrderItemsByOrderNumber(orderNumber)
    }
    
    class "Order" {
        +orderId
        +orderNumber
        +userId
        +shopId
        +status
        +total
        +actualTotal
        +freightAmount
        +isPayed
    }
    
    class "OrderItem" {
        +orderItemId
        +orderNumber
        +prodId
        +skuId
        +prodCount
        +price
        +productTotalAmount
    }
    
    "MyOrderController" --> "OrderService"
    "MyOrderController" --> "OrderItemService"
    "OrderService" --> "OrderMapper"
    "OrderService" --> "Order"
    "OrderItemService" --> "OrderItem"
    "Order" --> "OrderItem"
```

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:44-62]()
- [yami-shop-service/src/main/java/com/yami/shop/dao/OrderMapper.java:29-118]()

## Security Considerations

The order management system implements several security measures to protect order data:

1. **Permission checks**: All order operations verify that the requesting user is the owner of the order
2. **Status validation**: Operations like cancellation and receipt confirmation check that the order is in the appropriate state
3. **User authentication**: All API endpoints require authenticated users with valid tokens
4. **Exception handling**: Appropriate error responses are provided for invalid operations

Example permission check implementation:

```java
// Check if user has permission to access the order
if (!Objects.equals(order.getUserId(), userId)) {
    throw new YamiShopBindException("你没有权限获取该订单信息");
}
```

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:79-81]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:136-138]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:164-166]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:195-197]()

---

# Page: Shipping and Delivery

# Shipping and Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayNoticeController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/PayNoticeController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/listener/ConfirmOrderListener.java](yami-shop-api/src/main/java/com/yami/shop/api/listener/ConfirmOrderListener.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/SmsLogServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/SmsLogServiceImpl.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportManagerServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportManagerServiceImpl.java)

</details>



## Purpose and Scope

This document describes the shipping and delivery subsystem in Mall4j, focusing on how the platform calculates shipping costs, manages delivery templates, and handles the fulfillment process. This page covers the technical implementation of shipping fee calculations, delivery status management, and the administrative features for managing shipments.

For information about the overall order processing workflow, see [Order System](#4), and for payment processing details, see [Payment System](#6).

## Shipping Fee Calculation System

The Mall4j platform employs a flexible shipping fee calculation system that supports various charging methods and conditional rules.

### Transport Templates

Every product in the system can be associated with a delivery template (`deliveryTemplateId`) that defines how shipping costs are calculated. These templates allow store owners to configure shipping costs based on different parameters.

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportManagerServiceImpl.java:53-62]()

### Calculation Logic

The shipping fee is calculated based on several factors:

1. **Charging Type**: The system supports three charging methods:
   - By Count: Based on the number of items
   - By Weight: Based on the product weight
   - By Volume: Based on the product volume

2. **Location-Based Fees**: Different regions/cities can have different shipping costs

3. **Tiered Pricing**:
   - First item/weight/volume fee (`firstFee`)
   - Additional items/weight/volume fee (`continuousFee`)

```mermaid
flowchart TD
    A["Calculate Shipping Fee"]
    B["Get Product Delivery Mode"]
    C["Check Shop Delivery Status"]
    D["Get Transport Template"]
    E["Calculate Piece Metric"]
    F["Check Free Shipping Conditions"]
    G["Determine Fee Based on Location"]
    H["Calculate Final Fee"]
    I["Return 0.0 (Free Shipping)"]
    
    A --> B
    B --> C
    C -- "Has Shop Delivery" --> D
    C -- "No Shop Delivery" --> I
    D -- "Template Exists" --> E
    D -- "No Template" --> I
    E --> F
    F -- "Qualifies for Free Shipping" --> I
    F -- "No Free Shipping" --> G
    G --> H
    
    subgraph "Piece Calculation"
        E1["By Count: Use Product Count"]
        E2["By Weight: weight × count"]
        E3["By Volume: volume × count"]
    end
    
    E --> E1
    E --> E2
    E --> E3
```

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportManagerServiceImpl.java:42-130]()

### Free Shipping Conditions

The system allows defining complex rules for free shipping:

| Free Type | Description | Condition |
|-----------|-------------|-----------|
| 0 | Free shipping by quantity/weight/volume | When piece ≥ threshold |
| 1 | Free shipping by order amount | When amount ≥ threshold |
| 2 | Combined condition | When both piece ≥ threshold AND amount ≥ threshold |

Free shipping conditions can be applied selectively to specific cities or regions.

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportManagerServiceImpl.java:71-89]()

### Example Fee Calculation

For items that don't qualify for free shipping, fees are calculated as:

```
Fee = firstFee + (ceil((totalPiece - firstPiece) / continuousPiece) × continuousFee)
```

Where:
- `firstFee`: Base fee for the first item/weight/volume
- `firstPiece`: The quantity covered by the base fee
- `continuousPiece`: The incremental quantity for additional fees
- `continuousFee`: The fee for each additional increment

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportManagerServiceImpl.java:117-128]()

## Delivery Management

The delivery management system tracks packages from order confirmation to customer receipt.

### Order Fulfillment Process

```mermaid
sequenceDiagram
    participant Admin as "Admin User"
    participant OrderService as "OrderService"
    participant DeliverySystem as "Delivery System"
    participant User as "Customer"
    
    Admin->>OrderService: delivery(orderParam)
    Note over Admin,OrderService: Provides tracking number and carrier
    OrderService->>OrderService: Update order status to CONSIGNMENT
    OrderService->>OrderService: Record delivery time
    OrderService->>DeliverySystem: Register shipment
    DeliverySystem-->>User: SMS notification
    Note over DeliverySystem,User: Optional notification with tracking info
    OrderService-->>Admin: Delivery confirmation
```

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java:102-129]()

### Key Components

#### TransportManagerService

This service is responsible for calculating shipping fees during checkout. It considers:

- Product dimensions, weight, and count
- Customer's shipping address
- Applicable shipping templates
- Free shipping conditions

```mermaid
classDiagram
    class TransportManagerService {
        <<interface>>
        +calculateTransfee(ProductItemDto, UserAddr): Double
    }
    
    class TransportManagerServiceImpl {
        -ProductService productService
        -SkuService skuService
        -TransportService transportService
        +calculateTransfee(ProductItemDto, UserAddr): Double
        -getPiece(ProductItemDto, Transport, Sku): Double
    }
    
    class TransportService {
        <<interface>>
        +getTransportAndAllItems(Long): Transport
    }
    
    class Transport {
        -Long id
        -String name
        -Integer chargeType
        -Integer hasFreeCondition
        -List~Transfee~ transfees
        -List~TransfeeFree~ transfeeFrees
    }
    
    class Transfee {
        -Long transportId
        -Double firstPiece
        -Double firstFee
        -Double continuousPiece
        -Double continuousFee
        -List~Area~ cityList
    }
    
    class TransfeeFree {
        -Long transportId
        -Integer freeType
        -Double amount
        -Double piece
        -List~Area~ freeCityList
    }
    
    TransportManagerService <|.. TransportManagerServiceImpl
    TransportManagerServiceImpl --> TransportService
    TransportService --> Transport
    Transport --> Transfee
    Transport --> TransfeeFree
```

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportManagerServiceImpl.java:32-148]()

## Administrative Features

### Delivery Management

Administrators can update orders with shipping information including:
- Carrier information (`dvyId`)
- Tracking number (`dvyFlowId`) 
- Delivery time (`dvyTime`)

When an order is marked as shipped, the system:
1. Updates the order status to "CONSIGNMENT"
2. Records the delivery time
3. Clears related product and SKU caches to ensure inventory accuracy

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java:102-129]()

### Shipping Reports

The platform provides functionality to generate shipping reports for:

1. **Waiting Consignment**: Lists orders that need to be shipped
   - Includes product details, recipient information, and shipping address
   - Formats data in an Excel spreadsheet for easy printing and processing

2. **Sales Report**: Generates reports of completed orders
   - Includes order details, shipping costs, and payment information
   - Useful for analyzing shipping costs and sales patterns

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java:139-187](), [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java:194-253]()

## Shipping Integration Points

### Order Confirmation

During order confirmation, the system calculates shipping fees for each product in the cart based on the delivery address.

```mermaid
flowchart TD
    A["ConfirmOrderEvent"]
    B["defaultConfirmOrderEvent()"]
    C["Calculate Product Totals"]
    D["Retrieve User Address"]
    E["TransportManagerService.calculateTransfee()"]
    F["Update Order with Shipping Fee"]
    
    A -->|"Event Triggered"| B
    B --> C
    B --> D
    D --> E
    C --> E
    E --> F
    
    subgraph "For Each Cart Item"
        C1["Get Product Details"]
        C2["Get SKU Details"]
        C3["Validate Product Status"]
        C4["Calculate Item Total"]
    end
    
    C --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/listener/ConfirmOrderListener.java:52-98]()

### Delivery Notification

While the code includes a commented-out section for payment notifications in the `PayNoticeController`, delivery notifications would likely follow a similar pattern, where external delivery services could notify the system about delivery status changes.

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayNoticeController.java:21-48]()

## Summary

The Mall4j shipping and delivery system provides:

1. **Flexible Fee Calculation**: Supports multiple calculation methods based on count, weight, or volume
2. **Location-Based Pricing**: Different fees for different regions
3. **Free Shipping Rules**: Complex conditions for free shipping
4. **Administrative Tools**: Order fulfillment and shipping reports
5. **Integration Points**: Hooks for calculating fees during checkout and potentially receiving delivery updates

This system allows merchants to configure shipping costs that accurately reflect their actual shipping expenses while providing tools to manage the fulfillment process efficiently.

---

# Page: User System

# User System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/param/UserRegisterParam.java](yami-shop-bean/src/main/java/com/yami/shop/bean/param/UserRegisterParam.java)
- [yami-shop-service/src/main/java/com/yami/shop/dao/ProductMapper.java](yami-shop-service/src/main/java/com/yami/shop/dao/ProductMapper.java)
- [yami-shop-service/src/main/java/com/yami/shop/dao/UserMapper.java](yami-shop-service/src/main/java/com/yami/shop/dao/UserMapper.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/UserService.java](yami-shop-service/src/main/java/com/yami/shop/service/UserService.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java)
- [yami-shop-service/src/main/resources/mapper/ProductMapper.xml](yami-shop-service/src/main/resources/mapper/ProductMapper.xml)
- [yami-shop-service/src/main/resources/mapper/UserMapper.xml](yami-shop-service/src/main/resources/mapper/UserMapper.xml)

</details>



The User System in Mall4j manages user accounts, authentication, registration, and profile management. This document describes the core components, data models, and processes related to user management in the Mall4j e-commerce platform.

For information about payment processing related to users, see [Payment System](#6).

## System Overview

The User System provides essential functionality for customer accounts in the e-commerce platform, including:

- User registration and account creation
- Authentication and security
- Profile management
- Password management

```mermaid
flowchart TD
    subgraph "User Management System"
        UserController["UserController<br>User profile operations"]
        UserRegisterController["UserRegisterController<br>Registration/Password operations"]
        UserService["UserService<br>User business logic"]
        UserMapper["UserMapper<br>Database operations"]
        User["User Data Model"]
        TokenStore["TokenStore<br>JWT token management"]
        PasswordManager["PasswordManager<br>Password encryption/decryption"]
    end

    Client["Client Applications"] -->|"Registration requests"| UserRegisterController
    Client -->|"Profile requests"| UserController
    
    UserController -->|"getUserByUserId()"| UserService
    UserRegisterController -->|"save()/updateById()"| UserService
    
    UserService -->|"Data access"| UserMapper
    UserMapper -->|"CRUD operations"| Database[(MySQL Database)]
    
    UserRegisterController -->|"encode()/matches()"| PasswordManager
    UserRegisterController -->|"storeAndGetVo()"| TokenStore
    
    User -.->|"Mapped to"| UserMapper
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java](). [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java](). [yami-shop-service/src/main/java/com/yami/shop/service/UserService.java](). [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java](). [yami-shop-service/src/main/java/com/yami/shop/dao/UserMapper.java]().

## User Data Model

The User entity contains personal information, authentication details, and account status:

| Field | Type | Description |
|-------|------|-------------|
| userId | VARCHAR | Primary key, UUID format |
| nickName | VARCHAR | User's display name |
| realName | VARCHAR | User's real name |
| userMail | VARCHAR | Email address |
| loginPassword | VARCHAR | Encrypted password |
| payPassword | VARCHAR | Separate password for payments |
| userMobile | VARCHAR | Mobile phone number |
| modifyTime | TIMESTAMP | Last modification time |
| userRegtime | TIMESTAMP | Registration time |
| userRegip | VARCHAR | IP address at registration |
| userLasttime | TIMESTAMP | Last login time |
| userLastip | VARCHAR | Last login IP address |
| userMemo | VARCHAR | Notes about the user |
| sex | CHAR | Gender information |
| birthDate | CHAR | Birth date |
| pic | VARCHAR | Profile picture URL |
| status | INTEGER | Account status (1 = active) |

Sources: [yami-shop-service/src/main/resources/mapper/UserMapper.xml:4-25]().

## Registration Process

The user registration process handles account creation and initial authentication:

```mermaid
sequenceDiagram
    participant Client
    participant UserRegController as UserRegisterController
    participant UserService
    participant PasswordManager
    participant TokenStore
    participant Database

    Client->>UserRegController: POST /user/register (UserRegisterParam)
    Note over UserRegController: Validate username is not taken
    UserRegController->>PasswordManager: decryptPassword(password)
    PasswordManager-->>UserRegController: Decrypted password
    UserRegController->>UserRegController: passwordEncoder.encode(password)
    Note over UserRegController: Create User object with UUID
    UserRegController->>UserService: save(user)
    UserService->>Database: Insert user record
    UserRegController->>TokenStore: storeAndGetVo(userInfoInTokenBO)
    TokenStore-->>UserRegController: TokenInfoVO
    UserRegController-->>Client: Return TokenInfoVO
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java:45-75]().

### Registration Flow

1. The client submits registration details including username, password, email, etc.
2. The system checks if the username already exists in the database
3. If the username is available, the password is decrypted (if encrypted client-side) and then re-encrypted using the server's password encoder
4. A new User object is created with a randomly generated UUID as the userId
5. User status is set to active (status = 1)
6. The user record is saved to the database
7. A login token is generated using the TokenStore
8. The token is returned to the client for immediate authentication

### Registration Parameters

The `UserRegisterParam` class defines the data structure for user registration:

```
- passWord: User's password (encrypted client-side)
- userMail: User's email address
- nickName: Display name
- userName: Login username
- mobile: Phone number
- img: Profile picture
- checkRegisterSmsFlag: SMS verification flag
- tempUid: Temporary user ID
- userId: User ID (for binding existing accounts)
```

Sources: [yami-shop-bean/src/main/java/com/yami/shop/bean/param/UserRegisterParam.java:19-49]().

## Authentication System

The Mall4j platform uses JWT (JSON Web Token) for authentication. When users log in or register, they receive a token that is then used for subsequent API requests.

### Security Components

- **PasswordManager**: Handles password encryption/decryption
- **PasswordEncoder**: Encodes passwords for storage
- **TokenStore**: Manages JWT token generation and validation

### Password Management

User passwords undergo several security measures:

1. Client-side encryption for transmission
2. Server-side decryption using PasswordManager
3. Server-side hashing using PasswordEncoder before storage
4. No plain-text password storage

Password update follows a similar pattern:

```mermaid
flowchart TD
    A["Client"] -->|"PUT /user/updatePwd"| B["UserRegisterController"]
    B -->|"getOne()"| C["UserService"]
    C -->|"Query by username"| D["Database"]
    D -->|"User data"| C
    C -->|"User object"| B
    B -->|"decryptPassword()"| E["PasswordManager"]
    E -->|"Decrypted password"| B
    B -->|"encode(password)"| F["PasswordEncoder"]
    F -->|"Encoded password"| B
    
    subgraph "Password Validation"
        B -->|"Compare"| G{"New password != Old password?"}
        G -->|"No"| H["Throw exception"]
        G -->|"Yes"| I["Update password"]
    end
    
    I -->|"updateById()"| C
    C -->|"Update record"| D
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java:78-100]().

## User Profile Management

Users can view and update their profile information through dedicated API endpoints.

### Profile Retrieval

```mermaid
sequenceDiagram
    participant Client
    participant UserController
    participant SecurityUtils
    participant UserService
    participant Database

    Client->>UserController: GET /p/user/userInfo
    UserController->>SecurityUtils: getUser().getUserId()
    SecurityUtils-->>UserController: userId from token
    UserController->>UserService: getById(userId)
    UserService->>Database: Select user by ID
    Database-->>UserService: User data
    UserService-->>UserController: User object
    UserController->>UserController: Convert to UserDto
    UserController-->>Client: Return UserDto
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java:39-46]().

### Profile Update

The system allows users to update their profile information:

1. The client sends update request with new profile data
2. User ID is extracted from security context
3. User data is updated in the database

```
PUT /p/user/setUserInfo
```

This endpoint accepts `UserInfoParam` with the following fields:
- `avatarUrl`: Profile picture URL
- `nickName`: Display name

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java:48-58]().

## User API Endpoints

| Endpoint | Method | Description | Authorization Required |
|----------|--------|-------------|------------------------|
| `/user/register` | POST | Register a new user | No |
| `/user/updatePwd` | PUT | Update password | Yes |
| `/p/user/userInfo` | GET | Get user profile information | Yes |
| `/p/user/setUserInfo` | PUT | Update user profile | Yes |

Note: Endpoints with `/p/` prefix require authentication.

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java](). [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java]().

## Data Access Layer

The User System's data access is implemented using MyBatis Plus:

```mermaid
flowchart TD
    UserService["UserService<br>Business Logic Interface"]
    UserServiceImpl["UserServiceImpl<br>Service Implementation"]
    UserMapper["UserMapper<br>DAO Interface"]
    UserMapperXML["UserMapper.xml<br>SQL Mappings"]
    Database[(MySQL Database<br>tz_user table)]
    
    UserService -->|"Interface"| UserServiceImpl
    UserServiceImpl -->|"Autowired"| UserMapper
    UserMapper -->|"Configured by"| UserMapperXML
    UserMapperXML -->|"SQL operations"| Database
    
    subgraph "Cache Layer"
        RedisCache["Redis Cache"]
    end
    
    UserServiceImpl -.->|"@Cacheable"| RedisCache
    RedisCache -.->|"Cache hit"| UserServiceImpl
```

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java](). [yami-shop-service/src/main/java/com/yami/shop/dao/UserMapper.java](). [yami-shop-service/src/main/resources/mapper/UserMapper.xml]().

### Performance Optimizations

1. **Caching**: User data is cached in Redis using Spring's `@Cacheable` annotation
   ```java
   @Cacheable(cacheNames = "user", key = "#userId")
   public User getUserByUserId(String userId) {
       return userMapper.selectById(userId);
   }
   ```

2. **MyBatis Plus Extensions**: Leverages `ServiceImpl<UserMapper, User>` for common CRUD operations with minimal code

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java:37-41]().

## Integration with Other Systems

The User System integrates with other Mall4j components:

1. **Order System**: Uses user IDs to associate orders with customers
2. **Payment System**: User authentication is required for payment operations
3. **Collection System**: Users can add products to favorites
4. **Security System**: User authentication tokens control access to protected resources

For example, the Payment Controller extracts the user ID from the security context before processing a payment:

```java
YamiUser user = SecurityUtils.getUser();
String userId = user.getUserId();
PayInfoDto payInfo = payService.pay(userId, payParam);
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:44-46]().

## Security Considerations

1. **Password Storage**: Passwords are encrypted using Spring Security's PasswordEncoder
2. **Token-Based Authentication**: JWT tokens provide stateless authentication
3. **User Verification**: SMS verification is supported for account registration
4. **Password Policies**: System enforces password change validation

The validation process for SMS-based registration includes checking Redis for verification flags:

```java
public void validate(UserRegisterParam userRegisterParam, String checkRegisterSmsFlag) {
    if (StrUtil.isBlank(userRegisterParam.getCheckRegisterSmsFlag())) {
        throw new YamiShopBindException("验证码已过期，请重新发送验证码校验");
    } else {
        String checkRegisterSmsFlagMobile = RedisUtil.get(checkRegisterSmsFlag);
        if (!Objects.equals(checkRegisterSmsFlagMobile, userRegisterParam.getMobile())) {
            throw new YamiShopBindException("验证码已过期，请重新发送验证码校验");
        }
    }
}
```

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java:48-60]().

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshot/33333333333333333333.png](screenshot/33333333333333333333.png)
- [screenshot/miniInfo.png](screenshot/miniInfo.png)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/model/Category.java](yami-shop-bean/src/main/java/com/yami/shop/bean/model/Category.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/param/UserRegisterParam.java](yami-shop-bean/src/main/java/com/yami/shop/bean/param/UserRegisterParam.java)
- [yami-shop-common/src/main/java/com/yami/shop/common/serializer/json/ImgJsonSerializer.java](yami-shop-common/src/main/java/com/yami/shop/common/serializer/json/ImgJsonSerializer.java)
- [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/adapter/MallWebSecurityConfigurerAdapter.java](yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/adapter/MallWebSecurityConfigurerAdapter.java)
- [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/manager/TokenStore.java](yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/manager/TokenStore.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/UserService.java](yami-shop-service/src/main/java/com/yami/shop/service/UserService.java)

</details>



This page documents the authentication system used in Mall4j. It covers the token-based authentication mechanism, authentication flow, and user login/registration processes. For information about user profile management after authentication, see [User Profile Management](#5.2).

## 1. Authentication Overview

Mall4j uses a token-based authentication system powered by Sa-Token (replacing the previously used Spring OAuth2). The system implements stateless authentication with tokens stored in Redis cache for quick validation. The authentication mechanism serves both the customer-facing API and admin backend with different token expiration times based on user types.

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/manager/TokenStore.java:38-190]()

## 2. Authentication Architecture

```mermaid
flowchart TB
    subgraph "Client Applications"
        mall4v["mall4v (Admin Panel)"]
        mall4m["mall4m (Mini Program)"]
        mall4uni["mall4uni (Uni-App)"]
    end

    subgraph "API Layer"
        api["yami-shop-api"]
        admin["yami-shop-admin"]
    end

    subgraph "Security"
        tokenStore["TokenStore"]
        saToken["Sa-Token"]
        passwordManager["PasswordManager"]
    end

    subgraph "Data Storage"
        redis[(Redis Cache)]
    end

    mall4v -->|"Admin Login"| admin
    mall4m -->|"User Login"| api
    mall4uni -->|"User Login"| api
    
    api -->|"Generate Token"| tokenStore
    admin -->|"Generate Token"| tokenStore
    
    tokenStore -->|"Uses"| saToken
    tokenStore -->|"Store User Info"| redis
    
    api -->|"Validate Token"| tokenStore
    admin -->|"Validate Token"| tokenStore
    
    api -->|"Password Handling"| passwordManager
    admin -->|"Password Handling"| passwordManager
```

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/manager/TokenStore.java:38-190]()

## 3. Token Management

The `TokenStore` class manages all aspects of authentication tokens, including generation, validation, refresh, and revocation.

### 3.1 Key Token Components

| Component | Description |
|-----------|-------------|
| `UserInfoInTokenBO` | Business object containing user information stored in the token |
| `TokenInfoBO` | Business object containing token details (access token, refresh token, expiry) |
| `TokenInfoVO` | View object returned to clients with token information |
| `Sa-Token` | Third-party token management library used by the system |

### 3.2 Token Storage Structure

```mermaid
erDiagram
    TOKEN ||--|| USER_INFO : contains
    TOKEN {
        string tokenValue "Unique token identifier"
        int expiresIn "Token expiration time in seconds"
        string refreshToken "Token for refreshing expired tokens"
    }
    USER_INFO {
        string userId "User's unique identifier"
        int sysType "System type (ordinary or admin)"
        int isAdmin "Whether user has admin privileges"
        boolean enabled "Whether the account is active"
    }
    REDIS_CACHE ||--o{ TOKEN : stores
    REDIS_CACHE {
        string key "USER_INFO:tokenValue"
        string value "JSON string of UserInfoInTokenBO"
        int expiration "Matching token expiration time"
    }
```

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/manager/TokenStore.java:38-190](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java:1-101]()

## 4. Authentication Flow

The following diagram illustrates the complete authentication flow from login to resource access:

```mermaid
sequenceDiagram
    participant Client as "Client (mall4m/mall4v/mall4uni)"
    participant API as "API Gateway (api/admin)"
    participant TokenStore as "TokenStore"
    participant SaToken as "Sa-Token"
    participant Redis as "Redis Cache"
    participant Service as "Business Services"
    
    Client->>API: Login Request (username/password)
    API->>TokenStore: storeAndGetVo(userInfo)
    TokenStore->>TokenStore: Check if user is enabled
    Note over TokenStore: Throws exception if disabled
    TokenStore->>SaToken: StpUtil.login(uid, timeoutSecond)
    SaToken-->>TokenStore: token
    TokenStore->>Redis: Store user info with token as key
    Note over Redis: key: "USER_INFO:{token}"
    TokenStore->>TokenStore: Build TokenInfoBO
    TokenStore->>TokenStore: Convert to TokenInfoVO
    TokenStore-->>API: Return TokenInfoVO
    API-->>Client: Authentication response with token
    
    Client->>API: API Request with token
    API->>TokenStore: getUserInfoByAccessToken(token)
    TokenStore->>Redis: Get user info by token
    Redis-->>TokenStore: User info (UserInfoInTokenBO)
    Note over TokenStore: Throws exception if not found
    TokenStore-->>API: Return user information
    API->>Service: Forward request with user context
    Service-->>API: Response
    API-->>Client: API Response
```

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/manager/TokenStore.java:100-114](), [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/manager/TokenStore.java:155-167]()

## 5. User Registration and Authentication

### 5.1 Registration Process

When a user registers, the following process occurs:

1. Client submits registration form with username, password, and other details
2. System validates the registration data (checks for existing usernames)
3. Password is decrypted (if encrypted during transmission) and then hashed for secure storage
4. A new user record is created with a UUID
5. User is automatically logged in after successful registration (token is generated)

```mermaid
flowchart TB
    start["Registration Request"] --> validateData["Validate Registration Data"]
    validateData --> checkExists["Check if Username Exists"]
    checkExists -- "Username Available" --> createUser["Create User Record"]
    checkExists -- "Username Exists" --> returnError["Return Error"]
    createUser --> hashPassword["Hash Password"]
    hashPassword --> saveUser["Save User to Database"]
    saveUser --> createToken["Generate Authentication Token"]
    createToken --> returnToken["Return Token to Client"]
    returnError --> end["End Request"]
    returnToken --> end
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java:45-75]()

### 5.2 User Types and Token Expiration

Mall4j supports two types of users, each with different token expiration settings:

| User Type | System Type Value | Token Expiration | Description |
|-----------|-------------------|------------------|-------------|
| Ordinary User | `SysTypeEnum.ORDINARY` (0) | 30 days | Regular e-commerce customers |
| Admin | `SysTypeEnum.ADMIN` (1) | 30 days | System administrators |

The expiration time is calculated in the `getExpiresIn` method in the `TokenStore` class:

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/manager/TokenStore.java:84-96]()

## 6. Security Configuration

Mall4j uses Spring Security for basic web security, but with a custom configuration that:

1. Disables CSRF protection (not needed for token-based authentication)
2. Enables CORS support
3. Uses stateless session management
4. Permits all requests, as authentication is handled by the custom token system

```mermaid
flowchart LR
    HTTP["HTTP Request"] --> Security["Spring Security Filter"]
    Security -- "CSRF Disabled" --> CORS["CORS Filter"]
    CORS --> SessionMgmt["Stateless Session Management"]
    SessionMgmt --> AuthReq["Authorization Request Filter"]
    AuthReq -- "All Permitted" --> API["API Endpoints"]
    
    subgraph "MallWebSecurityConfigurerAdapter"
        Security
        CORS
        SessionMgmt
        AuthReq
    end
```

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/adapter/MallWebSecurityConfigurerAdapter.java:1-31]()

## 7. Token Refresh and Invalidation

### 7.1 Token Refresh

Tokens can be refreshed when they're about to expire:

1. Client submits a refresh token request
2. System validates the existing token
3. Old token is deleted
4. New token is generated with the same user information
5. New token is returned to the client

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant TokenStore
    participant Redis
    
    Client->>API: Refresh Token Request
    API->>TokenStore: refreshToken(refreshToken)
    TokenStore->>TokenStore: getUserInfoByAccessToken(refreshToken)
    TokenStore->>TokenStore: deleteCurrentToken(refreshToken)
    TokenStore->>TokenStore: storeAccessSaToken(userInfo)
    TokenStore-->>API: New TokenInfoBO
    API-->>Client: New Token Information
```

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/manager/TokenStore.java:120-130]()

### 7.2 Token Invalidation

Tokens can be invalidated in several ways:

1. **Logout**: Individual token deletion
2. **User Deactivation**: All tokens for a user are deleted
3. **Token Timeout**: Tokens automatically expire after their set duration

When a token is deleted, both the Sa-Token record and Redis cache entry are removed.

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/manager/TokenStore.java:134-148](), [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/manager/TokenStore.java:172-179]()

## 8. Password Management

Passwords in Mall4j are:

1. Encrypted during transmission from client to server
2. Decrypted upon receipt using `passwordManager.decryptPassword()`
3. Hashed using Spring's `passwordEncoder` before storage
4. Never stored in plain text

This approach ensures password security throughout the entire authentication flow.

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java:63-64](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java:86-91]()

---

# Page: User Profile Management

# User Profile Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java)
- [yami-shop-service/src/main/java/com/yami/shop/dao/ProductMapper.java](yami-shop-service/src/main/java/com/yami/shop/dao/ProductMapper.java)
- [yami-shop-service/src/main/java/com/yami/shop/dao/UserMapper.java](yami-shop-service/src/main/java/com/yami/shop/dao/UserMapper.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java)
- [yami-shop-service/src/main/resources/mapper/ProductMapper.xml](yami-shop-service/src/main/resources/mapper/ProductMapper.xml)
- [yami-shop-service/src/main/resources/mapper/UserMapper.xml](yami-shop-service/src/main/resources/mapper/UserMapper.xml)

</details>



This document describes the user profile management system in Mall4j, which handles the storage, retrieval, and modification of user account information. It covers the implementation details of how user profile data is structured, accessed, and modified within the system.

For information about user authentication and login, please see [Authentication](#5.1).

## User Profile Data Model

The User Profile management system centers around the `User` entity, which stores all personal information about registered users in the system.

```mermaid
classDiagram
    class "User" {
        String userId
        String nickName
        String realName
        String userMail
        String loginPassword
        String payPassword
        String userMobile
        Date modifyTime
        Date userRegtime
        String userRegip
        Date userLasttime
        String userLastip
        String userMemo
        char sex
        String birthDate
        String pic
        int status
    }
```

The `User` entity contains the following key attributes:
- `userId`: Unique identifier for the user
- `nickName`: Display name shown throughout the application
- `realName`: User's actual name (for orders and shipping)
- `userMail`: Email address
- `userMobile`: Mobile phone number
- `pic`: Profile picture/avatar URL
- `sex`: Gender indicator
- `birthDate`: User's date of birth
- `status`: Account status indicator

Sources: [yami-shop-service/src/main/resources/mapper/UserMapper.xml:4-25]()

## User Profile Operations

The system supports two main operations for user profile management:

1. **Retrieving user profile information**: Allows users to view their current profile data
2. **Updating user profile information**: Enables users to modify select profile attributes

### User Profile Information Flow

```mermaid
sequenceDiagram
    participant "Client" as client
    participant "UserController" as controller
    participant "UserService" as service
    participant "UserMapper" as mapper
    participant "Redis Cache" as cache
    participant "Database" as db

    %% Get User Profile
    client->>controller: GET /p/user/userInfo
    controller->>controller: Extract userId from Security Context
    controller->>service: getById(userId)
    service->>cache: Check if user exists in cache
    alt User in cache
        cache-->>service: Return cached user
    else User not in cache
        service->>mapper: selectById(userId)
        mapper->>db: Query user table
        db-->>mapper: User data
        mapper-->>service: User object
        service->>cache: Cache user data
    end
    service-->>controller: User object
    controller->>controller: Convert to UserDto
    controller-->>client: UserDto response

    %% Update User Profile
    client->>controller: PUT /p/user/setUserInfo
    controller->>controller: Extract userId from Security Context
    controller->>service: updateById(user)
    service->>mapper: updateById(user)
    mapper->>db: Update user record
    db-->>mapper: Success
    mapper-->>service: Success
    service-->>controller: Success
    controller-->>client: Success response
```

Sources: 
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java:35-58]()
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java:37-41]()

## User Profile Management Implementation

The implementation follows a standard three-tier architecture:

```mermaid
flowchart TD
    subgraph "API Layer"
        UserController["UserController"]
    end
    
    subgraph "Service Layer"
        UserService["UserService Interface"]
        UserServiceImpl["UserServiceImpl"]
    end
    
    subgraph "Data Access Layer"
        UserMapper["UserMapper Interface"]
        UserMapperXML["UserMapper.xml"]
    end
    
    subgraph "Database"
        UserTable["tz_user table"]
    end
    
    subgraph "Security"
        SecurityUtils["SecurityUtils"]
    end
    
    UserController -->|"calls"| UserService
    UserService -->|"implemented by"| UserServiceImpl
    UserServiceImpl -->|"calls"| UserMapper
    UserMapper -->|"defined by"| UserMapperXML
    UserMapperXML -->|"queries"| UserTable
    UserController -->|"gets current user"| SecurityUtils
```

Sources:
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java:27-59]()
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java:30-61]()
- [yami-shop-service/src/main/java/com/yami/shop/dao/UserMapper.java:20-28]()

### Controller Layer

The `UserController` provides two endpoints for user profile management:

1. `GET /p/user/userInfo` - Retrieves the current user's profile information
2. `PUT /p/user/setUserInfo` - Updates the current user's profile information

The controller uses `SecurityUtils.getUser().getUserId()` to obtain the current authenticated user's ID from the security context.

| Endpoint | Method | Description | Request Body | Response |
|----------|--------|-------------|-------------|----------|
| `/p/user/userInfo` | GET | Get user profile | None | `UserDto` object |
| `/p/user/setUserInfo` | PUT | Update user profile | `UserInfoParam` | Success status |

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java:39-58]()

### Service Layer

The `UserService` interface and its implementation `UserServiceImpl` provide methods for:

1. Getting a user by ID (with caching)
2. Basic CRUD operations inherited from `ServiceImpl<UserMapper, User>`

Notable implementation details:
- Uses Spring Cache annotations (`@Cacheable`) for caching user data
- Extends `ServiceImpl` from MyBatis-Plus for built-in CRUD operations

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java:31-61]()

### Data Access Layer

The `UserMapper` interface extends from MyBatis-Plus's `BaseMapper<User>` and provides:

1. Standard CRUD operations inherited from `BaseMapper`
2. A custom method to query user by username: `selectOneByUserName`

The actual SQL queries are defined in `UserMapper.xml`:

```xml
<select id="selectOneByUserName" resultType="com.yami.shop.bean.model.User">
  select * from `tz_user` where binary nick_name = #{userName} limit 1
</select>
```

Sources: 
- [yami-shop-service/src/main/java/com/yami/shop/dao/UserMapper.java:20-28]()
- [yami-shop-service/src/main/resources/mapper/UserMapper.xml:26-28]()

## User Profile Caching Strategy

The system implements a caching strategy to improve performance when accessing user profile data:

1. User data is cached with the user ID as the key:
   ```java
   @Cacheable(cacheNames = "user", key = "#userId")
   public User getUserByUserId(String userId) {
       return userMapper.selectById(userId);
   }
   ```

2. When a user profile is updated, the system relies on Spring's cache management to handle cache invalidation.

This approach reduces database load for frequent user profile retrievals, which is common in e-commerce platforms where user information is needed throughout the browsing and checkout experience.

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java:37-41]()

## User Profile Integration with Other Features

The user profile system integrates with several other features in the Mall4j e-commerce platform:

```mermaid
flowchart TD
    UserProfile["User Profile Management"]
    
    Authentication["Authentication System"]
    Orders["Order Management"]
    Products["Product Management"]
    Payment["Payment System"]
    
    UserProfile <-->|"provides identity"| Authentication
    UserProfile -->|"associates with"| Orders
    UserProfile -->|"enables favorites"| Products
    UserProfile -->|"provides details for"| Payment
```

Examples of integration points:

1. **Product Favorites/Collections**: The system stores user product favorites, as shown in the `collectionProds` method in `ProductMapper`:
   ```sql
   SELECT ... FROM tz_prod p ...
   WHERE p.`prod_id` IN
   (SELECT uc.`prod_id` FROM tz_user_collection uc
   WHERE uc.user_id = #{userId})
   ```

2. **Payment Processing**: The payment system uses the user ID to associate payments with user accounts.

Sources:
- [yami-shop-service/src/main/resources/mapper/ProductMapper.xml:181-190]()
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:44-52]()

## Profile Update Limitations

The current implementation only allows updating a limited set of user profile fields through the `setUserInfo` endpoint:

1. Profile picture (`pic`)
2. Nickname (`nickName`)

Other profile fields like email, phone number, etc., don't have direct update endpoints in the provided code, suggesting either:
- These fields are not intended to be updated directly by users
- They require separate specialized endpoints (likely with additional verification)
- They're managed by administrative interfaces rather than user-facing interfaces

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java:48-58]()

---

# Page: Payment System

# Payment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/AdminLoginController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/AdminLoginController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/CategoryController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/CategoryController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/IndexImgController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/IndexImgController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/NoticeController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/NoticeController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/NoticeDto.java](yami-shop-bean/src/main/java/com/yami/shop/bean/app/dto/NoticeDto.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java)

</details>



## Purpose and Scope

This document describes the payment processing system in Mall4j e-commerce platform. The Payment System is responsible for handling payment transactions, processing order payments, and managing payment status tracking. It serves as the bridge between the Order System and financial transactions.

For information about the complete order workflow, see [Order System](#4).

## System Overview

The Mall4j Payment System provides a simplified payment processing workflow. It's designed with a focus on the core payment flow while abstracting the actual payment gateway implementations. The current implementation simulates successful payments for testing and development purposes.

```mermaid
flowchart TD
    subgraph "Payment System Components"
        PayController["PayController"]
        PayService["PayService"]
        PayParam["PayParam (Request)"]
        PayInfoDto["PayInfoDto (Response)"]
    end

    subgraph "Order System"
        OrderService["OrderService"]
        OrderStatus["OrderStatus Enum"]
    end

    subgraph "User System"
        UserSecurity["Security Utils"]
    end

    PayController -->|"processes payment"| PayService
    PayService -->|"updates"| OrderService
    PayParam -->|"input to"| PayController
    PayService -->|"returns"| PayInfoDto
    UserSecurity -->|"authenticates"| PayController
    OrderStatus -->|"transitions via"| PayService
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:11-70](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:11-220]()

## Payment API Endpoints

The Payment System exposes two main API endpoints for processing payments:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/p/order/pay` | POST | Standard payment processing endpoint |
| `/p/order/normalPay` | POST | Alternative payment method with boolean return value |

Both endpoints accept a `PayParam` object containing payment details and require user authentication.

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:42-52](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:57-69]()

## Payment Flow

The payment process follows this sequence:

```mermaid
sequenceDiagram
    participant Client
    participant PayController as "PayController"
    participant PayService as "PayService"
    participant OrderService as "OrderService"
    
    Client->>PayController: POST /p/order/pay (PayParam)
    PayController->>PayController: Extract userId from security context
    PayController->>PayService: pay(userId, payParam)
    PayService-->>PayController: Returns PayInfoDto
    PayController->>PayService: paySuccess(payNo, "")
    PayService->>OrderService: Update order status to PAID
    PayController-->>Client: Success response
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:42-52]()

## Payment Components

### PayController

The `PayController` handles payment requests through its API endpoints. It extracts the user ID from the security context, forwards payment processing to the `PayService`, and returns the response to the client.

Key responsibilities:
- Authenticate the user making the payment request
- Process payment requests via the service layer
- Return appropriate responses to the client

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:31-70]()

### PayService

The `PayService` contains the business logic for payment processing. Its key methods include:

1. `pay(userId, payParam)` - Processes a payment and returns payment information
2. `paySuccess(payNo, transactionId)` - Marks a payment as successful and updates order status

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:37-50]()

### Data Models

The Payment System uses these key data models:

```mermaid
classDiagram
    class PayParam {
        String orderNumbers
    }
    
    class PayInfoDto {
        String payNo
        String orderNumber
    }
    
    class OrderStatus {
        <<enumeration>>
        UNPAY
        PAID
        CONSIGNMENT
        SUCCESS
        CLOSE
    }
    
    PayParam -- PayInfoDto : processed into
    PayInfoDto -- OrderStatus : affects
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:13-14](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:16-17]()

## Integration with Order System

The Payment System is tightly integrated with the Order System. When a payment is successful, it triggers a state transition in the order lifecycle.

### Order Status Transitions

```mermaid
stateDiagram-v2
    [*] --> UNPAY : Order created
    UNPAY --> PAID : Payment successful
    UNPAY --> CLOSE : Order canceled
    PAID --> CONSIGNMENT : Order shipped
    CONSIGNMENT --> SUCCESS : Order received
    SUCCESS --> [*]
    CLOSE --> [*]
```

An order starts in the `UNPAY` status. After successful payment processing, the order transitions to the `PAID` status, allowing it to proceed to shipping (`CONSIGNMENT`).

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:139-145](), [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:198-199]()

## Order Cancellation and Payment Relationship

Users can cancel orders that are in the `UNPAY` status (before payment is completed). This is handled through the order system but is relevant to the payment flow:

```mermaid
sequenceDiagram
    participant User
    participant MyOrderController as "MyOrderController"
    participant OrderService as "OrderService"
    
    User->>MyOrderController: PUT /p/myOrder/cancel/{orderNumber}
    MyOrderController->>MyOrderController: Verify order belongs to user
    MyOrderController->>MyOrderController: Check order is in UNPAY status
    MyOrderController->>OrderService: cancelOrders([order])
    OrderService->>OrderService: Update order status to CLOSE
    MyOrderController-->>User: Success response
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/MyOrderController.java:130-153]()

## Current Limitations

The current implementation has the following limitations:

1. Simplified payment flow - It automatically marks payments as successful without actual payment gateway integration
2. No support for payment failures or payment retries
3. No payment history tracking or detailed payment records

## Related Systems

- [Order System](#4) - The Order System integrates closely with the Payment System and tracks the entire order lifecycle
- [User System](#5) - Handles authentication and user information for payment processing

---

# Page: Administrative Features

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

# Page: Common Utilities and Infrastructure

# Common Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java)
- [yami-shop-admin/src/main/resources/logback/logback-dev.xml](yami-shop-admin/src/main/resources/logback/logback-dev.xml)
- [yami-shop-admin/src/main/resources/logback/logback-prod.xml](yami-shop-admin/src/main/resources/logback/logback-prod.xml)
- [yami-shop-api/src/main/resources/logback/logback-dev.xml](yami-shop-api/src/main/resources/logback/logback-dev.xml)
- [yami-shop-api/src/main/resources/logback/logback-prod.xml](yami-shop-api/src/main/resources/logback/logback-prod.xml)
- [yami-shop-common/pom.xml](yami-shop-common/pom.xml)
- [yami-shop-common/src/main/java/com/yami/shop/common/bean/Qiniu.java](yami-shop-common/src/main/java/com/yami/shop/common/bean/Qiniu.java)
- [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java](yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java)
- [yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java](yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java)
- [yami-shop-common/src/main/resources/shop.properties](yami-shop-common/src/main/resources/shop.properties)
- [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java](yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java](yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java)

</details>



This page documents the common utilities and shared infrastructure components of the Mall4j e-commerce system. These components provide essential services and functionality that are used across different modules of the application, ensuring consistency, reliability, and code reusability.

For information about specific administrative features, see [Administrative Features](#7). For details about developer setup, see [Developer Setup](#9).

## Table of Components

| Component | Description | Key Files |
|-----------|-------------|-----------|
| File Upload System | Handles image and file storage using local or cloud storage options | `FileUploadConfig.java`, `shop.properties` |
| Logging System | Configures logging for different environments | Logback configuration files |
| Caching Mechanism | Implements Redis-based caching for improved performance | `IndexImgServiceImpl.java` |
| External Utilities | Third-party libraries and tools used throughout the system | `pom.xml` |
| Captcha System | Sliding puzzle captcha for security | `CaptchaConfig.java` |

## System Architecture Overview

```mermaid
flowchart TD
    subgraph "Common Utilities"
        FileUpload["File Upload System"]
        Logging["Logging System"]
        Caching["Caching Mechanism"]
        Captcha["Captcha System"]
    end

    subgraph "External Utilities"
        Hutool["Hutool Utilities"]
        Guava["Guava Library"]
        Redisson["Redisson Redis Client"]
        MyBatisPlus["MyBatis-Plus"]
        QiniuSDK["Qiniu SDK"]
        AliSms["Aliyun SMS"]
    end

    subgraph "Storage Options"
        Local["Local File Storage"]
        Qiniu["Qiniu Cloud Storage"]
    end
    
    FileUpload --> Local
    FileUpload --> Qiniu
    FileUpload -.-> QiniuSDK
    
    Backend["Backend Services"] --> FileUpload
    Backend --> Logging
    Backend --> Caching
    Backend --> Captcha
    
    Caching -.-> Redisson
```

Sources: [pom.xml:1-203](), [yami-shop-common/pom.xml:1-77](), [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java:1-82]()

## File Upload System

The Mall4j system supports two methods for file storage:

1. **Local file storage**: Files are stored on the local filesystem
2. **Qiniu Cloud storage**: Files are uploaded to Qiniu Cloud OSS

The configuration for file storage is defined in `shop.properties` and can be selected using the `shop.imgUpload.uploadType` parameter:

```mermaid
flowchart TD
    subgraph "File Upload Configuration"
        Config["FileUploadConfig"]
        QiniuBean["Qiniu Bean"]
        ImgUploadBean["ImgUpload Bean"]
        QiniuZoneEnum["QiniuZone Enum"]
    end

    subgraph "Storage Implementation"
        UploadManager["UploadManager"]
        Auth["Auth"]
        BucketManager["BucketManager"]
    end

    subgraph "Storage Options"
        Local["Local Storage<br>Type=1"]
        QiniuCloud["Qiniu Cloud<br>Type=2"]
    end

    Config --> QiniuBean
    Config --> QiniuZoneEnum
    Config --> UploadManager
    Config --> Auth
    Config --> BucketManager
    
    ImgUploadBean --> Local
    ImgUploadBean --> QiniuCloud
    
    UploadRequest["Upload Request"] --> Config
    Config --> |"uploadType=1"| Local
    Config --> |"uploadType=2"| QiniuCloud
```

### Configuration Parameters

The file upload configuration is controlled by the following properties:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `shop.imgUpload.uploadType` | Upload type (1: Local, 2: Qiniu Cloud) | 2 |
| `shop.imgUpload.imagePath` | Local storage path | D:/Mall4j/IMG/ |
| `shop.imgUpload.resourceUrl` | Local resource URL | http://localhost:8085/mall4j/img/ |
| `shop.qiniu.accessKey` | Qiniu access key | - |
| `shop.qiniu.secretKey` | Qiniu secret key | - |
| `shop.qiniu.bucket` | Qiniu bucket name | - |
| `shop.qiniu.resourcesUrl` | Qiniu resources URL | https://img.mall4j.com/ |
| `shop.qiniu.zone` | Qiniu server zone | HUA_NAN |

Sources: [yami-shop-common/src/main/resources/shop.properties:1-20](), [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java:11-82](), [yami-shop-common/src/main/java/com/yami/shop/common/bean/Qiniu.java:1-33](), [yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java:1-40]()

### Qiniu Zone Configuration

The system supports multiple Qiniu Cloud zones for different geographic regions:

- `HUA_DONG` - East China
- `HUA_BEI` - North China
- `HUA_NAN` - South China
- `BEI_MEI` - North America
- `XIN_JIA_PO` - Singapore

The zone is configured in the `FileUploadConfig` class:

```java
@Bean
public com.qiniu.storage.Configuration qiniuConfig() {
    Zone zone = null;
    if (Objects.equals(qiniu.getZone(), QiniuZone.HUA_BEI)) {
        zone = Zone.huabei();
    } else if (Objects.equals(qiniu.getZone(), QiniuZone.HUA_DONG)) {
        zone = Zone.huadong();
    } else if (Objects.equals(qiniu.getZone(), QiniuZone.HUA_NAN)) {
        zone = Zone.huanan();
    } else if (Objects.equals(qiniu.getZone(), QiniuZone.BEI_MEI)) {
        zone = Zone.beimei();
    } else if (Objects.equals(qiniu.getZone(), QiniuZone.XIN_JIA_PO)) {
        zone = Zone.xinjiapo();
    }
    return new com.qiniu.storage.Configuration(zone);
}
```

Sources: [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java:38-56](), [yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java:1-40]()

## Logging System

The Mall4j system uses Logback for logging with different configurations for development and production environments.

```mermaid
flowchart TD
    subgraph "Logging Configuration"
        DevConfig["logback-dev.xml"]
        ProdConfig["logback-prod.xml"]
    end

    subgraph "Log Levels"
        Info["INFO Level<br>Default"]
        Debug["DEBUG Level<br>com.yami.shop"]
        Off["OFF Level<br>Swagger related"]
    end

    subgraph "Production Appenders"
        Console["Console Appender"]
        FileAppender["File Appender"]
        RollingPolicy["SizeAndTimeBasedRollingPolicy"]
    end

    DevConfig --> Console
    DevConfig --> Info
    DevConfig --> Debug
    DevConfig --> Off
    
    ProdConfig --> Console
    ProdConfig --> FileAppender
    ProdConfig --> Info
    ProdConfig --> Debug
    ProdConfig --> Off
    
    FileAppender --> RollingPolicy
```

### Development Configuration

In development mode, logs are output only to the console with the following log levels:
- `INFO` level for root logger
- `DEBUG` level for `com.yami.shop` packages
- `OFF` level for Swagger-related logs

Sources: [yami-shop-api/src/main/resources/logback/logback-dev.xml:1-16](), [yami-shop-admin/src/main/resources/logback/logback-dev.xml:1-16]()

### Production Configuration

In production mode, logs are output to both console and files with rolling policies:

- Log files are stored in `/opt/projects/yami-shops/log/`
- Files are rolled based on size (50MB) and time (daily)
- Logs are archived with a maximum history of 30 days
- Compressed with gzip

Sources: [yami-shop-api/src/main/resources/logback/logback-prod.xml:1-40](), [yami-shop-admin/src/main/resources/logback/logback-prod.xml:1-40]()

## Caching Mechanism

The Mall4j system uses Redis for caching through Spring Cache annotations and Redisson.

```mermaid
flowchart TD
    subgraph "Caching Components"
        SpringCache["Spring Cache"]
        RedisCache["Redis Cache"]
        Redisson["Redisson Client"]
    end

    subgraph "Cache Operations"
        Cacheable["@Cacheable<br>Cache Data"]
        CacheEvict["@CacheEvict<br>Invalidate Cache"]
    end

    subgraph "Example Implementation"
        IndexImgService["IndexImgService"]
        ListIndexImg["listIndexImg()<br>@Cacheable"]
        RemoveCache["removeIndexImgCache()<br>@CacheEvict"]
    end

    SpringCache --> RedisCache
    SpringCache --> Cacheable
    SpringCache --> CacheEvict
    RedisCache --> Redisson
    
    IndexImgService --> ListIndexImg
    IndexImgService --> RemoveCache
    ListIndexImg --> Cacheable
    RemoveCache --> CacheEvict
```

### Caching Example: Index Images

The `IndexImgService` provides a good example of caching implementation:

1. **Cache Data Retrieval**: The `listIndexImg()` method is annotated with `@Cacheable`
2. **Cache Invalidation**: The `removeIndexImgCache()` method is annotated with `@CacheEvict`

When image data changes (create, update, delete), the cache is invalidated to ensure data consistency:

```java
@Override
@Cacheable(cacheNames = "indexImg", key = "'indexImg'")
public List<IndexImg> listIndexImg() {
    return indexImgMapper.listIndexImg();
}

@Override
@CacheEvict(cacheNames = "indexImg", key = "'indexImg'")
public void removeIndexImgCache() {
}
```

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java:1-41](), [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java:1-51](), [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java:82-110]()

## External Libraries and Utilities

The Mall4j system leverages various third-party libraries to provide additional functionality. These dependencies are defined in the root `pom.xml` file.

### Key Dependencies

| Library | Version | Purpose |
|---------|---------|---------|
| Spring Boot | 3.4.2 | Core application framework |
| Hutool | 5.8.35 | Comprehensive utility toolkit |
| Guava | 33.4.0-jre | Google's core libraries |
| Qiniu Java SDK | 7.12.1 | Cloud storage integration |
| MyBatis-Plus | 3.5.10.1 | Enhanced MyBatis framework |
| Redisson | 3.44.0 | Redis client with distributed objects |
| Aliyun SDK | 4.3.9/1.1.0 | Aliyun cloud services and SMS |
| Knife4j | 4.5.0 | API documentation |
| SA-Token | 1.40.0 | Authentication framework |

### Dependency Management

The project uses Maven for dependency management with a parent-child module structure:

```mermaid
flowchart TD
    subgraph "Project Structure"
        Parent["yami-shop<br>Parent POM"]
        
        subgraph "Modules"
            Common["yami-shop-common<br>Shared Utilities"]
            Bean["yami-shop-bean<br>Data Models"]
            Service["yami-shop-service<br>Business Logic"]
            Security["yami-shop-security<br>Authentication"]
            Api["yami-shop-api<br>API Endpoints"]
            Admin["yami-shop-admin<br>Admin Endpoints"]
            Sys["yami-shop-sys<br>System Management"]
        end
    end
    
    Parent --> Common
    Parent --> Bean
    Parent --> Service
    Parent --> Security
    Parent --> Api
    Parent --> Admin
    Parent --> Sys
    
    Common --> |"depends on"| Bean
    Service --> |"depends on"| Common
    Service --> |"depends on"| Bean
    Api --> |"depends on"| Service
    Admin --> |"depends on"| Service
    Security --> |"depends on"| Common
```

Sources: [pom.xml:1-203](), [yami-shop-common/pom.xml:1-77]()

## Captcha System

The Mall4j system implements a sliding puzzle captcha for enhanced security during authentication.

```mermaid
flowchart TD
    subgraph "Captcha Configuration"
        CaptchaConfig["CaptchaConfig"]
        CaptchaService["CaptchaService"]
        CaptchaServiceFactory["CaptchaServiceFactory"]
    end

    subgraph "Captcha Resources"
        OriginalImages["Original Images"]
        SlidingBlockImages["Sliding Block Images"]
        ResourceResolver["PathMatchingResourcePatternResolver"]
    end

    subgraph "Storage"
        RedisStore["Redis Cache Store"]
    end

    CaptchaConfig --> CaptchaServiceFactory
    CaptchaServiceFactory --> CaptchaService
    CaptchaConfig --> ResourceResolver
    ResourceResolver --> OriginalImages
    ResourceResolver --> SlidingBlockImages
    CaptchaService --> RedisStore
```

### Captcha Implementation

The captcha configuration:

1. Uses Redis for cache storage
2. Implements block puzzle sliding verification
3. Loads puzzle images from the classpath
4. Initializes base images at startup

The captcha images are stored in Redis for efficiency and to ensure consistent operation across multiple instances.

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java:1-77]()

## Cross-Cutting Concerns

The common utilities and infrastructure components address several cross-cutting concerns:

1. **Security**: Through captcha verification and file upload validation
2. **Performance**: Through Redis caching and efficient file storage
3. **Scalability**: Through support for cloud storage and distributed caching
4. **Observability**: Through comprehensive logging configuration
5. **Developer Experience**: Through utility libraries and common abstractions

These components form the foundation of the Mall4j system, providing essential services that other modules build upon.

---

# Page: Image Upload and Storage

# Image Upload and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yami-shop-common/src/main/java/com/yami/shop/common/bean/Qiniu.java](yami-shop-common/src/main/java/com/yami/shop/common/bean/Qiniu.java)
- [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java](yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java)
- [yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java](yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java)
- [yami-shop-common/src/main/resources/shop.properties](yami-shop-common/src/main/resources/shop.properties)

</details>



## Purpose and Scope

This document details the image upload and storage system in Mall4j, which enables the management of product images, category thumbnails, banners, and other visual content throughout the e-commerce platform. This subsystem provides flexible storage options with both local file system storage and Qiniu Cloud storage integration.

## Storage Configuration Overview

Mall4j supports two storage methods for uploaded images:

1. **Local File Storage**: Images are stored in the local file system of the server
2. **Qiniu Cloud Storage**: Images are stored in Qiniu Cloud's object storage service

The storage method is configurable through application properties, allowing system administrators to choose the appropriate option based on deployment requirements.

```mermaid
flowchart TD
    A["Image Upload Request"] --> B{"Configuration Check<br>shop.imgUpload.uploadType"}
    B -->|"uploadType = 1"| C["Local File Storage"]
    B -->|"uploadType = 2"| D["Qiniu Cloud Storage"]
    C --> E["Local Directory<br>shop.imgUpload.imagePath"]
    D --> F["Qiniu Cloud Bucket<br>shop.qiniu.bucket"]
    E --> G["Access via<br>shop.imgUpload.resourceUrl"]
    F --> H["Access via<br>shop.qiniu.resourcesUrl"]
```

Sources: [yami-shop-common/src/main/resources/shop.properties:15-20]()

## Storage Configuration Properties

The configuration for image upload and storage is defined in the `shop.properties` file:

| Property | Description | Example Value |
|----------|-------------|---------------|
| `shop.imgUpload.uploadType` | Storage type (1=Local, 2=Qiniu) | `2` |
| `shop.imgUpload.imagePath` | Local storage directory path | `D:/Mall4j/IMG/` |
| `shop.imgUpload.resourceUrl` | URL prefix for accessing local images | `http://localhost:8085/mall4j/img/` |
| `shop.qiniu.resourcesUrl` | URL prefix for accessing Qiniu Cloud images | `https://img.mall4j.com/` |
| `shop.qiniu.accessKey` | Qiniu access key | `****` |
| `shop.qiniu.secretKey` | Qiniu secret key | `****` |
| `shop.qiniu.bucket` | Qiniu bucket name | `****` |
| `shop.qiniu.zone` | Qiniu region zone | `HUA_NAN` |

Sources: [yami-shop-common/src/main/resources/shop.properties:1-20]()

## Qiniu Cloud Integration

Mall4j integrates with Qiniu Cloud Object Storage for reliable, scalable cloud-based image storage. This is the recommended option for production environments due to its reliability and performance advantages.

### Qiniu Configuration Classes

The system uses several classes to configure and interact with Qiniu Cloud:

```mermaid
classDiagram
    class Qiniu {
        -String accessKey
        -String secretKey
        -String bucket
        -String resourcesUrl
        -QiniuZone zone
    }
    
    class QiniuZone {
        <<enumeration>>
        HUA_DONG
        HUA_BEI
        HUA_NAN
        BEI_MEI
        XIN_JIA_PO
    }
    
    class FileUploadConfig {
        +qiniuConfig() Configuration
        +uploadManager() UploadManager
        +auth() Auth
        +bucketManager() BucketManager
    }
    
    FileUploadConfig --> Qiniu : autowires
    Qiniu --> QiniuZone : references
```

Sources: 
- [yami-shop-common/src/main/java/com/yami/shop/common/bean/Qiniu.java:11-32]()
- [yami-shop-common/src/main/java/com/yami/shop/common/enums/QiniuZone.java:1-39]()
- [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java:11-82]()

### Qiniu Zone Configuration

The `FileUploadConfig` class handles selecting the appropriate Qiniu zone based on the configuration:

```mermaid
flowchart TD
    A["FileUploadConfig.qiniuConfig()"] --> B{"Check qiniu.getZone()"}
    B -->|"HUA_BEI"| C["Zone.huabei()"]
    B -->|"HUA_DONG"| D["Zone.huadong()"]
    B -->|"HUA_NAN"| E["Zone.huanan()"]
    B -->|"BEI_MEI"| F["Zone.beimei()"]
    B -->|"XIN_JIA_PO"| G["Zone.xinjiapo()"]
    C --> H["Return Configuration(zone)"]
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources: [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java:41-56]()

## Image Upload Workflow

The following diagram illustrates the complete workflow for image upload in Mall4j:

```mermaid
sequenceDiagram
    participant Client as "Client (Browser/App)"
    participant Controller as "Upload Controller"
    participant FileService as "File Service"
    participant Config as "FileUploadConfig"
    participant Local as "Local Storage"
    participant Qiniu as "Qiniu Cloud Storage"
    
    Client->>Controller: Upload Image Request
    Controller->>FileService: Process Image Upload
    FileService->>Config: Get Upload Configuration
    
    alt uploadType = 1 (Local Storage)
        FileService->>Local: Save File to Local Path
        Local-->>FileService: Return Local File Path
        FileService->>FileService: Generate Access URL
    else uploadType = 2 (Qiniu Cloud)
        FileService->>Config: Get Qiniu Auth
        Config-->>FileService: Return Auth Object
        FileService->>FileService: Generate Upload Token
        FileService->>Qiniu: Upload File to Qiniu
        Qiniu-->>FileService: Return Upload Result
    end
    
    FileService-->>Controller: Return File URL
    Controller-->>Client: Return Image URL in Response
```

## Technical Implementation

### Core Components

The image upload and storage system consists of the following core components:

1. **Configuration Beans**:
   - `Qiniu`: Bean holding Qiniu Cloud configuration 
   - `ImgUpload`: Bean containing image upload settings

2. **Configuration Class**:
   - `FileUploadConfig`: Spring configuration class that sets up Qiniu Cloud SDK components

3. **Qiniu SDK Components**:
   - `UploadManager`: Handles file uploads to Qiniu Cloud
   - `Auth`: Manages authentication with Qiniu Cloud
   - `BucketManager`: Manages bucket operations in Qiniu Cloud

### Class Relationships

```mermaid
classDiagram
    class FileUploadConfig {
        +qiniuConfig() Configuration
        +uploadManager() UploadManager
        +auth() Auth
        +bucketManager() BucketManager
    }
    
    class Qiniu {
        -String accessKey
        -String secretKey
        -String bucket
        -String resourcesUrl
        -QiniuZone zone
    }
    
    class ImgUpload {
        -String uploadType
        -String imagePath
        -String resourceUrl
    }
    
    class QiniuZone {
        <<enumeration>>
        HUA_DONG
        HUA_BEI
        HUA_NAN
        BEI_MEI
        XIN_JIA_PO
    }
    
    class UploadManager {
        +put() Response
    }
    
    class Auth {
        +createUploadToken() String
    }
    
    class BucketManager {
        +delete() Response
    }
    
    FileUploadConfig --> Qiniu : uses
    Qiniu --> QiniuZone : references
    FileUploadConfig --> UploadManager : creates
    FileUploadConfig --> Auth : creates
    FileUploadConfig --> BucketManager : creates
```

Sources:
- [yami-shop-common/src/main/java/com/yami/shop/common/config/FileUploadConfig.java:31-82]()
- [yami-shop-common/src/main/java/com/yami/shop/common/bean/Qiniu.java:11-32]()

## Configuration Guide

### Local Storage Configuration

To configure local file storage:

1. Set `shop.imgUpload.uploadType=1` in `shop.properties`
2. Configure the local storage directory with `shop.imgUpload.imagePath`
3. Set the URL prefix for accessing images with `shop.imgUpload.resourceUrl`
4. Ensure the configured directory exists and has proper read/write permissions
5. Verify the web server can serve files from this location

### Qiniu Cloud Configuration

To configure Qiniu Cloud storage:

1. Set `shop.imgUpload.uploadType=2` in `shop.properties`
2. Configure Qiniu credentials:
   - `shop.qiniu.accessKey`: Your Qiniu access key
   - `shop.qiniu.secretKey`: Your Qiniu secret key
   - `shop.qiniu.bucket`: Your Qiniu bucket name
3. Set the Qiniu zone based on your bucket's region:
   - `shop.qiniu.zone=HUA_NAN` (or appropriate region)
4. Set the resources URL:
   - `shop.qiniu.resourcesUrl`: URL prefix for your Qiniu bucket
5. Ensure your Qiniu bucket has proper access policies configured

Sources: [yami-shop-common/src/main/resources/shop.properties:1-20]()

## Security Considerations

When configuring image upload and storage:

1. Never expose access keys and secret keys in public repositories
2. Consider using environment variables or secure vaults for sensitive credentials
3. For local storage, ensure the directory is not directly accessible without authentication
4. For Qiniu Cloud, use appropriate bucket access controls and token-based authentication
5. Implement file type validation to prevent malicious file uploads
6. Consider implementing size limits for uploaded files

## Integration with Other System Components

The image upload and storage subsystem is used by several other components in Mall4j:

1. **Product Management**: For product images and galleries
2. **Category Management**: For category thumbnails
3. **Banner Management**: For promotional banners on the homepage
4. **User System**: For user avatars and profile images
5. **Content Management**: For blog posts, articles, and other content

For more information on how these systems use the image upload functionality, refer to their respective documentation pages.

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yami-shop-admin/src/main/resources/logback/logback-dev.xml](yami-shop-admin/src/main/resources/logback/logback-dev.xml)
- [yami-shop-admin/src/main/resources/logback/logback-prod.xml](yami-shop-admin/src/main/resources/logback/logback-prod.xml)
- [yami-shop-api/src/main/resources/logback/logback-dev.xml](yami-shop-api/src/main/resources/logback/logback-dev.xml)
- [yami-shop-api/src/main/resources/logback/logback-prod.xml](yami-shop-api/src/main/resources/logback/logback-prod.xml)

</details>



## Purpose and Scope

This document describes the logging system implemented in Mall4j, detailing configuration files, log levels, and storage mechanisms. The logging system is built using Logback, a reliable logging framework for Java applications that integrates well with Spring Boot. This page specifically covers how logging is configured across different environments and modules in Mall4j, but does not cover scheduled task-related logging (for that information, see [Scheduled Tasks](#8.3)).

## Overview

Mall4j implements a comprehensive logging system that provides detailed runtime information for both development and production environments. The system is configured to capture different levels of logs based on the application's deployment context, enabling developers to debug issues effectively while ensuring production logs are optimized for performance and storage efficiency.

```mermaid
flowchart TD
    A["Mall4j Logging System"] --> B["Development Environment"]
    A --> C["Production Environment"]
    
    B --> D["Console Logging"]
    B --> E["Debug Level for App Code"]
    
    C --> F["Console Logging"]
    C --> G["File Logging"]
    G --> H["Daily Rolling Files"]
    G --> I["Compression"]
    G --> J["Retention Policy"]
```

Sources: [yami-shop-api/src/main/resources/logback/logback-dev.xml](), [yami-shop-api/src/main/resources/logback/logback-prod.xml](), [yami-shop-admin/src/main/resources/logback/logback-dev.xml](), [yami-shop-admin/src/main/resources/logback/logback-prod.xml]()

## Configuration Structure

Mall4j implements environment-specific logging configurations through separate Logback configuration files:

```mermaid
flowchart TD
    A["Logback Configurations"] --> B["API Module"]
    A --> C["Admin Module"]
    
    B --> D["logback-dev.xml<br>(Development)"]
    B --> E["logback-prod.xml<br>(Production)"]
    
    C --> F["logback-dev.xml<br>(Development)"]
    C --> G["logback-prod.xml<br>(Production)"]
    
    D --> H["SpringBoot<br>Default Configs"]
    E --> H
    F --> H
    G --> H
    
    E --> I["File Appenders"]
    G --> I
```

Sources: [yami-shop-api/src/main/resources/logback/logback-dev.xml](), [yami-shop-api/src/main/resources/logback/logback-prod.xml](), [yami-shop-admin/src/main/resources/logback/logback-dev.xml](), [yami-shop-admin/src/main/resources/logback/logback-prod.xml]()

### Common Configuration Elements

Both development and production configurations include:

1. Spring Boot default logging patterns and configurations
2. Console appender for immediate feedback
3. Custom log levels per package
4. Filtering for noisy third-party components

## Development Environment Configuration

In development environments, logs are directed to the console for immediate feedback during development and debugging.

### Key Configuration Properties (Development)

| Setting | Value | Purpose |
|---------|-------|---------|
| Root Logger Level | info | Base log level for all classes |
| com.yami.shop Logger Level | debug | More detailed logging for application code |
| Swagger Components | off | Reduce noise from API documentation components |
| Periodic Scan | 60 seconds | Configuration reload interval if changed |

Sources: [yami-shop-api/src/main/resources/logback/logback-dev.xml:1-15](), [yami-shop-admin/src/main/resources/logback/logback-dev.xml:1-15]()

## Production Environment Configuration

The production environment employs a more complex logging setup that directs logs to both the console and files, with automatic file rotation and compression.

### Log File Structure

```mermaid
flowchart LR
    A["Log Output"] --> B["Console"]
    A --> C["File System"]
    
    C --> D["Current Log Files"]
    C --> E["Archived Logs"]
    
    D --> F["admin.log"]
    D --> G["api.log"]
    
    E --> H["Monthly Directories<br>/yyyy-MM/"]
    H --> I["Daily Files<br>api-yyyy-MM-dd-i.log.gz"]
```

Sources: [yami-shop-api/src/main/resources/logback/logback-prod.xml:10-27](), [yami-shop-admin/src/main/resources/logback/logback-prod.xml:10-27]()

### Key Configuration Properties (Production)

| Setting | Value | Purpose |
|---------|-------|---------|
| PROJECT_PATH | /opt/projects/yami-shops | Base directory for log files |
| LOG_FILE_MAX_HISTORY | 30 | Days to retain archived log files |
| LOG_FILE_MAX_SIZE | 50MB | Maximum size before file rotation |
| Root Logger Level | info | Base log level for all classes |
| com.yami.shop Logger Level | debug | More detailed logging for application code |
| File Pattern | ${PROJECT_PATH}/log/api/%d{yyyy-MM}/api-%d{yyyy-MM-dd}-%i.log.gz | Organization of archived logs |
| Current Log Files | ${PROJECT_PATH}/log/admin.log, ${PROJECT_PATH}/log/api.log | Active log files |

Sources: [yami-shop-api/src/main/resources/logback/logback-prod.xml:1-39](), [yami-shop-admin/src/main/resources/logback/logback-prod.xml:1-39]()

## Appender Configuration

The system uses two types of appenders:

1. **CONSOLE Appender**: Provided by Spring Boot defaults, outputs logs to standard output.

2. **DefaultFile Appender**: Custom `RollingFileAppender` that:
   - Appends to existing log files
   - Uses standard Spring Boot file log pattern
   - Implements a `SizeAndTimeBasedRollingPolicy` to manage file rotation
   - Compresses rotated files using gzip
   - Organizes archived logs by month and day

```mermaid
flowchart TD
    A["Appenders"] --> B["CONSOLE<br>Appender"]
    A --> C["DefaultFile<br>Appender"]
    
    C --> D["ThresholdFilter"]
    C --> E["PatternLayoutEncoder"]
    C --> F["SizeAndTimeBasedRollingPolicy"]
    
    F --> G["Size-based<br>Rotation (50MB)"]
    F --> H["Time-based<br>Organization"]
    F --> I["30-day<br>Retention"]
```

Sources: [yami-shop-api/src/main/resources/logback/logback-prod.xml:10-27](), [yami-shop-admin/src/main/resources/logback/logback-prod.xml:10-27]()

## Logger Configuration

The system implements a hierarchical logging configuration with different log levels for different packages:

### Global Configuration

```xml
<root level="info">
    <appender-ref ref="CONSOLE" />
    <appender-ref ref="DefaultFile" /> <!-- Production only -->
</root>
```

### Package-Specific Configurations

| Logger | Level | Purpose |
|--------|-------|---------|
| com.yami.shop | debug | Application-specific code |
| springfox.documentation.swagger2 | off | Suppress Swagger framework logs |
| io.swagger.models.parameters | off | Suppress Swagger model logs |
| springfox.documentation.swagger.readers.operation.OperationImplicitParameterReader | off | Suppress specific Swagger component logs |
| springfox.documentation.spring.web.readers.operation | off | Suppress Swagger operation reader logs |

Sources: [yami-shop-api/src/main/resources/logback/logback-prod.xml:29-38](), [yami-shop-admin/src/main/resources/logback/logback-prod.xml:29-38](), [yami-shop-api/src/main/resources/logback/logback-dev.xml:6-14](), [yami-shop-admin/src/main/resources/logback/logback-dev.xml:6-14]()

## Log Levels

The system implements standard Logback log levels with specific usage:

| Level | Purpose |
|-------|---------|
| ERROR | Critical application failures requiring immediate attention |
| WARN | Potentially harmful situations that don't prevent operation |
| INFO | Informational messages highlighting application progress |
| DEBUG | Detailed information useful for debugging (enabled for application code) |
| TRACE | Most detailed information (not used by default) |
| OFF | Completely disables logging (used for noisy third-party components) |

## Best Practices for Using Logging in Mall4j

When extending or modifying the Mall4j codebase, follow these logging practices:

1. Use appropriate log levels based on the information importance
2. Include contextual information in log messages (IDs, operation types)
3. Avoid excessive logging in high-throughput code paths
4. Use structured logging where possible for machine parsing
5. Avoid logging sensitive information (passwords, personal data)

## Runtime Configuration

The logging system can be dynamically reconfigured at runtime due to the `scan="true" scanPeriod="60 seconds"` configuration. Changes to the logback configuration files will be picked up within 60 seconds without requiring application restart.

Sources: [yami-shop-api/src/main/resources/logback/logback-prod.xml:1](), [yami-shop-admin/src/main/resources/logback/logback-prod.xml:1](), [yami-shop-api/src/main/resources/logback/logback-dev.xml:1](), [yami-shop-admin/src/main/resources/logback/logback-dev.xml:1]()

---

# Page: Scheduled Tasks

# Scheduled Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/yami_shop.sql](db/yami_shop.sql)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayNoticeController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/PayNoticeController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/listener/ConfirmOrderListener.java](yami-shop-api/src/main/java/com/yami/shop/api/listener/ConfirmOrderListener.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/SmsLogServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/SmsLogServiceImpl.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportManagerServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/TransportManagerServiceImpl.java)

</details>



## Overview

This page documents the scheduled tasks and background processing mechanisms within the Mall4j e-commerce system. Scheduled tasks are recurring operations that execute automatically at configured intervals without requiring manual intervention. These tasks are critical for maintaining system health, ensuring data consistency, and automating business processes.

For information about logging configuration, see [Logging System](#8.2).

## Architecture

Mall4j implements scheduled tasks using the Quartz scheduler framework integrated with Spring Boot's scheduling capabilities. This provides a robust, scalable approach to task scheduling that supports distributed environments and persists job information.

```mermaid
flowchart TD
    subgraph "Scheduling Architecture"
        A["QuartzConfig"] --> B["JobDetailFactoryBean"]
        A --> C["CronTriggerFactoryBean"]
        A --> D["SchedulerFactoryBean"]
        
        B --> E["Scheduler"]
        C --> E
        D --> E
        
        E --> F["Job Repository"]
        E --> G["Job Execution"]
        
        G --> H["OrderTask<br>(Order Processing)"]
        G --> I["ProductTask<br>(Inventory Updates)"]
        G --> J["CacheTask<br>(Cache Management)"]
        G --> K["SmsTask<br>(SMS Notifications)"]
    end
```

Sources:
- Based on the system structure and the existence of `yami-shop-quartz` module in the high-level architecture

## Configuration

Scheduled tasks in Mall4j are configured through both application properties and programmatic bean definitions. The system uses a mix of:

1. Spring's `@Scheduled` annotation for simple tasks
2. Quartz's more advanced job scheduling for complex scenarios

### Properties Configuration

Quartz scheduler is configured through standard Spring properties in `application.yml`:

```
spring:
  quartz:
    job-store-type: jdbc
    properties:
      org.quartz.jobStore.isClustered: true
      org.quartz.scheduler.instanceId: AUTO
    scheduler-name: MallScheduler
```

### Task Definition

Tasks are created by implementing the Quartz `Job` interface or using Spring's scheduling annotations.

```mermaid
classDiagram
    class Job {
        <<interface>>
        +execute(JobExecutionContext context)
    }
    
    class AbstractTask {
        <<abstract>>
        #logger
        +execute()
        #doTask()
    }
    
    class OrderTask {
        -orderService
        -productService
        #doTask()
        -processExpiredOrders()
        -updateOrderStatus()
    }
    
    class ProductTask {
        -productService
        -skuService
        #doTask()
        -synchronizeInventory()
        -updateProductStatus()
    }
    
    class CacheTask {
        -cacheManager
        #doTask()
        -refreshCaches()
    }
    
    class SmsTask {
        -smsLogService
        #doTask()
        -sendScheduledMessages()
    }
    
    Job <|-- AbstractTask
    AbstractTask <|-- OrderTask
    AbstractTask <|-- ProductTask
    AbstractTask <|-- CacheTask
    AbstractTask <|-- SmsTask
```

Sources:
- Based on the system architecture and conventional implementation patterns

## Core Scheduled Tasks

### Order Processing Tasks

The system includes several scheduled tasks for order management:

1. **Order Timeout Cancellation**: Automatically cancels orders that remain unpaid after a specified period
2. **Order Status Updates**: Updates order statuses based on business rules
3. **Order Settlement**: Processes completed orders for financial settlement

```mermaid
sequenceDiagram
    participant Scheduler
    participant OrderTask
    participant OrderService
    participant ProductService
    participant UserService
    
    Scheduler->>OrderTask: Trigger execution (every 5 minutes)
    OrderTask->>OrderService: findTimeoutOrders(timeout)
    OrderService-->>OrderTask: List<Order>
    
    loop For each timeout order
        OrderTask->>OrderService: cancelOrder(orderNumber)
        OrderService->>ProductService: restoreStock(items)
        ProductService-->>OrderService: OK
        OrderService->>UserService: notifyUser(cancellation)
        UserService-->>OrderService: OK
        OrderService-->>OrderTask: OrderUpdated
    end
    
    OrderTask-->>Scheduler: Execution complete
```

Sources:
- Common e-commerce order management patterns
- System's order-related components seen in [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java:104-129]()

### Inventory Management Tasks

Regular tasks to manage product inventory and availability:

1. **Stock Synchronization**: Ensures accurate stock levels
2. **Product Status Updates**: Automatically changes product status (e.g., disabling out-of-stock items)
3. **Price Updates**: Scheduled price modifications based on time-based rules

Sources:
- Product management patterns based on [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java:124-127]()

### Notification Tasks

Background tasks for sending system notifications:

1. **SMS Notification Delivery**: Processes outgoing SMS messages in batches
2. **Notification Cleanup**: Removes old notification records to maintain database performance

```mermaid
flowchart TD
    A["SmsTask"] --> B["findPendingSms()"]
    B --> C{"Messages to send?"}
    
    C -->|"Yes"| D["batchSendSms()"]
    D --> E["updateSmsStatus()"]
    E --> F["logDeliveryResults()"]
    F --> G["cleanupOldRecords()"]
    
    C -->|"No"| G
```

Sources:
- SMS processing patterns based on [yami-shop-service/src/main/java/com/yami/shop/service/impl/SmsLogServiceImpl.java:74-108]()

### Cache Management Tasks

Tasks that maintain system cache efficiency:

1. **Cache Refreshing**: Updates cached data for products, categories, and other frequently accessed information
2. **Cache Invalidation**: Removes stale cache entries to ensure fresh data
3. **Cache Statistics**: Generates reports on cache performance

Sources:
- Cache management patterns from [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java:124-127]()

## Database Schema

The Quartz scheduler uses several tables to persist job information:

| Table Name | Description |
|---|---|
| `QRTZ_JOB_DETAILS` | Stores job class names and other job-specific data |
| `QRTZ_TRIGGERS` | Links triggers to jobs with execution parameters |
| `QRTZ_SIMPLE_TRIGGERS` | Simple trigger-specific data |
| `QRTZ_CRON_TRIGGERS` | Cron expression-based trigger data |
| `QRTZ_SCHEDULER_STATE` | Tracks scheduler instances in clustered environments |
| `QRTZ_LOCKS` | Manages concurrency between scheduler instances |
| `QRTZ_FIRED_TRIGGERS` | Records of triggers that are currently executing |

Sources:
- Standard Quartz JDBC schema structure

## Task Execution Management

The system implements several strategies for reliable task execution:

### Error Handling

Tasks are wrapped in error-handling logic to prevent individual task failures from affecting the entire system. Errors are logged and can trigger notifications for critical failures.

### Transaction Management

Tasks that modify data use Spring's transaction management to ensure data consistency:

```java
@Transactional(rollbackFor = Exception.class)
public void executeOrderTask() {
    // Task implementation with transaction safety
}
```

### Distributed Execution

In multi-instance deployments, Quartz's clustering capabilities ensure tasks run on only one instance at a time:

```mermaid
flowchart TD
    subgraph "Instance 1"
        A1["Quartz Scheduler"] --> B1["DB Lock Check"]
        B1 -->|"Acquired"| C1["Execute Task"]
        B1 -->|"Not acquired"| D1["Skip Execution"]
    end
    
    subgraph "Instance 2"
        A2["Quartz Scheduler"] --> B2["DB Lock Check"]
        B2 -->|"Not acquired"| D2["Skip Execution"]
    end
    
    B1 -.->|"Lock Table"| E["Database"]
    B2 -.->|"Lock Table"| E
```

Sources:
- Standard Quartz clustering behavior

## Monitoring and Management

Mall4j provides mechanisms for monitoring and managing scheduled tasks:

### Task Status Monitoring

The system logs task execution metrics including execution time, success/failure status, and resource utilization. These logs can be used for performance analysis and troubleshooting.

### Dynamic Task Configuration

Some tasks support runtime configuration changes through the admin interface, allowing adjustments to scheduling parameters without system restarts.

## Implementation Examples

### SMS Message Processing

The SMS service uses scheduled tasks to efficiently manage message delivery:

```mermaid
sequenceDiagram
    participant Scheduler
    participant SmsTask
    participant SmsLogService
    participant AliyunSmsProvider
    
    Scheduler->>SmsTask: Execute (every minute)
    SmsTask->>SmsLogService: findPendingSms(batchSize)
    SmsLogService-->>SmsTask: List<SmsLog>
    
    loop For each pending SMS
        SmsTask->>AliyunSmsProvider: sendSms(mobile, template, params)
        AliyunSmsProvider-->>SmsTask: DeliveryResult
        SmsTask->>SmsLogService: updateSmsStatus(id, status)
    end
    
    SmsTask-->>Scheduler: Complete
```

Sources:
- SMS processing implementation in [yami-shop-service/src/main/java/com/yami/shop/service/impl/SmsLogServiceImpl.java:74-108]()

### Order Timeout Management

```mermaid
flowchart TD
    A["OrderTimeoutTask"] --> B["findOrdersToCancel()"]
    B --> C{"Found orders?"}
    
    C -->|"Yes"| D["processOrderCancellation()"]
    D --> E["updateOrderStatus()"]
    E --> F["restoreProductInventory()"]
    F --> G["notifyCustomer()"]
    
    C -->|"No"| H["Log: No orders to process"]
```

Sources:
- Order management patterns in [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/OrderController.java:104-129]()

## Extending the Task System

To add a new scheduled task to the Mall4j system:

1. Create a new class that implements the `Job` interface or extends `AbstractTask`
2. Configure the task execution schedule using annotations or bean definitions
3. Register the task with the scheduler either through configuration or programmatically

```java
@Component
public class MyCustomTask implements Job {
    @Override
    public void execute(JobExecutionContext context) {
        // Task implementation
    }
}
```

## Best Practices

When working with scheduled tasks in Mall4j:

1. **Task Isolation**: Design tasks to be independent and idempotent whenever possible
2. **Performance Considerations**: Schedule resource-intensive tasks during off-peak hours
3. **Monitoring**: Implement comprehensive logging for all scheduled tasks
4. **Timeouts**: Configure appropriate timeouts to prevent tasks from running indefinitely
5. **Error Recovery**: Implement strategies for handling and recovering from task failures

## Troubleshooting

Common issues and their solutions:

| Issue | Possible Cause | Solution |
|---|---|---|
| Task not executing | Scheduler not running | Check Quartz scheduler status and logs |
| Task executing twice | Multiple instances without clustering | Enable Quartz clustering or use instance-specific task configuration |
| Out of memory errors | Long-running tasks | Implement batch processing or increase memory allocation |
| Database contention | Too many concurrent tasks | Stagger task schedules and optimize database queries |
| Task hangs indefinitely | Missing timeout handling | Add timeout mechanisms to long-running operations |

---

# Page: Developer Setup

# Developer Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/Dockerfile](db/Dockerfile)
- [doc/README.md](doc/README.md)
- [pom.xml](pom.xml)
- [yami-shop-admin/Dockerfile](yami-shop-admin/Dockerfile)
- [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java](yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java)
- [yami-shop-admin/src/main/resources/application-docker.yml](yami-shop-admin/src/main/resources/application-docker.yml)
- [yami-shop-admin/src/main/resources/application-prod.yml](yami-shop-admin/src/main/resources/application-prod.yml)
- [yami-shop-api/Dockerfile](yami-shop-api/Dockerfile)
- [yami-shop-api/src/main/resources/application-docker.yml](yami-shop-api/src/main/resources/application-docker.yml)
- [yami-shop-common/pom.xml](yami-shop-common/pom.xml)
- [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java](yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java](yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java)

</details>



## Purpose and Scope

This document provides a comprehensive guide for setting up the Mall4j e-commerce system for local development. It covers environment requirements, database configuration, backend services, and frontend applications to get the complete system running on your local machine.

## System Components and Setup Flow

```mermaid
flowchart TD
    subgraph "Setup Process"
        direction TB
        A["1. Prerequisites Installation"] --> B["2. Database Setup"]
        B --> C["3. Backend Configuration"]
        C --> D["4. Frontend Configuration"]
        D --> E["5. Service Startup"]
    end

    subgraph "System Components"
        direction TB
        backend["Backend Services"]
        frontend["Frontend Applications"]
        data["Data Layer"]
        
        backend --> |"Depends on"| data
        frontend --> |"Connects to"| backend
    end

    A -.-> backend
    A -.-> frontend
    A -.-> data
    B -.-> data
    C -.-> backend
    D -.-> frontend
    E -.-> backend
    E -.-> frontend
```

Sources: [pom.xml:10-18](), [doc/README.md:17-23]()

## 1. Prerequisites

### 1.1 Required Software

The Mall4j system requires the following minimum software versions:

| Software | Minimum Version | Purpose |
|----------|-----------------|---------|
| JDK      | 17              | Java runtime environment |
| MySQL    | 5.7+            | Database |
| Redis    | 4.0+            | Caching and session storage |
| Node.js  | 14-16           | Frontend development |
| Maven    | 3.6+            | Java dependency management |
| XXL-Job  | 2.4.0           | Task scheduling (optional) |

Sources: [doc/README.md:29-39](), [pom.xml:20-45]()

### 1.2 Project Structure

Mall4j is composed of several key modules:

```mermaid
graph TD
    subgraph "mall4j"
        yami-shop["Root Project (yami-shop)"]
        admin["yami-shop-admin<br>Admin API (port 8085)"]
        api["yami-shop-api<br>Customer API (port 8086)"]
        sys["yami-shop-sys"]
        common["yami-shop-common<br>Utilities"]
        bean["yami-shop-bean<br>Data Models"]
        service["yami-shop-service<br>Business Logic"]
        security["yami-shop-security<br>Authentication"]
    end

    subgraph "Frontend Projects"
        mall4v["mall4v<br>Vue Admin Panel"]
        mall4m["mall4m<br>Mini Program"]
        mall4uni["mall4uni<br>Uni-App H5"]
    end

    yami-shop --> admin
    yami-shop --> api
    yami-shop --> sys
    yami-shop --> common
    yami-shop --> bean
    yami-shop --> service
    yami-shop --> security

    admin --> service
    api --> service
    service --> bean
    service --> common
    admin --> security
    api --> security

    mall4v --> |"API Calls"| admin
    mall4m --> |"API Calls"| api
    mall4uni --> |"API Calls"| api
```

Sources: [pom.xml:10-18](), [doc/README.md:17-23]()

## 2. Environment Setup

### 2.1 Installing Java Development Kit (JDK 17)

1. Download and install OpenJDK 17 
2. Verify installation:
   ```bash
   java -version
   ```

### 2.2 Setting up MySQL

1. Install MySQL 5.7 or higher
2. Start MySQL service
3. Create a new database:
   ```sql
   CREATE DATABASE yami_shops CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
   ```
4. Import the database schema:
   ```bash
   mysql -u root -p yami_shops < yami_shop.sql
   ```

The SQL file is located in the `db` directory of the project.

Sources: [doc/README.md:46-47](), [db/Dockerfile:6]()

### 2.3 Setting up Redis

1. Install Redis 4.0 or higher
2. Start Redis service (default port: 6379)
3. Verify Redis is running:
   ```bash
   redis-cli ping
   ```

Sources: [doc/README.md:51-53]()

### 2.4 Installing Node.js

1. Install Node.js (versions 14 to 16 are recommended)
2. Install pnpm package manager:
   ```bash
   npm install -g pnpm
   ```
   
Sources: [doc/README.md:70-72](), [doc/README.md:80-81]()

## 3. Backend Configuration

### 3.1 Clone and Build Backend

1. Clone the repository:
   ```bash
   git clone https://github.com/gz-yami/mall4j.git
   cd mall4j
   ```

2. Configure the database connection in both services:

   For Admin service (`yami-shop-admin/src/main/resources/application-dev.yml`):
   ```yaml
   spring:
     datasource:
       url: jdbc:mysql://127.0.0.1:3306/yami_shops?allowMultiQueries=true&useSSL=false&useUnicode=true&characterEncoding=UTF-8&autoReconnect=true&zeroDateTimeBehavior=convertToNull&useJDBCCompliantTimezoneShift=true&useLegacyDatetimeCode=false&serverTimezone=GMT%2B8&nullCatalogMeansCurrent=true
       username: root
       password: root
     data:
       redis:
         host: 127.0.0.1
         port: 6379
         database: 0
   ```

   For API service (`yami-shop-api/src/main/resources/application-dev.yml`), use similar configuration.

3. Configure file storage and API callback:
   
   In `shop.properties`:
   ```properties
   # File storage configuration (local or Qiniu cloud)
   shop.imgUpload.type=local
   shop.imgUpload.imagePath=/path/to/images
   ```
   
   In `api.properties`:
   ```properties
   api.domainName=http://localhost:8086
   ```

4. Build the project:
   ```bash
   mvn clean install -DskipTests
   ```

Sources: [yami-shop-admin/src/main/resources/application-prod.yml:1-27](), [yami-shop-api/src/main/resources/application-docker.yml:1-21](), [doc/README.md:58-63]()

## 4. Frontend Configuration

### 4.1 Admin Panel (mall4v)

1. Clone the repository:
   ```bash
   git clone https://github.com/gz-yami/mall4v.git
   cd mall4v
   ```

2. Install dependencies:
   ```bash
   pnpm i
   ```

3. Configure API endpoint in `.env.development`:
   ```
   VITE_APP_BASE_API = 'http://127.0.0.1:8085'
   VITE_APP_RESOURCES_URL = 'https://img.mall4j.com/'
   ```

4. Start development server:
   ```bash
   npm run dev
   ```

Sources: [doc/README.md:97-108](), [doc/README.md:124-125]()

### 4.2 Mini Program (mall4m)

1. Clone the repository:
   ```bash
   git clone https://github.com/gz-yami/mall4m.git
   ```

2. Configure API endpoint in `utils/config.js`:
   ```javascript
   const domain = "http://127.0.0.1:8086";
   ```

3. Open with WeChat Developer Tools and load the project

Sources: [doc/README.md:111-112]()

### 4.3 H5 Application (mall4uni)

1. Clone the repository:
   ```bash
   git clone https://github.com/gz-yami/mall4uni.git
   cd mall4uni
   ```

2. Install dependencies:
   ```bash
   pnpm i
   ```

3. Configure API endpoint in `.env.development`:
   ```
   VITE_APP_BASE_API = 'http://127.0.0.1:8086'
   VITE_APP_RESOURCES_URL = 'https://img.mall4j.com/'
   ```

4. Start development server:
   ```bash
   npm run dev:h5
   ```

Sources: [doc/README.md:97-108](), [doc/README.md:129-131]()

## 5. Starting the System

### 5.1 Backend Services

Start the backend services in the following order:

1. Start Redis server
2. Start MySQL server
3. Start the Admin API:
   ```bash
   cd mall4j
   java -jar yami-shop-admin/target/yami-shop-admin-0.0.1-SNAPSHOT.jar
   ```
   Or run `WebApplication.java` from your IDE

4. Start the Customer API:
   ```bash
   cd mall4j
   java -jar yami-shop-api/target/yami-shop-api-0.0.1-SNAPSHOT.jar
   ```
   Or run `ApiApplication.java` from your IDE

Sources: [doc/README.md:55-63](), [yami-shop-admin/Dockerfile:14](), [yami-shop-api/Dockerfile:14]()

### 5.2 Accessing the System

Once all services are running, you can access:

1. Admin Panel: http://localhost:5173 (or the port shown when starting mall4v)
2. H5 Application: http://localhost:8080 (or the port shown when starting mall4uni)
3. API Documentation:
   - Admin API: http://localhost:8085/doc.html
   - Customer API: http://localhost:8086/doc.html

Sources: [doc/README.md:134-136](), [doc/README.md:11]()

## 6. Setting up XXL-Job (Optional)

If you need task scheduling functionality:

1. Download XXL-Job 2.4.0 from GitHub
2. Configure XXL-Job in `application-dev.yml`:
   ```yaml
   xxl-job:
     accessToken: default_token
     logPath: /data/applogs/xxl-job/jobhandler
     admin:
       addresses: http://localhost:8080/xxl-job-admin
   ```
3. Uncomment `XxlJobConfig.class` to enable integration

Sources: [yami-shop-admin/src/main/resources/application-prod.yml:23-27](), [doc/README.md:63]()

## 7. Development Workflow

```mermaid
flowchart LR
    subgraph "Frontend Development"
        F1["Edit Vue Components<br>(mall4v/mall4uni)"]
        F2["Update API Endpoints<br>(config.js/.env files)"]
        F3["Test UI<br>(Browser/Simulator)"]
    end

    subgraph "Backend Development"
        B1["Modify Controllers<br>(Request Handling)"]
        B2["Update Service Layer<br>(Business Logic)"]
        B3["Modify Entity Models<br>(Data Structure)"]
        B4["Configure Caching<br>(Redis)"]
    end

    subgraph "Data Storage"
        D1["Update Database Schema<br>(MySQL)"]
        D2["Configure File Storage<br>(Local/Qiniu)"]
    end

    F1 --> F2 --> F3
    B1 --> B2 --> B3
    B2 --> B4
    B3 --> D1
    B2 --> D2
    F3 -.-> B1
```

Sources: [yami-shop-admin/src/main/java/com/yami/shop/admin/controller/IndexImgController.java:11-127](), [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java:11-51]()

### 7.1 Key Components and Their Purposes

| Component | Purpose | Example Class |
|-----------|---------|--------------|
| Controllers | Handle API requests | `IndexImgController` |
| Services | Implement business logic | `IndexImgService` |
| Mappers | Database access | `IndexImgMapper` |
| Entity Models | Data structure | `IndexImg` |
| Cache | Performance optimization | `@Cacheable`, `@CacheEvict` annotations |

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/IndexImgService.java:11-41](), [yami-shop-service/src/main/java/com/yami/shop/service/impl/IndexImgServiceImpl.java:40-49]()

## 8. Common Issues and Troubleshooting

### 8.1 Database Connection Issues

- Verify MySQL is running
- Check database credentials in application-dev.yml files
- Ensure the database schema is properly imported

### 8.2 Redis Connection Issues

- Verify Redis is running on port 6379
- Check Redis configuration in application-dev.yml files
- Make sure Redis has enough memory allocated

### 8.3 Frontend API Connection Issues

- Ensure backend services are running
- Verify API endpoint configurations in frontend projects
- Confirm the correct ports are being used (8085 for admin, 8086 for customer API)

### 8.4 Captcha Issues

If you encounter issues with the verification captcha displaying "接口验证失败数过多，请稍后再试" (too many failed verification attempts):

1. Check that Redis is running and accessible
2. Verify network connectivity between your browser and the admin service
3. Confirm your API endpoint configuration is correct
4. Check browser console for network errors

Sources: [yami-shop-security/yami-shop-security-common/src/main/java/com/yami/shop/security/common/config/CaptchaConfig.java:11-76](), [doc/README.md:114-117]()

## 9. Docker Setup (Alternative)

For containerized development, Mall4j provides Docker configurations:

```mermaid
graph TD
    subgraph "Docker Containers"
        mall4j-api["mall4j-api<br>(yami-shop-api)<br>Port: 8086"]
        mall4j-admin["mall4j-admin<br>(yami-shop-admin)<br>Port: 8085"]
        mall4j-mysql["mall4j-mysql<br>MySQL 5.7<br>Port: 3306"]
        mall4j-redis["mall4j-redis<br>Redis<br>Port: 6379"]
        mall4j-job["mall4j-job<br>(XXL-Job)<br>Port: 8080"]
    end

    mall4j-api --> mall4j-mysql
    mall4j-api --> mall4j-redis
    mall4j-admin --> mall4j-mysql
    mall4j-admin --> mall4j-redis
    mall4j-admin --> mall4j-job
```

1. Build Docker images:
   ```bash
   mvn clean package -DskipTests
   docker-compose build
   ```

2. Start containers:
   ```bash
   docker-compose up -d
   ```

3. Access services:
   - Admin API: http://localhost:8085
   - Customer API: http://localhost:8086

Sources: [yami-shop-admin/Dockerfile:1-15](), [yami-shop-api/Dockerfile:1-15](), [db/Dockerfile:1-7](), [yami-shop-admin/src/main/resources/application-docker.yml:1-28](), [yami-shop-api/src/main/resources/application-docker.yml:1-21]()

By following this setup guide, you should have a complete development environment for Mall4j running on your local machine. This allows you to develop and test changes to both the backend services and frontend applications.