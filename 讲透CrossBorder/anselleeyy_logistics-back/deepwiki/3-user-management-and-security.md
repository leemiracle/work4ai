<!-- source: DeepWiki mcp.deepwiki.com · repo anselleeyy/logistics-back · page 3 User Management and Security · fetched 2026-11-17 -->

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

