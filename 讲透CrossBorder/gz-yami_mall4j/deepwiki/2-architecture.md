<!-- source: DeepWiki mcp.deepwiki.com · repo gz-yami/mall4j · page 2 Architecture · fetched 2026-11-17 -->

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

