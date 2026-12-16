# Page: Logistics Management System Overview

# Logistics Management System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive technical overview of the logistics-back system, a Spring Boot application designed for managing various aspects of logistics operations. The system focuses primarily on freight order management, vehicle allocation, delivery tracking, and financial settlement procedures. For detailed information about specific subsystems, please refer to the relevant wiki pages as referenced throughout this document.

## System Architecture

The Logistics Management System implements a front-end/back-end separation architecture, with the backend built on Spring Boot 2.0 and the frontend using Layui2 framework.

### High-level Architecture Diagram

```mermaid
graph TD
    subgraph "Client Layer"
        Client["Browser Client"]
    end
    
    subgraph "Application Layer"
        Server["Spring Boot Application"]
        Controller["Controller Layer"]
        Service["Service Layer"]
        Repository["Repository Layer"]
    end
    
    subgraph "Data Layer"
        Entity["Entity Objects"]
        DS["Druid DataSource"]
        DB[(MySQL Database)]
    end
    
    Client -->|"HTTP Requests"| Server
    Server -->|"MVC Pattern"| Controller
    Controller -->|"Business Logic"| Service
    Service -->|"Data Access"| Repository
    Repository -->|"JPA/Hibernate"| Entity
    Entity -->|"JDBC"| DS
    DS -->|"MySQL Driver"| DB
```

Sources: [README.md:96-98]()

## Core Business Modules

The system is organized into several interconnected modules that collectively manage the logistics operations:

```mermaid
graph TD
    Core["Core Application"] --> OM["Order Management"]
    Core --> VM["Vehicle Management"]
    Core --> SM["Settlement Management"]
    Core --> CSM["Customer Service Management"]
    Core --> AM["Application Management"]
    Core --> SYM["System Management"]
    
    OM -->|"Manages"| Tickets["Ticket Distribution<br/>and Tracking"]
    OM -->|"Manages"| Receiving["Goods Receiving"]
    
    VM -->|"Manages"| Allocation["Vehicle Allocation"]
    VM -->|"Manages"| Drivers["Driver Management"]
    
    SM -->|"Manages"| FreightSettle["Freight Settlement"]
    SM -->|"Manages"| TransportSettle["Transport Settlement"]
    SM -->|"Manages"| CashSettle["Cash on Delivery Settlement"]
    SM -->|"Manages"| MiscSettle["Miscellaneous Fees"]
    
    CSM -->|"Manages"| ArrivalNotify["Arrival Notification"]
    CSM -->|"Manages"| PickupNotify["Pickup Notification"]
    CSM -->|"Manages"| TransitNotify["Transit Notification"]
    
    AM -->|"Manages"| CustomerInfo["Customer Management"]
    AM -->|"Manages"| RouteInfo["Route Management"]
    
    SYM -->|"Manages"| UserGroups["User Group Management"]
    SYM -->|"Manages"| Permissions["Function Permissions"]
```

Sources: [README.md:47-84]()

### Order Management

This module handles the creation and management of freight orders, including ticket distribution and tracking. Orders are generated with a unique identifier prefixed with "HY" and managed through their lifecycle from creation to delivery and settlement.

### Vehicle Management

Responsible for allocating vehicles to freight orders, managing driver information, and tracking transportation contracts (prefixed with "HZ").

### Settlement Management

Handles the financial aspects of the logistics process through four primary settlement types:
- Freight Order Settlement
- Transportation Settlement
- Cash on Delivery Settlement
- Miscellaneous Fees Settlement

### Customer Service Management

Provides notification services to keep customers informed about their shipments, including:
- Arrival notifications
- Pickup notifications
- Transit notifications
- Delivery confirmations

### Application Management

Administers the core reference data of the system:
- Customer information management
- Driver and employee management
- Route and geographic area management

### System Management

Controls system security and user access:
- User group creation and management
- Assignment of functional permissions to user groups
- User authentication and password management

Sources: [README.md:47-84]()

## Freight Order Lifecycle

The system's primary workflow revolves around freight orders that follow a defined lifecycle from creation to settlement:

```mermaid
sequenceDiagram
    participant Customer as "Customer"
    participant System as "Logistics System"
    participant Driver as "Driver"
    participant Receiver as "Receiver"
    
    Customer->>System: Create Freight Order (HY prefix)
    System->>System: Generate Order Number
    System->>System: Update BillInfo
    System->>System: Create GoodsBillEvent (待发)
    
    System->>Driver: Assign to Driver
    System->>System: Generate Transportation Contract (HZ prefix)
    
    Driver->>System: Confirm Delivery Start
    Driver->>Receiver: Deliver Goods
    
    alt Direct Delivery
        Driver->>System: Submit Arrival Receipt
        System->>Customer: Notify Arrival
        System->>Receiver: Notify Pickup
        Receiver->>System: Submit Customer Receipt
        System->>Customer: Notify Delivery Complete
    else Transit Required
        Driver->>System: Submit Transit Information
        System->>Customer: Transit Notification
        System->>Receiver: Transit Notification
        Receiver->>System: Submit Customer Receipt
        System->>Customer: Notify Delivery Complete
    end
    
    System->>System: Process Settlement
```

Sources: [README.md:91-182]()

## Document Model

The system revolves around two primary document types:

1. **Freight Orders (货运单)** - Identified by HY prefix
2. **Transportation Contracts (货运回执单)** - Identified by HZ prefix

These documents move through various states in the system as represented by the `BillInfo` and associated event tracking entities.

```mermaid
classDiagram
    class GoodsBill {
        goodsBillCode: String
        customer: Customer
        receiver: Customer
        fee: Double
        insuranceFee: Double
        validity: String
        ifAudit: String
        ifSettleAccounts: String
    }
    
    class CargoReceipt {
        goodsRevertBillCode: String
        driver: Driver
        allCarriage: Double
        insurance: Double
        startCarryTime: Date
        predeliveryTime: Date
        ifSettlements: String
    }
    
    class BillInfo {
        billType: String
        billCode: String
        billState: String
        writeDate: Date
    }
    
    class GoodsBillEvent {
        goodsBillId: String
        eventName: String
        remark: String
        occurTime: Date
    }
    
    GoodsBill "1" -- "1" CargoReceipt
    GoodsBill "1" -- "1" BillInfo
    CargoReceipt "1" -- "1" BillInfo
    GoodsBill "1" -- "*" GoodsBillEvent
```

Sources: [README.md:127-178]()

## Settlement System

The settlement system is a critical component that handles the financial reconciliation for different aspects of the logistics process:

```mermaid
graph TD
    subgraph "Settlement Management"
        FOSController["CustomerBillClearController"]
        TSController["DriverClearController"]
        CODSController["ProxyFeeClearController"]
        MFSController["ExtraClearController"]
    end
    
    subgraph "Settlement Entities"
        CustomerBillClear
        DriverClear
        ProxyFeeClear
        ExtraClear
    end
    
    subgraph "Associated Documents"
        GoodsBill
        CargoReceipt
    end
    
    FOSController -->|"updates"| CustomerBillClear
    TSController -->|"updates"| DriverClear
    CODSController -->|"updates"| ProxyFeeClear
    MFSController -->|"creates"| ExtraClear
    
    CustomerBillClear -->|"references"| GoodsBill
    DriverClear -->|"references"| CargoReceipt
    ProxyFeeClear -->|"references"| GoodsBill
```

Sources: [README.md:316-356]()

### Freight Order Settlement

Handles settlement with shipping customers:
- Processes billing for goods transportation
- Calculates fees: base charges + insurance - discounts
- Compares received amounts against expected amounts

### Transportation Settlement

Manages payments to drivers:
- Calculates transportation fees, loading fees, and additional fees
- Tracks advance payments and balances due
- Updates transportation contract status upon settlement

### Cash on Delivery Settlement

Processes transactions where drivers collect payment on delivery:
- Tracks collected amounts
- Calculates commission based on predefined rates
- Reconciles commission payments

### Miscellaneous Fees Settlement

Handles additional costs:
- Loading/unloading fees
- Storage fees
- Other incidental expenses

Sources: [README.md:316-349]()

## User Management and Security

The system implements a role-based access control model with user groups and function permissions:

```mermaid
graph LR
    subgraph "User Security Model"
        User -->|"belongs to"| UserGroup
        UserGroup -->|"has"| FunctionPermissions
    end
    
    subgraph "Database Entities"
        UserTable["user"]
        GroupTable["usergroup"]
        UserWithGroupTable["userwithgroup"]
        FunctionTable["function_"]
        FuncWithGroupTable["functionwithgroup"]
    end
    
    User -.->|"stored in"| UserTable
    UserGroup -.->|"stored in"| GroupTable
    User -->|"mapped via"| UserWithGroupTable
    UserGroup -->|"mapped via"| UserWithGroupTable
    FunctionPermissions -.->|"stored in"| FunctionTable
    UserGroup -->|"permissions mapped via"| FuncWithGroupTable
    FunctionPermissions -->|"permissions mapped via"| FuncWithGroupTable
```

Sources: [README.md:625-657]()

## Technical Stack

The Logistics Management System is built with the following technologies:

| Component | Technology |
|-----------|------------|
| Framework | Spring Boot 2.0.2.RELEASE |
| Database | MySQL 8.0.11 |
| ORM | Spring Data JPA / Hibernate |
| Data Source | Druid |
| Documentation | Swagger 2 |
| Frontend | Layui 2.3.0 |

The system follows a standard Spring Boot application structure:
- Controllers handle HTTP requests
- Services contain business logic
- Repositories manage data access
- Entities map to database tables

Sources: [README.md:92-118]()

## Geographic Service Management

The system includes functionality for managing logistics routes and service areas, particularly focused on the Yangtze River Delta region:

```mermaid
graph LR
    subgraph "Geographic Data Model"
        City
        Area["Service Area"]
        Route["Transportation Route"]
    end
    
    City -->|"has"| Area
    City -->|"start point"| Route
    City -->|"end point"| Route
    Area -->|"influences costs on"| Route
```

The system calculates optimal routes and determines transit points based on geographic service areas using depth-first search (DFS) algorithms.

Sources: [README.md:612-624]()

## Monitoring and Analysis

The system provides various analytical reports for business intelligence:
- Customer shipping volume rankings
- Driver performance metrics
- Vehicle cost analysis
- Route profitability analysis
- Expected vs. actual delivery metrics

For more detailed information about analysis capabilities, see [Monitoring and Analysis](#1.1).

Sources: [README.md:398-401]()

This wiki page provides a high-level overview of the Logistics Management System. For more detailed information about specific modules and functionalities, please refer to the relevant wiki pages referenced throughout this document.

---

# Page: System Features and Modules

# System Features and Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a detailed overview of the main functional modules within the logistics management system. It covers the core business processes from freight order creation through delivery and settlement, describing how each module supports the logistics operations. For information about the technology stack used in this system, see [Technology Stack](#1.2).

## System Overview

The logistics management system is designed to manage the complete lifecycle of logistics operations, from creating freight orders to final settlement. It provides a comprehensive solution for managing tickets, allocating vehicles, tracking arrivals, handling transit, processing settlements, providing customer service, and performing administrative functions.

### Core Module Architecture

**Diagram: High-Level System Module Architecture**

```mermaid
graph TD
    subgraph "Logistics Management System"
        OM["Order Management"]
        VM["Vehicle Management"]
        AM["Arrival Management"]
        TM["Transit Management"]
        SM["Settlement Management"]
        CS["Customer Service"]
        MA["Monitoring & Analysis"]
        CA["Cost Accounting"]
        APM["Application Management"]
        SYM["System Management"]
    end

    OM --> |"Creates freight orders"| VM
    VM --> |"Assigns vehicles"| AM
    AM --> |"Records arrivals"| SM
    AM -.-> |"May require"| TM
    TM --> |"Records transit"| SM
    AM --> |"Triggers notifications"| CS
    TM --> |"Triggers notifications"| CS
    SM --> |"Provides data for"| MA
    SM --> |"Inputs for"| CA
    APM --> |"Supports"| OM
    APM --> |"Supports"| VM
    APM --> |"Supports"| TM
    SYM --> |"Controls access to"| OM
    SYM --> |"Controls access to"| VM
    SYM --> |"Controls access to"| AM
    SYM --> |"Controls access to"| TM
    SYM --> |"Controls access to"| SM
    SYM --> |"Controls access to"| CS
    SYM --> |"Controls access to"| MA
    SYM --> |"Controls access to"| CA
    SYM --> |"Controls access to"| APM
```

Sources: [README.md:46-83]()

## Detailed Module Descriptions

### 1. Ticket Management (票据管理)

The ticket management module handles the distribution and querying of bill documents. It allows operators to assign drivers to freight bills and track historical billing information.

#### Key Functions:
- **Ticket Distribution**: Assigns drivers to freight bills, updating status to "awaiting transport" and "awaiting vehicle"
- **Ticket Query**: Retrieves historical bill records

Sources: [README.md:47-52]()

### 2. Receiving Management (接货管理)

This module manages the creation and tracking of freight bills. It generates unique freight bill codes with the "HY" prefix and handles the entire lifecycle of cargo receipt documentation.

#### Key Functions:
- **Freight Bill Creation**: Generates unique freight bill codes and creates freight order records
- **Freight Bill Query**: Allows searching and viewing of freight bills with various statuses (pending, in-transit, unsettled, all)

**Diagram: Freight Bill Creation Process**

```mermaid
sequenceDiagram
    participant User as "Staff User"
    participant System as "System"
    participant DB as "Database"
    
    User->>System: Enter freight bill details
    System->>System: Generate unique "HY" prefix code
    System->>DB: Save GoodsBill with "invalid" status
    System->>DB: Create BillInfo record (type="freight bill", state="filled")
    System->>DB: Create GoodsBillEvent (status="pending")
    System->>User: Display confirmation
    User->>System: Add cargo details
    System->>DB: Update GoodsBill (validity="valid", audit="audited")
    System->>DB: Generate unique "HZ" receipt code
    System->>User: Freight bill created successfully
```

Sources: [README.md:143-193]()

### 3. Vehicle Allocation (配车管理)

The vehicle allocation module handles the assignment of vehicles and drivers to freight orders. It creates transportation contracts with unique "HZ" prefixed codes and manages the vehicle allocation process.

#### Key Functions:
- **Transportation Contract Creation**: Creates transportation contracts linking freight bills to specific drivers
- **Transportation Contract Query**: Allows viewing contracts in different states (not issued, not arrived, unsettled, all)

Sources: [README.md:228-266]()

### 4. Arrival Management (到货管理)

This module manages the arrival process, including driver arrival receipts and customer pickup receipts. It updates the status of freight bills and transportation contracts when goods arrive at their destination.

#### Key Functions:
- **Driver Arrival Receipt**: Records when a driver delivers goods to the destination
- **Customer Arrival Receipt**: Records when a customer receives the goods

When a driver submits an arrival receipt, the system updates both the freight bill and transportation contract to "unsettled" status, enabling the customer service module to send arrival notifications.

Sources: [README.md:270-289]()

### 5. Transit Management (中转管理)

The transit management module handles the transfer of goods through intermediate locations. It manages transit company information and records transit details for goods that require transferring.

#### Key Functions:
- **Transit Company Management**: Maintains information about partner transit companies
- **Transit Information Recording**: Documents details of goods in transit

**Diagram: Transit Process Flow**

```mermaid
graph LR
    A["Initial Arrival"] --> B["Transit Decision"]
    B -->|"Direct Delivery"| C["Customer Receipt"]
    B -->|"Needs Transit"| D["Transit Information Entry"]
    D --> E["Transit Company Assignment"]
    E --> F["Transit Notification"]
    F --> G["Transit Completion"]
    G --> C
    C --> H["Settlement"]
```

Sources: [README.md:293-314]()

### 6. Settlement Management (结算管理)

This comprehensive module handles all financial settlements related to freight operations. It includes four main settlement types and manages the complete payment lifecycle.

#### Key Functions:
- **Freight Bill Settlement**: Settles payments with shipping customers
- **Transportation Settlement**: Handles driver payments for transportation services
- **COD (Cash on Delivery) Settlement**: Manages proxy fee collection for COD shipments
- **Miscellaneous Fees Settlement**: Handles additional expenses like loading/unloading fees

**Diagram: Settlement System Components**

```mermaid
graph TD
    subgraph "Settlement Management"
        FOS["Freight Order Settlement"]
        TS["Transportation Settlement"]
        CODS["Cash on Delivery Settlement"]
        MFS["Miscellaneous Fees Settlement"]
    end
    
    FOS -->|"updates"| CL["CustomerBillClear Entity"]
    TS -->|"updates"| DC["DriverClear Entity"]
    CODS -->|"updates"| PFC["ProxyFeeClear Entity"]
    MFS -->|"creates"| EC["ExtraClear Entity"]
    
    CL --> DB[(Database)]
    DC --> DB
    PFC --> DB
    EC --> DB
    
    CC["ClearController API"] -->|"manages"| FOS
    CC -->|"manages"| TS
    CC -->|"manages"| CODS
    CC -->|"manages"| MFS
```

Sources: [README.md:317-357]()

### 7. Customer Service (客户服务)

The customer service module handles all customer notifications throughout the logistics process. It ensures timely communication with both senders and recipients about shipment status.

#### Key Functions:
- **Arrival Notification**: Notifies senders when goods arrive at the destination
- **Pickup Notification**: Notifies recipients that goods are ready for pickup
- **Transit Notification**: Informs both parties when goods are in transit
- **Pickup Completion Notification**: Confirms to senders that goods have been picked up

Each notification is recorded in the system for tracking and auditing purposes.

Sources: [README.md:367-396]()

### 8. Monitoring and Analysis (监控分析)

This module provides analytical capabilities for business intelligence. It includes:

- **Expected Arrivals vs. Actual**: Identifies shipments that haven't arrived on schedule
- **Unclaimed Goods**: Tracks goods not picked up within three days of arrival
- **Customer Volume Ranking**: Analyzes shipping volume by customer
- **Driver Volume Ranking**: Ranks drivers by transportation volume
- **Vehicle Cost Statistics**: Calculates operating costs by vehicle
- **Business Analysis Reports**: Analyzes business transactions
- **Route Cost Analysis**: Evaluates costs for specific transportation routes

Sources: [README.md:358-363]()

### 9. Cost Accounting (成本核算)

This module handles financial accounting for the logistics operation. It tracks income and expenses and generates monthly financial reports.

#### Key Functions:
- **Business Income Management**: Tracks transportation fees and insurance income
- **Non-business Income Management**: Records miscellaneous income
- **Wage Management**: Manages employee salary information
- **Financial Expense Management**: Tracks financial costs
- **Operational Expense Management**: Records loading/unloading and transportation expenses
- **Administrative Expense Management**: Manages office, rent, utilities, and other administrative costs
- **Monthly Report Generation**: Compiles data into monthly financial summaries

Sources: [README.md:403-587]()

### 10. Application Management (应用管理)

This module handles the management of core entities in the system, including customers, drivers, routes, and employees.

#### Key Functions:
- **Customer Management**: Maintains customer information
- **Driver Management**: Manages driver details and qualifications
- **Route Management**: Maintains transportation routes and calculates optimal paths using depth-first search (DFS)
- **Employee Management**: Handles staff information

**Diagram: Application Management Entity Relationships**

```mermaid
graph TD
    subgraph "Application Management"
        CM["Customer Management"]
        DM["Driver Management"]
        RM["Route Management"]
        EM["Employee Management"]
    end
    
    CM --> C["Customer Entity"]
    DM --> D["Driver Entity"]
    RM --> R["Route Entity"]
    RM --> CR["City Range Entity"]
    EM --> E["Employee Entity"]
    
    C --> GF["Freight Orders (GoodsBill)"]
    D --> TR["Transportation Receipts (CargoReceipt)"]
    R --> GF
    R --> TR
    E --> GF
```

Sources: [README.md:589-624]()

### 11. System Management (系统管理)

The system management module handles user authentication, authorization, and system configuration. It implements role-based access control through user groups and function permissions.

#### Key Functions:
- **User Group Creation**: Creates and manages user groups (departments)
- **User Group Information Management**: Modifies user group details
- **Function Permission Assignment**: Assigns system functions to user groups
- **Password Management**: Allows users to change their passwords

**Diagram: User Authorization System**

```mermaid
graph TD
    U["User"] -->|"belongs to"| UG["User Group"]
    UG -->|"has access to"| F["Functions"]
    
    U -.->|"stored in"| UT["user table"]
    UG -.->|"stored in"| GT["usergroup table"]
    F -.->|"stored in"| FT["function_ table"]
    
    U -->|"mapped via"| UWG["userwithgroup table"]
    UG -->|"mapped via"| UWG
    
    UG -->|"permissions mapped via"| FWG["functionwithgroup table"]
    F -->|"permissions mapped via"| FWG
```

Sources: [README.md:625-656]()

## Document Flow Process

The following diagram illustrates the complete lifecycle of freight documents in the system, showing how they flow through different modules:

**Diagram: Freight Document Lifecycle**

```mermaid
graph LR
    subgraph "Document Creation"
        GBC["GoodsBill Creation (HY-prefix)"]
    end
    
    subgraph "Vehicle Allocation"
        TD["Ticket Distribution"]
        TC["Transportation Contract (HZ-prefix)"]
    end
    
    subgraph "Transport & Arrival"
        DA["Driver Arrival"]
        TI["Transit Information"]
        CR["Customer Receipt"]
    end
    
    subgraph "Notifications"
        AN["Arrival Notification"]
        TN["Transit Notification"]
        PN["Pickup Notification"]
        PCN["Pickup Completion Notification"]
    end
    
    subgraph "Settlement"
        FBS["Freight Bill Settlement"]
        TS["Transportation Settlement"]
        CODS["COD Settlement"]
        MFS["Misc Fees Settlement"]
    end
    
    GBC -->|"creates freight bill"| TD
    TD -->|"assigns driver"| TC
    TC -->|"driver delivers"| DA
    DA -->|"direct delivery"| CR
    DA -->|"needs transit"| TI
    TI -->|"transfers goods"| CR
    
    DA -->|"triggers"| AN
    TI -->|"triggers"| TN
    CR -->|"triggers"| PN
    CR -->|"customer picks up"| PCN
    
    PCN -->|"enables"| FBS
    PCN -->|"enables"| TS
    PCN -->|"if COD"| CODS
    PCN -->|"if additional fees"| MFS
```

Sources: [README.md:86-89]()

This comprehensive documentation provides an overview of all major modules in the logistics management system, illustrating how they work together to support the complete freight lifecycle from order creation to final settlement.

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/main/resources/application.properties](src/main/resources/application.properties)

</details>



This page provides a comprehensive overview of the technologies, frameworks, and architectural components used in the logistics-back system. It details the backend technologies, database configuration, and system architecture that developers need to understand when working with the codebase. For information about system features and modules, see [System Features and Modules](#1.1).

## Backend Technologies

### Spring Boot & Spring Framework

The logistics-back system is built on Spring Boot 2.0.2, which provides a production-ready framework for rapid application development. The system implements a classic Spring architecture with the following components:

- **Spring MVC**: Handles HTTP requests and responses through Controller classes
- **Spring Core**: Provides core functionality like dependency injection and inversion of control
- **Spring Data JPA**: Simplifies data access layer implementation

Sources: [README.md:5-8](), [README.md:96-97](), [README.md:109-111]()

### Data Access Layer

The data access layer leverages several technologies:

- **Spring Data JPA**: Provides repository abstractions that eliminate boilerplate code
- **Hibernate ORM**: Serves as the JPA implementation for object-relational mapping
- **Druid**: Acts as the connection pool and DataSource implementation

Notable features in the data access layer:

- Simplified data operations through naming conventions in repository interfaces
- Physical naming strategy configured to handle table and column naming conventions
- MySQL57InnoDBDialect configured for MySQL compatibility

Sources: [README.md:113-114](), [application.properties:6](), [application.properties:14-17]()

### Database Configuration

The system uses MySQL as its database with the following configuration:

```properties
spring.datasource.url = jdbc:mysql://127.0.0.1:3306/logistics?characterEncoding=utf8&useSSL=false
spring.datasource.username = root
spring.datasource.password = root
spring.datasource.driver-class-name = com.mysql.jdbc.Driver
spring.datasource.type = com.alibaba.druid.pool.DruidDataSource
```

JPA configuration includes:

```properties
spring.jpa.database = MYSQL
spring.jpa.show-sql = true
spring.jpa.hibernate.ddl-auto = update
spring.jpa.hibernate.naming.physical-strategy = org.springframework.boot.orm.jpa.hibernate.SpringPhysicalNamingStrategy
spring.jpa.properties.hibernate.dialect = org.hibernate.dialect.MySQL57InnoDBDialect
```

The application runs on port 9999.

Sources: [application.properties:1-19]()

## Frontend Technologies

The frontend is built with Layui 2, a modular JavaScript framework and UI library. While this repo contains the backend code, the frontend code is in a separate repository to maintain separation of concerns.

Sources: [README.md:3](), [README.md:34](), [README.md:101-106]()

## API Documentation

The system utilizes Swagger 2.0 for API documentation, which automatically:

- Scans Controller classes for RequestMapping annotations
- Generates interactive API documentation
- Provides a testing interface for endpoints

Sources: [README.md:115-116]()

## System Architecture

### Technical Architecture Diagram

```mermaid
graph TD
    subgraph "Client Layer"
        Browser["Browser Client"]
    end
    
    subgraph "Application Layer"
        SpringBoot["Spring Boot Server (Port 9999)"]
        Controller["Controller Layer"]
        Service["Service Layer"]
        Repository["Repository Layer"]
    end
    
    subgraph "Data Layer"
        Entity["Entity Objects"]
        DS["Druid DataSource"]
        DB["MySQL Database"]
    end
    
    subgraph "Configuration"
        AppProperties["application.properties"]
    end
    
    Browser -->|"HTTP Requests"| SpringBoot
    SpringBoot -->|"Routes Requests"| Controller
    Controller -->|"Business Logic"| Service
    Service -->|"Data Access"| Repository
    Repository -->|"JPA/Hibernate"| Entity
    Entity -->|"JDBC"| DS
    DS -->|"MySQL Driver"| DB
    
    AppProperties -.->|"Configures"| SpringBoot
    AppProperties -.->|"Configures"| DS
    AppProperties -.->|"Configures"| Entity
```

Sources: [application.properties:1-19](), [README.md:109-111]()

### Component Architecture

```mermaid
graph LR
    subgraph "Frontend"
        Layui["Layui2 UI Framework"]
    end
    
    subgraph "Backend (SpringBoot)"
        Controllers["Controllers"]
        Services["Service Implementations"]
        Repositories["Spring Data JPA Repositories"]
        Entities["Entity Classes"]
    end
    
    subgraph "Database"
        MySQL["MySQL Database"]
    end
    
    Layui -->|"AJAX/REST Calls"| Controllers
    Controllers -->|"Delegate to"| Services
    Services -->|"Use"| Repositories
    Repositories -->|"CRUD Operations"| Entities
    Entities -->|"Persist via Hibernate"| MySQL
    
    Controllers -->|"@RequestMapping"| SwaggerAPI["Swagger API Docs"]
```

Sources: [README.md:37-46](), [README.md:101-116]()

### Core Application Architecture

The logistics-back system follows a layered architecture pattern:

| Layer | Description | Key Components |
|-------|-------------|----------------|
| Controller | Handles HTTP requests and responses | REST controllers with RequestMapping annotations |
| Service | Contains business logic | Service interfaces and implementations |
| Repository | Data access layer | Spring Data JPA repositories |
| Entity | Domain model | JPA entity classes |
| Data Source | Connection pooling | Druid DataSource |
| Database | Data storage | MySQL database |

Sources: [README.md:109-114](), [application.properties:1-19]()

## Deployment Information

The logistics-back system is configured to run on port 9999. The deployment environment requires:

- JDK 8 or higher
- MySQL 8.0.11 or compatible version
- Maven 3.5.2 or higher for building

Sources: [README.md:94-98](), [application.properties:19]()

## Development Environment

The recommended development environment includes:

- Spring Tool Suite 3.9.4 or similar IDE
- Windows 10 or compatible operating system
- MySQL 8.0.11
- Maven 3.5.2

Sources: [README.md:92-98]()

## Special Technical Features

1. **Simplified Repository Pattern**: The system utilizes Spring Data JPA's naming convention to eliminate the need for explicit repository implementation.

2. **Druid Connection Pool**: Alibaba's Druid provides robust connection pooling with monitoring capabilities.

3. **Automatic API Documentation**: Swagger automatically generates API documentation from controller annotations.

4. **Frontend-Backend Separation**: The system follows a clean architecture with separately deployable frontend and backend.

Sources: [README.md:113-116](), [application.properties:6](), [README.md:101-106]()

---

# Page: Freight Order Lifecycle

# Freight Order Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the complete lifecycle of freight orders in the logistics management system, from creation to settlement. It covers the key document types, their states, and how they transition through the system.

For information about settlement processing specifically, see [Settlement and Clearing](#2.3).

## Overview

The freight order lifecycle represents the end-to-end process of managing cargo shipments in the logistics system. It begins with order creation and ends with financial settlement after successful delivery.

```mermaid
flowchart LR
    Create["Order Creation\n(填写接货单)"] -->|generates| GoodsBill["Goods Bill\n(HY-prefix)"]
    GoodsBill -->|assigned to driver| Distribution["Ticket Distribution\n(票据分发)"]
    Distribution -->|creates| Contract["Transportation Contract\n(HZ-prefix)"]
    Contract -->|driver completes delivery| DriverArrival["Driver Arrival\n(司机到货回执)"]
    
    DriverArrival -->|if needed| Transit["Transit Information\n(中转信息)"]
    Transit -->|notification| TransitCallback["Transit Callback\n(中转回告)"]
    
    DriverArrival -->|direct delivery| CustomerReceipt["Customer Arrival Receipt\n(客户到货回执)"]
    TransitCallback -->|completes transit| CustomerReceipt
    
    CustomerReceipt -->|notification| PickupCallback["Pickup Callback\n(提货回告)"]
    PickupCallback -->|complete| Settlement["Settlement Processing\n(结算管理)"]
```

Sources:
- [README.md:88-89]()
- [README.md:120-147]()
- [README.md:267-282]()

## Key Document Types

The freight order lifecycle centers around two primary document types:

1. **Goods Bill (货运单)** - Prefix: `HY`
   - Created when a customer requests a shipment
   - Contains shipment details, payment terms, and customer information
   
2. **Transportation Contract (运输合同/货运回执单)** - Prefix: `HZ`
   - Created when a driver is assigned to transport the goods
   - Contains transportation details, driver information, and delivery terms

Each document has a unique identifier generated with its respective prefix followed by a random code.

Sources:
- [README.md:152-160]()
- [README.md:184-189]()

## Document Status Transitions

Both document types go through several status transitions throughout the lifecycle:

| Status | Chinese Term | Description |
|--------|-------------|-------------|
| Created | 已填 | Document has been created but not yet processed |
| Waiting | 待发 | Ready to be assigned/dispatched |
| In Progress | 未到 | Assigned but not yet completed |
| Unresolved | 未结 | Delivered but not yet settled |
| Completed | 已结 | Fully processed and settled |
| Void | 作废 | Cancelled or deleted |

Sources:
- [README.md:166-178]()
- [README.md:210-222]()
- [README.md:258-262]()

## Detailed Lifecycle Phases

### 1. Order Creation (接货管理)

The lifecycle begins when a staff member creates a Goods Bill contract:

```mermaid
flowchart TD
    Start(["Start"]) -->|Staff creates| GoodsBill["Goods Bill (HY-prefix)"]
    GoodsBill -->|Auto-generate| GoodsBillCode["Goods Bill Code\nFormat: HY + random numbers"]
    GoodsBillCode -->|Set initial state| InitialState["Status: 已填 (Created)\nValidity: 无效 (Invalid)\nAudit: 未审核 (Not audited)\nSettlement: 未结账 (Not settled)"]
    InitialState -->|Create event| GoodsBillEvent["GoodsBillEvent\nEvent name: 待发 (Waiting)\nRemark: 单据已填 (Document created)"]
    GoodsBillEvent -->|Create bill info| BillInfo["BillInfo\nType: 货运单 (Goods Bill)\nState: 已填 (Created)"]
    BillInfo -->|Add goods| AddGoods["Add Goods Information"]
    AddGoods -->|Generate receipt| RevertBill["Generate Goods Revert Bill\nID: HZ + random numbers"]
    RevertBill -->|Update status| UpdateBill["Update Goods Bill\nValidity: 有效 (Valid)\nAudit: 审核 (Audited)"]
    UpdateBill --> End(["End"])
```

Sources:
- [README.md:143-146]()
- [README.md:152-193]()

### 2. Ticket Distribution (票据分发)

After order creation, the system assigns drivers to goods bills:

```mermaid
flowchart LR
    Start(["Start"]) -->|Select goods bill| Selection["Select Goods Bill for Distribution"]
    Selection -->|Assign driver| Assignment["Assign Driver to Goods Bill"]
    Assignment -->|Update status| StatusUpdate["Update Bill Status:\n- 未到运单 (Order Not Arrived)\n- 未到车辆 (Vehicle Not Arrived)"]
    StatusUpdate -->|Update shipping time| ShippingTime["Update Shipping Time"]
    ShippingTime --> End(["End"])
```

Sources:
- [README.md:128-130]()

### 3. Transportation Contract (配车管理)

After ticket distribution, the transportation contract is created:

```mermaid
flowchart TD
    Start(["Start"]) -->|Select unassigned bills| Selection["Select Unassigned Goods Bills"]
    Selection -->|Create contract| CreateContract["Create Transportation Contract (HZ-prefix)"]
    CreateContract -->|Set contract status| StatusSet["Set Status: 未出合同 (Contract Not Issued)"]
    StatusSet -->|Create bill info| BillInfo["Create BillInfo\nType: 货运回执单\nState: 已填"]
    BillInfo --> End(["End"])
```

Sources:
- [README.md:233-245]()

### 4. Arrival Management (到货管理)

When goods arrive at the destination:

```mermaid
flowchart TD
    Start(["Start"]) -->|Driver delivers| DriverArrival["Driver Fills Arrival Receipt"]
    DriverArrival -->|Update status| StatusUpdate["Update Goods Bill and Receipt\nStatus: 未结 (Unresolved)"]
    StatusUpdate -->|Customer notification| Notification["Customer Service: Arrival Notification"]
    
    Notification -->|Check if transit needed| Decision{"Transit\nRequired?"}
    Decision -->|Yes| Transit["Create Transit Information"]
    Decision -->|No| CustomerReceipt["Customer Fills Arrival Receipt"]
    
    Transit -->|Update transit info| TransitCallback["Transit Callback Notification"]
    TransitCallback --> CustomerReceipt
    
    CustomerReceipt -->|Update status| FinalStatus["Customer Receipt Complete"]
    FinalStatus -->|Pickup notification| PickupCallback["Pickup Callback Notification"]
    PickupCallback --> End(["End"])
```

Sources:
- [README.md:267-282]()
- [README.md:284-307]()

### 5. Settlement Processing (结算管理)

The final phase is settlement, which occurs after successful delivery:

```mermaid
flowchart LR
    Start(["Start"]) -->|Check settlement type| SettlementType{"Settlement\nType"}
    
    SettlementType -->|Goods Bill| GBSettlement["Goods Bill Settlement\n(货运单结算)"]
    SettlementType -->|Transportation| TransportSettlement["Transportation Settlement\n(运输结算)"]
    SettlementType -->|COD| CODSettlement["Cash on Delivery Settlement\n(代收货款结算)"]
    SettlementType -->|Miscellaneous| MiscSettlement["Miscellaneous Fees Settlement\n(其他杂费结算)"]
    
    GBSettlement -->|Update status| GBComplete["Update to: 已结运单\n(Settled Order)"]
    TransportSettlement -->|Update status| TransComplete["Update to: 已结合同\n(Settled Contract)"]
    CODSettlement -->|Update status| CODComplete["Update to: 已结代收货款\n(Settled COD)"]
    MiscSettlement -->|Create record| MiscComplete["Create Settlement Record"]
    
    GBComplete --> End(["End"])
    TransComplete --> End
    CODComplete --> End
    MiscComplete --> End
```

Sources:
- [README.md:316-351]()

## Business Rules and Edge Cases

### Document Deletion/Cancellation

When a document needs to be deleted or canceled:

1. For Goods Bills:
   - Cannot be physically deleted from the database
   - Status is updated to "作废" (Void)
   - A new event is created with event name "删除货运单"

2. For Transportation Contracts:
   - Similar to goods bills, they cannot be physically deleted
   - Status is updated to "作废" (Void)
   - Bill information state is set to "作废"

Sources:
- [README.md:210-222]()
- [README.md:258-263]()

### Settlement Conditions

1. **Goods Bill Settlement:**
   - Settled when: Amount + Insurance - Deductions = Received Amount
   - Otherwise remains in "未结运单" (Unresolved) status

2. **Transportation Settlement:**
   - Settled when: Transportation Fee + Loading Fee + Additional Fee = Paid Amount
   - Otherwise remains in "未结合同" (Unresolved Contract) status

3. **COD Settlement:**
   - Settled when: Commission Rate * Actual Received Payment = Received Commission
   - Special cases: If Commission Rate > 0 and Actual Received = 0, or if Expected Commission ≠ 0
   - Otherwise remains in "未结代收货款" (Unresolved COD) status

Sources:
- [README.md:316-347]()

## Code Implementation Details

The Freight Order Lifecycle is implemented through several controllers and service classes that manage the different stages of the process:

- **Order Creation:** Handled by creating `GoodsBill` entities with auto-generated `HY`-prefixed codes
- **Ticket Distribution:** Updates the status of existing orders and assigns drivers
- **Transportation Contract:** Creates `CargoReceipt` entities with auto-generated `HZ`-prefixed codes
- **Arrival Management:** Updates status through `GoodsBillEvent` entries
- **Settlement:** Managed by the `ClearController` which handles different types of settlements

Status tracking is maintained through the `BillInfo` and `GoodsBillEvent` entities which track the state changes of documents throughout their lifecycle.

Sources:
- [README.md:151-178]()
- [README.md:183-193]()
- [README.md:214-222]()
- [README.md:240-245]()
- [README.md:324-347]()

## Entity Relationships

The following diagram shows the key entities involved in the freight order lifecycle and their relationships:

```mermaid
erDiagram
    GoodsBill ||--o{ GoodsBillEvent : "tracked by"
    GoodsBill ||--|| BillInfo : "has status"
    GoodsBill ||--o{ CargoReceipt : "assigned to"
    CargoReceipt ||--|| BillInfo : "has status"
    
    GoodsBill {
        string goodsBillCode "HY-prefixed"
        string validity
        string ifAudit
        string ifSettleAccounts
    }
    
    CargoReceipt {
        string goodsRevertBillCode "HZ-prefixed"
        string carriage
        string insurance
        date signTime
    }
    
    GoodsBillEvent {
        string goodsBillId
        string eventName
        string remark
        date occurTime
    }
    
    BillInfo {
        string billType
        string billCode
        string billState
        date writeDate
    }
    
    CustomerBillClear {
        string goodsBillCode
        double balance
        date balanceDate
    }
    
    DriverClear {
        string goodsRevertBillId
        double balance
        date balanceDate
    }
```

Sources:
- [README.md:152-178]()
- [README.md:184-193]()
- [README.md:324-347]()

---

# Page: Order Creation and Receiving

# Order Creation and Receiving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the order creation and receiving process within the Logistics Management System. It covers the initial stages of the freight order lifecycle, from creating a new freight order to receiving goods for transport. For information about the subsequent stages in the freight order lifecycle, such as transportation and delivery, see [Transportation and Delivery](#2.2). For settlement processes, see [Settlement and Clearing](#2.3).

## Overview

The order creation and receiving process represents the starting point of the logistics workflow. It involves creating a freight order contract (货运单), recording details about the goods to be transported, and generating the necessary documentation for tracking the shipment throughout its lifecycle.

```mermaid
flowchart TD
    Start["Start Order Process"] --> CreateOrder["Create Freight Order Contract"]
    CreateOrder --> GenerateHYCode["Generate Unique HY-prefix Code"]
    GenerateHYCode --> RecordGoods["Record Goods Information"]
    RecordGoods --> GenerateHZCode["Generate Unique HZ-prefix Receipt Code"]
    GenerateHZCode --> UpdateStatus["Update Order Status to Valid"]
    UpdateStatus --> End["Order Ready for Transportation"]
```

Sources: [README.md:142-147]()

## Key Components

The order creation and receiving process involves several key entities and their relationships:

```mermaid
graph LR
    GoodsBill["GoodsBill (货运单)"] --> BillInfo["BillInfo (票据信息)"]
    GoodsBill --> GoodsBillEvent["GoodsBillEvent (货运单事件)"]
    GoodsBill --> CargoReceiptDetail["CargoReceiptDetail (货运回执明细)"]
    
    Customer["Customer (客户信息)"] --> GoodsBill
    Employee["Employee (职员信息)"] --> GoodsBill
```

Sources: [README.md:142-147](), [README.md:147-178]()

## Process Details

### 1. Creating a Freight Order

When a customer requests to ship goods, a logistics staff member creates a freight order by filling out a contract form. This form includes:

- Customer information (sender and receiver details)
- Goods information
- Shipping details
- Fee information

The system automatically does the following:

1. Generates a unique freight order code with "HY" prefix
2. Sets initial status values:
   - Validity: "无效" (Invalid)
   - Audit status: "未审核" (Not audited)
   - Settlement status: "未结账" (Not settled)

```mermaid
sequenceDiagram
    actor Staff
    participant System
    participant Database
    
    Staff->>System: Input freight order details
    System->>System: Generate unique HY-prefix code
    System->>System: Set initial status values
    System->>Database: Save GoodsBill
    System->>Database: Create BillInfo (type="货运单", state="已填")
    System->>Database: Create GoodsBillEvent (eventName="待发")
    System->>Staff: Display confirmation
```

Sources: [README.md:152-178]()

### 2. Recording Goods Information

After creating the freight order, the staff member records detailed information about the goods to be transported:

- Item description
- Quantity
- Weight
- Volume
- Value
- Special handling requirements

Once the goods information is recorded, the system:

1. Generates a unique receipt code with "HZ" prefix
2. Updates the freight order status to "有效" (Valid) and "已审核" (Audited)

```mermaid
sequenceDiagram
    actor Staff
    participant System
    participant Database
    
    Staff->>System: Input goods details
    System->>System: Generate unique HZ-prefix code
    System->>Database: Update GoodsBill status (validity="有效", ifAudit="审核")
    System->>Staff: Display confirmation
```

Sources: [README.md:184-193]()

## Technical Implementation

### Freight Order Generation

The system generates unique codes for new freight orders using the following approach:

```java
String goodsBillCode = "HY";
while (true) {
    goodsBillCode += randomCode();
    if (goodsBillDao.findByGoodsBillCode(goodsBillCode) == null) {
        break;
    }
}
```

Sources: [README.md:152-160]()

### Status Management

When a freight order is created, the system creates three main records:

1. The main freight order record (`GoodsBill`)
2. A bill information record (`BillInfo`)
3. A freight order event record (`GoodsBillEvent`)

The following code shows how these entities are initialized:

```java
// Create and save the freight order
goodsBill.setGoodsBillCode(goodsBillCode);
goodsBill.setValidity("无效");
goodsBill.setIfAudit("未审核");
goodsBill.setIfSettleAccounts("未结账");
goodsBillDao.save(goodsBill);
			
// Create and save bill information
BillInfo billInfo = new BillInfo();
billInfo.setBillType("货运单");
billInfo.setBillCode(goodsBillCode);
billInfo.setBillState("已填");
billInfo.setWriteDate(new Date());
billInfoDao.save(billInfo);
			
// Create and save freight order event
GoodsBillEvent goodsBillEvent = new GoodsBillEvent();
goodsBillEvent.setGoodsBillId(goodsBillCode);
goodsBillEvent.setEventName("待发");
goodsBillEvent.setRemark("单据已填");
goodsBillEvent.setOccurTime(new Date());
goodsBillEventDao.save(goodsBillEvent);
```

Sources: [README.md:160-178]()

### Receipt Code Generation

After adding goods information, the system generates a unique receipt code and updates the order status:

```java
String goodsRevertBillId = "HZ";
while (true) {
    goodsRevertBillId += randomCode();
    if (cargoReceiptDetailDao.findByGoodsRevertBillId(goodsRevertBillId) == null) {
        break;
    }
}
goodsBill.setValidity("有效");
goodsBill.setIfAudit("审核");
```

Sources: [README.md:184-193]()

## Order Status Lifecycle

The freight order moves through several statuses during the order creation and receiving process:

| Status | Description | Next Action |
|--------|-------------|-------------|
| 已填 (Filled) | Initial state after order creation | Pending dispatch |
| 待发 (Pending Dispatch) | Order is ready to be dispatched | Assign to driver |
| 无效 (Invalid) | Initial validity state | Changes to 有效 (Valid) after goods information is added |
| 未审核 (Not Audited) | Initial audit state | Changes to 已审核 (Audited) after goods information is added |

Sources: [README.md:160-178](), [README.md:184-193]()

## Query Capabilities

The system provides functionality to query freight orders in different states:

- 待发运单 (Orders pending dispatch)
- 未到运单 (Orders not arrived)
- 未结运单 (Orders not settled)
- 所有运单 (All orders)

For orders in the "待发" (pending dispatch) state, the system allows modification and deletion operations. For other states, only viewing operations are permitted.

Sources: [README.md:198-208]()

## Order Deletion

When deleting a freight order, the system doesn't perform a hard delete. Instead, it updates the order's status:

```java
GoodsBillEvent goodsBillEvent = new GoodsBillEvent();
goodsBillEvent.setGoodsBillId(goodsBillCode);
goodsBillEvent.setEventName("删除货运单");
goodsBillEvent.setRemark("顾客不想发货");
goodsBillEvent.setOccurTime(new Date());
		
BillInfo billInfo = billInfoDao.findByBillCode(goodsBillCode);
billInfo.setBillState("作废");
```

Sources: [README.md:214-222]()

---

# Page: Transportation and Delivery

# Transportation and Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the transportation and delivery components of the logistics management system, covering vehicle allocation, transit management, and arrival processes. These components represent the middle stages of the freight order lifecycle, occurring after [Order Creation and Receiving](#2.1) and before [Settlement and Clearing](#2.3).

## Overview

The transportation and delivery subsystem manages the movement of goods from origin to destination, including vehicle assignment, transit tracking, and arrival confirmation. It transforms orders from "ready to ship" to "delivered" status.

```mermaid
flowchart LR
    A["Order Creation (HY-prefix)"] --> B["Vehicle Allocation"]
    B --> C["Transportation Contract (HZ-prefix)"]
    C --> D["Transit Management\n(if needed)"]
    D --> E["Driver Arrival Receipt"]
    E --> F["Customer Arrival Receipt"]
    
    D -.- |"Direct Delivery"| E
    
    classDef process stroke:#333,stroke-width:1px
    class A,B,C,D,E,F process
```

Sources: [README.md:268-289]()

## Vehicle Allocation

Vehicle allocation (also referred to as "配车管理" in the codebase) handles the assignment of drivers and vehicles to transport goods. It creates transportation contracts (with HZ-prefix) based on existing freight orders.

### Transportation Contract Creation

The system allows staff to create transportation contracts by selecting a freight order and entering transportation details:

1. A dropdown list displays all unfilled transportation receipts
2. Upon selection, the system automatically populates contact and address information
3. Loading locations are selected from available route starting points
4. Delivery locations are populated based on the selected loading point
5. When submitted, the system creates a new transportation contract with a unique HZ-prefix code
6. The contract status is set to "未出合同" (contract not yet out)

```mermaid
flowchart TD
    A["Select Freight Order\n(HY-prefix)"] --> B["System Auto-populates\nContact & Address Info"]
    B --> C["Select Loading Location"]
    C --> D["System Shows Available\nDelivery Locations"]
    D --> E["Complete & Submit Form"]
    E --> F["System Generates\nTransportation Contract (HZ-prefix)"]
    F --> G["Contract Status = 未出合同\n(Not Yet Out)"]
    
    classDef process stroke:#333,stroke-width:1px
    class A,B,C,D,E,F,G process
```

Sources: [README.md:227-247]()

### Transportation Contract Lifecycle

Transportation contracts follow a specific lifecycle with multiple status changes:

- **未出合同 (Not Yet Out)**: Initial state after contract creation
- **未到合同 (Not Yet Arrived)**: After driver departure but before arrival confirmation
- **未结合同 (Not Yet Settled)**: After arrival but before financial settlement
- **已结合同 (Settled Contract)**: Final state after financial settlement

Only contracts in "未出合同" status can be modified or deleted.

Sources: [README.md:232-233]()

## Transit Management

Transit management handles scenarios where goods need to be transferred between transportation providers before reaching their final destination.

### Transit Companies

The system maintains a database of transit companies in different cities:

1. Staff can select a city and add transit company information
2. Transit company information includes name, contact details, and address
3. This information is referenced when creating transit records

```mermaid
flowchart LR
    A["Select City"] --> B["Add Transit Company Information"]
    B --> C["View Transit Companies"]
    D["Transit Information"] --> E["Select Transit Company"]
    
    classDef entity stroke:#333,stroke-width:1px
    class A,B,C,D,E entity
```

Sources: [README.md:294-302]()

### Transit Information Recording

When a shipment requires transit:

1. Staff records transit details, selecting which goods require transit
2. The system updates the status to reflect transit status
3. Customer service can then notify the sender and recipient about the transit
4. Historical transit records can be queried for tracking and analysis

Sources: [README.md:303-314]()

## Arrival Management

Arrival management consists of two key processes: driver arrival confirmation and customer receipt confirmation.

### Driver Arrival Receipt

When goods arrive at the destination:

1. Driver completes an arrival receipt form
2. System updates the freight order and receipt status to "未结" (not settled)
3. Customer service can then notify customers of arrival (到货回告)
4. If goods require pickup, customer service also sends pickup notification (提货回告)

### Customer Arrival Receipt

After the customer receives the goods:

1. Customer completes a receipt form
2. System records receipt confirmation
3. Customer service notifies the sender that goods have been delivered (已提回告)
4. The system enables settlement processes to begin

```mermaid
flowchart TD
    subgraph "Arrival Process"
        A["Driver Arrival\nConfirmation"] --> B["System Updates Status\n(未结 - Not Settled)"]
        B --> C["Customer Service\nSends Notifications"]
        C --> D["Customer Receipt\nConfirmation"]
        D --> E["Final Delivery\nNotification"]
        E --> F["Ready for Settlement"]
    end
    
    subgraph "Notification Types"
        G["到货回告\n(Arrival Notification)"]
        H["提货回告\n(Pickup Notification)"]
        I["已提回告\n(Delivery Confirmation)"]
    end
    
    C --> G
    C --> H
    E --> I
    
    classDef process stroke:#333,stroke-width:1px
    classDef notify stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
    class A,B,C,D,E,F process
    class G,H,I notify
```

Sources: [README.md:268-289]()

## Code Structure and Implementation

### Key Classes and Components

The transportation and delivery functionality is implemented through several interconnected components:

```mermaid
classDiagram
    class GoodsBill {
        String goodsBillCode
        String validity
        String ifAudit
        String ifSettleAccounts
    }
    
    class CargoReceipt {
        String goodsRevertBillCode
        Date signTime
    }
    
    class BillInfo {
        String billType
        String billCode
        String billState
        Date writeDate
    }
    
    class GoodsBillEvent {
        String goodsBillId
        String eventName
        String remark
        Date occurTime
    }
    
    class TransferInfo {
        String transferStation
        Date arriveTime
    }
    
    GoodsBill "1" -- "1" CargoReceipt: generates
    GoodsBill "1" -- "1" BillInfo: tracks
    CargoReceipt "1" -- "1" BillInfo: tracks
    GoodsBill "1" -- "*" GoodsBillEvent: records
    GoodsBill "1" -- "0..1" TransferInfo: may have
    
```

Sources: [README.md:153-178](), [README.md:184-193]()

### Status Tracking

The system tracks various statuses throughout the transportation and delivery process:

| Entity | Status Value | Description |
|--------|--------------|-------------|
| GoodsBill | "待发" | Ready to be sent |
| GoodsBill | "未到" | Not yet arrived |
| GoodsBill | "未结" | Not settled |
| BillInfo | "已填" | Form filled |
| BillInfo | "作废" | Cancelled |
| CargoReceipt | "未出合同" | Contract not yet out |
| CargoReceipt | "未到合同" | Contract not yet arrived |
| CargoReceipt | "未结合同" | Contract not settled |
| CargoReceipt | "已结合同" | Contract settled |

Sources: [README.md:173-178](), [README.md:260-264]()

### Code Implementation

When a transportation contract is created, the system generates a unique identifier with an "HZ" prefix:

```java
String goodsRevertBillId = "HZ";
while (true) {
    goodsRevertBillId += randomCode();
    if (cargoReceiptDetailDao.findByGoodsRevertBillId(goodsRevertBillId) == null) {
        break;
    }
}
```

The system also updates the freight bill's validity and audit status:

```java
goodsBill.setValidity("有效");
goodsBill.setIfAudit("审核");
```

Source: [README.md:184-193]()

When canceling a transportation contract, the system updates its status instead of deleting it:

```java
BillInfo billInfo = billInfoDao.findByBillCode(goodsRevertBillCode);
billInfo.setBillState("作废");
billInfo.setWriteDate(new Date());
```

Source: [README.md:260-264]()

## Integration with Other Modules

The Transportation and Delivery system integrates with several other modules:

1. **Order Creation and Receiving**: Transportation begins after a freight order (HY-prefix) is created
2. **Customer Service**: Notifications are sent throughout the transportation process
3. **Settlement and Clearing**: After delivery confirmation, settlement processes begin
4. **Monitoring and Analysis**: Transportation data feeds into system analytics

This module forms the operational core of the logistics system, facilitating the physical movement of goods from senders to recipients.

---

# Page: Settlement and Clearing

# Settlement and Clearing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/com/ansel/controller/ClearController.java](src/main/java/com/ansel/controller/ClearController.java)

</details>



## Overview

The Settlement and Clearing module handles the financial settlement processes that occur after freight delivery operations. This module is responsible for ensuring that all parties involved in the logistics process receive proper compensation for their services and expenses. Settlement and Clearing represents the final stage in the freight order lifecycle, following [Order Creation and Receiving](#2.1) and [Transportation and Delivery](#2.2).

The module consists of four primary settlement types:
- Freight order settlement (Customer settlement)
- Transportation settlement (Driver settlement)
- Cash on delivery settlement (Proxy fee settlement)
- Miscellaneous fee settlement

Sources: [README.md:62-67]()

## Settlement System Architecture

```mermaid
graph TD
    subgraph "Settlement and Clearing Module"
        SM["Settlement Management"] --> FOS["Freight Order Settlement"]
        SM --> TS["Transportation Settlement"]
        SM --> CODS["Cash on Delivery Settlement"]
        SM --> MFS["Miscellaneous Fees Settlement"]
        
        FOS -->|"processes"| CBCEntity["CustomerBillClear Entity"]
        TS -->|"processes"| DCEntity["DriverClear Entity"]
        CODS -->|"processes"| PFCEntity["ProxyFeeClear Entity"]
        MFS -->|"processes"| ECEntity["ExtraClear Entity"]
    end
    
    subgraph "API Layer"
        CC["ClearController"]
        CC -->|"selectclearCus()"| FOS
        CC -->|"addCusClear()"| FOS
        CC -->|"selectClearDri()"| TS
        CC -->|"addDriClear()"| TS
        CC -->|"selectClearHelp()"| CODS
        CC -->|"addCHelpClear()"| CODS
        CC -->|"addExtraClear()"| MFS
        CC -->|"selectAllExtraClear()"| MFS
    end
    
    subgraph "Database"
        CBCEntity -->|"persists"| CBCTable["Customer Bill Clear Table"]
        DCEntity -->|"persists"| DCTable["Driver Clear Table"]
        PFCEntity -->|"persists"| PFCTable["Proxy Fee Clear Table"]
        ECEntity -->|"persists"| ECTable["Extra Clear Table"]
    end
    
    Orders["Freight Orders"] -->|"completed orders"| SM
    Events["GoodsBillEvents"] -->|"status updates"| SM
```

Sources: [README.md:62-67](), [src/main/java/com/ansel/controller/ClearController.java:17-21](), [src/main/java/com/ansel/controller/ClearController.java:33-158]()

## Settlement Types

### 1. Freight Order Settlement (Customer Settlement)

This component handles the settlement of fees between the logistics company and customers (shippers). The settlement is considered complete when:

`本单金额 + 保险费 - 减款 = 收到金额` (Order amount + Insurance fee - Discount = Received amount)

If this equation is satisfied, the freight order status is updated to "settled" (已结运单).

```mermaid
flowchart LR
    Start["Start Settlement"] --> CheckStatus["Check Freight Order Status"]
    CheckStatus --> GetBill["Retrieve Freight Bill"]
    GetBill --> CalculateAmount["Calculate Expected Amount:\nOrder + Insurance - Discount"]
    CalculateAmount --> CompareAmount{"Is Received Amount\n= Expected Amount?"}
    CompareAmount -->|"Yes"| UpdateStatus["Update Status to Settled"]
    CompareAmount -->|"No"| SaveNoStatusChange["Save Without Status Update"]
    UpdateStatus --> End["End Settlement"]
    SaveNoStatusChange --> End
```

The customer settlement process is handled by the following API endpoints:
- `GET /clear/selectclearCus/{eventName}` - Lists all freight orders requiring settlement
- `GET /clear/selectCustomerBillClearByCode/{goodsBillCode}` - Retrieves settlement details for a specific order
- `PUT /clear/addCusClear` - Processes customer settlement

Sources: [src/main/java/com/ansel/controller/ClearController.java:70-101](), [README.md:323-330]()

### 2. Transportation Settlement (Driver Settlement)

This component handles the settlement of transportation fees with drivers. The settlement is considered complete when:

`运费 + 定装费 + 加运费 = 已付金额` (Freight fee + Loading fee + Additional freight fee = Paid amount)

If this equation is satisfied, the transportation contract status is updated to "settled" (已结运单).

```mermaid
flowchart LR
    Start["Start Settlement"] --> CheckStatus["Check Transportation Contract Status"]
    CheckStatus --> GetReceipt["Retrieve Cargo Receipt"]
    GetReceipt --> CalculateAmount["Calculate Expected Amount:\nFreight + Loading + Additional Fees"]
    CalculateAmount --> CompareAmount{"Is Paid Amount\n= Expected Amount?"}
    CompareAmount -->|"Yes"| UpdateStatus["Update Status to Settled"]
    CompareAmount -->|"No"| SaveNoStatusChange["Save Without Status Update"]
    UpdateStatus --> End["End Settlement"]
    SaveNoStatusChange --> End
```

The driver settlement process is handled by the following API endpoints:
- `GET /clear/selectClearDri/{eventName}` - Lists all transportation contracts requiring settlement
- `GET /clear/selectDriverClearByCode/{goodsBillCode}` - Retrieves settlement details for a specific contract
- `PUT /clear/addDriClear` - Processes driver settlement

Sources: [src/main/java/com/ansel/controller/ClearController.java:39-66](), [README.md:332-339]()

### 3. Cash on Delivery Settlement (Proxy Fee Settlement)

This component handles the settlement of cash on delivery (COD) transactions and associated fees. The settlement is considered complete when neither of these conditions is true:
- `佣金率 * 实收货款 > 已收佣金` (Commission rate * Actual receipts > Received commission)
- `佣金率 > 0 且 实收货款 = 0` (Commission rate > 0 and Actual receipts = 0)

If these conditions are satisfied, the COD status is updated to "settled" (已结代收货款).

```mermaid
flowchart LR
    Start["Start Settlement"] --> CheckStatus["Check COD Status"]
    CheckStatus --> GetBill["Retrieve Freight Bill"]
    GetBill --> CalculateCommission["Calculate Expected Commission:\nCommission Rate * Actual Receipts"]
    CalculateCommission --> CheckCondition1{"Is Commission Rate * Actual Receipts\n> Received Commission?"}
    CheckCondition1 -->|"Yes"| SaveNoStatusChange["Save Without Status Update"]
    CheckCondition1 -->|"No"| CheckCondition2{"Is Commission Rate > 0\nAND Actual Receipts = 0?"}
    CheckCondition2 -->|"Yes"| SaveNoStatusChange
    CheckCondition2 -->|"No"| UpdateStatus["Update Status to Settled"]
    UpdateStatus --> End["End Settlement"]
    SaveNoStatusChange --> End
```

The COD settlement process is handled by the following API endpoints:
- `GET /clear/selectClearHelp/{eventName}` - Lists all COD transactions requiring settlement
- `GET /clear/selectHelpBillClearByCode/{goodsBillCode}` - Retrieves settlement details for a specific transaction
- `PUT /clear/addCHelpClear` - Processes COD settlement

Sources: [src/main/java/com/ansel/controller/ClearController.java:106-133](), [README.md:341-348]()

### 4. Miscellaneous Fee Settlement

This component handles the settlement of other fees like handling fees, vehicle fees, etc. Unlike the other settlement types, this doesn't update any status but simply records the expense.

The miscellaneous fee settlement is handled by the following API endpoints:
- `POST /clear/addExtraClear` - Records a miscellaneous expense
- `GET /clear/selectAllExtraClear` - Lists all miscellaneous expenses with pagination

Sources: [src/main/java/com/ansel/controller/ClearController.java:138-158](), [README.md:350-351]()

## Entity Relationships

The settlement system uses four primary entities:

```mermaid
erDiagram
    CustomerBillClear ||--|| GoodsBill : "settles"
    DriverClear ||--|| CargoReceipt : "settles"
    ProxyFeeClear ||--|| GoodsBill : "settles for COD"
    ExtraClear ||--o{ GoodsBill : "may relate to"
    
    CustomerBillClear {
        string goodsBillCode
        double goodsBillMoney
        double insurance
        double payKickback
        double moneyReceivable
        double balance
        string balanceTime
        string balanceType
        string remark
    }
    
    DriverClear {
        string goodsBillCode
        string driverCode
        double prePay
        double insurance
        double carryFee
        double bindInsurance
        double addCarriage
        double payedMoney
        double balance
        string balanceTime
        string remark
    }
    
    ProxyFeeClear {
        string goodsBillCode
        string customerCode
        double factCarriage
        double cargoPrice
        double commissionRate
        double receivableCommission
        double receivedCommission
        string balanceDate
        string balanceMan
    }
    
    ExtraClear {
        long id
        string goodsBillCode
        string subjectName
        double balanceMoney
        string balanceDate
        string remark
    }
    
    GoodsBill {
        string goodsBillCode
        string ifSettleAccounts
    }
    
    CargoReceipt {
        string goodsRevertBillCode
        string carStatus
    }
```

Sources: [src/main/java/com/ansel/controller/ClearController.java:17-21]()

## Settlement Process Flow

The general process flow for settlements in the system follows this pattern:

```mermaid
sequenceDiagram
    actor User
    participant Controller as "ClearController"
    participant Service as "ClearService"
    participant Entity as "Settlement Entity"
    participant Status as "Status Management"
    participant DB as "Database"
    
    User->>Controller: Request settlements for review
    Controller->>Service: selectXXXclear(eventName)
    Service->>DB: Query settlements by event name
    DB-->>Service: Return settlement data
    Service-->>Controller: Return formatted settlement list
    Controller-->>User: Display settlements
    
    User->>Controller: Select specific settlement
    Controller->>Service: selectByXXXCode(code)
    Service->>DB: Query specific settlement
    DB-->>Service: Return settlement details
    Service-->>Controller: Return formatted details
    Controller-->>User: Display settlement details
    
    User->>Controller: Submit settlement
    Controller->>Service: XXXClear(settlementEntity)
    Service->>Entity: Validate settlement data
    Entity->>Service: Validation result
    
    alt If validation successful
        Service->>Status: Check if settlement balances
        
        alt If balanced
            Status->>DB: Update status to "settled"
            Service->>DB: Save settlement data
        else If not balanced
            Service->>DB: Save settlement data without status change
        end
        
        DB-->>Service: Confirmation
        Service-->>Controller: Return success
    else If validation failed
        Service-->>Controller: Return error
    end
    
    Controller-->>User: Display result
```

Sources: [src/main/java/com/ansel/controller/ClearController.java:33-158]()

## Integration with Other Modules

The Settlement and Clearing module integrates with other system modules as follows:

1. **Integration with Order Management**:
   - Accesses freight orders and cargo receipts to determine settlement amounts
   - Updates order status after successful settlement

2. **Integration with Customer Management**:
   - Retrieves customer information for customer and COD settlements
   - Records settlement history for customers

3. **Integration with Driver Management**:
   - Retrieves driver information for transportation settlements
   - Records settlement history for drivers

4. **Integration with Financial Reporting**:
   - Settlement data feeds into financial reports and monthly statements
   - Contributes to profitability analysis and cost accounting

## Technical Implementation

The settlement system is implemented through the following components:

1. **Controller Layer**: The `ClearController` class handles HTTP requests for settlement operations
   - Maps to the `/clear` endpoint
   - Provides methods for querying and processing settlements

2. **Service Layer**: The `IClearService` interface defines the business logic for settlement operations
   - Implemented by a concrete service class that processes settlement logic
   - Validates settlement data and updates statuses

3. **Data Access Layer**: Repository interfaces for each settlement entity type
   - Provide methods for CRUD operations on settlement data
   - Implement custom queries for specific settlement operations

4. **Entity Layer**: POJOs representing the various settlement types
   - `CustomerBillClear` for customer settlements
   - `DriverClear` for driver settlements
   - `ProxyFeeClear` for COD settlements
   - `ExtraClear` for miscellaneous expenses

5. **Status Management**: Logic for determining when a settlement is complete
   - Based on business rules specific to each settlement type
   - Updates the corresponding status in the event or entity tables

Sources: [src/main/java/com/ansel/controller/ClearController.java:1-159]()

## Conclusion

The Settlement and Clearing module provides a comprehensive solution for handling the financial aspects of the logistics process. By managing different types of settlements through a unified API structure, the system ensures that all financial obligations are properly tracked and fulfilled. The modular design allows for easy extension to handle additional settlement types if needed.

---

# Page: User Management and Security

# User Management and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/logistics.sql](sql/logistics.sql)
- [src/main/java/com/ansel/bean/User.java](src/main/java/com/ansel/bean/User.java)

</details>



## Purpose and Scope

This document describes the user management and security architecture in the logistics-back system. It covers the user model implementation, role-based access control (RBAC) system, and regional service area management. For details on freight order processing secured by this system, see [Freight Order Lifecycle](#2).

## User Model

The logistics system implements a simple but effective user model for authentication and authorization. The core of this model is the `User` entity, which stores basic credentials and login state.

```mermaid
classDiagram
    class User {
        String loginId
        String password
        boolean ifOnline
        +getLoginId()
        +setLoginId()
        +getPassword()
        +setPassword()
        +isIfOnline()
        +setIfOnline()
    }
```

The `User` entity is defined with the following key attributes:
- `loginId`: Serves as both primary key and username for login
- `password`: Stored as MD5 hash (as seen in the SQL initialization script)
- `ifOnline`: Boolean flag indicating whether user is currently logged in

The system uses simple password-based authentication, with passwords stored as MD5 hashes in the database. This approach, while functional, should be considered for upgrade to more secure password hashing algorithms in future versions.

Sources: [src/main/java/com/ansel/bean/User.java:19-73](), [sql/logistics.sql:3]()

## Role-Based Access Control

The system implements a group-based RBAC model where users are assigned to user groups, and groups are granted permissions to access functions.

### User Groups

The system defines seven user groups, each with distinct access privileges:

| Group ID | Group Name | Description |
|----------|------------|-------------|
| 1 | Management Group | Full access to user management and all system functions |
| 2 | Billing Group | Access to create freight order contracts |
| 3 | Finance Group | Access to settlement management |
| 4 | Customer Service Group | Manages customer complaints and various shipping notifications |
| 5 | Monitoring Group | Analyzes freight orders and overall operations |
| 6 | Customer Group | Limited access to create freight orders |
| 7 | Driver Group | Access to driver-specific functions |

Sources: [sql/logistics.sql:7-13]()

### Function Permissions

The system organizes permissions around eleven core function modules:

1. Ticket Management
2. Receiving Management
3. Vehicle Management
4. Arrival Management
5. Transit Management
6. Settlement Management
7. Customer Service
8. Monitoring and Analysis
9. Cost Accounting
10. Application Management
11. System Management

Access to these functions is controlled through the function-to-group mapping.

Sources: [sql/logistics.sql:15-22]()

### Security Architecture

The RBAC system is implemented through a set of interconnected database tables. The relationship between users, groups, and functions is maintained through linking tables.

```mermaid
erDiagram
    User ||--o{ UserWithGroup : "is assigned to"
    UserGroup ||--o{ UserWithGroup : "includes"
    UserGroup ||--o{ FunctionWithGroup : "has access to"
    Function ||--o{ FunctionWithGroup : "is accessible by"
    
    User {
        string loginId PK
        string password
        boolean ifOnline
    }
    
    UserGroup {
        int id PK
        string description
        string name
    }
    
    Function {
        int id PK
        string pageName
    }
    
    UserWithGroup {
        int id PK
        int groupId FK
        string loginId FK
    }
    
    FunctionWithGroup {
        int functionId FK
        int groupId FK
    }
```

This architecture allows for flexible permission assignment:
- Each user can belong to one or more groups
- Each group can be granted access to multiple functions
- Permissions are always assigned at the group level, not to individual users

The Management Group (ID 1) is granted access to all functions, effectively making it the administrator group.

Sources: [sql/logistics.sql:5-22]()

## Geographic Service Areas

The system provides support for regional management through the `region` table, which defines the geographic service areas for the logistics operation. The system focuses on the Yangtze River Delta region in eastern China, including:

| Region ID | Region Name |
|-----------|-------------|
| 1 | Nanjing |
| 2 | Changzhou |
| 3 | Zhenjiang |
| 4 | Wuxi |
| 5 | Suzhou |
| 6 | Shanghai |

This regional structure is used throughout the system to organize logistics operations by location, allowing for region-specific processing and reporting.

Sources: [sql/logistics.sql:24]()

## Authentication Flow

The following diagram illustrates the authentication and authorization process in the system:

```mermaid
sequenceDiagram
    participant Client
    participant Controller
    participant Service
    participant Repository
    participant DB as "Database"
    
    Client->>Controller: Login request with credentials
    Controller->>Service: Validate credentials
    Service->>Repository: Query User by loginId
    Repository->>DB: SELECT from user table
    DB->>Repository: User record
    Repository->>Service: User object
    Service->>Service: Verify password hash
    
    alt Authentication successful
        Service->>Repository: Set ifOnline = true
        Repository->>DB: UPDATE user
        Service->>Repository: Query user groups
        Repository->>DB: SELECT from userwithgroup
        DB->>Repository: User group mappings
        Repository->>Service: User group data
        Service->>Repository: Query group permissions
        Repository->>DB: SELECT from functionwithgroup
        DB->>Repository: Function permissions
        Repository->>Service: Permission data
        Service->>Controller: Authentication + Authorization data
        Controller->>Client: Success + Session with permissions
    else Authentication failed
        Service->>Controller: Authentication failed
        Controller->>Client: Error response
    end
```

Once authenticated, the user's permissions (based on their group memberships) determine which functions they can access within the system.

Sources: [src/main/java/com/ansel/bean/User.java:19-73](), [sql/logistics.sql:3-22]()

## Integration with System Modules

The user management and security system integrates with all other modules in the logistics management system, ensuring that only authorized users can access specific functionality:

```mermaid
graph TD
    User("User") --> Auth["Authentication & Authorization"]
    Auth --> Modules["System Modules"]
    
    subgraph Modules
        TM["Ticket Management"]
        RM["Receiving Management"]
        VM["Vehicle Management"]
        AM["Arrival Management"]
        TransM["Transit Management"]
        SM["Settlement Management"]
        CS["Customer Service"]
        MA["Monitoring & Analysis"]
        CA["Cost Accounting"]
        AppM["Application Management"]
        SysM["System Management"]
    end
    
    Auth ---> |"Management Group"| TM & RM & VM & AM & TransM & SM & CS & MA & CA & AppM & SysM
    Auth ---> |"Billing Group"| TM
    Auth ---> |"Finance Group"| SM
    Auth ---> |"Customer Service Group"| CS
    Auth ---> |"Monitoring Group"| MA
    Auth ---> |"Customer Group"| RM
    Auth ---> |"Driver Group"| VM & AM & TransM
```

Each system module checks user permissions before allowing access to its functions, ensuring that the security model is consistently enforced throughout the application.

Sources: [sql/logistics.sql:7-22]()

---

# Page: User Model

# User Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/ansel/bean/User.java](src/main/java/com/ansel/bean/User.java)

</details>



This document describes the User model in the logistics management system, which forms the foundation of the system's authentication and security framework. For information about how users interact with the role-based access control system, see [Role-Based Access Control](#3.2).

## Overview

The User model represents individual user accounts in the logistics system. It stores essential authentication information such as the login ID and password, as well as tracking user online status. This model serves as the foundation for all user-related operations including authentication, authorization, and session management.

Sources: [src/main/java/com/ansel/bean/User.java:11-16]()

## Entity Structure

The User entity is implemented as a JPA entity mapped to the "user" database table. The entity has a straightforward structure with three key attributes:

| Attribute | Type | Description | Database Mapping |
|-----------|------|-------------|------------------|
| loginId | String | Unique identifier that serves as primary key | Primary key, manually assigned |
| password | String | User's password for authentication | String column with length 50 |
| ifOnline | boolean | Flag indicating whether user is currently logged in | Bit(1) with default value 0 |

### Class Diagram

```mermaid
classDiagram
    class User {
        String loginId
        String password
        boolean ifOnline
        +getLoginId() String
        +setLoginId(String)
        +getPassword() String
        +setPassword(String)
        +isIfOnline() boolean
        +setIfOnline(boolean)
        +toString() String
    }
```

Sources: [src/main/java/com/ansel/bean/User.java:17-73]()

## JPA Implementation

The User class uses the following JPA annotations to define its mapping to the database:

- `@Entity` - Marks the class as a JPA entity
- `@Table(name = "user")` - Maps the entity to the "user" database table
- `@Id` - Designates the `loginId` field as the primary key
- `@GeneratedValue` with `@GenericGenerator(strategy = "assigned")` - Specifies that IDs are manually assigned rather than auto-generated
- `@Column` annotations - Define additional column properties like length and default values

The class provides standard getters and setters for all attributes, a required no-argument constructor, and a parameterized constructor for convenience.

Sources: [src/main/java/com/ansel/bean/User.java:17-32]()

## User Authentication Model

The User model implements a simple authentication model with the following characteristics:

1. **Login Identification**: Users are uniquely identified by their `loginId`
2. **Password Authentication**: Authentication is performed by matching the provided password against the stored `password` value
3. **Session Tracking**: The `ifOnline` flag indicates whether a user is currently logged in

### Typical Authentication Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Controller as "Controller"
    participant UserService as "UserService"
    participant Database as "Database"
    
    Client->>Controller: "Login request (loginId, password)"
    Controller->>UserService: "Authenticate(loginId, password)"
    UserService->>Database: "Query user by loginId"
    Database-->>UserService: "Return user data"
    UserService->>UserService: "Verify password"
    alt "Authentication successful"
        UserService->>Database: "Set ifOnline = true"
        UserService-->>Controller: "Authentication success"
        Controller-->>Client: "Login successful response"
    else "Authentication failed"
        UserService-->>Controller: "Authentication failure"
        Controller-->>Client: "Login failed response"
    end
```

Sources: [src/main/java/com/ansel/bean/User.java:30-31](), [src/main/java/com/ansel/bean/User.java:60-66]()

## Integration with Role-Based Access Control

The User model is a key component in the system's RBAC (Role-Based Access Control) implementation. Users are associated with User Groups, which in turn are granted permissions to access specific functions within the system.

### User-Group-Function Relationship

```mermaid
graph TD
    User["User
    ---------
    loginId (PK)
    password
    ifOnline"] -->|"belongs to"| UserWithGroup["UserWithGroup
    Junction Table"]
    
    UserGroup["UserGroup
    -------------
    groupId (PK)
    groupName"] -->|"contains"| UserWithGroup
    
    UserGroup -->|"has permissions via"| FunctionWithGroup["FunctionWithGroup
    Junction Table"]
    
    Function["Function
    ----------
    functionId (PK)
    functionName"] -->|"granted to"| FunctionWithGroup
```

This relationship structure enables:
1. Each user to belong to multiple user groups
2. Each user group to have specific function permissions
3. A user's effective permissions to be determined by the combined permissions of all their assigned groups

Sources: [src/main/java/com/ansel/bean/User.java:11-16]()

## Database Schema

The User entity is part of a larger database schema that implements the RBAC system:

```mermaid
erDiagram
    user {
        string login_id PK
        string password
        bit if_online
    }
    
    usergroup {
        int group_id PK
        string group_name
    }
    
    function {
        int function_id PK
        string function_name
    }
    
    userwithgroup {
        string login_id FK
        int group_id FK
    }
    
    functionwithgroup {
        int function_id FK
        int group_id FK
    }
    
    user ||--o{ userwithgroup : "has"
    usergroup ||--o{ userwithgroup : "contains"
    usergroup ||--o{ functionwithgroup : "has"
    function ||--o{ functionwithgroup : "belongs to"
```

Sources: [src/main/java/com/ansel/bean/User.java:17-32]()

## Implementation Considerations

When working with the User model, developers should be aware of the following considerations:

1. **Password Security**: The current implementation stores passwords as plain text. For production use, password hashing and salting should be implemented.

2. **ID Generation Strategy**: The `loginId` uses an "assigned" generation strategy, meaning applications must explicitly set this value rather than relying on auto-generation.

3. **Session Management**: The `ifOnline` flag provides a simple mechanism for tracking user sessions, but may require additional synchronization in a distributed environment.

4. **Relationship Management**: The relationships between users, user groups, and functions are managed through junction tables rather than direct JPA relationships in the entity classes.

Sources: [src/main/java/com/ansel/bean/User.java:21-24](), [src/main/java/com/ansel/bean/User.java:30-31]()

## Conclusion

The User model provides a straightforward implementation for user management and authentication in the logistics system. While simple in structure, it forms the foundation for the system's security model through its integration with the RBAC system. The model's structure allows for flexible user group assignments and permission management, enabling fine-grained access control throughout the application.

---

# Page: Role-Based Access Control

# Role-Based Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/logistics.sql](sql/logistics.sql)

</details>



## Purpose and Scope

This document describes the Role-Based Access Control (RBAC) system implemented in the logistics-back application. The RBAC system controls user access permissions by assigning users to specific groups that determine what functions they can access within the system. This approach ensures proper segregation of duties and security within the logistics management platform.

For information about the underlying user entity structure and attributes, see [User Model](#3.1).

## RBAC Model Architecture

The logistics-back system implements a group-based access control model where:

1. Users are assigned to one or more user groups
2. Each user group has a set of permitted functions
3. Users can only access the functions permitted for their assigned groups

### RBAC Entity Relationship Diagram

```mermaid
erDiagram
    user {
        string login_id PK
        string password
    }
    
    usergroup {
        int id PK
        string description
        string group_name
    }
    
    userwithgroup {
        int id PK
        int group_id FK
        string user_id FK
    }
    
    function_ {
        int id PK
        string page_name
    }
    
    functionwithgroup {
        int id PK
        int function_id FK
        int group_id FK
    }
    
    user ||--o{ userwithgroup : "assigned to"
    usergroup ||--o{ userwithgroup : "contains"
    usergroup ||--o{ functionwithgroup : "has access to"
    function_ ||--o{ functionwithgroup : "accessible by"
```

Sources: [sql/logistics.sql:3-23]()

## User Groups

The system defines seven distinct user groups, each with specific responsibilities and access permissions:

| Group ID | Group Name | Description |
|----------|------------|-------------|
| 1 | 管理组 (Management Group) | Full administrative capabilities including user management |
| 2 | 票据组 (Billing Group) | Creates and manages freight contracts |
| 3 | 财务组 (Finance Group) | Handles financial settlements |
| 4 | 客服组 (Customer Service Group) | Manages customer complaints and delivery notifications |
| 5 | 监控组 (Monitoring Group) | Monitors freight orders and analyzes operations |
| 6 | 客户组 (Customer Group) | Creates freight orders |
| 7 | 司机组 (Driver Group) | For drivers handling deliveries |

Sources: [sql/logistics.sql:7-13]()

## System Function Areas

The system defines 11 core function areas that can be assigned to user groups:

| Function ID | Function Name | Description |
|-------------|---------------|-------------|
| 1 | 票据管理 (Ticket Management) | Managing freight tickets and documents |
| 2 | 接货管理 (Receiving Management) | Handling receipt of goods |
| 3 | 配车管理 (Vehicle Allocation Management) | Managing vehicle assignments |
| 4 | 到货管理 (Arrival Management) | Managing arrival of goods |
| 5 | 中转管理 (Transit Management) | Handling transit and transfers |
| 6 | 结算管理 (Settlement Management) | Financial settlements |
| 7 | 客户服务 (Customer Service) | Customer service operations |
| 8 | 监控分析 (Monitoring and Analysis) | System monitoring and operational analysis |
| 9 | 成本核算 (Cost Accounting) | Cost calculations and accounting |
| 10 | 应用管理 (Application Management) | Managing system applications |
| 11 | 系统管理 (System Management) | System configuration and maintenance |

Sources: [sql/logistics.sql:15-18]()

### Permission Assignment Flow

```mermaid
graph LR
    User["User"] --"belongs to"--> UserGroup["UserGroup"]
    UserGroup --"has permissions for"--> Function["Function"]
    
    subgraph "Database Tables"
        UserTable["user table"]
        GroupTable["usergroup table"]
        UserWithGroupTable["userwithgroup table"]
        FunctionTable["function_ table"]
        FuncWithGroupTable["functionwithgroup table"]
    end
    
    User -."stored in".-> UserTable
    UserGroup -."stored in".-> GroupTable
    User --"mapped via"--> UserWithGroupTable
    UserGroup --"mapped via"--> UserWithGroupTable
    Function -."stored in".-> FunctionTable
    UserGroup --"permissions mapped via"--> FuncWithGroupTable
    Function --"permissions mapped via"--> FuncWithGroupTable
```

Sources: [sql/logistics.sql:3-23]()

## Permission Matrix

The default permission mapping for the Management Group (ID 1) is shown below. As specified in the SQL initialization script, the Management Group has access to all system functions:

```mermaid
graph TD
    subgraph "Management Group Permissions"
        G1["管理组 (Management Group)"] --> F1["票据管理 (Ticket Management)"]
        G1 --> F2["接货管理 (Receiving Management)"]
        G1 --> F3["配车管理 (Vehicle Allocation)"]
        G1 --> F4["到货管理 (Arrival Management)"]
        G1 --> F5["中转管理 (Transit Management)"]
        G1 --> F6["结算管理 (Settlement Management)"]
        G1 --> F7["客户服务 (Customer Service)"]
        G1 --> F8["监控分析 (Monitoring & Analysis)"]
        G1 --> F9["成本核算 (Cost Accounting)"]
        G1 --> F10["应用管理 (Application Management)"]
        G1 --> F11["系统管理 (System Management)"]
    end
```

Sources: [sql/logistics.sql:20-22]()

## Authentication and Authorization Flow

The following sequence diagram illustrates how the RBAC system processes user authentication and authorization:

```mermaid
sequenceDiagram
    participant User
    participant Controller as "Authentication Controller"
    participant Service as "User Service"
    participant Repository as "User Repository"
    participant DB as "Database"
    
    User->>Controller: Login Request with credentials
    Controller->>Service: Validate Credentials
    Service->>Repository: Find User by login_id
    Repository->>DB: Query user table
    DB-->>Repository: User Data (if exists)
    Repository-->>Service: User Object
    Service->>Repository: Get User Groups
    Repository->>DB: Query userwithgroup
    DB-->>Repository: Group Associations
    Repository-->>Service: User Groups
    Service->>Repository: Get Group Permissions
    Repository->>DB: Query functionwithgroup
    DB-->>Repository: Function Permissions
    Repository-->>Service: Permitted Functions
    Service-->>Controller: Authorization Details
    Controller-->>User: Access Token with Permissions
```

Sources: [sql/logistics.sql:3-23]()

## Default System Configuration

The system is pre-configured with an administrative user and default user groups and permissions:

- Default admin user login ID: `GL846489` 
- Admin user password: `E10ADC3949BA59ABBE56E057F20F883E` (MD5 hash)
- The admin user is assigned to the Management Group (Group ID 1)
- The Management Group has access to all 11 system functions

Sources: [sql/logistics.sql:3-5](), [sql/logistics.sql:20-22]()

## Implementation Details

### Database Mapping

The RBAC system is implemented using five main database tables:

1. `user` - Stores user login credentials
2. `usergroup` - Defines the available user groups with descriptions
3. `userwithgroup` - Maps users to their assigned groups (many-to-many relationship)
4. `function_` - Stores the system functions/pages that can be accessed
5. `functionwithgroup` - Maps functions to the groups that can access them (many-to-many relationship)

The SQL initialization script demonstrates how these relationships are established:

```
-- Create admin user
insert into `user`(login_id, password) values ('GL846489', 'E10ADC3949BA59ABBE56E057F20F883E');

-- Assign admin user to Management Group
insert into `userwithgroup` values (1, 1, 'GL846489');

-- Define user groups
insert into `usergroup` values
(1, '对职员用户的增删改查\n2. ','管理组'),
(2, '接货管理：填写一份货运单合同','票据组'),
(3,'结算管理','财务组'),
(4,'对客户的投诉情况进行管理以及提货回告、到货回告、已提回告、中转回告、代收回告','客服组'),
(5,'对货运单监控和整体运营状况进行分析','监控组'),
(6,'填写货运单','客户组'),(7,'司机组','司机组');

-- Define system functions
insert into `function_`(page_name) values 
('票据管理'), ('接货管理'), ('配车管理'), ('到货管理'),
('中转管理'), ('结算管理'), ('客户服务'), ('监控分析'),
('成本核算'), ('应用管理'), ('系统管理');

-- Assign all functions to Management Group
insert into `functionwithgroup`(function_id, group_id) values
(1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1),
(7, 1), (8, 1), (9, 1), (10, 1), (11, 1);
```

Sources: [sql/logistics.sql:3-22]()

## Security Considerations

The RBAC system provides several key security benefits:

1. **Principle of Least Privilege**: Users are granted only the permissions necessary to perform their job functions.
2. **Segregation of Duties**: Different responsibilities are assigned to different roles, preventing conflicts of interest.
3. **Administrative Efficiency**: Permissions are managed at the group level rather than individually per user.
4. **Scalability**: New users can be quickly assigned appropriate permissions by adding them to existing groups.

The current implementation stores passwords as MD5 hashes, which is not considered secure by modern standards. For production environments, it would be advisable to implement a more secure password hashing algorithm like bcrypt, PBKDF2, or Argon2.

Sources: [sql/logistics.sql:3]()

---

# Page: Geographic Service Areas

# Geographic Service Areas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sql/logistics.sql](sql/logistics.sql)

</details>



## Purpose and Scope

This document explains how the logistics-back system defines and manages geographic regions and routes. The Geographic Service Areas module establishes the operational coverage areas for the logistics company, serves as the foundation for route planning between service cities, and provides critical data for calculating shipping costs and transit requirements.

For information about user access control and permissions across these geographic regions, see [Role-Based Access Control](#3.2).

## Regional Database Structure

The logistics system uses a straightforward region model to represent service cities within its operational area. Each region is defined in the database with basic attributes.

```mermaid
classDiagram
    class Region {
        +int id
        +String regionName
    }
```

The system's database contains a `region` table that stores the core city information. The logistics service primarily operates in the Yangtze River Delta region of eastern China, covering six major cities:

| ID | City Name |
|----|-----------|
| 1  | Nanjing   |
| 2  | Changzhou |
| 3  | Zhenjiang |
| 4  | Wuxi      |
| 5  | Suzhou    |
| 6  | Shanghai  |

Sources:
- [sql/logistics.sql:24-25]()

## City and Range Management

The system provides interfaces for administrators to view and manage connections between service cities. These connections determine which cities can be directly linked for shipping purposes and influence routing decisions.

### City Range Data Model

The following diagram illustrates the conceptual relationship between cities and their ranges:

```mermaid
graph TD
    Region["Region Entity"]
    CityRange["City Range Information"]
    
    Region --> CityRange
    CityRange --> StartCity["Origin City (regionId)"]
    CityRange --> EndCity["Destination City (regionId)"]
    
    StartCity --> Region
    EndCity --> Region
```

### Management Interface

The system provides administrative functionality to:

1. View existing city and range information
2. Add range information for cities that don't have established connections
3. View automatically generated routes based on the defined city connections

Sources:
- [README.md:610-619]()

## Route Generation

One of the key features of the geographic service areas module is the automatic generation of routes between cities using a Depth-First Search (DFS) algorithm.

### Route Generation Process

```mermaid
graph TD
    A["Select Origin City (regionName)"] --> B["Query Direct Connections"]
    B --> C{"Direct Connection Exists?"}
    C -->|"Yes"| D["Add to Direct Route Options"]
    C -->|"No"| E["Execute DFS Algorithm"]
    E --> F["Search for Multi-City Paths"]
    F --> G{"Valid Route Found?"}
    G -->|"Yes"| H["Add to Indirect Route Options"]
    G -->|"No"| I["Mark as Unavailable Route"]
    
    D --> J["Display Route to User"]
    H --> J
    I --> K["Notify User - No Service Available"]
```

The DFS algorithm recursively explores possible connections between cities to identify valid routes when direct connections are not available. This allows the system to offer comprehensive routing options throughout the service area.

Sources:
- [README.md:622-623]()

## Integration with Freight Order Lifecycle

The geographic service areas module is integral to several key operational processes within the logistics system.

### Route Selection in Order Creation

When creating freight orders, the system uses the geographic service data to guide users through valid routing options:

```mermaid
graph TD
    OrderCreation["GoodsBill Creation"] --> OriginSelection["Select Origin regionName"]
    OriginSelection --> GeoDB["Query region Table"]
    GeoDB --> DestOptions["Generate Available Destinations"]
    DestOptions --> RouteSelection["Select Shipping Route"]
    RouteSelection --> TransitCheck{"Transit Required?"}
    TransitCheck -->|"Yes"| TransitCompany["Select Transit Company"]
    TransitCheck -->|"No"| DirectRoute["Direct Shipping Route"]
    TransitCompany --> FeeCalculation["Calculate Transit Fees"]
    DirectRoute --> ShippingCost["Calculate Shipping Costs"]
    FeeCalculation --> ShippingCost
    ShippingCost --> OrderFinalization["Finalize GoodsBill"]
```

Sources:
- [README.md:142-193]()

### Impact on Transportation Planning

Geographic service data directly influences the transportation contract (CargoReceipt) creation process:

1. Valid routes determine which shipping options can be offered
2. Distance calculations affect pricing and scheduling
3. Transit requirements impact resource allocation and delivery times
4. Driver assignments may be influenced by route familiarity

Sources:
- [README.md:227-249]()

### Transit Management

For shipments requiring transit through intermediate cities, the geographic service module provides critical information:

```mermaid
graph TD
    TransitNeed["Transit Requirement Identified"] --> CityQuery["Query region for Transit City"]
    CityQuery --> CompanySearch["Search Transit Companies in City"]
    CompanySearch --> TransitSelection["Select Transit Company"]
    TransitSelection --> CreateTransit["Create TransitInfo Record"]
    CreateTransit --> NotifyParties["Send Transit Notifications"]
    NotifyParties --> DriverDelivery["Driver Delivers to Transit Company"]
    DriverDelivery --> TransitCompanyShips["Transit Company Ships to Destination"]
```

Sources:
- [README.md:292-314]()

## Future Development Opportunities

The current geographic service area implementation focuses on the Yangtze River Delta region. Potential future enhancements could include:

1. Expanding service coverage to additional regions
2. Implementing more sophisticated routing algorithms that account for traffic, weather, and road conditions
3. Integrating with external mapping services for real-time route optimization
4. Adding geolocation tracking for shipments across the service area

## Conclusion

The Geographic Service Areas module provides the spatial foundation for the entire logistics operation. By managing regions, city connections, and routes effectively, the system ensures efficient and cost-effective logistics services throughout the Yangtze River Delta region.

Sources:
- [sql/logistics.sql:24-25]()
- [README.md:610-623]()

---

# Page: Technical Implementation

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

# Page: System Configuration

# System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/resources/application.properties](src/main/resources/application.properties)

</details>



This page documents the configuration settings of the Logistics Management System. It covers database connections, JPA settings, server configuration, and how these elements work together to power the application. For information about the database schema itself, see [Database Schema](#4.2). For API endpoint configuration, see [API Endpoints](#4.3).

## Configuration Overview

The Logistics Management System uses Spring Boot's configuration mechanism through the `application.properties` file, which defines all core settings for:

- Database connection and pooling
- JPA/Hibernate properties
- Web server configuration

```mermaid
graph TD
    subgraph "Configuration Components"
        AppProperties["application.properties"]
        AppProperties --> DB["Database Configuration"]
        AppProperties --> JPA["JPA Configuration"]
        AppProperties --> Server["Server Configuration"]
    end
    
    subgraph "System Components"
        DB --> DruidDS["Druid DataSource"]
        JPA --> Hibernate["Hibernate ORM"]
        Server --> WebServer["Spring Web Server (Port 9999)"]
        
        DruidDS --> MySQL["MySQL Database"]
        Hibernate --> MySQL
    end
```

Sources: [src/main/resources/application.properties:1-19]()

## Database Configuration

The system connects to a MySQL database using Alibaba's Druid connection pool, which provides monitoring and connection management capabilities.

### Database Connection Properties

| Property | Value | Description |
|----------|-------|-------------|
| URL | `jdbc:mysql://127.0.0.1:3306/logistics?characterEncoding=utf8&useSSL=false` | Connection string to local MySQL instance |
| Username | `root` | Database user |
| Password | `root` | Database password |
| Driver | `com.mysql.jdbc.Driver` | MySQL JDBC driver |
| DataSource Type | `com.alibaba.druid.pool.DruidDataSource` | Alibaba Druid connection pool |

```mermaid
graph LR
    subgraph "Database Configuration Flow"
        AppConfig["application.properties"] --> DruidConfig["Druid DataSource Configuration"]
        DruidConfig --> ConnPool["Connection Pool"]
        ConnPool --> JDBC["JDBC Driver"]
        JDBC --> MySQL["MySQL Database (logistics)"]
    end
```

Sources: [src/main/resources/application.properties:1-6]()

## JPA Configuration

The application uses JPA with Hibernate as the implementation provider. The following settings control the ORM behavior:

### JPA Properties

| Property | Value | Purpose |
|----------|-------|---------|
| Database | `MYSQL` | Specifies the DBMS type |
| Show SQL | `true` | Logs SQL queries for debugging |
| DDL Auto | `update` | Automatically updates schema based on entity changes |
| Naming Strategy | `SpringPhysicalNamingStrategy` | Converts camelCase entity properties to snake_case column names |
| Dialect | `MySQL57InnoDBDialect` | Optimizes SQL for MySQL 5.7 with InnoDB |

```mermaid
graph TD
    subgraph "JPA Configuration"
        AppProps["application.properties"] --> JPASettings["JPA Settings"]
        JPASettings --> Hibernate["Hibernate Configuration"]
        
        Hibernate --> DDLAuto["DDL-Auto: update"]
        Hibernate --> NamingStrategy["Naming Strategy"]
        Hibernate --> Dialect["MySQL5.7 Dialect"]
        
        DDLAuto --> SchemaUpdate["Database Schema Updates"]
        NamingStrategy --> TableMapping["Entity-to-Table Mapping"]
        Dialect --> SQLGeneration["SQL Generation"]
        
        SchemaUpdate --> Database[(MySQL Database)]
        TableMapping --> Database
        SQLGeneration --> Database
    end
```

Sources: [src/main/resources/application.properties:8-17]()

## Server Configuration

The web server runs on port 9999, which is defined in the application properties file.

```mermaid
graph LR
    subgraph "Server Configuration"
        AppProps["application.properties"] --> ServerProps["server.port = 9999"]
        ServerProps --> SpringWeb["Spring Web Server"]
        SpringWeb --> Endpoints["REST API Endpoints"]
        Endpoints --> Client["Client Applications"]
    end
```

Sources: [src/main/resources/application.properties:19]()

## Configuration Flow in Application Startup

The following diagram illustrates how the configuration properties are loaded and applied during application startup:

```mermaid
sequenceDiagram
    participant Application as "Spring Boot Application"
    participant Config as "application.properties"
    participant DataSource as "DruidDataSource"
    participant EntityManager as "JPA EntityManager"
    participant Server as "Web Server"
    participant DB as "MySQL Database"
    
    Application->>Config: Load configuration
    Config->>Application: Return properties
    
    Application->>DataSource: Configure with DB properties
    DataSource->>DB: Establish connection pool
    DB-->>DataSource: Connection established
    
    Application->>EntityManager: Configure with JPA properties
    EntityManager->>DB: Validate/update schema
    DB-->>EntityManager: Schema ready
    
    Application->>Server: Configure with server.port
    Server->>Application: Server started on port 9999
```

Sources: [src/main/resources/application.properties:1-19]()

## Configuration Property Reference

The table below provides a comprehensive reference of all configuration properties used in the system:

| Category | Property | Value | Description |
|----------|----------|-------|-------------|
| Database | spring.datasource.url | jdbc:mysql://127.0.0.1:3306/logistics?characterEncoding=utf8&useSSL=false | MySQL connection URL |
| Database | spring.datasource.username | root | Database username |
| Database | spring.datasource.password | root | Database password |
| Database | spring.datasource.driver-class-name | com.mysql.jdbc.Driver | JDBC driver class |
| Database | spring.datasource.type | com.alibaba.druid.pool.DruidDataSource | Connection pool implementation |
| JPA | spring.jpa.database | MYSQL | Target database type |
| JPA | spring.jpa.show-sql | true | Enable SQL logging |
| JPA | spring.jpa.hibernate.ddl-auto | update | Schema update strategy |
| JPA | spring.jpa.hibernate.naming.physical-strategy | org.springframework.boot.orm.jpa.hibernate.SpringPhysicalNamingStrategy | Database naming strategy |
| JPA | spring.jpa.properties.hibernate.dialect | org.hibernate.dialect.MySQL57InnoDBDialect | SQL dialect for MySQL 5.7 |
| Server | server.port | 9999 | Web server port |

Sources: [src/main/resources/application.properties:1-19]()

## Relation to System Architecture

The configuration properties directly influence the behavior of various system components as illustrated below:

```mermaid
graph TD
    subgraph "Configuration Properties"
        DB["Database Properties"]
        JPA["JPA Properties"]
        Server["Server Properties"]
    end
    
    subgraph "System Components"
        DataSource["Druid DataSource"]
        ORM["JPA/Hibernate ORM"]
        WebServer["Web Server"]
        
        Controller["Controllers"]
        Service["Services"]
        Repository["Repositories"]
        Entity["Entities"]
    end
    
    DB --> DataSource
    JPA --> ORM
    Server --> WebServer
    
    Controller --> WebServer
    Controller --> Service
    Service --> Repository
    Repository --> ORM
    ORM --> DataSource
    Entity --> ORM
```

Sources: [src/main/resources/application.properties:1-19]()

This configuration serves as the foundation for the entire Logistics Management System, ensuring proper connectivity to the database, efficient ORM mapping, and appropriate web server settings to handle client requests.

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/logistics.sql](sql/logistics.sql)

</details>



## Purpose and Scope

This document details the database structure of the logistics-back system, including table definitions, relationships, and key fields. It covers the relational database schema that supports the entire logistics management system. For information about system configuration, see [System Configuration](#4.1), and for API endpoint details, see [API Endpoints](#4.3).

The logistics-back system uses MySQL as its database management system with Druid as the datasource connection pool. The database is organized into several logical domains that correspond to the core business modules described in the [System Features and Modules](#1.1) section.

## Database Overview

```mermaid
graph TD
    subgraph "User Management Domain"
        User["user"]
        UserGroup["usergroup"]
        UserWithGroup["userwithgroup"]
        Function["function_"]
        FunctionWithGroup["functionwithgroup"]
    end
    
    subgraph "Regional Domain"
        Region["region"]
    end
    
    subgraph "Order Management Domain"
        FreightOrder["freight_order (HY-prefix)"]
        TransportContract["transport_contract (HZ-prefix)"]
        Transit["transit_info"]
    end
    
    subgraph "Settlement Domain"
        CustomerBillClear["customer_bill_clear"]
        DriverClear["driver_clear"]
        ProxyFeeClear["proxy_fee_clear"]
        ExtraClear["extra_clear"]
    end
    
    User --- UserWithGroup
    UserGroup --- UserWithGroup
    UserGroup --- FunctionWithGroup
    Function --- FunctionWithGroup
    
    FreightOrder --- TransportContract
    FreightOrder --- Transit
    
    FreightOrder --- CustomerBillClear
    TransportContract --- DriverClear
    FreightOrder --- ProxyFeeClear
    
    Region --- FreightOrder
    Region --- User
```

Sources: [sql/logistics.sql:1-26]()

## User and Authorization Schema

The user management domain consists of tables that handle authentication, user grouping, and role-based access control.

```mermaid
erDiagram
    "user" {
        string login_id PK
        string password
        string user_name
        string email
        string phone
        int region_id FK
    }
    
    "usergroup" {
        int group_id PK
        string description
        string group_name
    }
    
    "userwithgroup" {
        int id PK
        int group_id FK
        string login_id FK
    }
    
    "function_" {
        int function_id PK
        string page_name
        string description
    }
    
    "functionwithgroup" {
        int id PK
        int function_id FK
        int group_id FK
    }
    
    "user" ||--o{ "userwithgroup" : "has"
    "usergroup" ||--o{ "userwithgroup" : "contains"
    "usergroup" ||--o{ "functionwithgroup" : "has_permissions"
    "function_" ||--o{ "functionwithgroup" : "assigned_to"
```

The user management schema implements a role-based access control system:

- `user`: Stores user credentials and personal information
- `usergroup`: Defines groups like Management, Billing, Finance, etc.
- `userwithgroup`: Many-to-many relationship linking users to groups
- `function_`: System functions/pages that can be accessed
- `functionwithgroup`: Many-to-many relationship defining which groups have access to which functions

The system includes predefined user groups serving different roles in the logistics management process:
1. Management Group (`group_id` = 1)
2. Billing Group (`group_id` = 2)
3. Finance Group (`group_id` = 3)
4. Customer Service Group (`group_id` = 4)
5. Monitoring Group (`group_id` = 5)
6. Customer Group (`group_id` = 6)
7. Driver Group (`group_id` = 7)

Sources: [sql/logistics.sql:3-22]()

## Regional Management Schema

```mermaid
erDiagram
    "region" {
        int region_id PK
        string region_name
    }
    
    "user" {
        string login_id PK
        int region_id FK
    }
    
    "freight_order" {
        string order_id PK "HY-prefix"
        int source_region_id FK
        int dest_region_id FK
    }
    
    "region" ||--o{ "user" : "assigned_to"
    "region" ||--o{ "freight_order" : "source"
    "region" ||--o{ "freight_order" : "destination"
```

The regional management schema handles the geographic service areas in the Yangtze River Delta region:

- `region`: Defines geographical operational regions
- Predefined regions include Nanjing (1), Changzhou (2), Zhenjiang (3), Wuxi (4), Suzhou (5), and Shanghai (6)
- Users are assigned to regions, and freight orders specify source and destination regions

Sources: [sql/logistics.sql:24-25]()

## Freight Order and Transportation Schema

```mermaid
erDiagram
    "freight_order" {
        string order_id PK "HY-prefix"
        int source_region_id FK
        int dest_region_id FK
        string customer_id FK
        date creation_date
        string goods_type
        double weight
        double volume
        string status
    }
    
    "transport_contract" {
        string contract_id PK "HZ-prefix"
        string order_id FK
        string driver_id FK
        date assignment_date
        double transport_fee
        string status
    }
    
    "transit_info" {
        int transit_id PK
        string order_id FK
        date transit_date
        string transit_location
        string status
    }
    
    "callback" {
        int callback_id PK
        string order_id FK
        string callback_type
        date callback_date
        string status
    }
    
    "freight_order" ||--o| "transport_contract" : "assigned_to"
    "freight_order" ||--o{ "transit_info" : "might_have"
    "freight_order" ||--o{ "callback" : "has"
```

The freight order schema represents the complete lifecycle of goods transport:

- `freight_order`: Central entity with HY-prefix IDs representing customer shipment orders
- `transport_contract`: HZ-prefix contracts assigned to drivers for specific freight orders
- `transit_info`: Records transit points for multi-leg shipments
- `callback`: Tracks various types of notifications (pickup, arrival, transit, etc.)

This schema supports the order lifecycle detailed in [Freight Order Lifecycle](#2).

## Settlement Schema

```mermaid
erDiagram
    "customer_bill_clear" {
        int clear_id PK
        string order_id FK
        date clear_date
        double amount
        string status
    }
    
    "driver_clear" {
        int clear_id PK
        string contract_id FK
        date clear_date
        double amount
        string status
    }
    
    "proxy_fee_clear" {
        int clear_id PK
        string order_id FK
        date clear_date
        double amount
        string status
    }
    
    "extra_clear" {
        int clear_id PK
        string order_id FK
        string clear_type
        date clear_date
        double amount
        string status
    }
    
    "freight_order" ||--o| "customer_bill_clear" : "settled_by"
    "transport_contract" ||--o| "driver_clear" : "settled_by"
    "freight_order" ||--o| "proxy_fee_clear" : "has_COD"
    "freight_order" ||--o{ "extra_clear" : "has_misc_fees"
```

The settlement schema handles financial transactions for various aspects of the logistics process:

- `customer_bill_clear`: Tracks settlement of customer freight payments
- `driver_clear`: Records payments to drivers for completed transportation
- `proxy_fee_clear`: Manages cash-on-delivery (COD) settlement
- `extra_clear`: Handles miscellaneous fees and charges

This database design supports the settlement processes detailed in [Settlement and Clearing](#2.3).

## Database Integrity and Relationships

The database implements several types of relationships to maintain data integrity:

1. **One-to-Many Relationships**:
   - User to Freight Order (a user can create multiple orders)
   - Region to User (a region contains multiple users)
   - Freight Order to Transport Contract (an order is fulfilled by one contract)

2. **Many-to-Many Relationships** (using junction tables):
   - Users to User Groups (via `userwithgroup`)
   - User Groups to Functions (via `functionwithgroup`)

3. **Referential Integrity**:
   - Foreign key constraints ensure that relationships between tables remain valid
   - For example, a transport contract cannot exist without a valid freight order

## Database Connection Configuration

The application connects to the database using Druid DataSource configured in the application properties file. For specific configuration details, refer to [System Configuration](#4.1).

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/com/ansel/controller/ClearController.java](src/main/java/com/ansel/controller/ClearController.java)

</details>



This document provides a comprehensive overview of the API endpoints available in the logistics management system. The primary focus is on documenting the settlement-related APIs, which are central to the financial operations of the logistics platform. For information about system configuration, see [System Configuration](#4.1), and for database structure details, see [Database Schema](#4.2).

## API Architecture Overview

The logistics management system implements a RESTful API architecture using Spring Boot 2.0. All endpoints follow REST conventions, with appropriate HTTP methods used for different operations.

```mermaid
graph TD
    Client["Client Application"] -->|HTTP Requests| API["REST API Layer"]
    API --> Controllers["Spring Controllers"]
    Controllers --> Services["Service Layer"]
    Services --> Repositories["Repository Layer"]
    Repositories --> Database[(MySQL Database)]
    
    subgraph "API Controllers"
        ClearController["ClearController"]
        BillController["Bill Management"]
        CargoController["Cargo Management"]
        ArrivalController["Arrival Management"]
        UserController["User Management"]
    end
    
    API --> ClearController
    API --> BillController
    API --> CargoController
    API --> ArrivalController
    API --> UserController
```

Sources: [src/main/java/com/ansel/controller/ClearController.java:1-159](), [README.md:1-36]()

## Common Response Format

The API uses a standardized response format encapsulated in the `Result` class, which includes status code, message, count of results, and the data payload.

```mermaid
classDiagram
    class Result {
        +int code
        +String msg
        +int count
        +List data
    }
    
    class ResponseEntity {
        +HttpStatus status
        +T body
    }
    
    Result --> ResponseEntity: Used with
```

Sources: [src/main/java/com/ansel/controller/ClearController.java:41-43](), [src/main/java/com/ansel/controller/ClearController.java:108-110]()

## Settlement API Endpoints

The settlement APIs are handled primarily by the `ClearController` class, which manages various types of financial settlements within the logistics system.

### Settlement API Structure

```mermaid
graph TD
    Clear["/clear"] --> DriverClear["Driver Settlement"]
    Clear --> CustomerClear["Customer Settlement"]
    Clear --> ProxyClear["Proxy Fee Settlement"]
    Clear --> ExtraClear["Miscellaneous Fees"]
    
    DriverClear --> SelectClearDri["/selectClearDri/{eventName}"]
    DriverClear --> SelectDriverClearByCode["/selectDriverClearByCode/{goodsBillCode}"]
    DriverClear --> AddDriClear["/addDriClear"]
    
    CustomerClear --> SelectClearCus["/selectclearCus/{eventName}"]
    CustomerClear --> SelectCustomerBillClearByCode["/selectCustomerBillClearByCode/{goodsBillCode}"]
    CustomerClear --> AddCusClear["/addCusClear"]
    
    ProxyClear --> SelectClearHelp["/selectClearHelp/{eventName}"]
    ProxyClear --> SelectHelpBillClearByCode["/selectHelpBillClearByCode/{goodsBillCode}"]
    ProxyClear --> AddCHelpClear["/addCHelpClear"]
    
    ExtraClear --> AddExtraClear["/addExtraClear"]
    ExtraClear --> SelectAllExtraClear["/selectAllExtraClear"]
```

Sources: [src/main/java/com/ansel/controller/ClearController.java:30-159]()

### Driver Settlement APIs

The driver settlement APIs manage the financial clearing operations related to drivers who transport goods.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/clear/selectClearDri/{eventName}` | GET | Retrieves all uncleared driver settlements based on event status |
| `/clear/selectDriverClearByCode/{goodsBillCode}` | GET | Retrieves specific driver settlement details by goods bill code |
| `/clear/addDriClear` | PUT | Updates driver settlement with clearing information |

#### Request/Response Examples for Driver Settlement

For the `/clear/selectClearDri/{eventName}` endpoint:
- Request: GET with `eventName` path variable (e.g., "未结")
- Response: List of `DriverClear` objects with settlement details

For the `/clear/addDriClear` endpoint:
- Request: PUT with `DriverClear` object containing settlement data
- Response: Success or error message

Sources: [src/main/java/com/ansel/controller/ClearController.java:39-66]()

### Customer Settlement APIs

The customer settlement APIs handle financial clearing related to customer freight orders.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/clear/selectclearCus/{eventName}` | GET | Retrieves all uncleared customer settlements based on event status |
| `/clear/selectCustomerBillClearByCode/{goodsBillCode}` | GET | Retrieves specific customer settlement details by goods bill code |
| `/clear/addCusClear` | PUT | Updates customer settlement with clearing information |

Sources: [src/main/java/com/ansel/controller/ClearController.java:70-101]()

### Proxy Fee Settlement APIs

These APIs manage the settlement of cash-on-delivery fees collected on behalf of customers.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/clear/selectClearHelp/{eventName}` | GET | Retrieves all uncleared proxy fee settlements based on event status |
| `/clear/selectHelpBillClearByCode/{goodsBillCode}` | GET | Retrieves specific proxy fee settlement details by goods bill code |
| `/clear/addCHelpClear` | PUT | Updates proxy fee settlement with clearing information |

Sources: [src/main/java/com/ansel/controller/ClearController.java:106-133]()

### Miscellaneous Fee Settlement APIs

These APIs handle additional fees that may arise during the logistics process, such as loading fees or unexpected expenses.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/clear/addExtraClear` | POST | Creates a new miscellaneous fee settlement record |
| `/clear/selectAllExtraClear` | GET | Retrieves all miscellaneous fee settlements with pagination |

The miscellaneous fee settlement APIs support pagination through the `pageNum` and `limit` request parameters.

Sources: [src/main/java/com/ansel/controller/ClearController.java:138-158]()

## API Endpoint Integration with Settlement System

The settlement APIs integrate with the broader settlement system within the logistics platform, handling four main types of financial clearing.

```mermaid
graph LR
    GoodsBill["Goods Bill (HY-prefix)"] -->|Results in| CustomerSettlement["Customer Settlement"]
    TransportContract["Transport Contract (HZ-prefix)"] -->|Results in| DriverSettlement["Driver Settlement"]
    CashOnDelivery["Cash on Delivery Service"] -->|Results in| ProxySettlement["Proxy Fee Settlement"]
    AdditionalServices["Additional Services"] -->|Results in| MiscSettlement["Miscellaneous Settlement"]
    
    CustomerSettlement -->|Managed by| CustomerBillClear["CustomerBillClear API"]
    DriverSettlement -->|Managed by| DriverClear["DriverClear API"]
    ProxySettlement -->|Managed by| ProxyFeeClear["ProxyFeeClear API"]
    MiscSettlement -->|Managed by| ExtraClear["ExtraClear API"]
    
    CustomerBillClear --> ClearController["ClearController"]
    DriverClear --> ClearController
    ProxyFeeClear --> ClearController
    ExtraClear --> ClearController
    
    ClearController -->|Processes| SettlementService["IClearService"]
```

Sources: [src/main/java/com/ansel/controller/ClearController.java:17-21](), [src/main/java/com/ansel/controller/ClearController.java:33-34]()

## Settlement API Response Structure

The settlement APIs use a standardized response structure for list operations and specific entity responses for detail operations.

For list operations like `/clear/selectClearDri/{eventName}`, the response follows the `Result` structure:

```
{
  "code": 200,
  "msg": "SUCCESS",
  "count": [number of records],
  "data": [array of settlement objects]
}
```

For detail operations like `/clear/selectDriverClearByCode/{goodsBillCode}`, the response is the specific entity object:

```
{
  "id": [id],
  "goodsBillCode": "[bill code]",
  "balanceDate": "[date]",
  ...other fields specific to the settlement type
}
```

For update and create operations, the response is a simple string:
- "SUCCESS" for successful operations
- "ERROR" for failed operations

Sources: [src/main/java/com/ansel/controller/ClearController.java:41-43](), [src/main/java/com/ansel/controller/ClearController.java:51-52](), [src/main/java/com/ansel/controller/ClearController.java:62-65]()

## API Usage in Settlement Workflow

The settlement APIs are integrated into the broader freight order lifecycle, specifically in the settlement phase after delivery confirmation.

```mermaid
flowchart TD
    OrderCreation["Order Creation"] -->|Generates| GoodsBill["Goods Bill (HY-prefix)"]
    GoodsBill -->|Assigned to driver| Distribution["Distribution"]
    Distribution -->|Creates| TransportContract["Transport Contract (HZ-prefix)"]
    
    TransportContract -->|Delivery completed| Arrival["Arrival Confirmation"]
    Arrival -->|Triggers settlement| SettlementProcess["Settlement Process"]
    
    subgraph "Settlement Process"
        direction TB
        DriverSettlement["Driver Settlement API"]
        CustomerSettlement["Customer Settlement API"]
        ProxySettlement["Proxy Fee Settlement API"]
        MiscellaneousSettlement["Miscellaneous Settlement API"]
    end
    
    SettlementProcess -->|Settlement completed| CompletedOrder["Completed Order"]
```

Sources: [README.md:62-67](), [src/main/java/com/ansel/controller/ClearController.java:30-159]()

## API Authentication and Security

The API uses Cross-Origin Resource Sharing (CORS) to allow requests from different origins, as indicated by the `@CrossOrigin` annotation on the controller. API requests should include appropriate authentication credentials, though the specific authentication mechanism is not detailed in the provided code.

The API endpoints are documented using Swagger 2.0 API documentation, as indicated by the `@Api` annotation. This provides interactive documentation for API users.

Sources: [src/main/java/com/ansel/controller/ClearController.java:24-29](), [README.md:111-118]()

---

# Page: Licensing and Contribution

# Licensing and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms of the Logistics Management System and provides guidance on how to contribute to the project. For information about the system's technical implementation, please refer to [Technical Implementation](#4).

## 1. Licensing Information

The logistics-back system is licensed under the MIT License, which is a permissive free software license that places minimal restrictions on reuse.

### 1.1 MIT License Terms

The MIT License grants the following permissions:

- Use the software commercially
- Modify the source code
- Distribute the software
- Use and modify the software privately
- Sublicense the software

These permissions come with limited restrictions:

- The original license and copyright notice must be included in all copies or substantial portions of the software
- The software is provided "as is" without warranty of any kind

The complete license text can be found in the LICENSE file in the root of the repository.

```mermaid
graph TD
    A["MIT License"]
    B["Rights Granted"]
    C["Obligations"]
    D["Limitations"]
    
    A --> B
    A --> C
    A --> D
    
    B --> B1["Use commercially"]
    B --> B2["Modify code"]
    B --> B3["Distribute"]
    B --> B4["Sublicense"]
    
    C --> C1["Include original license"]
    C --> C2["Include copyright notice"]
    
    D --> D1["No warranty"]
    D --> D2["No liability"]
```

Sources: [LICENSE:1-21]()

### 1.2 Copyright Information

The copyright for the logistics-back system is held by:

```
Copyright (c) 2018 anselleeyy
```

Sources: [LICENSE:3]()

## 2. Contribution Guidelines

This section outlines how you can contribute to the logistics-back project, including setting up your development environment, making changes, and submitting contributions.

### 2.1 Development Environment Setup

To contribute to the project, you'll need to set up your local development environment with the following prerequisites:

| Requirement | Version |
|-------------|---------|
| Java JDK    | 1.8+    |
| Maven       | 3.0+    |
| MySQL       | 5.7+    |
| Git         | Latest  |

#### Setup Process

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Configure MySQL"]
    C --> D["Set Application Properties"]
    D --> E["Build with Maven"]
    E --> F["Run Application"]
```

Sources: Based on standard Spring Boot application setup

### 2.2 Making Changes

When contributing to the project, follow these best practices:

1. Create a feature branch from the main branch
2. Make your changes in small, logical commits
3. Follow the existing code style and patterns
4. Add tests for new functionality
5. Ensure all tests pass before submitting your changes

### 2.3 Pull Request Process

The contribution workflow follows the standard GitHub pull request process:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Make Changes"]
    C --> D["Run Tests"]
    D --> E["Submit Pull Request"]
    E --> F["Code Review"]
    F --> G{Approved?}
    G -->|Yes| H["Merge to Main"]
    G -->|No| I["Address Feedback"]
    I --> F
```

#### Pull Request Guidelines

1. Provide a descriptive title
2. Reference any related issues
3. Include a detailed description of changes
4. Update documentation as needed
5. Ensure CI tests pass

## 3. Code Standards and Architecture

When contributing to the logistics-back project, maintain consistency with the existing architectural patterns and code standards.

### 3.1 Project Structure

The project follows a standard Spring Boot application structure with layered architecture:

```mermaid
graph TD
    A["Controller Layer"] --> B["Service Layer"]
    B --> C["Repository Layer"]
    C --> D["Entity Layer"]
    
    A1["*.controller.*"] -.-> A
    B1["*.service.*"] -.-> B
    B2["*.service.impl.*"] -.-> B
    C1["*.repository.*"] -.-> C
    D1["*.entity.*"] -.-> D
```

### 3.2 Coding Standards

Follow these coding standards when contributing:

| Aspect | Standard |
|--------|----------|
| Code Style | Java standard conventions |
| Naming | CamelCase for methods and variables |
|  | PascalCase for classes |
|  | Lowercase with underscores for properties files |
| Comments | JavaDoc for public methods |
| Logging | Use SLF4J logging framework |
| Testing | Unit tests for service logic |
| | Integration tests for REST endpoints |

## 4. Issue Reporting and Feature Requests

### 4.1 Bug Reports

When reporting bugs, include:

1. Description of the issue
2. Steps to reproduce
3. Expected vs. actual behavior
4. System information (OS, Java version, etc.)
5. Relevant logs or screenshots

### 4.2 Feature Requests

For feature requests, provide:

1. Clear description of the feature
2. Rationale for adding this feature
3. Any relevant mockups or examples
4. How it integrates with the existing system

## 5. License Compatibility with Dependencies

The MIT License is compatible with most open-source licenses, but when introducing new dependencies, consider license compatibility:

```mermaid
graph TD
    A["MIT License\n(logistics-back)"]
    
    B["Compatible Licenses"]
    C["Potentially Incompatible"]
    
    A --- B
    A --- C
    
    B --> B1["Apache 2.0"]
    B --> B2["BSD"]
    B --> B3["MIT"]
    B --> B4["ISC"]
    
    C --> C1["GPL v3"]
    C --> C2["AGPL"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
```

Sources: [LICENSE:1-21]()

## 6. Relationship Between License and Code Base Components

The MIT License applies to all components within the logistics-back system:

```mermaid
graph TD
    A["MIT License"] --> B["logistics-back Repository"]
    
    B --> C["Core Application"]
    B --> D["Order Management"]
    B --> E["Vehicle Management"]
    B --> F["Settlement Management"]
    B --> G["Customer Service Management"]
    B --> H["System Management"]
    B --> I["Application Management"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
```

Sources: [LICENSE:1-21]()

This licensing and contribution guide aims to facilitate community involvement while maintaining the project's quality and consistency. All contributions that adhere to these guidelines are welcome and appreciated.