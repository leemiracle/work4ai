<!-- source: DeepWiki mcp.deepwiki.com · repo anselleeyy/logistics-back · page 1 Logistics Management System Overview · fetched 2026-11-17 -->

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

