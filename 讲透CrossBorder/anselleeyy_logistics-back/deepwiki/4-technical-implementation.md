<!-- source: DeepWiki mcp.deepwiki.com · repo anselleeyy/logistics-back · page 4 Technical Implementation · fetched 2026-11-17 -->

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/resources/application.properties](src/main/resources/application.properties)

</details>



This document details the technical architecture, configuration, and implementation of the logistics-back system. It explains how the system is structured, configured, and deployed from a technical perspective. For information about specific business processes and workflows, see [Freight Order Lifecycle](#2).

## System Architecture

The logistics management system is designed with a layered architecture following Spring MVC patterns. The frontend and backend are separated, with the backend implemented using Spring Boot 2.0.

```mermaid
graph TD
    subgraph "Client"
        Browser["Web Browser"]
    end
    
    subgraph "Server - Spring Boot (Port 9999)"
        Controller["Controllers Layer"]
        Service["Services Layer"]
        Repository["Repositories Layer"]
        Entity["Entity Objects"]
        DataSource["Druid DataSource"]
    end
    
    subgraph "Database"
        MySQL["MySQL Database"]
    end
    
    Browser --> Controller
    Controller --> Service
    Service --> Repository
    Repository --> Entity
    Entity --> DataSource
    DataSource --> MySQL
```

Sources: [README.md:3-10](), [application.properties:1-19]()

## Technology Stack

The system is built using the following technologies:

| Component | Technology |
|-----------|------------|
| Backend Framework | Spring Boot 2.0.2.RELEASE |
| Build Tool | Maven 3.5.2 |
| Database | MySQL |
| ORM | Hibernate/JPA |
| Connection Pool | Druid |
| API Documentation | Swagger 2.0 |

```mermaid
graph LR
    subgraph "Spring Boot Application"
        SpringBoot["Spring Boot 2.0.2"] --> SpringMVC["Spring MVC"]
        SpringBoot --> SpringDataJPA["Spring Data JPA"]
        SpringDataJPA --> Hibernate["Hibernate ORM"]
        SpringBoot --> Druid["Druid Connection Pool"]
        SpringBoot --> Swagger["Swagger 2.0"]
    end
    
    subgraph "Database"
        Hibernate --> MySQL["MySQL 8.0.11"]
    end
```

Sources: [README.md:6-9](), [README.md:96-98](), [application.properties:5-17]()

## System Configuration

The system uses Spring Boot's `application.properties` for configuration. Key configurations include:

### Database Configuration

The system connects to a MySQL database with the following properties:

```
Database URL: jdbc:mysql://127.0.0.1:3306/logistics
Database Username: root
Port: 9999
```

The Hibernate configuration is set up to:
- Show SQL queries for debugging
- Update database schema automatically
- Use MySQL57InnoDBDialect for MySQL 5.7 compatibility

Sources: [application.properties:1-19]()

## Database Schema Design

The database schema consists of multiple tables representing the core entities of the logistics system. Some of the key entities include:

```mermaid
erDiagram
    User ||--o{ UserWithGroup : "belongs to"
    UserGroup ||--o{ UserWithGroup : "contains"
    UserGroup ||--o{ FunctionWithGroup : "has permissions"
    Function ||--o{ FunctionWithGroup : "belongs to"
    
    GoodsBill ||--o{ GoodsBillEvent : "has events"
    GoodsBill ||--|| CargoReceipt : "has receipt"
    GoodsBill ||--o{ BillInfo : "has info"
    
    Customer {
        string customerCode PK
        string customerName
        string address
        string telephone
    }
    
    User {
        string userCode PK
        string password
        string phone
        string email
    }
    
    UserGroup {
        int id PK
        string name
        string description
    }
    
    Function {
        int id PK
        string name
        string description
    }
    
    GoodsBill {
        string goodsBillCode PK "HY prefix"
        string customerCode FK
        string employeeCode FK
        string validity
        string ifAudit
        string ifSettleAccounts
    }
    
    CargoReceipt {
        string goodsRevertBillCode PK "HZ prefix"
        string goodsBillCode FK
        string driverCode FK
        string ifSettleAccounts
    }
    
    BillInfo {
        int id PK
        string billType
        string billCode
        string billState
        date writeDate
    }
```

Sources: [README.md:122-178](), [README.md:183-193]()

## Key Components Implementation

### Controllers

The controllers handle HTTP requests and contain the API endpoints that the frontend interacts with. They are responsible for processing input, calling the appropriate service methods, and returning responses.

Some of the key controllers include:

| Controller | Purpose |
|------------|---------|
| ClearController | Manages the settlement process for freight orders, transportation, and other fees |
| BillInfoController | Handles ticket/bill information operations |
| CargoReceiptController | Manages cargo receipt operations |
| GoodsBillController | Handles goods bill operations |
| DriverController | Manages driver information |
| CustomerController | Handles customer information |

Sources: [README.md:303-339](), [README.md:63-67]()

### Entity Objects

The entity objects represent the database tables and are annotated with JPA annotations. Some key entities include:

1. `User` - Represents system users
2. `GoodsBill` - Represents freight orders with "HY" prefix
3. `CargoReceipt` - Represents transportation contracts with "HZ" prefix
4. `BillInfo` - Contains information about bills/tickets
5. `GoodsBillEvent` - Tracks events in the freight order lifecycle
6. `CustomerReceiptInfo` - Records customer receipt information
7. `CustomerBillClear` - Handles customer bill settlement
8. `DriverClear` - Handles driver settlement

Sources: [README.md:122-178](), [README.md:183-193]()

### Service Layer

The service layer contains the business logic of the application. Services are responsible for implementing business rules, transaction management, and coordinating operations that involve multiple repositories.

Key services include:

1. Settlement services for different types of settlements:
   - Freight order settlement
   - Transportation settlement
   - Cash on delivery settlement
   - Miscellaneous fees settlement

2. Event handling services for tracking and updating the status of freight orders.

3. Customer and driver management services.

Sources: [README.md:63-67](), [README.md:303-339]()

## API Endpoints

The system provides RESTful API endpoints for various operations. The API is documented using Swagger 2.0.

### Settlement API (ClearController)

The settlement API is one of the core APIs in the system, handling different types of settlements:

```mermaid
graph TD
    ClearController["ClearController"] --> GoodsBillClear["Freight Order Settlement"]
    ClearController --> DriverClear["Transportation Settlement"]
    ClearController --> ProxyFeeClear["Cash on Delivery Settlement"]
    ClearController --> ExtraClear["Miscellaneous Fees Settlement"]
    
    GoodsBillClear --> CustomerBillClear["CustomerBillClear Entity"]
    DriverClear --> DriverClearEntity["DriverClear Entity"]
    ProxyFeeClear --> ProxyFeeClearEntity["ProxyFeeClear Entity"]
    ExtraClear --> ExtraClearEntity["ExtraClear Entity"]
```

Sources: [README.md:319-339]()

### Bill Management API

The system provides APIs for managing various types of bills:

1. Goods Bill API - For managing freight orders
2. Cargo Receipt API - For managing transportation contracts
3. Bill Info API - For querying bill information

Sources: [README.md:126-193]()

## Authentication and Authorization

The system implements a Role-Based Access Control (RBAC) model for security:

```mermaid
graph LR
    User["User"] -->|"has"| UserWithGroup["User-Group Association"]
    UserGroup["User Group"] -->|"has"| UserWithGroup
    UserGroup -->|"has"| FunctionWithGroup["Function-Group Association"]
    Function["Function"] -->|"belongs to"| FunctionWithGroup
    
    subgraph "User Authentication"
        User -->|"authenticates"| Authentication["Authentication System"]
    end
    
    subgraph "User Authorization"
        Authentication -->|"checks"| Authorization["Authorization System"]
        Authorization -->|"verifies"| FunctionWithGroup
    end
```

Sources: [README.md:80-83]()

## Error Handling

The system implements global error handling to provide consistent error responses. Common HTTP status codes used include:

- 200: Success
- 400: Bad Request
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found
- 500: Internal Server Error

## Data Flow Patterns

```mermaid
sequenceDiagram
    participant Client
    participant Controller
    participant Service
    participant Repository
    participant Database
    
    Client->>Controller: HTTP Request
    Controller->>Service: Call Service Method
    Service->>Repository: Call Repository Method
    Repository->>Database: Execute Query
    Database-->>Repository: Return Data
    Repository-->>Service: Return Entity
    Service-->>Controller: Return DTO/Model
    Controller-->>Client: HTTP Response (JSON)
```

Sources: [README.md:109-115]()

## Configuration Management

The system uses Spring Boot's standard configuration mechanisms. Configuration is primarily handled through the `application.properties` file, which contains settings for:

1. Database connection properties
2. Hibernate configuration
3. Server port configuration

Sources: [application.properties:1-19]()

## Testing Approach

Although not explicitly detailed in the provided materials, Spring Boot applications typically use:

1. JUnit for unit testing
2. MockMvc for testing controllers
3. MockBean for mocking dependencies
4. Integrated testing using TestRestTemplate

## Deployment Considerations

The application runs on port 9999 and is packaged as a JAR file using Maven. It can be deployed as a standalone application or within a container like Docker.

Sources: [application.properties:19](), [README.md:7-8]()

---

