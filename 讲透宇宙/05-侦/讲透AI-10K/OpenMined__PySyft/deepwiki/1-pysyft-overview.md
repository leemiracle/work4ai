<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMined/PySyft · page 1 PySyft Overview · fetched 2026-11-19 -->

# PySyft Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [VERSION](VERSION)
- [packages/grid/VERSION](packages/grid/VERSION)
- [packages/grid/devspace.yaml](packages/grid/devspace.yaml)
- [packages/grid/frontend/package.json](packages/grid/frontend/package.json)
- [packages/grid/helm/repo/index.yaml](packages/grid/helm/repo/index.yaml)
- [packages/grid/helm/syft/Chart.yaml](packages/grid/helm/syft/Chart.yaml)
- [packages/syft/setup.cfg](packages/syft/setup.cfg)
- [packages/syft/src/syft/VERSION](packages/syft/src/syft/VERSION)
- [packages/syft/src/syft/__init__.py](packages/syft/src/syft/__init__.py)
- [packages/syftcli/manifest.yml](packages/syftcli/manifest.yml)
- [releases.md](releases.md)

</details>



## Introduction

PySyft is a privacy-preserving machine learning framework that enables data science on data you are not allowed to see. It allows data scientists to analyze and build models on sensitive data without getting direct access to the raw information. This unique capability is achieved through a distributed architecture that maintains data privacy while enabling remote computation.

PySyft is developed by OpenMined, a non-profit foundation dedicated to creating technology infrastructure that helps researchers analyze data without needing a copy or direct access.

Sources: [README.md:1-189](), [packages/syft/setup.cfg:1-10]()

## Core Concept: Remote Data Science

PySyft introduces the concept of "Remote Data Science" - allowing data scientists to analyze and work with data without seeing or obtaining a copy of it. This paradigm shift addresses critical concerns in data sharing:

- **Legal risks**: Regulatory compliance with frameworks like GDPR, HIPAA, etc.
- **Privacy invasion**: Protection against misuse of sensitive information
- **Intellectual property**: Prevention of unauthorized copying or redistribution
- **Ethical use**: Allowing data owners to define acceptable usage policies

The core innovation is the "Datasite" - similar to a website but for data. Data owners host these secure environments where data scientists can submit code for execution without accessing the underlying data directly.

Sources: [README.md:121-127]()

## Architecture Overview

PySyft follows a client-server architecture with strong emphasis on security, privacy, and controlled access.

```mermaid
graph TD
    subgraph "Client Side"
        Client["SyftClient"] --> DataClient["DatasiteClient"]
        Client --> GWClient["GatewayClient"]
        Client --> EncClient["EnclaveClient"]
    end

    subgraph "Server Infrastructure"
        Datasite["Datasite Server"]
        Gateway["Gateway Server"]
        Enclave["Enclave Server"]
        
        Datasite <--> Gateway
        Datasite <--> Enclave
        Gateway <--> Enclave
    end

    subgraph "Core Components"
        UC["UserCode Execution"]
        DS["Dataset Management"]
        ACT["Action Objects"]
        NS["Network Services"]
        AUTH["Authentication"]
        BS["Blob Storage"]
    end

    DataClient --> Datasite
    GWClient --> Gateway
    EncClient --> Enclave
    
    Datasite --> UC
    Datasite --> DS
    Datasite --> ACT
    Datasite --> NS
    Datasite --> AUTH
    Datasite --> BS
    
    Gateway --> NS
    Gateway --> AUTH
    
    Enclave --> UC
    Enclave --> ACT
    Enclave --> AUTH

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Client,DataClient,GWClient,EncClient,Datasite,Gateway,Enclave,UC,DS,ACT,NS,AUTH,BS component;
```

**Architecture Highlights:**

1. **Client Components**: Users interact with the system through client interfaces:
   - `SyftClient`: Main client class for user interaction with the system
   - `DatasiteClient`: Connects to Datasite servers that host data
   - `GatewayClient`: Connects to Gateway servers that route requests
   - `EnclaveClient`: Connects to secure Enclave environments

2. **Server Components**: The server infrastructure consists of:
   - **Datasite Server**: Hosts and protects data, enforces privacy policies
   - **Gateway Server**: Acts as a connection point between networks
   - **Enclave Server**: Provides secure execution environments

3. **Core Components**: These components provide the functionality:
   - **UserCode Execution**: Processes submitted user code in a controlled environment
   - **Dataset Management**: Handles data storage, retrieval, and access policies
   - **Action Objects**: Manages operations on data through abstract action interfaces
   - **Network Services**: Facilitates communication between components
   - **Authentication**: Controls access to the system
   - **Blob Storage**: Stores and manages binary data

Sources: [packages/syft/src/syft/__init__.py:1-160](), [packages/grid/devspace.yaml:1-40]()

## Remote Data Science Workflow

The typical workflow in PySyft demonstrates how privacy-preserving data science works:

```mermaid
sequenceDiagram
    participant DS as "Data Scientist"
    participant SC as "SyftClient"
    participant DSite as "Datasite Server"
    participant Pool as "Worker Pool"
    participant DO as "Data Owner"

    DS->>SC: Create client connection
    SC->>DSite: Authenticate (login/register)
    Note over DS,DSite: Authentication established
    
    DO->>DSite: Upload datasets
    DO->>DSite: Define access policies
    
    DS->>SC: Submit code/queries
    SC->>DSite: Send code with policies
    DSite->>DO: Request code review
    
    alt Code Approved
        DO->>DSite: Approve execution
        DSite->>Pool: Execute in protected environment
        Pool->>DSite: Return filtered results
        DSite->>SC: Return privacy-compliant results
        SC->>DS: Present results
    else Code Rejected
        DO->>DSite: Reject execution
        DSite->>SC: Send rejection notification
        SC->>DS: Display rejection message
    end
```

This workflow ensures:
1. Data owners maintain full control over their data
2. Code and queries are vetted before execution
3. Results are filtered according to privacy policies
4. Data scientists gain insights without accessing raw data

Sources: [README.md:67-91]()

## Key System Components

### 1. Client Components

The client-side of PySyft provides interfaces for data scientists to connect to and interact with datasites.

```mermaid
graph TD
    subgraph "Client API"
        SC["sy.SyftClient"]
        SC --> Login["sy.login()"]
        SC --> Guest["sy.login_as_guest()"]
        SC --> Register["sy.register()"]
        SC --> Connect["sy.connect()"]
    end
    
    subgraph "Client Types"
        DC["DatasiteClient"]
        GC["GatewayClient"]
        EC["EnclaveClient"]
    end
    
    subgraph "Client API Components"
        DC --> Datasets["client.datasets"]
        DC --> Users["client.users"]
        DC --> Code["client.code"]
        DC --> Requests["client.requests"]
        DC --> Policies["client.policy"]
        DC --> Settings["client.settings"]
        DC --> Sync["client.sync"]
    end
    
    SC --> DC
    SC --> GC
    SC --> EC

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class SC,Login,Guest,Register,Connect,DC,GC,EC,Datasets,Users,Code,Requests,Policies,Settings,Sync component;
```

**Client API and Methods:**
- `sy.login()`: Authenticate with a server using credentials
- `sy.login_as_guest()`: Connect as a guest user with limited permissions
- `sy.register()`: Create a new user account on a server
- `sy.connect()`: Connect to a server with existing credentials

**Client Types:**
- `DatasiteClient`: Main client for interacting with data servers
- `GatewayClient`: Client for connecting through gateway servers
- `EnclaveClient`: Client for secure enclave connections

**API Components:**
- `.datasets`: Access and manage datasets
- `.users`: User management functionality
- `.code`: Submit and manage code for execution
- `.requests`: Create and track requests for data access
- `.policy`: Define and manage access policies
- `.settings`: Configure client settings
- `.sync`: Synchronize data between servers

Sources: [packages/syft/src/syft/__init__.py:11-22](), [README.md:82-117]()

### 2. Server Infrastructure

PySyft's server infrastructure consists of three main server types that work together to provide secure and controlled data access.

```mermaid
graph TD
    subgraph "Server Types"
        direction LR
        DS["Datasite (sy.Datasite)"]
        GW["Gateway (sy.Gateway)"]
        EN["Enclave (sy.Enclave)"]
    end
    
    subgraph "Deployment Options"
        PY["Python Process"]
        DC["Docker Container"]
        K8S["Kubernetes Cluster"]
    end
    
    subgraph "Storage Systems"
        SQL["SQLite"]
        PG["PostgreSQL"]
        SWF["SeaweedFS"]
    end
    
    DS --> SQL
    DS --> PG
    DS --> SWF
    
    PY --> DS
    DC --> DS
    K8S --> DS
    
    PY --> GW
    DC --> GW
    K8S --> GW
    
    PY --> EN
    DC --> EN
    K8S --> EN
    
    DS <--"Data sync"--> GW
    DS <--"Secure execution"--> EN
    GW <--"Network bridge"--> EN

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class DS,GW,EN,PY,DC,K8S,SQL,PG,SWF component;
```

**Server Components:**

1. **Datasite Server (`sy.Datasite`):**
   - Hosts and protects datasets
   - Enforces access policies and permissions
   - Manages user code execution requests
   - Interfaces with storage systems

2. **Gateway Server (`sy.Gateway`):**
   - Acts as a connection point between networks
   - Facilitates access to datasites across network boundaries
   - Provides network-level security and routing

3. **Enclave Server (`sy.Enclave`):**
   - Provides secure execution environments
   - Offers additional security guarantees for sensitive computations
   - Implements trusted execution capabilities

**Deployment Options:**
- Python process (for development)
- Docker containers (for production)
- Kubernetes clusters (for scalable deployment)

**Storage Systems:**
- SQLite (for small deployments)
- PostgreSQL (for production environments)
- SeaweedFS (for blob/binary data storage)

Sources: [packages/syft/src/syft/__init__.py:42-48](), [packages/grid/devspace.yaml:34-66]()

### 3. Policy System

PySyft's policy system is a core security mechanism that governs what data can be accessed and what results can be returned.

```mermaid
graph TD
    subgraph "Policy Types"
        IP["Input Policies"]
        OP["Output Policies"]
        CP["Custom Policies"]
    end
    
    subgraph "Input Policy Implementations"
        UIP["UserInputPolicy"]
        MIP["MixedInputPolicy"]
        EM["ExactMatch"]
    end
    
    subgraph "Output Policy Implementations"
        UOP["UserOutputPolicy"]
        SEO["SingleExecutionExactOutput"]
    end
    
    subgraph "Policy Components"
        Const["Constant"]
        Rule["Policy Rules"]
        Matching["Pattern Matching"]
    end
    
    IP --> UIP
    IP --> MIP
    IP --> EM
    
    OP --> UOP
    OP --> SEO
    
    UIP --> Rule
    MIP --> Rule
    EM --> Matching
    
    UOP --> Rule
    SEO --> Matching
    
    CP --> IP
    CP --> OP
    
    Const --> Rule

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class IP,OP,CP,UIP,MIP,EM,UOP,SEO,Const,Rule,Matching component;
```

**Policy Types:**

1. **Input Policies:**
   - Control what data a function can access
   - Define allowed dataset patterns and access criteria
   - Implemented through `UserInputPolicy`, `MixedInputPolicy`, and `ExactMatch`

2. **Output Policies:**
   - Control what results can be returned
   - Define privacy thresholds and output filtering
   - Implemented through `UserOutputPolicy` and `SingleExecutionExactOutput`

3. **Custom Policies:**
   - Allow for specialized policy rules
   - Combine input and output policies
   - Implement domain-specific privacy requirements

These policies ensure that:
- Data scientists can only access authorized datasets
- Results conform to privacy and confidentiality requirements
- Data owners maintain control over their information

Sources: [packages/syft/src/syft/__init__.py:64-71](), [README.md:113-114]()

## Installation and Setup

### Client Installation

Installing PySyft client is straightforward using pip:

```
pip install -U "syft[data_science]"
```

For the stable version:
```
pip install -U syft
```

For the latest beta version:
```
pip install -U syft --pre
```

Sources: [README.md:29-33](), [releases.md:11-14]()

### Server Deployment

PySyft servers can be deployed in various ways:

1. **Development Server (Python):**
   ```python
   import syft as sy
   
   sy.requires(">=0.9.5,<0.9.6")
   
   server = sy.orchestra.launch(
       name="my-datasite",
       port=8080,
       create_producer=True,
       n_consumers=1,
       reset=True
   )
   ```

2. **Command Line:**
   ```bash
   syft launch --name=my-datasite --port=8080 --reset=True
   ```

3. **Docker & Kubernetes:**
   PySyft can be deployed using container technologies for production environments.

Sources: [README.md:38-62](), [packages/grid/devspace.yaml:67-288]()

## Client Connection

Once PySyft is installed, connecting to a datasite is done through the client API:

```python
import syft as sy

sy.requires(">=0.9.5,<0.9.6")

datasite_client = sy.login(
    port=8080,
    email="your_email@example.com",
    password="your_password"
)
```

Alternative connection methods:
- `sy.login_as_guest()`: Connect as a guest user
- `sy.register()`: Create a new account and connect
- `sy.connect()`: Connect with pre-existing credentials

Sources: [README.md:67-80](), [packages/syft/src/syft/__init__.py:11-22]()

## Key Features

### 1. Secure Code Execution

PySyft enables secure execution of arbitrary Python code on protected data:

```mermaid
graph LR
    subgraph "Code Submission"
        Code["User Code"]
        SyftFn["sy.syft_function()"]
        Client["SyftClient"]
    end
    
    subgraph "Execution Flow"
        Request["Code Request"]
        Review["Owner Review"]
        Worker["Worker Pool"]
        Results["Privacy-Filtered Results"]
    end
    
    Code --> SyftFn
    SyftFn --> Client
    Client --> Request
    Request --> Review
    Review --> Worker
    Worker --> Results
    Results --> Client

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Code,SyftFn,Client,Request,Review,Worker,Results component;
```

The system supports:
- Execution of Python code with numpy, pandas, and other data science libraries
- Third-party library execution (if allowed by the datasite)
- Privacy-preserving execution in isolated worker environments

Sources: [packages/syft/src/syft/__init__.py:56-58]()

### 2. Dataset Management

PySyft provides a comprehensive API for managing datasets:

```mermaid
graph TD
    subgraph "Dataset Components"
        DS["Dataset"]
        Asset["Asset"]
        Contributor["Contributor"]
    end
    
    subgraph "Operations"
        Upload["Upload"]
        Access["Access Control"]
        Query["Query"]
        Versioning["Versioning"]
    end
    
    DS --> Asset
    DS --> Contributor
    
    Upload --> DS
    DS --> Access
    DS --> Query
    DS --> Versioning

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class DS,Asset,Contributor,Upload,Access,Query,Versioning component;
```

Key functionality:
- Creating and managing datasets
- Adding assets (data files) to datasets
- Controlling access through policies
- Tracking dataset lineage and versioning

Sources: [packages/syft/src/syft/__init__.py:60-62](), [README.md:103]()

### 3. Synchronization System

PySyft includes a robust synchronization system for maintaining consistency between servers:

```mermaid
graph TD
    subgraph "Sync Components"
        SS["SyncService"]
        SD["State Differences"]
        OD["Object Differences"]
        RW["Resolution Widgets"]
    end
    
    subgraph "Sync Functions"
        Compare["sy.compare_states()"]
        CompClient["sy.compare_clients()"]
        Sync["sy.sync()"]
    end
    
    subgraph "Sync-enabled Objects"
        Code["UserCode"]
        Dataset["Dataset"]
        Request["Request"]
        Job["Job"]
    end
    
    Compare --> SD
    CompClient --> SS
    Sync --> SS
    
    SS --> SD
    SD --> OD
    OD --> RW
    
    Code --> SS
    Dataset --> SS
    Request --> SS
    Job --> SS

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class SS,SD,OD,RW,Compare,CompClient,Sync,Code,Dataset,Request,Job component;
```

The synchronization system enables:
- Tracking differences between server states
- Resolving conflicts during synchronization
- Enabling secure data flow between high and low-security environments
- Maintaining data consistency across distributed components

Sources: [packages/syft/src/syft/__init__.py:25-27](), [README.md:119]()

## Current Version and Project Status

PySyft is currently at version **0.9.6-beta.6** (as of the documentation date).

- **Latest Stable Release**: 0.9.5
- **Latest Beta Release**: 0.9.6-beta.6

The project is under active development by the OpenMined community, with regular releases and improvements. It is licensed under the Apache License 2.0.

Sources: [packages/syft/src/syft/__init__.py:1](), [VERSION:1-2](), [.bumpversion.cfg:1-3](), [LICENSE:1-213]()

## Related Documentation

For more detailed information about specific components of PySyft, please refer to:

- [Core Concepts](#1.1) - Fundamental concepts in PySyft
- [System Components](#1.2) - Overview of the major components and their interactions
- [Architecture](#2) - Detailed architecture explanation
- [Server Components](#3) - Information about different server types
- [Policy System](#6) - Details about the policy system

Sources: [README.md:82-119]()

---

