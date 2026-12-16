# Page: PySyft Overview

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [releases.md](releases.md)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



This page explains the fundamental concepts that power PySyft's functionality, focusing on the client-server architecture, datasites, remote data science, and the key objects and processes that make privacy-preserving computation possible. For PySyft's overall architecture, see [Architecture](#2), and for an overview of the system components, see [System Components](#1.2).

## Remote Data Science

Remote Data Science is the central capability of PySyft - enabling data analysis on data you cannot directly access or copy. With PySyft, data owners maintain control over their data while allowing data scientists to extract insights.

```mermaid
sequenceDiagram
    participant DS as "Data Scientist"
    participant DO as "Data Owner"
    participant DSite as "Datasite"
    participant Data as "Private Data"
    
    DS->>DSite: Submit Code with Policies
    DSite->>DO: Request Code Review
    
    alt Code Approved
        DO->>DSite: Approve Code
        DSite->>Data: Execute Code Securely
        Data->>DSite: Raw Results
        DSite->>DSite: Apply Output Policies
        DSite->>DS: Return Filtered Results
    else Code Denied
        DO->>DSite: Deny Code with Reason
        DSite->>DS: Notify Denial with Reason
    end
```

As shown in line 125-127 of the README.md:
> Datasites enable data scientists to **answer questions** without even seeing or acquiring a copy of the data, **within the data owners's definition of acceptable use**. We call this process **Remote Data Science**.

This approach solves the traditional challenge in data science where access to sensitive data is restricted due to privacy, security, or legal concerns.

Sources:
- [README.md:125-127]()
- [packages/syft/src/syft/service/code/user_code_service.py]()

## Datasites

Datasites are the server-side component of PySyft. They host data and enforce privacy policies while providing a secure execution environment for user code.

```mermaid
graph TD
    subgraph "Datasite Architecture"
        Data[("Private Data")] --> DS["Dataset Service"]
        Data --> AS["Action Service"]
        
        DS --> PS["Policy Service"]
        AS --> PS
        
        PS --> CS["User Code Service"]
        CS --> JS["Job Service"]
        JS --> OS["Output Service"]
        
        OS --> API["Client API"]
    end
```

The README describes datasites in lines 11-13:
> Datasites are like websites, but for data. Designed with the principles of structured transparency, they enable data owners to control how their data is protected and data scientists to use data without obtaining a copy.

A datasite implements multiple services that work together to provide secure data access:
- Dataset Service: Manages datasets and assets
- Action Service: Handles actions on data
- Policy Service: Enforces input and output policies  
- User Code Service: Manages code submission and execution
- Job Service: Coordinates execution and monitoring
- Output Service: Filters and delivers results

Sources:
- [README.md:11-13]()
- [packages/syft/src/syft/service/dataset/dataset_service.py]()
- [packages/syft/src/syft/service/action/action_service.py]()

## Client-Server Architecture

PySyft implements a client-server architecture where data scientists use client libraries to interact with server-side datasites.

```mermaid
graph TD
    subgraph "Client Hierarchy"
        SyftClient["SyftClient"] --> DatasiteClient["DatasiteClient"]
        SyftClient --> GatewayClient["GatewayClient"]
        SyftClient --> EnclaveClient["EnclaveClient"]
    end
    
    subgraph "Connection Types"
        DatasiteClient --- HTTPConnection["HTTPConnection"]
        DatasiteClient --- PythonConnection["PythonConnection"]
    end
    
    subgraph "API Structure"
        Connection["Connection"] --> APIRegistry["APIRegistry"]
        APIRegistry --> SyftAPI["SyftAPI"]
        SyftAPI --> Services["Services"]
        Services --> RemoteFunctions["RemoteFunctions"]
    end
```

The client-server architecture is implemented in:
- `SyftClient`: Base client class that provides connectivity to servers
- `DatasiteClient`, `GatewayClient`, and `EnclaveClient`: Specialized clients for different server types
- `HTTPConnection` and `PythonConnection`: Connection types for different deployment scenarios
- `SyftAPI`: Provides access to remote services and functions

The client can be initialized with:

```python
client = sy.login(
    port=8080,
    email="user@example.org",
    password="password123"
)
```

Sources:
- [packages/syft/src/syft/client/client.py:83-79]()
- [packages/syft/src/syft/client/api.py:126-168]()

## User Code

User Code represents Python code that data scientists submit for execution on private data. This code is encapsulated with policies and undergoes a review process before execution.

```mermaid
graph TD
    subgraph "User Code System"
        UserCode["UserCode"] --> RawCode["raw_code"]
        UserCode --> InputPolicy["input_policy_type"]
        UserCode --> OutputPolicy["output_policy_type"]
        UserCode --> Status["status_link"]
        
        Status --> StatusCollection["UserCodeStatusCollection"]
        StatusCollection --> ApprovalDecision["ApprovalDecision"]
        ApprovalDecision --> PENDING["PENDING"]
        ApprovalDecision --> APPROVED["APPROVED"]
        ApprovalDecision --> DENIED["DENIED"]
    end
```

Key components of the `UserCode` class:
- `raw_code`: The Python code submitted by the data scientist
- `input_policy_type`: Defines what data the code can access
- `output_policy_type`: Defines what results can be returned
- `status_link`: Link to the approval status of the code
- Code execution is managed through a request-approval workflow

User code is typically created using the `@syft_function` decorator:
```python
@sy.syft_function(
    input_policy=sy.ExactMatch(),
    output_policy=sy.SingleExecutionExactOutput()
)
def analyze_data(dataset):
    # Analysis code here
    return results
```

Sources:
- [packages/syft/src/syft/service/code/user_code.py:412-936]()
- [packages/syft/src/syft/service/code/user_code_service.py:60-169]()

## Actions and Action Objects

Actions represent operations on data, while ActionObjects encapsulate the actual data with permissions and tracking capabilities.

```mermaid
graph TD
    subgraph "Action System"
        Action["Action"] --> Path["path"]
        Action --> Op["op"]
        Action --> Args["args"]
        Action --> Kwargs["kwargs"]
        Action --> ResultID["result_id"]
        Action --> ActionType["action_type"]
        
        ActionObject["ActionObject"] --> ActionDataCache["syft_action_data_cache"]
        ActionObject --> BlobStorageID["syft_blob_storage_entry_id"]
        ActionObject --> Permissions["permissions"]
        
        ActionType --> METHOD["METHOD"]
        ActionType --> FUNCTION["FUNCTION"]
        ActionType --> SYFTFUNCTION["SYFTFUNCTION"]
    end
```

From the code in `action_object.py`:
- `Action`: Represents an operation (method call, function call) to be performed on data
- `ActionObject`: Encapsulates data with tracking, permissions, and storage references
- `ActionType`: Enum defining types like METHOD, FUNCTION, SYFTFUNCTION
- Large data is stored in blob storage and referenced through ActionObjects

The action system enables:
1. Tracking operations performed on data
2. Permission management for data access
3. Efficient storage of large data objects
4. History tracking of data transformations

Sources:
- [packages/syft/src/syft/service/action/action_object.py:684-937]()
- [packages/syft/src/syft/service/action/action_service.py:136-173]()

## Requests and Approvals

The request-approval system enables data owners to review and approve or deny code execution requests from data scientists.

```mermaid
graph TD
    subgraph "Request System"
        Request["Request"] --> RequestingUser["requesting_user_verify_key"]
        Request --> ApprovingUser["approving_user_verify_key"]
        Request --> Changes["changes"]
        Request --> Status["status"]
        
        Changes --> UserCodeStatusChange["UserCodeStatusChange"]
        Status --> PENDING["PENDING"]
        Status --> APPROVED["APPROVED"]
        Status --> REJECTED["REJECTED"]
    end
```

Key components in `request.py`:
- `Request`: Contains metadata about who is requesting permission and what changes they want to make
- `RequestStatus`: Enum of PENDING, APPROVED, REJECTED
- `Change`: Base class for changes that need approval
- `UserCodeStatusChange`: Specific change for code approval status

A request workflow typically involves:
1. Data scientist submits code through a client
2. System creates a request for the data owner to review
3. Data owner reviews the code and approves or denies
4. If approved, code is executed; if denied, notification is sent

Sources:
- [packages/syft/src/syft/service/request/request.py:339-557]()
- [packages/syft/src/syft/service/request/request_service.py:46-72]()

## Datasets and Assets

Datasets organize data collections, while Assets represent individual data items with associated metadata.

```mermaid
graph TD
    subgraph "Dataset Structure"
        Dataset["Dataset"] --> AssetList["asset_list"]
        Dataset --> Contributors["contributors"]
        Dataset --> Description["description"]
        
        Asset["Asset"] --> ActionID["action_id"]
        Asset --> Name["name"]
        Asset --> Description["description"]
        Asset --> DataSubjects["data_subjects"]
        Asset --> MockData["mock"]
        Asset --> PrivateData["data"]
    end
```

From `dataset.py`:
- `Dataset`: Collection of related assets with metadata
- `Asset`: Individual data item with metadata, including:
  - `action_id`: Reference to the underlying action object
  - `contributors`: Information about data contributors
  - `description`: Markdown description of the asset
  - `mock`: Mock version of the data for testing
  - `data`: The actual private data (only accessible with permission)

Assets and Datasets enable:
1. Organization of data with rich metadata
2. Access control through permissions
3. Mock data for testing without accessing real data
4. Attribution through contributor information

Sources:
- [packages/syft/src/syft/service/dataset/dataset.py:51-305]()
- [packages/syft/src/syft/service/dataset/dataset.py:444-606]()

## Policies

Policies govern what code can access and what results can be returned, ensuring privacy and security.

```mermaid
graph TD
    subgraph "Policy System"
        Policy["Policy"] --> InputPolicy["InputPolicy"]
        Policy --> OutputPolicy["OutputPolicy"]
        
        InputPolicy --> ExactMatch["ExactMatch"]
        InputPolicy --> CustomInputPolicy["CustomInputPolicy"]
        
        OutputPolicy --> SingleExecution["SingleExecutionExactOutput"]
        OutputPolicy --> CustomOutputPolicy["CustomOutputPolicy"]
    end
```

Key policy types from `policy.py`:
- `InputPolicy`: Base class for controlling data access
  - `ExactMatch`: Only allows access to specific pre-approved inputs
  - `CustomInputPolicy`: Custom rules for input validation
- `OutputPolicy`: Base class for controlling result access
  - `SingleExecutionExactOutput`: Approves output from a single execution
  - `CustomOutputPolicy`: Custom rules for output filtering

Policies are central to PySyft's privacy protection:
1. Input policies ensure code only accesses authorized data
2. Output policies ensure results don't leak private information
3. Custom policies allow for domain-specific privacy rules

Sources:
- [packages/syft/src/syft/service/policy/policy.py:73-83]()
- [packages/syft/src/syft/service/action/action_service.py:368-388]()

## Jobs

Jobs represent the execution of code on data, tracking status, results, and resources.

```mermaid
graph TD
    subgraph "Job System"
        Job["Job"] --> Status["status"]
        Job --> Result["result"]
        Job --> Resolved["resolved"]
        Job --> Action["action"]
        Job --> UserCodeID["user_code_id"]
        
        Status --> CREATED["CREATED"]
        Status --> PROCESSING["PROCESSING"]
        Status --> COMPLETED["COMPLETED"]
        Status --> ERRORED["ERRORED"]
    end
```

From `job_stash.py`:
- `Job`: Tracks execution with id, status, result, action reference
- `JobStatus`: Enum defining states (CREATED, PROCESSING, COMPLETED, ERRORED)
- `JobService`: Manages job execution and monitoring

The job system provides:
1. Tracking of execution progress
2. Storage of execution results
3. Error handling and reporting
4. Resource allocation and management

Sources:
- [packages/syft/src/syft/service/job/job_stash.py:48-139]()
- [packages/syft/src/syft/service/action/action_service.py:425-455]()

## SyftObjects and Protocol

The SyftObject system and protocol enable serialization, versioning, and communication between clients and servers.

```mermaid
graph TD
    subgraph "Object System"
        SyftBaseObject["SyftBaseObject"] --> SyftObject["SyftObject"]
        SyftObject --> UserCode["UserCode"]
        SyftObject --> Action["Action"]
        SyftObject --> Dataset["Dataset"]
        SyftObject --> Job["Job"]
        
        Protocol["Protocol"] --> ProtocolVersion["Protocol Version"]
        ProtocolVersion --> Serialization["_serialize"]
        ProtocolVersion --> Deserialization["_deserialize"]
    end
```

Key components:
- `SyftBaseObject`: Base class with serialization capabilities
- `SyftObject`: Adds features like ID, versioning, and tracking
- Protocol versioning: Defined in `protocol_version.json`
- Serialization: Handled by `_serialize` and `_deserialize` functions
- API communication: Uses `SyftAPICall` and `SignedSyftAPICall`

The protocol system ensures:
1. Compatibility between client and server versions
2. Secure serialization and communication
3. Version migration paths for updates

Sources:
- [packages/syft/src/syft/types/syft_object.py:135-177]()
- [packages/syft/src/syft/protocol/protocol_version.json:1-14]()
- [packages/syft/src/syft/client/api.py:204-262]()

## Integration of Core Concepts

These concepts work together to enable privacy-preserving data science:

```mermaid
graph TD
    subgraph "PySyft Core Workflow"
        Client["SyftClient"] --> |"submits"| UserCode["UserCode"]
        UserCode --> |"creates"| Request["Request"]
        Request --> |"reviewed by"| DataOwner["Data Owner"]
        UserCode --> |"creates"| Job["Job"]
        Job --> |"executes"| Action["Action"]
        Action --> |"accesses"| Dataset["Dataset"]
        Dataset --> |"contains"| Asset["Asset"]
        UserCode --> |"uses"| InputPolicy["InputPolicy"]
        Job --> |"applies"| OutputPolicy["OutputPolicy"]
        Job --> |"produces"| Results["Filtered Results"]
        Results --> |"returned to"| Client
    end
```

This architecture enables:
1. Data scientists to submit code with privacy policies
2. Data owners to review and approve code
3. Secure execution of code on private data
4. Filtered results that protect privacy
5. Accountability through tracking and logging

Sources:
- [README.md:125-127]()
- [packages/syft/src/syft/service/code/user_code.py]()
- [packages/syft/src/syft/service/action/action_object.py]()
- [packages/syft/src/syft/service/request/request.py]()
- [packages/syft/src/syft/service/dataset/dataset.py]()

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [VERSION](VERSION)
- [packages/grid/VERSION](packages/grid/VERSION)
- [packages/grid/backend/grid/core/server.py](packages/grid/backend/grid/core/server.py)
- [packages/grid/devspace.yaml](packages/grid/devspace.yaml)
- [packages/grid/frontend/package.json](packages/grid/frontend/package.json)
- [packages/grid/helm/examples/dev/base.yaml](packages/grid/helm/examples/dev/base.yaml)
- [packages/grid/helm/repo/index.yaml](packages/grid/helm/repo/index.yaml)
- [packages/grid/helm/syft/Chart.yaml](packages/grid/helm/syft/Chart.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-secret.yaml](packages/grid/helm/syft/templates/postgres/postgres-secret.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml](packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml)
- [packages/syft/setup.cfg](packages/syft/setup.cfg)
- [packages/syft/src/syft/VERSION](packages/syft/src/syft/VERSION)
- [packages/syft/src/syft/__init__.py](packages/syft/src/syft/__init__.py)
- [packages/syft/src/syft/client/datasite_client.py](packages/syft/src/syft/client/datasite_client.py)
- [packages/syft/src/syft/client/enclave_client.py](packages/syft/src/syft/client/enclave_client.py)
- [packages/syft/src/syft/client/gateway_client.py](packages/syft/src/syft/client/gateway_client.py)
- [packages/syft/src/syft/client/registry.py](packages/syft/src/syft/client/registry.py)
- [packages/syft/src/syft/client/search.py](packages/syft/src/syft/client/search.py)
- [packages/syft/src/syft/orchestra.py](packages/syft/src/syft/orchestra.py)
- [packages/syft/src/syft/server/run.py](packages/syft/src/syft/server/run.py)
- [packages/syft/src/syft/server/server.py](packages/syft/src/syft/server/server.py)
- [packages/syft/src/syft/server/service_registry.py](packages/syft/src/syft/server/service_registry.py)
- [packages/syft/src/syft/server/uvicorn.py](packages/syft/src/syft/server/uvicorn.py)
- [packages/syft/src/syft/server/worker_settings.py](packages/syft/src/syft/server/worker_settings.py)
- [packages/syft/src/syft/service/blob_storage/remote_profile.py](packages/syft/src/syft/service/blob_storage/remote_profile.py)
- [packages/syft/src/syft/service/code/status_service.py](packages/syft/src/syft/service/code/status_service.py)
- [packages/syft/src/syft/service/code/user_code_stash.py](packages/syft/src/syft/service/code/user_code_stash.py)
- [packages/syft/src/syft/service/dataset/dataset_stash.py](packages/syft/src/syft/service/dataset/dataset_stash.py)
- [packages/syft/src/syft/service/log/log_stash.py](packages/syft/src/syft/service/log/log_stash.py)
- [packages/syft/src/syft/service/migration/migration_service.py](packages/syft/src/syft/service/migration/migration_service.py)
- [packages/syft/src/syft/service/migration/object_migration_state.py](packages/syft/src/syft/service/migration/object_migration_state.py)
- [packages/syft/src/syft/service/network/association_request.py](packages/syft/src/syft/service/network/association_request.py)
- [packages/syft/src/syft/service/network/network_service.py](packages/syft/src/syft/service/network/network_service.py)
- [packages/syft/src/syft/service/network/rathole_config_builder.py](packages/syft/src/syft/service/network/rathole_config_builder.py)
- [packages/syft/src/syft/service/network/reverse_tunnel_service.py](packages/syft/src/syft/service/network/reverse_tunnel_service.py)
- [packages/syft/src/syft/service/network/routes.py](packages/syft/src/syft/service/network/routes.py)
- [packages/syft/src/syft/service/network/utils.py](packages/syft/src/syft/service/network/utils.py)
- [packages/syft/src/syft/service/request/request_stash.py](packages/syft/src/syft/service/request/request_stash.py)
- [packages/syft/src/syft/service/settings/settings_stash.py](packages/syft/src/syft/service/settings/settings_stash.py)
- [packages/syft/src/syft/service/user/user_stash.py](packages/syft/src/syft/service/user/user_stash.py)
- [packages/syft/src/syft/store/db/db.py](packages/syft/src/syft/store/db/db.py)
- [packages/syft/src/syft/store/db/errors.py](packages/syft/src/syft/store/db/errors.py)
- [packages/syft/src/syft/store/db/postgres.py](packages/syft/src/syft/store/db/postgres.py)
- [packages/syft/src/syft/store/db/query.py](packages/syft/src/syft/store/db/query.py)
- [packages/syft/src/syft/store/db/schema.py](packages/syft/src/syft/store/db/schema.py)
- [packages/syft/src/syft/store/db/sqlite.py](packages/syft/src/syft/store/db/sqlite.py)
- [packages/syft/src/syft/store/db/stash.py](packages/syft/src/syft/store/db/stash.py)
- [packages/syft/src/syft/util/util.py](packages/syft/src/syft/util/util.py)
- [packages/syft/tests/syft/client_test.py](packages/syft/tests/syft/client_test.py)
- [packages/syft/tests/syft/migrations/data_migration_test.py](packages/syft/tests/syft/migrations/data_migration_test.py)
- [packages/syft/tests/syft/project/project_test.py](packages/syft/tests/syft/project/project_test.py)
- [packages/syft/tests/syft/stores/base_stash_test.py](packages/syft/tests/syft/stores/base_stash_test.py)
- [packages/syftcli/manifest.yml](packages/syftcli/manifest.yml)
- [tests/integration/local/__init__.py](tests/integration/local/__init__.py)
- [tests/integration/local/conftest.py](tests/integration/local/conftest.py)
- [tests/integration/local/enclave_local_test.py](tests/integration/local/enclave_local_test.py)
- [tests/integration/local/gateway_local_test.py](tests/integration/local/gateway_local_test.py)
- [tests/integration/local/syft_worker_deletion_test.py](tests/integration/local/syft_worker_deletion_test.py)
- [tests/integration/network/gateway_test.py](tests/integration/network/gateway_test.py)
- [tests/integration/orchestra/orchestra_test.py](tests/integration/orchestra/orchestra_test.py)

</details>



This page provides a technical overview of the major components that make up the PySyft system and how they interact with each other. It focuses on the high-level system architecture rather than implementation details. For specific information about user code execution, see [User Code Execution](#2.1), and for details on data synchronization, see [Data Synchronization](#2.2).

## Core Architecture

PySyft is a privacy-preserving machine learning framework built around a client-server architecture with specialized server types and clients for different use cases.

```mermaid
graph TD
    subgraph "Client Components"
        Client["SyftClient"] --> DatasiteClient["DatasiteClient"]
        Client --> GatewayClient["GatewayClient"] 
        Client --> EnclaveClient["EnclaveClient"]
    end

    subgraph "Server Components"
        DS["Datasite"] 
        GW["Gateway"]
        EC["Enclave"]
    end

    subgraph "Core Infrastructure"
        Services["ServiceRegistry"]
        DB["DBManager"]
        ObjStash["ObjectStash"]
        BlobStorage["BlobStorage"]
        QueueMgr["QueueManager"]
    end

    DatasiteClient -->|"connects to"| DS
    GatewayClient -->|"connects to"| GW
    EnclaveClient -->|"connects to"| EC
    
    DS -->|"uses"| Services
    GW -->|"uses"| Services
    EC -->|"uses"| Services
    
    Services -->|"stores data in"| DB
    DB -->|"manages"| ObjStash
    DB -->|"uses"| BlobStorage
    Services -->|"uses"| QueueMgr
```

Sources:
- [packages/syft/src/syft/__init__.py:11-51](packages/syft/src/syft/__init__.py:11-51)
- [packages/syft/src/syft/server/server.py:193-365](packages/syft/src/syft/server/server.py:193-365)
- [packages/syft/src/syft/client/datasite_client.py:1-27](packages/syft/src/syft/client/datasite_client.py:1-27)
- [packages/syft/src/syft/client/gateway_client.py:1-45](packages/syft/src/syft/client/gateway_client.py:1-45)
- [packages/syft/src/syft/client/enclave_client.py:1-60](packages/syft/src/syft/client/enclave_client.py:1-60)

## Server Types

PySyft has three specialized server types, each with a distinct role in the system:

### Datasite Server
The primary server type that hosts and protects data. Datasites execute code against private data, manage datasets, enforce policies, and can connect to gateways for network access.

### Gateway Server
Acts as a connection point between networks, enabling communication between datasites and data scientists. Gateways don't store or process data themselves but facilitate access via proxy connections.

### Enclave Server
Provides secure execution environments that isolate computation from the host system. Enclaves focus on running code in protected memory with strong security guarantees.

```mermaid
graph TD
    subgraph "Server Hierarchy"
        AbstractServer["AbstractServer"]
        Server["Server"]
        Datasite["Datasite"]
        Gateway["Gateway"]
        Enclave["Enclave"]
    end

    subgraph "Server Attributes"
        ServerType["ServerType"] 
        ServerSideType["ServerSideType"]
        DeploymentType["DeploymentType"]
    end

    AbstractServer -->|"extended by"| Server
    Server -->|"extended by"| Datasite
    Server -->|"extended by"| Gateway
    Server -->|"extended by"| Enclave
    
    Server -->|"has property"| ServerType
    Server -->|"has property"| ServerSideType
    Server -->|"has property"| DeploymentType
    
    ServerType -->|"DATASITE"| Datasite
    ServerType -->|"GATEWAY"| Gateway
    ServerType -->|"ENCLAVE"| Enclave
    
    ServerSideType -->|"HIGH_SIDE/LOW_SIDE"| Server
```

Sources:
- [packages/syft/src/syft/server/server.py:194-294](packages/syft/src/syft/server/server.py:194-294)
- [packages/syft/src/syft/server/uvicorn.py:188-190](packages/syft/src/syft/server/uvicorn.py:188-190)
- [packages/syft/src/syft/orchestra.py:187-192](packages/syft/src/syft/orchestra.py:187-192)

## Client Framework

The client framework provides interfaces for interacting with PySyft servers:

```mermaid
graph TD
    subgraph "Client Hierarchy"
        SyftClient["SyftClient"]
        DatasiteClient["DatasiteClient"]
        GatewayClient["GatewayClient"]
        EnclaveClient["EnclaveClient"]
    end

    subgraph "Connection Types"
        Connection["ServerConnection"]
        HTTP["HTTPConnection"]
        Python["PythonConnection"]
    end

    subgraph "Registry"
        NetworkRegistry["NetworkRegistry"]
        DatasiteRegistry["DatasiteRegistry"]
        EnclaveRegistry["EnclaveRegistry"]
    end

    SyftClient -->|"extended by"| DatasiteClient
    SyftClient -->|"extended by"| GatewayClient
    SyftClient -->|"extended by"| EnclaveClient

    SyftClient -->|"has"| Connection
    Connection -->|"implemented by"| HTTP
    Connection -->|"implemented by"| Python

    NetworkRegistry -->|"registers"| GatewayClient
    DatasiteRegistry -->|"registers"| DatasiteClient
    EnclaveRegistry -->|"registers"| EnclaveClient
    
    GatewayClient -->|"proxy_to()"| DatasiteClient
    GatewayClient -->|"proxy_to()"| EnclaveClient
```

The client system provides discovery mechanisms through registries and handles proxying connections through gateways to reach datasites and enclaves.

Sources:
- [packages/syft/src/syft/client/registry.py:36-188](packages/syft/src/syft/client/registry.py:36-188)
- [packages/syft/src/syft/client/gateway_client.py:20-75](packages/syft/src/syft/client/gateway_client.py:20-75)
- [packages/syft/src/syft/__init__.py:134-146](packages/syft/src/syft/__init__.py:134-146)

## Network Connectivity

PySyft servers communicate through a sophisticated network layer:

```mermaid
graph TD
    subgraph "NetworkService"
        NetworkService["NetworkService"]
        NetworkStash["NetworkStash"]
    end

    subgraph "Connection Objects"
        ServerPeer["ServerPeer"]
        ServerRoute["ServerRoute"]
        HTTPServerRoute["HTTPServerRoute"]
        PythonServerRoute["PythonServerRoute"]
    end

    subgraph "Operations"
        ExchangeCred["exchange_credentials_with()"]
        CheckStatus["check_peer_association()"]
        PingPeer["ping()"]
        AddPeer["add_peer()"]
    end

    subgraph "Health Checks"
        PeerHealth["PeerHealthCheckTask"]
        AssociationStatus["ServerPeerAssociationStatus"]
        ConnectionStatus["ServerPeerConnectionStatus"]
    end

    NetworkService -->|"manages"| ServerPeer
    NetworkService -->|"stores in"| NetworkStash
    NetworkService -->|"provides"| ExchangeCred
    NetworkService -->|"provides"| CheckStatus
    NetworkService -->|"provides"| PingPeer
    NetworkService -->|"provides"| AddPeer
    
    ServerPeer -->|"contains"| ServerRoute
    ServerRoute -->|"implemented by"| HTTPServerRoute
    ServerRoute -->|"implemented by"| PythonServerRoute
    
    NetworkService -->|"runs"| PeerHealth
    CheckStatus -->|"returns"| AssociationStatus
    PeerHealth -->|"updates"| ConnectionStatus
```

The network layer facilitates:
1. Server peer discovery and association
2. Route management between servers
3. Health monitoring of connections
4. Credentials exchange for secure communication

Sources:
- [packages/syft/src/syft/service/network/network_service.py:67-712](packages/syft/src/syft/service/network/network_service.py:67-712)
- [packages/syft/src/syft/service/network/routes.py:34-173](packages/syft/src/syft/service/network/routes.py:34-173)
- [packages/syft/src/syft/service/network/utils.py:20-92](packages/syft/src/syft/service/network/utils.py:20-92)
- [tests/integration/network/gateway_test.py:89-144](tests/integration/network/gateway_test.py:89-144)

## Storage System

PySyft's storage architecture consists of both document stores and blob storage:

```mermaid
graph TD
    subgraph "Storage Infrastructure"
        DBManager["DBManager"]
        SQLiteDB["SQLiteDBManager"]
        PostgresDB["PostgresDBManager"]
        BlobStorage["BlobStorage"]
        OnDisk["OnDiskBlobStorage"]
        SeaweedFS["SeaweedFSBlobStorage"]
    end

    subgraph "Object Persistence"
        ObjectStash["ObjectStash<T>"]
        Query["Query"]
        Stashes["Specialized Stashes"]
    end

    DBManager -->|"implemented by"| SQLiteDB
    DBManager -->|"implemented by"| PostgresDB
    
    BlobStorage -->|"implemented by"| OnDisk
    BlobStorage -->|"implemented by"| SeaweedFS
    
    ObjectStash -->|"uses"| Query
    ObjectStash -->|"extended for"| Stashes
    
    DBManager -->|"provides tables for"| ObjectStash
    ObjectStash -->|"stores objects in"| DBManager
    BlobStorage -->|"stores large data for"| ObjectStash
```

Key aspects of the storage system:
1. `DBManager` provides SQL database interfaces (SQLite for development, PostgreSQL for production)
2. `ObjectStash<T>` is a generic class that stores, retrieves and queries typed SyftObjects
3. `BlobStorage` handles large binary data with configurable backends
4. Specialized stashes exist for different object types (users, datasets, networks, etc.)

Sources:
- [packages/syft/src/syft/store/db/stash.py:100-180](packages/syft/src/syft/store/db/stash.py:100-180)
- [packages/syft/src/syft/server/server.py:299-451](packages/syft/src/syft/server/server.py:299-451)
- [packages/syft/src/syft/store/db/query.py:1-17](packages/syft/src/syft/store/db/query.py:1-17)
- [tests/syft/stores/base_stash_test.py:1-62](tests/syft/stores/base_stash_test.py:1-62)

## Service Layer

The service layer implements PySyft's functionality through a modular service-oriented architecture:

```mermaid
graph TD
    subgraph "Core Services"
        AbstractService["AbstractService"]
        ServiceRegistry["ServiceRegistry"]
    end

    subgraph "Primary Services"
        UserService["UserService"]
        NetworkService["NetworkService"]
        CodeService["UserCodeService"]
        DatasetService["DatasetService"]
        RequestService["RequestService"]
        ActionService["ActionService"]
        MigrationService["MigrationService"]
    end

    subgraph "Context System"
        ServiceContext["Context"]
        AuthedContext["AuthedServiceContext"]
        UnauthedContext["UnauthedServiceContext"]
    end

    AbstractService -->|"extended by"| UserService
    AbstractService -->|"extended by"| NetworkService
    AbstractService -->|"extended by"| CodeService
    AbstractService -->|"extended by"| DatasetService
    AbstractService -->|"extended by"| RequestService
    AbstractService -->|"extended by"| ActionService
    AbstractService -->|"extended by"| MigrationService
    
    ServiceRegistry -->|"registers"| UserService
    ServiceRegistry -->|"registers"| NetworkService
    ServiceRegistry -->|"registers"| CodeService
    ServiceRegistry -->|"registers"| DatasetService
    ServiceRegistry -->|"registers"| RequestService
    ServiceRegistry -->|"registers"| ActionService
    ServiceRegistry -->|"registers"| MigrationService
    
    AbstractService -->|"uses"| ServiceContext
    ServiceContext -->|"implemented by"| AuthedContext
    ServiceContext -->|"implemented by"| UnauthedContext
```

Each service:
1. Has its own `stash` for object persistence
2. Provides `service_method` endpoints for client interaction
3. Uses contexts for authentication and authorization
4. Implements domain-specific logic

Sources:
- [packages/syft/src/syft/service/user/user_stash.py:13-91](packages/syft/src/syft/service/user/user_stash.py:13-91)
- [packages/syft/src/syft/service/dataset/dataset_stash.py:12-19](packages/syft/src/syft/service/dataset/dataset_stash.py:12-19)
- [packages/syft/src/syft/service/network/network_service.py:138-712](packages/syft/src/syft/service/network/network_service.py:138-712)
- [packages/syft/src/syft/service/migration/migration_service.py:44-88](packages/syft/src/syft/service/migration/migration_service.py:44-88)
- [packages/syft/src/syft/service/request/request_stash.py:1-6](packages/syft/src/syft/service/request/request_stash.py:1-6)

## Deployment Options

PySyft supports multiple deployment models:

```mermaid
graph TD
    subgraph "Deployment Types"
        DeploymentType["DeploymentType"]
        Python["PYTHON"]
        Remote["REMOTE"]
        Docker["DOCKER"]
        K8s["KUBERNETES"]
    end

    subgraph "Launch Methods"
        Orchestra["sy.orchestra"]
        Launch["launch()"]
        PythonProc["Python Process"]
        Deploy["serve_server()"]
        Uvicorn["Uvicorn Server"]
    end

    subgraph "Configuration"
        Settings["ServerSettings"]
        QueueConfig["QueueConfig"]
        LogLevel["log_level"]
        WorkerSettings["WorkerSettings"]
    end

    Orchestra -->|"provides"| Launch
    Launch -->|"python deployment"| PythonProc
    Launch -->|"web deployment"| Deploy
    Deploy -->|"uses"| Uvicorn
    
    Launch -->|"configures"| DeploymentType
    DeploymentType -->|"options"| Python
    DeploymentType -->|"options"| Remote
    DeploymentType -->|"options"| Docker
    DeploymentType -->|"options"| K8s
    
    Launch -->|"configures"| Settings
    Launch -->|"configures"| QueueConfig
    Launch -->|"configures"| LogLevel
    Launch -->|"sets"| WorkerSettings
```

Deployment highlights:
1. Multiple deployment options from Python processes to Kubernetes clusters
2. Web server deployment via Uvicorn for HTTP API access
3. Comprehensive configuration options for server behavior
4. Specialized settings for worker processes

Sources:
- [packages/syft/src/syft/orchestra.py:143-196](packages/syft/src/syft/orchestra.py:143-196)
- [packages/syft/src/syft/server/uvicorn.py:1-43](packages/syft/src/syft/server/uvicorn.py:1-43)
- [packages/syft/src/syft/server/worker_settings.py:1-14](packages/syft/src/syft/server/worker_settings.py:1-14)
- [packages/grid/devspace.yaml:1-288](packages/grid/devspace.yaml:1-288)

## Component Dependencies Table

The following table shows the dependencies between major system components:

| Component | Depends On | Purpose |
|-----------|------------|---------|
| Server | DBManager, BlobStorage, QueueManager | Core server functionality with persistent storage |
| Datasite | Server | Data and code execution server |
| Gateway | Server | Network routing server |
| Enclave | Server | Secure execution server |
| SyftClient | ServerConnection | Base client functionality |
| DatasiteClient | SyftClient | Interact with datasites |
| GatewayClient | SyftClient | Interact with gateways and proxy to datasites |
| EnclaveClient | SyftClient | Interact with enclaves |
| NetworkService | NetworkStash | Manage server connections |
| ObjectStash | DBManager | Store and retrieve objects |
| ServiceRegistry | AbstractService | Register and access services |
| Orchestra | Server | Deploy and manage servers |

Sources:
- [packages/syft/src/syft/__init__.py:11-51](packages/syft/src/syft/__init__.py:11-51)
- [packages/syft/src/syft/server/server.py:135-196](packages/syft/src/syft/server/server.py:135-196)

## Version Information

PySyft uses semantic versioning with beta releases. The current version information can be found in various configuration files:

| Version | Source |
|---------|--------|
| 0.9.6-beta.6 | [packages/syft/src/syft/__init__.py:1](packages/syft/src/syft/__init__.py:1) |
| 0.9.6-beta.6 | [.bumpversion.cfg:2](/.bumpversion.cfg:2) |
| 0.9.6-beta.6 | [packages/grid/VERSION:2](/packages/grid/VERSION:2) |
| 0.9.6-beta.6 | [packages/grid/devspace.yaml:31](/packages/grid/devspace.yaml:31) |
| 0.9.6-beta.6 | [packages/grid/helm/syft/Chart.yaml:6](/packages/grid/helm/syft/Chart.yaml:6) |

Sources:
- [packages/syft/src/syft/__init__.py:1](packages/syft/src/syft/__init__.py:1)
- [.bumpversion.cfg:1-49](/.bumpversion.cfg:1-49)

## Dependencies and Extensions

PySyft is built on a foundation of third-party libraries and frameworks:

```mermaid
graph TD
    subgraph "Core Dependencies"
        pydantic["pydantic"]
        pyarrow["pyarrow"]
        pycapnp["pycapnp"]
        pynacl["pynacl"]
        pyzmq["pyzmq"]
        FastAPI["fastapi"]
        uvicorn["uvicorn"]
    end

    subgraph "Database Layer"
        SQLAlchemy["sqlalchemy"]
        SQLite["sqlite"]
        Postgres["psycopg"]
    end

    subgraph "Scientific Stack"
        numpy["numpy"]
        pandas["pandas"]
        torch["torch (optional)"]
        transformers["transformers (optional)"]
    end

    subgraph "Extensions"
        docker["docker"]
        k8s["kr8s"]
        telemetry["opentelemetry"]
    end

    PySyft["PySyft"] -->|"uses"| pydantic
    PySyft -->|"uses"| pyarrow
    PySyft -->|"uses"| pycapnp
    PySyft -->|"uses"| pynacl
    PySyft -->|"uses"| pyzmq
    PySyft -->|"uses"| FastAPI
    PySyft -->|"uses"| uvicorn
    
    PySyft -->|"uses"| SQLAlchemy
    SQLAlchemy -->|"connects to"| SQLite
    SQLAlchemy -->|"connects to"| Postgres
    
    PySyft -->|"uses"| numpy
    PySyft -->|"uses"| pandas
    PySyft -->|"optional"| torch
    PySyft -->|"optional"| transformers
    
    PySyft -->|"integrates with"| docker
    PySyft -->|"integrates with"| k8s
    PySyft -->|"uses"| telemetry
```

A comprehensive list of dependencies is maintained in [packages/syft/setup.cfg:26-77](packages/syft/setup.cfg:26-77).

Sources:
- [packages/syft/setup.cfg:26-77](packages/syft/setup.cfg:26-77)
- [packages/syft/setup.cfg:93-129](packages/syft/setup.cfg:93-129)

## Data Flow

The following diagram illustrates the high-level data flow in a typical PySyft operation:

```mermaid
sequenceDiagram
    participant DS as "Data Scientist"
    participant GW as "Gateway"
    participant DT as "Datasite"
    participant WP as "Worker Pool"
    
    DS->>GW: Connect and authenticate
    GW->>DT: Exchange credentials (Proxy)
    DS->>GW: Submit code for execution
    GW->>DT: Forward code request
    
    alt Manual Approval Required
        DT->>DT: Data owner reviews
    end
    
    DT->>WP: Submit job to worker
    WP->>WP: Execute securely
    WP->>DT: Return raw results
    DT->>DT: Apply output policies
    DT->>GW: Return filtered results
    GW->>DS: Return results to client
```

Sources:
- [tests/integration/local/gateway_local_test.py:232-309](tests/integration/local/gateway_local_test.py:232-309)
- [tests/integration/network/gateway_test.py:232-309](tests/integration/network/gateway_test.py:232-309)

## Migration and Versioning

PySyft includes a sophisticated migration system to handle schema changes and versioning:

```mermaid
graph TD
    subgraph "Migration System"
        MigrationService["MigrationService"]
        MigrationStash["SyftMigrationStateStash"]
        MigrationState["SyftObjectMigrationState"]
        MigrationData["MigrationData"]
    end

    subgraph "Version Tracking"
        ObjectVersion["__version__"]
        CurrentVersion["current_version"]
        LatestVersion["latest_version"]
        ProtocolVersion["PROTOCOL_TYPE"]
    end

    MigrationService -->|"manages"| MigrationState
    MigrationService -->|"stores in"| MigrationStash
    MigrationState -->|"contains"| CurrentVersion
    MigrationState -->|"contains"| LatestVersion
    
    MigrationService -->|"uses"| MigrationData
    
    MigrationService -->|"compares"| ObjectVersion
    MigrationService -->|"uses"| ProtocolVersion
```

The migration system:
1. Tracks object versions across the system
2. Manages schema migrations when upgrading
3. Ensures backward compatibility 
4. Handles permission and metadata migrations

Sources:
- [packages/syft/src/syft/service/migration/migration_service.py:44-153](packages/syft/src/syft/service/migration/migration_service.py:44-153)
- [packages/syft/src/syft/service/migration/object_migration_state.py:1-13](packages/syft/src/syft/service/migration/object_migration_state.py:1-13)

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/grid/backend/grid/core/server.py](packages/grid/backend/grid/core/server.py)
- [packages/grid/helm/examples/dev/base.yaml](packages/grid/helm/examples/dev/base.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-secret.yaml](packages/grid/helm/syft/templates/postgres/postgres-secret.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml](packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml)
- [packages/syft/MANIFEST.in](packages/syft/MANIFEST.in)
- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/client/datasite_client.py](packages/syft/src/syft/client/datasite_client.py)
- [packages/syft/src/syft/orchestra.py](packages/syft/src/syft/orchestra.py)
- [packages/syft/src/syft/protocol/data_protocol.py](packages/syft/src/syft/protocol/data_protocol.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/server/server.py](packages/syft/src/syft/server/server.py)
- [packages/syft/src/syft/server/service_registry.py](packages/syft/src/syft/server/service_registry.py)
- [packages/syft/src/syft/server/uvicorn.py](packages/syft/src/syft/server/uvicorn.py)
- [packages/syft/src/syft/server/worker_settings.py](packages/syft/src/syft/server/worker_settings.py)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_permissions.py](packages/syft/src/syft/service/action/action_permissions.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/action/action_store.py](packages/syft/src/syft/service/action/action_store.py)
- [packages/syft/src/syft/service/blob_storage/remote_profile.py](packages/syft/src/syft/service/blob_storage/remote_profile.py)
- [packages/syft/src/syft/service/code/status_service.py](packages/syft/src/syft/service/code/status_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/code/user_code_stash.py](packages/syft/src/syft/service/code/user_code_stash.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/dataset/dataset_stash.py](packages/syft/src/syft/service/dataset/dataset_stash.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/log/log_stash.py](packages/syft/src/syft/service/log/log_stash.py)
- [packages/syft/src/syft/service/migration/migration_service.py](packages/syft/src/syft/service/migration/migration_service.py)
- [packages/syft/src/syft/service/migration/object_migration_state.py](packages/syft/src/syft/service/migration/object_migration_state.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/request/request_stash.py](packages/syft/src/syft/service/request/request_stash.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/service/settings/settings_stash.py](packages/syft/src/syft/service/settings/settings_stash.py)
- [packages/syft/src/syft/service/user/user_stash.py](packages/syft/src/syft/service/user/user_stash.py)
- [packages/syft/src/syft/store/db/db.py](packages/syft/src/syft/store/db/db.py)
- [packages/syft/src/syft/store/db/errors.py](packages/syft/src/syft/store/db/errors.py)
- [packages/syft/src/syft/store/db/postgres.py](packages/syft/src/syft/store/db/postgres.py)
- [packages/syft/src/syft/store/db/query.py](packages/syft/src/syft/store/db/query.py)
- [packages/syft/src/syft/store/db/schema.py](packages/syft/src/syft/store/db/schema.py)
- [packages/syft/src/syft/store/db/sqlite.py](packages/syft/src/syft/store/db/sqlite.py)
- [packages/syft/src/syft/store/db/stash.py](packages/syft/src/syft/store/db/stash.py)
- [packages/syft/src/syft/store/document_store.py](packages/syft/src/syft/store/document_store.py)
- [packages/syft/src/syft/store/kv_document_store.py](packages/syft/src/syft/store/kv_document_store.py)
- [packages/syft/src/syft/store/locks.py](packages/syft/src/syft/store/locks.py)
- [packages/syft/src/syft/store/mongo_client.py](packages/syft/src/syft/store/mongo_client.py)
- [packages/syft/src/syft/store/mongo_document_store.py](packages/syft/src/syft/store/mongo_document_store.py)
- [packages/syft/src/syft/store/sqlite_document_store.py](packages/syft/src/syft/store/sqlite_document_store.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/conftest.py](packages/syft/tests/conftest.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/migrations/data_migration_test.py](packages/syft/tests/syft/migrations/data_migration_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/stores/action_store_test.py](packages/syft/tests/syft/stores/action_store_test.py)
- [packages/syft/tests/syft/stores/base_stash_test.py](packages/syft/tests/syft/stores/base_stash_test.py)
- [packages/syft/tests/syft/stores/queue_stash_test.py](packages/syft/tests/syft/stores/queue_stash_test.py)
- [packages/syft/tests/syft/stores/store_constants_test.py](packages/syft/tests/syft/stores/store_constants_test.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/worker_test.py](packages/syft/tests/syft/worker_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



This page provides a detailed explanation of PySyft's architecture, including its major components, how they interact, and the core principles underlying the system design. The architecture overview covers protocol versioning, object serialization, the service structure, and the overall system flow.

For information on specific components like User Code Execution or Data Synchronization, see [User Code Execution](#2.1) and [Data Synchronization](#2.2).

## System Overview

PySyft follows a client-server architecture designed to enable privacy-preserving machine learning. The system allows data scientists to execute code on remote data without directly accessing it, ensuring data privacy and ownership remain intact.

```mermaid
graph TD
    subgraph "Client Components"
        SyftClient[SyftClient]
        API[SyftAPI]
        Protocol[DataProtocol]
        APIRegistry[APIRegistry]
    end
    
    subgraph "Server Components"
        Server[Server]
        Services[Services]
        Store[DocumentStore]
        BlobStorage[BlobStore]
    end
    
    subgraph "Core Data Flow"
        UserCode[UserCode]
        Action[Action]
        ActionObject[ActionObject]
        Job[Job]
        Request[Request]
    end
    
    SyftClient --> API
    API --> Protocol
    API --> APIRegistry
    
    SyftClient --> UserCode
    UserCode --> Request
    Request --> Job
    Job --> Action
    Action --> ActionObject
    
    APIRegistry -. "Registers APIs" .-> API
    
    Server --> Services
    Services --> Store
    Services --> BlobStorage
    
    API -.-> Services
```

Sources: 
- [packages/syft/src/syft/client/client.py:120-136]()
- [packages/syft/src/syft/client/api.py:120-168]()
- [packages/syft/src/syft/service/action/action_object.py:684-770]()
- [packages/syft/src/syft/service/code/user_code.py:485-542]()

## Protocol Versioning

PySyft implements a protocol versioning system to ensure compatibility between clients and servers. The protocol defines how objects are serialized and transmitted, and how they evolve over time.

```mermaid
graph LR
    subgraph "Protocol System"
        ProtocolVersion["Protocol Version"] --> DataProtocol
        DataProtocol --> Serialization["Serialization/Deserialization"]
        DataProtocol --> Migration["Object Migration"]
        DataProtocol --> Compatibility["Client-Server Compatibility"]
    end
```

Protocol versions are tracked in JSON files:

```mermaid
graph TD
    subgraph "Protocol Versions"
        V1["Version 1 (0.9.1)"]
        V2["Version 2 (0.9.2)"]
        V3["Version 3 (0.9.3)"]
        V4["Version 4 (0.9.5)"]
        
        V1 --> V2
        V2 --> V3
        V3 --> V4
    end
```

Sources:
- [packages/syft/src/syft/protocol/protocol_version.json:1-14]()
- [packages/syft/src/syft/protocol/data_protocol.py:34-52]()

## Object Model

The PySyft object model is built on a versioned hierarchy that supports serialization, migration, and secure transmission.

```mermaid
classDiagram
    class SyftBaseObject {
        __canonical_name__: str
        __version__: int
        syft_server_location: UID
        syft_client_verify_key: SyftVerifyKey
        get_api()
    }
    
    class SyftObject {
        id: UID
        __canonical_name__: str
        __version__: int
    }
    
    class SyncableSyftObject {
        syft_get_diffs()
        get_sync_dependencies()
    }
    
    class ActionObject {
        syft_action_data: Any
        syft_server_uid: UID
        syft_blob_storage_entry_id: UID
        syft_twin_type: TwinMode
        
        _save_to_blob_storage()
        reload_cache()
        syft_execute_action()
    }
    
    SyftBaseObject <|-- SyftObject
    SyftObject <|-- SyncableSyftObject
    SyncableSyftObject <|-- ActionObject
    SyncableSyftObject <|-- UserCode
    SyncableSyftObject <|-- Job
    SyncableSyftObject <|-- Request
```

Sources:
- [packages/syft/src/syft/types/syft_object.py:122-179]()
- [packages/syft/src/syft/service/action/action_object.py:684-698]()
- [packages/syft/src/syft/service/code/user_code.py:484-498]()

## Client Architecture

The client architecture revolves around the `SyftClient` class and its interactions with servers.

```mermaid
classDiagram
    class SyftClient {
        connection: ServerConnection
        api: SyftAPI
        server_name: str
        
        login()
        connect()
    }
    
    class ServerConnection {
        get_server_metadata()
        get_api()
        make_call()
    }
    
    class HTTPConnection {
        url: ServerURL
        session: Session
    }
    
    class PythonConnection {
        server: AbstractServer
    }
    
    class SyftAPI {
        services: dict~str, APIModule~
        signing_key: SyftSigningKey
        communication_protocol: int
    }
    
    class APIModule {
        api: SyftAPI
        get_methods()
    }
    
    ServerConnection <|-- HTTPConnection
    ServerConnection <|-- PythonConnection
    SyftClient o-- ServerConnection
    SyftClient o-- SyftAPI
    SyftAPI o-- APIModule
```

Sources:
- [packages/syft/src/syft/client/client.py:500-683]()
- [packages/syft/src/syft/client/api.py:283-456]()

## Server Architecture

The server architecture consists of various services that handle different aspects of the system.

```mermaid
classDiagram
    class AbstractServer {
        id: UID
        services: ServiceRegistry
        get_api()
    }
    
    class Server {
        metadata: ServerMetadata
        settings: ServerSettings
        verify_key: SyftVerifyKey
        
        register_services()
        get_method_with_context()
    }
    
    class ServiceRegistry {
        action: ActionService
        code: UserCodeService
        dataset: DatasetService
        job: JobService
        request: RequestService
        queue: QueueService
        output: OutputService
    }
    
    class DBManager {
        create_connection()
        execute()
    }
    
    class BlobStorage {
        allocate()
        read()
        write()
    }
    
    AbstractServer <|-- Server
    Server o-- ServiceRegistry
    Server o-- DBManager
    Server o-- BlobStorage
```

Sources:
- [packages/syft/src/syft/server/server.py:75-98]()
- [packages/syft/src/syft/service/service.py:13-26]()

## Action System

Actions are the core building blocks for executing operations on data securely.

```mermaid
classDiagram
    class Action {
        path: str
        op: str
        remote_self: LineageID
        args: list~LineageID~
        kwargs: dict~str, LineageID~
        result_id: LineageID
        action_type: ActionType
        user_code_id: UID
    }
    
    class ActionObject {
        id: UID
        syft_action_data_cache: Any
        syft_blob_storage_entry_id: UID
        syft_server_uid: UID
        syft_twin_type: TwinMode
        
        syft_make_action_with_self()
        syft_execute_action()
        _save_to_blob_storage_()
    }
    
    class ActionType {
        <<enumeration>>
        GETATTRIBUTE
        METHOD
        SETATTRIBUTE
        FUNCTION
        CREATEOBJECT
        SYFTFUNCTION
        TWINAPI
    }
    
    class TwinMode {
        <<enumeration>>
        NONE
        PRIVATE
        MOCK
    }
    
    Action o-- ActionType
    ActionObject o-- TwinMode
    ActionObject -- Action : creates/executes
```

Sources:
- [packages/syft/src/syft/service/action/action_object.py:71-87, 684-770]()
- [packages/syft/src/syft/service/action/action_object.py:93-135]()
- [packages/syft/src/syft/service/action/action_service.py:58-87]()

## User Code Execution

The User Code execution flow is a key part of PySyft, allowing remote execution of code on private data.

```mermaid
sequenceDiagram
    participant DS as DataScientist
    participant Client as SyftClient
    participant Server as Server
    participant CodeSvc as CodeService
    participant Policy as PolicySystem
    participant Worker as WorkerPool
    participant Action as ActionSystem
    
    DS->>Client: Submit Code
    Client->>Server: Submit Request
    Server->>CodeSvc: Create UserCode
    CodeSvc->>Policy: Validate InputPolicy
    CodeSvc->>Policy: Validate OutputPolicy
    Server-->>DS: Return RequestID
    
    DS->>Client: Check Status/Approve
    Client->>Server: Approve Request
    Server->>Worker: Execute Job
    Worker->>Action: Create Actions
    Worker->>Action: Execute Actions
    Action-->>Worker: Return Result
    Worker-->>Server: Store Result
    Server-->>Client: Return Result
    Client-->>DS: Format Result
```

Sources:
- [packages/syft/src/syft/service/code/user_code.py:112-180]()
- [packages/syft/src/syft/service/code/user_code_service.py:60-136]()
- [packages/syft/src/syft/service/action/action_service.py:349-397]()

## Request and Job System

The Request and Job system tracks code approval and execution.

```mermaid
classDiagram
    class Request {
        id: UID
        requesting_user_verify_key: SyftVerifyKey
        approving_user_verify_key: SyftVerifyKey
        request_time: DateTime
        server_uid: UID
        changes: list~Change~
        history: list~ChangeStatus~
        status: RequestStatus
        
        approve()
        deny()
        apply()
    }
    
    class Change {
        id: UID
        linked_obj: LinkedObject
        
        apply()
        undo()
    }
    
    class UserCodeStatusChange {
        linked_user_code: LinkedObject
        linked_obj: LinkedObject
        code: UserCode
    }
    
    class Job {
        id: UID
        server_uid: UID
        result: Any
        resolved: bool
        status: JobStatus
        action: Action
        job_pid: int
        job_worker_id: UID
        user_code_id: UID
        requested_by: UID
        job_type: JobType
        
        wait()
        terminate()
    }
    
    class JobStatus {
        <<enumeration>>
        CREATED
        PROCESSING
        ERRORED
        COMPLETED
        TERMINATING
        INTERRUPTED
    }
    
    class RequestStatus {
        <<enumeration>>
        PENDING
        REJECTED
        APPROVED
    }
    
    Change <|-- UserCodeStatusChange
    Request o-- Change
    Request o-- RequestStatus
    Job o-- JobStatus
    UserCodeStatusChange o-- Request
```

Sources:
- [packages/syft/src/syft/service/request/request.py:63-134, 339-398]()
- [packages/syft/src/syft/service/job/job_stash.py:48-180]()

## Storage System

PySyft's storage system is based on a document store abstraction with various backend implementations.

```mermaid
graph TD
    subgraph "Storage Architecture"
        subgraph "DocumentStore"
            DBManager["DBManager"]
            SQLiteDB["SQLiteDBManager"]
            PostgresDB["PostgresDBManager"]
            ObjectStash["ObjectStash"]
        end
        
        subgraph "BlobStorage"
            BlobStorageClient["BlobStorageClient"]
            OnDiskStorage["OnDiskBlobStorage"]
            SeaweedFS["SeaweedFSBlobStorage"]
        end
        
        subgraph "Stashes"
            ActionStash["ActionObjectStash"]
            UserCodeStash["UserCodeStash"]
            JobStash["JobStash"]
            RequestStash["RequestStash"]
            QueueStash["QueueStash"]
        end
        
        DBManager --> SQLiteDB
        DBManager --> PostgresDB
        
        ObjectStash --> ActionStash
        ObjectStash --> UserCodeStash
        ObjectStash --> JobStash
        ObjectStash --> RequestStash
        ObjectStash --> QueueStash
        
        BlobStorageClient --> OnDiskStorage
        BlobStorageClient --> SeaweedFS
    end
```

Sources:
- [packages/syft/src/syft/store/document_store.py:1-22]()
- [packages/syft/src/syft/store/sqlite_document_store.py:15-21]()
- [packages/syft/src/syft/store/mongo_document_store.py:42-54]()
- [packages/syft/src/syft/store/db/stash.py:22-36]()

## Queue System

The Queue system handles asynchronous job execution.

```mermaid
classDiagram
    class QueueService {
        stash: QueueStash
        manager: QueueManager
        
        create_consumer()
        create_producer()
        submit()
    }
    
    class QueueManager {
        config: QueueConfig
        
        create_consumer()
        create_producer()
        send()
    }
    
    class QueueConsumer {
        queue_name: str
        message_handler: AbstractMessageHandler
        
        start()
        stop()
    }
    
    class QueueProducer {
        queue_name: str
        
        submit()
    }
    
    class QueueItem {
        id: UID
        status: Status
        resolved: bool
        job_id: UID
        created_at: DateTime
        queue_name: str
        executor_id: UID
    }
    
    class ActionQueueItem {
        action: Action
    }
    
    class APIEndpointQueueItem {
        api_call: SyftAPICall
    }
    
    QueueService o-- QueueManager
    QueueManager o-- QueueConsumer
    QueueManager o-- QueueProducer
    QueueItem <|-- ActionQueueItem
    QueueItem <|-- APIEndpointQueueItem
    QueueProducer -- QueueItem : produces
    QueueConsumer -- QueueItem : consumes
```

Sources:
- [packages/syft/src/syft/service/queue/queue.py:104-156]()
- [packages/syft/src/syft/service/queue/queue_stash.py:1-50]()

## Policy System

The Policy system defines how data can be accessed and what results can be returned.

```mermaid
classDiagram
    class Policy {
        id: UID
        name: str
        has_safe_serde: bool
    }
    
    class InputPolicy {
        is_valid()
        filter_kwargs()
    }
    
    class OutputPolicy {
        is_valid()
        filter_result()
    }
    
    class EmpyInputPolicy {
    }
    
    class ExactMatch {
        init_kwargs: dict
    }
    
    class SingleExecutionExactOutput {
        output_readers: list~SyftVerifyKey~
    }
    
    class UserPolicy {
        code: str
    }
    
    class CustomInputPolicy {
        policy_function: str
    }
    
    class CustomOutputPolicy {
        policy_function: str
    }
    
    Policy <|-- InputPolicy
    Policy <|-- OutputPolicy
    InputPolicy <|-- EmpyInputPolicy
    InputPolicy <|-- ExactMatch
    OutputPolicy <|-- SingleExecutionExactOutput
    Policy <|-- UserPolicy
    UserPolicy <|-- CustomInputPolicy
    UserPolicy <|-- CustomOutputPolicy
```

Sources:
- [packages/syft/src/syft/service/policy/policy.py:73-183]()
- [packages/syft/src/syft/service/code/user_code.py:654-677, 722-769]()

## Dataset System

The Dataset system manages data and its associated metadata.

```mermaid
classDiagram
    class Dataset {
        id: UID
        name: str
        server_uid: UID
        asset_list: list~Asset~
        contributors: set~Contributor~
        citation: str
        url: str
        description: MarkdownDescription
        created_at: DateTime
        uploader: Contributor
    }
    
    class Asset {
        id: UID
        action_id: UID
        server_uid: UID
        name: str
        description: MarkdownDescription
        contributors: set~Contributor~
        data_subjects: list~DataSubject~
        mock_is_real: bool
        shape: tuple
        created_at: DateTime
        uploader: Contributor
        
        pointer: ActionObject
        mock: Any
        data: Any
    }
    
    class Contributor {
        name: str
        role: str
        email: str
        phone: str
        note: str
    }
    
    class CreateAsset {
        name: str
        description: MarkdownDescription
        server_uid: UID
        action_id: UID
        data: Any
        mock: Any
        
        add_data_subject()
        add_contributor()
        set_obj()
        set_mock()
    }
    
    Dataset o-- Asset
    Asset o-- Contributor
    CreateAsset -- Asset : creates
```

Sources:
- [packages/syft/src/syft/service/dataset/dataset.py:50-170, 444-498]()

## Project System

The Project system organizes related operations and tracks their history.

```mermaid
classDiagram
    class Project {
        id: UID
        name: str
        description: str
        events: list~ProjectEvent~
        start_hash: str
        
        check_valid_events()
        add_event()
    }
    
    class ProjectEvent {
        id: UID
        timestamp: DateTime
        project_id: UID
        seq_no: int
        prev_event_uid: UID
        prev_event_hash: str
        event_hash: str
        creator_verify_key: SyftVerifyKey
        signature: bytes
        
        rebase()
        valid()
        valid_descendant()
    }
    
    Project o-- ProjectEvent
```

Sources:
- [packages/syft/src/syft/service/project/project.py:66-166]()

## Security and Privacy Model

PySyft's security and privacy model is built around several key principles:

1. **Data Never Leaves Its Source**: Instead of moving data to code, code is sent to the data.
2. **Code Approval Process**: All code must be approved before it can access private data.
3. **Input/Output Policies**: Control what data can be accessed and what results can be returned.
4. **Separate Execution Environments**: Code runs in isolated worker pools.
5. **Cryptographic Identity**: All interactions are authenticated using public key cryptography.

```mermaid
graph TD
    subgraph "Privacy Controls"
        CodeSubmit["Code Submission"]
        CodeReview["Code Review"]
        PolicyCheck["Policy Enforcement"]
        IsolatedExec["Isolated Execution"]
        ResultFiltering["Result Filtering"]
    end
    
    subgraph "Identity and Authentication"
        VerifyKey["SyftVerifyKey"]
        SigningKey["SyftSigningKey"]
        SignedCall["SignedSyftAPICall"]
    end
    
    CodeSubmit --> CodeReview
    CodeReview --> PolicyCheck
    PolicyCheck --> IsolatedExec
    IsolatedExec --> ResultFiltering
    
    VerifyKey --- SigningKey
    SigningKey --> SignedCall
    SignedCall --> CodeSubmit
```

Sources:
- [packages/syft/src/syft/client/api.py:205-237]()
- [packages/syft/src/syft/service/code/user_code.py:118-179]()
- [packages/syft/src/syft/service/policy/policy.py:73-103]()

## Synchronization Architecture

PySyft supports synchronizing data between different servers while maintaining privacy constraints.

```mermaid
graph TD
    subgraph "Sync Process"
        SyncService["Sync Service"]
        SyncState["Sync State"]
        ObjectDiff["Object Diff"]
        ResolveWidget["Resolve Widget"]
    end
    
    subgraph "Syncable Objects"
        UserCode["UserCode"]
        Request["Request"]
        Job["Job"]
        Dataset["Dataset"]
        Action["ActionObject"]
    end
    
    HighSide["High Side Server"] --> SyncService
    LowSide["Low Side Server"] --> SyncService
    SyncService --> SyncState
    SyncState --> ObjectDiff
    ObjectDiff --> ResolveWidget
    
    UserCode --> SyncState
    Request --> SyncState
    Job --> SyncState
    Dataset --> SyncState
    Action --> SyncState
    
    ResolveWidget --> HighSide
    ResolveWidget --> LowSide
```

Sources:
- [packages/syft/src/syft/service/code/user_code.py:600-617]()
- [packages/syft/src/syft/service/action/action_object.py:722-746]()

## Protocol Serialization

The serialization system in PySyft enables objects to be safely transmitted between clients and servers while maintaining version compatibility.

```mermaid
graph TD
    subgraph "Serialization Process"
        SyftObject["SyftObject"]
        Serialized["Serialized Data"]
        ProtocolVersion["Protocol Version"]
        Migration["Migration Functions"]
    end
    
    SyftObject -->|"_serialize()"| Serialized
    Serialized -->|"_deserialize()"| SyftObject
    
    ProtocolVersion --> Migration
    Migration -->|"Transform"| SyftObject
    
    SyftMigrationRegistry["SyftMigrationRegistry"] -->|"Register Migrations"| Migration
```

Sources:
- [packages/syft/src/syft/types/syft_object.py:192-333]()
- [packages/syft/src/syft/protocol/data_protocol.py:44-135]()

---

# Page: User Code Execution

# User Code Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/api/0.8/00-load-data.ipynb](notebooks/api/0.8/00-load-data.ipynb)
- [notebooks/api/0.8/01-submit-code.ipynb](notebooks/api/0.8/01-submit-code.ipynb)
- [notebooks/api/0.8/02-review-code-and-approve.ipynb](notebooks/api/0.8/02-review-code-and-approve.ipynb)
- [notebooks/api/0.8/03-data-scientist-download-result.ipynb](notebooks/api/0.8/03-data-scientist-download-result.ipynb)
- [notebooks/api/0.8/05-custom-policy.ipynb](notebooks/api/0.8/05-custom-policy.ipynb)
- [notebooks/api/0.8/06-multiple-code-requests.ipynb](notebooks/api/0.8/06-multiple-code-requests.ipynb)
- [notebooks/api/0.8/09-blob-storage.ipynb](notebooks/api/0.8/09-blob-storage.ipynb)
- [notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb](notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb)
- [notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb](notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb)
- [notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb](notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb)
- [notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb](notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb)
- [notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb](notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb](notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb)
- [notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb](notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb](notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb)
- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



User Code Execution in PySyft enables data scientists to securely run code on private data without directly accessing it. This page explains how user code is submitted, verified, approved, executed, and how results are returned while maintaining privacy constraints. For information about datasets that code executes against, see [Data Synchronization](#2.2).

## Architecture Overview

The User Code Execution system involves several interconnected components that work together to enable secure and private code execution.

```mermaid
graph TD
    UserCode["UserCode"] -- "has status" --> CodeStatus["UserCodeStatus (PENDING/APPROVED/DENIED)"]
    UserCode -- "has input policy" --> InputPolicy["InputPolicy (ExactMatch, Custom)"]
    UserCode -- "has output policy" --> OutputPolicy["OutputPolicy (SingleExecutionExactOutput, Custom)"]
    
    Request["Request"] -- "contains" --> Change["Change (UserCodeStatusChange)"]
    Change -- "refers to" --> CodeStatus
    
    Job["Job"] -- "executes" --> UserCode
    Job -- "produces" --> Result["ActionObject (result)"]
    
    InputPolicy -- "filters" --> Inputs["Input Data"]
    OutputPolicy -- "filters" --> Result
```

Sources: [syft/service/code/user_code.py:85-121](), [syft/service/request/request.py:338-471](), [syft/service/job/job_stash.py:82-141]()

### Key Components

1. **UserCode**: Represents code submitted by a data scientist, including the raw code, parsed code, and associated policies.
2. **UserCodeStatus**: Tracks the approval status of the code (pending, approved, denied).
3. **Request**: Represents a request to execute code, which must be approved by the data owner.
4. **Job**: Represents an execution instance of the code with its status and results.
5. **InputPolicy**: Defines what data a function can access.
6. **OutputPolicy**: Defines what results can be returned.

## Code Execution Workflow

The full lifecycle of user code execution follows a specific flow from submission to result retrieval:

```mermaid
sequenceDiagram
    participant DS as "Data Scientist"
    participant CS as "UserCodeService"
    participant DO as "Data Owner"
    participant RS as "RequestService"
    participant JS as "JobService"
    participant AS as "ActionService"
    
    DS->>CS: submit(code)
    CS->>CS: _submit(context, submit_code)
    CS-->>DS: UserCode(status=PENDING)
    
    DS->>RS: submit(request)
    RS-->>DO: Request(UserCodeStatusChange)
    
    DO->>RS: apply(request_id)
    RS->>CS: update(status=APPROVED)
    
    DS->>JS: create(user_code_id)
    JS->>AS: _user_code_execute(code, kwargs)
    AS->>AS: validate input_policy
    AS->>AS: filter_kwargs()
    AS->>AS: execute_byte_code()
    AS->>AS: validate output_policy
    AS->>AS: filter_results()
    AS-->>DS: ActionObject(result)
```

Sources: [syft/service/code/user_code_service.py:67-137](), [syft/service/request/request_service.py:45-72](), [syft/service/action/action_service.py:351-410]()

## Code Submission and Validation

### Creating and Submitting UserCode

When a data scientist submits code, it goes through several processing steps:

1. **Submission**: The client submits the code through `client.code.submit()`, which calls `UserCodeService.submit()`.
2. **Parsing**: The raw code is parsed using AST (Abstract Syntax Tree) to extract important elements.
3. **Code transformation**: The code may be transformed for security reasons.
4. **Policy attachment**: Input and output policies are attached to the code.
5. **Validation**: The code is validated for security and compliance with policies.

```python
# Example of code submission with policies
@sy.syft_function(
    input_policy=sy.ExactMatch(dataset=dataset),
    output_policy=sy.SingleExecutionExactOutput()
)
def analyze_data(dataset):
    return dataset.mean()
```

Source: [syft/service/code/user_code.py:412-541](), [syft/service/code/user_code_service.py:67-136]()

### UserCode Structure

The `UserCode` class contains:

- `raw_code`: The original code string
- `parsed_code`: The processed code that will be executed
- `input_policy_type` and `input_policy_state`: Control what data the code can access
- `output_policy_type` and `output_policy_state`: Control what results can be returned
- `status_link`: A reference to the code's approval status
- `signature`: The function signature for validation

Source: [syft/service/code/user_code.py:412-541]()

## Approval Process

### Request Creation and Submission

After code submission, a request is created for approval:

1. A `Request` object is created with a `UserCodeStatusChange`.
2. The request is submitted through `client.request.submit()`, which calls `RequestService.submit()`.
3. Data owners are notified about the pending request.

Source: [syft/service/request/request.py:338-611](), [syft/service/request/request_service.py:45-72]()

### Approval/Denial by Data Owner

Data owners can approve or deny the request:

1. Data owners review the code and attached policies.
2. They can approve the request using `client.request.approve()`, which calls `RequestService.apply()`.
3. They can deny the request using `client.request.deny()`, which calls `RequestService.undo()`.
4. Upon approval, the code's status is updated to `APPROVED`.

Source: [syft/service/request/request.py:606-672](), [syft/service/request/request_service.py:114-191]()

## Code Execution

### Job Creation and Scheduling

Once code is approved, it can be executed:

1. A `Job` is created through `client.job.create()`, which calls `JobService.create()`.
2. The job is scheduled for execution in a worker pool.

Source: [syft/service/job/job_stash.py:82-260](), [syft/service/queue/queue.py:147-156]()

### Execution Process

The execution process is handled by `ActionService._user_code_execute()`:

1. **Input policy validation**: The input policy validates that the provided inputs comply with security constraints.
2. **Input filtering**: Inputs are filtered based on the input policy.
3. **Code execution**: The code is executed in a controlled environment using `execute_byte_code()`.
4. **Output policy validation**: The output policy validates that the results comply with security constraints.
5. **Output filtering**: Results are filtered based on the output policy.

Source: [syft/service/action/action_service.py:350-410]()

## Policy System

Policies are central to the secure execution of user code, enabling fine-grained control over data access and result sharing.

### Input Policies

Input policies control what data a function can access:

| Policy | Description |
|--------|-------------|
| `ExactMatch` | Requires exact matching of specified inputs |
| `CustomInputPolicy` | User-defined custom policy for complex validation |

Source: [syft/service/policy/policy.py:118-544]()

### Output Policies

Output policies control what results can be returned:

| Policy | Description |
|--------|-------------|
| `SingleExecutionExactOutput` | Allows the exact output of a single execution |
| `CustomOutputPolicy` | User-defined custom policy for complex filtering |

Source: [syft/service/policy/policy.py:547-727]()

### Custom Policies

Custom policies allow for more complex validation and filtering logic:

```python
# Example of a custom output policy
class MyCustomOutputPolicy(sy.OutputPolicy):
    def filter_results(self, context, results):
        # Only allow results less than 10
        if isinstance(results, int) and results < 10:
            return results
        return None
```

Source: [syft/service/policy/policy.py:841-980]()

## Level 0 vs Level 2 Deployments

PySyft supports different deployment levels with varying security models:

### Level 0 (Low-Side) Deployment

- Simpler approval process
- Results may be automatically available to the data scientist upon approval
- Used when the data scientist is on the "low-side" server

```mermaid
graph LR
    DS["Data Scientist"] --> LowSide["Low-Side Server"]
    LowSide -- "Code Execution" --> LowSide
    LowSide -- "Results" --> DS
```

### Level 2 (High-Side) Deployment

- More complex approval process
- Requires explicit approval from all data owners
- Used for high-security environments

```mermaid
graph LR
    DS["Data Scientist"] --> LowSide["Low-Side Server"]
    LowSide -- "Code Request" --> HighSide["High-Side Server"]
    HighSide -- "Code Execution" --> HighSide
    HighSide -- "Filtered Results" --> LowSide
    LowSide -- "Results" --> DS
```

Source: [syft/service/code/user_code.py:595-605](), [syft/service/request/request.py:569-588]()

## Job Management

Jobs are used to track the progress and status of code execution:

### Job Statuses

| Status | Description |
|--------|-------------|
| `CREATED` | Job has been created but not started |
| `PROCESSING` | Job is currently executing |
| `COMPLETED` | Job has successfully completed |
| `ERRORED` | Job encountered an error during execution |
| `TERMINATING` | Job is being terminated by user request |
| `INTERRUPTED` | Job was interrupted before completion |

Source: [syft/service/job/job_stash.py:48-56]()

### Job Monitoring

Jobs can be monitored for progress:

- Current iteration count
- Total iteration count
- Estimated time remaining
- Job status

Source: [syft/service/job/job_stash.py:155-232]()

## Result Handling

Results from code execution are wrapped in `ActionObject` instances:

1. **Result production**: The result is produced by the code execution.
2. **Output policy application**: The output policy is applied to filter the results.
3. **Storage**: The result is stored in the action store and accessible through the job.
4. **Retrieval**: The data scientist can retrieve the result using `job.result`.

Source: [syft/service/action/action_object.py:684-920](), [syft/service/action/action_service.py:807-830]()

## Security Considerations

Several security mechanisms protect private data during code execution:

1. **Code verification**: All code is parsed and verified before execution.
2. **Policy enforcement**: Input and output policies strictly control data access and result sharing.
3. **Isolated execution**: Code is executed in isolated worker pools.
4. **Permission checks**: Extensive permission checks are performed throughout the execution process.
5. **Result filtering**: Results are filtered based on output policies before being returned to the data scientist.

Source: [syft/service/code/user_code.py:126-160](), [syft/service/action/action_service.py:400-410]()

## Implementation Details

The User Code Execution system is implemented across several services:

1. **UserCodeService**: Handles code submission and management.
2. **RequestService**: Handles request submission and approval.
3. **JobService**: Handles job creation and management.
4. **ActionService**: Handles code execution and result processing.
5. **QueueService**: Handles job scheduling and worker management.

Source: [syft/service/code/user_code_service.py:60-251](), [syft/service/request/request_service.py:38-181](), [syft/service/job/job_service.py:1-44]()

---

# Page: Data Synchronization

# Data Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [packages/syft/src/syft/assets/css/style.css](packages/syft/src/syft/assets/css/style.css)
- [packages/syft/src/syft/assets/css/tabulator_pysyft.min.css](packages/syft/src/syft/assets/css/tabulator_pysyft.min.css)
- [packages/syft/src/syft/assets/jinja/syft_exception.jinja2](packages/syft/src/syft/assets/jinja/syft_exception.jinja2)
- [packages/syft/src/syft/assets/jinja/table.jinja2](packages/syft/src/syft/assets/jinja/table.jinja2)
- [packages/syft/src/syft/assets/js/table.js](packages/syft/src/syft/assets/js/table.js)
- [packages/syft/src/syft/assets/js/tabulator.min.js](packages/syft/src/syft/assets/js/tabulator.min.js)
- [packages/syft/src/syft/assets/svg/info.svg](packages/syft/src/syft/assets/svg/info.svg)
- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/client/syncing.py](packages/syft/src/syft/client/syncing.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/log/log.py](packages/syft/src/syft/service/log/log.py)
- [packages/syft/src/syft/service/log/log_service.py](packages/syft/src/syft/service/log/log_service.py)
- [packages/syft/src/syft/service/output/output_service.py](packages/syft/src/syft/service/output/output_service.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/response.py](packages/syft/src/syft/service/response.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/service/sync/diff_state.py](packages/syft/src/syft/service/sync/diff_state.py)
- [packages/syft/src/syft/service/sync/resolve_widget.py](packages/syft/src/syft/service/sync/resolve_widget.py)
- [packages/syft/src/syft/service/sync/sync_service.py](packages/syft/src/syft/service/sync/sync_service.py)
- [packages/syft/src/syft/service/sync/sync_stash.py](packages/syft/src/syft/service/sync/sync_stash.py)
- [packages/syft/src/syft/service/sync/sync_state.py](packages/syft/src/syft/service/sync/sync_state.py)
- [packages/syft/src/syft/types/datetime.py](packages/syft/src/syft/types/datetime.py)
- [packages/syft/src/syft/types/dicttuple.py](packages/syft/src/syft/types/dicttuple.py)
- [packages/syft/src/syft/types/errors.py](packages/syft/src/syft/types/errors.py)
- [packages/syft/src/syft/types/result.py](packages/syft/src/syft/types/result.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/src/syft/util/assets.py](packages/syft/src/syft/util/assets.py)
- [packages/syft/src/syft/util/notebook_ui/components/sync.py](packages/syft/src/syft/util/notebook_ui/components/sync.py)
- [packages/syft/src/syft/util/notebook_ui/components/tabulator_template.py](packages/syft/src/syft/util/notebook_ui/components/tabulator_template.py)
- [packages/syft/src/syft/util/notebook_ui/icons.py](packages/syft/src/syft/util/notebook_ui/icons.py)
- [packages/syft/src/syft/util/patch_ipython.py](packages/syft/src/syft/util/patch_ipython.py)
- [packages/syft/src/syft/util/table.py](packages/syft/src/syft/util/table.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/notebook_ui_test.py](packages/syft/tests/syft/notebook_ui_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/types/dicttuple_test.py](packages/syft/tests/syft/types/dicttuple_test.py)
- [packages/syft/tests/syft/types/errors_test.py](packages/syft/tests/syft/types/errors_test.py)
- [packages/syft/tests/syft/types/result_test.py](packages/syft/tests/syft/types/result_test.py)
- [packages/syft/tests/syft/users/local_execution_test.py](packages/syft/tests/syft/users/local_execution_test.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [tests/integration/local/request_multiple_nodes_test.py](tests/integration/local/request_multiple_nodes_test.py)
- [tests/integration/local/syft_function_test.py](tests/integration/local/syft_function_test.py)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



This page documents the data synchronization system in PySyft, which enables secure and controlled movement of objects between high-security and low-security environments while maintaining appropriate security boundaries. For information about object lineage and reproducibility, see [Object Lineage](#2.3).

## Purpose and Core Concepts

The data synchronization system serves several critical purposes in PySyft:

1. Facilitates the controlled movement of objects between high-side (secure) and low-side (less secure) environments
2. Computes and reconciles differences between object states across environments
3. Provides user interfaces for resolving conflicts during synchronization
4. Maintains security boundaries by enforcing appropriate permissions
5. Tracks the synchronization state of objects across datasites

Synchronization is particularly important for the Remote Data Science workflow, where data scientists submit code on a low-side server, data owners review and approve it on a high-side server, and results flow back to the low-side.

Sources: [packages/syft/src/syft/service/sync/sync_state.py]()(entire file), [packages/syft/src/syft/client/syncing.py:32-78]()

## Architecture Overview

```mermaid
graph TD
    subgraph "Client Components"
        SyncAPI["sync() function"]
        CompareAPI["compare_clients() function"]
    end

    subgraph "Diff & Resolution"
        ServerDiff["ServerDiff"]
        ObjectDiffBatch["ObjectDiffBatch"]
        ResolveWidget["ResolveWidget/PaginatedResolveWidget"]
        SyncDecision["SyncDecision (Direction, Decision)"]
    end

    subgraph "Server Components"
        SyncService["SyncService"]
        SyncStash["SyncStash"]
        SyncState["SyncState"]
    end

    subgraph "Syncable Objects"
        SyncableSyftObject["SyncableSyftObject"]
        UserCode["UserCode"]
        CodeStatus["UserCodeStatusCollection"]
        Request["Request"]
        Job["Job"]
        ActionObj["ActionObject"]
    end

    SyncAPI --> CompareAPI
    CompareAPI --> ServerDiff
    ServerDiff --> ResolveWidget
    ResolveWidget --> SyncDecision
    SyncDecision --> SyncService
    
    SyncService --> SyncStash
    SyncStash --> SyncState
    
    UserCode --> SyncableSyftObject
    CodeStatus --> SyncableSyftObject
    Request --> SyncableSyftObject
    Job --> SyncableSyftObject
    ActionObj --> SyncableSyftObject
    
    SyncableSyftObject -.-> ServerDiff
```

Sources: [packages/syft/src/syft/service/sync/sync_service.py:50-70](), [packages/syft/src/syft/client/syncing.py:32-78](), [packages/syft/src/syft/service/sync/diff_state.py:70-144]()

## Syncable Objects

PySyft implements the `SyncableSyftObject` interface for objects that need to be synchronized between environments. These objects implement methods to compute differences and support reconciliation.

Key syncable objects include:

| Object Type | Purpose | Synchronization Relevance |
|-------------|---------|---------------------------|
| UserCode | Represents code submitted by data scientists | Synchronized from low-side to high-side for review and approval |
| UserCodeStatusCollection | Tracks approval status of user code | Synchronized from high-side to low-side for result visibility |
| Request | Represents various types of requests (code execution, etc.) | Synchronized to maintain consistent request state |
| Job | Represents computational jobs | Synchronized to track job status and results |
| ActionObject | Represents data objects and operations | Synchronized with appropriate permissions |

Each syncable object must implement the `syft_get_diffs` method to compute differences between object states and the `get_sync_dependencies` method to identify dependencies that must be synchronized together.

Sources: [packages/syft/src/syft/service/code/user_code.py:284-376](), [packages/syft/src/syft/service/action/action_object.py:722-746](), [packages/syft/src/syft/types/syft_object.py:335-346]()

## Synchronization Process

```mermaid
sequenceDiagram
    participant DS as "Data Scientist (Low-side)"
    participant DO as "Data Owner (High-side)"
    participant LC as "Low-side Client"
    participant LS as "Low-side Server"
    participant HS as "High-side Server"
    participant HC as "High-side Client"
    
    DS->>LC: Submit code
    LC->>LS: Store code & create status (pending)
    
    DO->>HC: sync() from low-side
    HC->>HS: Compare with low-side
    HS->>LS: Get sync state
    LS->>HS: Return objects to sync
    HS->>HC: Display resolve widget
    DO->>HC: Make sync decisions
    HC->>HS: Apply sync decisions
    
    DO->>HC: Review and approve code
    HC->>HS: Update status (approved)
    
    DS->>LC: sync() from high-side
    LC->>LS: Compare with high-side
    LS->>HS: Get sync state
    HS->>LS: Return objects to sync
    LS->>LC: Display resolve widget
    DS->>LC: Make sync decisions
    LC->>LS: Apply sync decisions
    LS->>LS: Update status to approved
    
    DS->>LC: Execute approved code
    LC->>LS: Check status
    LS->>LC: Allow execution (approved)
```

Sources: [packages/syft/src/syft/client/syncing.py:32-78](), [packages/syft/src/syft/service/sync/diff_state.py:70-146]()

### Initializing Synchronization

Synchronization is typically initiated using the `sync()` function, which takes two client objects representing the source and destination environments:

```python
sync(from_client: DatasiteClient, to_client: DatasiteClient, include_ignored: bool = False)
```

This function:
1. Compares the two clients using `compare_clients()`
2. Creates a resolve widget for conflict resolution
3. Applies sync decisions once conflicts are resolved

Sources: [packages/syft/src/syft/client/syncing.py:32-78]()

### Computing Differences

The synchronization system computes differences between object states using several diff types:

1. `AttrDiff` - Represents a difference in a single attribute between two objects
2. `ListDiff` - Represents differences in lists, tracking different elements and new elements
3. `ServerDiff` - Represents differences between server states, containing `ObjectDiffBatch` objects

The differences are computed by calling `syft_get_diffs()` on syncable objects, which compares attributes and identifies changes.

Sources: [packages/syft/src/syft/service/sync/diff_state.py:70-146](), [packages/syft/src/syft/service/code/user_code.py:284-302](), [packages/syft/src/syft/service/action/action_object.py:722-746]()

### Conflict Resolution

When differences are detected during synchronization, PySyft provides UI widgets to help users resolve conflicts:

1. `ResolveWidget` - A widget for resolving individual synchronization conflicts
2. `PaginatedResolveWidget` - A paginated version for handling many conflicts

These widgets allow users to review differences and make decisions about which version to keep. Each decision is represented as a `SyncDecision` with:

- `direction` (LOWSIDE_TO_HIGHSIDE or HIGHSIDE_TO_LOWSIDE)
- `decision` (ACCEPT or IGNORE)

Sources: [packages/syft/src/syft/service/sync/resolve_widget.py](), [packages/syft/src/syft/client/syncing.py:32-78]()

## Security Considerations

### Permissions During Synchronization

The synchronization system enforces appropriate permissions to maintain security boundaries:

1. When objects are synchronized, the necessary permissions are granted
2. The `SyncService` uses methods like `add_actionobject_read_permissions` to ensure proper access
3. Objects are only synchronized if the user has permission to access them

```mermaid
graph TD
    subgraph "Synchronization Security"
        sync["sync() function"] --> perms["Permission Check"]
        perms -- "Has Permission" --> diffCalc["Calculate Differences"]
        perms -- "No Permission" --> syncFail["Sync Failure"]
        diffCalc --> resolve["Resolve Conflicts"]
        resolve --> apply["Apply Changes"]
        apply --> addPerms["Add Necessary Permissions"]
    end

    subgraph "Permission Types"
        ActionObjectPerm["ActionObjectPermission"] 
        ActionPerm["ActionPermission (READ, WRITE)"]
        StoragePerm["StoragePermission"]
    end

    addPerms --> ActionObjectPerm
    addPerms --> ActionPerm
    addPerms --> StoragePerm
```

Sources: [packages/syft/src/syft/service/sync/sync_service.py:61-70](), [packages/syft/src/syft/service/action/action_permissions.py]()

### High-Side/Low-Side Boundaries

The synchronization system respects the boundaries between high-side and low-side environments:

1. Objects originating on the high-side contain a `server_side_type` attribute indicating their origin
2. When a code request is made on the low-side, the `UserCodeStatusCollection` tracks this with the `was_requested_on_lowside` flag
3. Synchronization decisions consider the security implications of moving objects across boundaries

Example from UserCodeStatusCollection:
```python
def _compute_status(self, context: AuthedServiceContext | None = None) -> UserCodeStatus:
    if self.was_requested_on_lowside:
        return self._compute_status_l0(context)
    else:
        return self._compute_status_l2()
```

Sources: [packages/syft/src/syft/service/code/user_code.py:202-208](), [packages/syft/src/syft/client/client.py:614-671]()

## Common Synchronization Scenarios

### Code Approval Flow

The most common synchronization scenario is the code approval flow:

1. Data scientist submits code on the low-side
2. Code and status objects are synchronized to the high-side
3. Data owner approves code on the high-side
4. Updated status is synchronized back to the low-side
5. Data scientist can now execute the approved code

This workflow ensures code is reviewed in a secure environment before execution.

Sources: [packages/syft/src/syft/service/code/user_code.py:173-263](), [packages/syft/src/syft/service/request/request.py:451-499]()

### Result Synchronization

After code execution, results may need to be synchronized:

1. Code executes on the high-side producing results
2. Results are filtered by output policies
3. Filtered results are synchronized to the low-side
4. Data scientist can access the permitted results

The synchronization system ensures only authorized results are transferred.

Sources: [packages/syft/src/syft/service/action/action_service.py:351-409](), [packages/syft/src/syft/service/code/user_code.py:804-830]()

## Implementation Details

### SyncState

The `SyncState` class is the core data structure that tracks objects that need to be synchronized:

```python
class SyncState(SyftObject):
    id: UID
    # Objects by type
    user_code_map: dict[UID, SyncableSyftObject] = {}
    job_map: dict[UID, SyncableSyftObject] = {}
    output_map: dict[UID, SyncableSyftObject] = {}
    action_map: dict[UID, SyncableSyftObject] = {}
    request_map: dict[UID, SyncableSyftObject] = {}
    code_status_map: dict[UID, SyncableSyftObject] = {}
    twin_api_map: dict[UID, SyncableSyftObject] = {}
    errors: dict[str, str] = {}
```

Sources: [packages/syft/src/syft/service/sync/sync_state.py]()

### SyncService

The `SyncService` provides methods to:
- Get and set the sync state
- Compare states and generate diffs
- Apply synchronization instructions
- Add permissions for synchronized objects

Key methods include:
- `get_sync_state()` - Retrieves the current sync state
- `compute_diffs()` - Computes differences between states
- `apply_sync_instructions()` - Applies synchronization decisions

Sources: [packages/syft/src/syft/service/sync/sync_service.py:53-70]()

### Syncable Object Implementation

Syncable objects must implement several methods to support synchronization:

1. `syft_get_diffs(ext_obj)` - Computes differences between this object and another
2. `get_sync_dependencies(context)` - Returns a list of dependencies that must be synchronized together

Example from UserCodeStatusCollection:
```python
def syft_get_diffs(self, ext_obj: Any) -> list[AttrDiff]:
    diff_attrs = []
    approval_decision = list(self.status_dict.values())[0]
    ext_approval_decision = list(ext_obj.status_dict.values())[0]

    if (approval_decision.status != ext_approval_decision.status
            or approval_decision.reason != ext_approval_decision.reason):
        diff_attr = AttrDiff(
            attr_name="status_dict",
            low_attr=approval_decision,
            high_attr=ext_approval_decision,
        )
        diff_attrs.append(diff_attr)
    return diff_attrs
```

Sources: [packages/syft/src/syft/service/code/user_code.py:284-302](), [packages/syft/src/syft/service/action/action_object.py:722-746]()

## Best Practices and Troubleshooting

### When to Synchronize

- After submitting code on the low-side, synchronize to high-side for review
- After code review on high-side, synchronize to low-side for execution
- When new datasets or objects are created that need to be shared
- When debugging permission issues across environments

### Common Issues

1. **Sync Permission Errors**: Ensure the user has appropriate permissions on both source and destination environments
2. **Missing Dependencies**: Check that all required dependencies are included in the sync state
3. **Conflict Resolution Failures**: Review the differences carefully and make appropriate decisions
4. **Inconsistent States**: Sometimes a full resync may be needed to resolve inconsistencies

### Performance Considerations

- Synchronizing large objects can be slow, especially when blob storage is involved
- Consider batching synchronization operations for better performance
- Use filters to limit the scope of synchronization when possible

Sources: [packages/syft/src/syft/client/syncing.py:32-78](), [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py]()

## API Reference

### Client-side Functions

- `sync(from_client, to_client, include_ignored=False)` - Main function for syncing between clients
- `compare_clients(from_client, to_client)` - Compares clients and generates diffs

### SyncService Methods

- `get_sync_state(context)` - Gets the current sync state
- `set_sync_state(context, state)` - Sets the sync state
- `apply_sync_instructions(context, instructions)` - Applies sync decisions

### Resolve Widget

- `ResolveWidget(diffs, title)` - Widget for resolving conflicts
- `PaginatedResolveWidget(diffs, title)` - Paginated widget for many conflicts

Sources: [packages/syft/src/syft/client/syncing.py:32-78](), [packages/syft/src/syft/service/sync/sync_service.py:53-70]()

---

# Page: Object Lineage

# Object Lineage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/grid/backend/grid/api/new/new.py](packages/grid/backend/grid/api/new/new.py)
- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/code_verification_test.py](packages/syft/tests/syft/code_verification_test.py)
- [packages/syft/tests/syft/lineage_id_test.py](packages/syft/tests/syft/lineage_id_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



Object Lineage in PySyft is a system for tracking the provenance and transformation history of data objects as they move through the computation graph. This tracking enables reproducibility, auditability, and proper attribution of data transformation operations while maintaining privacy guarantees. For information about data synchronization between servers, see [Data Synchronization](#2.2).

## Purpose and Scope

Object lineage serves several critical functions in PySyft:

1. Tracing the complete history of operations performed on data objects
2. Enabling reproducibility of computations
3. Supporting audit trails for regulatory compliance
4. Maintaining privacy by separating data from its transformation history
5. Supporting debugging and error tracing in distributed computations

This page explains how lineage is implemented, tracked, and utilized throughout the PySyft ecosystem.

## Core Components

The object lineage system is built around several key components that work together to maintain a complete history of data transformations.

```mermaid
classDiagram
    class LineageID {
        +UID id
        +int syft_history_hash
        +get_hash()
    }
    
    class Action {
        +str path
        +str op
        +LineageID remote_self
        +list[LineageID] args
        +dict[str, LineageID] kwargs
        +LineageID result_id
        +ActionType action_type
        +UID user_code_id
        +syft_history_hash()
    }
    
    class ActionObject {
        +Any syft_action_data_cache
        +UID syft_blob_storage_entry_id
        +int syft_history_hash
        +str syft_parent_op
        +Any syft_parent_args
        +Any syft_parent_kwargs
        +int syft_parent_hashes
        +syft_lineage_id()
        +syft_make_action_with_self()
    }
    
    class UserCode {
        +str raw_code
        +str parsed_code
        +str service_func_name
        +str code_hash
        +LinkedObject status_link
        +store_execution_output()
    }
    
    class Job {
        +Action action
        +Any result
        +UID parent_job_id
        +UID user_code_id
    }
    
    Action --* ActionObject: creates
    LineageID --* Action: references
    ActionObject --> LineageID: has
    UserCode --> Job: executes via
    Job --> Action: contains
```

Sources: [packages/syft/src/syft/service/action/action_object.py:893-899](packages/syft/src/syft/service/action/action_object.py:893-899), [packages/syft/src/syft/service/action/action_object.py:699-705](packages/syft/src/syft/service/action/action_object.py:699-705)

### LineageID

The `LineageID` class is the foundation of the object lineage system. It extends the base `UID` (unique identifier) class and adds a history hash component that encapsulates the complete history of operations performed on an object.

```python
@property
def syft_lineage_id(self) -> LineageID:
    """Compute the LineageID of the ActionObject, using the `id` and the `syft_history_hash` members"""
    return LineageID(self.id, self.syft_history_hash)
```

Sources: [packages/syft/src/syft/service/action/action_object.py:893-899](packages/syft/src/syft/service/action/action_object.py:893-899)

### History Hash

The history hash is a recursive computation that incorporates information about:
- The operation being performed
- The arguments to the operation
- The history hashes of the arguments themselves

This creates a chain of hashes that represents the complete computational lineage of an object. The hash is calculated by the `syft_history_hash` property:

```python
@property
def syft_history_hash(self) -> int:
    """Create a unique hash for the operations applied on the object."""
    hashes = 0
    if self.remote_self:
        hashes += hash(self.remote_self.syft_history_hash)
    hashes += hash(self.op)
    for arg in self.args:
        hashes += hash(arg.syft_history_hash)
    for k, arg in self.kwargs.items():
        hashes += hash(k)
        hashes += hash(arg.syft_history_hash)
    return hashes
```

Sources: [packages/syft/src/syft/service/action/action_object.py:146-162](packages/syft/src/syft/service/action/action_object.py:146-162)

## Lineage Creation and Propagation

Lineage is created and maintained as data objects flow through the PySyft system. This process involves several key mechanisms:

```mermaid
flowchart TD
    subgraph "Data Flow with Lineage Tracking"
        A["Original Data\n(ActionObject)"] --> |"Operation"| B["Action Creation"]
        B --> |"Executes"| C["Computation"]
        C --> |"Creates"| D["Result\n(ActionObject with new LineageID)"]
        
        subgraph "Lineage Creation Process"
            E["1. Create Action with operation details"] --> F["2. Calculate history hash"]
            F --> G["3. Create new LineageID"]
            G --> H["4. Attach LineageID to result"]
        end
        
        B -.-> E
    end
```

Sources: [packages/syft/src/syft/service/action/action_object.py:438-466](packages/syft/src/syft/service/action/action_object.py:438-466), [packages/syft/src/syft/service/action/action_service.py:350-382](packages/syft/src/syft/service/action/action_service.py:350-382)

### Action Creation

When an operation is performed on a data object, a new `Action` object is created through the `make_action_side_effect` function. This Action captures:

1. The operation to be performed
2. References to the input arguments
3. A newly generated result ID

```python
def make_action_side_effect(
    context: PreHookContext, *args: Any, **kwargs: Any
) -> tuple[PreHookContext, tuple[Any, ...], dict[str, Any]]:
    try:
        action = context.obj.syft_make_action_with_self(
            op=context.op_name,
            args=args,
            kwargs=kwargs,
            action_type=context.action_type,
        )
        context.action = action
    except Exception as e:
        raise SyftException(public_message=f"make_action_side_effect failed {e}") from e

    return context, args, kwargs
```

Sources: [packages/syft/src/syft/service/action/action_object.py:438-466](packages/syft/src/syft/service/action/action_object.py:438-466)

### Lineage Propagation

As objects are transformed through a series of operations, their lineage is preserved and extended. Each new operation:

1. References the lineage of its inputs
2. Adds its own operation details to the history
3. Creates a new LineageID that incorporates the extended history

This creates a directed acyclic graph (DAG) of data transformations, allowing complete traceability from any result back to the original data inputs.

## User Code and Lineage

When user code is executed, the lineage system plays a critical role in tracking the provenance of both inputs and outputs.

```mermaid
sequenceDiagram
    participant DS as Data Scientist
    participant UC as UserCode
    participant AO as ActionObject
    participant JS as JobService
    participant OS as OutputService
    
    DS->>UC: Submit Code
    UC->>JS: Execute Code with inputs
    JS->>AO: Creates Action
    AO->>AO: Compute history hash
    AO->>AO: Generate LineageID
    JS->>UC: Return result
    UC->>OS: store_execution_output()
    OS-->>UC: Output stored with lineage
    UC-->>DS: Return result
```

Sources: [packages/syft/src/syft/service/code/user_code.py:804-830](packages/syft/src/syft/service/code/user_code.py:804-830), [packages/syft/src/syft/service/action/action_service.py:350-382](packages/syft/src/syft/service/action/action_service.py:350-382)

### UserCode Execution

When user code is executed:

1. The code is compiled and executed on input data
2. Actions are created to represent the operations
3. Results are generated with lineage that connects back to the inputs
4. The lineage enables tracking of what operations were performed on what data

### Output Storage with Lineage

Outputs of user code are stored with their lineage to enable future verification and reproducibility:

```python
@as_result(SyftException)
def store_execution_output(
    self,
    context: AuthedServiceContext,
    outputs: Any,
    job_id: UID | None = None,
    input_ids: dict[str, UID] | None = None,
) -> ExecutionOutput:
    is_admin = context.role == ServiceRole.ADMIN

    output_policy = self.get_output_policy(context)

    if output_policy is None and not is_admin:
        raise SyftException(
            public_message="You must wait for the output policy to be approved"
        )

    output_ids = filter_only_uids(outputs)
    return context.server.services.output.create(
        context,
        user_code_id=self.id,
        output_ids=output_ids,
        executing_user_verify_key=self.user_verify_key,
        job_id=job_id,
        output_policy_id=self.output_policy_id,
        input_ids=input_ids,
    )
```

Sources: [packages/syft/src/syft/service/code/user_code.py:804-830](packages/syft/src/syft/service/code/user_code.py:804-830)

## Lineage in Data Processing

The object lineage system is central to PySyft's data processing capabilities, enabling:

1. Traceability from results back to original data
2. Verification that operations were performed correctly
3. Linking of outputs to the policies that governed their creation

```mermaid
graph TD
    subgraph "Data Processing Lineage Flow"
        A["Dataset"] -->|"Load Data"| B["ActionObject\n(with initial LineageID)"]
        B -->|"Transform"| C["Intermediate Result\n(with updated LineageID)"]
        C -->|"Analyze"| D["Final Result\n(with complete LineageID)"]
        
        E["UserCode"] -->|"Executes on"| B
        E -->|"Produces"| C
        E -->|"Produces"| D
        
        F["Input Policy"] -->|"Governs"| B
        G["Output Policy"] -->|"Governs"| D
        
        H["Execution Output"] -->|"Records"| I["Output IDs"]
        H -->|"Records"| J["Input IDs"]
        H -->|"References"| E
        
        D -->|"Tracked in"| H
    end
```

Sources: [packages/syft/src/syft/service/dataset/dataset.py:269-295](packages/syft/src/syft/service/dataset/dataset.py:269-295), [packages/syft/src/syft/service/code/user_code.py:804-830](packages/syft/src/syft/service/code/user_code.py:804-830)

### Asset and Dataset Lineage

Assets and Datasets in PySyft maintain lineage information to track their origin and transformations:

```python
@property
def data(self) -> Any:
    try:
        return self._private_data().unwrap()
    except SyftException:
        display(SyftError(message="You have no access to the private data"))
        return None
```

This system ensures that:
1. Data access is controlled according to permissions
2. The lineage of the data is preserved
3. The transformations applied to the data are traceable

Sources: [packages/syft/src/syft/service/dataset/dataset.py:289-295](packages/syft/src/syft/service/dataset/dataset.py:289-295)

## Job Execution and Lineage

Jobs in PySyft execute operations and maintain lineage information:

```mermaid
graph TD
    subgraph "Job Execution Lineage"
        A["Request"] -->|"Creates"| B["Job"]
        B -->|"Contains"| C["Action"]
        C -->|"References"| D["Input LineageIDs"]
        C -->|"Produces"| E["Result with LineageID"]
        B -->|"Stores"| E
        
        F["Parent Job"] -.->|"May Have"| B
        B -.->|"May Have"| G["Subjobs"]
        
        H["UserCode"] -->|"Associated with"| B
    end
```

Sources: [packages/syft/src/syft/service/job/job_stash.py:51-137](packages/syft/src/syft/service/job/job_stash.py:51-137), [packages/syft/src/syft/service/code/user_code_service.py:350-397](packages/syft/src/syft/service/code/user_code_service.py:350-397)

### Job Hierarchy

Jobs can have parent-child relationships, creating a hierarchy of execution. Each job:
1. May have a parent job
2. May have subjobs
3. Contains an action that references input lineage
4. Produces results with their own lineage

This hierarchical structure enables tracking of complex workflows while maintaining lineage information at each step.

## Request System and Lineage

The request system in PySyft uses lineage to track changes to objects:

```python
@as_result(SyftException)
def _run(self, context: ChangeContext, apply: bool) -> SyftSuccess:
    action_store = context.server.services.action.stash
    
    # can we ever have a lineage ID in the store?
    obj_uid = self.linked_obj.object_uid
    obj_uid = obj_uid.id if isinstance(obj_uid, LineageID) else obj_uid
    
    # ... rest of function ...
```

Sources: [packages/syft/src/syft/service/request/request.py:117-129](packages/syft/src/syft/service/request/request.py:117-129)

### Change Tracking with Lineage

When changes are made to objects:
1. The lineage ID is used to identify the object
2. Permissions are checked based on the object's identity
3. Changes are applied and tracked

This system ensures that all changes are properly tracked and attributed, maintaining a complete history of modifications to objects.

## Benefits of Object Lineage

The object lineage system provides several key benefits for PySyft's privacy-preserving machine learning framework:

1. **Reproducibility**: Every result can be traced back to its inputs and the exact operations performed, enabling reproducibility of results.

2. **Auditability**: The complete history of data transformations is captured, allowing for audit trails required by regulatory frameworks.

3. **Error Tracing**: When errors occur, the lineage system allows tracing back through the computation graph to identify the source of the error.

4. **Policy Enforcement**: Lineage information supports the enforcement of input and output policies by tracking the provenance of data.

5. **Privacy Preservation**: By separating data from its transformation history, privacy can be maintained while still enabling tracking of operations.

## Summary

Object Lineage in PySyft provides a comprehensive system for tracking the provenance and history of data objects throughout the computation process. Through the use of LineageIDs and history hashes, PySyft maintains a complete record of all operations performed on data, enabling reproducibility, auditability, and proper attribution while maintaining privacy guarantees.

The system is integrated throughout PySyft's architecture, from low-level action objects to high-level user code execution, ensuring consistent tracking of data flows and transformations. This capability is essential for privacy-preserving machine learning, where understanding and verifying the provenance of results is critical for trust and compliance.

Sources: [packages/syft/src/syft/service/action/action_object.py:893-899](packages/syft/src/syft/service/action/action_object.py:893-899), [packages/syft/src/syft/service/action/action_object.py:146-162](packages/syft/src/syft/service/action/action_object.py:146-162), [packages/syft/src/syft/service/code/user_code.py:804-830](packages/syft/src/syft/service/code/user_code.py:804-830)

---

# Page: Server Components

# Server Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/grid/backend/grid/core/server.py](packages/grid/backend/grid/core/server.py)
- [packages/grid/helm/examples/dev/base.yaml](packages/grid/helm/examples/dev/base.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-secret.yaml](packages/grid/helm/syft/templates/postgres/postgres-secret.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml](packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml)
- [packages/syft/src/syft/client/datasite_client.py](packages/syft/src/syft/client/datasite_client.py)
- [packages/syft/src/syft/client/enclave_client.py](packages/syft/src/syft/client/enclave_client.py)
- [packages/syft/src/syft/client/gateway_client.py](packages/syft/src/syft/client/gateway_client.py)
- [packages/syft/src/syft/client/registry.py](packages/syft/src/syft/client/registry.py)
- [packages/syft/src/syft/client/search.py](packages/syft/src/syft/client/search.py)
- [packages/syft/src/syft/orchestra.py](packages/syft/src/syft/orchestra.py)
- [packages/syft/src/syft/server/run.py](packages/syft/src/syft/server/run.py)
- [packages/syft/src/syft/server/server.py](packages/syft/src/syft/server/server.py)
- [packages/syft/src/syft/server/service_registry.py](packages/syft/src/syft/server/service_registry.py)
- [packages/syft/src/syft/server/uvicorn.py](packages/syft/src/syft/server/uvicorn.py)
- [packages/syft/src/syft/server/worker_settings.py](packages/syft/src/syft/server/worker_settings.py)
- [packages/syft/src/syft/service/blob_storage/remote_profile.py](packages/syft/src/syft/service/blob_storage/remote_profile.py)
- [packages/syft/src/syft/service/code/status_service.py](packages/syft/src/syft/service/code/status_service.py)
- [packages/syft/src/syft/service/code/user_code_stash.py](packages/syft/src/syft/service/code/user_code_stash.py)
- [packages/syft/src/syft/service/dataset/dataset_stash.py](packages/syft/src/syft/service/dataset/dataset_stash.py)
- [packages/syft/src/syft/service/log/log_stash.py](packages/syft/src/syft/service/log/log_stash.py)
- [packages/syft/src/syft/service/migration/migration_service.py](packages/syft/src/syft/service/migration/migration_service.py)
- [packages/syft/src/syft/service/migration/object_migration_state.py](packages/syft/src/syft/service/migration/object_migration_state.py)
- [packages/syft/src/syft/service/network/association_request.py](packages/syft/src/syft/service/network/association_request.py)
- [packages/syft/src/syft/service/network/network_service.py](packages/syft/src/syft/service/network/network_service.py)
- [packages/syft/src/syft/service/network/rathole_config_builder.py](packages/syft/src/syft/service/network/rathole_config_builder.py)
- [packages/syft/src/syft/service/network/reverse_tunnel_service.py](packages/syft/src/syft/service/network/reverse_tunnel_service.py)
- [packages/syft/src/syft/service/network/routes.py](packages/syft/src/syft/service/network/routes.py)
- [packages/syft/src/syft/service/network/utils.py](packages/syft/src/syft/service/network/utils.py)
- [packages/syft/src/syft/service/request/request_stash.py](packages/syft/src/syft/service/request/request_stash.py)
- [packages/syft/src/syft/service/settings/settings_stash.py](packages/syft/src/syft/service/settings/settings_stash.py)
- [packages/syft/src/syft/service/user/user_stash.py](packages/syft/src/syft/service/user/user_stash.py)
- [packages/syft/src/syft/store/db/db.py](packages/syft/src/syft/store/db/db.py)
- [packages/syft/src/syft/store/db/errors.py](packages/syft/src/syft/store/db/errors.py)
- [packages/syft/src/syft/store/db/postgres.py](packages/syft/src/syft/store/db/postgres.py)
- [packages/syft/src/syft/store/db/query.py](packages/syft/src/syft/store/db/query.py)
- [packages/syft/src/syft/store/db/schema.py](packages/syft/src/syft/store/db/schema.py)
- [packages/syft/src/syft/store/db/sqlite.py](packages/syft/src/syft/store/db/sqlite.py)
- [packages/syft/src/syft/store/db/stash.py](packages/syft/src/syft/store/db/stash.py)
- [packages/syft/src/syft/util/util.py](packages/syft/src/syft/util/util.py)
- [packages/syft/tests/syft/client_test.py](packages/syft/tests/syft/client_test.py)
- [packages/syft/tests/syft/migrations/data_migration_test.py](packages/syft/tests/syft/migrations/data_migration_test.py)
- [packages/syft/tests/syft/project/project_test.py](packages/syft/tests/syft/project/project_test.py)
- [packages/syft/tests/syft/stores/base_stash_test.py](packages/syft/tests/syft/stores/base_stash_test.py)
- [tests/integration/local/__init__.py](tests/integration/local/__init__.py)
- [tests/integration/local/conftest.py](tests/integration/local/conftest.py)
- [tests/integration/local/enclave_local_test.py](tests/integration/local/enclave_local_test.py)
- [tests/integration/local/gateway_local_test.py](tests/integration/local/gateway_local_test.py)
- [tests/integration/local/syft_worker_deletion_test.py](tests/integration/local/syft_worker_deletion_test.py)
- [tests/integration/network/gateway_test.py](tests/integration/network/gateway_test.py)
- [tests/integration/orchestra/orchestra_test.py](tests/integration/orchestra/orchestra_test.py)

</details>



This page provides a comprehensive overview of the server infrastructure in PySyft, describing the different server types, their architectures, and how they interact with each other. For information about client-side components, see [System Components](#1.2).

## Core Server Architecture

PySyft implements a distributed architecture with three primary server types, each serving a specific purpose in the privacy-preserving machine learning ecosystem. Each server type is built on a common base class that provides shared functionality.

### Server Base Implementation

All server types extend the base `Server` class, which provides:

- Identity management (server keys, verification)
- Service registration and initialization
- Database and storage interfaces
- Network capabilities
- Queue management
- Worker pool orchestration

```mermaid
graph TD
    subgraph "Base Server Architecture"
        Server["Server"] --> id["UID"]
        Server --> name["Name"]
        Server --> signing_key["SyftSigningKey"]
        Server --> server_type["ServerType"]
        Server --> server_side_type["ServerSideType"]
        Server --> db["DBManager"]
        Server --> services["ServiceRegistry"]
        Server --> queue_manager["QueueManager"]
        Server --> blob_storage["BlobStorage"]
    end

    subgraph "Storage Layer"
        db --> SQLiteDBManager["SQLiteDBManager"]
        db --> PostgresDBManager["PostgresDBManager"]
        blob_storage --> OnDiskStorage["OnDiskBlobStorage"]
        blob_storage --> SeaweedFS["SeaweedFSBlobDeposit"]
    end

    subgraph "Services Layer"
        services --> NetworkService["NetworkService"]
        services --> ActionService["ActionService"]
        services --> UserService["UserService"]
        services --> RequestService["RequestService"]
        services --> DatasetService["DatasetService"]
        services --> JobService["JobService"]
        services --> Other["...Other Services"]
    end
```

Sources: [packages/syft/src/syft/server/server.py:194-504](packages/syft/src/syft/server/server.py:194-504), [packages/syft/src/syft/service/network/network_service.py:139-839](packages/syft/src/syft/service/network/network_service.py:139-839)

### Server Initialization

When initializing a server, several key steps occur:

1. Server identity creation (UID, name, keys)
2. Database configuration (SQLite or PostgreSQL)
3. Services initialization
4. Blob storage setup
5. Queue system configuration
6. Worker pool initialization

The server's identity is tied to its signing key, which is used to authenticate with other servers and validate messages.

Sources: [packages/syft/src/syft/server/server.py:199-365](packages/syft/src/syft/server/server.py:199-365)

## Server Types

PySyft implements three distinct server types, each with specific roles in the privacy-preserving ecosystem:

```mermaid
graph LR
    subgraph "Server Types"
        DS["Datasite Server"]
        GW["Gateway Server"]
        EN["Enclave Server"]
    end

    DS -->|"Stores data<br>Executes code"| DS_Props["- Hosts datasets<br>- Enforces privacy policies<br>- Handles code execution<br>- Manages worker pools"]
    GW -->|"Routes traffic<br>Connects networks"| GW_Props["- Serves as connection point<br>- Maintains peer registry<br>- Proxies requests<br>- Facilitates discovery"]
    EN -->|"Secure execution<br>environment"| EN_Props["- Isolated computation<br>- Enhanced security<br>- Protected execution<br>- Specialized infrastructure"]
```

Sources: [packages/syft/src/syft/orchestra.py:188-192](packages/syft/src/syft/orchestra.py:188-192)

### Server Type Comparison

| Feature | Datasite | Gateway | Enclave |
|---------|----------|---------|---------|
| Primary Purpose | Data storage and computation | Network routing and discovery | Secure isolated execution |
| Hosts Data | ✓ | - | - |
| Executes Code | ✓ | - | ✓ |
| Routes Network Traffic | - | ✓ | - |
| Manages Peer Registry | ✓ | ✓ | ✓ |
| Enforces Privacy Policies | ✓ | - | ✓ |
| Specialized Worker Pools | ✓ | - | ✓ |

Sources: [packages/syft/src/syft/client/gateway_client.py:20-80](packages/syft/src/syft/client/gateway_client.py:20-80), [packages/syft/src/syft/client/enclave_client.py:29-170](packages/syft/src/syft/client/enclave_client.py:29-170), [packages/syft/src/syft/client/datasite_client.py:63-120](packages/syft/src/syft/client/datasite_client.py:63-120)

## Network Infrastructure

The network infrastructure enables communication between different server components.

### Server Peers and Routes

Servers connect to each other using peer relationships and server routes:

```mermaid
graph TD
    subgraph "Network Components"
        SP["ServerPeer"] -->|"contains"| SR["ServerRoutes"]
        SR -->|"types"| HTTP["HTTPServerRoute"]
        SR -->|"types"| Python["PythonServerRoute"]
        NW["NetworkService"] -->|"manages"| SP
    end
    
    subgraph "Route Properties"
        HTTP -->|"has"| Protocol["protocol: str"]
        HTTP -->|"has"| HostIP["host_or_ip: str"]
        HTTP -->|"has"| Port["port: int"]
        HTTP -->|"has"| Priority["priority: int"]
        Python -->|"has"| WorkerSettings["worker_settings: WorkerSettings"]
        Python -->|"has"| ServerPriority["priority: int"]
    end
```

Sources: [packages/syft/src/syft/service/network/routes.py:34-201](packages/syft/src/syft/service/network/routes.py:34-201)

### Network Service

The `NetworkService` handles peer relationships, route management, and health checking:

1. **Peer Management**: Add, update, and remove peers
2. **Route Management**: Add, update, and delete routes
3. **Health Checking**: Verify connectivity with peers
4. **Association Requests**: Handle peer association requests

```mermaid
sequenceDiagram
    participant DS as Datasite
    participant GW as Gateway
    
    DS->>GW: exchange_credentials_with(self_route, remote_route)
    GW->>DS: Check if DS is already a peer
    
    alt New Peer
        GW->>DS: add_peer(peer, challenge, route)
        DS->>GW: Create association request
        
        alt Auto Approval Enabled
            GW->>DS: Apply request immediately
        else Manual Approval
            GW->>Admin: Request approval
            Admin->>GW: Approve request
            GW->>DS: Complete association
        end
    end
    
    DS->>DS: Save GW as peer
    GW->>GW: Save DS as peer
```

Sources: [packages/syft/src/syft/service/network/network_service.py:147-215](packages/syft/src/syft/service/network/network_service.py:147-215), [packages/syft/src/syft/service/network/association_request.py:17-91](packages/syft/src/syft/service/network/association_request.py:17-91)

### Peer Health Checking

The network maintains awareness of peer status through regular health checks:

```mermaid
graph TD
    subgraph "Health Check System"
        PHC["PeerHealthCheckTask"] -->|"runs periodically"| CheckProcess["peer_route_heathcheck()"]
        CheckProcess -->|"for each peer"| GetClient["Create peer client"]
        GetClient -->|"if successful"| Ping["Ping peer"]
        Ping -->|"update"| Status["Update ping_status"]
        GetClient -->|"if failed"| Timeout["Mark as TIMEOUT"]
        Status -->|"store"| DB[(Database)]
    end
```

Sources: [packages/syft/src/syft/service/network/utils.py:21-138](packages/syft/src/syft/service/network/utils.py:21-138)

## Server Storage

PySyft servers use multiple storage mechanisms for different types of data.

### Document Store

The document store provides a structured storage system for SyftObjects:

```mermaid
graph TD
    subgraph "Document Store Architecture"
        DB["DBManager"] -->|"implements"| SQLite["SQLiteDBManager"]
        DB -->|"implements"| Postgres["PostgresDBManager"]
        DB -->|"creates"| Stash["ObjectStash<T>"]
        
        Stash -->|"specialized for"| UserStash["UserStash"]
        Stash -->|"specialized for"| DatasetStash["DatasetStash"]
        Stash -->|"specialized for"| NetworkStash["NetworkStash"]
        Stash -->|"specialized for"| RequestStash["RequestStash"]
        Stash -->|"specialized for"| JobStash["JobStash"]
        Stash -->|"specialized for"| OtherStashes["Other stashes..."]
    end
```

Sources: [packages/syft/src/syft/store/db/stash.py:101-840](packages/syft/src/syft/store/db/stash.py:101-840), [packages/syft/src/syft/server/server.py:814-834](packages/syft/src/syft/server/server.py:814-834)

### Object Stash

The `ObjectStash` class provides a generic persistence layer for SyftObjects with:

- CRUD operations with permission checking
- Filter and search capabilities
- Object validation
- Unique constraint enforcement
- Permission management

Sources: [packages/syft/src/syft/store/db/stash.py:101-350](packages/syft/src/syft/store/db/stash.py:101-350)

### Blob Storage

Servers also implement blob storage for binary data like large tensors or model files:

```mermaid
graph TD
    subgraph "Blob Storage Options"
        BS["BlobStorageConfig"] -->|"implements"| OD["OnDiskBlobStorageConfig"]
        BS -->|"implements"| SW["SeaweedFSConfig"]
        
        OD -->|"stores in"| FS["File System"]
        SW -->|"stores in"| SWF["SeaweedFS Cluster"]
    end
```

Sources: [packages/syft/src/syft/server/server.py:439-475](packages/syft/src/syft/server/server.py:439-475)

## Server Deployment Models

PySyft servers can be deployed in different ways:

```mermaid
graph TD
    subgraph "Deployment Options"
        DO["Orchestra.launch()"] -->|"deploy_to=python"| Python["Python Process"]
        DO -->|"deploy_to=remote"| Remote["Remote Server"]
        
        Python -->|"mode"| Embedded["In-memory Server"]
        Python -->|"mode"| FastAPI["Uvicorn/FastAPI Server"]
        
        Remote -->|"connection"| HTTP["HTTP Connection"]
    end
```

Sources: [packages/syft/src/syft/orchestra.py:164-381](packages/syft/src/syft/orchestra.py:164-381), [packages/syft/src/syft/server/uvicorn.py:76-298](packages/syft/src/syft/server/uvicorn.py:76-298)

### Server Configuration

Servers can be configured with numerous options:

- Database type and connection settings
- Blob storage configuration
- Worker pool settings
- Queue system configuration
- Network settings
- Authentication options

```mermaid
graph LR
    subgraph "Server Configuration"
        Init["Server.__init__()"] -->|"configures"| DB["Database (SQLite/Postgres)"]
        Init -->|"configures"| BS["Blob Storage"]
        Init -->|"configures"| QM["Queue Manager"]
        Init -->|"configures"| WP["Worker Pools"]
        Init -->|"configures"| NS["Network Services"]
        Init -->|"configures"| Auth["Authentication"]
    end
```

Sources: [packages/syft/src/syft/server/server.py:199-347](packages/syft/src/syft/server/server.py:199-347)

## Network Registry

PySyft maintains a registry of available networks for discovery:

```mermaid
graph TD
    subgraph "Network Discovery"
        NR["NetworkRegistry"] -->|"discovers"| Gateways["Available Gateways"]
        NR -->|"checks"| Online["Online Status"]
        NR -->|"provides"| Clients["Gateway Clients"]
        
        OnlineNetworks["online_networks"] -->|"filters"| AllNetworks["all_networks"]
    end
```

Sources: [packages/syft/src/syft/client/registry.py:41-188](packages/syft/src/syft/client/registry.py:41-188)

## Queue System

Servers use a message queue system for asynchronous job processing:

```mermaid
graph TD
    subgraph "Queue Architecture"
        QM["QueueManager"] -->|"manages"| QP["QueueProducer"]
        QM -->|"manages"| QC["QueueConsumer"]
        
        QP -->|"sends jobs to"| Queue["ZMQ Queue"]
        Queue -->|"processed by"| QC
        
        QC -->|"handles"| MessageHandler["MessageHandler"]
        MessageHandler -->|"processes"| APICall["API Calls"]
    end
```

Sources: [packages/syft/src/syft/server/server.py:502-622](packages/syft/src/syft/server/server.py:502-622)

## Worker Settings

Worker settings define the configuration for workers in the pool:

```mermaid
graph TD
    subgraph "Worker Configuration"
        WS["WorkerSettings"] -->|"contains"| ID["id: UID"]
        WS -->|"contains"| Name["name: str"]
        WS -->|"contains"| Type["server_type: ServerType"]
        WS -->|"contains"| SideType["server_side_type: ServerSideType"]
        WS -->|"contains"| Key["signing_key: SyftSigningKey"]
        WS -->|"contains"| Config["db_config: DBConfig"]
    end
```

Sources: [packages/syft/src/syft/server/worker_settings.py:10-35](packages/syft/src/syft/server/worker_settings.py:10-35)

## Conclusion

The server components in PySyft form a robust, distributed architecture for privacy-preserving machine learning. The system is designed with flexibility in mind, supporting various deployment options, storage backends, and network configurations. The modular design allows for extensibility and customization to meet specific use case requirements.

For more detailed information about specific server types, please see:
- [Datasite Server](#3.1)
- [Gateway Server](#3.2)
- [Worker Pool System](#3.3)

---

# Page: Datasite Server

# Datasite Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/grid/backend/backend.dockerfile](packages/grid/backend/backend.dockerfile)
- [packages/grid/backend/grid/bootstrap.py](packages/grid/backend/grid/bootstrap.py)
- [packages/grid/backend/grid/core/config.py](packages/grid/backend/grid/core/config.py)
- [packages/grid/backend/grid/core/server.py](packages/grid/backend/grid/core/server.py)
- [packages/grid/backend/grid/start.sh](packages/grid/backend/grid/start.sh)
- [packages/grid/default.env](packages/grid/default.env)
- [packages/grid/helm/examples/dev/base.yaml](packages/grid/helm/examples/dev/base.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-secret.yaml](packages/grid/helm/syft/templates/postgres/postgres-secret.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml](packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml)
- [packages/syft/src/syft/client/datasite_client.py](packages/syft/src/syft/client/datasite_client.py)
- [packages/syft/src/syft/custom_worker/__init__.py](packages/syft/src/syft/custom_worker/__init__.py)
- [packages/syft/src/syft/orchestra.py](packages/syft/src/syft/orchestra.py)
- [packages/syft/src/syft/serde/lib_service_registry.py](packages/syft/src/syft/serde/lib_service_registry.py)
- [packages/syft/src/syft/server/server.py](packages/syft/src/syft/server/server.py)
- [packages/syft/src/syft/server/service_registry.py](packages/syft/src/syft/server/service_registry.py)
- [packages/syft/src/syft/server/uvicorn.py](packages/syft/src/syft/server/uvicorn.py)
- [packages/syft/src/syft/server/worker_settings.py](packages/syft/src/syft/server/worker_settings.py)
- [packages/syft/src/syft/service/blob_storage/remote_profile.py](packages/syft/src/syft/service/blob_storage/remote_profile.py)
- [packages/syft/src/syft/service/code/status_service.py](packages/syft/src/syft/service/code/status_service.py)
- [packages/syft/src/syft/service/code/user_code_stash.py](packages/syft/src/syft/service/code/user_code_stash.py)
- [packages/syft/src/syft/service/dataset/dataset_stash.py](packages/syft/src/syft/service/dataset/dataset_stash.py)
- [packages/syft/src/syft/service/log/log_stash.py](packages/syft/src/syft/service/log/log_stash.py)
- [packages/syft/src/syft/service/migration/migration_service.py](packages/syft/src/syft/service/migration/migration_service.py)
- [packages/syft/src/syft/service/migration/object_migration_state.py](packages/syft/src/syft/service/migration/object_migration_state.py)
- [packages/syft/src/syft/service/request/request_stash.py](packages/syft/src/syft/service/request/request_stash.py)
- [packages/syft/src/syft/service/settings/settings_stash.py](packages/syft/src/syft/service/settings/settings_stash.py)
- [packages/syft/src/syft/service/user/user_stash.py](packages/syft/src/syft/service/user/user_stash.py)
- [packages/syft/src/syft/store/db/db.py](packages/syft/src/syft/store/db/db.py)
- [packages/syft/src/syft/store/db/errors.py](packages/syft/src/syft/store/db/errors.py)
- [packages/syft/src/syft/store/db/postgres.py](packages/syft/src/syft/store/db/postgres.py)
- [packages/syft/src/syft/store/db/query.py](packages/syft/src/syft/store/db/query.py)
- [packages/syft/src/syft/store/db/schema.py](packages/syft/src/syft/store/db/schema.py)
- [packages/syft/src/syft/store/db/sqlite.py](packages/syft/src/syft/store/db/sqlite.py)
- [packages/syft/src/syft/store/db/stash.py](packages/syft/src/syft/store/db/stash.py)
- [packages/syft/tests/syft/migrations/data_migration_test.py](packages/syft/tests/syft/migrations/data_migration_test.py)
- [packages/syft/tests/syft/stores/base_stash_test.py](packages/syft/tests/syft/stores/base_stash_test.py)

</details>



The Datasite Server is a specialized server component within the PySyft framework designed to host and protect data used in privacy-preserving machine learning. It securely stores datasets and allows controlled execution of code against those datasets while enforcing privacy policies. This document covers the architecture, configuration, and core functionality of Datasite servers.

For information about connecting to a Datasite Server, see [Gateway Server](#3.2). For information about worker pools that execute code on Datasites, see [Worker Pool System](#3.3).

## Architecture Overview

The Datasite Server is one of three primary server types in the PySyft framework, alongside Gateway Servers and Enclave Servers. It plays a central role in the PySyft architecture by providing secure data storage and controlled access to that data.

```mermaid
graph TD
    subgraph "Datasite Server Architecture"
        Client(["SyftClient"]) --> |"connects to"| Server["Datasite Server"]
        
        subgraph "Core Components"
            Server --> ServerConfig["Server Configuration"]
            Server --> DB["Database\n(SQLite/PostgreSQL)"]
            Server --> BlobStorage["Blob Storage\n(OnDisk/SeaweedFS)"]
            Server --> QueueManager["Queue Manager\n(ZMQ)"]
            Server --> ServiceRegistry["Service Registry"]
        end
        
        subgraph "Services"
            ServiceRegistry --> DatasetService["Dataset Service"]
            ServiceRegistry --> UserService["User Service"]
            ServiceRegistry --> ActionService["Action Service"]
            ServiceRegistry --> CodeService["User Code Service"]
            ServiceRegistry --> RequestService["Request Service"]
            ServiceRegistry --> JobService["Job Service"]
            ServiceRegistry --> WorkerService["Worker Service"]
            ServiceRegistry --> MigrationService["Migration Service"]
            ServiceRegistry --> OtherServices["Other Services..."]
        end
        
        subgraph "Storage Layer"
            DB --> ObjectStash["Object Stashes"]
            BlobStorage --> LargeObjects["Large Binary Objects"]
        end
        
        SubprocessWorkers["Worker Processes/Threads"] --> QueueManager
    end
```

Sources:
[packages/syft/src/syft/server/server.py:194-363](packages/syft/src/syft/server/server.py:194-363)
[packages/grid/backend/grid/core/server.py:1-115](packages/grid/backend/grid/core/server.py:1-115)
[packages/syft/src/syft/server/service_registry.py:54-104](packages/syft/src/syft/server/service_registry.py:54-104)

## Initialization and Configuration

The Datasite Server can be initialized in several ways depending on the deployment scenario. The server relies on a configuration system that can be provided through environment variables, configuration files, or direct parameters during initialization.

### Server Initialization Flow

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Server as Server Class
    participant DB as Database
    participant Services as Services
    participant Queue as Queue Manager
    
    App->>Server: Create server instance
    Note over Server: Initialize with configuration
    Server->>DB: Initialize database (SQLite/PostgreSQL)
    Server->>Services: Register all services
    Server->>DB: Create tables (if needed)
    Server->>Server: Create root admin user
    Server->>Server: Initialize blob storage
    Server->>Queue: Initialize queue manager
    Server->>Server: Run post-init tasks
    Server->>App: Return initialized server
```

Sources:
[packages/syft/src/syft/server/server.py:199-349](packages/syft/src/syft/server/server.py:199-349)
[packages/grid/backend/grid/core/server.py:28-115](packages/grid/backend/grid/core/server.py:28-115)
[packages/syft/src/syft/orchestra.py:144-401](packages/syft/src/syft/orchestra.py:144-401)

### Configuration Options

The Datasite Server supports a wide range of configuration options that can be set through environment variables or passed during initialization. Key configuration options include:

| Configuration Category | Key Options | Description |
|------------------------|-------------|-------------|
| Server Identity        | `name`, `server_type`, `server_side_type` | Basic server identification |
| Database               | `db_config`, `db_url` | Database connection details |
| Blob Storage           | `blob_storage_config`, `USE_BLOB_STORAGE` | Configuration for binary data storage |
| Worker Management      | `in_memory_workers`, `thread_workers` | Configuration for worker processes/threads |
| Queue                  | `queue_port`, `n_consumers`, `create_producer` | Configuration for message queues |
| Security               | `signing_key`, `root_email`, `root_password` | Security-related settings |
| Network                | `CONTAINER_HOST`, `host`, `port` | Network configuration |
| Email                  | `smtp_*` settings | Configuration for email notifications |

Sources:
[packages/grid/default.env:1-98](packages/grid/default.env:1-98)
[packages/grid/backend/grid/core/config.py:20-165](packages/grid/backend/grid/core/config.py:20-165)
[packages/syft/src/syft/server/server.py:199-267](packages/syft/src/syft/server/server.py:199-267)

## Database System

The Datasite Server uses a database to store various types of objects. It supports both SQLite and PostgreSQL databases.

### Database Configuration

```mermaid
graph TD
    subgraph "Database Configuration"
        Config["DBConfig"]
        
        Config --> SQLiteConfig["SQLiteDBConfig"]
        Config --> PostgresConfig["PostgresDBConfig"]
        
        SQLiteConfig --> |"creates"| SQLiteDB["SQLite Database\n(file-based)"]
        PostgresConfig --> |"connects to"| PostgresDB["PostgreSQL Database\n(server-based)"]
        
        DBManager["DBManager"] --> |"uses"| Config
        DBManager --> |"manages"| Tables["Database Tables"]
        
        Tables --> UserTable["User Table"]
        Tables --> DatasetTable["Dataset Table"]
        Tables --> RequestTable["Request Table"]
        Tables --> OtherTables["Other Tables..."]
    end
```

Sources:
[packages/syft/src/syft/store/db/db.py:25-92](packages/syft/src/syft/store/db/db.py:25-92)
[packages/syft/src/syft/store/db/sqlite.py:9-68](packages/syft/src/syft/store/db/sqlite.py:9-68)
[packages/syft/src/syft/store/db/postgres.py:1-54](packages/syft/src/syft/store/db/postgres.py:1-54)
[packages/grid/backend/grid/core/server.py:38-96](packages/grid/backend/grid/core/server.py:38-96)

## Object Stash System

The Datasite Server uses a stash system to store and retrieve objects in its database. Each type of object has a corresponding stash class that handles the CRUD operations for that object type.

### Stash Architecture

```mermaid
graph TD
    subgraph "Object Stash System"
        BaseStash["ObjectStash[T]"]
        
        BaseStash --> UserStash["UserStash"]
        BaseStash --> DatasetStash["DatasetStash"]
        BaseStash --> RequestStash["RequestStash"]
        BaseStash --> LogStash["LogStash"]
        BaseStash --> MigrationStash["SyftMigrationStateStash"]
        BaseStash --> SettingsStash["SettingsStash"]
        BaseStash --> OtherStashes["Other Stashes..."]
        
        BaseStash --> |"CRUD operations"| DB[(Database)]
        
        subgraph "Key Stash Operations"
            Set["set(obj)"]
            Get["get_by_uid(uid)"]
            GetAll["get_all(filters)"]
            Update["update(obj)"]
            Delete["delete_by_uid(uid)"]
            Permissions["add_permission(permission)"]
        end
        
        BaseStash --> Set
        BaseStash --> Get
        BaseStash --> GetAll
        BaseStash --> Update
        BaseStash --> Delete
        BaseStash --> Permissions
    end
```

Sources:
[packages/syft/src/syft/store/db/stash.py:100-856](packages/syft/src/syft/store/db/stash.py:100-856)
[packages/syft/src/syft/service/dataset/dataset_stash.py:1-57](packages/syft/src/syft/service/dataset/dataset_stash.py:1-57)
[packages/syft/src/syft/service/user/user_stash.py:1-92](packages/syft/src/syft/service/user/user_stash.py:1-92)
[packages/syft/src/syft/service/request/request_stash.py:1-32](packages/syft/src/syft/service/request/request_stash.py:1-32)

## Query System

The Datasite Server includes a query system that allows for efficient retrieval of objects from the database based on various criteria.

```mermaid
graph TD
    subgraph "Query System"
        Query["Query Base Class"]
        Query --> SQLiteQuery["SQLiteQuery"]
        Query --> PostgresQuery["PostgresQuery"]
        
        Query --> |"executes"| SQLAlchemy["SQLAlchemy Queries"]
        
        subgraph "Query Operations"
            Filter["filter(field, operator, value)"]
            FilterAnd["filter_and(filters...)"]
            FilterOr["filter_or(filters...)"]
            OrderBy["order_by(field, order)"]
            Limit["limit(n)"]
            Offset["offset(n)"]
            WithPermissions["with_permissions(credentials, role)"]
        end
        
        Query --> Filter
        Query --> FilterAnd
        Query --> FilterOr
        Query --> OrderBy
        Query --> Limit
        Query --> Offset
        Query --> WithPermissions
        
        Stash["ObjectStash"] --> |"creates"| Query
    end
```

Sources:
[packages/syft/src/syft/store/db/query.py:32-416](packages/syft/src/syft/store/db/query.py:32-416)
[packages/syft/src/syft/store/db/stash.py:156-616](packages/syft/src/syft/store/db/stash.py:156-616)

## Service Registry

The Datasite Server uses a service registry to manage all the services it provides. The service registry is responsible for creating and initializing all the services based on the server's configuration.

```mermaid
graph TD
    subgraph "Service Registry"
        Registry["ServiceRegistry"]
        Server["Server"] --> |"creates"| Registry
        
        Registry --> ActionService["ActionService"]
        Registry --> UserService["UserService"]
        Registry --> DatasetService["DatasetService"]
        Registry --> RequestService["RequestService"]
        Registry --> JobService["JobService"]
        Registry --> QueueService["QueueService"]
        Registry --> WorkerService["WorkerService"]
        Registry --> MigrationService["MigrationService"]
        Registry --> UserCodeService["UserCodeService"]
        Registry --> SettingsService["SettingsService"]
        Registry --> OtherServices["Other Services..."]
        
        Registry --> |"manages"| ServicePathMap["Service Path Map"]
        Registry --> |"manages"| StashMap["Stash Map"]
        
        Client["SyftClient"] --> |"accesses via"| API["API Methods"]
        API --> |"calls methods on"| Registry
    end
```

Sources:
[packages/syft/src/syft/server/service_registry.py:54-176](packages/syft/src/syft/server/service_registry.py:54-176)
[packages/syft/src/syft/server/server.py:794-876](packages/syft/src/syft/server/server.py:794-876)

## Queue System

The Datasite Server includes a queue system that allows for asynchronous processing of tasks, such as code execution and data processing.

```mermaid
graph TD
    subgraph "Queue System"
        QueueManager["QueueManager"]
        
        QueueManager --> ZMQProducer["ZMQ Producer"]
        QueueManager --> ZMQConsumer["ZMQ Consumer"]
        
        ZMQProducer --> |"sends messages to"| Queue["Message Queue"]
        ZMQConsumer --> |"receives messages from"| Queue
        
        Queue --> APICallQueue["API Call Queue"]
        Queue --> ActionQueue["Action Queue"]
        
        APICallQueue --> |"processed by"| APICallHandler["API Call Message Handler"]
        ActionQueue --> |"processed by"| ActionHandler["Action Message Handler"]
        
        APICallHandler --> |"executes"| APIMethod["API Method"]
        ActionHandler --> |"processes"| ActionObject["Action Object"]
        
        Worker["Worker Process/Thread"] --> |"runs"| ZMQConsumer
        Server["Server"] --> |"creates"| QueueManager
        QueueStash["QueueStash"] --> |"stores queue items"| DB[(Database)]
    end
```

Sources:
[packages/syft/src/syft/server/server.py:502-586](packages/syft/src/syft/server/server.py:502-586)
[packages/grid/backend/grid/core/server.py:28-37](packages/grid/backend/grid/core/server.py:28-37)

## Blob Storage System

The Datasite Server includes a blob storage system that allows for efficient storage and retrieval of large binary objects, such as datasets and model weights.

```mermaid
graph TD
    subgraph "Blob Storage System"
        BlobStorageConfig["BlobStorageConfig"]
        
        BlobStorageConfig --> OnDiskConfig["OnDiskBlobStorageConfig"]
        BlobStorageConfig --> SeaweedFSConfig["SeaweedFSConfig"]
        
        OnDiskConfig --> |"creates"| OnDiskStorage["On-Disk\nBlob Storage"]
        SeaweedFSConfig --> |"connects to"| SeaweedFS["SeaweedFS\nBlob Storage"]
        
        OnDiskStorage --> |"stores/retrieves"| BlobFiles["Blob Files"]
        SeaweedFS --> |"stores/retrieves"| S3Objects["S3-compatible\nObjects"]
        
        BlobStorageClient["BlobStorageClient"] --> |"uses"| BlobStorageConfig
        Server["Server"] --> |"initializes"| BlobStorageClient
        
        BlobStorageEntry["BlobStorageEntry"] --> |"refers to"| BlobObject["Binary Object"]
        BlobStorageEntry --> |"stored in"| Database[(Database)]
        
        Service["BlobStorageService"] --> |"manages"| BlobStorageEntry
        Service --> |"uses"| BlobStorageClient
    end
```

Sources:
[packages/syft/src/syft/server/server.py:439-474](packages/syft/src/syft/server/server.py:439-474)
[packages/grid/backend/grid/core/server.py:62-96](packages/grid/backend/grid/core/server.py:62-96)

## Deployment and Runtime

The Datasite Server can be deployed in various ways, including as a Docker container, as part of a Kubernetes cluster, or as a Python process.

### Deployment Options

```mermaid
graph TD
    subgraph "Deployment Options"
        Deploy["Datasite Deployment"]
        
        Deploy --> DockerDeploy["Docker Container Deployment"]
        Deploy --> K8sDeploy["Kubernetes Deployment"]
        Deploy --> PythonDeploy["Python Process Deployment"]
        
        DockerDeploy --> |"uses"| Dockerfile["Docker Configuration"]
        K8sDeploy --> |"uses"| HelmChart["Helm Charts"]
        PythonDeploy --> |"uses"| Orchestra["Orchestra.launch()"]
        
        Dockerfile --> |"configures"| DockerEnv["Environment Variables"]
        HelmChart --> |"configures"| K8sResources["Kubernetes Resources"]
        Orchestra --> |"configures"| ServerArgs["Server Arguments"]
        
        DockerDeploy --> |"starts"| Server["Datasite Server"]
        K8sDeploy --> |"starts"| Server
        PythonDeploy --> |"starts"| Server
    end
```

Sources:
[packages/grid/backend/backend.dockerfile:1-93](packages/grid/backend/backend.dockerfile:1-93)
[packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml:1-84](packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml:1-84)
[packages/syft/src/syft/orchestra.py:286-312](packages/syft/src/syft/orchestra.py:286-312)

### Server Startup Process

```mermaid
sequenceDiagram
    participant Entry as Entry Point
    participant Bootstrap as Bootstrap Script
    participant Server as Datasite Server
    participant DB as Database
    participant Services as Services
    
    Entry->>Bootstrap: Run bootstrap.py
    Bootstrap->>Bootstrap: Generate/retrieve server UID and private key
    Entry->>Server: Initialize server
    Server->>DB: Initialize database connection
    Server->>Server: Register services
    Server->>DB: Create tables
    Server->>Server: Create root admin user
    Server->>Server: Initialize blob storage
    Server->>Server: Initialize queue manager
    Server->>Server: Start workers (if configured)
    Entry->>Server: Start server (Uvicorn)
    Server->>Services: Initialize all services
```

Sources:
[packages/grid/backend/grid/start.sh:1-62](packages/grid/backend/grid/start.sh:1-62)
[packages/grid/backend/grid/bootstrap.py:1-185](packages/grid/backend/grid/bootstrap.py:1-185)
[packages/syft/src/syft/server/uvicorn.py:75-307](packages/syft/src/syft/server/uvicorn.py:75-307)

## Data Migration

The Datasite Server includes a data migration system that allows for upgrading object schemas and migrating data between servers.

```mermaid
graph TD
    subgraph "Data Migration System"
        MigrationService["MigrationService"]
        
        MigrationService --> MigrationState["SyftObjectMigrationState"]
        MigrationService --> MigrationData["MigrationData"]
        
        MigrationService --> |"performs"| GetMigrationObjects["get_migration_objects()"]
        MigrationService --> |"performs"| MigrateObjects["migrate_objects()"]
        MigrationService --> |"performs"| UpdateMetadata["update_store_metadata()"]
        
        MigrationData --> |"contains"| StoreObjects["Store Objects"]
        MigrationData --> |"contains"| ActionObjects["Action Objects"]
        MigrationData --> |"contains"| BlobObjects["Blob Objects"]
        MigrationData --> |"contains"| Metadata["Store Metadata"]
        
        Client["SyftClient"] --> |"calls"| GetMigrationData["get_migration_data()"]
        Client --> |"calls"| ApplyMigrationData["apply_migration_data()"]
        
        GetMigrationData --> |"returns"| MigrationData
        ApplyMigrationData --> |"uses"| MigrationData
    end
```

Sources:
[packages/syft/src/syft/service/migration/migration_service.py:44-500](packages/syft/src/syft/service/migration/migration_service.py:44-500)
[packages/syft/src/syft/service/migration/object_migration_state.py:41-368](packages/syft/src/syft/service/migration/object_migration_state.py:41-368)
[packages/syft/tests/syft/migrations/data_migration_test.py:20-127](packages/syft/tests/syft/migrations/data_migration_test.py:20-127)

## Client Interaction

The Datasite Server provides interfaces for clients to interact with it, including dataset management, code execution, and user management.

```mermaid
graph TD
    subgraph "Client Interaction"
        Client["DatasiteClient"]
        
        Client --> |"interacts with"| APIModule["API Module"]
        APIModule --> |"calls methods on"| Services["Server Services"]
        
        Client --> |"uploads"| Dataset["Dataset"]
        Client --> |"executes"| Code["User Code"]
        Client --> |"manages"| User["User"]
        Client --> |"sends"| Request["Request"]
        
        Dataset --> |"stored in"| DatasetService["Dataset Service"]
        Code --> |"executed by"| CodeService["User Code Service"]
        User --> |"managed by"| UserService["User Service"]
        Request --> |"processed by"| RequestService["Request Service"]
        
        Client --> |"uploads to"| BlobStorage["Blob Storage"]
        Client --> |"gets data from"| Sync["Sync Service"]
        Client --> |"connects to gateway via"| Network["Network Service"]
    end
```

Sources:
[packages/syft/src/syft/client/datasite_client.py:96-370](packages/syft/src/syft/client/datasite_client.py:96-370)

## Conclusion

The Datasite Server is a crucial component of the PySyft framework, providing secure data storage and controlled access mechanisms. It integrates with other components of the framework to enable privacy-preserving machine learning workflows.

Key responsibilities of the Datasite Server include:

- Securely storing and managing datasets
- Providing controlled access to data through policies
- Executing user code in a secure environment
- Managing users and permissions
- Facilitating communication with other servers in the network
- Supporting data migration and synchronization

The modular architecture of the Datasite Server allows for flexibility in deployment and configuration, making it adaptable to various use cases and environments.

---

# Page: Gateway Server

# Gateway Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/syft/src/syft/client/enclave_client.py](packages/syft/src/syft/client/enclave_client.py)
- [packages/syft/src/syft/client/gateway_client.py](packages/syft/src/syft/client/gateway_client.py)
- [packages/syft/src/syft/client/registry.py](packages/syft/src/syft/client/registry.py)
- [packages/syft/src/syft/client/search.py](packages/syft/src/syft/client/search.py)
- [packages/syft/src/syft/server/run.py](packages/syft/src/syft/server/run.py)
- [packages/syft/src/syft/service/network/association_request.py](packages/syft/src/syft/service/network/association_request.py)
- [packages/syft/src/syft/service/network/network_service.py](packages/syft/src/syft/service/network/network_service.py)
- [packages/syft/src/syft/service/network/rathole_config_builder.py](packages/syft/src/syft/service/network/rathole_config_builder.py)
- [packages/syft/src/syft/service/network/reverse_tunnel_service.py](packages/syft/src/syft/service/network/reverse_tunnel_service.py)
- [packages/syft/src/syft/service/network/routes.py](packages/syft/src/syft/service/network/routes.py)
- [packages/syft/src/syft/service/network/utils.py](packages/syft/src/syft/service/network/utils.py)
- [packages/syft/src/syft/util/util.py](packages/syft/src/syft/util/util.py)
- [packages/syft/tests/syft/client_test.py](packages/syft/tests/syft/client_test.py)
- [packages/syft/tests/syft/project/project_test.py](packages/syft/tests/syft/project/project_test.py)
- [tests/integration/local/__init__.py](tests/integration/local/__init__.py)
- [tests/integration/local/conftest.py](tests/integration/local/conftest.py)
- [tests/integration/local/enclave_local_test.py](tests/integration/local/enclave_local_test.py)
- [tests/integration/local/gateway_local_test.py](tests/integration/local/gateway_local_test.py)
- [tests/integration/local/syft_worker_deletion_test.py](tests/integration/local/syft_worker_deletion_test.py)
- [tests/integration/network/gateway_test.py](tests/integration/network/gateway_test.py)
- [tests/integration/orchestra/orchestra_test.py](tests/integration/orchestra/orchestra_test.py)

</details>



The Gateway Server is a specialized server type in PySyft that facilitates connections between different network participants. It acts as a central hub that enables communication between Datasite Servers and Enclave Servers, allowing them to discover and communicate with each other without requiring direct connections. For information about other server types, see [Datasite Server](#3.1) and [Worker Pool System](#3.3).

## 1. Gateway Server Overview

A Gateway Server serves as a connection broker in the PySyft architecture, enabling:

1. Discovery of available Datasites and Enclaves
2. Secure credential exchange between servers
3. Network health monitoring and status tracking
4. Route management for connections between servers
5. Proxy functionality to access servers across network boundaries

```mermaid
graph TD
    subgraph "Client Side"
        Client["SyftClient"] --> GatewayClient["GatewayClient"]
    end

    subgraph "Server Side"
        GW["Gateway Server"] 
        DS["Datasite Server"]
        ES["Enclave Server"]
        
        GW --- DS
        GW --- ES
    end

    subgraph "Core Services"
        NS["NetworkService"]
        RTS["ReverseTunnelService"]
        PEERSC["Peer Health Checking"]
    end

    GatewayClient --> GW
    GW --> NS
    GW --> RTS
    GW --> PEERSC
```

Sources:
- [packages/syft/src/syft/service/network/network_service.py:138-146](packages/syft/src/syft/service/network/network_service.py:138-146)
- [packages/syft/src/syft/client/gateway_client.py:20-22](packages/syft/src/syft/client/gateway_client.py:20-22)

## 2. Architecture and Components

The Gateway Server primarily operates through the `NetworkService` which manages peer connections, routes, and communication between servers.

```mermaid
classDiagram
    class NetworkService {
        +stash: NetworkStash
        +rtunnel_service: ReverseTunnelService
        +exchange_credentials_with()
        +add_peer()
        +ping()
        +check_peer_association()
        +get_all_peers()
        +get_peer_by_name()
        +get_peers_by_type()
        +update_peer()
        +delete_peer_by_id()
        +add_route()
        +delete_route()
        +update_route_priority()
    }

    class ServerPeer {
        +id: UID
        +name: str
        +verify_key: SyftVerifyKey
        +server_type: ServerType
        +server_routes: list[ServerRoute]
        +pinged_timestamp: DateTime
        +ping_status: ServerPeerConnectionStatus
        +update_routes()
        +update_route()
        +delete_route()
        +pick_highest_priority_route()
        +client_with_context()
    }

    class ServerRoute {
        +client_with_context()
        +validate_with_context()
    }

    class HTTPServerRoute {
        +host_or_ip: str
        +protocol: str
        +port: int
        +priority: int
        +rtunnel_token: str
    }

    class PythonServerRoute {
        +worker_settings: WorkerSettings
        +priority: int
    }

    class NetworkStash {
        +get_by_name()
        +create_or_update_peer()
        +get_by_verify_key()
        +get_by_server_type()
    }

    class PeerHealthCheckTask {
        +repeat_time: int
        +peer_route_heathcheck()
        +run()
        +stop()
    }

    class ReverseTunnelService {
        +set_client_config()
        +set_server_config()
        +clear_client_config()
        +clear_server_config()
    }

    NetworkService --> NetworkStash
    NetworkService --> ReverseTunnelService
    NetworkStash "1" -- "*" ServerPeer
    ServerPeer "1" -- "*" ServerRoute
    ServerRoute <|-- HTTPServerRoute
    ServerRoute <|-- PythonServerRoute
    NetworkService --> PeerHealthCheckTask
```

Sources:
- [packages/syft/src/syft/service/network/network_service.py:138-146](packages/syft/src/syft/service/network/network_service.py:138-146)
- [packages/syft/src/syft/service/network/routes.py:34-78](packages/syft/src/syft/service/network/routes.py:34-78)
- [packages/syft/src/syft/service/network/utils.py:20-128](packages/syft/src/syft/service/network/utils.py:20-128)

## 3. Peer Connection Process

The Gateway Server facilitates connections between peers using a credential exchange process. This allows servers to establish trusted connections with each other.

```mermaid
sequenceDiagram
    participant DS as Datasite Server
    participant GW as Gateway Server
    
    DS->>GW: exchange_credentials_with(self_route, remote_route)
    Note over DS,GW: Server sends its own route and credentials
    GW->>DS: check_peer_association(peer_id)
    
    alt Peer Exists
        GW->>DS: Update peer information
        DS->>GW: SyftSuccess
    else New Peer
        Note over GW: Create association request
        GW->>DS: add_peer(challenge, peer, route)
        
        alt Auto Approval Enabled
            DS->>GW: Apply request automatically
            GW->>DS: SyftSuccess
        else Manual Approval
            DS->>GW: Return request object
        end
    end
    
    Note over DS,GW: After approval, peers are connected
    
    DS->>GW: ping(challenge)
    GW->>DS: Return signed challenge
```

Sources:
- [packages/syft/src/syft/service/network/network_service.py:147-245](packages/syft/src/syft/service/network/network_service.py:147-245)
- [packages/syft/src/syft/service/network/association_request.py:17-114](packages/syft/src/syft/service/network/association_request.py:17-114)
- [tests/integration/network/gateway_test.py:90-127](tests/integration/network/gateway_test.py:90-127)

### 3.1 Peer Association States

When a server attempts to establish a connection with a Gateway, the peer association can be in one of three states:

1. **PEER_ASSOCIATED**: The peer is fully connected and registered
2. **PEER_ASSOCIATION_PENDING**: A connection request has been submitted but not yet approved
3. **PEER_NOT_FOUND**: No connection has been established or requested

These states are managed by the `check_peer_association` method which allows servers to verify their connection status.

Sources:
- [packages/syft/src/syft/service/network/network_service.py:67-71](packages/syft/src/syft/service/network/network_service.py:67-71)
- [packages/syft/src/syft/service/network/network_service.py:350-371](packages/syft/src/syft/service/network/network_service.py:350-371)

## 4. Route Management

Gateway Server manages routes that define how to connect to different servers. Each route has a priority that determines preference when multiple routes are available.

### 4.1 Route Types

PySyft supports two main types of routes:

| Route Type | Description | Use Case |
|------------|-------------|----------|
| `HTTPServerRoute` | Connects via HTTP protocol | Remote connections over network |
| `PythonServerRoute` | Direct Python object connection | Same-process or local connections |

```mermaid
graph TD
    subgraph "Route System"
        ServerRoute["ServerRoute<br/>(Abstract Base)"]
        HTTPRoute["HTTPServerRoute"]
        PythonRoute["PythonServerRoute"]
        
        ServerRoute --> HTTPRoute
        ServerRoute --> PythonRoute
        
        HTTPRoute --> |"host_or_ip<br/>protocol<br/>port"| Connection["HTTP Connection"]
        PythonRoute --> |"worker_settings"| DirectConnection["Python Connection"]
    end
    
    subgraph "Route Usage"
        Peer["ServerPeer"]
        Peer --> |"has multiple"| Routes["server_routes[]"]
        Routes --> |"sorted by"| Priority["priority"]
        Routes --> |"pick_highest_priority_route()"| BestRoute["Highest Priority Route"]
    end
```

Sources:
- [packages/syft/src/syft/service/network/routes.py:34-78](packages/syft/src/syft/service/network/routes.py:34-78)
- [packages/syft/src/syft/service/network/routes.py:80-110](packages/syft/src/syft/service/network/routes.py:80-110)
- [packages/syft/src/syft/service/network/routes.py:112-159](packages/syft/src/syft/service/network/routes.py:112-159)
- [tests/integration/network/gateway_test.py:356-434](tests/integration/network/gateway_test.py:356-434)

### 4.2 Route Operations

The Gateway Server provides several operations for managing routes:

1. **Add Route**: Add a new connection route to a peer
2. **Delete Route**: Remove a route from a peer
3. **Update Route Priority**: Change the priority of an existing route

These operations can be performed locally or remotely (on the peer's side) using the `add_route`, `delete_route`, and `update_route_priority` methods or their `*_on_peer` counterparts.

Sources:
- [packages/syft/src/syft/service/network/network_service.py:492-804](packages/syft/src/syft/service/network/network_service.py:492-804)
- [tests/integration/network/gateway_test.py:356-434](tests/integration/network/gateway_test.py:356-434)
- [tests/integration/network/gateway_test.py:436-488](tests/integration/network/gateway_test.py:436-488)
- [tests/integration/network/gateway_test.py:490-633](tests/integration/network/gateway_test.py:490-633)

## 5. Peer Health Monitoring

Gateway Server includes a health checking mechanism to monitor the status of connected peers. This is implemented through the `PeerHealthCheckTask` which runs periodically in the background.

```mermaid
sequenceDiagram
    participant GW as Gateway Server
    participant PH as PeerHealthCheckTask
    participant P as Peer
    participant NS as NetworkService
    
    GW->>PH: Start health check task
    
    loop Every repeat_time seconds
        PH->>NS: Get all peers
        NS->>PH: Return all peers list
        
        loop For each peer
            PH->>P: Create client connection
            
            alt Connection successful
                PH->>P: check_peer_association(peer_id)
                P->>PH: Return association status
                PH->>PH: Set ping_status = ACTIVE/INACTIVE
            else Connection failed
                PH->>PH: Set ping_status = TIMEOUT
            end
            
            PH->>NS: Update peer status
        end
    end
```

The health check process updates each peer's status to one of:
- **ACTIVE**: Peer is reachable and associated
- **INACTIVE**: Peer is reachable but not associated
- **TIMEOUT**: Peer is unreachable

Sources:
- [packages/syft/src/syft/service/network/utils.py:20-128](packages/syft/src/syft/service/network/utils.py:20-128)
- [tests/integration/network/gateway_test.py:128-227](tests/integration/network/gateway_test.py:128-227)

## 6. Reverse Tunneling

Gateway Server supports reverse tunneling, which allows servers behind firewalls or NATs to connect to the network. This is implemented through the `ReverseTunnelService`.

```mermaid
graph TD
    subgraph "Reverse Tunnel System"
        RTS["ReverseTunnelService"]
        RCB["RatholeConfigBuilder"]
        
        RTS --> RCB
        RCB --> ServerConfig["set_server_config()"]
        RCB --> ClientConfig["set_client_config()"]
    end
    
    subgraph "Route Exchange"
        Exchange["exchange_credentials_with()"]
        Route["ServerRoute with rtunnel_token"]
        
        Exchange --> |"if reverse_tunnel=true"| Route
        Route --> RTS
    end
```

When reverse tunneling is enabled, a special route with an `rtunnel_token` is created during the credential exchange process. The `ReverseTunnelService` uses this token to set up the necessary configuration for the tunnel.

Sources:
- [packages/syft/src/syft/service/network/network_service.py:429-457](packages/syft/src/syft/service/network/network_service.py:429-457)
- [packages/syft/src/syft/service/network/reverse_tunnel_service.py:1-49](packages/syft/src/syft/service/network/reverse_tunnel_service.py:1-49)
- [packages/syft/src/syft/service/network/rathole_config_builder.py:1-329](packages/syft/src/syft/service/network/rathole_config_builder.py:1-329)

## 7. Gateway Client

The `GatewayClient` class provides a client-side interface for interacting with a Gateway Server. It extends the base `SyftClient` with gateway-specific functionality.

```mermaid
classDiagram
    class SyftClient {
        +connection: ServerConnection
        +credentials: SyftSigningKey
        +id: UID
        +name: str
        +login()
        +exchange_route()
    }
    
    class GatewayClient {
        +proxy_to(peer)
        +proxy_client_for(name, email, password)
        +peers: ProxyClient
        +datasites: ProxyClient
        +enclaves: ProxyClient
    }
    
    class ProxyClient {
        +routing_client: GatewayClient
        +server_type: ServerType
        +retrieve_servers()
    }
    
    SyftClient <|-- GatewayClient
    GatewayClient --> ProxyClient
```

The `GatewayClient` provides several key capabilities:
1. **Proxy access**: Access to connected servers through proxy connections
2. **Server listing**: Lists of available datasites and enclaves
3. **Client creation**: Creation of client objects for connected servers

Sources:
- [packages/syft/src/syft/client/gateway_client.py:20-151](packages/syft/src/syft/client/gateway_client.py:20-151)
- [packages/syft/src/syft/client/gateway_client.py:153-191](packages/syft/src/syft/client/gateway_client.py:153-191)
- [tests/integration/local/gateway_local_test.py:131-176](tests/integration/local/gateway_local_test.py:131-176)

## 8. Network Registry

PySyft includes a `NetworkRegistry` that maintains a list of available Gateway Servers. This registry can be accessed through the `sy.gateways` global variable.

```mermaid
graph TD
    subgraph "Network Registry System"
        NR["NetworkRegistry"]
        AC["all_networks"]
        OC["online_networks"]
        
        NR --> AC
        NR --> OC
        NR --> |"sy.gateways[index]"| GC["GatewayClient"]
    end
    
    subgraph "Registry Sources"
        ENV["NETWORK_REGISTRY_JSON"]
        URL["NETWORK_REGISTRY_URL"]
        
        ENV --> NR
        URL --> NR
    end
```

The registry can be configured through:
1. An environment variable (`NETWORK_REGISTRY_JSON`)
2. A URL containing gateway information (`NETWORK_REGISTRY_URL`)

Sources:
- [packages/syft/src/syft/client/registry.py:37-187](packages/syft/src/syft/client/registry.py:37-187)
- [tests/integration/network/gateway_test.py:32-61](tests/integration/network/gateway_test.py:32-61)
- [tests/integration/local/gateway_local_test.py:104-145](tests/integration/local/gateway_local_test.py:104-145)

## 9. Common Use Cases

### 9.1 Connecting a Datasite to a Gateway

One of the most common use cases is connecting a Datasite Server to a Gateway, which enables the Datasite to be discoverable by clients connecting to the Gateway.

```mermaid
sequenceDiagram
    participant DC as Datasite Client
    participant DS as Datasite Server
    participant GC as Gateway Client
    participant GS as Gateway Server
    
    DC->>GC: connect_to_gateway(gateway_client)
    GC->>DC: exchange_credentials_with(self_route, remote_route)
    
    alt Auto-approval Enabled
        GC->>DC: add_peer(peer)
        DC->>GC: SyftSuccess
    else Manual Approval Required
        GC->>DC: add_peer(peer)
        DC->>GC: Return Request
        Note over DC,GC: Admin must approve request
        GC->>DC: request.approve()
        DC->>GC: SyftSuccess
    end
    
    Note over DC,GC: Peers now associated
    
    GC->>DC: Health check ping
    DC->>GC: ServerPeerConnectionStatus.ACTIVE
```

Sources:
- [tests/integration/network/gateway_test.py:90-127](tests/integration/network/gateway_test.py:90-127)
- [tests/integration/local/gateway_local_test.py:177-250](tests/integration/local/gateway_local_test.py:177-250)

### 9.2 Accessing a Datasite Through a Gateway

Once a Datasite is connected to a Gateway, clients can access the Datasite through the Gateway using proxy connections.

```mermaid
sequenceDiagram
    participant C as Client
    participant GC as Gateway Client
    participant GS as Gateway Server
    participant DS as Datasite Server
    
    C->>GC: login(gateway)
    C->>GC: datasites
    GC->>C: List of available datasites
    
    C->>GC: proxy_client_for(datasite_name)
    GC->>C: Proxy Datasite Client
    
    C->>DS: Request via proxy client
    DS->>C: Response via Gateway Server
```

In this flow, the client obtains a proxy client from the Gateway that points to the Datasite. All requests to the Datasite are then routed through the Gateway.

Sources:
- [packages/syft/src/syft/client/gateway_client.py:24-63](packages/syft/src/syft/client/gateway_client.py:24-63)
- [tests/integration/network/gateway_test.py:232-309](tests/integration/network/gateway_test.py:232-309)

## 10. Summary

The Gateway Server plays a crucial role in the PySyft architecture by:

1. Enabling discovery of and communication between Datasite and Enclave servers
2. Managing secure peer connections with route prioritization
3. Monitoring the health of connected peers
4. Providing access to servers across network boundaries
5. Supporting reverse tunneling for servers behind firewalls or NATs

Its central position in the network makes it essential for federated learning scenarios where multiple data owners need to collaborate while maintaining data privacy and security.

---

# Page: Worker Pool System

# Worker Pool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/api/0.8/11-container-images-k8s.ipynb](notebooks/api/0.8/11-container-images-k8s.ipynb)
- [packages/grid/backend/grid/api/new/new.py](packages/grid/backend/grid/api/new/new.py)
- [packages/syft/src/syft/custom_worker/builder.py](packages/syft/src/syft/custom_worker/builder.py)
- [packages/syft/src/syft/custom_worker/builder_docker.py](packages/syft/src/syft/custom_worker/builder_docker.py)
- [packages/syft/src/syft/custom_worker/builder_k8s.py](packages/syft/src/syft/custom_worker/builder_k8s.py)
- [packages/syft/src/syft/custom_worker/builder_types.py](packages/syft/src/syft/custom_worker/builder_types.py)
- [packages/syft/src/syft/custom_worker/config.py](packages/syft/src/syft/custom_worker/config.py)
- [packages/syft/src/syft/custom_worker/k8s.py](packages/syft/src/syft/custom_worker/k8s.py)
- [packages/syft/src/syft/custom_worker/runner_k8s.py](packages/syft/src/syft/custom_worker/runner_k8s.py)
- [packages/syft/src/syft/custom_worker/utils.py](packages/syft/src/syft/custom_worker/utils.py)
- [packages/syft/src/syft/service/worker/image_identifier.py](packages/syft/src/syft/service/worker/image_identifier.py)
- [packages/syft/src/syft/service/worker/image_registry.py](packages/syft/src/syft/service/worker/image_registry.py)
- [packages/syft/src/syft/service/worker/image_registry_service.py](packages/syft/src/syft/service/worker/image_registry_service.py)
- [packages/syft/src/syft/service/worker/image_registry_stash.py](packages/syft/src/syft/service/worker/image_registry_stash.py)
- [packages/syft/src/syft/service/worker/utils.py](packages/syft/src/syft/service/worker/utils.py)
- [packages/syft/src/syft/service/worker/worker.py](packages/syft/src/syft/service/worker/worker.py)
- [packages/syft/src/syft/service/worker/worker_image.py](packages/syft/src/syft/service/worker/worker_image.py)
- [packages/syft/src/syft/service/worker/worker_image_service.py](packages/syft/src/syft/service/worker/worker_image_service.py)
- [packages/syft/src/syft/service/worker/worker_image_stash.py](packages/syft/src/syft/service/worker/worker_image_stash.py)
- [packages/syft/src/syft/service/worker/worker_pool.py](packages/syft/src/syft/service/worker/worker_pool.py)
- [packages/syft/src/syft/service/worker/worker_pool_service.py](packages/syft/src/syft/service/worker/worker_pool_service.py)
- [packages/syft/src/syft/service/worker/worker_pool_stash.py](packages/syft/src/syft/service/worker/worker_pool_stash.py)
- [packages/syft/src/syft/service/worker/worker_service.py](packages/syft/src/syft/service/worker/worker_service.py)
- [packages/syft/src/syft/service/worker/worker_stash.py](packages/syft/src/syft/service/worker/worker_stash.py)
- [packages/syft/tests/syft/code_verification_test.py](packages/syft/tests/syft/code_verification_test.py)
- [packages/syft/tests/syft/custom_worker/config_test.py](packages/syft/tests/syft/custom_worker/config_test.py)
- [packages/syft/tests/syft/lineage_id_test.py](packages/syft/tests/syft/lineage_id_test.py)
- [packages/syft/tests/syft/worker_image/image_identifier_test.py](packages/syft/tests/syft/worker_image/image_identifier_test.py)
- [packages/syft/tests/syft/worker_pool/worker_pool_service_test.py](packages/syft/tests/syft/worker_pool/worker_pool_service_test.py)
- [packages/syft/tests/syft/worker_pool/worker_test.py](packages/syft/tests/syft/worker_pool/worker_test.py)
- [tests/integration/container_workload/pool_image_test.py](tests/integration/container_workload/pool_image_test.py)

</details>



The Worker Pool System in PySyft provides an abstraction for managing containerized execution environments that run user code in a secure and isolated manner. It enables the creation, scaling, and management of pools of worker containers that execute computation tasks on private data, ensuring that the execution environment is properly configured and the data remains protected.

## Core Concepts

The Worker Pool System consists of several interconnected components:

```mermaid
graph TD
    subgraph "Worker Pool Management"
        WPS["SyftWorkerPoolService"]
        WP["WorkerPool"]
        SW["SyftWorker"]
        WI["SyftWorkerImage"]
        SC["SyftWorkerConfig"]
    end

    subgraph "Orchestration Backends"
        Docker["Docker Orchestration"]
        K8s["Kubernetes Orchestration"]
        InMem["In-Memory Threads"]
    end

    subgraph "Image Management"
        IR["Image Registry"]
        WIS["WorkerImageService"]
        Builder["Custom Worker Builder"]
    end

    WPS --> WP
    WP --> SW
    SW --> WI
    WI --> SC
    
    WPS --> Docker
    WPS --> K8s
    WPS --> InMem
    
    WPS --> WIS
    WIS --> WI
    WIS --> IR
    WIS --> Builder
```

Sources: 
- [packages/syft/src/syft/service/worker/worker_pool_service.py:53-772]()
- [packages/syft/src/syft/service/worker/worker_pool.py:155-258]()
- [packages/syft/src/syft/service/worker/worker_image.py:49-97]()

### Key Components

1. **WorkerPool**: A collection of workers sharing the same image and configuration, enabling parallel execution of tasks.
2. **SyftWorker**: Individual worker instance that executes user code in an isolated environment.
3. **SyftWorkerImage**: Container image containing the execution environment with required dependencies.
4. **WorkerConfig**: Configuration for building worker images (either DockerWorkerConfig or PrebuiltWorkerConfig).
5. **SyftWorkerPoolService**: Service that manages the lifecycle of worker pools and workers.

Sources:
- [packages/syft/src/syft/service/worker/worker_pool.py:155-258]()
- [packages/syft/src/syft/service/worker/worker_pool.py:82-153]()
- [packages/syft/src/syft/custom_worker/config.py:83-198]()

## Worker Pool Lifecycle

```mermaid
stateDiagram-v2
    [*] --> "Image Creation"
    "Image Creation" --> "Image Building"
    "Image Building" --> "Pool Creation"
    "Pool Creation" --> "Pool Scaling" 
    "Pool Scaling" --> "Pool Scaling" : Scale Up/Down
    "Pool Scaling" --> "Worker Execution"
    "Worker Execution" --> "Pool Deletion"
    "Pool Deletion" --> [*]
```

Sources:
- [packages/syft/src/syft/service/worker/worker_pool_service.py:82-153]()
- [packages/syft/src/syft/service/worker/worker_pool_service.py:340-402]()
- [packages/syft/src/syft/service/worker/worker_pool_service.py:576-594]()

## Worker Pool Creation

There are two main methods for creating worker pools:

1. **Direct pool creation** (by data owners)
2. **Request-based pool creation** (by data scientists)

### Direct Pool Creation

```mermaid
sequenceDiagram
    participant DO as "Data Owner"
    participant WPS as "WorkerPoolService"
    participant WIS as "WorkerImageService"
    participant Orch as "Orchestration Backend"
    
    DO->>WIS: submit(worker_config)
    WIS-->>DO: SyftWorkerImage
    DO->>WIS: build(image_uid, tag)
    WIS->>Orch: Build image
    Orch-->>WIS: Image build result
    WIS-->>DO: SyftSuccess
    DO->>WPS: launch(pool_name, image_uid, num_workers)
    WPS->>Orch: Create containers/pods
    Orch-->>WPS: ContainerSpawnStatus list
    WPS-->>DO: Worker pool
```

Sources:
- [packages/syft/src/syft/service/worker/worker_pool_service.py:82-153]()
- [packages/syft/src/syft/service/worker/worker_image_service.py:40-105]()
- [packages/syft/src/syft/service/worker/utils.py:521-574]()

### Request-based Pool Creation

```mermaid
sequenceDiagram
    participant DS as "Data Scientist"
    participant DO as "Data Owner"
    participant WPS as "WorkerPoolService"
    participant RS as "RequestService"
    
    DS->>WPS: create_image_and_pool_request(config, pool_name, num_workers)
    WPS->>RS: Submit request
    RS-->>DS: Request object
    DO->>RS: View request
    DO->>RS: Approve request
    RS->>WPS: Execute changes
    WPS-->>DO: SyftSuccess
    WPS-->>DS: Worker pool available
```

Sources:
- [packages/syft/src/syft/service/worker/worker_pool_service.py:160-197]()
- [packages/syft/src/syft/service/worker/worker_pool_service.py:222-319]()
- [tests/syft/worker_pool/worker_pool_service_test.py:41-65]()

## Worker Images

Worker images provide the execution environment for workers. There are two types:

1. **PrebuiltWorkerConfig**: Uses an existing Docker image
2. **DockerWorkerConfig**: Builds a custom image from a Dockerfile

```mermaid
graph TD
    subgraph "Worker Image Types"
        WC["WorkerConfig"]
        PWC["PrebuiltWorkerConfig"]
        DWC["DockerWorkerConfig"]
        WC --> PWC
        WC --> DWC
    end
    
    subgraph "Worker Image Management"
        WI["SyftWorkerImage"]
        Build["build(image_uid, tag)"]
        Push["push(image_uid)"]
    end
    
    PWC --> WI
    DWC --> WI
    WI --> Build
    Build --> Push
```

Sources:
- [packages/syft/src/syft/custom_worker/config.py:83-198]()
- [packages/syft/src/syft/service/worker/worker_image.py:49-97]()
- [packages/syft/src/syft/service/worker/worker_image_service.py:40-105]()

## Worker Pool Operations

### Scaling Worker Pools

The worker pool system supports dynamic scaling, allowing pools to grow or shrink based on workload requirements.

```mermaid
graph LR
    subgraph "Scale Up"
        SU["scale(number)"] --> AddW["add_workers(number)"]
        AddW --> CW["create_workers_in_pool()"]
    end
    
    subgraph "Scale Down"
        SD["scale(number)"] --> ScaleKube["scale_kubernetes_pool()"]
        SD --> RemoveW["Remove workers"]
        RemoveW --> UpdatePool["Update worker_pool"]
    end
```

Sources:
- [packages/syft/src/syft/service/worker/worker_pool_service.py:340-402]()
- [packages/syft/src/syft/service/worker/worker_pool_service.py:410-489]()

### Worker Status Monitoring

Workers have health and status information that is regularly monitored and updated.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> PENDING
    PENDING --> RUNNING
    RUNNING --> STOPPED
    RUNNING --> RESTARTED
    RESTARTED --> RUNNING
    STOPPED --> RUNNING
    RUNNING --> [*]
    
    state "Worker Health" as Health {
        [*] --> HEALTHY
        HEALTHY --> UNHEALTHY
        UNHEALTHY --> HEALTHY
    }
```

Sources:
- [packages/syft/src/syft/service/worker/worker_pool.py:30-46]()
- [packages/syft/src/syft/service/worker/worker_service.py:77-102]()
- [packages/syft/src/syft/service/worker/worker_service.py:212-259]()

## Orchestration Backends

The Worker Pool System supports multiple execution backends:

### 1. Docker Orchestration

Uses Docker containers to run workers on the same host as the PySyft server.

```mermaid
graph TD
    WPS["SyftWorkerPoolService"] --> RunContainers["run_containers()"]
    RunContainers --> DetectOrch["get_orchestration_type()"]
    DetectOrch --> RunDocker["run_container_using_docker()"]
    RunDocker --> DC["Docker Client"]
    DC --> ContainerCreate["container.run()"]
```

Sources:
- [packages/syft/src/syft/service/worker/utils.py:521-574]()
- [packages/syft/src/syft/service/worker/utils.py:128-235]()

### 2. Kubernetes Orchestration

Uses Kubernetes pods to run workers in a cluster.

```mermaid
graph TD
    WPS["SyftWorkerPoolService"] --> RunContainers["run_containers()"]
    RunContainers --> DetectOrch["get_orchestration_type()"]
    DetectOrch --> RunK8s["run_workers_in_kubernetes()"]
    RunK8s --> CreatePool["create_kubernetes_pool()"]
    CreatePool --> KR["KubernetesRunner"]
    KR --> CreateSS["_create_stateful_set()"]
```

Sources:
- [packages/syft/src/syft/service/worker/utils.py:417-489]()
- [packages/syft/src/syft/custom_worker/runner_k8s.py:20-263]()

### 3. In-Memory Workers

Uses Python threads within the PySyft server process for development or testing.

```mermaid
graph TD
    WPS["SyftWorkerPoolService"] --> CreateW["_create_workers_in_pool()"]
    CreateW --> CheckInMem["start_workers_in_memory?"]
    CheckInMem -->|Yes| RunThreads["run_workers_in_threads()"]
    RunThreads --> AddConsumer["add_consumer_for_service()"]
```

Sources:
- [packages/syft/src/syft/service/worker/utils.py:242-284]()
- [packages/syft/src/syft/service/worker/worker_pool_service.py:697-766]()

## Worker Execution Process

When a job is submitted to a worker pool, it follows this execution flow:

```mermaid
sequenceDiagram
    participant Client
    participant Code as CodeService
    participant Job as JobService
    participant Queue as QueueService
    participant WP as WorkerPool
    participant Worker as SyftWorker
    
    Client->>Code: Submit code with worker_pool_name
    Code->>Job: Create Job
    Job->>Queue: Enqueue Job
    Queue->>WP: Get available worker
    WP->>Worker: Assign Job
    Worker->>Worker: Execute Job
    Worker->>Queue: Return results
    Queue->>Job: Update Job status
    Job->>Client: Return results
```

Sources:
- [tests/integration/container_workload/pool_image_test.py:200-328]()
- [packages/syft/src/syft/service/worker/worker_pool.py:110-132]()

## Worker Pool Management API

The Worker Pool System provides a comprehensive API for managing worker pools:

| Method | Description | Parameters | Role Required |
|--------|-------------|------------|--------------|
| `launch` | Creates a new worker pool | pool_name, image_uid, num_workers | DATA_OWNER |
| `create_pool_request` | Requests creation of a worker pool | pool_name, num_workers, image_uid | DATA_SCIENTIST |
| `create_image_and_pool_request` | Requests image creation and pool creation | pool_name, num_workers, config | DATA_SCIENTIST |
| `get_all` | Lists all worker pools | - | DATA_SCIENTIST |
| `add_workers` | Adds workers to an existing pool | number, pool_id/pool_name | DATA_OWNER |
| `scale` | Scales a pool to a specific number of workers | number, pool_id/pool_name | DATA_OWNER |
| `delete` | Deletes a worker pool | pool_id/pool_name | DATA_OWNER |
| `purge_workers` | Removes all workers from a pool | pool_id/pool_name | DATA_OWNER |

Sources:
- [packages/syft/src/syft/service/worker/worker_pool_service.py:77-594]()

## Deployment Considerations

When deploying the Worker Pool System, consider the following:

1. **Docker Environment**: Ensure Docker is properly configured if using Docker orchestration
2. **Kubernetes Setup**: For K8s orchestration, ensure proper RBAC permissions and NetworkPolicies
3. **Image Registry**: Configure image registries for storing built images
4. **Resource Requirements**: Allocate sufficient CPU/memory for worker containers
5. **Security**: Consider network isolation between workers and data sources

Sources:
- [packages/syft/src/syft/service/worker/utils.py:417-685]()
- [packages/syft/src/syft/custom_worker/runner_k8s.py:20-263]()
- [notebooks/api/0.8/11-container-images-k8s.ipynb]()

## Integration with PySyft Code Execution

Workers are integrated with the PySyft code execution system using the `worker_pool_name` parameter:

```python
@sy.syft_function(
    input_policy=sy.ExactMatch(x=data_pointer),
    output_policy=sy.SingleExecutionExactOutput(),
    worker_pool_name="custom-pool"
)
def custom_worker_func(x):
    return {"y": x + 1}
```

This directs the function to execute on a specific worker pool, ensuring the required dependencies are available.

Sources:
- [tests/integration/container_workload/pool_image_test.py:288-294]()
- [notebooks/api/0.8/11-container-images-k8s.ipynb:754-764]()

## Error Handling and Recovery

The Worker Pool System handles various error conditions:

1. **Container Failures**: Monitors container health and status
2. **Job Failures**: Tracks job execution status and errors
3. **Image Build Failures**: Reports detailed build logs for troubleshooting
4. **Scaling Issues**: Provides detailed error messages for scaling operations

Sources:
- [packages/syft/src/syft/service/worker/worker_service.py:212-259]()
- [packages/syft/src/syft/service/worker/worker_pool_service.py:602-674]()

## Conclusion

The Worker Pool System provides a flexible and secure execution environment for running user code on private data. By supporting multiple orchestration backends and image configurations, it enables deployment across a wide range of environments, from development to production. The request-based workflow ensures proper access control, allowing data scientists to request resources while data owners maintain control over the execution environment.

---

# Page: User Management

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/notification/email_templates.py](packages/syft/src/syft/service/notification/email_templates.py)
- [packages/syft/src/syft/service/notification/notification_service.py](packages/syft/src/syft/service/notification/notification_service.py)
- [packages/syft/src/syft/service/notification/notification_stash.py](packages/syft/src/syft/service/notification/notification_stash.py)
- [packages/syft/src/syft/service/notification/notifications.py](packages/syft/src/syft/service/notification/notifications.py)
- [packages/syft/src/syft/service/notifier/notifier.py](packages/syft/src/syft/service/notifier/notifier.py)
- [packages/syft/src/syft/service/notifier/notifier_service.py](packages/syft/src/syft/service/notifier/notifier_service.py)
- [packages/syft/src/syft/service/notifier/notifier_stash.py](packages/syft/src/syft/service/notifier/notifier_stash.py)
- [packages/syft/src/syft/service/notifier/smtp_client.py](packages/syft/src/syft/service/notifier/smtp_client.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/service/settings/settings.py](packages/syft/src/syft/service/settings/settings.py)
- [packages/syft/src/syft/service/settings/settings_service.py](packages/syft/src/syft/service/settings/settings_service.py)
- [packages/syft/src/syft/service/user/user.py](packages/syft/src/syft/service/user/user.py)
- [packages/syft/src/syft/service/user/user_service.py](packages/syft/src/syft/service/user/user_service.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/syft/api_test.py](packages/syft/tests/syft/api_test.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/notifications/fixtures.py](packages/syft/tests/syft/notifications/fixtures.py)
- [packages/syft/tests/syft/notifications/notification_serde_test.py](packages/syft/tests/syft/notifications/notification_serde_test.py)
- [packages/syft/tests/syft/notifications/notification_service_test.py](packages/syft/tests/syft/notifications/notification_service_test.py)
- [packages/syft/tests/syft/notifications/notification_stash_test.py](packages/syft/tests/syft/notifications/notification_stash_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/settings/fixtures.py](packages/syft/tests/syft/settings/fixtures.py)
- [packages/syft/tests/syft/settings/settings_service_test.py](packages/syft/tests/syft/settings/settings_service_test.py)
- [packages/syft/tests/syft/settings/settings_stash_test.py](packages/syft/tests/syft/settings/settings_stash_test.py)
- [packages/syft/tests/syft/transforms/transform_methods_test.py](packages/syft/tests/syft/transforms/transform_methods_test.py)
- [packages/syft/tests/syft/users/fixtures.py](packages/syft/tests/syft/users/fixtures.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/users/user_serde_test.py](packages/syft/tests/syft/users/user_serde_test.py)
- [packages/syft/tests/syft/users/user_service_test.py](packages/syft/tests/syft/users/user_service_test.py)
- [packages/syft/tests/syft/users/user_stash_test.py](packages/syft/tests/syft/users/user_stash_test.py)
- [packages/syft/tests/syft/users/user_test.py](packages/syft/tests/syft/users/user_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



This page documents PySyft's user management system, which handles authentication, authorization, roles, and permissions. The user management system works closely with various other components of PySyft to provide secure access to data and computational resources.

For information about authentication and authorization specifically, see [Authentication and Authorization](#4.1).

## Overview of User Management

PySyft's user management system provides a comprehensive framework for managing user identities, roles, permissions, and access control within the privacy-preserving machine learning ecosystem. The system enables secure authentication, granular authorization, and user-specific operations while maintaining privacy guarantees.

```mermaid
graph TD
    subgraph "User Management System"
        User[("User")]
        Roles["Service Roles"]
        Auth["Authentication"]
        Perm["Permissions"]
        Req["Request Workflow"]
        
        User --> Roles
        User --> Auth
        Roles --> Perm
        Perm --> Req
    end
    
    subgraph "Related Systems"
        Code["User Code"]
        Job["Job System"]
        Dataset["Dataset Access"]
        Action["Action Objects"]
        Notif["Notifications"]
    end
    
    User --> Code
    Perm --> Code
    Perm --> Dataset
    Perm --> Action
    Req --> Job
    Req --> Notif
```

Sources:
- [packages/syft/src/syft/service/user/user.py:75-170](packages/syft/src/syft/service/user/user.py:75-170)
- [packages/syft/src/syft/service/user/user_service.py:60-83](packages/syft/src/syft/service/user/user_service.py:60-83)
- [packages/syft/src/syft/service/code/user_code.py:110-170](packages/syft/src/syft/service/code/user_code.py:110-170)

## User Model

The core of PySyft's user management is the `User` class. This class represents a registered user in the system and contains all necessary attributes to identify, authenticate, and assign permissions.

### User Attributes

A user in PySyft has the following key attributes:

| Attribute | Description |
|-----------|-------------|
| `id` | Unique identifier (UID) for the user |
| `email` | User's email address (must be unique) |
| `name` | User's full name |
| `verify_key` | Cryptographic key used to verify the user's identity |
| `signing_key` | Cryptographic key used to sign requests |
| `role` | Service role determining the user's permissions |
| `institution` | Organization the user belongs to |
| `notifications_enabled` | Settings for different notification channels |
| `created_at` | Timestamp when the user was created |

Sources:
- [packages/syft/src/syft/service/user/user.py:75-114](packages/syft/src/syft/service/user/user.py:75-114)

### User Roles

PySyft implements role-based access control through the `ServiceRole` enum. Each role has different permission levels and capabilities within the system.

```mermaid
graph TD
    subgraph "ServiceRole Hierarchy"
        ADMIN["ADMIN"]
        DATA_OWNER["DATA_OWNER"]
        DATA_SCIENTIST["DATA_SCIENTIST"]
        GUEST["GUEST"]
        
        ADMIN --> DATA_OWNER
        DATA_OWNER --> DATA_SCIENTIST
        DATA_SCIENTIST --> GUEST
    end
    
    subgraph "Role Permission Constants"
        ADMIN_LEVEL["ADMIN_ROLE_LEVEL"]
        DATA_OWNER_LEVEL["DATA_OWNER_ROLE_LEVEL"]
        DATA_SCIENTIST_LEVEL["DATA_SCIENTIST_ROLE_LEVEL"]
        GUEST_LEVEL["GUEST_ROLE_LEVEL"]
    end
    
    ADMIN --> ADMIN_LEVEL
    DATA_OWNER --> DATA_OWNER_LEVEL
    DATA_SCIENTIST --> DATA_SCIENTIST_LEVEL
    GUEST --> GUEST_LEVEL
```

The main roles in the system are:

1. **ADMIN**: Full access to all system functions, including user management, configuration, and approval of requests.
2. **DATA_OWNER**: Can upload, manage, and control access to datasets.
3. **DATA_SCIENTIST**: Can submit code to operate on datasets (with proper approval).
4. **GUEST**: Limited access to basic functionality.

Sources:
- [packages/syft/src/syft/service/user/user_roles.py](packages/syft/src/syft/service/user/user_roles.py)
- [packages/syft/src/syft/service/user/user_service.py:109-125](packages/syft/src/syft/service/user/user_service.py:109-125)

### User Views

Since the `User` class contains sensitive information like password hashes, PySyft implements a `UserView` class that exposes only the necessary information for client-side operations. This separation ensures that sensitive user data is not accidentally exposed.

Sources:
- [packages/syft/src/syft/service/user/user.py:248-285](packages/syft/src/syft/service/user/user.py:248-285)

## Authentication

PySyft implements a secure authentication system based on cryptographic keys and password verification.

### Login Process

```mermaid
sequenceDiagram
    participant Client
    participant HTTPConnection
    participant UserService
    participant UserStash
    
    Client->>HTTPConnection: login(email, password)
    HTTPConnection->>UserService: exchange_credentials(email, password)
    UserService->>UserStash: get_by_email(email)
    UserStash-->>UserService: User
    UserService->>UserService: verify password
    
    alt Password Valid
        UserService-->>HTTPConnection: SyftSigningKey
        HTTPConnection-->>Client: SyftSigningKey
    else Password Invalid
        UserService-->>HTTPConnection: CredentialsError
        HTTPConnection-->>Client: CredentialsError
    end
```

The login process follows these steps:

1. Client submits email and password credentials
2. Server retrieves the user by email
3. Password is verified against the stored hash
4. If valid, a signing key is returned to the client
5. Client uses this signing key for subsequent API calls

Sources:
- [packages/syft/src/syft/client/client.py:588-606](packages/syft/src/syft/client/client.py:588-606)
- [packages/syft/src/syft/service/user/user_service.py:126-166](packages/syft/src/syft/service/user/user_service.py:126-166)

### Registration Process

New users can be created through the registration process, which includes:

1. Collecting user information (email, name, password, etc.)
2. Validating the password meets security requirements
3. Generating cryptographic keys for the user
4. Hashing the password with a salt for secure storage
5. Assigning the appropriate role
6. Storing the user in the database

Sources:
- [packages/syft/src/syft/client/client.py:635-650](packages/syft/src/syft/client/client.py:635-650)
- [packages/syft/src/syft/service/user/user_service.py:109-125](packages/syft/src/syft/service/user/user_service.py:109-125)

### Password Management

PySyft implements secure password management:

- Passwords are salted and hashed using bcrypt
- Password reset functionality with tokens
- Password validation to ensure strong passwords
- Rate limiting for password attempts

Sources:
- [packages/syft/src/syft/service/user/user.py:364-400](packages/syft/src/syft/service/user/user.py:364-400)
- [packages/syft/src/syft/service/user/user_service.py:126-216](packages/syft/src/syft/service/user/user_service.py:126-216)

## Authorization and Permissions

PySyft implements a sophisticated authorization system that controls access to resources based on user roles and explicit permissions.

### Role-Based Access Control

Service methods are annotated with the minimum role level required to access them:

```python
@service_method(
    path="code.submit",
    name="submit",
    roles=GUEST_ROLE_LEVEL,  # Even guests can submit code
    unwrap_on_success=False,
)
```

```python
@service_method(
    path="code.update",
    name="update",
    roles=ADMIN_ROLE_LEVEL,  # Only admins can update code
    autosplat=["code_update"],
    unwrap_on_success=False,
)
```

This role-based access control is enforced automatically by the service method decorator.

Sources:
- [packages/syft/src/syft/service/code/user_code_service.py:67-80](packages/syft/src/syft/service/code/user_code_service.py:67-80)
- [packages/syft/src/syft/service/code/user_code_service.py:138-144](packages/syft/src/syft/service/code/user_code_service.py:138-144)

### Permission Model for Actions

Beyond role-based access, PySyft implements a granular permission system using the `ActionObjectPermission` class. This allows specific users to be granted access to specific resources:

```mermaid
graph TD
    ActionPerm["ActionPermission Enum"]
    ActionObjPerm["ActionObjectPermission"]
    ActionStash["ActionObjectStash"]
    
    subgraph "Permission Types"
        READ["READ"]
        WRITE["WRITE"]
        EXECUTE["EXECUTE"]
        ALL_READ["ALL_READ"]
        ALL_EXECUTE["ALL_EXECUTE"]
    end
    
    ActionPerm --> READ
    ActionPerm --> WRITE
    ActionPerm --> EXECUTE
    ActionPerm --> ALL_READ
    ActionPerm --> ALL_EXECUTE
    
    READ --> ActionObjPerm
    WRITE --> ActionObjPerm
    EXECUTE --> ActionObjPerm
    
    ActionObjPerm --> ActionStash
    
    ActionObjPerm --> |"uid: UID"| Resource["Resource (Action Object)"]
    ActionObjPerm --> |"credentials: SyftVerifyKey"| User["User"]
    ActionObjPerm --> |"permission: ActionPermission"| Capability["Capability"]
```

Each permission consists of:
- The resource ID (UID)
- The user's verify key (credentials)
- The type of permission granted

Sources:
- [packages/syft/src/syft/service/action/action_permissions.py](packages/syft/src/syft/service/action/action_permissions.py)
- [packages/syft/src/syft/service/action/action_service.py:92-205](packages/syft/src/syft/service/action/action_service.py:92-205)

## Request Workflow

A key aspect of PySyft's user management is the request workflow, which allows users to request access to resources and other users (typically data owners) to approve or deny these requests.

### Request Lifecycle

```mermaid
stateDiagram-v2
    [*] --> PENDING: User submits request
    PENDING --> APPROVED: Data owner approves
    PENDING --> REJECTED: Data owner rejects
    APPROVED --> [*]: Access granted
    REJECTED --> [*]: Access denied
```

Sources:
- [packages/syft/src/syft/service/request/request.py:63-78](packages/syft/src/syft/service/request/request.py:63-78)
- [packages/syft/src/syft/service/code/user_code.py:120-126](packages/syft/src/syft/service/code/user_code.py:120-126)

### Request Components

A request in PySyft contains:

1. Information about the requesting user (verify key, name, email, institution)
2. Information about the approving user (verify key)
3. A list of changes to be applied if approved
4. Timestamps for request creation and updates
5. Status tracking information

```mermaid
classDiagram
    class Request {
        +UID id
        +SyftVerifyKey requesting_user_verify_key
        +String requesting_user_name
        +String requesting_user_email
        +String requesting_user_institution
        +SyftVerifyKey approving_user_verify_key
        +DateTime request_time
        +DateTime updated_at
        +UID server_uid
        +String request_hash
        +List~Change~ changes
        +List~ChangeStatus~ history
        +List~String~ tags
        +approve()
        +deny(reason)
    }
    
    class Change {
        +LinkedObject linked_obj
        +apply(context)
        +undo(context)
    }
    
    class UserCodeStatusChange {
        +LinkedObject linked_obj
        +LinkedObject linked_user_code
        +apply(context)
        +undo(context)
    }
    
    Request --> "many" Change
    Change <|-- UserCodeStatusChange
```

The `Request` class is the main entity tracking the request process, while various types of `Change` objects represent the specific access or permission changes being requested.

Sources:
- [packages/syft/src/syft/service/request/request.py:339-400](packages/syft/src/syft/service/request/request.py:339-400)
- [packages/syft/src/syft/service/request/request.py:82-206](packages/syft/src/syft/service/request/request.py:82-206)

### Approval Process

The approval process involves:

1. A data scientist submitting a request (e.g., to execute code on private data)
2. The data owner reviewing the request
3. The data owner approving or denying the request
4. If approved, the system applying the requested changes
5. Notifications being sent to relevant parties

Sources:
- [packages/syft/src/syft/service/request/request.py:606-648](packages/syft/src/syft/service/request/request.py:606-648)
- [packages/syft/src/syft/service/request/request.py:650-671](packages/syft/src/syft/service/request/request.py:650-671)

## User Code Execution

A critical aspect of PySyft's user management is controlling who can execute code on private data. This is managed through the `UserCode` and `UserCodeStatus` classes.

### User Code Status

When a user submits code to execute on private data, the system creates a `UserCodeStatus` object to track the approval status:

```mermaid
stateDiagram-v2
    [*] --> PENDING: Code submitted
    PENDING --> APPROVED: All owners approve
    PENDING --> DENIED: Any owner denies
    APPROVED --> [*]: Code can execute
    DENIED --> [*]: Code blocked
```

The `UserCodeStatusCollection` tracks the approval decisions from all relevant data owners:

```python
status_dict: dict[ServerIdentity, ApprovalDecision] = {}
```

Sources:
- [packages/syft/src/syft/service/code/user_code.py:120-126](packages/syft/src/syft/service/code/user_code.py:120-126)
- [packages/syft/src/syft/service/code/user_code.py:183-353](packages/syft/src/syft/service/code/user_code.py:183-353)

### Code Execution Permissions

The execution of user code is controlled by several factors:

1. The user's role (some roles cannot execute certain types of code)
2. Input policies (what data the code can access)
3. Output policies (what results can be returned)
4. Approval status (has the code been approved by data owners)

Sources:
- [packages/syft/src/syft/service/action/action_service.py:350-394](packages/syft/src/syft/service/action/action_service.py:350-394)

## Notification Integration

The user management system integrates with PySyft's notification system to keep users informed about important events:

1. New user registrations
2. Password reset requests
3. Request submissions, approvals, and denials
4. Job completions and failures

Sources:
- [packages/syft/src/syft/service/notifier/notifier_service.py:60-67](packages/syft/src/syft/service/notifier/notifier_service.py:60-67)
- [packages/syft/src/syft/service/user/user_service.py:126-166](packages/syft/src/syft/service/user/user_service.py:126-166)

## Administrative Functions

The system provides several administrative functions for managing users:

1. User creation, updating, and deletion
2. Role assignment and modification
3. Password reset and account recovery
4. User search and listing
5. Setting user-specific permissions

Sources:
- [packages/syft/src/syft/service/user/user_service.py:109-125](packages/syft/src/syft/service/user/user_service.py:109-125)
- [packages/syft/src/syft/service/user/user_service.py:217-260](packages/syft/src/syft/service/user/user_service.py:217-260)

## Integration with Client API

The user management system is integrated with PySyft's client API to provide a seamless experience for users:

```mermaid
sequenceDiagram
    participant Client
    participant Connection
    participant APIRegistry
    participant Server
    
    Client->>Connection: login(email, password)
    Connection->>Server: verify credentials
    Server-->>Connection: SyftSigningKey
    Connection-->>Client: SyftSigningKey
    
    Client->>Connection: get_api(credentials)
    Connection->>Server: get API for user
    Server-->>Connection: SyftAPI
    Connection-->>Client: SyftAPI
    
    Client->>APIRegistry: set_api_for(server_uid, user_verify_key, api)
    
    Client->>APIRegistry: api_for(server_uid, user_verify_key)
    APIRegistry-->>Client: cached SyftAPI instance
```

The `APIRegistry` class acts as a central repository for API instances, allowing efficient reuse of API objects by caching them based on the server UID and user verify key.

Sources:
- [packages/syft/src/syft/client/api.py:126-168](packages/syft/src/syft/client/api.py:126-168)
- [packages/syft/src/syft/client/client.py:588-606](packages/syft/src/syft/client/client.py:588-606)

## Conclusion

PySyft's user management system provides a comprehensive framework for managing user identities, authentication, authorization, and permissions within a privacy-preserving machine learning environment. By integrating with other core systems like requests, jobs, and notifications, it ensures secure and controlled access to sensitive data and computational resources.

Sources:
- [packages/syft/src/syft/service/user/user.py](packages/syft/src/syft/service/user/user.py)
- [packages/syft/src/syft/service/user/user_service.py](packages/syft/src/syft/service/user/user_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/syft/MANIFEST.in](packages/syft/MANIFEST.in)
- [packages/syft/src/syft/protocol/data_protocol.py](packages/syft/src/syft/protocol/data_protocol.py)
- [packages/syft/src/syft/service/action/action_permissions.py](packages/syft/src/syft/service/action/action_permissions.py)
- [packages/syft/src/syft/service/action/action_store.py](packages/syft/src/syft/service/action/action_store.py)
- [packages/syft/src/syft/service/notification/email_templates.py](packages/syft/src/syft/service/notification/email_templates.py)
- [packages/syft/src/syft/service/notification/notification_service.py](packages/syft/src/syft/service/notification/notification_service.py)
- [packages/syft/src/syft/service/notification/notification_stash.py](packages/syft/src/syft/service/notification/notification_stash.py)
- [packages/syft/src/syft/service/notification/notifications.py](packages/syft/src/syft/service/notification/notifications.py)
- [packages/syft/src/syft/service/notifier/notifier.py](packages/syft/src/syft/service/notifier/notifier.py)
- [packages/syft/src/syft/service/notifier/notifier_service.py](packages/syft/src/syft/service/notifier/notifier_service.py)
- [packages/syft/src/syft/service/notifier/notifier_stash.py](packages/syft/src/syft/service/notifier/notifier_stash.py)
- [packages/syft/src/syft/service/notifier/smtp_client.py](packages/syft/src/syft/service/notifier/smtp_client.py)
- [packages/syft/src/syft/service/settings/settings.py](packages/syft/src/syft/service/settings/settings.py)
- [packages/syft/src/syft/service/settings/settings_service.py](packages/syft/src/syft/service/settings/settings_service.py)
- [packages/syft/src/syft/service/user/user.py](packages/syft/src/syft/service/user/user.py)
- [packages/syft/src/syft/service/user/user_service.py](packages/syft/src/syft/service/user/user_service.py)
- [packages/syft/src/syft/store/document_store.py](packages/syft/src/syft/store/document_store.py)
- [packages/syft/src/syft/store/kv_document_store.py](packages/syft/src/syft/store/kv_document_store.py)
- [packages/syft/src/syft/store/locks.py](packages/syft/src/syft/store/locks.py)
- [packages/syft/src/syft/store/mongo_client.py](packages/syft/src/syft/store/mongo_client.py)
- [packages/syft/src/syft/store/mongo_document_store.py](packages/syft/src/syft/store/mongo_document_store.py)
- [packages/syft/src/syft/store/sqlite_document_store.py](packages/syft/src/syft/store/sqlite_document_store.py)
- [packages/syft/tests/conftest.py](packages/syft/tests/conftest.py)
- [packages/syft/tests/syft/api_test.py](packages/syft/tests/syft/api_test.py)
- [packages/syft/tests/syft/notifications/fixtures.py](packages/syft/tests/syft/notifications/fixtures.py)
- [packages/syft/tests/syft/notifications/notification_serde_test.py](packages/syft/tests/syft/notifications/notification_serde_test.py)
- [packages/syft/tests/syft/notifications/notification_service_test.py](packages/syft/tests/syft/notifications/notification_service_test.py)
- [packages/syft/tests/syft/notifications/notification_stash_test.py](packages/syft/tests/syft/notifications/notification_stash_test.py)
- [packages/syft/tests/syft/settings/fixtures.py](packages/syft/tests/syft/settings/fixtures.py)
- [packages/syft/tests/syft/settings/settings_service_test.py](packages/syft/tests/syft/settings/settings_service_test.py)
- [packages/syft/tests/syft/settings/settings_stash_test.py](packages/syft/tests/syft/settings/settings_stash_test.py)
- [packages/syft/tests/syft/stores/action_store_test.py](packages/syft/tests/syft/stores/action_store_test.py)
- [packages/syft/tests/syft/stores/queue_stash_test.py](packages/syft/tests/syft/stores/queue_stash_test.py)
- [packages/syft/tests/syft/stores/store_constants_test.py](packages/syft/tests/syft/stores/store_constants_test.py)
- [packages/syft/tests/syft/transforms/transform_methods_test.py](packages/syft/tests/syft/transforms/transform_methods_test.py)
- [packages/syft/tests/syft/users/fixtures.py](packages/syft/tests/syft/users/fixtures.py)
- [packages/syft/tests/syft/users/user_serde_test.py](packages/syft/tests/syft/users/user_serde_test.py)
- [packages/syft/tests/syft/users/user_service_test.py](packages/syft/tests/syft/users/user_service_test.py)
- [packages/syft/tests/syft/users/user_stash_test.py](packages/syft/tests/syft/users/user_stash_test.py)
- [packages/syft/tests/syft/users/user_test.py](packages/syft/tests/syft/users/user_test.py)
- [packages/syft/tests/syft/worker_test.py](packages/syft/tests/syft/worker_test.py)

</details>



This document explains how PySyft manages user authentication (proving identity) and authorization (determining access rights) across the system. It covers the user management system, credentials, roles, permissions, and related security features.

## Overview

Authentication and authorization in PySyft are managed through the `UserService`, which handles user creation, login validation, role management, and permission enforcement. The system follows a role-based access control model where users are assigned specific roles that determine what actions they can perform within the system.

```mermaid
flowchart TD
    subgraph "Authentication Components"
        User["User Object"]
        UserService["UserService"]
        Credentials["Credentials\nSyftSigningKey/SyftVerifyKey"]
        Roles["ServiceRole\nHierarchy"]
    end

    subgraph "Access Control"
        Permissions["ActionPermissions"]
        MethodRoles["Service Method\nRole Requirements"]
        Capabilities["Role Capabilities"]
    end

    subgraph "Password Management"
        PWDHash["Password Hashing\nsalt_and_hash_password()"]
        PWDReset["Password Reset\nTokens"]
        PWDValidate["Password Validation"]
    end

    User --> UserService
    Credentials --> UserService
    Roles --> UserService
    UserService --> Permissions
    UserService --> MethodRoles
    Roles --> Capabilities
    UserService --> PWDHash
    UserService --> PWDReset
    UserService --> PWDValidate
```

Sources:
- [packages/syft/src/syft/service/user/user_service.py:83-728]()
- [packages/syft/src/syft/service/user/user.py:75-106]()
- [packages/syft/src/syft/service/user/user.py:138-142]()

## User Authentication

Authentication in PySyft is based on cryptographic keys and password validation. The system uses `SyftSigningKey` and `SyftVerifyKey` pairs for secure identity verification.

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Worker as "Worker/Server"
    participant US as "UserService"
    participant DB as "User Store"
    
    Client->>Worker: Login Request (email, password)
    Worker->>US: exchange_credentials(context)
    US->>DB: get_by_email(email)
    DB-->>US: User Object
    US->>US: check_pwd(password, user.hashed_password)
    alt Credentials Valid
        US-->>Worker: SyftSuccess(user.to(UserPrivateKey))
        Worker-->>Client: User Credentials
    else Credentials Invalid
        US-->>Worker: SyftException(CredentialsError)
        Worker-->>Client: Authentication Error
    end
```

Sources:
- [packages/syft/src/syft/service/user/user_service.py:584-610]()
- [packages/syft/src/syft/service/user/user.py:178-182]()
- [packages/syft/tests/syft/worker_test.py:147-162]()

### Key Components of Authentication

1. **Credentials**: PySyft uses `SyftSigningKey` (private) and `SyftVerifyKey` (public) cryptographic key pairs to authenticate users
2. **Password Management**: Passwords are salted and hashed using bcrypt
3. **Context-Based Authentication**: Service requests include an authentication context (`AuthedServiceContext` or `UnauthedServiceContext`)
4. **Root Credentials**: System has a root admin user with elevated privileges

### Password Validation and Hashing

Passwords are validated for strength and securely stored:

```python
# Password Validation Regex Pattern
r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$"
```

Requirements:
- Minimum 8 characters
- At least one lowercase letter
- At least one uppercase letter
- At least one number

Passwords are stored using bcrypt with salt for security:

```python
# Salt and Hash Process
salt = gensalt(rounds=12)
hashed_password = hashpw(password.encode("UTF-8"), salt)
```

Sources:
- [packages/syft/src/syft/service/user/user.py:138-142]()
- [packages/syft/src/syft/service/user/user.py:169-176]()
- [packages/syft/src/syft/service/user/user.py:178-182]()

## User Roles and Authorization

PySyft implements a role-based access control (RBAC) system that assigns capabilities to users based on their roles. Service methods are annotated with required role levels for access control.

### Role Hierarchy

```mermaid
flowchart TB
    none["ServiceRole.NONE\n(Unauthenticated)"]
    guest["ServiceRole.GUEST\nBasic Access"]
    ds["ServiceRole.DATA_SCIENTIST\nData Analysis"]
    do["ServiceRole.DATA_OWNER\nData Management"]
    admin["ServiceRole.ADMIN\nComplete Control"]
    
    none --> guest
    guest --> ds
    ds --> do
    do --> admin
    
    classDef role fill:none,stroke:#333,stroke-width:1px
    class none,guest,ds,do,admin role
```

Sources:
- [packages/syft/src/syft/service/user/user_service.py:52-56]()
- [packages/syft/tests/syft/users/user_test.py:23-31]()

### Authorization Mechanisms

1. **Service Method Decorators**: Methods are decorated with `@service_method` including their required role level:
   ```python
   @service_method(path="user.get_all", name="get_all", roles=DATA_OWNER_ROLE_LEVEL)
   ```

2. **Role Capabilities**: Roles have specific capabilities that determine what actions they can perform:
   ```python
   can_edit_roles = ServiceRoleCapability.CAN_EDIT_ROLES in context.capabilities()
   ```

3. **Action Permissions**: Fine-grained permissions control operations on objects:
   ```python
   ActionObjectREAD(uid=uid, credentials=credentials)
   ```

Sources:
- [packages/syft/src/syft/service/user/user_service.py:312-333]()
- [packages/syft/src/syft/service/user/user_service.py:407-425]()
- [packages/syft/src/syft/service/action/action_permissions.py:12-35]()

## User Lifecycle Management

The `UserService` manages the entire lifecycle of users in the system:

### User Registration

```mermaid
flowchart TD
    Register["register(context, new_user)"]
    CheckSignup["Check signup_enabled || admin registration"]
    Convert["Convert UserCreate to User"]
    Check["Check if email exists"]
    CreateUser["Create user with hashed password"]
    SendNotify["Send notification to user"]
    
    Register --> CheckSignup
    CheckSignup -- "Allowed" --> Convert
    Convert --> Check
    Check -- "Email available" --> CreateUser
    CreateUser --> SendNotify
    SendNotify --> Return["Return UserPrivateKey"]
    
    Check -- "Email exists" --> ErrorEmail["Error: User already exists"]
    CheckSignup -- "Not allowed" --> ErrorPerm["Error: No permission to create account"]
```

Sources:
- [packages/syft/src/syft/service/user/user_service.py:616-677]()
- [packages/syft/tests/syft/settings/settings_service_test.py:254-308]()

### Password Reset

PySyft implements a secure password reset flow:

```mermaid
sequenceDiagram
    participant User
    participant Service as "UserService"
    participant Email as "NotifierService"
    participant DB as "User Database"
    
    User->>Service: forgot_password(email)
    Service->>DB: Get user by email
    DB-->>Service: User object
    
    alt User exists
        Service->>Service: generate_new_password_reset_token()
        Service->>DB: Update user with reset token
        Service->>Email: Send reset notification
        Email-->>User: Email with reset token
        User->>Service: reset_password(token, new_password)
        Service->>DB: Verify token validity & expiration
        Service->>Service: salt_and_hash_password(new_password)
        Service->>DB: Update password, clear token
        Service-->>User: Success message
    else User not found
        Service-->>User: Success message (security by obscurity)
    end
```

Sources:
- [packages/syft/src/syft/service/user/user_service.py:126-213]()
- [packages/syft/src/syft/service/user/user_service.py:240-294]()
- [packages/syft/src/syft/service/notification/email_templates.py:148-215]()

## Permission System

PySyft uses a layered permission system:

1. **Role-Based Access Control**: Controls access to service methods
2. **Object Permissions**: Controls operations on specific objects

### Object Permission Types

```mermaid
flowchart LR
    subgraph "ActionPermission"
        Owner["OWNER - Full Control"]
        Read["READ - View Data"]
        Write["WRITE - Modify Data"]
        Execute["EXECUTE - Run Code"]
    end
    
    subgraph "Compound Permissions"
        AllRead["ALL_READ"]
        AllWrite["ALL_WRITE"]
        AllExecute["ALL_EXECUTE"]
    end
    
    Read --> AllRead
    Write --> AllWrite
    Execute --> AllExecute
```

Sources:
- [packages/syft/src/syft/service/action/action_permissions.py:12-35]()
- [packages/syft/src/syft/service/action/action_store.py:90-134]()

## Notifications for Authentication Events

PySyft includes a notification system for auth-related events like password resets and account creation:

### Email Notification Configuration

```mermaid
flowchart TD
    subgraph "Notification Components"
        Settings["NotifierSettings"]
        Templates["EmailTemplates"]
        SMTPClient["SMTPClient"]
    end
    
    subgraph "Auth Events"
        Reset["Password Reset"]
        Register["User Registration"]
    end
    
    Reset --> Templates
    Register --> Templates
    Templates --> SMTPClient
    Settings --> SMTPClient
```

Sources:
- [packages/syft/src/syft/service/notification/email_templates.py:148-215]()
- [packages/syft/src/syft/service/notifier/notifier_service.py:35-489]()
- [packages/syft/src/syft/service/notifier/smtp_client.py:19-84]()

## Integration with Server Components

The authentication and authorization system is tightly integrated with other PySyft components:

```mermaid
flowchart TD
    subgraph "Authentication Layer"
        UserService["UserService"]
        Credentials["Credentials Management"]
        Roles["Role Management"]
    end
    
    subgraph "Storage Layer"
        UserStash["UserStash"]
        DB[("Document Store\nSQLite/MongoDB")]
    end
    
    subgraph "Server Components"
        Worker["Worker"]
        Settings["SettingsService"]
        Notifier["NotifierService"]
    end
    
    Worker --> UserService
    UserService --> UserStash
    UserStash --> DB
    UserService --> Roles
    UserService --> Credentials
    UserService <--> Settings
    UserService <--> Notifier
```

Sources:
- [packages/syft/tests/conftest.py:177-204]()
- [packages/syft/src/syft/store/document_store.py:61-63]()
- [packages/syft/src/syft/store/sqlite_document_store.py:38-47]()
- [packages/syft/src/syft/store/mongo_document_store.py:42-51]()

## Key Security Features

1. **Cryptographic Authentication**: Based on public-key cryptography with `SyftSigningKey` and `SyftVerifyKey`
2. **Secure Password Storage**: Passwords are salted and hashed using bcrypt
3. **Time-Limited Reset Tokens**: Password reset tokens have configurable expiration
4. **Rate Limiting**: Email notifications for password resets are rate-limited
5. **Role-Based Access Control**: Fine-grained permission model
6. **Context-Based Authorization**: Service requests validated in context

Sources:
- [packages/syft/src/syft/service/settings/settings.py:39-64]()
- [packages/syft/src/syft/service/notifier/notifier_service.py:395-448]()
- [packages/syft/src/syft/service/user/user_service.py:296-309]()

## Related Pages

- For information on User Roles and Permissions, see [Roles and Permissions](#4.2)
- For Server Configuration, see [Configuration](#7.3)

## Summary

PySyft's authentication and authorization system provides a robust security model with role-based access control, cryptographic authentication, secure password management, and fine-grained object permissions. The system supports the secure sharing of sensitive data between users with different roles and permissions.

Sources:
- [packages/syft/src/syft/service/user/user_service.py:83-728]()
- [packages/syft/src/syft/service/user/user.py:75-106]()
- [packages/syft/tests/syft/users/user_test.py:100-366]()

---

# Page: Roles and Permissions

# Roles and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/notification/email_templates.py](packages/syft/src/syft/service/notification/email_templates.py)
- [packages/syft/src/syft/service/notification/notification_service.py](packages/syft/src/syft/service/notification/notification_service.py)
- [packages/syft/src/syft/service/notification/notification_stash.py](packages/syft/src/syft/service/notification/notification_stash.py)
- [packages/syft/src/syft/service/notification/notifications.py](packages/syft/src/syft/service/notification/notifications.py)
- [packages/syft/src/syft/service/notifier/notifier.py](packages/syft/src/syft/service/notifier/notifier.py)
- [packages/syft/src/syft/service/notifier/notifier_service.py](packages/syft/src/syft/service/notifier/notifier_service.py)
- [packages/syft/src/syft/service/notifier/notifier_stash.py](packages/syft/src/syft/service/notifier/notifier_stash.py)
- [packages/syft/src/syft/service/notifier/smtp_client.py](packages/syft/src/syft/service/notifier/smtp_client.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/service/settings/settings.py](packages/syft/src/syft/service/settings/settings.py)
- [packages/syft/src/syft/service/settings/settings_service.py](packages/syft/src/syft/service/settings/settings_service.py)
- [packages/syft/src/syft/service/user/user.py](packages/syft/src/syft/service/user/user.py)
- [packages/syft/src/syft/service/user/user_service.py](packages/syft/src/syft/service/user/user_service.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/syft/api_test.py](packages/syft/tests/syft/api_test.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/notifications/fixtures.py](packages/syft/tests/syft/notifications/fixtures.py)
- [packages/syft/tests/syft/notifications/notification_serde_test.py](packages/syft/tests/syft/notifications/notification_serde_test.py)
- [packages/syft/tests/syft/notifications/notification_service_test.py](packages/syft/tests/syft/notifications/notification_service_test.py)
- [packages/syft/tests/syft/notifications/notification_stash_test.py](packages/syft/tests/syft/notifications/notification_stash_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/settings/fixtures.py](packages/syft/tests/syft/settings/fixtures.py)
- [packages/syft/tests/syft/settings/settings_service_test.py](packages/syft/tests/syft/settings/settings_service_test.py)
- [packages/syft/tests/syft/settings/settings_stash_test.py](packages/syft/tests/syft/settings/settings_stash_test.py)
- [packages/syft/tests/syft/transforms/transform_methods_test.py](packages/syft/tests/syft/transforms/transform_methods_test.py)
- [packages/syft/tests/syft/users/fixtures.py](packages/syft/tests/syft/users/fixtures.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/users/user_serde_test.py](packages/syft/tests/syft/users/user_serde_test.py)
- [packages/syft/tests/syft/users/user_service_test.py](packages/syft/tests/syft/users/user_service_test.py)
- [packages/syft/tests/syft/users/user_stash_test.py](packages/syft/tests/syft/users/user_stash_test.py)
- [packages/syft/tests/syft/users/user_test.py](packages/syft/tests/syft/users/user_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



This page documents the roles and permission management system in PySyft. It explains how user roles are defined, how permissions are assigned to users, and how the permission system is enforced throughout the platform. For information about authentication mechanisms, see [Authentication and Authorization](#4.1).

## Overview

PySyft implements a comprehensive role-based access control (RBAC) system that manages what actions different users can perform on the platform. The permission system consists of:

1. **User Roles**: Predefined roles that users are assigned
2. **Permission Types**: Different types of permissions for various objects
3. **Request Approval Flow**: How data owners approve access to data
4. **Permission Enforcement**: How permissions are checked and enforced

```mermaid
graph TB
    subgraph "PySyft Permission System"
        Roles["User Roles"]
        Permissions["Permission Types"]
        Approval["Request Approval"]
        Enforcement["Permission Enforcement"]
        
        Roles -->|"assigned to"| User
        User -->|"makes"| Request
        Request -->|"triggers"| Approval
        Approval -->|"grants"| Permissions
        Permissions -->|"checked by"| Enforcement
        Enforcement -->|"controls access to"| Resources["Data & Computation"]
    end
```

Sources:
- [packages/syft/src/syft/service/user/user.py:62-93](packages/syft/src/syft/service/user/user.py:62-93)
- [packages/syft/src/syft/client/client.py:607-629](packages/syft/src/syft/client/client.py:607-629)

## User Roles

PySyft defines a hierarchy of roles with different levels of access and capabilities. These roles control what actions users can perform in the system.

### Role Hierarchy

```mermaid
graph BT
    Guest["GUEST"] -->|"limited access"| DS["DATA_SCIENTIST"]
    DS -->|"enhanced access"| DO["DATA_OWNER"]
    DO -->|"full access"| Admin["ADMIN"]
```

Sources:
- [packages/syft/src/syft/service/user/user_roles.py](packages/syft/src/syft/service/user/user_roles.py) (referenced but not directly shown)
- [packages/syft/src/syft/service/user/user_service.py:24-36](packages/syft/src/syft/service/user/user_service.py:24-36)

### Role Descriptions

| Role | Description | Capabilities |
|------|-------------|--------------|
| ADMIN | System administrator | Full system access, user management, all actions |
| DATA_OWNER | Owner of datasets | Dataset management, request approval, code review |
| DATA_SCIENTIST | User who runs code on data | Code submission, request creation, result access |
| GUEST | Basic authenticated user | Limited view access, authentication |

Each role builds upon the capabilities of the roles below it in the hierarchy. For example, a DATA_OWNER role has all the capabilities of the DATA_SCIENTIST role, plus additional capabilities.

Sources:
- [packages/syft/src/syft/service/code/user_code_service.py:68-71](packages/syft/src/syft/service/code/user_code_service.py:68-71)
- [packages/syft/src/syft/service/dataset/dataset_service.py:18-23](packages/syft/src/syft/service/dataset/dataset_service.py:18-23)

### Role Implementation

Roles are implemented through the `ServiceRole` enum, where each role is associated with a level. Service methods are annotated with required role levels that determine which users can access them:

```python
@service_method(
    path="code.submit",
    name="submit",
    roles=GUEST_ROLE_LEVEL,  # Allows any authenticated user to submit code
    unwrap_on_success=False,
)
def submit(
    self, context: AuthedServiceContext, code: SubmitUserCode
) -> SyftSuccess:
    """Add User Code"""
    # ...
```

Sources:
- [packages/syft/src/syft/service/code/user_code_service.py:67-73](packages/syft/src/syft/service/code/user_code_service.py:67-73)
- [packages/syft/src/syft/service/user/user_service.py:108-124](packages/syft/src/syft/service/user/user_service.py:108-124)

## Permission Types

PySyft implements several types of permissions that control access to different resources:

### Action Permissions

Action permissions control what operations can be performed on action objects, which represent data and computation in PySyft.

```mermaid
classDiagram
    class ActionPermission {
        +ALL_READ
        +ALL_WRITE
        +OWNER_READ
        +OWNER_WRITE
    }
    
    class ActionObjectPermission {
        +uid: UID
        +credentials: SyftVerifyKey
        +permission: ActionPermission
    }
    
    ActionObjectPermission --> ActionPermission
```

Sources:
- [packages/syft/src/syft/service/action/action_permissions.py](packages/syft/src/syft/service/action/action_permissions.py) (referenced but not directly shown)
- [packages/syft/src/syft/service/action/action_service.py:43-46](packages/syft/src/syft/service/action/action_service.py:43-46)

### Object Ownership and Access Control

Objects in PySyft (data, code, etc.) have ownership information and associated permissions:

```mermaid
graph TD
    User["User (with verify_key)"] -->|"owns"| Object
    Object -->|"has"| Permissions
    Permissions -->|"checked by"| AccessRequest["Access Request"]
    AccessRequest -->|"granted/denied"| Access
```

Sources:
- [packages/syft/src/syft/service/action/action_service.py:142-160](packages/syft/src/syft/service/action/action_service.py:142-160)
- [packages/syft/src/syft/service/action/action_object.py:684-697](packages/syft/src/syft/service/action/action_object.py:684-697)

## Request Approval Workflow

One of the key features of PySyft's permission system is the request approval workflow, which allows data scientists to request access to data and allows data owners to review and approve or deny these requests.

### Request States

A request in PySyft can be in one of three states:

```mermaid
stateDiagram-v2
    [*] --> PENDING: "Request submitted"
    PENDING --> APPROVED: "Data owner approves"
    PENDING --> REJECTED: "Data owner denies"
    APPROVED --> [*]: "Access granted"
    REJECTED --> [*]: "Access denied"
```

Sources:
- [packages/syft/src/syft/service/request/request.py:63-78](packages/syft/src/syft/service/request/request.py:63-78)
- [packages/syft/src/syft/service/code/user_code.py:120-134](packages/syft/src/syft/service/code/user_code.py:120-134)

### Code Approval Process

The approval process for code execution is handled through a status collection system:

```mermaid
sequenceDiagram
    participant DS as Data Scientist
    participant DO as Data Owner
    participant System as PySyft System
    
    DS->>System: Submit code (UserCode)
    System->>System: Create UserCodeStatusCollection
    System->>DO: Notify of pending request
    DO->>System: Review code
    
    alt Code approved
        DO->>System: Update status (APPROVED)
        System->>DS: Run code
        System->>DS: Return results
    else Code denied
        DO->>System: Update status (DENIED)
        System->>DS: Notify of denial
    end
```

Sources:
- [packages/syft/src/syft/service/code/user_code.py:167-282](packages/syft/src/syft/service/code/user_code.py:167-282)
- [packages/syft/src/syft/service/request/request.py:339-418](packages/syft/src/syft/service/request/request.py:339-418)

### Approval Decision

The `ApprovalDecision` class represents a data owner's decision on a request:

```python
@serializable()
class ApprovalDecision(SyftObject):
    status: UserCodeStatus
    reason: str | None = None
```

This allows data owners to not just approve or deny a request, but also provide a reason for their decision, especially useful for denials to help data scientists understand why their request was rejected.

Sources:
- [packages/syft/src/syft/service/code/user_code.py:130-143](packages/syft/src/syft/service/code/user_code.py:130-143)

## Permission Enforcement

Permissions in PySyft are enforced at multiple levels to ensure users can only access resources they're authorized to use.

### Service Method Enforcement

Services in PySyft annotate their methods with the required role level. When a service method is called, PySyft checks if the calling user has a role that meets or exceeds the required level:

```python
@service_method(
    path="action.set",
    name="set",
    roles=GUEST_ROLE_LEVEL,  # Any authenticated user can use this method
)
def set(
    self,
    context: AuthedServiceContext,
    action_object: ActionObject | TwinObject,
    add_storage_permission: bool = True,
    ignore_detached_objs: bool = False,
) -> ActionObject:
    # Method implementation...
```

Sources:
- [packages/syft/src/syft/service/action/action_service.py:84-103](packages/syft/src/syft/service/action/action_service.py:84-103)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py) (referenced but not fully shown)

### Input and Output Policy Enforcement

When executing user code, PySyft checks both input and output policies to ensure the code has permission to access the inputs and that the outputs comply with privacy policies:

```mermaid
flowchart TD
    subgraph "Code Execution"
        UserCode["User Code"]
        InputPolicy["Input Policy Check"]
        Execution["Secure Execution"]
        OutputPolicy["Output Policy Check"]
        Results["Results Delivery"]
        
        UserCode --> InputPolicy
        InputPolicy -->|"Pass"| Execution
        InputPolicy -->|"Fail"| Error["Permission Error"]
        Execution --> OutputPolicy
        OutputPolicy -->|"Pass"| Results
        OutputPolicy -->|"Fail"| FilteredResults["Filtered Results"]
    end
```

Sources:
- [packages/syft/src/syft/service/action/action_service.py:358-408](packages/syft/src/syft/service/action/action_service.py:358-408)
- [packages/syft/src/syft/service/policy/policy.py:1-200](packages/syft/src/syft/service/policy/policy.py:1-200)

## Policies in Permission Management

PySyft uses a policy system that extends the basic permission model to provide more fine-grained control over what code can do.

### Input Policies

Input policies control what data a piece of code is allowed to access. They validate the inputs before code execution to ensure:

1. The code only accesses data it's authorized to use
2. The inputs match the expected format
3. No unauthorized data is accessed

Examples of input policies include:
- `ExactMatch`: Ensures inputs exactly match pre-approved values
- `EmpyInputPolicy`: For code that takes no inputs

Sources:
- [packages/syft/src/syft/service/policy/policy.py:73-81](packages/syft/src/syft/service/policy/policy.py:73-81)
- [packages/syft/src/syft/service/code/user_code.py:667-708](packages/syft/src/syft/service/code/user_code.py:667-708)

### Output Policies

Output policies control what results can be returned to a user after code execution. They can:

1. Filter sensitive information from results
2. Apply privacy-preserving techniques (like differential privacy)
3. Control who can access the results

Examples of output policies include:
- `SingleExecutionExactOutput`: Allows exactly what the code returns, but only for a single execution
- `CustomOutputPolicy`: Allows custom logic to filter outputs

Sources:
- [packages/syft/src/syft/service/policy/policy.py:82-86](packages/syft/src/syft/service/policy/policy.py:82-86)
- [packages/syft/src/syft/service/code/user_code.py:725-767](packages/syft/src/syft/service/code/user_code.py:725-767)

### Custom Policies

PySyft allows for custom policies to be defined for specific use cases. These custom policies can implement complex logic for determining what inputs are allowed and how outputs should be processed:

```python
# Example of defining a custom policy (pseudocode)
class MyCustomInputPolicy(InputPolicy):
    def is_valid(self, context, usr_input_kwargs):
        # Custom validation logic
        return InputPolicyValidEnum.VALID
    
    def filter_kwargs(self, kwargs, context):
        # Custom filtering logic
        return kwargs
```

Sources:
- [packages/syft/src/syft/service/policy/policy.py:700-850](packages/syft/src/syft/service/policy/policy.py:700-850) (referenced but not fully shown)

## Administrative Permission Management

PySyft provides tools for administrators to manage permissions across the system.

### User Management

Administrators can:
1. Create new users
2. Assign roles to users
3. Modify user permissions
4. Deactivate users

```python
@service_method(path="user.create", name="create", autosplat="user_create")
def create(
    self, context: AuthedServiceContext, user_create: UserCreate
) -> UserView:
    """Create a new user"""
    user = user_create.to(User)
    # ...
```

Sources:
- [packages/syft/src/syft/service/user/user_service.py:108-124](packages/syft/src/syft/service/user/user_service.py:108-124)

### Object Permission Management

PySyft also provides methods to manage permissions on individual objects, allowing administrators or object owners to grant specific permissions to specific users:

```mermaid
flowchart TD
    Admin["Administrator"] -->|"uses"| PermMethods["Permission Methods"]
    PermMethods -->|"add_permission"| AddPerm["Add Permission"]
    PermMethods -->|"remove_permission"| RemovePerm["Remove Permission"]
    PermMethods -->|"has_permission"| CheckPerm["Check Permission"]
    
    AddPerm -->|"grants access to"| Object
    RemovePerm -->|"revokes access to"| Object
    CheckPerm -->|"verifies access to"| Object
    
    Object -->|"accessed by"| User
```

Sources:
- [packages/syft/src/syft/service/action/action_service.py:336-347](packages/syft/src/syft/service/action/action_service.py:336-347)
- [packages/syft/src/syft/service/request/request.py:134-186](packages/syft/src/syft/service/request/request.py:134-186)

## Role-Based Service Method Access

The `ServiceRole` system is used to control access to service methods based on user roles. The diagram below shows the general pattern of how service methods are annotated with role requirements:

```mermaid
classDiagram
    class ServiceMethod {
        +path: str
        +name: str
        +roles: list[ServiceRole]
        +function()
    }
    
    class AuthedServiceContext {
        +credentials: SyftVerifyKey
        +role: ServiceRole
        +check_permissions()
    }
    
    class ServiceRole {
        +ADMIN
        +DATA_OWNER
        +DATA_SCIENTIST
        +GUEST
    }
    
    ServiceMethod --> ServiceRole: requires
    AuthedServiceContext --> ServiceRole: has
```

When a service method is called:
1. The `AuthedServiceContext` contains information about the calling user, including their role
2. PySyft checks if the user's role meets the requirements of the service method
3. If the role is sufficient, the method executes; otherwise, an error is returned

Sources:
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py) (referenced but not fully shown)
- [packages/syft/src/syft/service/settings/settings_service.py:31-34](packages/syft/src/syft/service/settings/settings_service.py:31-34)

## Request and Change Permissions

PySyft implements a change-based system for managing permissions on actions like data access and worker pool creation.

### Change Object Model

The `Change` class represents a requested change to the system that requires permission:

```mermaid
classDiagram
    class Change {
        +linked_obj: LinkedObject
        +change_object_is_type(type_): bool
    }
    
    class ActionStoreChange {
        +linked_obj: LinkedObject
        +apply_permission_type: ActionPermission
        +apply(context): SyftSuccess
        +undo(context): SyftSuccess
    }
    
    class CreateCustomWorkerPoolChange {
        +pool_name: str
        +num_workers: int
        +image_uid: UID
        +apply(context): SyftSuccess
        +undo(context): SyftSuccess
    }
    
    Change <|-- ActionStoreChange
    Change <|-- CreateCustomWorkerPoolChange
```

These change objects represent requests that need approval, and they have methods to apply the change when approved or undo/reject when denied.

Sources:
- [packages/syft/src/syft/service/request/request.py:81-135](packages/syft/src/syft/service/request/request.py:81-135)
- [packages/syft/src/syft/service/request/request.py:207-335](packages/syft/src/syft/service/request/request.py:207-335)

### Request Object Model

Requests bundle together changes and represent a formal request from a user to perform actions that require permission:

```mermaid
classDiagram
    class Request {
        +requesting_user_verify_key: SyftVerifyKey
        +approving_user_verify_key: SyftVerifyKey
        +changes: list[Change]
        +status: RequestStatus
        +apply(context): SyftSuccess
        +deny(reason): SyftSuccess
    }
    
    class RequestStatus {
        +PENDING
        +REJECTED
        +APPROVED
    }
    
    Request --> RequestStatus
    Request --> "many" Change
```

The request workflow allows for data scientists to request access or actions, and for data owners to review and approve or deny these requests with reasons.

Sources:
- [packages/syft/src/syft/service/request/request.py:339-644](packages/syft/src/syft/service/request/request.py:339-644)

## Conclusion

PySyft's role and permission system provides a comprehensive framework for controlling access to data and computation resources. It combines:

1. **Role-based access control**: Users are assigned roles that determine their base level of access
2. **Object-level permissions**: Individual objects have associated permissions that control who can access them
3. **Request approval workflow**: Users can request access to resources, and these requests can be reviewed and approved or denied
4. **Policy enforcement**: Input and output policies provide fine-grained control over what code can access and what results it can return

This multi-layered approach ensures that sensitive data remains protected while still allowing for valuable insights to be extracted through controlled access and computation.

---

# Page: Storage System

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/syft/MANIFEST.in](packages/syft/MANIFEST.in)
- [packages/syft/src/syft/protocol/data_protocol.py](packages/syft/src/syft/protocol/data_protocol.py)
- [packages/syft/src/syft/serde/json_serde.py](packages/syft/src/syft/serde/json_serde.py)
- [packages/syft/src/syft/service/action/action_permissions.py](packages/syft/src/syft/service/action/action_permissions.py)
- [packages/syft/src/syft/service/action/action_store.py](packages/syft/src/syft/service/action/action_store.py)
- [packages/syft/src/syft/service/action/numpy.py](packages/syft/src/syft/service/action/numpy.py)
- [packages/syft/src/syft/service/action/pandas.py](packages/syft/src/syft/service/action/pandas.py)
- [packages/syft/src/syft/service/blob_storage/service.py](packages/syft/src/syft/service/blob_storage/service.py)
- [packages/syft/src/syft/service/blob_storage/stash.py](packages/syft/src/syft/service/blob_storage/stash.py)
- [packages/syft/src/syft/store/blob_storage/__init__.py](packages/syft/src/syft/store/blob_storage/__init__.py)
- [packages/syft/src/syft/store/blob_storage/on_disk.py](packages/syft/src/syft/store/blob_storage/on_disk.py)
- [packages/syft/src/syft/store/blob_storage/seaweedfs.py](packages/syft/src/syft/store/blob_storage/seaweedfs.py)
- [packages/syft/src/syft/store/document_store.py](packages/syft/src/syft/store/document_store.py)
- [packages/syft/src/syft/store/kv_document_store.py](packages/syft/src/syft/store/kv_document_store.py)
- [packages/syft/src/syft/store/linked_obj.py](packages/syft/src/syft/store/linked_obj.py)
- [packages/syft/src/syft/store/locks.py](packages/syft/src/syft/store/locks.py)
- [packages/syft/src/syft/store/mongo_client.py](packages/syft/src/syft/store/mongo_client.py)
- [packages/syft/src/syft/store/mongo_document_store.py](packages/syft/src/syft/store/mongo_document_store.py)
- [packages/syft/src/syft/store/sqlite_document_store.py](packages/syft/src/syft/store/sqlite_document_store.py)
- [packages/syft/src/syft/types/blob_storage.py](packages/syft/src/syft/types/blob_storage.py)
- [packages/syft/src/syft/types/uid.py](packages/syft/src/syft/types/uid.py)
- [packages/syft/tests/conftest.py](packages/syft/tests/conftest.py)
- [packages/syft/tests/syft/stores/action_store_test.py](packages/syft/tests/syft/stores/action_store_test.py)
- [packages/syft/tests/syft/stores/queue_stash_test.py](packages/syft/tests/syft/stores/queue_stash_test.py)
- [packages/syft/tests/syft/stores/store_constants_test.py](packages/syft/tests/syft/stores/store_constants_test.py)
- [packages/syft/tests/syft/worker_test.py](packages/syft/tests/syft/worker_test.py)

</details>



This document provides an overview of the storage system within PySyft, explaining how data is stored, retrieved, and managed throughout the platform. The storage system is a core component that enables persistent data management for both structured data and binary objects used in privacy-preserving machine learning.

For details about document-specific storage and querying, see [Document Store](#5.1). For information about binary data storage, see [Blob Storage](#5.2).

## Storage System Architecture

PySyft's storage architecture consists of a multi-layered system with abstractions that allow for different storage backends to be used interchangeably. The core architecture includes:

1. **Document Store**: For storing structured data like user information, metadata, and configurations
2. **Blob Storage**: For storing binary data like datasets, model artifacts, and serialized objects
3. **Permissions System**: Controls access to stored data
4. **Storage Backends**: Various implementations including SQLite, MongoDB, on-disk storage, and SeaweedFS

```mermaid
graph TD
    subgraph "Storage Architecture"
        Client[Client Applications]
        Services[Service Layer]
        
        subgraph "Document Store System"
            DocStore["DocumentStore<br>Interface"]
            StoreConfig["StoreConfig"]
            SQLite["SQLiteDocumentStore"]
            Mongo["MongoDocumentStore"]
        end
        
        subgraph "Blob Storage System"
            BlobStore["BlobStorage<br>Interface"]
            BlobConfig["BlobStorageConfig"]
            OnDisk["OnDiskBlobStorage"]
            SeaweedFS["SeaweedFSBlobStorage"]
        end
        
        subgraph "Data Permissions"
            Permission["ActionPermission"]
            StorePermission["StoragePermission"]
            ObjectPermission["ActionObjectPermission"]
        end
    end
    
    Client --> Services
    Services --> DocStore
    Services --> BlobStore
    
    DocStore --> SQLite
    DocStore --> Mongo
    StoreConfig --> DocStore
    
    BlobStore --> OnDisk
    BlobStore --> SeaweedFS
    BlobConfig --> BlobStore
    
    Permission --> ObjectPermission
    Permission --> StorePermission
    DocStore --> Permission
    BlobStore --> Permission
```

Sources: 
- [packages/syft/src/syft/store/document_store.py]()
- [packages/syft/src/syft/store/blob_storage/__init__.py]()
- [packages/syft/src/syft/service/action/action_permissions.py]()

## Document Store

The DocumentStore is the foundation for structured data storage in PySyft. It provides an abstraction layer that allows different database backends to be used interchangeably.

### Document Store Interface

The core of the document storage system is built around a few key abstractions:

```mermaid
classDiagram
    class StoreConfig {
        +Type[DocumentStore] store_type
        +StoreClientConfig client_config
        +LockingConfig locking_config
    }
    
    class DocumentStore {
        +partition_type: Type[StorePartition]
    }
    
    class StorePartition {
        +settings: PartitionSettings
        +store_config: StoreConfig
    }
    
    class KeyValueBackingStore {
    }
    
    class KeyValueStorePartition {
    }
    
    DocumentStore <-- StoreConfig
    StorePartition <-- DocumentStore
    KeyValueBackingStore <.. KeyValueStorePartition
    StorePartition <|-- KeyValueStorePartition
```

Sources:
- [packages/syft/src/syft/store/document_store.py:16-63]()
- [packages/syft/src/syft/store/kv_document_store.py:1-15]()

The DocumentStore system follows a clear hierarchy:

1. **StoreConfig**: Configures the document store with settings for the database backend
2. **DocumentStore**: Base interface for all document stores
3. **StorePartition**: Manages partitioning of data within the store
4. **KeyValueBackingStore/KeyValueStorePartition**: Specific implementations for key-value stores

### Document Store Implementations

PySyft comes with several document store implementations:

#### SQLite Document Store

```mermaid
classDiagram
    class DocumentStore {
    }
    
    class KeyValueBackingStore {
    }
    
    class KeyValueStorePartition {
    }
    
    class SQLiteBackingStore {
    }
    
    class SQLiteStorePartition {
    }
    
    class SQLiteDocumentStore {
        +partition_type: SQLiteStorePartition
    }
    
    class SQLiteStoreConfig {
        +SQLiteStoreClientConfig client_config
        +Type[DocumentStore] store_type
        +Type[KeyValueBackingStore] backing_store
        +LockingConfig locking_config
    }
    
    DocumentStore <|-- SQLiteDocumentStore
    KeyValueBackingStore <|-- SQLiteBackingStore
    KeyValueStorePartition <|-- SQLiteStorePartition
    SQLiteDocumentStore <-- SQLiteStoreConfig
    SQLiteBackingStore <-- SQLiteStoreConfig
```

Sources:
- [packages/syft/src/syft/store/sqlite_document_store.py:1-78]()

#### MongoDB Document Store

```mermaid
classDiagram
    class DocumentStore {
    }
    
    class StorePartition {
    }
    
    class KeyValueBackingStore {
    }
    
    class MongoBackingStore {
    }
    
    class MongoStorePartition {
        +Type[StorableObjectType] storage_type
    }
    
    class MongoDocumentStore {
        +partition_type: MongoStorePartition
    }
    
    class MongoStoreConfig {
        +MongoStoreClientConfig client_config
        +Type[DocumentStore] store_type
        +String db_name
        +Type[KeyValueBackingStore] backing_store
        +LockingConfig locking_config
    }
    
    DocumentStore <|-- MongoDocumentStore
    KeyValueBackingStore <|-- MongoBackingStore
    StorePartition <|-- MongoStorePartition
    MongoDocumentStore <-- MongoStoreConfig
    MongoBackingStore <-- MongoStoreConfig
```

Sources:
- [packages/syft/src/syft/store/mongo_document_store.py:1-78]()
- [packages/syft/src/syft/store/mongo_client.py:1-9]()

## Blob Storage System

The Blob Storage system is designed for storing binary objects such as serialized PySyft objects, datasets, and model artifacts. It provides mechanisms for allocating storage space, writing data, and retrieving stored objects.

### Blob Storage Interface

```mermaid
classDiagram
    class BlobStorageConfig {
        +Type[BlobStorageClient] client_type
        +BlobStorageClientConfig client_config
        +int min_blob_size
    }
    
    class BlobStorageClient {
        +BlobStorageClientConfig config
        +connect() BlobStorageConnection
    }
    
    class BlobStorageConnection {
        +__enter__() Self
        +__exit__(*exc) None
        +read(fp, type_) BlobRetrieval
        +allocate(obj) SecureFilePathLocation
        +write(obj) BlobDeposit
        +delete(fp) bool
    }
    
    class BlobRetrieval {
        +type_: Type
        +file_name: str
        +syft_blob_storage_entry_id: UID
        +file_size: int
        +read() SyftObject
    }
    
    class BlobDeposit {
        +blob_storage_entry_id: UID
        +write(data) SyftSuccess
    }
    
    BlobStorageConfig --> BlobStorageClient
    BlobStorageClient --> BlobStorageConnection
    BlobStorageConnection --> BlobRetrieval
    BlobStorageConnection --> BlobDeposit
```

Sources:
- [packages/syft/src/syft/store/blob_storage/__init__.py:76-266]()

### Blob Storage Implementations

PySyft supports multiple implementations for blob storage:

#### On-Disk Blob Storage

```mermaid
classDiagram
    class BlobStorageClient {
    }
    
    class BlobStorageConnection {
    }
    
    class BlobDeposit {
    }
    
    class OnDiskBlobDeposit {
        +write(data) SyftSuccess
    }
    
    class OnDiskBlobStorageConnection {
        +Path _base_directory
        +__init__(base_directory)
        +read(fp, type_) BlobRetrieval
        +allocate(obj) SecureFilePathLocation
        +write(obj) BlobDeposit
        +delete(fp) SyftSuccess
    }
    
    class OnDiskBlobStorageClient {
        +OnDiskBlobStorageClientConfig config
        +connect() BlobStorageConnection
    }
    
    class OnDiskBlobStorageConfig {
        +Type[BlobStorageClient] client_type
        +OnDiskBlobStorageClientConfig client_config
    }
    
    BlobDeposit <|-- OnDiskBlobDeposit
    BlobStorageConnection <|-- OnDiskBlobStorageConnection
    BlobStorageClient <|-- OnDiskBlobStorageClient
    OnDiskBlobStorageClient <-- OnDiskBlobStorageConfig
```

Sources:
- [packages/syft/src/syft/store/blob_storage/on_disk.py:1-109]()

#### SeaweedFS Blob Storage

For larger deployment scenarios, PySyft provides a SeaweedFS-based blob storage implementation, which offers scalable distributed storage with S3-compatible API:

```mermaid
classDiagram
    class BlobStorageClient {
    }
    
    class BlobStorageConnection {
    }
    
    class BlobDeposit {
    }
    
    class SeaweedFSBlobDeposit {
        +list[ServerURL] urls
        +int size
        +UID proxy_server_uid
        +write(data) SyftSuccess
    }
    
    class SeaweedFSConnection {
        +S3BaseClient client
        +str default_bucket_name
        +SeaweedFSClientConfig config
        +read(fp, type_) BlobRetrieval
        +allocate(obj) SecureFilePathLocation
        +write(obj) BlobDeposit
        +complete_multipart_upload(blob_entry, etags) SyftSuccess
        +delete(fp) SyftSuccess
    }
    
    class SeaweedFSClient {
        +SeaweedFSClientConfig config
        +connect() BlobStorageConnection
    }
    
    class SeaweedFSClientConfig {
        +str host
        +int port
        +str access_key
        +str secret_key
        +str region
        +str default_bucket_name
        +dict[str, AzureRemoteProfile] remote_profiles
        +endpoint_url() str
        +mount_url() str
    }
    
    BlobDeposit <|-- SeaweedFSBlobDeposit
    BlobStorageConnection <|-- SeaweedFSConnection
    BlobStorageClient <|-- SeaweedFSClient
    BlobStorageClientConfig <|-- SeaweedFSClientConfig
    SeaweedFSClient --> SeaweedFSClientConfig
    SeaweedFSClient --> SeaweedFSConnection
```

Sources:
- [packages/syft/src/syft/store/blob_storage/seaweedfs.py:1-331]()

### BlobStorageService

The BlobStorageService provides the API interface for interacting with the blob storage system:

```mermaid
sequenceDiagram
    participant Client
    participant BlobStorageService
    participant BlobStorageStash
    participant BlobStorageClient
    participant BlobStorageConnection
    
    Client->>BlobStorageService: allocate(CreateBlobStorageEntry)
    BlobStorageService->>BlobStorageClient: connect()
    BlobStorageClient->>BlobStorageConnection: allocate(obj)
    BlobStorageConnection-->>BlobStorageService: SecureFilePathLocation
    BlobStorageService->>BlobStorageConnection: write(BlobStorageEntry)
    BlobStorageConnection-->>BlobStorageService: BlobDeposit
    BlobStorageService->>BlobStorageStash: set(BlobStorageEntry)
    BlobStorageService-->>Client: BlobDeposit
    
    Client->>BlobStorageService: read(uid)
    BlobStorageService->>BlobStorageStash: get_by_uid(uid)
    BlobStorageStash-->>BlobStorageService: BlobStorageEntry
    BlobStorageService->>BlobStorageClient: connect()
    BlobStorageClient->>BlobStorageConnection: read(location, type)
    BlobStorageConnection-->>BlobStorageService: BlobRetrieval
    BlobStorageService-->>Client: BlobRetrieval
    
    Client->>BlobDeposit: write(data)
    BlobDeposit->>BlobStorageService: write_to_disk(data, uid)
    BlobStorageService-->>Client: SyftSuccess
```

Sources:
- [packages/syft/src/syft/service/blob_storage/service.py:1-336]()
- [packages/syft/src/syft/service/blob_storage/stash.py:1-10]()

## BlobFile Type System

PySyft includes a dedicated type system for file objects in blob storage:

```mermaid
classDiagram
    class BlobFile {
        +str file_name
        +UID syft_blob_storage_entry_id
        +int file_size
        +Path path
        +bool uploaded
        +read(stream, chunk_size, force) Any
        +upload_to_blobstorage(client) None
        +_iter_lines(chunk_size) Iterator[bytes]
        +iter_lines(chunk_size, progress) Iterator[str]
    }
    
    class BlobFileType {
    }
    
    class BlobStorageEntry {
        +UID id
        +SecureFilePathLocation location
        +Type type_
        +str mimetype
        +int file_size
        +int no_lines
        +SyftVerifyKey uploaded_by
        +DateTime created_at
        +str bucket_name
    }
    
    class CreateBlobStorageEntry {
        +UID id
        +Type type_
        +str mimetype
        +int file_size
        +list[str] extensions
        +from_obj(obj, file_size) Self
        +from_path(fp, mimetype) Self
        +file_name() str
    }
    
    class SecureFilePathLocation {
        +UID id
        +str path
        +generate_url(connection, type_, bucket_name) BlobRetrievalByURL
    }
    
    BlobFile ..> BlobFileType
    BlobStorageEntry --> SecureFilePathLocation
    CreateBlobStorageEntry ..> BlobStorageEntry
```

Sources:
- [packages/syft/src/syft/types/blob_storage.py:44-370]()

## Permissions and Access Control

The storage system includes a comprehensive permissions model that controls access to stored objects:

```mermaid
classDiagram
    class ActionPermission {
        <<enumeration>>
        OWNER
        READ
        ALL_READ
        WRITE
        ALL_WRITE
        EXECUTE
        ALL_EXECUTE
        ALL_OWNER
        +as_compound() ActionPermission
    }
    
    class ActionObjectPermission {
        +UID uid
        +SyftVerifyKey credentials
        +ActionPermission permission
        +from_permission_string(uid, permission_string) ActionObjectPermission
        +permission_string() str
        +compound_permission_string() str
    }
    
    class ActionObjectOWNER {
    }
    
    class ActionObjectREAD {
    }
    
    class ActionObjectWRITE {
    }
    
    class ActionObjectEXECUTE {
    }
    
    class StoragePermission {
        +UID uid
        +UID server_uid
        +permission_string() str
    }
    
    ActionPermission <-- ActionObjectPermission
    ActionObjectPermission <|-- ActionObjectOWNER
    ActionObjectPermission <|-- ActionObjectREAD
    ActionObjectPermission <|-- ActionObjectWRITE
    ActionObjectPermission <|-- ActionObjectEXECUTE
    ActionPermission ..> StoragePermission
```

Sources:
- [packages/syft/src/syft/service/action/action_permissions.py:1-150]()

## Action Store: Object Storage with Permissions

PySyft includes a specialized store called ActionObjectStash that adds permission handling to object storage:

```mermaid
classDiagram
    class ObjectStash {
        +get_by_uid(credentials, uid) Result[T]
        +set(credentials, obj) Result[UID]
        +update(credentials, obj) Result[T]
        +delete_by_uid(credentials, uid) Result[bool]
    }
    
    class ActionObjectStash {
        +bool allow_any_type
        +get(uid, credentials, has_permission) ActionObject
        +get_mock(credentials, uid) SyftObject
        +get_pointer(uid, credentials, server_uid) SyftObject
        +set_or_update(uid, credentials, syft_object, has_result_read_permission, add_storage_permission) UID
    }
    
    ObjectStash <|-- ActionObjectStash
```

Sources:
- [packages/syft/src/syft/service/action/action_store.py:1-135]()
- [packages/syft/tests/syft/stores/action_store_test.py:1-119]()

## Integration with Other Systems

### Worker Integration

The storage system is integrated with the Worker class, which serves as the main server component in PySyft:

```mermaid
graph TD
    subgraph "Worker System"
        Worker["Worker"] -->|uses| DocumentStore
        Worker -->|uses| BlobStorageClient
        Worker -->|creates| ActionObjectStash["ActionObjectStash"]
        Worker -->|creates| UserStash["UserStash"]
        Worker -->|creates| QueueStash["QueueStash"]
    end

    DocumentStore --> DB[("Database<br>(SQLite/MongoDB)")]
    BlobStorageClient --> BlobSystem[("Blob Storage<br>(OnDisk/SeaweedFS)")]
    
    ActionObjectStash --> DocumentStore
    UserStash --> DocumentStore
    QueueStash --> DocumentStore
```

Sources:
- [packages/syft/tests/syft/worker_test.py:109-131]()
- [packages/syft/tests/syft/stores/queue_stash_test.py:17-286]()

### Linked Objects

PySyft provides a linking mechanism that allows objects stored in one system to be referenced in another:

```mermaid
classDiagram
    class LinkedObject {
        +UID server_uid
        +Type[Any] service_type
        +Type[SyftObject] object_type
        +UID object_uid
        +SyftObject _resolve_cache
        +resolve() SyftObject
        +_resolve(load_cached) SyftObject
        +resolve_dynamic(context, load_cached) SyftObject
        +resolve_with_context(context, load_cached) Any
        +update_with_context(context, obj) SyftSuccess
        +from_obj(obj, service_type, server_uid) Self
        +with_context(obj, context, object_uid, service_type) Self
        +from_uid(object_uid, object_type, service_type, server_uid) Self
    }
```

Sources:
- [packages/syft/src/syft/store/linked_obj.py:1-184]()

## Common Usage Patterns

### Storing and Retrieving Documents

```python
# Create a document store
store_config = SQLiteStoreConfig(client_config=SQLiteStoreClientConfig())
document_store = SQLiteDocumentStore(store_config=store_config)

# Store an object
obj_id = document_store.set(credentials=verify_key, obj=my_object).unwrap()

# Retrieve an object
retrieved_obj = document_store.get_by_uid(credentials=verify_key, uid=obj_id).unwrap()
```

### Storing and Retrieving Blobs

```python
# Create a blob from a SyftObject
create_entry = CreateBlobStorageEntry.from_obj(my_object)

# Allocate storage
blob_deposit = blob_storage_service.allocate(context, create_entry)

# Write the blob
blob_deposit.write(io.BytesIO(serialized_data))

# Read the blob
blob_retrieval = blob_storage_service.read(context, create_entry.id)
deserialized_object = blob_retrieval.read()
```

## Security Considerations

The storage system implements several security features:

1. **Authentication**: All storage operations require valid credentials
2. **Authorization**: Granular permissions control access to stored objects
3. **Isolation**: ActionObjectStash ensures objects are only accessible to authorized users
4. **Data Protection**: BlobStorage provides secure access controls for binary data

Sources:
- [packages/syft/src/syft/service/action/action_permissions.py:1-150]()
- [packages/syft/src/syft/service/action/action_store.py:1-135]()

## Conclusion

The PySyft storage system provides a flexible and secure foundation for storing both structured data and binary objects. The use of interfaces and abstractions allows for different storage backends to be used interchangeably, while the permission system ensures that data is only accessible to authorized users. This architecture enables PySyft to support a wide range of deployment scenarios, from local development to large-scale distributed systems.

---

# Page: Document Store

# Document Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/grid/backend/grid/core/server.py](packages/grid/backend/grid/core/server.py)
- [packages/grid/helm/examples/dev/base.yaml](packages/grid/helm/examples/dev/base.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-secret.yaml](packages/grid/helm/syft/templates/postgres/postgres-secret.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml](packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml)
- [packages/syft/MANIFEST.in](packages/syft/MANIFEST.in)
- [packages/syft/src/syft/client/datasite_client.py](packages/syft/src/syft/client/datasite_client.py)
- [packages/syft/src/syft/orchestra.py](packages/syft/src/syft/orchestra.py)
- [packages/syft/src/syft/protocol/data_protocol.py](packages/syft/src/syft/protocol/data_protocol.py)
- [packages/syft/src/syft/server/server.py](packages/syft/src/syft/server/server.py)
- [packages/syft/src/syft/server/service_registry.py](packages/syft/src/syft/server/service_registry.py)
- [packages/syft/src/syft/server/uvicorn.py](packages/syft/src/syft/server/uvicorn.py)
- [packages/syft/src/syft/server/worker_settings.py](packages/syft/src/syft/server/worker_settings.py)
- [packages/syft/src/syft/service/action/action_permissions.py](packages/syft/src/syft/service/action/action_permissions.py)
- [packages/syft/src/syft/service/action/action_store.py](packages/syft/src/syft/service/action/action_store.py)
- [packages/syft/src/syft/service/blob_storage/remote_profile.py](packages/syft/src/syft/service/blob_storage/remote_profile.py)
- [packages/syft/src/syft/service/code/status_service.py](packages/syft/src/syft/service/code/status_service.py)
- [packages/syft/src/syft/service/code/user_code_stash.py](packages/syft/src/syft/service/code/user_code_stash.py)
- [packages/syft/src/syft/service/dataset/dataset_stash.py](packages/syft/src/syft/service/dataset/dataset_stash.py)
- [packages/syft/src/syft/service/log/log_stash.py](packages/syft/src/syft/service/log/log_stash.py)
- [packages/syft/src/syft/service/migration/migration_service.py](packages/syft/src/syft/service/migration/migration_service.py)
- [packages/syft/src/syft/service/migration/object_migration_state.py](packages/syft/src/syft/service/migration/object_migration_state.py)
- [packages/syft/src/syft/service/request/request_stash.py](packages/syft/src/syft/service/request/request_stash.py)
- [packages/syft/src/syft/service/settings/settings_stash.py](packages/syft/src/syft/service/settings/settings_stash.py)
- [packages/syft/src/syft/service/user/user_stash.py](packages/syft/src/syft/service/user/user_stash.py)
- [packages/syft/src/syft/store/db/db.py](packages/syft/src/syft/store/db/db.py)
- [packages/syft/src/syft/store/db/errors.py](packages/syft/src/syft/store/db/errors.py)
- [packages/syft/src/syft/store/db/postgres.py](packages/syft/src/syft/store/db/postgres.py)
- [packages/syft/src/syft/store/db/query.py](packages/syft/src/syft/store/db/query.py)
- [packages/syft/src/syft/store/db/schema.py](packages/syft/src/syft/store/db/schema.py)
- [packages/syft/src/syft/store/db/sqlite.py](packages/syft/src/syft/store/db/sqlite.py)
- [packages/syft/src/syft/store/db/stash.py](packages/syft/src/syft/store/db/stash.py)
- [packages/syft/src/syft/store/document_store.py](packages/syft/src/syft/store/document_store.py)
- [packages/syft/src/syft/store/kv_document_store.py](packages/syft/src/syft/store/kv_document_store.py)
- [packages/syft/src/syft/store/locks.py](packages/syft/src/syft/store/locks.py)
- [packages/syft/src/syft/store/mongo_client.py](packages/syft/src/syft/store/mongo_client.py)
- [packages/syft/src/syft/store/mongo_document_store.py](packages/syft/src/syft/store/mongo_document_store.py)
- [packages/syft/src/syft/store/sqlite_document_store.py](packages/syft/src/syft/store/sqlite_document_store.py)
- [packages/syft/tests/conftest.py](packages/syft/tests/conftest.py)
- [packages/syft/tests/syft/migrations/data_migration_test.py](packages/syft/tests/syft/migrations/data_migration_test.py)
- [packages/syft/tests/syft/stores/action_store_test.py](packages/syft/tests/syft/stores/action_store_test.py)
- [packages/syft/tests/syft/stores/base_stash_test.py](packages/syft/tests/syft/stores/base_stash_test.py)
- [packages/syft/tests/syft/stores/queue_stash_test.py](packages/syft/tests/syft/stores/queue_stash_test.py)
- [packages/syft/tests/syft/stores/store_constants_test.py](packages/syft/tests/syft/stores/store_constants_test.py)
- [packages/syft/tests/syft/worker_test.py](packages/syft/tests/syft/worker_test.py)

</details>



The Document Store is PySyft's core persistence system that manages structured data storage and retrieval across the platform. It provides a unified interface for storing, retrieving, updating, and deleting SyftObjects while handling permissions, filtering, and querying. This document covers the architecture and components of the Document Store, as well as its different implementations and integration with other PySyft systems.

For information about binary data storage, see [Blob Storage](#5.2).

## Architecture Overview

PySyft's Document Store is designed as a flexible storage system with support for multiple database backends. It follows a layered architecture with clear separation of concerns between abstract interfaces and specific implementations.

```mermaid
classDiagram
    class "DocumentStore" {
        <<abstract>>
        partition_type: type[StorePartition]
    }
    class "StoreConfig" {
        <<abstract>>
        store_type: type[DocumentStore]
        client_config: StoreClientConfig
        locking_config: LockingConfig
    }
    class "StorePartition" {
        <<abstract>>
        settings: PartitionSettings
        store_config: StoreConfig
    }
    class "KeyValueBackingStore" {
        <<abstract>>
    }
    class "ObjectStash~T~" {
        db: DBManager
        table: Table
        get_by_uid()
        set()
        update()
        delete_by_uid()
        get_all()
        get_one()
    }
    
    DocumentStore <-- StoreConfig : configures
    DocumentStore *-- StorePartition : uses
    StorePartition <-- StoreConfig : configures
    KeyValueBackingStore <-- StoreConfig : implements
    ObjectStash --> DBManager : uses
    ObjectStash --> DocumentStore : interacts with

    class "SQLiteDocumentStore" {
        partition_type = SQLiteStorePartition
    }
    class "MongoDocumentStore" {
        partition_type = MongoStorePartition
    }
    class "SQLiteStoreConfig" {
        client_config: SQLiteStoreClientConfig
        store_type: type[DocumentStore]
        backing_store: type[KeyValueBackingStore]
    }
    class "MongoStoreConfig" {
        client_config: MongoStoreClientConfig
        store_type: type[DocumentStore]
        backing_store: type[KeyValueBackingStore]
    }
    
    DocumentStore <|-- SQLiteDocumentStore : implements
    DocumentStore <|-- MongoDocumentStore : implements
    StoreConfig <|-- SQLiteStoreConfig : extends
    StoreConfig <|-- MongoStoreConfig : extends
```

Sources:
- [packages/syft/src/syft/store/document_store.py:15-64]()
- [packages/syft/src/syft/store/sqlite_document_store.py:15-77]()
- [packages/syft/src/syft/store/mongo_document_store.py:15-77]()
- [packages/syft/src/syft/store/db/stash.py:100-618]()

## Core Components

### Document Store

The `DocumentStore` is the abstract base class that defines the general interface for all document store implementations. It acts as a contract for how PySyft components can interact with the persistence layer, regardless of the underlying database technology.

```python
@serializable(canonical_name="DocumentStore", version=1)
class DocumentStore:
    pass
```

It's intentionally minimal in the abstract class, with specific implementations adding the necessary functionality.

Sources:
- [packages/syft/src/syft/store/document_store.py:61-63]()

### Store Configuration

The `StoreConfig` class and its various implementations provide configuration for document stores:

```python
@serializable()
class StoreConfig(SyftObject):
    __canonical_name__ = "StoreConfig"
    __version__ = SYFT_OBJECT_VERSION_1

    store_type: type[DocumentStore]
    client_config: StoreClientConfig | None = None
    locking_config: LockingConfig = Field(default_factory=NoLockingConfig)
```

Different backends have specialized configurations:

```python
@serializable()
class SQLiteStoreConfig(StoreConfig):
    __canonical_name__ = "SQLiteStoreConfig"
    
    client_config: SQLiteStoreClientConfig
    store_type: type[DocumentStore] = SQLiteDocumentStore
    backing_store: type[KeyValueBackingStore] = SQLiteBackingStore
    locking_config: LockingConfig = Field(default_factory=NoLockingConfig)
```

```python
@serializable()
class MongoStoreConfig(StoreConfig):
    __canonical_name__ = "MongoStoreConfig"
    
    client_config: MongoStoreClientConfig
    store_type: type[DocumentStore] = MongoDocumentStore
    db_name: str = "app"
    backing_store: type[KeyValueBackingStore] = MongoBackingStore
    locking_config: LockingConfig = Field(default_factory=NoLockingConfig)
```

Sources:
- [packages/syft/src/syft/store/document_store.py:37-58]()
- [packages/syft/src/syft/store/sqlite_document_store.py:56-77]()
- [packages/syft/src/syft/store/mongo_document_store.py:53-77]()

### Store Partitions

The `StorePartition` class represents a logical partition of data within a document store. Specialized implementations exist for different backends:

```python
@serializable(
    attrs=["settings", "store_config", "unique_cks", "searchable_cks"],
    canonical_name="StorePartition",
    version=1,
)
class StorePartition:
    """Base StorePartition
    Parameters:
        settings: PartitionSettings
            PySyft specific settings
        store_config: StoreConfig
            Backend specific configuration
    """
```

Sources:
- [packages/syft/src/syft/store/document_store.py:22-35]()
- [packages/syft/src/syft/store/sqlite_document_store.py:26-36]()
- [packages/syft/src/syft/store/mongo_document_store.py:29-39]()

### Object Stash

The `ObjectStash` class is a generic class that provides the main interface for storing and retrieving objects from the document store. It's the primary way that PySyft services interact with the persistence layer.

```mermaid
sequenceDiagram
    participant Service as "PySyft Service"
    participant Stash as "ObjectStash<T>"
    participant DB as "DBManager"
    participant Store as "DocumentStore"
    
    Service->>Stash: set(credentials, obj)
    Stash->>Stash: check_type(obj)
    Stash->>Stash: is_unique(obj)
    Stash->>DB: sessionmaker().begin()
    Stash->>Store: serialize_json(obj)
    Stash->>DB: execute INSERT
    DB-->>Stash: success
    Stash-->>Service: return obj
    
    Service->>Stash: get_by_uid(credentials, uid)
    Stash->>DB: sessionmaker().begin()
    Stash->>DB: execute SELECT
    DB-->>Stash: return row
    Stash->>Stash: row_as_obj(row)
    Stash-->>Service: return obj
    
    Service->>Stash: update(credentials, obj)
    Stash->>Stash: apply_partial_update(original, update)
    Stash->>Stash: is_unique(obj)
    Stash->>DB: sessionmaker().begin()
    Stash->>Store: serialize_json(obj)
    Stash->>DB: execute UPDATE
    DB-->>Stash: success
    Stash-->>Service: return obj
    
    Service->>Stash: delete_by_uid(credentials, uid)
    Stash->>DB: sessionmaker().begin()
    Stash->>DB: execute DELETE
    DB-->>Stash: success
    Stash-->>Service: return uid
```

Key functionality provided by ObjectStash:

- **Type Safety**: Ensures objects are of the correct type for the stash
- **Permissions**: Enforces access control based on user credentials
- **CRUD Operations**: Provides methods for creating, reading, updating, and deleting objects
- **Query Capabilities**: Enables filtering and searching objects based on field values
- **Transaction Support**: Uses database transactions for data consistency

Sources:
- [packages/syft/src/syft/store/db/stash.py:100-618]()

## Database Backends

### DBManager

The `DBManager` is an abstract class that provides a common interface for different database backends. It's responsible for creating and managing database connections, sessions, and tables.

```mermaid
classDiagram
    class "DBManager" {
        <<abstract>>
        engine: Engine
        sessionmaker: Callable
        server_uid: UID
        root_verify_key: SyftVerifyKey
        init_tables(reset: bool)
    }
    
    class "SQLiteDBManager" {
        config: SQLiteDBConfig
    }
    
    class "PostgresDBManager" {
        config: PostgresDBConfig
    }
    
    class "DBConfig" {
        <<abstract>>
        connection_string: str
    }
    
    class "SQLiteDBConfig" {
        filename: str
        path: Path
    }
    
    class "PostgresDBConfig" {
        username: str
        password: str
        host: str
        port: int
        database: str
    }
    
    DBManager <|-- SQLiteDBManager : implements
    DBManager <|-- PostgresDBManager : implements
    DBConfig <|-- SQLiteDBConfig : extends
    DBConfig <|-- PostgresDBConfig : extends
    SQLiteDBManager *-- SQLiteDBConfig : uses
    PostgresDBManager *-- PostgresDBConfig : uses
```

Each implementation provides specific functionality for working with different database systems.

Sources:
- [packages/syft/src/syft/store/db/db.py:1-63]()
- [packages/syft/src/syft/store/db/sqlite.py:1-20]()
- [packages/syft/src/syft/store/db/postgres.py:1-16]()

### SQLite Document Store

The SQLite Document Store is a lightweight, file-based implementation of the Document Store, ideal for development, testing, and smaller deployments.

Key characteristics:
- Uses SQLite as the underlying database
- Stores data in a local file
- Suitable for standalone deployments
- Simple configuration with minimal setup

Sources:
- [packages/syft/src/syft/store/sqlite_document_store.py:15-77]()

### MongoDB Document Store

The MongoDB Document Store implementation uses MongoDB as the backend storage system, which can be more suitable for distributed or larger-scale deployments.

Key characteristics:
- Uses MongoDB as the underlying database
- Supports more complex querying and indexing
- Suitable for distributed deployments
- Requires a MongoDB server

Sources:
- [packages/syft/src/syft/store/mongo_document_store.py:15-77]()

## Integration with PySyft

The Document Store is a central component in PySyft's architecture, with nearly all services utilizing it to store and retrieve their data.

```mermaid
graph TD
    subgraph "PySyft Server Components"
        Server["Server"]
        DB["DBManager"]
        BlobStore["Blob Storage"]
        Services["Service Registry"]
    end
    
    subgraph "Document Store Components"
        ObjectStash["ObjectStash"]
        DocStore["DocumentStore"]
    end

    subgraph "Service Stashes"
        UserStash["UserStash<User>"]
        DatasetStash["DatasetStash<Dataset>"]
        ActionStash["ActionObjectStash<ActionObject>"]
        SettingsStash["SettingsStash<ServerSettings>"]
        RequestStash["RequestStash<Request>"]
        LogStash["LogStash<SyftLog>"]
        QueueStash["QueueStash<QueueItem>"]
        MigrationStash["SyftMigrationStateStash<SyftObjectMigrationState>"]
    end
    
    Server -->|"init_stores()"| DB
    DB -->|"creates"| DocStore
    Server -->|"provides"| Services
    
    Services -->|"uses"| UserStash
    Services -->|"uses"| DatasetStash
    Services -->|"uses"| ActionStash
    Services -->|"uses"| SettingsStash
    Services -->|"uses"| RequestStash
    Services -->|"uses"| LogStash
    Services -->|"uses"| QueueStash
    Services -->|"uses"| MigrationStash
    
    UserStash -.->|"extends"| ObjectStash
    DatasetStash -.->|"extends"| ObjectStash
    ActionStash -.->|"extends"| ObjectStash
    SettingsStash -.->|"extends"| ObjectStash
    RequestStash -.->|"extends"| ObjectStash
    LogStash -.->|"extends"| ObjectStash
    QueueStash -.->|"extends"| ObjectStash
    MigrationStash -.->|"extends"| ObjectStash
    
    ObjectStash -->|"interacts with"| DocStore
    ObjectStash -->|"uses"| DB
```

### Server Initialization

The Document Store is initialized during server startup through the `init_stores` method:

```python
def init_stores(self, db_config: DBConfig) -> DBManager:
    if isinstance(db_config, SQLiteDBConfig):
        db = SQLiteDBManager(
            config=db_config,
            server_uid=self.id,
            root_verify_key=self.verify_key,
        )
    elif isinstance(db_config, PostgresDBConfig):
        db = PostgresDBManager(
            config=db_config,
            server_uid=self.id,
            root_verify_key=self.verify_key,
        )
    else:
        raise SyftException(public_message=f"Unsupported DB config: {db_config}")

    self.queue_stash = QueueStash(store=db)

    print(f"Using {db_config.__class__.__name__} and {db_config.connection_string}")

    return db
```

Sources:
- [packages/syft/src/syft/server/server.py:814-835]()

### Service-Specific Stashes

Different PySyft services utilize specialized stashes that extend the base `ObjectStash` class, adding service-specific functionality. Examples include:

| Service | Stash Type | Purpose |
|---------|------------|---------|
| User | UserStash | Stores user accounts and credentials |
| Dataset | DatasetStash | Manages datasets and their metadata |
| Action | ActionObjectStash | Stores action objects (e.g., computation results) |
| Settings | SettingsStash | Maintains server configuration settings |
| Request | RequestStash | Tracks requests between users and services |
| Log | LogStash | Records system logs |
| Queue | QueueStash | Manages job queues |
| Migration | SyftMigrationStateStash | Tracks object version migration state |

Each stash extends `ObjectStash` with specialized methods for their specific use cases:

```python
@serializable(canonical_name="UserStashSQL", version=1)
class UserStash(ObjectStash[User]):
    @as_result(StashException, NotFoundException)
    def get_by_email(self, credentials: SyftVerifyKey, email: str) -> User:
        return self.get_one(
            credentials=credentials,
            filters={"email": email},
        ).unwrap()
```

```python
@serializable(canonical_name="DatasetStashSQL", version=1)
class DatasetStash(ObjectStash[Dataset]):
    @as_result(StashException, NotFoundException)
    def get_by_name(self, credentials: SyftVerifyKey, name: str) -> Dataset:
        return self.get_one(credentials=credentials, filters={"name": name}).unwrap()
```

Sources:
- [packages/syft/src/syft/service/user/user_stash.py:1-92]()
- [packages/syft/src/syft/service/dataset/dataset_stash.py:1-57]()
- [packages/syft/src/syft/service/action/action_store.py:1-135]()
- [packages/syft/src/syft/service/settings/settings_stash.py:1-12]()
- [packages/syft/src/syft/service/request/request_stash.py:1-32]()
- [packages/syft/src/syft/service/log/log_stash.py:1-10]()

## Permission System

The Document Store integrates with PySyft's permission system to control access to stored objects.

```mermaid
graph TD
    subgraph "Permission Components"
        AP["ActionPermission"]
        AOP["ActionObjectPermission"]
        Roles["ServiceRole"]
        StoragePerm["StoragePermission"]
    end
    
    subgraph "Object Stash Operations"
        Set["set()"]
        Get["get_by_uid()"]
        Update["update()"]
        Delete["delete_by_uid()"]
        FilterPerm["_apply_permission_filter()"]
        HasPerm["has_permission()"]
        AddPerm["add_permission()"]
    end
    
    AP -->|"defines types"| AOP
    AOP -->|"associates"| Roles
    
    Set -->|"uses"| AddPerm
    Get -->|"uses"| FilterPerm
    Update -->|"uses"| FilterPerm
    Delete -->|"uses"| FilterPerm
    
    FilterPerm -->|"checks"| AOP
    HasPerm -->|"verifies"| AOP
    AddPerm -->|"adds"| AOP
    
    AOP -->|"applies to"| StoragePerm
```

Key permission types include:
- `ActionObjectREAD`: Allows reading the object
- `ActionObjectWRITE`: Allows modifying the object
- `ActionObjectEXECUTE`: Allows executing code on the object
- `ActionObjectOWNER`: Grants full control over the object

Permissions are stored in the database alongside the objects, allowing fine-grained access control at the object level.

Sources:
- [packages/syft/src/syft/service/action/action_permissions.py:1-150]()
- [packages/syft/src/syft/store/db/stash.py:620-735]()

## Querying and Filtering

The Document Store provides a flexible query system for retrieving objects based on various criteria:

```python
# Simple query by field
user = user_stash.get_one(
    credentials=credentials,
    filters={"email": "example@domain.com"},
).unwrap()

# Query with operators
datasets = dataset_stash.get_all(
    credentials=credentials,
    filters={"name__contains": "medical"},
).unwrap()

# Query with multiple filters and sorting
logs = log_stash.get_all(
    credentials=credentials,
    filters={"level": "ERROR", "timestamp__gt": start_date},
    order_by="timestamp",
    sort_order="desc",
    limit=100,
).unwrap()
```

The query system uses a Django-inspired syntax for filters, with operators like:
- `eq` (equals, default)
- `contains` (contains a value)
- `gt`, `lt` (greater than, less than)
- And more depending on the database backend

Queries are built and executed using specialized query builders that translate the filter conditions into appropriate database queries:

```python
def filter(self, field: str, operator: str | FilterOperator, value: Any) -> Self:
    """Add a filter to the query.
    
    example usage:
    Query(User).filter("name", "eq", "Alice")
    Query(User).filter("friends", "contains", "Bob")
    """
    filter = self._create_filter_clause(self.table, field, operator, value)
    self.stmt = self.stmt.where(filter)
    return self
```

Sources:
- [packages/syft/src/syft/store/db/query.py:107-128]()
- [packages/syft/src/syft/store/db/stash.py:522-617]()

## Migration System

The Document Store integrates with PySyft's migration system, which allows for upgrading object schemas over time. This is crucial for maintaining backward compatibility while evolving the data model.

```python
@as_result(SyftException, NotFoundException)
def _migrate_objects(
    self,
    context: AuthedServiceContext,
    migration_objects: dict[type[SyftObject], list[SyftObject]],
) -> list[SyftObject]:
    migrated_objects = []

    for klass, objects in migration_objects.items():
        canonical_name = klass.__canonical_name__
        latest_version = SyftObjectRegistry.get_latest_version(canonical_name)

        # Migrate data for objects in document store
        logger.info(
            f"Migrating data for: {canonical_name} table to version {latest_version}"
        )
        for object in objects:
            try:
                migrated_value = object.migrate_to(latest_version, context)
                migrated_objects.append(migrated_value)
            except Exception:
                raise SyftException(
                    public_message=f"Failed to migrate data to {klass} for qk {klass.__version__}: {object.id}"
                )
    return migrated_objects
```

Sources:
- [packages/syft/src/syft/service/migration/migration_service.py:317-342]()
- [packages/syft/src/syft/service/migration/object_migration_state.py:42-62]()

## Conclusion

The Document Store is a foundational component of PySyft's architecture, providing a flexible and extensible storage system for various types of objects. Its abstracted design allows for different database backends while maintaining a consistent interface for the rest of the system.

Key strengths of the Document Store include:
- Abstraction over different storage technologies
- Integrated permission system
- Flexible querying capabilities
- Support for migrations to handle evolving data schemas
- Specialized stashes for different service domains

By understanding the Document Store, developers can better comprehend how data flows through the PySyft system and how to effectively work with different types of persistent data.

---

# Page: Blob Storage

# Blob Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/api/0.8/00-load-data.ipynb](notebooks/api/0.8/00-load-data.ipynb)
- [notebooks/api/0.8/01-submit-code.ipynb](notebooks/api/0.8/01-submit-code.ipynb)
- [notebooks/api/0.8/02-review-code-and-approve.ipynb](notebooks/api/0.8/02-review-code-and-approve.ipynb)
- [notebooks/api/0.8/03-data-scientist-download-result.ipynb](notebooks/api/0.8/03-data-scientist-download-result.ipynb)
- [notebooks/api/0.8/05-custom-policy.ipynb](notebooks/api/0.8/05-custom-policy.ipynb)
- [notebooks/api/0.8/06-multiple-code-requests.ipynb](notebooks/api/0.8/06-multiple-code-requests.ipynb)
- [notebooks/api/0.8/09-blob-storage.ipynb](notebooks/api/0.8/09-blob-storage.ipynb)
- [notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb](notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb)
- [notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb](notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb)
- [notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb](notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb)
- [notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb](notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb)
- [notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb](notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb](notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb)
- [notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb](notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb](notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb)
- [packages/syft/src/syft/serde/json_serde.py](packages/syft/src/syft/serde/json_serde.py)
- [packages/syft/src/syft/service/action/numpy.py](packages/syft/src/syft/service/action/numpy.py)
- [packages/syft/src/syft/service/action/pandas.py](packages/syft/src/syft/service/action/pandas.py)
- [packages/syft/src/syft/service/blob_storage/service.py](packages/syft/src/syft/service/blob_storage/service.py)
- [packages/syft/src/syft/service/blob_storage/stash.py](packages/syft/src/syft/service/blob_storage/stash.py)
- [packages/syft/src/syft/store/blob_storage/__init__.py](packages/syft/src/syft/store/blob_storage/__init__.py)
- [packages/syft/src/syft/store/blob_storage/on_disk.py](packages/syft/src/syft/store/blob_storage/on_disk.py)
- [packages/syft/src/syft/store/blob_storage/seaweedfs.py](packages/syft/src/syft/store/blob_storage/seaweedfs.py)
- [packages/syft/src/syft/store/linked_obj.py](packages/syft/src/syft/store/linked_obj.py)
- [packages/syft/src/syft/types/blob_storage.py](packages/syft/src/syft/types/blob_storage.py)
- [packages/syft/src/syft/types/uid.py](packages/syft/src/syft/types/uid.py)

</details>



Blob Storage is PySyft's system for storing and retrieving large binary objects (blobs), such as files, models, and serialized objects. This module provides interfaces for storing, retrieving, and managing binary data across different storage backends while ensuring proper access controls and data privacy.

For document-based storage of structured data, see [Document Store](#5.1).

## Overview

The Blob Storage system sits within PySyft's storage infrastructure, acting as the binary data counterpart to the Document Store. It provides abstracted interfaces for different storage backends while maintaining consistent privacy and security controls.

```mermaid
graph TD
    Client["Client Application"] --> API["PySyft API"]
    API --> BlobService["BlobStorageService"]
    BlobService --> BlobClient["BlobStorageClient"]
    BlobClient --> BlobConnection["BlobStorageConnection"]
    BlobConnection --> Storage1["Local Disk Storage"]
    BlobConnection --> Storage2["SeaweedFS Storage"]
    BlobConnection --> Storage3["Azure Blob Storage"]
    
    BlobStash["BlobStorageStash"] --> DB[(Database)]
    BlobService --> BlobStash
```

Sources: [packages/syft/src/syft/store/blob_storage/__init__.py](), [packages/syft/src/syft/service/blob_storage/service.py](), [packages/syft/src/syft/store/blob_storage/seaweedfs.py](), [packages/syft/src/syft/store/blob_storage/on_disk.py]()

## Core Concepts

### Storage Architecture

PySyft's Blob Storage follows a client-connection pattern where:

1. The `BlobStorageClient` is configured with a specific backend (local disk, SeaweedFS, etc.)
2. The client creates a `BlobStorageConnection` to handle actual file operations
3. Metadata about blobs is stored in a `BlobStorageStash` (database)
4. Actual binary data is stored in the configured storage backend

This separation allows PySyft to support multiple storage backends while maintaining a consistent API.

```mermaid
classDiagram
    class BlobStorageClient {
        +config: BlobStorageClientConfig
        +connect(): BlobStorageConnection
    }
    
    class BlobStorageConnection {
        +read(fp, type_): BlobRetrieval
        +allocate(obj): SecureFilePathLocation
        +write(obj): BlobDeposit
        +delete(fp): bool
    }
    
    class BlobStorageService {
        +stash: BlobStorageStash
        +read(uid): BlobRetrieval
        +allocate(obj): BlobDeposit
        +write_to_disk(uid, data)
        +delete(uid)
    }
    
    class BlobStorageEntry {
        +id: UID
        +location: SecureFilePathLocation
        +type_: type
        +file_size: int
        +uploaded_by: SyftVerifyKey
    }
    
    BlobStorageClient ..> BlobStorageConnection: creates
    BlobStorageService --> BlobStorageClient: uses
    BlobStorageConnection ..> BlobRetrieval: returns
    BlobStorageConnection ..> BlobDeposit: returns
    BlobStorageService --> BlobStorageStash: manages
    BlobStorageStash --> BlobStorageEntry: stores
```

Sources: [packages/syft/src/syft/store/blob_storage/__init__.py:228-265](), [packages/syft/src/syft/service/blob_storage/service.py:38-256]()

### Data Flow

The Blob Storage system handles two primary operations:

#### Write Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as PySyft API
    participant BlobService as BlobStorageService
    participant BlobClient as BlobStorageClient
    participant Storage as Storage Backend
    participant Stash as BlobStorageStash

    Client->>API: Write binary data
    API->>BlobService: allocate(CreateBlobStorageEntry)
    BlobService->>BlobClient: connect()
    BlobService->>BlobClient: allocate(obj)
    BlobClient->>Storage: Allocate space
    Storage-->>BlobClient: Location
    BlobClient-->>BlobService: SecureFilePathLocation
    BlobService->>BlobClient: write(BlobStorageEntry)
    BlobClient-->>BlobService: BlobDeposit
    BlobService->>Stash: store metadata
    BlobService-->>API: BlobDeposit
    API-->>Client: BlobDeposit
    Client->>BlobDeposit: write(data)
    BlobDeposit->>Storage: Store binary data
```

Sources: [packages/syft/src/syft/store/blob_storage/__init__.py:26-34](), [packages/syft/src/syft/service/blob_storage/service.py:196-242]()

#### Read Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as PySyft API
    participant BlobService as BlobStorageService
    participant BlobClient as BlobStorageClient
    participant Storage as Storage Backend
    participant Stash as BlobStorageStash

    Client->>API: read(blob_storage_entry_id)
    API->>BlobService: read(uid)
    BlobService->>Stash: get_by_uid(uid)
    Stash-->>BlobService: BlobStorageEntry
    BlobService->>BlobClient: connect()
    BlobService->>BlobClient: read(location, type_)
    BlobClient->>Storage: Retrieve data
    Storage-->>BlobClient: Data
    BlobClient-->>BlobService: BlobRetrieval
    BlobService-->>API: BlobRetrieval
    API-->>Client: BlobRetrieval
    Client->>BlobRetrieval: read()
    BlobRetrieval-->>Client: SyftObject or raw data
```

Sources: [packages/syft/src/syft/store/blob_storage/__init__.py:35-41](), [packages/syft/src/syft/service/blob_storage/service.py:182-194]()

## Core Components

### BlobStorageClient

The `BlobStorageClient` is responsible for establishing connections to specific storage backends. It's configured with a `BlobStorageClientConfig` that contains backend-specific settings.

```python
blob_storage_client = blob_storage_client_cls(config=blob_storage_client_config)
with blob_storage_client as conn:
    conn.read(...)
```

Sources: [packages/syft/src/syft/store/blob_storage/__init__.py:228-261]()

### BlobStorageConnection

The `BlobStorageConnection` handles the actual file operations. It's created by a `BlobStorageClient` and provides methods to read, write, allocate space for, and delete files.

```python
def read(self, fp: SecureFilePathLocation, type_: type | None) -> BlobRetrieval:
    # Implementation depends on storage backend
    
def allocate(self, obj: CreateBlobStorageEntry) -> SecureFilePathLocation:
    # Implementation depends on storage backend
    
def write(self, obj: BlobStorageEntry) -> BlobDeposit:
    # Implementation depends on storage backend
    
def delete(self, fp: SecureFilePathLocation) -> bool:
    # Implementation depends on storage backend
```

Sources: [packages/syft/src/syft/store/blob_storage/__init__.py:233-250]()

### BlobRetrieval

The `BlobRetrieval` handles retrieving data from blob storage. There are two main implementations:

1. `SyftObjectRetrieval`: For retrieving serialized Syft objects
2. `BlobRetrievalByURL`: For retrieving blobs via URL (e.g., from remote storage)

Sources: [packages/syft/src/syft/store/blob_storage/__init__.py:82-213]()

### BlobDeposit

The `BlobDeposit` handles writing data to blob storage. It contains a reference to the `BlobStorageEntry` and provides a `write` method for uploading data.

Sources: [packages/syft/src/syft/store/blob_storage/__init__.py:216-226](), [packages/syft/src/syft/store/blob_storage/on_disk.py:27-45](), [packages/syft/src/syft/store/blob_storage/seaweedfs.py:57-177]()

### BlobFile

The `BlobFile` represents a file stored in blob storage. It provides methods for reading and uploading files.

```python
# Upload a file to blob storage
blob_file = BlobFile.upload_from_path(path="my_file.txt", client=datasite_client)

# Read a file from blob storage
data = blob_file.read()

# Stream a file line by line
for line in blob_file.iter_lines():
    print(line)
```

Sources: [packages/syft/src/syft/types/blob_storage.py:53-175]()

## Storage Backends

PySyft supports multiple storage backends through different implementations of the `BlobStorageClient` and `BlobStorageConnection` interfaces:

### Local Disk Storage

The simplest storage backend that stores files on the local filesystem.

```mermaid
graph TD
    OnDiskClient["OnDiskBlobStorageClient"] --> OnDiskConnection["OnDiskBlobStorageConnection"]
    OnDiskConnection --> LocalFS["Local Filesystem"]
    
    OnDiskClient -- "configures" --> OnDiskConfig["OnDiskBlobStorageClientConfig"]
    OnDiskConfig -- "specifies" --> BaseDir["base_directory: Path"]
```

Sources: [packages/syft/src/syft/store/blob_storage/on_disk.py]()

### SeaweedFS Storage

SeaweedFS is a distributed file system that provides better scalability and resilience than local storage.

```mermaid
graph TD
    SeaweedClient["SeaweedFSClient"] --> SeaweedConnection["SeaweedFSConnection"]
    SeaweedConnection --> SeaweedFS["SeaweedFS"]
    
    SeaweedClient -- "configures" --> SeaweedConfig["SeaweedFSClientConfig"]
    SeaweedConfig -- "specifies" --> ConfigParams["host, port, access_key, secret_key, region, default_bucket_name"]
```

SeaweedFS provides additional capabilities:
- Multipart uploads for large files
- Presigned URLs for direct access
- Bucket-based organization

Sources: [packages/syft/src/syft/store/blob_storage/seaweedfs.py]()

### Azure Blob Storage

PySyft also supports Azure Blob Storage, which can be mounted via the `mount_azure` method in the `BlobStorageService`.

Sources: [packages/syft/src/syft/service/blob_storage/service.py:53-131](), [packages/syft/src/syft/types/blob_storage.py:250-279]()

## BlobStorage Service

The `BlobStorageService` provides high-level methods for interacting with blob storage and is typically accessed through the PySyft API:

```python
# Get all blob storage entries
entries = api.services.blob_storage.get_all()

# Read a blob by ID
blob_retrieval = api.services.blob_storage.read(blob_storage_entry_id)
data = blob_retrieval.read()

# Allocate space for a new blob
create_entry = CreateBlobStorageEntry.from_path(file_path)
blob_deposit = api.services.blob_storage.allocate(create_entry)

# Write data to the allocated space
blob_deposit.write(data)

# Delete a blob
api.services.blob_storage.delete(blob_storage_entry_id)
```

Sources: [packages/syft/src/syft/service/blob_storage/service.py:38-334]()

## Integration with PySyft Components

### Uploading SyftObjects

The BlobStorage system can store serialized SyftObjects:

```python
# Create a blob storage entry for a SyftObject
create_blob_storage_entry = CreateBlobStorageEntry.from_obj(obj)

# Allocate space for the object
blob_deposit = api.services.blob_storage.allocate(create_blob_storage_entry)

# Serialize and store the object
blob_deposit.write(sy.serialize(user_object, to_bytes=True))
```

Sources: [packages/syft/src/syft/store/blob_storage/__init__.py:26-34]()

### Retrieving SyftObjects

```python
# Get a BlobRetrieval object
blob_retrieval = api.services.blob_storage.read(blob_storage_entry_id)

# Retrieve and deserialize the object
syft_object = blob_retrieval.read()
```

Sources: [packages/syft/src/syft/store/blob_storage/__init__.py:35-41]()

### Working with Datasets

Blob Storage integrates with PySyft's Dataset functionality to store and retrieve large files, as demonstrated in the notebook examples:

```python
# Upload files to blob storage
data_ptr = datasite_client.upload_files([file1, file2])

# Create a dataset with blob files
ds = sy.Dataset(
    name="my dataset",
    asset_list=[sy.Asset(name="data", data=data_ptr, mock=sy.ActionObject.empty())],
)

# Upload the dataset
datasite_client.upload_dataset(ds)
```

Sources: [notebooks/api/0.8/09-blob-storage.ipynb:92-123]()

## File Operations

### Uploading Files

```python
# Upload a single file
file_ptr = datasite_client.upload_files(file_path)

# Upload multiple files
data_ptr = datasite_client.upload_files([file1, file2])
```

Sources: [notebooks/api/0.8/09-blob-storage.ipynb:92-96](), [notebooks/api/0.8/09-blob-storage.ipynb:130-131]()

### Reading Files

```python
# Read file contents
data = file_ptr.read()

# Streaming large files line by line
for line in file_ptr.iter_lines():
    # Process each line
    pass
```

Sources: [notebooks/api/0.8/09-blob-storage.ipynb:101-102](), [notebooks/api/0.8/09-blob-storage.ipynb:139-145]()

### JSON/JSONL File Processing

The Blob Storage system also provides convenient methods for working with structured text files like JSON and JSONL:

```python
# Process JSON Lines file
for y in file_ptr.iter_lines():
    data = json.loads(y)
    # Process data
```

Sources: [notebooks/api/0.8/09-blob-storage.ipynb:139-145]()

## Running Computations on Blob Files

PySyft's code execution framework can be used with blob files:

```python
@sy.syft_function_single_use(files=data_ptr)
def process_files(files):
    # Process files
    a_file, b_file = files
    data_1 = json.loads(a_file.read())
    data_2 = json.loads(b_file.read())
    res = data_1["x"] + data_2["x"]
    return res
```

Sources: [notebooks/api/0.8/09-blob-storage.ipynb:188-198]()

## Implementation Details

### BlobStorageEntries and Metadata

The `BlobStorageEntry` type stores metadata about blob files, including:
- Location of the file
- File size
- Content type
- Upload information

Metadata is stored in the `BlobStorageStash`, which is a database-backed storage system.

```mermaid
classDiagram
    class BlobStorageEntry {
        +id: UID
        +location: SecureFilePathLocation
        +type_: type
        +mimetype: str
        +file_size: int
        +no_lines: int
        +uploaded_by: SyftVerifyKey
        +created_at: DateTime
        +bucket_name: str
    }
    
    class BlobStorageMetadata {
        +type_: type
        +mimetype: str
        +file_size: int
        +no_lines: int
    }
    
    class CreateBlobStorageEntry {
        +id: UID
        +type_: type
        +mimetype: str
        +file_size: int
        +extensions: list[str]
        +from_obj(obj)
        +from_path(fp)
    }
    
    BlobStorageEntry --> BlobStorageMetadata: to()
    CreateBlobStorageEntry ..> BlobStorageEntry: creates
```

Sources: [packages/syft/src/syft/types/blob_storage.py:283-370]()

### Secure File Paths

The `SecureFilePathLocation` represents the location of a file in blob storage. There are different implementations for different storage backends:

- `SecureFilePathLocation`: Base class for file locations
- `SeaweedSecureFilePathLocation`: For SeaweedFS storage
- `AzureSecureFilePathLocation`: For Azure Blob Storage

Sources: [packages/syft/src/syft/types/blob_storage.py:198-279]()

## Performance Considerations

### Large File Handling

For large files, PySyft provides streaming capabilities to avoid loading the entire file into memory:

```python
# Stream a file line by line
for line in blob_file.iter_lines():
    # Process each line without loading the entire file
    pass
```

Sources: [packages/syft/src/syft/types/blob_storage.py:110-172]()

### Multipart Uploads

The SeaweedFS implementation supports multipart uploads for large files, which improves reliability and performance:

```python
# Multipart upload is handled automatically for large files
blob_deposit.write(large_data)
```

Sources: [packages/syft/src/syft/store/blob_storage/seaweedfs.py:259-316]()

## Extending Blob Storage

To implement a custom storage backend, you need to create:

1. A `BlobStorageClientConfig` subclass with your configuration parameters
2. A `BlobStorageClient` subclass that creates connections
3. A `BlobStorageConnection` implementation that handles file operations
4. Any necessary implementations of `BlobDeposit` and `SecureFilePathLocation`

Sources: [packages/syft/src/syft/store/blob_storage/on_disk.py](), [packages/syft/src/syft/store/blob_storage/seaweedfs.py]()

---

# Page: Policy System

# Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/api/0.8/00-load-data.ipynb](notebooks/api/0.8/00-load-data.ipynb)
- [notebooks/api/0.8/01-submit-code.ipynb](notebooks/api/0.8/01-submit-code.ipynb)
- [notebooks/api/0.8/02-review-code-and-approve.ipynb](notebooks/api/0.8/02-review-code-and-approve.ipynb)
- [notebooks/api/0.8/03-data-scientist-download-result.ipynb](notebooks/api/0.8/03-data-scientist-download-result.ipynb)
- [notebooks/api/0.8/05-custom-policy.ipynb](notebooks/api/0.8/05-custom-policy.ipynb)
- [notebooks/api/0.8/06-multiple-code-requests.ipynb](notebooks/api/0.8/06-multiple-code-requests.ipynb)
- [notebooks/api/0.8/09-blob-storage.ipynb](notebooks/api/0.8/09-blob-storage.ipynb)
- [notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb](notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb)
- [notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb](notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb)
- [notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb](notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb)
- [notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb](notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb)
- [notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb](notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb](notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb)
- [notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb](notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb](notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb)
- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



The Policy System is a foundational security component in PySyft that governs code execution and data access. It provides mechanisms to control what data a function can access (via Input Policies) and what results can be returned (via Output Policies). This system is essential for maintaining privacy and security when executing user-submitted code on sensitive data.

For information about specific policy types, see [Input Policies](#6.1) and [Output Policies](#6.2).

## Policy System Architecture

The policy system acts as a security layer between user code and private data. Policies define constraints that are enforced during code execution and must be approved by data owners before code can access private data.

```mermaid
flowchart TD
    subgraph "Data Scientist"
        DS["Data Scientist"]
        Code["Python Code"]
    end

    subgraph "PySyft Policy System"
        InputPolicy["Input Policy"]
        OutputPolicy["Output Policy"]
        ValidationEngine["Policy Validation Engine"]
    end

    subgraph "Execution"
        CodeExec["Code Execution"]
    end

    subgraph "Data Owner"
        DO["Data Owner"]
        Review["Policy Review"]
    end

    subgraph "Private Data"
        Data["Sensitive Data"]
    end

    DS -->|"Submit"| Code
    Code -->|"Attached to"| InputPolicy
    Code -->|"Attached to"| OutputPolicy
    
    InputPolicy -->|"Reviewed by"| DO
    OutputPolicy -->|"Reviewed by"| DO
    DO -->|"Approve/Deny"| Review
    
    InputPolicy -->|"Validates data access"| ValidationEngine
    OutputPolicy -->|"Validates results"| ValidationEngine
    
    ValidationEngine -->|"Controls access"| CodeExec
    CodeExec -->|"Access if approved"| Data
    
    ValidationEngine -->|"Filters results"| DS
```

The diagram illustrates how policies serve as the gatekeepers for both input to and output from user code execution.

Sources: [packages/syft/src/syft/service/policy/policy.py:119-174](). [packages/syft/src/syft/service/code/user_code.py:668-684](), [packages/syft/src/syft/service/code/user_code.py:722-749]()

## Core Policy Types

PySyft implements a hierarchy of policy classes to control different aspects of data access and result disclosure:

```mermaid
classDiagram
    Policy <|-- InputPolicy
    Policy <|-- OutputPolicy
    InputPolicy <|-- ExactMatch
    InputPolicy <|-- EmpyInputPolicy
    OutputPolicy <|-- SingleExecutionExactOutput
    Policy <|-- UserPolicy
    UserPolicy <|-- CustomInputPolicy 
    UserPolicy <|-- CustomOutputPolicy

    class Policy {
        +id: UID
        +init_kwargs: dict
    }
    
    class InputPolicy {
        +is_valid()
        +filter_kwargs()
    }
    
    class OutputPolicy {
        +is_valid()
        +filter_return_values()
    }
    
    class ExactMatch {
        +is_valid()
        +filter_kwargs()
    }

    class SingleExecutionExactOutput {
        +output_readers: list
        +is_valid()
    }
    
    class UserPolicy {
        +code: str
        +validate()
    }

    class CustomInputPolicy {
        +is_valid()
        +filter_kwargs()
    }

    class CustomOutputPolicy {
        +is_valid()
        +filter_return_values()
    }
```

The diagram shows the inheritance relationships between different policy types in the system.

Sources: [packages/syft/src/syft/service/policy/policy.py:120-459]()

### The `Policy` Base Class

The `Policy` class is the foundation of the policy system, providing core functionality for all policy types. It has the following key attributes:

- `id`: A unique identifier for the policy
- `init_kwargs`: A dictionary containing initialization parameters

Sources: [packages/syft/src/syft/service/policy/policy.py:120-172]()

## Policy Implementation in Code Execution

When user code is submitted to a PySyft domain, it must include both input and output policies. These policies are validated during various stages of the code execution process:

```mermaid
sequenceDiagram
    participant DS as Data Scientist
    participant UC as UserCode
    participant IP as InputPolicy
    participant Execution as Code Execution
    participant OP as OutputPolicy
    participant DO as Data Owner
    
    DS->>UC: Submit code with policies
    UC->>DO: Request code review
    DO->>IP: Review input policy
    DO->>OP: Review output policy
    DO->>UC: Approve/deny execution
    
    Note over UC,OP: If approved, execution begins
    
    UC->>IP: Validate input arguments
    IP->>UC: Return filtered inputs
    UC->>Execution: Execute with filtered inputs
    Execution->>OP: Validate output results
    OP->>DS: Return filtered results
```

This sequence diagram shows how policies are enforced during the code execution lifecycle.

Sources: [packages/syft/src/syft/service/code/user_code_service.py:177-196](), [packages/syft/src/syft/service/action/action_service.py:348-414]()

### Input Policy Validation

Input policies control what data a function can access. Before code executes, the input policy checks the requested data against access rules. The `is_valid` method validates inputs, and the `filter_kwargs` method controls what data is passed to the function.

```
def _user_code_execute(self, context, code_item, kwargs, result_id=None):
    # Input policy validation
    input_policy = code_item.get_input_policy(context)
    if not override_execution_permission:
        if input_policy is None:
            if not code_item.is_output_policy_approved(context).unwrap():
                raise SyftException(
                    public_message="Execution denied: Your code is waiting for approval"
                )
            raise SyftException(
                public_message=f"No input policy defined for user code: {code_item.id}"
            )

        # validate input policy, raises if not valid
        input_policy.is_valid(
            context=context,
            usr_input_kwargs=kwargs,
        )

        # Filter input kwargs based on policy
        filtered_kwargs = input_policy.filter_kwargs(
            kwargs=kwargs,
            context=context,
        )
```

Sources: [packages/syft/src/syft/service/action/action_service.py:348-389]()

### Output Policy Validation

Output policies control what results can be returned to the user. After code execution, the output policy validates and potentially filters the results before they are returned to the user.

The execution results are stored through the `store_execution_output` method, which checks if the output policy is approved:

```python
def store_execution_output(self, context, outputs, job_id=None, input_ids=None):
    is_admin = context.role == ServiceRole.ADMIN
    
    output_policy = self.get_output_policy(context)
    
    if output_policy is None and not is_admin:
        raise SyftException(
            public_message="You must wait for the output policy to be approved"
        )
    
    output_ids = filter_only_uids(outputs)
    return context.server.services.output.create(
        context,
        user_code_id=self.id,
        output_ids=output_ids,
        executing_user_verify_key=self.user_verify_key,
        job_id=job_id,
        output_policy_id=self.output_policy_id,
        input_ids=input_ids,
    )
```

Sources: [packages/syft/src/syft/service/code/user_code.py:804-830]()

## Standard Policies

PySyft includes several standard policy implementations:

### Standard Input Policies

1. **ExactMatch**: Ensures that code can only access exactly the data specified in the policy. This is the most common input policy used for data access control.

2. **EmpyInputPolicy**: A minimal input policy used when no specific input validation is needed.

Sources: [packages/syft/src/syft/service/policy/policy.py:459-550]()

### Standard Output Policies

1. **SingleExecutionExactOutput**: Ensures that only the exact outputs from a single execution can be returned to the user.

2. **Constant**: Can be used to define constant values within policies.

Sources: [packages/syft/src/syft/service/policy/policy.py:551-630]()

## Policy Usage in Code Submission

Policies are associated with user code through the `@syft_function` decorator:

```python
@sy.syft_function(
    input_policy=sy.ExactMatch(),
    output_policy=sy.SingleExecutionExactOutput()
)
def analyze_health_data(patient_data):
    # Function that analyzes private patient data
    return results
```

When this function is submitted, both the code and its associated policies are sent to the server for review by data owners.

Sources: [notebooks/api/0.8/01-submit-code.ipynb:112-122]()

## Policy Validation Process

The policy validation process involves several steps:

1. **Policy Initialization**: When a policy is created, it is initialized with parameters specifying constraints.

2. **Policy Review**: Data owners review policies to ensure they maintain data privacy.

3. **Pre-execution Validation**: Before code executes, input policies validate access requests.

4. **Post-execution Validation**: After code executes, output policies validate the results.

5. **Result Filtering**: Output policies may filter or transform results before they are returned.

Sources: [packages/syft/src/syft/service/action/action_service.py:348-414](), [packages/syft/src/syft/service/code/user_code.py:804-830]()

## Custom Policies

For advanced use cases, PySyft allows creating custom policies by subclassing `UserPolicy`. These policies can implement custom validation logic through Python code that is reviewed by data owners.

```mermaid
flowchart TD
    subgraph "Custom Policy Creation"
        UF["User-defined Function"]
        CP["Custom Policy Class"]
        PC["Policy Code"]
    end
    
    subgraph "Policy Validation"
        PR["Policy Review"]
        FE["Function Execution"]
        PV["Policy Validation"]
    end
    
    UF -->|"Attached to"| CP
    CP -->|"Contains"| PC
    
    CP -->|"Submitted for"| PR
    PR -->|"If approved"| FE
    FE -->|"Constrained by"| PV
    PV -->|"Uses"| PC
```

Sources: [packages/syft/src/syft/service/policy/policy.py:633-1055](), [notebooks/api/0.8/05-custom-policy.ipynb:102-160]()

### Custom Input Policy Example

Here's an example of a custom input policy from the provided notebook:

```python
@sy.syft_function(
    input_policy=sy.CustomInputPolicy(
"""
def is_valid(context, inputs):
    # Check if 'data' is in inputs and is a numpy array
    if 'data' in inputs and hasattr(inputs['data'], 'shape'):
        # Only allow small arrays (e.g., less than 1000 elements)
        if inputs['data'].size < 1000:
            return sy.InputPolicyValidEnum.VALID
    return sy.InputPolicyValidEnum.INVALID

def filter_kwargs(kwargs, context):
    return kwargs
"""
    ),
    output_policy=sy.SingleExecutionExactOutput()
)
def analyze_small_array(data):
    # Function can only be called with arrays smaller than 1000 elements
    return data.mean()
```

This policy only allows execution if the input numpy array has fewer than 1000 elements.

Sources: [notebooks/api/0.8/05-custom-policy.ipynb:160-184]()

### Custom Output Policy Example

Similarly, custom output policies can control what results are returned:

```python
@sy.syft_function(
    input_policy=sy.ExactMatch(),
    output_policy=sy.CustomOutputPolicy(
"""
def is_valid(context, return_value):
    # Only allow returning positive numbers
    if isinstance(return_value, (int, float)) and return_value >= 0:
        return sy.OutputPolicyValidEnum.VALID
    return sy.OutputPolicyValidEnum.INVALID

def filter_return_values(context, return_value):
    # If negative, return 0 instead
    if isinstance(return_value, (int, float)) and return_value < 0:
        return 0
    return return_value
"""
    )
)
def compute_result(data):
    # Even if this returns a negative number, the policy will convert it to 0
    return data.mean()
```

This policy ensures that only non-negative numbers are returned, and converts negative results to 0.

Sources: [notebooks/api/0.8/05-custom-policy.ipynb:186-210]()

## Integration with Request System

Policies are an integral part of the PySyft request system. When code with policies is submitted, a request is created for data owners to review:

```mermaid
flowchart TD
    DS["Data Scientist"] -->|"Submit code"| UC["UserCode"]
    UC --> IP["Input Policy"]
    UC --> OP["Output Policy"]
    
    IP --> Req["Request"]
    OP --> Req
    
    Req -->|"Reviewed by"| DO["Data Owner"]
    DO -->|"Approve/Deny"| Status["Request Status"]
    
    Status -->|"If approved"| Exec["Code Execution"]
    Exec -->|"Returns results to"| DS
```

The Request object contains links to the user code and its associated policies, which data owners review before approving or denying execution.

Sources: [packages/syft/src/syft/service/request/request.py:339-606](), [packages/syft/src/syft/service/code/user_code.py:147-170]()

## Conclusion

The Policy System is a critical component of PySyft's privacy-preserving architecture. It enables fine-grained control over data access and result disclosure, ensuring that sensitive data remains protected even when external users submit code for execution. Through both standard and custom policies, data owners can enforce precise constraints on how their data is used while still enabling valuable analysis.

By requiring explicit approval of policies before code execution, the system maintains the principle of "privacy by design," making it suitable for collaborative data science on sensitive datasets across organizational boundaries.

---

# Page: Input Policies

# Input Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/api/0.8/00-load-data.ipynb](notebooks/api/0.8/00-load-data.ipynb)
- [notebooks/api/0.8/01-submit-code.ipynb](notebooks/api/0.8/01-submit-code.ipynb)
- [notebooks/api/0.8/02-review-code-and-approve.ipynb](notebooks/api/0.8/02-review-code-and-approve.ipynb)
- [notebooks/api/0.8/03-data-scientist-download-result.ipynb](notebooks/api/0.8/03-data-scientist-download-result.ipynb)
- [notebooks/api/0.8/05-custom-policy.ipynb](notebooks/api/0.8/05-custom-policy.ipynb)
- [notebooks/api/0.8/06-multiple-code-requests.ipynb](notebooks/api/0.8/06-multiple-code-requests.ipynb)
- [notebooks/api/0.8/09-blob-storage.ipynb](notebooks/api/0.8/09-blob-storage.ipynb)
- [notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb](notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb)
- [notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb](notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb)
- [notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb](notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb)
- [notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb](notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb)
- [notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb](notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb](notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb)
- [notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb](notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb](notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb)
- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



Input policies are a core security mechanism in PySyft that control and validate what data a function can access during execution. They serve as gatekeepers that determine whether requested data inputs are allowed, and filter or transform arguments before code execution. Input policies work alongside output policies (see [Output Policies](#6.2)) to create a comprehensive privacy and security framework for executing code on private data.

## Purpose and Scope

This document covers:
- The architecture and functionality of input policies
- Built-in input policy types and their usage
- How input policies are applied during code execution
- Creating and using custom input policies
- Relationship with the overall PySyft security model

Input policies are the first line of defense in the secure execution pipeline, while output policies (covered in [Output Policies](#6.2)) control what results can be returned after execution, and custom policies (covered in [Custom Policies](#6.3)) provide more advanced policy implementations.

## Input Policy Architecture

Input policies in PySyft are implemented through a class hierarchy with a base `InputPolicy` class that defines the core functionality.

```mermaid
classDiagram
    class InputPolicy {
        +has_safe_serde: bool
        +is_valid(context, usr_input_kwargs): InputPolicyValidEnum
        +filter_kwargs(kwargs, context): dict
    }
    
    InputPolicy <|-- ExactMatch
    InputPolicy <|-- EmpyInputPolicy
    InputPolicy <|-- CustomInputPolicy
    
    class ExactMatch {
        +init_kwargs: dict
        +is_valid()
        +filter_kwargs()
    }
    
    class CustomInputPolicy {
        +state: dict
        +code: str
        +is_valid()
        +filter_kwargs()
        +transform_kwargs()
    }
    
    class EmpyInputPolicy {
        +is_valid()
        +filter_kwargs()
    }
    
    class UserCode {
        +input_policy_type: type[InputPolicy]
        +input_policy_init_kwargs: dict
        +input_policy_state: bytes
        +get_input_policy(): InputPolicy
    }
    
    UserCode --> InputPolicy: uses
```

### Core Components

1. **InputPolicy**: The base class that defines the interface all input policies must implement
2. **Standard Policies**: Built-in policies like `ExactMatch` for common use cases
3. **Custom Policies**: User-defined policies for specialized logic
4. **Validation Enum**: `InputPolicyValidEnum` to indicate if inputs are valid or invalid

Sources:
[packages/syft/src/syft/service/policy/policy.py:73-76]()
[packages/syft/src/syft/service/code/user_code.py:494-496]()

## Input Policy Flow in Code Execution

The following diagram shows how input policies are integrated into the code execution flow:

```mermaid
flowchart TD
    subgraph "Code Submission"
        CodeSubmit["Data Scientist\nSubmits Code"] --> CodeCreate["Create UserCode\nWith Input Policy"]
        CodeCreate --> PolicyAttach["Attach Input Policy\nto UserCode"]
        PolicyAttach --> CodeReview["Data Owner\nReviews Code"]
    end
    
    subgraph "Execution Time"
        ExecRequest["Execution Request\nWith Arguments"] --> ValidationPhase["Input Policy Validation Phase"]
        ValidationPhase --> ValidCheck{"is_valid()?"}
        ValidCheck -->|"Yes"| FilterPhase["Filter Arguments\nfilter_kwargs()"]
        ValidCheck -->|"No"| ExecError["Raise\nPermission Error"]
        
        FilterPhase --> TransformPhase["Optional Transform\ntransform_kwargs()"]
        TransformPhase --> Execute["Execute Code\nWith Filtered Arguments"]
        Execute --> OutputPolicy["Apply Output Policy"]
        OutputPolicy --> Return["Return Results"]
    end
    
    CodeReview -->|"Approved"| ExecRequest
```

During execution, the input policy performs three main functions:

1. **Validation**: Checks if the provided arguments are allowed to be used
2. **Filtering**: Extracts and retrieves the actual data objects from the arguments
3. **Transformation** (optional): Applies any necessary transformations to the inputs

Sources:
[packages/syft/src/syft/service/action/action_service.py:348-390]()
[packages/syft/src/syft/service/code/user_code_service.py:177-205]()

## Standard Input Policies

PySyft provides several built-in input policies for common use cases:

### ExactMatch

The `ExactMatch` policy ensures that only exactly specified inputs can be used. This is the most common input policy and is often used in conjunction with `sy.syft_function` decorator.

When using `ExactMatch`, the policy stores a mapping of server identities to input arguments, and only allows execution with those exact arguments.

### EmpyInputPolicy

A minimal input policy that doesn't allow any inputs. This is rarely used directly.

### Constant

Not a policy itself but used within input policies to represent constant values that don't need to be retrieved from a data source.

Sources:
[packages/syft/src/syft/service/policy/policy.py:435-517]()
[packages/syft/src/syft/service/code/user_code.py:667-706]()

## Input Policy Implementation in UserCode

The `UserCode` class serves as the container for user-submitted code and its associated policies. It stores:

1. `input_policy_type`: The class of the input policy
2. `input_policy_init_kwargs`: Parameters for initializing the policy
3. `input_policy_state`: Serialized state of the policy

The `get_input_policy` method retrieves or initializes the input policy:

```mermaid
sequenceDiagram
    participant C as Client
    participant UC as UserCode
    participant IP as InputPolicy
    participant DB as Server Storage
    
    C->>UC: Submit code with input policy
    UC->>UC: Store input_policy_type and kwargs
    
    C->>UC: Execute code
    UC->>UC: get_input_policy()
    
    alt Input Policy State Exists
        UC->>UC: Deserialize policy from state
    else State Doesn't Exist
        UC->>IP: Initialize new policy with kwargs
        IP->>UC: Return initialized policy
        UC->>UC: Serialize and store policy state
    end
    
    UC->>IP: is_valid(context, input_kwargs)
    IP->>UC: Validation result
    
    alt Valid Inputs
        UC->>IP: filter_kwargs(input_kwargs)
        IP->>DB: Retrieve actual data objects
        DB->>IP: Return objects
        IP->>UC: Return filtered kwargs
        UC->>UC: Execute code with filtered args
    else Invalid Inputs
        UC->>C: Raise execution error
    end
```

Sources:
[packages/syft/src/syft/service/code/user_code.py:667-706]()
[packages/syft/src/syft/service/code/user_code.py:713-721]()

## Custom Input Policies

Custom input policies allow for advanced control over input validation and filtering logic. They are implemented using the `CustomInputPolicy` class, which allows for Python code to be executed during policy evaluation.

### Creating Custom Input Policies

Custom policies are defined as Python code that is evaluated in a restricted environment. The code should define:

1. An `is_valid` function that checks if inputs are valid
2. A `filter_kwargs` function that processes and filters the inputs
3. Optionally, a `transform_kwargs` function for advanced transformations

### Security Considerations

Custom policies are executed in a restricted Python environment using `RestrictedPython` to prevent malicious code execution. The policy code is validated and compiled using the restricted environment before execution.

Sources:
[packages/syft/src/syft/service/policy/policy.py:698-928]()
[notebooks/api/0.8/05-custom-policy.ipynb:103-169]()

## Input Policy Integration with Action Service

The Action Service is responsible for executing user code with input policies. The key integration point is in the `_user_code_execute` method:

```mermaid
flowchart TD
    Start["_user_code_execute"] --> GetPolicy["Get input policy\nfrom UserCode"]
    GetPolicy --> PolicyCheck{"Input Policy\nExists?"}
    
    PolicyCheck -->|"No"| CheckApproval{"Is Output Policy\nApproved?"}
    CheckApproval -->|"No"| WaitingApproval["Error: Code waiting\nfor approval"]
    CheckApproval -->|"Yes"| NoPolicyError["Error: No input\npolicy defined"]
    
    PolicyCheck -->|"Yes"| ValidateInputs["input_policy.is_valid()\nValidate input arguments"]
    ValidateInputs --> FilterInputs["input_policy.filter_kwargs()\nFilter and retrieve data"]
    
    FilterInputs --> TransformCheck{"Has transform_kwargs\nmethod?"}
    TransformCheck -->|"Yes"| TransformInputs["input_policy.transform_kwargs()\nTransform arguments"]
    TransformCheck -->|"No"| ExecuteCode["Execute code with\nfiltered arguments"]
    
    TransformInputs --> ExecuteCode
    ExecuteCode --> Return["Return results"]
```

Sources:
[packages/syft/src/syft/service/action/action_service.py:348-396]()

## Input Policy Usage Examples

### Basic Usage with ExactMatch

The most common way to use input policies is through the `sy.syft_function` decorator, which automatically creates an `ExactMatch` policy:

```python
@sy.syft_function(
    input_policy=sy.ExactMatch(), 
    output_policy=sy.SingleExecutionExactOutput()
)
def compute_average(data):
    return data.mean()
```

### Using Constant Values

Input policies can include constant values that don't need to be fetched from the server:

```python
@sy.syft_function(
    input_policy=sy.ExactMatch(
        server1={"data": data_pointer, "threshold": sy.Constant(0.5)}
    ), 
    output_policy=sy.SingleExecutionExactOutput()
)
def filter_data(data, threshold):
    return data[data > threshold]
```

### Custom Input Policy

For more complex validation, a custom input policy can be created:

```python
custom_policy_code = """
def is_valid(context, kwargs):
    # Check if inputs meet criteria
    if "data" not in kwargs:
        return InputPolicyValidEnum.INVALID
    return InputPolicyValidEnum.VALID

def filter_kwargs(kwargs, context):
    # Process and return filtered kwargs
    return kwargs
"""

@sy.syft_function(
    input_policy=sy.CustomInputPolicy(code=custom_policy_code),
    output_policy=sy.SingleExecutionExactOutput()
)
def process_data(data):
    return data.process()
```

Sources:
[notebooks/api/0.8/05-custom-policy.ipynb:103-169]()
[packages/syft/tests/syft/users/user_code_test.py:29-41]()

## Policy Validation and Enforcement

The validation and enforcement of input policies happens in several key locations:

1. **During Code Submission**: Basic validation of the policy structure
2. **During Request Approval**: Data owners can review the policy
3. **During Execution**: Full validation and enforcement

The ActionService's `_user_code_execute` method is the main enforcement point where:
1. It checks if the policy exists and the code is approved
2. It validates the inputs using `is_valid`
3. It filters the inputs using `filter_kwargs`
4. It optionally transforms the inputs using `transform_kwargs`

Sources:
[packages/syft/src/syft/service/action/action_service.py:348-390]()
[packages/syft/src/syft/service/code/user_code_service.py:177-205]()

## Relationship with Request/Approval System

Input policies are closely tied to the PySyft request and approval system:

```mermaid
graph TD
    subgraph "Data Scientist"
        Code["Write Code"]
        Policy["Define Input Policy"]
        Submit["Submit Request"]
    end
    
    subgraph "Request System"
        Request["Request Object"]
        Status["UserCodeStatusCollection"]
    end
    
    subgraph "Data Owner"
        Review["Review Code and Policy"]
        Decide{"Approve?"}
    end
    
    subgraph "Execution"
        Execute["Execute Code"]
        Validate["Validate Inputs via Policy"]
        Results["Return Results"]
    end
    
    Code --> Policy
    Policy --> Submit
    Submit --> Request
    Request --> Status
    Status --> Review
    Review --> Decide
    Decide -->|"Yes"| Execute
    Decide -->|"No"| Status
    Execute --> Validate
    Validate --> Results
```

When a data scientist submits code with an input policy, the data owner reviews both the code and the policy before approving execution. The approval status is stored in the `UserCodeStatusCollection` object, which is linked to the `UserCode` object.

Sources:
[packages/syft/src/syft/service/request/request.py:61-79]()
[packages/syft/src/syft/service/code/user_code.py:594-653]()

## Conclusion

Input policies are a fundamental security mechanism in PySyft that control access to data during code execution. They work together with output policies to create a comprehensive security framework that protects data privacy while allowing meaningful computation.

The most common input policy is `ExactMatch`, which is typically used with the `sy.syft_function` decorator. For more advanced use cases, custom input policies can be created to implement specialized validation and filtering logic.

By understanding how input policies work, data scientists can create secure code that respects data privacy, and data owners can confidently allow computation on their sensitive data.

---

# Page: Output Policies

# Output Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/api/0.8/00-load-data.ipynb](notebooks/api/0.8/00-load-data.ipynb)
- [notebooks/api/0.8/01-submit-code.ipynb](notebooks/api/0.8/01-submit-code.ipynb)
- [notebooks/api/0.8/02-review-code-and-approve.ipynb](notebooks/api/0.8/02-review-code-and-approve.ipynb)
- [notebooks/api/0.8/03-data-scientist-download-result.ipynb](notebooks/api/0.8/03-data-scientist-download-result.ipynb)
- [notebooks/api/0.8/05-custom-policy.ipynb](notebooks/api/0.8/05-custom-policy.ipynb)
- [notebooks/api/0.8/06-multiple-code-requests.ipynb](notebooks/api/0.8/06-multiple-code-requests.ipynb)
- [notebooks/api/0.8/09-blob-storage.ipynb](notebooks/api/0.8/09-blob-storage.ipynb)
- [notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb](notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb)
- [notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb](notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb)
- [notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb](notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb)
- [notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb](notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb)
- [notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb](notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb](notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb)
- [notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb](notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb](notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb)
- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



Output Policies in PySyft control what results can be returned to users after executing code on private data. They serve as the final layer of protection to ensure that only authorized data or computed results are revealed to data scientists, while protecting sensitive information.

For information about Input Policies, which govern what data a function can access, see [Input Policies](#6.1).

## Core Concepts

Output policies are a critical security mechanism in PySyft's privacy-preserving computation system. They perform several key functions:

1. **Result Validation**: Determine if execution results should be returned at all
2. **Result Filtering**: Modify results to remove sensitive information
3. **Permission Enforcement**: Ensure only authorized users receive results
4. **Privacy Protection**: Implement privacy-enhancing mechanisms (such as differential privacy)

```mermaid
flowchart TD
    subgraph "Data Access Flow with Output Policy"
        DS["Data Scientist"] --> |"1. Submit Code with\nOutput Policy"| Req["Request"]
        Req --> |"2. Review"| DO["Data Owner"]
        DO --> |"3. Approve"| EC["User Code Execution"]
        EC --> |"4. Raw Results"| OP["Output Policy"]
        OP --> |"5. Filtered Results"| DS
    end
```

Sources: [packages/syft/src/syft/service/code/user_code.py:745-769](). [packages/syft/src/syft/service/policy/policy.py:714-736]().

## Output Policy Architecture

Output policies in PySyft are implemented through a hierarchy of classes, with each policy implementing specific filtering or validation logic.

```mermaid
classDiagram
    Policy <|-- OutputPolicy
    OutputPolicy <|-- SingleExecutionExactOutput
    OutputPolicy <|-- CustomOutputPolicy
    OutputPolicy <|-- UserPolicy

    class Policy {
        +id: UID
        +init_kwargs: dict
    }
    
    class OutputPolicy {
        +is_valid()
        +filter_results()
        +has_read_permission()
    }
    
    class SingleExecutionExactOutput {
        +output_readers: list[SyftVerifyKey]
        +filter_results()
    }
    
    class CustomOutputPolicy {
        +code: str
        +byte_code: PyCodeObject
        +output_readers: list[SyftVerifyKey]
        +filter_results()
    }
    
    class UserPolicy {
        +name: str
        +version: int
        +code: str
    }
```

Sources: [packages/syft/src/syft/service/policy/policy.py:611-783]().

## Built-in Output Policy Types

PySyft provides several built-in output policy types:

### `SingleExecutionExactOutput`

Returns the exact results without modification but only for a specified list of users (the `output_readers`). This policy is often used for simple sharing of results between data owners.

### `CustomOutputPolicy`

Allows data owners to define custom Python code that processes the results before returning them. This is the most flexible output policy type, enabling complex filtering and transformation logic.

### Special Output Policies

PySyft also includes specialized output policies for specific use cases, like policies that implement differential privacy.

Sources: [packages/syft/src/syft/service/policy/policy.py:611-783](), [packages/syft/src/syft/service/code/user_code.py:729-746]().

## Output Policy Workflow

The following diagram illustrates how output policies are applied during code execution:

```mermaid
sequenceDiagram
    participant DS as Data Scientist
    participant Server as Syft Server
    participant UC as User Code
    participant OP as Output Policy
    participant DO as Data Owner
    
    DS->>Server: Submit code with output policy
    Server->>DO: Request approval
    DO->>Server: Approve code and policy
    DS->>Server: Execute approved code
    Server->>UC: Run code on private data
    UC->>Server: Return raw results
    Server->>OP: Pass results to output policy
    OP->>OP: Validate and filter results
    OP->>Server: Return filtered results
    Server->>DS: Deliver filtered results
```

Sources: [packages/syft/src/syft/service/code/user_code.py:795-830](), [packages/syft/src/syft/service/policy/policy.py:611-783]().

## Integration with User Code Execution

The output policy is an essential part of the `UserCode` object, which represents code submitted by a data scientist. When the code is executed, the system applies the output policy to the results before returning them.

```mermaid
flowchart TD
    subgraph "UserCode Object"
        direction LR
        UC["UserCode"] --> |"contains"| IP["input_policy"]
        UC --> |"contains"| OP["output_policy"]
        UC --> |"contains"| Code["raw_code"]
        UC --> |"refers to"| SL["status_link"]
        SL --> |"points to"| CS["CodeStatus"]
    end
    
    subgraph "Execution Flow"
        direction TB
        Execute["execute_byte_code()"] --> |"calls"| UserCode["User's Function"]
        UserCode --> |"produces"| RawResults["Raw Results"]
        RawResults --> |"filtered by"| OutputPolicy["output_policy.filter_results()"]
        OutputPolicy --> |"produces"| FilteredResults["Filtered Results"]
        FilteredResults --> |"stored in"| ExecutionOutput["ExecutionOutput"]
    end
```

Sources: [packages/syft/src/syft/service/code/user_code.py:804-830](), [packages/syft/src/syft/service/action/action_service.py:335-372]().

## Storing Execution Outputs

When code is executed, the results (after being filtered by the output policy) are stored as `ExecutionOutput` objects. These objects maintain references to:

1. The user code that produced them
2. The output IDs (UIDs of the result objects)
3. The output policy that was applied

This creates a complete audit trail of what results were generated and who has permission to view them.

```mermaid
classDiagram
    UserCode "1" -- "*" ExecutionOutput: produces
    OutputPolicy "1" -- "*" ExecutionOutput: filters
    ExecutionOutput -- ActionObject: references

    class UserCode {
        +id: UID
        +service_func_name: str
        +input_policy: InputPolicy
        +output_policy: OutputPolicy
        +raw_code: str
        +store_execution_output()
    }
    
    class ExecutionOutput {
        +id: UID
        +user_code_id: UID
        +output_ids: list[UID]
        +executing_user_verify_key: SyftVerifyKey
        +job_id: UID
        +output_policy_id: UID
        +input_ids: dict[str, UID]
    }
    
    class OutputPolicy {
        +id: UID
        +filter_results()
        +is_valid()
    }
    
    class ActionObject {
        +id: UID
        +syft_action_data: Any
    }
```

Sources: [packages/syft/src/syft/service/code/user_code.py:804-830](), [packages/syft/src/syft/service/action/action_object.py:683-922]().

## Using Output Policies

### Basic Usage

When submitting code to run on private data, you specify both an input policy and an output policy:

```python
@sy.syft_function(
    input_policy=sy.ExactMatch(
        server_identity_1={"private_data": private_data_pointer}
    ),
    output_policy=sy.SingleExecutionExactOutput(
        output_readers=[server_identity_1.verify_key]
    )
)
def compute_mean(private_data):
    return private_data.mean()
```

This example defines a function that computes the mean of private data, with an output policy that allows the result to be shared with the owner of the data.

### Custom Output Policies

For more complex filtering requirements, you can create a custom output policy:

```python
@sy.syft_function(
    input_policy=sy.ExactMatch(
        server_identity_1={"private_data": private_data_pointer}
    ),
    output_policy=sy.CustomOutputPolicy(
        code="""
        # Only return the result if it's above a threshold
        if results > 100:
            return results
        else:
            return "Value below threshold"
        """,
        output_readers=[server_identity_1.verify_key]
    )
)
def compute_sum(private_data):
    return private_data.sum()
```

Sources: [packages/syft/src/syft/service/policy/policy.py:611-783](), [notebooks/api/0.8/05-custom-policy.ipynb]().

## Output Policy Approval Process

Output policies are part of the code approval process in PySyft. When a data scientist submits code with an output policy, a data owner must review and approve both the code and the policy before the code can be executed.

```mermaid
flowchart TD
    DS["Data Scientist"] -->|"Submit Code with\nOutput Policy"| UC["UserCode"]
    UC -->|"Creates"| Request["Request"]
    Request -->|"Reviewed by"| DO["Data Owner"]
    
    subgraph "Approval Decision"
        DO -->|"Approve"| SC["Status: APPROVED"]
        DO -->|"Deny"| SD["Status: DENIED"]
    end
    
    SC -->|"Allows"| Execute["Code Execution"]
    Execute -->|"Produces"| Results["Raw Results"]
    Results -->|"Filtered by"| OP["Output Policy"]
    OP -->|"Delivers"| FR["Filtered Results"]
    FR -->|"Received by"| DS
```

Sources: [packages/syft/src/syft/service/request/request.py:338-466](), [packages/syft/src/syft/service/code/user_code.py:82-141]().

## Implementation Details

### Output Policy Storage and Serialization

Output policies are serialized and stored in the `UserCode` object as `output_policy_state`. This allows the policy to be persisted and applied consistently every time the code is executed.

```python
def _get_output_policy(self) -> OutputPolicy | None:
    if len(self.output_policy_state) == 0:
        output_policy = None
        if isinstance(self.output_policy_type, type) and issubclass(
            self.output_policy_type, OutputPolicy
        ):
            output_policy = self.output_policy_type(
                **self.output_policy_init_kwargs
            )
        elif isinstance(self.output_policy_type, UserPolicy):
            output_policy = init_policy(
                self.output_policy_type, self.output_policy_init_kwargs
            )
        else:
            raise Exception(
                f"Invalid output_policy_type: {self.output_policy_type}"
            )

        if output_policy is not None:
            output_policy.syft_server_location = self.syft_server_location
            output_policy.syft_client_verify_key = self.syft_client_verify_key
            output_blob = _serialize(output_policy, to_bytes=True)
            self.output_policy_state = output_blob
            return output_policy
        else:
            raise Exception("output_policy is None during init")

    try:
        output_policy = _deserialize(self.output_policy_state, from_bytes=True)
        output_policy.syft_server_location = self.syft_server_location
        output_policy.syft_client_verify_key = self.syft_client_verify_key
        return output_policy
    except Exception as e:
        print(f"Failed to deserialize custom output policy state. {e}")
        return None
```

Sources: [packages/syft/src/syft/service/code/user_code.py:722-769]().

### Output Policy Checking

Before code can be executed, PySyft checks that the output policy is approved:

```python
def _user_code_execute(
    self,
    context: AuthedServiceContext,
    code_item: UserCode,
    kwargs: dict[str, Any],
    result_id: UID | None = None,
) -> ActionObjectPointer:
    override_execution_permission = (
        context.has_execute_permissions or context.role == ServiceRole.ADMIN
    )
    input_policy = code_item.get_input_policy(context)
    output_policy = code_item.get_output_policy(context)

    # ... input validation ...

    if not override_execution_permission:
        if output_policy is None:
            if not code_item.is_output_policy_approved(context).unwrap():
                raise SyftException(
                    public_message="Execution denied: Your code is waiting for approval"
                )
            raise SyftException(
                public_message=f"No output policy defined for user code: {code_item.id}"
            )
        
    # ... execution and result filtering ...
```

Sources: [packages/syft/src/syft/service/action/action_service.py:335-372]().

## Best Practices

1. **Start Simple**: Use `SingleExecutionExactOutput` for initial development, then refine with more restrictive policies as needed.

2. **Test Custom Policies**: Always test custom output policies with mock data before applying them to real private data.

3. **Privacy by Design**: Design output policies to reveal the minimum information necessary for your analysis.

4. **Review Carefully**: Data owners should carefully review output policies to ensure they don't accidentally leak sensitive information.

5. **Document Policies**: Clearly document what your output policies do to make the review process easier for data owners.

6. **Consider Composition**: Be aware of how multiple queries with different output policies might be combined to leak information.

7. **Use Differential Privacy**: For sensitive datasets, consider using differential privacy mechanisms in your output policies.

Sources: [packages/syft/tests/syft/users/user_code_test.py:28-96](), [notebooks/api/0.8/05-custom-policy.ipynb]().

## Conclusion

Output policies are a critical component of PySyft's privacy-preserving computation system. They ensure that even after code has been approved and executed, the results are appropriately filtered and only shared with authorized users. By combining input policies with output policies, PySyft provides a comprehensive framework for secure, privacy-preserving data science.

---

# Page: Custom Policies

# Custom Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/api/0.8/00-load-data.ipynb](notebooks/api/0.8/00-load-data.ipynb)
- [notebooks/api/0.8/01-submit-code.ipynb](notebooks/api/0.8/01-submit-code.ipynb)
- [notebooks/api/0.8/02-review-code-and-approve.ipynb](notebooks/api/0.8/02-review-code-and-approve.ipynb)
- [notebooks/api/0.8/03-data-scientist-download-result.ipynb](notebooks/api/0.8/03-data-scientist-download-result.ipynb)
- [notebooks/api/0.8/05-custom-policy.ipynb](notebooks/api/0.8/05-custom-policy.ipynb)
- [notebooks/api/0.8/06-multiple-code-requests.ipynb](notebooks/api/0.8/06-multiple-code-requests.ipynb)
- [notebooks/api/0.8/09-blob-storage.ipynb](notebooks/api/0.8/09-blob-storage.ipynb)
- [notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb](notebooks/tutorials/pandas-cookbook/01-reading-from-a-csv.ipynb)
- [notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb](notebooks/tutorials/pandas-cookbook/02-selecting-data-finding-common-complain.ipynb)
- [notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb](notebooks/tutorials/pandas-cookbook/03-which-borough-has-the-most-noise-complaints.ipynb)
- [notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb](notebooks/tutorials/pandas-cookbook/04-weekday-bike-most-groupby-aggregate.ipynb)
- [notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb](notebooks/tutorials/pandas-cookbook/05-combining-dataframes-scraping-weather-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb](notebooks/tutorials/pandas-cookbook/06-string-operations-which-month-was-the-snowiest.ipynb)
- [notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb](notebooks/tutorials/pandas-cookbook/07-cleaning-up-messy-data.ipynb)
- [notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb](notebooks/tutorials/pandas-cookbook/08-how-to-deal-with-timestamps.ipynb)
- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



This page explains how to create and use custom policies in PySyft. Custom policies allow developers to define specialized rules for data access and output validation that go beyond the standard policies provided. For information about basic input policies, see [Input Policies](#6.1), and for basic output policies, see [Output Policies](#6.2).

## Overview of Custom Policies

Custom policies enable fine-grained control over what data can be accessed by code (custom input policies) and what results can be returned after computation (custom output policies). They're particularly useful when the standard policies don't provide the precise constraints needed for specific use cases.

```mermaid
flowchart TD
    subgraph "Policy System"
        BasePolicy["Policy (Base Class)"]
        InputP["InputPolicy"]
        OutputP["OutputPolicy"]
        CustomInputP["CustomInputPolicy"]
        CustomOutputP["CustomOutputPolicy"]
        UserP["UserPolicy"]
        
        BasePolicy --> InputP
        BasePolicy --> OutputP
        InputP --> CustomInputP
        OutputP --> CustomOutputP
        BasePolicy --> UserP
        UserP --> CustomCode["Custom Policy Code"]
    end

    subgraph "Execution Flow"
        UserCode["User Code"] --> PolicyValidation["Policy Validation"]
        Data["Private Data"] --> PolicyValidation
        PolicyValidation --> FilteredExecution["Filtered Execution"]
        FilteredExecution --> ResultsValidation["Results Validation"]
        ResultsValidation --> FilteredResults["Filtered Results"]
    end

    CustomInputP -.-> PolicyValidation
    CustomOutputP -.-> ResultsValidation
```

Sources: 
- [packages/syft/src/syft/service/policy/policy.py:120-200]()
- [packages/syft/src/syft/service/policy/policy.py:750-850]()

## Types of Custom Policies

PySyft supports two main types of custom policies:

1. **Custom Input Policies**: Control what data a function can access and how that data is preprocessed before execution.
2. **Custom Output Policies**: Control what results can be returned from a function after execution.

### Custom Input Policies

Custom input policies validate input arguments against defined rules and can transform or filter them before they're passed to the function.

### Custom Output Policies

Custom output policies validate function outputs against defined rules and can transform or filter them before they're returned to the requestor.

## Creating Custom Policies

There are two main ways to create custom policies in PySyft:

1. **Using Policy Classes**: Create classes that inherit from `InputPolicy` or `OutputPolicy` and implement required methods.
2. **Using UserPolicy**: Define policy logic in Python code that's loaded and executed at runtime.

```mermaid
classDiagram
    class Policy {
        <<abstract>>
        +id: UID
        +init_kwargs: dict
        +has_safe_serde: bool
    }
    
    class InputPolicy {
        <<abstract>>
        +is_valid(context, usr_input_kwargs): InputPolicyValidEnum
        +filter_kwargs(kwargs, context): dict
    }
    
    class OutputPolicy {
        <<abstract>>
        +is_valid(context, result): OutputPolicyValidEnum
        +filter_result(result, context): Any
    }
    
    class CustomInputPolicy {
        +code_obj: PyCodeObject
        +transform_kwargs(context, kwargs): dict
    }
    
    class CustomOutputPolicy {
        +code_obj: PyCodeObject
        +transform_result(context, result): Any
    }
    
    class UserPolicy {
        +__canonical_name__: str
        +code: str
        +version: int
    }
    
    Policy <|-- InputPolicy
    Policy <|-- OutputPolicy
    Policy <|-- UserPolicy
    InputPolicy <|-- CustomInputPolicy
    OutputPolicy <|-- CustomOutputPolicy
```

Sources:
- [packages/syft/src/syft/service/policy/policy.py:120-136]()
- [packages/syft/src/syft/service/policy/policy.py:178-341]()
- [packages/syft/src/syft/service/policy/policy.py:425-485]()
- [packages/syft/src/syft/service/policy/policy.py:750-800]()

### Using the UserPolicy Class

The `UserPolicy` class allows you to define policy logic using Python code that will be executed during policy evaluation. This is the most flexible approach for custom policies.

```python
custom_input_policy = sy.UserPolicy(
    code="""
def is_valid(context, **kwargs):
    # Custom validation logic
    return InputPolicyValidEnum.VALID

def filter_kwargs(kwargs, context):
    # Custom filtering logic
    return kwargs
""",
    policy_type="input"
)

custom_output_policy = sy.UserPolicy(
    code="""
def is_valid(context, result):
    # Custom validation logic
    return OutputPolicyValidEnum.VALID

def filter_result(result, context):
    # Custom filtering logic
    return result
""",
    policy_type="output"
)
```

Sources:
- [packages/syft/src/syft/service/policy/policy.py:750-800]()
- [notebooks/api/0.8/05-custom-policy.ipynb:100-170]()

## Custom Policy Flow

The following diagram illustrates how custom policies are integrated into the code execution flow:

```mermaid
sequenceDiagram
    participant DS as Data Scientist
    participant DO as Data Owner
    participant UserCode as User Code
    participant InputPolicy as Custom Input Policy
    participant Execution as Code Execution
    participant OutputPolicy as Custom Output Policy
    
    DS->>UserCode: Submit code with custom policies
    UserCode->>DO: Request approval
    DO->>UserCode: Approve code
    DS->>UserCode: Execute code with arguments
    UserCode->>InputPolicy: Validate inputs
    InputPolicy->>InputPolicy: is_valid()
    alt Input Valid
        InputPolicy->>InputPolicy: filter_kwargs()
        InputPolicy->>Execution: Filtered inputs
        Execution->>OutputPolicy: Raw results
        OutputPolicy->>OutputPolicy: is_valid()
        alt Output Valid
            OutputPolicy->>OutputPolicy: filter_result()
            OutputPolicy->>DS: Filtered results
        else Output Invalid
            OutputPolicy->>DS: Error: Invalid output
        end
    else Input Invalid
        InputPolicy->>DS: Error: Invalid input
    end
```

Sources:
- [packages/syft/src/syft/service/action/action_service.py:348-400]()
- [packages/syft/src/syft/service/code/user_code.py:601-770]()

## Example: Differential Privacy Policy

One common use case for custom policies is implementing differential privacy. Here's an example of a custom output policy that adds noise to the results:

```python
@sy.syft_function(
    input_policy=sy.ExactMatch(allowed_inputs),
    output_policy=sy.UserPolicy(
        code="""
def is_valid(context, result):
    # Allow any numerical result
    import numpy as np
    return OutputPolicyValidEnum.VALID

def filter_result(result, context):
    # Add Gaussian noise to implement differential privacy
    import numpy as np
    epsilon = 1.0  # Privacy parameter
    sensitivity = 1.0  # Maximum change in result from changing one record
    noise_scale = sensitivity / epsilon
    noise = np.random.normal(0, noise_scale)
    return result + noise
""",
        policy_type="output"
    )
)
def compute_average(data):
    return np.mean(data)
```

Sources:
- [notebooks/api/0.8/05-custom-policy.ipynb:250-300]()

## Custom Data Sharing Policies

Custom policies can also be used to implement custom data sharing logic between different organizations. This is particularly useful in multi-party computation scenarios:

```python
@sy.syft_function(
    input_policy=sy.ExactMatch({
        server1: {"data1": data1_pointer},
        server2: {"data2": data2_pointer}
    }),
    output_policy=sy.UserPolicy(
        code="""
def is_valid(context, result):
    return OutputPolicyValidEnum.VALID

def filter_result(result, context):
    # Custom logic to determine which organizations can see which parts of the result
    if context.credentials == server1_key:
        return result['server1_data']
    elif context.credentials == server2_key:
        return result['server2_data']
    else:
        return result['public_data']
""",
        policy_type="output"
    )
)
def compute_joint_analysis(data1, data2):
    # Computation using data from multiple organizations
    result = {
        'server1_data': process_for_server1(data1, data2),
        'server2_data': process_for_server2(data1, data2),
        'public_data': process_for_public(data1, data2)
    }
    return result
```

Sources:
- [notebooks/api/0.8/05-custom-policy.ipynb:350-400]()
- [packages/syft/src/syft/service/code/user_code.py:996-1001]()

## Implementing Custom Policy Classes

For more complex policy requirements, you can create custom policy classes by extending the `InputPolicy` or `OutputPolicy` base classes:

```python
@serializable()
class MyCustomInputPolicy(InputPolicy):
    __canonical_name__ = "MyCustomInputPolicy"
    __version__ = SYFT_OBJECT_VERSION_1
    
    # Custom parameters
    threshold: float
    
    def is_valid(self, context, **usr_input_kwargs):
        # Implement validation logic
        return InputPolicyValidEnum.VALID
        
    def filter_kwargs(self, kwargs, context):
        # Implement filtering logic
        return kwargs

@serializable()
class MyCustomOutputPolicy(OutputPolicy):
    __canonical_name__ = "MyCustomOutputPolicy"
    __version__ = SYFT_OBJECT_VERSION_1
    
    # Custom parameters
    min_value: float
    max_value: float
    
    def is_valid(self, context, result):
        # Implement validation logic
        return OutputPolicyValidEnum.VALID
        
    def filter_result(self, result, context):
        # Implement filtering logic
        return result
```

Sources:
- [packages/syft/src/syft/service/policy/policy.py:178-341]()
- [packages/syft/src/syft/service/policy/policy.py:425-485]()

## Using Custom Policies with User Code

Custom policies are attached to functions using the `sy.syft_function` decorator:

```python
@sy.syft_function(
    input_policy=custom_input_policy,
    output_policy=custom_output_policy
)
def my_function(data):
    # Process data
    return result
```

When the function is submitted to a domain, the Data Owner reviews both the function code and the associated policies before approval.

Sources:
- [packages/syft/src/syft/service/code/user_code.py:40-80]()
- [notebooks/api/0.8/05-custom-policy.ipynb:200-230]()

## Policy Execution Context

Policies have access to the `AuthedServiceContext` object, which provides information about:

1. The server executing the code
2. The user credentials (verify key)
3. The user's role
4. Additional context information

This context can be used to implement dynamic policies that behave differently based on who is executing the code or where it's being executed.

```python
def is_valid(context, **kwargs):
    # Check if user has the required role
    if context.role < ServiceRole.DATA_SCIENTIST:
        return InputPolicyValidEnum.INVALID
    return InputPolicyValidEnum.VALID
```

Sources:
- [packages/syft/src/syft/service/policy/policy.py:380-400]()
- [packages/syft/src/syft/service/action/action_service.py:348-400]()

## Advanced Custom Policy Techniques

### 1. Policy Chaining

Multiple policies can be chained together by creating composite policies:

```python
@serializable()
class ChainedPolicy(OutputPolicy):
    __canonical_name__ = "ChainedPolicy"
    __version__ = SYFT_OBJECT_VERSION_1
    
    policies: list[OutputPolicy]
    
    def is_valid(self, context, result):
        for policy in self.policies:
            status = policy.is_valid(context, result)
            if status != OutputPolicyValidEnum.VALID:
                return status
        return OutputPolicyValidEnum.VALID
        
    def filter_result(self, result, context):
        filtered = result
        for policy in self.policies:
            filtered = policy.filter_result(filtered, context)
        return filtered
```

### 2. Dynamic Policy Loading

Policies can be dynamically loaded based on configuration:

```python
def load_policy_from_registry(policy_name, **kwargs):
    if policy_name in policy_registry:
        policy_class = policy_registry[policy_name]
        return policy_class(**kwargs)
    raise ValueError(f"Unknown policy: {policy_name}")
```

Sources:
- [packages/syft/src/syft/service/policy/policy.py:550-600]()
- [packages/syft/src/syft/service/policy/policy.py:850-900]()

## Security Considerations

When creating custom policies, consider the following security aspects:

1. **Safety of Execution**: Policy code is executed in a restricted environment but can still impact system performance.
2. **Data Leakage**: Carefully design output policies to prevent leaking sensitive information.
3. **Policy Approval**: Like user code, custom policies require approval from the Data Owner.
4. **Debugging**: Errors in policy code can be difficult to debug. Test thoroughly before deployment.

## Conclusion

Custom policies provide a powerful mechanism for implementing specialized data access and privacy rules in PySyft. By creating custom input and output policies, you can enforce complex constraints that ensure privacy while enabling useful computations on sensitive data.

For more examples and advanced usage, see the notebooks in the PySyft repository.

Sources:
- [packages/syft/src/syft/service/policy/policy.py]()
- [packages/syft/src/syft/service/code/user_code.py]()
- [notebooks/api/0.8/05-custom-policy.ipynb]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [justfile](justfile)
- [packages/grid/backend/backend.dockerfile](packages/grid/backend/backend.dockerfile)
- [packages/grid/backend/grid/bootstrap.py](packages/grid/backend/grid/bootstrap.py)
- [packages/grid/backend/grid/start.sh](packages/grid/backend/grid/start.sh)
- [packages/grid/frontend/frontend.dockerfile](packages/grid/frontend/frontend.dockerfile)
- [packages/syft/src/syft/custom_worker/__init__.py](packages/syft/src/syft/custom_worker/__init__.py)
- [tox.ini](tox.ini)

</details>



This page explains how to deploy PySyft in different environments. It covers deployment options ranging from local Python processes to containerized solutions using Docker and Kubernetes, with both local and cloud-based configurations. For details about specific deployment configuration options, see [Configuration](#7.3).

## Deployment Architecture Overview

PySyft supports several deployment options to accommodate different use cases and security requirements. The system can be deployed as:

1. Python Process - Simplest deployment for development and testing
2. Docker Container - Isolated deployment with better reproducibility
3. Kubernetes (K8s) - Production-grade deployment with high availability and scalability

Each deployment type supports different server roles:

```mermaid
flowchart TD
    subgraph "Deployment Options"
        Python["Python Process"]
        Docker["Docker Container"]
        K8s["Kubernetes"]
    end

    subgraph "Server Types"
        DS["Datasite Server"]
        GW["Gateway Server"]
    end

    subgraph "Server Roles"
        High["High-side Domain"]
        Low["Low-side Domain"]
    end

    Python --> DS
    Python --> GW
    Docker --> DS
    Docker --> GW
    K8s --> DS
    K8s --> GW

    DS --> High
    DS --> Low
    GW --> High
    GW --> Low
```

Sources: [tox.ini:1-55](), [justfile:9-77]()

## Python Process Deployment

Python process deployment is the simplest approach, suitable for development and testing. In this mode, PySyft servers run directly as Python processes on your local machine.

### Starting a Python Server

You can start a PySyft server by running the command:

```bash
python -c "import syft as sy; sy.serve(name='my_server', dev_mode=True)"
```

This command launches a PySyft datasite with default configurations. The `dev_mode=True` parameter enables features helpful for development.

### Configuration Options

The server can be configured through parameters passed to the `serve` function:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `name` | Server name | Required |
| `dev_mode` | Enable development mode | `False` |
| `port` | Port to listen on | `8080` |
| `host` | Host to bind to | `0.0.0.0` |
| `reset` | Reset the database on startup | `False` |
| `create_root` | Create root user on startup | `False` |
| `root_email` | Email for root user | `None` |
| `root_password` | Password for root user | `None` |

Sources: [packages/grid/backend/grid/start.sh:1-62]()

## Docker Container Deployment

Docker container deployment provides an isolated and reproducible environment for running PySyft servers. This deployment method is suitable for development, testing, and small-scale production scenarios.

### Docker Container Architecture

```mermaid
flowchart TD
    subgraph "Docker Deployment"
        Container["Docker Container"]
        Backend["Backend Service (grid/start.sh)"]
        Frontend["Frontend Service (Node.js)"]
        Postgres["PostgreSQL Database"]
        SeaweedFS["SeaweedFS Storage"]
    end

    subgraph "Container Components"
        UvicornServer["Uvicorn Server (APP_MODULE=grid.main:app)"]
        Bootstrap["bootstrap.py (Server Credentials)"]
        GridBackend["Grid Backend (FastAPI)"]
    end

    Container --> Backend
    Container --> Frontend
    Container --> Postgres
    Container --> SeaweedFS

    Backend --> UvicornServer
    UvicornServer --> GridBackend
    Backend --> Bootstrap
```

Sources: [packages/grid/backend/backend.dockerfile:1-94](), [packages/grid/frontend/frontend.dockerfile:1-51](), [packages/grid/backend/grid/start.sh:1-62]()

### Building and Running Docker Containers

PySyft provides a tox command to launch a single container:

```bash
tox -e single_container.launch
```

This command builds and starts a Docker container with PySyft. You can configure the container by setting environment variables:

```bash
SERVER_NAME=my_server SERVER_TYPE=datasite SERVER_PORT=8080 tox -e single_container.launch
```

To stop and remove the container:

```bash
tox -e single_container.destroy
```

### Custom Docker Builds

You can also build the Docker images manually using the provided Dockerfiles:

1. Backend:
   ```bash
   docker build -f packages/grid/backend/backend.dockerfile . -t openmined/syft-backend:local
   ```

2. Frontend:
   ```bash
   docker build -f packages/grid/frontend/frontend.dockerfile ./packages/grid/frontend -t openmined/syft-frontend:local
   ```

Sources: [tox.ini:605-639](), [packages/grid/backend/backend.dockerfile:1-94](), [packages/grid/frontend/frontend.dockerfile:1-51]()

## Kubernetes Deployment

Kubernetes deployment is the recommended approach for production environments. It provides high availability, scalability, and robust management features.

### Kubernetes Deployment Architecture

```mermaid
flowchart TD
    subgraph "Kubernetes Cluster"
        direction TB
        Ingress["Ingress Controller"]
        
        subgraph "Syft Namespace"
            Proxy["Proxy Service (Nginx)"]
            BackendSvc["Backend Service"]
            FrontendSvc["Frontend Service"]
            PostgresSvc["PostgreSQL Service"]
            SeaweedFSSvc["SeaweedFS Service"]
            
            subgraph "Deployments/StatefulSets"
                BackendPods["Backend Pods (Datasite/Gateway)"]
                FrontendPods["Frontend Pods"]
                PostgresPod["PostgreSQL Pod"]
                SeaweedFSPod["SeaweedFS Pod"]
            end
        end
    end
    
    Ingress --> Proxy
    Proxy --> BackendSvc
    Proxy --> FrontendSvc
    BackendSvc --> BackendPods
    FrontendSvc --> FrontendPods
    BackendPods --> PostgresSvc
    BackendPods --> SeaweedFSSvc
    PostgresSvc --> PostgresPod
    SeaweedFSSvc --> SeaweedFSPod
```

Sources: [tox.ini:472-558](), [justfile:102-127]()

### Local K8s Deployment with K3D

PySyft provides tools to easily deploy to local Kubernetes clusters using K3D. The `justfile` contains commands to manage these deployments.

#### Setting up a Registry

First, set up a local container registry:

```bash
just start-registry
```

#### Deploying a Datasite (High-side)

To deploy a high-side datasite:

```bash
just start-high  # Create the K8s cluster
just deploy-high # Deploy PySyft to the cluster
just wait-high   # Wait for all pods to be ready
```

This will deploy a datasite with high-side configuration on http://localhost:8080 (default port).

#### Deploying a Datasite (Low-side)

To deploy a low-side datasite:

```bash
just start-low   # Create the K8s cluster
just deploy-low  # Deploy PySyft to the cluster
just wait-low    # Wait for all pods to be ready
```

This will deploy a datasite with low-side configuration on http://localhost:8081 (default port).

#### Deploying a Gateway

To deploy a gateway server:

```bash
just start-gw    # Create the K8s cluster
just deploy-gw   # Deploy PySyft to the cluster
just wait-gw     # Wait for all pods to be ready
```

This will deploy a gateway server on http://localhost:8082 (default port).

#### Setting up High-side and Low-side Together

For data synchronization scenarios, you'll need both high-side and low-side datasites:

```bash
# Setup both high and low side
just start-high deploy-high wait-high
just start-low deploy-low wait-low
```

#### Cleaning Up

To clean up deployments:

```bash
just delete-high      # Delete high-side cluster
just delete-low       # Delete low-side cluster
just delete-gw        # Delete gateway cluster
just delete-all       # Delete all clusters and registry
```

Sources: [justfile:78-183](), [tox.ini:472-602]()

### Cloud Kubernetes Deployment

PySyft can be deployed to cloud Kubernetes services like Google Kubernetes Engine (GKE) and Azure Kubernetes Service (AKS).

#### Deploying to Google Cloud

First, authenticate with Google Cloud:

```bash
just auth-gcloud
```

Then deploy to GKE:

```bash
just deploy-gcp-high <gcp_cluster> <gcp_registry_url>
```

For a low-side deployment:

```bash
just deploy-gcp-low <gcp_cluster> <gcp_registry_url>
```

To purge a deployment:

```bash
just purge-gcp <gcp_cluster>
```

#### Deploying to Azure

First, authenticate with Azure:

```bash
just auth-az
```

Then deploy to AKS:

```bash
just deploy-az-high <aks_cluster> <az_registry>
```

Sources: [justfile:387-494]()

## Server Credentials Management

PySyft servers require unique credentials (UID and private key) for identification and security. These credentials are managed by the `bootstrap.py` script.

```mermaid
sequenceDiagram
    participant Server as "Server Startup"
    participant Bootstrap as "bootstrap.py"
    participant CredFile as "credentials.json"
    participant ENV as "Environment Variables"
    
    Server->>Bootstrap: Request credentials
    Bootstrap->>ENV: Check SERVER_PRIVATE_KEY & SERVER_UID
    Bootstrap->>CredFile: Check stored credentials
    
    alt Credentials in ENV and file match
        Bootstrap->>Server: Return credentials
    else Credentials in ENV only
        Bootstrap->>CredFile: Save credentials to file
        Bootstrap->>Server: Return credentials
    else No credentials found
        Bootstrap->>Bootstrap: Generate new credentials
        Bootstrap->>CredFile: Save new credentials
        Bootstrap->>Server: Return new credentials
    else Credentials mismatch
        Bootstrap->>Server: Raise Exception
    end
```

The server credentials are handled in the following priority:

1. If valid credentials exist in both environment variables and credentials file, and they match, use them
2. If valid credentials exist only in environment variables, save them to the credentials file
3. If no credentials exist, generate new ones and save to the credentials file
4. If credentials exist in both places but don't match, raise an exception

This ensures that servers maintain consistent identities across restarts while allowing flexibility in credential management.

Sources: [packages/grid/backend/grid/bootstrap.py:1-185](), [packages/grid/backend/grid/start.sh:13-17]()

## Environment Variables

PySyft servers can be configured using environment variables. Below is a table of common environment variables:

| Environment Variable | Description | Default Value |
|----------------------|-------------|---------------|
| `SERVER_NAME` | Name of the server | `"default_server_name"` |
| `SERVER_TYPE` | Type of server (datasite/gateway) | `"datasite"` |
| `SERVER_SIDE_TYPE` | Side type (high/low) | `"high"` |
| `RELEASE` | Release environment | `"production"` |
| `DEV_MODE` | Enable development mode | `"False"` |
| `DEBUGGER_ENABLED` | Enable debugger | `"False"` |
| `TRACING` | Enable OpenTelemetry tracing | `"False"` |
| `DEFAULT_ROOT_EMAIL` | Default root user email | `"info@openmined.org"` |
| `DEFAULT_ROOT_PASSWORD` | Default root user password | `"changethis"` |
| `POSTGRESQL_DBNAME` | PostgreSQL database name | `"syftdb_postgres"` |
| `POSTGRESQL_HOST` | PostgreSQL host | `"localhost"` |
| `POSTGRESQL_PORT` | PostgreSQL port | `"5432"` |
| `POSTGRESQL_USERNAME` | PostgreSQL username | `"syft_postgres"` |
| `POSTGRESQL_PASSWORD` | PostgreSQL password | `"example"` |
| `CREDENTIALS_PATH` | Path to credentials file | `"$HOME/data/creds/credentials.json"` |
| `SERVER_PRIVATE_KEY` | Server private key | Generated if not provided |
| `SERVER_UID` | Server unique identifier | Generated if not provided |

Sources: [packages/grid/backend/backend.dockerfile:70-91](), [packages/grid/backend/grid/start.sh:1-62](), [packages/grid/backend/grid/bootstrap.py:20-32]()

## Troubleshooting

Here are some common issues and their solutions:

### Pods Not Starting in Kubernetes

If pods are not starting in Kubernetes, you can check their status:

```bash
kubectl get pods --namespace syft
kubectl describe pod <pod-name> --namespace syft
```

For PySyft-specific tools, use:

```bash
just k9s-high  # For high-side cluster
just k9s-low   # For low-side cluster
just k9s-gw    # For gateway cluster
```

### Server Credential Issues

If you encounter credential mismatches, you can delete the credentials file and let the system regenerate it:

```bash
rm $HOME/data/creds/credentials.json
```

Or use the bootstrap script directly:

```bash
python packages/grid/backend/grid/bootstrap.py --file
```

### Database Reset

To reset the database state:

```bash
just reset-high  # For high-side cluster
just reset-low   # For low-side cluster
just reset-gw    # For gateway cluster
```

### Docker Cache Issues

If you encounter Docker build issues, you can clean the Docker cache:

```bash
just prune-docker
```

Sources: [justfile:500-550](), [packages/grid/backend/grid/bootstrap.py:152-155]()

## Development Tools

PySyft provides several tools to assist with development and debugging:

### Hot Reloading

Enable hot reloading in development mode:

```bash
DEV_MODE=True tox -e single_container.launch
```

In Kubernetes:

```bash
tox -e dev.k8s.hotreload
```

### Remote Debugging

Enable remote debugging:

```bash
DEBUGGER_ENABLED=True tox -e single_container.launch
```

### Monitoring with SigNoz

For monitoring and tracing:

```bash
just start-signoz
just auth-gcloud  # or just auth-az for Azure
```

Then enable tracing in your deployment:

```bash
tracing=true just deploy-high
```

Sources: [tox.ini:10-11](), [packages/grid/backend/grid/start.sh:18-55](), [justfile:193-309]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/grid/backend/backend.dockerfile](packages/grid/backend/backend.dockerfile)
- [packages/grid/backend/grid/bootstrap.py](packages/grid/backend/grid/bootstrap.py)
- [packages/grid/backend/grid/start.sh](packages/grid/backend/grid/start.sh)
- [packages/grid/frontend/frontend.dockerfile](packages/grid/frontend/frontend.dockerfile)
- [packages/syft/src/syft/custom_worker/__init__.py](packages/syft/src/syft/custom_worker/__init__.py)
- [tox.ini](tox.ini)

</details>



This page provides comprehensive documentation on deploying PySyft using Docker. It covers both single-container and multi-container deployment approaches, with detailed information on configuration, environment variables, and deployment workflows. For Kubernetes-based deployment, see [Kubernetes Deployment](#7.2).

## Overview

PySyft provides Docker images for both backend and frontend components, allowing for flexible deployment options. Docker deployment simplifies the installation process, ensures consistent environments, and facilitates scaling across various infrastructure types.

The Docker deployment architecture follows PySyft's component-based design, with containers for:
- Backend server (Datasite, Gateway)
- Frontend UI
- Database (PostgreSQL)
- Blob storage (SeaweedFS)

### Docker Deployment Architecture

```mermaid
graph TD
    subgraph "Docker Environment"
        subgraph "Backend Container"
            BackendServer["Backend Server"]
            PyTorch["PyTorch"]
            SyftLib["Syft Library"]
            Bootstrap["Bootstrap Process"]
        end
        
        subgraph "Frontend Container"
            Frontend["Vue.js Frontend"]
            NodeJS["Node.js"]
        end
        
        subgraph "Storage Containers"
            PostgreSQL[(PostgreSQL)]
            SeaweedFS[(SeaweedFS)]
        end
    end
    
    BackendServer -- "REST API" --> Frontend
    BackendServer -- "Data Storage" --> PostgreSQL
    BackendServer -- "Blob Storage" --> SeaweedFS
    
    User["User Browser"] -- "HTTPS" --> Frontend
    Client["Syft Client"] -- "API Calls" --> BackendServer
```

Sources: [packages/grid/backend/backend.dockerfile](), [packages/grid/frontend/frontend.dockerfile]()

## Docker Images

PySyft maintains several Docker images for different components of the system. These images are built using multi-stage builds to optimize size and security.

### Backend Image

The backend image is based on the Wolfi OS base image and includes:

1. Python environment with essential dependencies
2. PyTorch (CPU version)
3. The PySyft library with data science extensions
4. Server components for handling API requests

The backend Dockerfile uses a multi-stage build approach:
1. First stage (`syft_deps`): Installs Python and dependencies
2. Second stage (`backend`): Builds the final image with minimal components

```mermaid
flowchart TD
    subgraph "Backend Dockerfile Stages"
        BaseImage["Base Image<br/>cgr.dev/chainguard/wolfi-base"]
        SyftDeps["syft_deps<br/>Dependencies Installation"]
        Backend["backend<br/>Final Image"]
        
        BaseImage --> SyftDeps
        SyftDeps --> Backend
    end
    
    subgraph "Backend Container Components"
        PythonEnv["Python 3.12 Environment"]
        PyTorchCPU["PyTorch (CPU)"]
        SyftPackage["Syft Package"]
        GridBackend["Grid Backend"]
        BootstrapScript["Bootstrap Scripts"]
        StartScript["Start Script"]
    end
    
    Backend --> PythonEnv
    Backend --> PyTorchCPU
    Backend --> SyftPackage
    Backend --> GridBackend
    Backend --> BootstrapScript
    Backend --> StartScript
```

Sources: [packages/grid/backend/backend.dockerfile:1-93]()

### Frontend Image

The frontend image is similarly built with multiple stages:
1. Base stage: Sets up Node.js and pnpm
2. Dependencies stage: Installs Node.js dependencies
3. Builder stage: Builds the production-ready assets
4. Production stage: Creates the final lightweight image

```mermaid
flowchart TD
    subgraph "Frontend Dockerfile Stages"
        Base["base<br/>Node.js & PNPM"]
        Dependencies["dependencies<br/>Node Modules"]
        SyftUITests["syft-ui-tests<br/>Test Environment"]
        SyftUIDev["syft-ui-development<br/>Dev Environment"]
        Builder["builder<br/>Build Assets"]
        SyftUIProd["syft-ui-production<br/>Production Image"]
    end
    
    Base --> Dependencies
    Dependencies --> SyftUITests
    Dependencies --> SyftUIDev
    Dependencies --> Builder
    Builder --> SyftUIProd
    Dependencies --> SyftUIProd
```

Sources: [packages/grid/frontend/frontend.dockerfile:1-51]()

## Deployment Options

### Single Container Deployment

The single container deployment is ideal for development, testing, or simple production scenarios. It packages the backend server in a single container and can be configured for different server types (datasite, gateway).

To launch a single container deployment:

```bash
tox -e single_container.launch
```

This command:
1. Builds the backend Docker image
2. Runs a container with the specified configuration
3. Sets up required environment variables

You can customize the deployment with environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| N_CONSUMERS | Number of worker consumers | 1 |
| SERVER_NAME | Name of the server | test_datasite_sc |
| SERVER_TYPE | Type of server (datasite/gateway) | datasite |
| SERVER_PORT | Port to expose | 8080 |

Sources: [tox.ini:605-627]()

### Multi-Container Deployment

For production deployments, PySyft supports a multi-container approach with separate containers for backend, frontend, PostgreSQL, and SeaweedFS. This can be achieved using Docker Compose or similar orchestration tools.

The multi-container deployment separates concerns and allows for better scaling and maintenance of individual components:

```mermaid
graph TD
    subgraph "Multi-Container Deployment"
        Backend["Backend Container"]
        Frontend["Frontend Container"]
        PostgreSQL[(PostgreSQL Container)]
        SeaweedFS[(SeaweedFS Container)]
    end
    
    Backend -- "Data Storage" --> PostgreSQL
    Backend -- "Blob Storage" --> SeaweedFS
    Frontend -- "API Requests" --> Backend
    
    User["User Browser"] -- "Web Interface" --> Frontend
    Client["SyftClient"] -- "API Calls" --> Backend
```

Sources: [tox.ini:640-675]()

## Configuration

### Environment Variables

The backend container can be configured with numerous environment variables. The most important ones include:

| Variable | Description | Default |
|----------|-------------|---------|
| SERVER_NAME | Name of the server | default_server_name |
| SERVER_TYPE | Type of server (datasite/gateway) | datasite |
| SERVER_SIDE_TYPE | Side type (high/low) | high |
| RELEASE | Release mode | production |
| DEV_MODE | Development mode flag | False |
| DEBUGGER_ENABLED | Enable debugger | False |
| TRACING | Enable tracing | False |
| POSTGRESQL_HOST | PostgreSQL host | localhost |
| POSTGRESQL_PORT | PostgreSQL port | 5432 |
| POSTGRESQL_USERNAME | PostgreSQL username | syft_postgres |
| POSTGRESQL_PASSWORD | PostgreSQL password | example |
| POSTGRESQL_DBNAME | PostgreSQL database name | syftdb_postgres |

Sources: [packages/grid/backend/backend.dockerfile:70-91]()

### Credentials and Server Identity

PySyft servers require unique identities managed through private keys and UIDs. The bootstrap process handles this automatically:

1. On first startup, the container generates a server private key and UID
2. These are stored in a credentials file (`CREDENTIALS_PATH`)
3. On subsequent startups, the same credentials are reused
4. Credentials can also be provided via environment variables

```mermaid
flowchart TD
    Start["Container Start"] --> CheckEnv["Check Environment Variables"]
    CheckEnv --> CheckFile["Check Credentials File"]
    
    CheckFile -- "Credentials Exist" --> ValidateCredentials["Validate Credentials"]
    CheckFile -- "No Credentials" --> GenerateCredentials["Generate New Credentials"]
    
    GenerateCredentials --> SaveCredentials["Save to Credentials File"]
    ValidateCredentials -- "Valid" --> StartServer["Start Server"]
    ValidateCredentials -- "Invalid" --> Error["Error: Invalid Credentials"]
    
    SaveCredentials --> StartServer
```

Sources: [packages/grid/backend/grid/bootstrap.py:1-185](), [packages/grid/backend/grid/start.sh:1-62]()

## Server Startup Process

When a PySyft Docker container starts, it runs through a series of initialization steps:

1. The `start.sh` script sets up the environment
2. Server private key and UID are generated or loaded via `bootstrap.py`
3. Configuration parameters are set based on environment variables
4. OpenTelemetry is configured if tracing is enabled
5. The Uvicorn server is started with the configured application module

```mermaid
sequenceDiagram
    participant D as Docker
    participant S as start.sh
    participant B as bootstrap.py
    participant U as Uvicorn
    
    D->>S: Run container
    S->>B: Request private key
    B->>B: Check/generate credentials
    B->>S: Return private key
    S->>B: Request server UID
    B->>S: Return server UID
    S->>S: Configure environment
    S->>U: Start server process
    U->>U: Initialize FastAPI app
```

Sources: [packages/grid/backend/grid/start.sh:1-62]()

## Advanced Usage

### Development Mode

For development, you can enable hot-reloading by setting `DEV_MODE=True`. This will automatically reload the server when code changes are detected.

### Debugging

To enable remote debugging, set `DEBUGGER_ENABLED=True`. This will install `debugpy` and listen on port 5678 for debugging connections.

### Tracing

For production monitoring, you can enable tracing by setting `TRACING=true`. This configures OpenTelemetry with appropriate resource attributes.

Sources: [packages/grid/backend/grid/start.sh:15-55]()

## Common Deployment Scenarios

### Local Development

For local development, use the single container approach:

```bash
SERVER_PORT=8888 SERVER_TYPE=datasite tox -e single_container.launch
```

### Production Deployment

For production, consider using Docker Compose or Kubernetes with proper resource allocation, persistent volumes for storage, and secure network configuration.

A typical workflow:

1. Build custom images or use pre-built ones
2. Configure environment variables for your deployment
3. Set up persistent volumes for PostgreSQL and SeaweedFS
4. Configure networking with appropriate security
5. Deploy the stack
6. Verify the deployment is working

For more complex deployments, see [Kubernetes Deployment](#7.2) and [Configuration](#7.3).

Sources: [tox.ini:605-675]()

---

# Page: Kubernetes Deployment

# Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [justfile](justfile)
- [packages/grid/frontend/frontend.dockerfile](packages/grid/frontend/frontend.dockerfile)
- [tox.ini](tox.ini)

</details>



This page details how to deploy PySyft on Kubernetes (K8s), providing a production-ready environment for privacy-preserving machine learning. This guide covers local development with k3d and production deployment options. For Docker-based deployment, see [Docker Deployment](#7.1).

## Deployment Architecture Overview

PySyft uses a microservices architecture when deployed on Kubernetes, with separate deployment options for different node types.

### Cluster Types

PySyft supports three main cluster types in Kubernetes:

```mermaid
flowchart LR
    subgraph "PySyft Kubernetes Deployment"
        HighSide["Datasite High-Side\n(port: 8080)"]
        LowSide["Datasite Low-Side\n(port: 8081)"]
        Gateway["Gateway\n(port: 8082)"]
        
        HighSide <--> LowSide
        LowSide <--> Gateway
        HighSide <--> Gateway
    end
    
    Client --> Gateway
    Client --> HighSide
    Client --> LowSide
```

Sources: [justfile:12-57](), [tox.ini:3-7]()

### Cluster Components

Each cluster is composed of several services, deployed as Kubernetes resources:

```mermaid
flowchart TD
    subgraph "Kubernetes Namespace"
        direction LR
        subgraph "Core Services"
            Backend["Backend Service\n(Datasite/Gateway)"]
            Frontend["Frontend Service\n(Web UI)"]
            Proxy["Proxy Service\n(Nginx)"]
        end
        
        subgraph "Data Services"
            PostgreSQL["PostgreSQL\n(Document Store)"]
            SeaweedFS["SeaweedFS\n(Blob Storage)"]
        end
        
        subgraph "Container Services"
            Registry["Container Registry\n(For Worker Pools)"]
        end
        
        Backend <--> PostgreSQL
        Backend <--> SeaweedFS
        Backend <--> Registry
        Frontend --> Backend
        Client --> Proxy
        Proxy --> Frontend
        Proxy --> Backend
    end
```

Sources: [tox.ini:541-548](), [justfile:974-994]()

## Local Development with k3d

For local development and testing, PySyft provides tools to set up K8s clusters using [k3d](https://k3d.io/), a lightweight Kubernetes distribution that runs in Docker containers.

### Setting Up the Registry

Before deploying, you need a local container registry to store Docker images:

```mermaid
sequenceDiagram
    participant User
    participant Docker as Docker Volume
    participant K3d as k3d Registry
    participant Hosts as /etc/hosts
    
    User->>K3d: Create registry on port 5800
    User->>Docker: Create k3d-registry-vol volume
    User->>Hosts: Add k3d-registry.localhost entry
    User->>K3d: Verify registry with /v2/_catalog
```

Sources: [justfile:81-98](), [tox.ini:1075-1094]()

To start the registry:

```bash
just start-registry
```

### Creating Clusters

You can create individual clusters for different components:

```mermaid
flowchart TD
    subgraph "Cluster Creation Process"
        startRegistry["Start Registry"]
        createCluster["Create K3d Cluster\nk3d cluster create [name] --port [port]:80@loadbalancer"]
        patchCoreDNS["Patch CoreDNS\nto resolve registry hostname"]
        installCollector["Install Monitoring Collector"]
        
        startRegistry --> createCluster
        createCluster --> patchCoreDNS
        createCluster --> installCollector
    end
```

Sources: [justfile:324-347](), [tox.ini:1132-1158]()

To create specific clusters:

```bash
# High-side Datasite on port 8080
just start-high

# Low-side Datasite on port 8081
just start-low

# Gateway on port 8082
just start-gw
```

### Deploying Services

After creating clusters, deploy PySyft services using DevSpace:

```mermaid
sequenceDiagram
    participant User
    participant DevSpace
    participant K8s as Kubernetes
    participant Registry
    
    User->>DevSpace: Initialize deployment
    DevSpace->>Registry: Push container images
    DevSpace->>K8s: Apply Helm charts
    DevSpace->>K8s: Create Kubernetes resources
    K8s->>K8s: Start pods and services
    User->>K8s: Wait for pods to be ready
```

Sources: [justfile:350-373](), [tox.ini:1163-1184]()

To deploy services to specific clusters:

```bash
# Deploy to high-side
just deploy-high

# Deploy to low-side
just deploy-low

# Deploy to gateway
just deploy-gw
```

To verify deployment:

```bash
# Wait for all pods to be ready
just wait-high
just wait-low
just wait-gw
```

## Cloud Deployment

PySyft supports deployment to cloud-based Kubernetes services, including Google Kubernetes Engine (GKE) and Azure Kubernetes Service (AKS).

### Google Cloud Platform (GCP)

```mermaid
flowchart LR
    subgraph "GCP Deployment"
        Auth["Authenticate with gcloud"]
        InstallPlugin["Install gke-gcloud-auth-plugin"]
        BuildImages["Build Images for AMD64"]
        PushRegistry["Push to GCP Registry"]
        Deploy["Deploy to GKE Cluster"]
        
        Auth --> InstallPlugin
        InstallPlugin --> BuildImages
        BuildImages --> PushRegistry
        PushRegistry --> Deploy
    end
```

Sources: [justfile:444-474]()

For GCP deployment:

1. Authenticate with GCP:
   ```bash
   just auth-gcloud
   ```

2. Deploy high-side or low-side:
   ```bash
   just deploy-gcp-high [gcp_cluster] [gcp_registry_url]
   just deploy-gcp-low [gcp_cluster] [gcp_registry_url]
   ```

### Azure

```mermaid
flowchart LR
    subgraph "Azure Deployment"
        Auth["Authenticate with az CLI"]
        BuildImages["Build Images for AMD64"]
        PushRegistry["Push to Azure Container Registry"]
        Deploy["Deploy to AKS Cluster"]
        
        Auth --> BuildImages
        BuildImages --> PushRegistry
        PushRegistry --> Deploy
    end
```

Sources: [justfile:478-492]()

For Azure deployment:

1. Authenticate with Azure:
   ```bash
   just auth-az [tenant]
   ```

2. Deploy to AKS:
   ```bash
   just deploy-az-high [aks_cluster] [az_registry] [namespace]
   ```

## Helm Chart Configuration

PySyft is deployed using Helm charts, which can be configured through values files.

```mermaid
flowchart TD
    subgraph "Helm Deployment"
        BuildChart["Build Helm Chart"]
        LintChart["Lint Chart"]
        PackageChart["Package Chart"]
        DeployChart["Deploy Chart"]
        
        BuildChart --> LintChart
        LintChart --> PackageChart
        PackageChart --> DeployChart
    end
```

Sources: [tox.ini:910-954](), [tox.ini:999-1051]()

### Testing Helm Charts

To test Helm charts locally:

```bash
tox -e syft.test.helm
```

To test upgrade paths:

```bash
tox -e syft.test.helm.upgrade
```

## Monitoring and Tracing

PySyft supports monitoring and tracing with SigNoz for observability in Kubernetes deployments.

```mermaid
flowchart LR
    subgraph "Monitoring Setup"
        StartSigNoz["Start SigNoz Cluster"]
        ApplySigNoz["Install SigNoz"]
        SetupDashboards["Configure Dashboards"]
        ApplyCollector["Install OTel Collectors"]
        
        StartSigNoz --> ApplySigNoz
        ApplySigNoz --> SetupDashboards
        ApplySigNoz --> ApplyCollector
    end
    
    subgraph "Application Clusters"
        HighSide
        LowSide
        Gateway
    end
    
    ApplyCollector --> HighSide
    ApplyCollector --> LowSide
    ApplyCollector --> Gateway
```

Sources: [justfile:194-309](), [tox.ini:1115-1129]()

To set up monitoring:

1. Start SigNoz:
   ```bash
   just start-signoz
   ```

2. Enable tracing in your deployments:
   ```bash
   just tracing=true deploy-high
   ```

## Managing Deployments

### Viewing Cluster Information

```bash
# List all clusters
just list-clusters

# Get detailed info about clusters
tox -e dev.k8s.info
```

Sources: [justfile:313-316](), [tox.ini:1199-1211]()

### Accessing Cluster Resources

```bash
# Use k9s to navigate cluster resources
just k9s-high
just k9s-low
just k9s-gw
```

Sources: [justfile:127-129](), [justfile:156-158](), [justfile:186-188]()

### Cleanup and Reset

```mermaid
flowchart LR
    subgraph "Cleanup Options"
        DeleteAll["Delete All Clusters\n(just delete-all)"]
        ResetDB["Reset Database\n(just reset-high/low/gw)"]
        CleanupNS["Clean Namespace\n(just cleanup-high/low/gw)"]
        PurgeDevspace["Purge Deployment\n(tox -e dev.k8s.cleanup)"]
        
        DeleteAll
        ResetDB
        CleanupNS
        PurgeDevspace
    end
```

Sources: [justfile:502-504](), [justfile:116-120](), [justfile:145-149](), [justfile:175-179](), [tox.ini:1212-1224]()

To clean up resources:

```bash
# Reset database state
just reset-high
just reset-low
just reset-gw

# Remove all resources in a namespace
just cleanup-high
just cleanup-low
just cleanup-gw

# Delete specific clusters
just delete-high
just delete-low
just delete-gw

# Delete all clusters and registry
just delete-all
```

## Kubernetes Resource Management

PySyft's Kubernetes deployment leverages several standard Kubernetes resource types:

| Resource Type | Purpose | Component |
|---------------|---------|-----------|
| Deployment | Main application containers | Backend, Frontend, Proxy |
| StatefulSet | Stateful services | PostgreSQL, SeaweedFS |
| Service | Network access to pods | All components |
| ConfigMap | Configuration data | All components |
| Secret | Sensitive configuration | Credentials, TLS certificates |
| PersistentVolumeClaim | Storage | PostgreSQL, SeaweedFS |
| Ingress | External access | Proxy service |

Sources: [tox.ini:517-529](), [justfile:514-533]()

## Troubleshooting

For troubleshooting deployment issues:

1. Check pod status:
   ```bash
   kubectl get pods --context k3d-[cluster-name] --namespace syft
   ```

2. View logs:
   ```bash
   kubectl logs service/backend --context k3d-[cluster-name] --namespace syft
   ```

3. Check services:
   ```bash
   kubectl get services --context k3d-[cluster-name] --namespace syft
   ```

4. Verify metadata endpoint:
   ```bash
   curl http://localhost:[port]/api/v2/metadata
   ```

Sources: [tox.ini:813-816](), [tox.ini:996-998]()

## Conclusion

This guide covers the essentials of deploying PySyft on Kubernetes, from local development environments to cloud deployments. For specific configuration options and advanced setups, refer to the [Configuration](#7.3) page.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/grid/backend/grid/core/config.py](packages/grid/backend/grid/core/config.py)
- [packages/grid/default.env](packages/grid/default.env)
- [packages/syft/src/syft/serde/lib_service_registry.py](packages/syft/src/syft/serde/lib_service_registry.py)

</details>



This page provides comprehensive documentation of the PySyft configuration system, explaining how to configure PySyft servers for various deployment scenarios. The configuration system handles settings for server behavior, authentication, storage, networking, and other core components.

For deployment methods, see [Docker Deployment](#7.1) and [Kubernetes Deployment](#7.2).

## Configuration System Overview

PySyft uses a centralized configuration system based on the Pydantic library to manage settings across all components. The system prioritizes configuration sources in the following order:

1. Environment variables (highest priority)
2. Default values in the `default.env` file
3. Hardcoded defaults in the `Settings` class (lowest priority)

### Configuration Flow

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvVars["Environment Variables"]
        DefaultEnv["default.env File"]
        DefaultValues["Default Values in Settings Class"]
    end

    subgraph "Configuration System"
        SettingsClass["Settings Class (Pydantic)"]
        Validation["Validation & Type Conversion"]
        Normalization["Normalization & Derived Values"]
    end

    subgraph "System Components"
        SyftServer["Syft Server Components"]
        DataHandling["Data Handling"]
        Auth["Authentication"]
        Storage["Storage Systems"]
        WorkerPool["Worker Pool"]
    end

    EnvVars --> SettingsClass
    DefaultEnv --> EnvVars
    DefaultValues --> SettingsClass
    
    SettingsClass --> Validation
    Validation --> Normalization
    
    Normalization --> SyftServer
    Normalization --> DataHandling
    Normalization --> Auth
    Normalization --> Storage
    Normalization --> WorkerPool
```

Sources: [packages/grid/backend/grid/core/config.py:1-168](), [packages/grid/default.env:1-115]()

## Core Configuration Model

The configuration system is implemented in the `Settings` class which leverages Pydantic for type validation, default values, and environment variable loading.

```mermaid
graph TD
    Settings["Settings Class"] --> ServerConfig["Server Configuration"]
    Settings --> AuthConfig["Authentication & Security"]
    Settings --> StorageConfig["Storage Configuration"]
    Settings --> NetworkConfig["Network Configuration"]
    Settings --> WorkerConfig["Worker Configuration"]
    Settings --> EmailConfig["Email Configuration"]
    Settings --> DevConfig["Development Configuration"]
    
    ServerConfig --> SERVER_NAME["SERVER_NAME"]
    ServerConfig --> SERVER_TYPE["SERVER_TYPE"]
    ServerConfig --> SERVER_HOST["SERVER_HOST"]
    ServerConfig --> API_V2_STR["API_V2_STR"]
    
    AuthConfig --> SECRET_KEY["SECRET_KEY"]
    AuthConfig --> ACCESS_TOKEN["ACCESS_TOKEN_EXPIRE_MINUTES"]
    AuthConfig --> USERS_OPEN_REGISTRATION["USERS_OPEN_REGISTRATION"]
    
    StorageConfig --> SQLITE_PATH["SQLITE_PATH"]
    StorageConfig --> PostgreSQL["PostgreSQL Settings"]
    StorageConfig --> S3["S3/Blob Storage Settings"]
    
    NetworkConfig --> BACKEND_CORS_ORIGINS["BACKEND_CORS_ORIGINS"]
    NetworkConfig --> QUEUE_PORT["QUEUE_PORT"]
    
    WorkerConfig --> N_CONSUMERS["N_CONSUMERS"]
    WorkerConfig --> CONTAINER_HOST["CONTAINER_HOST"]
    WorkerConfig --> INMEMORY_WORKERS["INMEMORY_WORKERS"]
    
    EmailConfig --> SMTP_HOST["SMTP_HOST"]
    EmailConfig --> SMTP_PORT["SMTP_PORT"]
    EmailConfig --> EMAIL_SENDER["EMAIL_SENDER"]
    
    DevConfig --> DEV_MODE["DEV_MODE"]
    DevConfig --> TEST_MODE["TEST_MODE"]
```

Sources: [packages/grid/backend/grid/core/config.py:41-165]()

## Server Configuration Options

The key configuration categories are listed below with their most important options.

### Server Identity and API

| Configuration Option | Default Value | Description |
|----------------------|---------------|-------------|
| `SERVER_NAME` | `"default_server_name"` | Unique name identifier for the server |
| `SERVER_TYPE` | `"datasite"` | Type of server (datasite, gateway, etc.) |
| `SERVER_HOST` | `"https://localhost"` | Server host URL |
| `API_V2_STR` | `"/api/v2"` | API version prefix |
| `PROJECT_NAME` | `"grid"` | Project name (used for various defaults) |

Sources: [packages/grid/backend/grid/core/config.py:42-62](), [packages/grid/default.env:2-5]()

### Authentication and Security

| Configuration Option | Default Value | Description |
|----------------------|---------------|-------------|
| `SECRET_KEY` | Auto-generated token | Secret key for JWT token generation |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60 * 24 * 8` (8 days) | JWT token expiration time |
| `DEFAULT_ROOT_EMAIL` | `"info@openmined.org"` | Default admin email |
| `DEFAULT_ROOT_PASSWORD` | `"changethis"` | Default admin password (should be changed) |
| `USERS_OPEN_REGISTRATION` | `False` | Allow user self-registration |
| `OPEN_REGISTRATION` | `True` | Alternative flag for open registration |

Sources: [packages/grid/backend/grid/core/config.py:43-104](), [packages/grid/default.env:37-42]()

### Cross-Origin Resource Sharing (CORS)

| Configuration Option | Default Value | Description |
|----------------------|---------------|-------------|
| `BACKEND_CORS_ORIGINS` | `[]` | List of allowed origins for CORS |

The CORS configuration supports both list and string input formats:

```python
@field_validator("BACKEND_CORS_ORIGINS", mode="before")
@classmethod
def assemble_cors_origins(cls, v: str | list[str]) -> list[str] | str:
    if isinstance(v, str) and not v.startswith("["):
        return [i.strip() for i in v.split(",")]
    elif isinstance(v, list | str):
        return v
    raise ValueError(v)
```

Sources: [packages/grid/backend/grid/core/config.py:50-59](), [packages/grid/default.env:35-36]()

### Storage Configuration

#### PostgreSQL Configuration

| Configuration Option | Default Value | Description |
|----------------------|---------------|-------------|
| `POSTGRESQL_DBNAME` | `""` | PostgreSQL database name |
| `POSTGRESQL_HOST` | `""` | PostgreSQL server host |
| `POSTGRESQL_PORT` | `5432` | PostgreSQL server port |
| `POSTGRESQL_USERNAME` | `""` | PostgreSQL username |
| `POSTGRESQL_PASSWORD` | `""` | PostgreSQL password |

Sources: [packages/grid/backend/grid/core/config.py:129-133](), [packages/grid/default.env:108-114]()

#### Blob Storage (S3/SeaweedFS)

| Configuration Option | Default Value | Description |
|----------------------|---------------|-------------|
| `USE_BLOB_STORAGE` | `False` | Enable blob storage |
| `S3_ENDPOINT` | `"seaweedfs"` | S3-compatible endpoint |
| `S3_PORT` | `8333` | S3 endpoint port |
| `S3_ROOT_USER` | `"admin"` | S3 root username |
| `S3_ROOT_PWD` | `"admin"` | S3 root password |
| `S3_REGION` | `"us-east-1"` | S3 region |
| `S3_PRESIGNED_TIMEOUT_SECS` | `1800` (30 minutes) | Presigned URL expiration |
| `SEAWEED_MOUNT_PORT` | `4001` | SeaweedFS mount port |
| `MIN_SIZE_BLOB_STORAGE_MB` | `1` | Minimum size for blob storage in MB |

Sources: [packages/grid/backend/grid/core/config.py:107-119](), [packages/grid/backend/grid/core/config.py:159](), [packages/grid/default.env:65-73]()

#### SQLite Configuration

| Configuration Option | Default Value | Description |
|----------------------|---------------|-------------|
| `SQLITE_PATH` | `/tmp/data/db` | Path to SQLite database |

Sources: [packages/grid/backend/grid/core/config.py:141]()

### Worker System Configuration

| Configuration Option | Default Value | Description |
|----------------------|---------------|-------------|
| `CONTAINER_HOST` | `"docker"` | Container host type |
| `QUEUE_PORT` | `5556` | Queue communication port |
| `CREATE_PRODUCER` | `False` | Whether to create a message producer |
| `N_CONSUMERS` | `1` | Number of consumers to create |
| `INMEMORY_WORKERS` | `True` | Use in-memory workers |
| `SINGLE_CONTAINER_MODE` | `False` | Run in single container mode |
| `CONSUMER_SERVICE_NAME` | `None` | Name of consumer service |

Sources: [packages/grid/backend/grid/core/config.py:128-144](), [packages/grid/default.env:95-96]()

### Email Configuration

| Configuration Option | Default Value | Description |
|----------------------|---------------|-------------|
| `SMTP_HOST` | `""` | SMTP server host |
| `SMTP_PORT` | `587` | SMTP server port |
| `SMTP_TLS` | `True` | Use TLS for SMTP |
| `SMTP_USERNAME` | `""` | SMTP username |
| `SMTP_PASSWORD` | `""` | SMTP password |
| `EMAIL_SENDER` | `""` | Email sender address |
| `EMAILS_FROM_EMAIL` | `None` | Sender email address |
| `EMAILS_FROM_NAME` | `None` | Sender name (defaults to PROJECT_NAME) |

Sources: [packages/grid/backend/grid/core/config.py:72-94](), [packages/grid/backend/grid/core/config.py:145-150](), [packages/grid/default.env:43-46]()

### Development and Testing

| Configuration Option | Default Value | Description |
|----------------------|---------------|-------------|
| `DEV_MODE` | `False` | Enable development mode |
| `TEST_MODE` | `False` | Enable test mode |
| `TRACING_ENABLED` | `False` | Enable tracing for debugging |

Sources: [packages/grid/backend/grid/core/config.py:134](), [packages/grid/backend/grid/core/config.py:152-163](), [packages/grid/default.env:52]()

## Configuration Loading Process

```mermaid
sequenceDiagram
    participant EnvFile as "default.env"
    participant Env as "Environment Variables"
    participant Settings as "Settings Class"
    participant System as "PySyft System"
    
    EnvFile->>Env: Default values loaded first
    Env->>Settings: Environment variables loaded
    Settings->>Settings: Apply default values for missing settings
    Settings->>Settings: Validate types and constraints
    Settings->>Settings: Compute derived values
    Settings->>System: Provide configuration to system components
```

Sources: [packages/grid/backend/grid/core/config.py:41-165](), [packages/grid/default.env:1-115]()

## Configuration Methods

### Environment Variables

All configuration settings can be overridden using environment variables with the same name. For example, to set the server name, you would use:

```bash
export SERVER_NAME=my-syft-server
```

### Default Environment File

PySyft includes a `default.env` file that contains default values for all configuration settings. This file is used as a base for environment variables.

### Pydantic Configuration

The `Settings` class uses Pydantic for validation, type conversion, and default values. It includes special validators for:

1. CORS origins - Converts both string and list formats
2. Sentry DSN - Handles empty values
3. Email settings - Computes derived values
4. Boolean conversion - Handles various string boolean representations

Sources: [packages/grid/backend/grid/core/config.py:20-38](), [packages/grid/backend/grid/core/config.py:52-94]()

## Deployment-Specific Configuration

### Docker Deployment

When deploying with Docker, environment variables can be passed to containers:

```bash
docker run -e SERVER_NAME=my-server -e SERVER_TYPE=datasite openmined/syft-backend
```

See [Docker Deployment](#7.1) for more information.

### Kubernetes Deployment

For Kubernetes deployments, configuration is typically provided through ConfigMaps and Secrets:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: syft-config
data:
  SERVER_NAME: "my-k8s-server"
  SERVER_TYPE: "datasite"
  DEV_MODE: "false"
```

See [Kubernetes Deployment](#7.2) for more information.

## Best Practices

1. **Security**: 
   - Always change default secrets (`SECRET_KEY`, `DEFAULT_ROOT_PASSWORD`, `S3_ROOT_PWD`)
   - Use environment variables for sensitive information
   - Limit CORS origins to trusted domains

2. **Database Configuration**:
   - Use PostgreSQL for production deployments
   - Ensure appropriate database credentials and permissions
   - Consider database backups and redundancy

3. **Worker Configuration**:
   - Adjust `N_CONSUMERS` based on expected workload
   - Consider resource requirements when configuring worker pools

4. **Network Settings**:
   - Configure proper `SERVER_HOST` for public access
   - Set appropriate `BACKEND_CORS_ORIGINS` for web clients
   - Configure SSL/TLS for production deployments

5. **Environment-Specific Configurations**:
   - Use `DEV_MODE` or `TEST_MODE` only for non-production environments
   - Consider separate configuration files for development, staging, and production

Sources: [packages/grid/backend/grid/core/config.py:41-165](), [packages/grid/default.env:1-115]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cd-docs.yml](.github/workflows/cd-docs.yml)
- [.github/workflows/cd-post-release-tests.yml](.github/workflows/cd-post-release-tests.yml)
- [.github/workflows/cd-syft-dev.yml](.github/workflows/cd-syft-dev.yml)
- [.github/workflows/cd-syft.yml](.github/workflows/cd-syft.yml)
- [.github/workflows/cd-syftcli.yml](.github/workflows/cd-syftcli.yml)
- [.github/workflows/e2e-tests-notebook.yml](.github/workflows/e2e-tests-notebook.yml)
- [.github/workflows/post-merge-tasks.yml](.github/workflows/post-merge-tasks.yml)
- [.github/workflows/pr-tests-frontend.yml](.github/workflows/pr-tests-frontend.yml)
- [.github/workflows/pr-tests-helm-lint.yml](.github/workflows/pr-tests-helm-lint.yml)
- [.github/workflows/pr-tests-helm-upgrade.yml](.github/workflows/pr-tests-helm-upgrade.yml)
- [.github/workflows/pr-tests-linting.yml](.github/workflows/pr-tests-linting.yml)
- [.github/workflows/pr-tests-stack.yml](.github/workflows/pr-tests-stack.yml)
- [.github/workflows/pr-tests-syft.yml](.github/workflows/pr-tests-syft.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [packages/grid/frontend/frontend.dockerfile](packages/grid/frontend/frontend.dockerfile)
- [packages/grid/scripts/helm_upgrade.sh](packages/grid/scripts/helm_upgrade.sh)
- [releases.md](releases.md)
- [tox.ini](tox.ini)

</details>



This page provides a comprehensive guide for developers who want to contribute to PySyft. It covers the development environment setup, workflow, build system, testing framework, CI/CD pipeline, and versioning strategy. For information about deploying PySyft in various environments, see [Deployment](#7).

## Development Environment Setup

PySyft development supports multiple platforms and requires several tools to be installed.

### Prerequisites

- **Python:** 3.10, 3.11, or 3.12 (3.12 recommended)
- **Package Management:** pip/uv for Python dependencies
- **Containerization:** Docker for building and testing containers
- **Kubernetes:** k3d for local Kubernetes development
- **Version Control:** Git for source code management
- **PNPM:** For frontend development

### Setting Up Local Environment

1. **Clone the repository:**
   ```bash
   git clone https://github.com/OpenMined/PySyft.git
   cd PySyft
   ```

2. **Install development dependencies:**
   ```bash
   pip install uv tox tox-uv
   ```

3. **Install pre-commit hooks:**
   ```bash
   pip install pre-commit
   pre-commit install
   ```

Sources: [.pre-commit-config.yaml:1-178](), [tox.ini:58-64]()

## Development Workflow

```mermaid
graph LR
    subgraph "Development Flow"
        Dev["Developer"] --> Clone["Clone Repository"]
        Clone --> Setup["Setup Environment"]
        Setup --> Branch["Create Branch"]
        Branch --> Code["Make Code Changes"]
        Code --> Lint["Run Pre-commit Hooks"]
        Lint --> Test["Run Tests Locally"]
        Test --> PR["Create Pull Request"]
        PR --> CI["CI/CD Validation"]
        CI --> Review["Code Review"]
        Review --> Merge["Merge to dev/main"]
    end
```

Sources: [.github/workflows/pr-tests-linting.yml:1-60](), [.github/workflows/pr-tests-syft.yml:1-590](), [.github/workflows/pr-tests-stack.yml:1-1085]()

### Code Organization

PySyft is organized into multiple packages under the `packages/` directory:

- **syft:** The core PySyft library
- **grid:** Server components including backend, frontend, and Kubernetes deployments
- **syftcli:** Command-line interface for PySyft

### Making Changes

1. Create a new branch for your changes
2. Make your changes following the code style guidelines
3. Run the appropriate tests for your changes
4. Submit a pull request

### Commit Guidelines

- Use descriptive commit messages
- Reference issue numbers when applicable
- Keep commits focused on a single change

## Build System

PySyft uses tox as its primary build system, which provides a standardized way to run tests, build packages, and perform other development tasks.

```mermaid
graph TD
    subgraph "Tox Environments"
        tox["tox"] --> dev["Development\ndev.*"]
        tox --> lint["Linting\nlint"]
        tox --> test["Testing\n*.test.*"]
        tox --> docs["Documentation\nsyft.docs"]
        tox --> publish["Publishing\n*.publish"]
        tox --> build["Building\n*.build.*"]
    end
    
    dev --> k8s["Kubernetes\ndev.k8s.*"]
    dev --> container["Container\nsingle_container.*"]
    
    test --> unit["Unit Tests\n*.test.unit"]
    test --> integration["Integration Tests\n*.test.integration"]
    test --> scenario["Scenario Tests\n*.test.scenario"]
    test --> notebook["Notebook Tests\n*.test.notebook"]
```

Sources: [tox.ini:1-56](), [tox.ini:163-174]()

### Commonly Used Tox Environments

| Environment | Description |
|-------------|-------------|
| `lint` | Run linting on the codebase |
| `syft.test.unit` | Run unit tests for syft package |
| `syft.test.integration` | Run integration tests |
| `syft.test.scenario` | Run scenario tests |
| `syft.test.notebook` | Run notebook tests |
| `syft.docs` | Build documentation |
| `dev.k8s.start` | Start Kubernetes development environment |
| `dev.k8s.deploy` | Deploy to Kubernetes development environment |

Sources: [tox.ini:1-56](), [tox.ini:270-296](), [tox.ini:163-174]()

### Frontend Development

For frontend development, the project uses a Docker-based setup defined in `frontend.dockerfile`. The frontend workflow includes:

1. Development environment with hot reloading
2. Unit tests using PNPM
3. Production build and deployment

Sources: [packages/grid/frontend/frontend.dockerfile:1-51](), [.github/workflows/pr-tests-frontend.yml:1-88]()

## CI/CD Pipeline

PySyft employs an extensive CI/CD pipeline using GitHub Actions to automate testing, building, and releasing.

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
        PR["Pull Request"] --> Tests["Tests"]
        Tests --> Build["Build"]
        Tests --> Deploy["Deploy"]
        
        Build --> PostTests["Post-Release Tests"]
        
        subgraph "Testing Layers"
            unit["Unit Tests"]
            integration["Integration Tests"]
            scenario["Scenario Tests"]
            notebook["Notebook Tests"]
            helm["Helm Chart Tests"]
        end
        
        subgraph "Release Process"
            Version["Version Bump"]
            Protocol["Protocol Version Check"]
            PyPI["PyPI Release"]
            DockerHub["Docker Images Push"]
            HelmChart["Helm Chart Deploy"]
        end
        
        Tests --> unit
        Tests --> integration
        Tests --> scenario
        Tests --> notebook
        Tests --> helm
        
        Deploy --> Version
        Deploy --> Protocol
        Deploy --> PyPI
        Deploy --> DockerHub
        Deploy --> HelmChart
    end
```

Sources: [.github/workflows/cd-syft.yml:1-594](), [.github/workflows/pr-tests-stack.yml:1-1085](), [.github/workflows/pr-tests-syft.yml:1-590]()

### PR Validation Workflows

PRs to the PySyft repository trigger several validation workflows:

1. **Linting:** Checks code style and formatting
2. **Unit Tests:** Tests individual components
3. **Integration Tests:** Tests component interactions
4. **Scenario Tests:** Tests real-world scenarios
5. **Notebook Tests:** Validates Jupyter notebooks

These tests run across multiple platforms (Ubuntu, macOS, Windows) and Python versions (3.10, 3.11, 3.12).

Sources: [.github/workflows/pr-tests-linting.yml:1-60](), [.github/workflows/pr-tests-syft.yml:1-590](), [.github/workflows/pr-tests-stack.yml:1-1085]()

### Release Workflows

The release process is automated through GitHub Actions:

1. **Syft Release (`cd-syft.yml`):**
   - Builds and publishes Docker images
   - Publishes PyPI package
   - Deploys Helm charts
   - Runs post-release tests

2. **SyftCLI Release (`cd-syftcli.yml`):**
   - Builds and publishes PyPI package
   - Creates binaries for multiple platforms
   - Creates GitHub release

3. **Development Deployment (`cd-syft-dev.yml`):**
   - Builds and pushes Docker images
   - Deploys to development environment

Sources: [.github/workflows/cd-syft.yml:1-594](), [.github/workflows/cd-syftcli.yml:1-190](), [.github/workflows/cd-syft-dev.yml:1-190]()

## Testing Framework

PySyft has a comprehensive testing framework that helps ensure code quality and reliability.

```mermaid
graph TD
    subgraph "Testing Framework"
        Tests["Tests"] --> Unit["Unit Tests"]
        Tests --> Integration["Integration Tests"]
        Tests --> Scenario["Scenario Tests"]
        Tests --> Notebook["Notebook Tests"]
        
        Unit --> UnitPython["Python Processes"]
        Integration --> IntegrationPython["Python Processes"]
        Integration --> IntegrationK8s["Kubernetes"]
        
        Scenario --> ScenarioPython["Python Processes"]
        Scenario --> ScenarioK8s["Kubernetes"]
        
        Notebook --> NotebookPython["Python Processes"]
        Notebook --> NotebookK8s["Kubernetes"]
        
        ScenarioPython --> ScenarioSync["Sync Tests"]
        ScenarioK8s --> ScenarioSyncK8s["Sync Tests K8s"]
        
        NotebookPython --> NotebookScenario["Scenario Tests"]
        NotebookK8s --> NotebookScenarioK8s["Scenario Tests K8s"]
    end
```

Sources: [tox.ini:270-296](), [tox.ini:376-502](), [tox.ini:559-557]()

### Unit Tests

Unit tests focus on testing individual components in isolation. Run them with:

```bash
tox -e syft.test.unit
```

Unit tests are executed across multiple platforms and Python versions during CI.

Sources: [tox.ini:270-296](), [.github/workflows/pr-tests-syft.yml:23-99]()

### Integration Tests

Integration tests verify that different components work together correctly. Run them with:

```bash
tox -e syft.test.integration
```

For Kubernetes integration tests:

```bash
tox -e stack.test.integration.k8s
```

Sources: [tox.ini:707-736](), [tox.ini:737-836](), [.github/workflows/pr-tests-stack.yml:67-127](), [.github/workflows/pr-tests-stack.yml:128-277]()

### Scenario Tests

Scenario tests validate more complex, real-world scenarios. They come in two forms:

1. **Regular Scenario Tests:**
   ```bash
   tox -e syft.test.scenario
   ```

2. **Sync Scenario Tests:** Test data synchronization
   ```bash
   tox -e syft.test.scenario.sync
   ```

There are also Kubernetes variants of these tests.

Sources: [tox.ini:297-332](), [tox.ini:334-373](), [.github/workflows/pr-tests-syft.yml:191-293](), [.github/workflows/pr-tests-syft.yml:293-394]()

### Notebook Tests

Notebook tests run Jupyter notebooks to ensure examples are working. Run them with:

```bash
tox -e syft.test.notebook
```

For scenario notebook tests:

```bash
tox -e syft.test.notebook.scenario
```

There are also Kubernetes variants of these tests.

Sources: [tox.ini:376-413](), [tox.ini:414-470](), [.github/workflows/pr-tests-syft.yml:100-190](), [.github/workflows/pr-tests-syft.yml:395-505]()

## Versioning

PySyft follows a versioning strategy that includes both regular releases and beta releases.

```mermaid
graph LR
    subgraph "Versioning System"
        Version["Version Number\ne.g., 0.9.5"] --> Major["Major\nBreaking Changes"]
        Version --> Minor["Minor\nNew Features"]
        Version --> Patch["Patch\nBugfixes"]
        Version --> Beta["Beta\ne.g., -beta.1"]
        
        Protocol["Protocol Version"] --> ProtoMajor["Major\nIncompatible Changes"]
        Protocol --> ProtoMinor["Minor\nBackward Compatible"]
        
        Release["Release Process"] --> Stable["Stable Release"]
        Release --> BetaRelease["Beta Release"]
        
        Stable --> Tag["Git Tag"]
        Stable --> PyPI["PyPI Release"]
        Stable --> DockerHub["Docker Image"]
        
        BetaRelease --> BetaTag["Git Beta Tag"]
        BetaRelease --> BetaPyPI["PyPI Beta Release"]
        BetaRelease --> BetaDockerHub["Docker Beta Image"]
    end
```

Sources: [.github/workflows/cd-syft.yml:1-594](), [releases.md:1-32]()

### Version Numbering

PySyft follows semantic versioning:

- **Major version:** Breaking changes
- **Minor version:** New features, backward compatible
- **Patch version:** Bug fixes
- **Beta suffix:** Pre-release versions (e.g., `0.9.6-beta.1`)

The current stable version is tracked in the repository, and beta versions are created during the development cycle.

Sources: [.github/workflows/cd-syft.yml:132-137](), [releases.md:1-32]()

### Protocol Versioning

PySyft maintains protocol versioning to ensure compatibility between client and server components. The protocol version is checked and potentially bumped during the release process.

```bash
tox -e syft.protocol.check
```

Sources: [.github/workflows/cd-syft.yml:150-156](), [.github/workflows/cd-syft.yml:447-452](), [tox.ini:236-250]()

### API Snapshots

PySyft maintains API snapshots to track changes to the public API. This helps ensure backward compatibility and provides documentation for API changes.

```bash
tox -e syft.api.snapshot
```

Sources: [tox.ini:252-268](), [.github/workflows/cd-syft.yml:458-464]()

## Development Tools

### Pre-commit Hooks

PySyft uses pre-commit hooks to automate code quality checks before committing. The configuration is in `.pre-commit-config.yaml` and includes:

- Code formatting with black and isort
- Linting with ruff
- Type checking with mypy
- Other quality checks

Sources: [.pre-commit-config.yaml:1-178]()

### Docker Development

Docker is used extensively in PySyft development for testing and deployment:

- **Backend container:** `openmined/syft-backend`
- **Frontend container:** `openmined/syft-frontend`
- **SeaweedFS container:** `openmined/syft-seaweedfs`
- **Client container:** `openmined/syft-client`

These containers are built and tested as part of the CI/CD pipeline.

Sources: [.github/workflows/cd-syft.yml:167-202](), [packages/grid/frontend/frontend.dockerfile:1-51]()

### Kubernetes Development

PySyft supports Kubernetes deployments through Helm charts. The development workflow includes:

1. Starting a Kubernetes cluster with k3d
2. Building and deploying Helm charts
3. Testing the deployment

Tox environments are provided for these tasks:

```bash
tox -e dev.k8s.start
tox -e dev.k8s.deploy
```

Sources: [tox.ini:957-998](), [packages/grid/scripts/helm_upgrade.sh:1-54](), [.github/workflows/pr-tests-helm-upgrade.yml:1-67]()

## Documentation

The documentation for PySyft is built using Sphinx and deployed to GitHub Pages. To build the documentation locally:

```bash
tox -e syft.docs
```

The documentation is automatically deployed when changes are pushed to the `dev` branch.

Sources: [.github/workflows/cd-docs.yml:1-45](), [tox.ini:200-219]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [VERSION](VERSION)
- [packages/grid/VERSION](packages/grid/VERSION)
- [packages/grid/devspace.yaml](packages/grid/devspace.yaml)
- [packages/grid/frontend/frontend.dockerfile](packages/grid/frontend/frontend.dockerfile)
- [packages/grid/frontend/package.json](packages/grid/frontend/package.json)
- [packages/grid/helm/repo/index.yaml](packages/grid/helm/repo/index.yaml)
- [packages/grid/helm/syft/Chart.yaml](packages/grid/helm/syft/Chart.yaml)
- [packages/syft/setup.cfg](packages/syft/setup.cfg)
- [packages/syft/src/syft/VERSION](packages/syft/src/syft/VERSION)
- [packages/syft/src/syft/__init__.py](packages/syft/src/syft/__init__.py)
- [packages/syftcli/manifest.yml](packages/syftcli/manifest.yml)
- [tox.ini](tox.ini)

</details>



This document describes the build system used for PySyft, outlining the tools, configurations, and processes that manage versioning, packaging, testing, and deployment of the PySyft framework. For information about continuous integration and deployment pipelines, see [CI/CD Pipeline](#8.2).

## Overview

The PySyft build system manages a monorepo architecture containing multiple packages, including the core Syft library, grid components (backend, frontend), and CLI tools. It handles versioning across all components, Python package management, frontend building, Docker image creation, and Kubernetes deployment configurations.

```mermaid
graph TD
    subgraph "Build System Components"
        VM["Version Management
        .bumpversion.cfg"]
        PB["Package Building
        setup.cfg / setup.py"]
        TC["Test Configuration
        tox.ini"]
        FB["Frontend Building
        pnpm / Vite"]
        DB["Docker Building
        Dockerfiles"]
        KB["Kubernetes Deployment
        DevSpace / Helm"]
    end

    subgraph "Build Artifacts"
        PyPI["Python Packages (PyPI)"]
        DImg["Docker Images"]
        HC["Helm Charts"]
        Bin["CLI Binaries"]
    end
    
    VM --> PB
    VM --> FB
    VM --> DB
    VM --> KB
    PB --> PyPI
    FB --> DImg
    DB --> DImg
    KB --> HC
    PB --> Bin
```

Sources: [.bumpversion.cfg](), [tox.ini:1-54](), [packages/syft/setup.cfg:1-28](), [packages/grid/frontend/package.json:1-61]()

## Version Management

PySyft uses a unified version management system to ensure consistency across all components. The `.bumpversion.cfg` file controls version increments and propagates changes to all relevant files throughout the monorepo.

### Version Syntax and Management

The versioning follows a semantic versioning pattern with additional pre-release designations:

```
{major}.{minor}.{patch}-{pre}.{prenum}
```

where `pre` can be `alpha`, `beta`, or `rc` (release candidate).

```mermaid
graph LR
    subgraph "Versioning Process"
        Bump["bump2version command"] --> Config[".bumpversion.cfg"]
        Config --> Files["Updates all versioned files"]
    end
    
    subgraph "Versioned Files"
        VPy["Python Packages
        - packages/syft/__init__.py
        - VERSION files"]
        VDocker["Docker Components
        - devspace.yaml
        - worker_cpu.dockerfile"]
        VFrontend["Frontend
        - package.json"]
        VHelm["Helm Charts
        - Chart.yaml
        - values.yaml"]
        VSyftCLI["CLI
        - manifest.yml"]
    end
    
    Files --> VPy
    Files --> VDocker
    Files --> VFrontend
    Files --> VHelm
    Files --> VSyftCLI
```

Sources: [.bumpversion.cfg:1-49](), [packages/syft/src/syft/__init__.py:1-1](), [packages/grid/devspace.yaml:31-32](), [packages/grid/frontend/package.json:2-4](), [packages/grid/helm/syft/Chart.yaml:5-6](), [packages/syftcli/manifest.yml:3-4]()

## Package Structure

The PySyft repository is organized as a monorepo containing multiple packages:

| Package | Purpose |
|---------|---------|
| packages/syft | Core PySyft library for privacy-preserving machine learning |
| packages/grid | Server components including backend, frontend, and deployment configurations |
| packages/syftcli | Command-line interface for interacting with Syft servers |

```mermaid
graph TD
    Root["PySyft Repository"] --> Syft["packages/syft
    Core library"]
    Root --> Grid["packages/grid
    Server components"]
    Root --> SyftCLI["packages/syftcli
    CLI tool"]
    
    Syft --> SyftSrc["src/syft
    Source code"]
    Syft --> SyftTests["tests
    Test suite"]
    
    Grid --> Backend["backend
    Python backend"]
    Grid --> Frontend["frontend
    SvelteKit UI"]
    Grid --> Helm["helm
    K8s deployment"]
    Grid --> Dockerfiles["*.dockerfile
    Container definitions"]
```

Sources: [tox.ini:65-96](), [packages/syft/setup.cfg:1-89]()

## Building Python Packages

The core PySyft library and related packages are built using Python's standard packaging tools with configuration in `setup.cfg`.

### Dependencies and Requirements

PySyft has several categories of dependencies:

1. **Core dependencies** - Required for basic functionality
2. **Data science dependencies** - Additional ML libraries
3. **Development dependencies** - Tools for building and testing
4. **Testing plugins** - Framework for automated testing

```mermaid
graph TD
    subgraph "Python Package Building"
        Setup["setup.cfg"] --> Core["Core Dependencies
        (pydantic, fastapi, etc.)"]
        Setup --> DataScience["Data Science
        (transformers, torch, etc.)"]
        Setup --> Dev["Development Tools
        (ruff, mypy, etc.)"]
        Setup --> Test["Test Frameworks
        (pytest and plugins)"]
    end
    
    subgraph "Build Commands"
        ToxCmd["tox -e syft.publish"] --> PyBuild["python -m build"]
        PyBuild --> Wheel["wheel (.whl)"]
        PyBuild --> SDist["source dist (.tar.gz)"]
    end
```

Sources: [packages/syft/setup.cfg:18-147](), [tox.ini:97-116]()

### Building and Publishing

The build process uses Python's build module to create distribution packages:

1. **Wheel building** - Creating binary distribution for PyPI
2. **CLI building** - Creating platform-specific binaries for the CLI tool

The tox configuration includes commands for building Python packages:

- `syft.publish` - Build and publish the Syft wheel
- `syftcli.publish` - Build and publish the SyftCLI wheel
- `syftcli.build` - Build platform-specific binaries for the CLI

Sources: [tox.ini:97-160]()

## Frontend Building

The PySyft frontend is built using Node.js with pnpm as the package manager and Vite as the build tool.

```mermaid
graph TD
    subgraph "Frontend Build Process"
        PkgJSON["package.json"] --> Dependencies["Install Dependencies
        pnpm install"]
        Dependencies --> DevBuild["Development Build
        pnpm dev"]
        Dependencies --> ProdBuild["Production Build
        pnpm build"]
    end
    
    subgraph "Frontend Docker"
        Base["Base Image
        wolfi-base"] --> DependLayer["Dependencies Layer"]
        DependLayer --> TestImage["Test Image
        syft-ui-tests"]
        DependLayer --> DevImage["Development Image
        syft-ui-development"]
        DependLayer --> BuildLayer["Build Layer"]
        BuildLayer --> ProdImage["Production Image
        syft-ui-production"]
    end
```

Sources: [packages/grid/frontend/package.json:5-14](), [packages/grid/frontend/frontend.dockerfile:1-51](), [tox.ini:176-199]()

## Docker Images

PySyft uses Docker for containerization of its components. The build system manages several Docker images:

1. **Backend** - The PySyft backend server
2. **Frontend** - The web UI
3. **SeaweedFS** - File storage system
4. **Rathole** - Network tunneling (optional)
5. **Enclave Attestation** - For secure enclave support (optional)

```mermaid
graph TD
    subgraph "Docker Image Building"
        DevSpace["devspace.yaml"] --> BackendImg["Backend Image
        openmined/syft-backend"]
        DevSpace --> FrontendImg["Frontend Image
        openmined/syft-frontend"]
        DevSpace --> SeaweedFSImg["SeaweedFS Image
        openmined/syft-seaweedfs"]
    end
    
    subgraph "Optional Images"
        ProfileGateway["Gateway Profile"] --> RatholeImg["Rathole Image
        openmined/syft-rathole"]
        ProfileEnclave["Enclave Profile"] --> EnclaveImg["Enclave Image
        openmined/syft-enclave-attestation"]
    end
```

Sources: [packages/grid/devspace.yaml:36-65](), [packages/grid/devspace.yaml:178-193](), [packages/grid/devspace.yaml:251-266]()

## Testing Infrastructure

PySyft has a comprehensive testing system managed through tox, supporting multiple test types:

### Test Types

| Test Type | Purpose | Command |
|-----------|---------|---------|
| Unit Tests | Test individual components | `syft.test.unit` |
| Integration Tests | Test component interactions | `stack.test.integration` |
| Scenario Tests | Test real-world use cases | `syft.test.scenario` |
| Notebook Tests | Test Jupyter notebooks | `syft.test.notebook` |
| Security Tests | Test for vulnerabilities | `syft.test.security` |
| Frontend Tests | Test UI components | `frontend.test.unit` |

```mermaid
graph TD
    subgraph "Testing Framework"
        Tox["tox.ini"] --> Unit["Unit Tests
        pytest"]
        Tox --> Integration["Integration Tests
        Python/Docker/K8s"]
        Tox --> Scenario["Scenario Tests
        BigQuery examples"]
        Tox --> Notebook["Notebook Tests
        nbmake"]
        Tox --> Security["Security Tests
        bandit, safety"]
        Tox --> Frontend["Frontend Tests
        vitest"]
    end
    
    subgraph "Test Environments"
        Python["Python Process"] --> InMemory["In-memory Testing"]
        Docker["Docker Containers"] --> SingleContainer["Single Container Testing"]
        K8s["Kubernetes (k3d)"] --> MultiNode["Multi-node Testing"]
    end
```

Sources: [tox.ini:270-408](), [tox.ini:605-708]()

## Kubernetes Deployment

PySyft can be deployed to Kubernetes using Helm charts and DevSpace for development/testing.

```mermaid
graph TD
    subgraph "Kubernetes Deployment"
        DevSpace["devspace.yaml"] --> DevPipeline["Development Pipeline"]
        DevSpace --> DeployPipeline["Deployment Pipeline"]
        
        subgraph "Deployment Options"
            Datasite["Datasite Server"]
            Gateway["Gateway Server"]
            Enclave["Enclave Server"]
            HighLow["High/Low Side Pair"]
        end
        
        DevPipeline --> k3d["k3d Local Cluster"]
        k3d --> HelmDeploy["Helm Chart Deployment"]
        HelmDeploy --> Datasite
        HelmDeploy --> Gateway
        HelmDeploy --> Enclave
        HelmDeploy --> HighLow
    end
```

Sources: [packages/grid/devspace.yaml:4-23](), [packages/grid/devspace.yaml:123-286](), [tox.ini:910-1000]()

### Helm Chart Management

The build system includes tools for managing Helm charts for Kubernetes deployment:

- `syft.build.helm` - Build Helm chart
- `syft.package.helm` - Package Helm chart for distribution
- `syft.test.helm` - Test Helm chart deployment
- `syft.lint.helm` - Lint Helm chart for errors

Sources: [tox.ini:910-955](), [packages/grid/helm/syft/Chart.yaml:1-9]()

## Single Container Mode

For simpler deployments, PySyft provides a single container mode that combines all components:

```mermaid
graph TD
    subgraph "Single Container Deployment"
        ToxCmd["tox -e single_container.launch"] --> DockerBuild["Build Docker Image
        openmined/syft-backend:local-dev"]
        DockerBuild --> DockerRun["Run Container with
        Environment Variables"]
    end
    
    subgraph "Container Components"
        Backend["Backend Service"]
        Workers["In-memory Workers"]
        Producer["Message Producer"]
        Consumer["Message Consumer"]
    end
    
    DockerRun --> Backend
    DockerRun --> Workers
    DockerRun --> Producer
    DockerRun --> Consumer
```

Sources: [tox.ini:605-638]()

## Versioning and Protocol Management

PySyft maintains compatibility between versions through a protocol versioning system:

```mermaid
graph TD
    subgraph "Protocol Version Management"
        Check["check_or_stage_protocol()"] --> ProtocolFile["Protocol Version File"]
        Bump["bump_protocol_version()"] --> ProtocolFile
        Stage["stage_protocol_changes()"] --> ProtocolFile
    end
    
    subgraph "Version Usage"
        ClientCheck["Client Version Check"] --> CompatibilityCheck["Verify Compatibility"]
        ServerCheck["Server Version Check"] --> CompatibilityCheck
        CompatibilityCheck --> Error["Error if Incompatible"]
        CompatibilityCheck --> Continue["Proceed if Compatible"]
    end
```

Sources: [tox.ini:236-261](), [packages/syft/src/syft/__init__.py:34-37]()

## Conclusion

The PySyft build system provides comprehensive tools for managing the development lifecycle of the PySyft framework. It handles versioning, packaging, testing, and deployment across multiple environments, including Python packages, Docker containers, and Kubernetes deployments.

The system is primarily driven through tox environments defined in `tox.ini`, which orchestrate all major build, test, and deployment tasks. This provides a consistent interface for developers and CI/CD systems to work with the codebase.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cd-docs.yml](.github/workflows/cd-docs.yml)
- [.github/workflows/cd-post-release-tests.yml](.github/workflows/cd-post-release-tests.yml)
- [.github/workflows/cd-syft-dev.yml](.github/workflows/cd-syft-dev.yml)
- [.github/workflows/cd-syft.yml](.github/workflows/cd-syft.yml)
- [.github/workflows/cd-syftcli.yml](.github/workflows/cd-syftcli.yml)
- [.github/workflows/e2e-tests-notebook.yml](.github/workflows/e2e-tests-notebook.yml)
- [.github/workflows/post-merge-tasks.yml](.github/workflows/post-merge-tasks.yml)
- [.github/workflows/pr-tests-frontend.yml](.github/workflows/pr-tests-frontend.yml)
- [.github/workflows/pr-tests-helm-lint.yml](.github/workflows/pr-tests-helm-lint.yml)
- [.github/workflows/pr-tests-helm-upgrade.yml](.github/workflows/pr-tests-helm-upgrade.yml)
- [.github/workflows/pr-tests-linting.yml](.github/workflows/pr-tests-linting.yml)
- [.github/workflows/pr-tests-stack.yml](.github/workflows/pr-tests-stack.yml)
- [.github/workflows/pr-tests-syft.yml](.github/workflows/pr-tests-syft.yml)
- [packages/grid/frontend/frontend.dockerfile](packages/grid/frontend/frontend.dockerfile)
- [packages/grid/scripts/helm_upgrade.sh](packages/grid/scripts/helm_upgrade.sh)
- [tox.ini](tox.ini)

</details>



This page describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for PySyft. It covers the automated testing, building, and deployment processes that ensure code quality and facilitate reliable releases of the PySyft framework.

## Pipeline Overview

PySyft's CI/CD pipeline is implemented using GitHub Actions and follows a comprehensive approach to testing and deployment. The pipeline includes pull request validation, automated testing across multiple environments, Docker image building, Helm chart deployment, and release management.

### CI/CD Flow Diagram

```mermaid
flowchart TD
    subgraph "Continuous Integration"
        PR["Pull Request"] --> Tests["Automated Tests"]
        Tests --> |"Pass"| Merge["Merge to Branch"]
        Tests --> |"Fail"| Fixes["Fix Issues"]
        Fixes --> PR
    end

    subgraph "Continuous Deployment"
        Merge --> |"dev branch"| DevDeploy["Deploy to Dev"]
        Merge --> |"scheduled/manual"| Release["Release Process"]
        Release --> DockerBuild["Build Docker Images"]
        Release --> PyPIPublish["Publish to PyPI"]
        Release --> HelmPublish["Publish Helm Charts"]
        Release --> PostTests["Post-Release Tests"]
    end
    
    DevDeploy --> DevRegistry["Dev Container Registry"]
    DockerBuild --> DockerHub["Docker Hub"]
    PyPIPublish --> PyPI["PyPI Repository"]
    HelmPublish --> HelmRepo["Helm Repository"]
```

Sources: [.github/workflows/cd-syft.yml](), [.github/workflows/cd-syft-dev.yml](), [tox.ini]()

## Pull Request Testing Pipeline

Pull requests to the PySyft repository trigger a series of automated tests to ensure code quality and prevent regressions.

### Test Types and Workflow

```mermaid
flowchart TD
    PR["Pull Request"] --> FileFilter["File Change Detection"]
    
    FileFilter --> |"Syft Core"| SyftTests["Syft Tests"]
    FileFilter --> |"Frontend"| FrontendTests["Frontend Tests"]
    FileFilter --> |"Stack"| StackTests["Stack Tests"]
    FileFilter --> |"Any Files"| LintTests["Linting Tests"]
    
    SyftTests --> UnitTests["Unit Tests"]
    SyftTests --> NotebookTests["Notebook Tests"]
    SyftTests --> ScenarioTests["Scenario Tests"]
    
    StackTests --> Integration["Integration Tests"]
    StackTests --> K8sTests["Kubernetes Tests"]
    StackTests --> MigrationTests["Migration Tests"]
    
    LintTests --> CodeStyle["Code Style"]
    LintTests --> Protocol["Protocol Version"]
    LintTests --> APISnapshot["API Snapshot"]
```

Sources: [.github/workflows/pr-tests-linting.yml](), [.github/workflows/pr-tests-syft.yml](), [.github/workflows/pr-tests-stack.yml](), [.github/workflows/pr-tests-frontend.yml]()

### Test Matrix

The test pipeline runs on multiple operating systems and Python versions to ensure compatibility:

| Test Type | Operating Systems | Python Versions | Description |
|-----------|-------------------|-----------------|-------------|
| Linting | Ubuntu | 3.12 | Code style and protocol version checks |
| Unit Tests | Ubuntu, macOS, Windows | 3.10, 3.11, 3.12 | Core functionality tests |
| Notebook Tests | Ubuntu, macOS | 3.10, 3.11, 3.12 | Tests for tutorial notebooks |
| Scenario Tests | Ubuntu | 3.10, 3.11, 3.12 | End-to-end scenario testing |
| Frontend Tests | Ubuntu | 3.12 | UI component tests |
| Integration Tests | Ubuntu | 3.12 | Tests for integrated components |
| Kubernetes Tests | Ubuntu | 3.12 | Tests for K8s deployment |

Sources: [.github/workflows/pr-tests-syft.yml:23-33](), [.github/workflows/pr-tests-stack.yml:25-33](), [.github/workflows/pr-tests-frontend.yml:21-26]()

## Release Pipeline

The release pipeline automates the process of building, testing, and publishing PySyft releases.

### Release Flow

```mermaid
flowchart TD
    Trigger["Release Trigger<br>(Manual/Schedule)"] --> ReleaseChecks["Release Checks"]
    ReleaseChecks --> Tests["Pre-Release Tests"]
    Tests --> VersionBump["Version Bump"]
    VersionBump --> ProtocolCheck["Protocol Version Check"]
    
    subgraph "Build Process"
        ProtocolCheck --> ImageBuild["Build Docker Images"]
        ImageBuild --> MergeImages["Merge Multi-Architecture Images"]
        MergeImages --> TagImages["Tag Images"]
        TagImages --> PushImages["Push to Docker Hub"]
        
        ProtocolCheck --> BuildPyPI["Build PyPI Package"]
        BuildPyPI --> UpdateReadme["Update PyPI Readme"]
        UpdateReadme --> PublishPyPI["Publish to PyPI"]
        
        ProtocolCheck --> BuildHelm["Build Helm Chart"]
        BuildHelm --> PackageHelm["Package Helm Chart"]
        PackageHelm --> PublishHelm["Publish to Helm Repo"]
    end
    
    PushImages --> CreateRelease["Create GitHub Release"]
    PublishPyPI --> CreateRelease
    PublishHelm --> CreateRelease
    
    CreateRelease --> PostReleaseTests["Post-Release Tests"]
    CreateRelease --> UpdateInfra["Update Infrastructure Repo"]
```

Sources: [.github/workflows/cd-syft.yml:34-594]()

### Docker Image Building

The release process builds multiple Docker images for different components of the PySyft system:

| Image Name | Description | Dockerfile |
|------------|-------------|------------|
| syft-backend | Backend server for PySyft | packages/grid/backend/backend.dockerfile |
| syft-frontend | Web UI for PySyft | packages/grid/frontend/frontend.dockerfile |
| syft-seaweedfs | File storage service | packages/grid/seaweedfs/seaweedfs.dockerfile |
| syft-rathole | Network tunneling service | packages/grid/rathole/rathole.dockerfile |
| syft-enclave-attestation | Secure enclave attestation service | packages/grid/enclave/attestation/attestation.dockerfile |
| syft-client | Syft client image | packages/grid/syft-client/syft.Dockerfile |

Each image is built for both AMD64 and ARM64 architectures, then merged into multi-architecture manifests.

Sources: [.github/workflows/cd-syft.yml:167-273]()

### Version Management

The pipeline handles version management differently based on release type:

1. **Beta releases**:
   - Automatically bumps prerelease version number
   - Tags Docker images with 'beta'
   - Updates infrastructure repo's pre-release environment

2. **Stable releases**:
   - Requires manual workflow trigger
   - Tags Docker images with 'latest'
   - Updates infrastructure repo's stable environment
   - Bumps protocol version

Sources: [.github/workflows/cd-syft.yml:120-137](), [.github/workflows/cd-syft.yml:399-406]()

## Development Deployment Pipeline

A separate pipeline handles continuous deployment to development environments:

```mermaid
flowchart TD
    Trigger["Trigger<br>(Schedule/Manual)"] --> CheckChanges["Check for Changes"]
    CheckChanges --> |"New changes"| BuildImages["Build Docker Images"]
    CheckChanges --> |"No changes"| Skip["Skip Deployment"]
    
    BuildImages --> PushToRegistry["Push to Dev Registry"]
    PushToRegistry --> BuildHelm["Build Helm Chart"]
    BuildHelm --> UpdateInfra["Update Infrastructure Repo"]
```

This pipeline builds Docker images with 'dev' tags and updates the development environment configuration in the infrastructure repository.

Sources: [.github/workflows/cd-syft-dev.yml:19-190]()

## SyftCLI Release Pipeline

SyftCLI has its own dedicated release pipeline that:

1. Detects changes to SyftCLI code
2. Bumps version if needed
3. Builds and publishes the SyftCLI package to PyPI
4. Builds binaries for multiple platforms (Linux, macOS, Windows)
5. Creates GitHub releases with the binaries

Sources: [.github/workflows/cd-syftcli.yml:28-190]()

## CI/CD Configuration and Tools

### GitHub Actions Workflows

The CI/CD pipeline is implemented using GitHub Actions, with workflow files defining the processes:

| Workflow | Purpose |
|----------|---------|
| pr-tests-linting.yml | Code style and syntax checking |
| pr-tests-syft.yml | Tests for the Syft package |
| pr-tests-stack.yml | Tests for the stack components |
| pr-tests-frontend.yml | Tests for the frontend |
| cd-syft.yml | Syft release pipeline |
| cd-syftcli.yml | SyftCLI release pipeline |
| cd-syft-dev.yml | Development deployment pipeline |
| cd-docs.yml | Documentation deployment |
| cd-post-release-tests.yml | Post-release verification |

### Tox Environments

The pipeline uses tox extensively to define and run test and build environments. Key tox environments include:

```
syft.test.unit           # Unit tests
syft.test.scenario       # Scenario tests
syft.test.notebook       # Notebook tests
frontend.test.unit       # Frontend unit tests
stack.test.integration   # Integration tests
syft.publish             # Publish Syft to PyPI
syftcli.publish          # Publish SyftCLI to PyPI
syft.build.helm          # Build Helm chart
```

The full list of tox environments can be found in [tox.ini:1-1000]().

### Helm Chart Deployment

The CI/CD pipeline handles Helm chart deployment through several steps:

1. Building the chart with `syft.build.helm` tox environment
2. Packaging the chart with `syft.package.helm`
3. Updating chart repository files
4. Updating the infrastructure repository with the latest charts
5. Publishing to GitHub Pages for Helm chart hosting

For Helm chart upgrades, there's a specialized workflow that tests different upgrade paths (Beta to Dev, Prod to Beta, Prod to Dev).

Sources: [.github/workflows/cd-syft.yml:423-445](), [.github/workflows/pr-tests-helm-upgrade.yml:1-67]()

## Post-Release Testing

After a release is published, the pipeline runs post-release tests to verify the release integrity:

1. Testing installation on multiple OS and Python versions
2. Running unit tests against the installed package
3. Testing Kubernetes deployment with the released Helm chart

Sources: [.github/workflows/cd-post-release-tests.yml:32-203]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/grid/frontend/frontend.dockerfile](packages/grid/frontend/frontend.dockerfile)
- [packages/syft/MANIFEST.in](packages/syft/MANIFEST.in)
- [packages/syft/src/syft/protocol/data_protocol.py](packages/syft/src/syft/protocol/data_protocol.py)
- [packages/syft/src/syft/service/action/action_permissions.py](packages/syft/src/syft/service/action/action_permissions.py)
- [packages/syft/src/syft/service/action/action_store.py](packages/syft/src/syft/service/action/action_store.py)
- [packages/syft/src/syft/store/document_store.py](packages/syft/src/syft/store/document_store.py)
- [packages/syft/src/syft/store/kv_document_store.py](packages/syft/src/syft/store/kv_document_store.py)
- [packages/syft/src/syft/store/locks.py](packages/syft/src/syft/store/locks.py)
- [packages/syft/src/syft/store/mongo_client.py](packages/syft/src/syft/store/mongo_client.py)
- [packages/syft/src/syft/store/mongo_document_store.py](packages/syft/src/syft/store/mongo_document_store.py)
- [packages/syft/src/syft/store/sqlite_document_store.py](packages/syft/src/syft/store/sqlite_document_store.py)
- [packages/syft/tests/conftest.py](packages/syft/tests/conftest.py)
- [packages/syft/tests/syft/stores/action_store_test.py](packages/syft/tests/syft/stores/action_store_test.py)
- [packages/syft/tests/syft/stores/queue_stash_test.py](packages/syft/tests/syft/stores/queue_stash_test.py)
- [packages/syft/tests/syft/stores/store_constants_test.py](packages/syft/tests/syft/stores/store_constants_test.py)
- [packages/syft/tests/syft/worker_test.py](packages/syft/tests/syft/worker_test.py)
- [tox.ini](tox.ini)

</details>



This document provides a comprehensive overview of the testing framework used in PySyft. It covers the different types of tests, how they are organized, how to run them, and best practices for writing new tests. The goal is to assist developers in understanding and contributing to the PySyft testing ecosystem.

For information about the continuous integration and deployment pipeline, see [CI/CD Pipeline](#8.2).

## Testing Architecture

PySyft employs a multi-layered testing approach to ensure code quality and functionality. The testing architecture follows a pyramid structure, with unit tests forming the base, integration tests in the middle, and end-to-end tests at the top.

### Testing Pyramid

```mermaid
graph TD
    subgraph "End-to-End Tests"
        E2E["Notebook Tests"]
        Scenario["Scenario Tests"]
    end
    
    subgraph "Integration Tests"
        Integration["Integration Tests"]
        Stack["Stack Tests"]
    end
    
    subgraph "Unit Tests"
        Unit["Unit Tests"]
        Security["Security Tests"]
    end
    
    E2E --> Integration
    Scenario --> Integration
    Integration --> Unit
    Stack --> Unit
```

This pyramid structure ensures:
- Basic functionality is thoroughly tested at the unit level
- Component interactions are verified in integration tests
- Complete user workflows are validated through end-to-end tests

Sources:
- [tox.ini:1-55]()

### Test Components Coverage

The following diagram illustrates how different test types relate to the components of the PySyft system:

```mermaid
graph TD
    subgraph "PySyft Components"
        Client["SyftClient"]
        Server["Worker/Server"]
        Storage["DocumentStore"]
        Auth["Authentication"]
        Policy["Policy System"]
        Protocol["DataProtocol"]
        Action["ActionObject"]
    end
    
    subgraph "Test Types"
        Unit["Unit Tests"]
        Integration["Integration Tests"]
        Scenario["Scenario Tests"]
        Notebook["Notebook Tests"]
        Security["Security Tests"]
        Frontend["Frontend Tests"]
        Helm["Helm Tests"]
    end
    
    Unit --> Client
    Unit --> Server
    Unit --> Storage
    Unit --> Auth
    Unit --> Policy
    Unit --> Protocol
    Unit --> Action
    
    Integration --> Client
    Integration --> Server
    Integration --> Storage
    
    Scenario --> Client
    Scenario --> Server
    Scenario --> Storage
    Scenario --> Policy
    
    Notebook --> Client
    Notebook --> Server
    
    Security --> Auth
    Security --> Policy
    Security --> Protocol
    
    Frontend --> Client
    
    Helm --> Server
```

Sources: 
- [tox.ini:21-48]()
- [packages/syft/tests/conftest.py:1-298]()

## Test Types in Detail

### Unit Tests

Unit tests focus on testing individual functions, methods, and classes in isolation. They are the foundation of the testing pyramid and provide quick feedback on code correctness.

PySyft uses pytest for unit testing, with tests located in the `packages/syft/tests` directory. Unit tests are run with the `syft.test.unit` tox environment.

Example of a unit test:

```python
def test_action_object_add():
    raw_data = np.array([1, 2, 3])
    action_object = ActionObject.from_obj(raw_data)
    result = action_object + action_object
    x = result.syft_action_data
    y = raw_data * 2
    assert (x == y).all()
```

Unit tests for PySyft are designed to be fast and isolated, with each test focusing on a specific piece of functionality. They use in-memory databases and mocks to avoid external dependencies.

Sources:
- [packages/syft/tests/worker_test.py:198-209]()
- [tox.ini:283-296]()

### Integration Tests

Integration tests verify that different components of the system work together correctly. These tests often involve setting up real servers, clients, and workers to test their interactions.

Integration tests are run with the `stack.test.integration` and `stack.test.integration.k8s` tox environments.

```mermaid
sequenceDiagram
    participant Client as SyftClient
    participant API as API Call
    participant Worker as Worker
    participant Store as DocumentStore
    
    Client->>API: Create signed API call
    API->>Worker: Submit to worker
    Worker->>Store: Process and store data
    Store->>Worker: Return result
    Worker->>API: Format response
    API->>Client: Return signed result
```

PySyft's integration tests validate key workflows such as:
- Authentication and authorization
- Data submission and retrieval
- Code execution in secure environments
- Network communication between components

Sources:
- [packages/syft/tests/worker_test.py:250-298]()
- [tox.ini:707-737]()

### Scenario Tests

Scenario tests validate specific use cases or workflows in the system. These tests simulate real-world usage patterns and ensure that the system behaves correctly in those scenarios.

PySyft has scenario tests for various features, including BigQuery integration and synchronization between high and low sides. Scenario tests are run with the `syft.test.scenario` and `syft.test.scenario.sync` tox environments.

```mermaid
graph TD
    subgraph "Scenario Test Flow"
        Setup["Setup Test Environment"]
        CreateData["Create Test Data"]
        ExecuteScenario["Execute Scenario"]
        VerifyResults["Verify Results"]
        Cleanup["Cleanup Resources"]
    end
    
    Setup --> CreateData
    CreateData --> ExecuteScenario
    ExecuteScenario --> VerifyResults
    VerifyResults --> Cleanup
```

These tests validate complex multi-step workflows, ensuring that the entire system works correctly for specific use cases. They often involve multiple users, datasets, and operations.

Sources:
- [tox.ini:296-332]()

### Notebook Tests

Notebook tests execute Jupyter notebooks to ensure that tutorials, examples, and documentation remain functional as the codebase evolves. These tests are critical for maintaining the quality of user-facing documentation.

Notebook tests are run with various tox environments:
- `syft.test.notebook`: Tests basic API notebooks
- `syft.test.notebook.scenario`: Tests scenario-specific notebooks
- `syft.test.notebook.scenario.sync`: Tests synchronization scenario notebooks

The tests use `nbmake` to execute the notebooks and verify that they run without errors.

Sources:
- [tox.ini:376-412]()
- [tox.ini:414-471]()

### Security Tests

Security tests focus on verifying the security properties of the system, such as authentication, authorization, and data protection. These tests help ensure that PySyft maintains its privacy-preserving guarantees.

Security tests are run with the `syft.test.security` tox environment and include:
- Cryptographic verification
- Authentication checks
- Authorization enforcement
- Data protection mechanisms

Example test:
```python
def test_signing_key():
    # Test that keys are properly represented and verified
    test_signing_key = SyftSigningKey.from_string(test_signing_key_string)
    assert isinstance(test_signing_key, SyftSigningKey)
    
    # Verify key derivation
    test_verify_key = test_signing_key.verify_key
    assert test_verify_key_string == test_verify_key.verify
```

Sources:
- [packages/syft/tests/worker_test.py:48-77]()
- [tox.ini:270-282]()

### Frontend Tests

Frontend tests verify the functionality of the PySyft user interface. These include both unit tests for individual components and end-to-end tests for complete workflows.

Frontend tests are run with the `frontend.test.unit` and `frontend.test.e2e` tox environments and use tools like:
- Unit tests with a JavaScript testing framework
- Docker-based testing environment

The frontend testing is defined in the Dockerfile, which includes stages for running tests:

```dockerfile
FROM base AS dependencies
RUN --mount=type=cache,id=pnpm,target=/pnpm/store pnpm install --frozen-lockfile

FROM dependencies as syft-ui-tests
COPY vite.config.ts ./
COPY ./tests ./tests
COPY ./src/ ./src

CMD pnpm test:unit
```

Sources:
- [tox.ini:176-196]()
- [packages/grid/frontend/frontend.dockerfile:21-30]()

### Helm Tests

Helm tests validate the Kubernetes deployment configuration for PySyft. These tests ensure that the Helm charts correctly deploy the system in a Kubernetes environment.

Helm tests are run with the `syft.test.helm` and `syft.test.helm.upgrade` tox environments and verify:
- Chart syntax and structure
- Successful deployment to Kubernetes
- Proper configuration and connectivity
- Upgrade paths

Sources:
- [tox.ini:910-954]()
- [tox.ini:1000-1053]()

## Test Fixtures and Utilities

### Test Fixtures

PySyft uses pytest fixtures extensively to set up test environments and provide reusable components for tests. The main fixtures are defined in `conftest.py`.

| Fixture | Purpose |
|---------|---------|
| `worker` | Creates an in-memory Worker instance |
| `high_worker` | Creates a Worker with HIGH_SIDE server type |
| `low_worker` | Creates a Worker with LOW_SIDE server type |
| `root_datasite_client` | Provides a DatasiteClient for the root user |
| `guest_client` | Provides a DatasiteClient for a guest user |
| `ds_client` | Provides a DatasiteClient for a data scientist user |
| `small_dataset` | Creates a small test dataset |
| `big_dataset` | Creates a large test dataset |
| `protocol_file` | Sets up a temporary protocol file for testing |
| `stage_protocol` | Stages protocol changes for testing |

Example fixture definition:
```python
@pytest.fixture(scope="function")
def worker() -> Worker:
    """
    NOTE in-memory sqlite is not shared between connections, so:
    - using 2 workers (high/low) will not share a db
    - re-using a connection (e.g. for a Job worker) will not share a db
    """
    worker = sy.Worker.named(name=token_hex(16), db_url="sqlite://")
    yield worker
    worker.cleanup()
    del worker
```

Sources:
- [packages/syft/tests/conftest.py:77-158]()

### Parameterized Tests

PySyft uses pytest's parameterization to run the same test with different inputs. This is particularly useful for testing functionality across different environments or with different data.

Example of a parameterized test:
```python
@pytest.mark.parametrize(
    "queue",
    [
        pytest.lazy_fixture("queue_stash"),
    ],
)
def test_queue_stash_set_get(root_verify_key, queue: QueueStash) -> None:
    # Test implementation
```

These parameterized tests help reduce code duplication and ensure that functionality is tested across different configurations.

Sources:
- [packages/syft/tests/syft/stores/queue_stash_test.py:41-84]()

### Mock Objects

Mock objects simulate the behavior of real components for testing purposes. PySyft provides utilities for creating mock objects that mimic system components.

Example of creating a mock object:
```python
def mock_queue_object() -> QueueItem:
    worker_pool_obj = WorkerPool(
        name="mypool",
        image_id=UID(),
        max_count=0,
        worker_list=[],
    )
    linked_worker_pool = LinkedObject.from_obj(
        worker_pool_obj,
        server_uid=UID(),
        service_type=SyftWorkerPoolService,
    )
    obj = QueueItem(
        id=UID(),
        server_uid=UID(),
        method="dummy_method",
        service="dummy_service",
        args=[],
        kwargs={},
        worker_pool=linked_worker_pool,
    )
    return obj
```

Sources:
- [packages/syft/tests/syft/stores/queue_stash_test.py:17-38]()

## Running Tests

### Using Tox

Tox is the primary tool for running tests in PySyft. It creates isolated environments for testing and ensures consistent test execution across different environments.

The `tox.ini` file defines various test environments, each with its own dependencies and commands. To run tests using tox:

```bash
# Run unit tests
tox -e syft.test.unit

# Run scenario tests
tox -e syft.test.scenario

# Run notebook tests
tox -e syft.test.notebook
```

PySyft's tox configuration includes environments for different types of tests, deployment scenarios, and development tasks.

Sources:
- [tox.ini:1-55]()
- [tox.ini:163-174]()

### Test Execution Flow

The following diagram illustrates the test execution flow in PySyft:

```mermaid
sequenceDiagram
    participant Developer as "Developer"
    participant Tox as "Tox"
    participant Pytest as "Pytest"
    participant SyftCode as "PySyft Code"
    participant Fixtures as "Test Fixtures"
    participant Assertions as "Assertions"
    
    Developer->>Tox: Run test command
    Tox->>Pytest: Run specific test environment
    Pytest->>Fixtures: Set up test environment
    Fixtures->>SyftCode: Initialize components
    SyftCode->>Assertions: Execute test code
    Assertions->>Pytest: Verify results
    Pytest->>Tox: Return test status
    Tox->>Developer: Display test results
```

This flow ensures consistent test execution and provides a structured approach to testing the PySyft codebase.

Sources:
- [tox.ini:58-76]()

### Common Test Environments

The following table lists the key test environments defined in the tox.ini file:

| Environment | Description | Example Command |
|-------------|-------------|----------------|
| `syft.test.unit` | Run unit tests | `tox -e syft.test.unit` |
| `syft.test.scenario` | Run scenario tests (L2) | `tox -e syft.test.scenario` |
| `syft.test.scenario.sync` | Run sync scenario tests (L0) | `tox -e syft.test.scenario.sync` |
| `syft.test.notebook` | Run API notebook tests | `tox -e syft.test.notebook` |
| `syft.test.notebook.scenario` | Run scenario notebook tests | `tox -e syft.test.notebook.scenario` |
| `syft.test.security` | Run security tests | `tox -e syft.test.security` |
| `stack.test.integration` | Run integration tests | `tox -e stack.test.integration` |
| `stack.test.integration.k8s` | Run K8s integration tests | `tox -e stack.test.integration.k8s` |
| `frontend.test.unit` | Run frontend unit tests | `tox -e frontend.test.unit` |
| `frontend.test.e2e` | Run frontend E2E tests | `tox -e frontend.test.e2e` |
| `syft.test.helm` | Run Helm chart tests | `tox -e syft.test.helm` |

Sources:
- [tox.ini:17-54]()

## Writing New Tests

### Best Practices

When writing new tests for PySyft, follow these best practices:

1. **Test Isolation**: Each test should be independent and not rely on the state from other tests.
2. **Clear Purpose**: Each test should have a clear purpose and test one specific functionality.
3. **Descriptive Names**: Use descriptive names for test functions that explain what they're testing.
4. **Fixture Reuse**: Reuse fixtures when possible to reduce duplication and improve maintainability.
5. **Cleanup**: Ensure that tests clean up any resources they create.
6. **Assertions**: Use clear assertions that will provide helpful error messages when tests fail.

Example of a well-structured test:
```python
def test_queue_stash_update(queue: QueueStash) -> None:
    root_verify_key = queue.db.root_verify_key
    obj = mock_queue_object()
    queue.set(root_verify_key, obj, ignore_duplicates=False).unwrap()
    repeats = 5

    for idx in range(repeats):
        obj.args = [idx]

        queue.update(root_verify_key, obj).unwrap()
        assert len(queue) == 1

        item = queue.get_by_uid(root_verify_key, uid=obj.id).unwrap()
        assert item.args == [idx]

    queue.delete_by_uid(root_verify_key, uid=obj.id).unwrap()
    assert len(queue) == 0
```

Sources:
- [packages/syft/tests/syft/stores/queue_stash_test.py:91-108]()

### Test Categories

When writing tests, consider which category they fall into:

| Category | Focus | Example |
|----------|-------|---------|
| Unit Tests | Individual components | Testing a single function or class |
| Integration Tests | Component interactions | Testing client-server communication |
| Scenario Tests | Use cases | Testing a complete workflow |
| Security Tests | Security properties | Testing authentication and authorization |
| Notebook Tests | Documentation | Testing tutorial notebooks |

Choose the appropriate category based on what you're testing and follow the conventions for that category.

Sources:
- [packages/syft/tests/worker_test.py:197-371]()
- [packages/syft/tests/syft/stores/action_store_test.py:57-148]()

### Testing Store Components

The store subsystem is a critical part of PySyft, and tests for store components should verify:

1. **Basic CRUD Operations**: Create, read, update, delete operations work correctly
2. **Concurrency Handling**: Store operations work correctly under concurrent access
3. **Permission Enforcement**: Access controls are properly enforced
4. **Error Handling**: Errors are properly handled and reported

Example of testing store operations:
```python
def test_action_store_test_permissions(
    stash: ActionObjectStash, permission: ActionObjectPermission
) -> None:
    client_key = add_user(stash.db, ServiceRole.DATA_SCIENTIST)
    root_key = add_user(stash.db, ServiceRole.ADMIN)
    hacker_key = add_user(stash.db, ServiceRole.DATA_SCIENTIST)
    
    test_item_id = add_test_object(stash, client_key)
    
    access = permission(uid=test_item_id, credentials=client_key)
    access_root = permission(uid=test_item_id, credentials=root_key)
    access_hacker = permission(uid=test_item_id, credentials=hacker_key)
    
    stash.add_permission(access)
    assert stash.has_permission(access)
    assert stash.has_permission(access_root)
    assert not stash.has_permission(access_hacker)
```

Sources:
- [packages/syft/tests/syft/stores/action_store_test.py:57-92]()
- [packages/syft/tests/syft/stores/queue_stash_test.py:197-286]()

### Testing Protocol Changes

The data protocol system in PySyft is responsible for versioning and serialization. Tests for protocol changes should verify:

1. **Protocol Migration**: Objects can be migrated between protocol versions
2. **Version Compatibility**: Different versions of the protocol work correctly together
3. **Schema Validation**: Object schemas are correctly validated

Example test setup for protocol testing:
```python
@pytest.fixture(autouse=True)
def protocol_file():
    random_name = sy.UID().to_string()
    protocol_dir = sy.SYFT_PATH / "protocol"
    file_path = protocol_dir / f"{random_name}.json"
    patch_protocol_file(filepath=file_path)
    try:
        yield file_path
    finally:
        remove_file(file_path)

@pytest.fixture(autouse=True)
def stage_protocol(protocol_file: Path):
    with mock.patch(
        "syft.protocol.data_protocol.PROTOCOL_STATE_FILENAME",
        protocol_file.name,
    ):
        dp = get_data_protocol()
        stage_protocol_changes()
        yield dp.protocol_history
        dp.reset_dev_protocol()
        dp.save_history(dp.protocol_history)
```

Sources:
- [packages/syft/tests/conftest.py:77-108]()
- [packages/syft/src/syft/protocol/data_protocol.py:102-640]()

## Summary

The PySyft testing framework provides comprehensive tools for ensuring code quality and correctness. By using a combination of unit tests, integration tests, scenario tests, and other test types, PySyft maintains a high standard of reliability and security.

This document has covered:
- The overall testing architecture and organization
- The different types of tests used in PySyft
- The fixtures and utilities available for testing
- How to run tests using tox
- Best practices for writing new tests

By following these guidelines, you can contribute high-quality tests to the PySyft project and help maintain its reliability and security.

Sources:
- [tox.ini:1-55]()
- [packages/syft/tests/conftest.py:1-298]()

---

# Page: Versioning

# Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [VERSION](VERSION)
- [packages/grid/VERSION](packages/grid/VERSION)
- [packages/grid/devspace.yaml](packages/grid/devspace.yaml)
- [packages/grid/frontend/package.json](packages/grid/frontend/package.json)
- [packages/grid/helm/repo/index.yaml](packages/grid/helm/repo/index.yaml)
- [packages/grid/helm/syft/Chart.yaml](packages/grid/helm/syft/Chart.yaml)
- [packages/syft/setup.cfg](packages/syft/setup.cfg)
- [packages/syft/src/syft/VERSION](packages/syft/src/syft/VERSION)
- [packages/syft/src/syft/__init__.py](packages/syft/src/syft/__init__.py)
- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [packages/syftcli/manifest.yml](packages/syftcli/manifest.yml)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



This document describes the versioning systems used in PySyft, covering application versioning, protocol versioning, and object versioning. It explains how versions are managed, updated, and their importance in maintaining compatibility across PySyft components.

## Overview of Versioning in PySyft

PySyft implements multiple versioning systems to ensure compatibility between different components:

1. **Application Version**: The version of the PySyft package itself
2. **Protocol Version**: The version of the communication protocol between clients and servers
3. **Object Version**: Version information embedded in serializable objects

These versioning systems work together to support backward compatibility, migration of data between versions, and proper functioning of distributed components.

Sources:
[packages/syft/src/syft/__init__.py:1-1]()
[packages/syft/setup.cfg:1-3]()
[.bumpversion.cfg:1-49]()

## Application Versioning

PySyft follows a modified semantic versioning scheme with the format:

```
MAJOR.MINOR.PATCH[-PRERELEASE.NUMBER]
```

- **MAJOR**: Incremented for incompatible API changes
- **MINOR**: Incremented for new functionality that is backward-compatible
- **PATCH**: Incremented for backward-compatible bug fixes
- **PRERELEASE**: Optional identifier (`alpha`, `beta`, or `rc`) for pre-releases
- **NUMBER**: Sequential number for pre-releases within the same type

The current version is stored in multiple locations throughout the codebase to ensure consistent versioning across all components:

```mermaid
flowchart TD
    subgraph "Version Definition Files"
        A["VERSION<br>__version__ = {current_version}"]
        B["packages/syft/src/syft/__init__.py<br>__version__ = {current_version}"]
        C["packages/syft/setup.cfg<br>version = attr: {current_version}"]
        D["packages/syft/src/syft/VERSION<br>__version__ = {current_version}"]
        E["packages/grid/VERSION<br>__version__ = {current_version}"]
    end

    subgraph "Deployment Configuration"
        F["packages/grid/devspace.yaml<br>VERSION: {current_version}"]
        G["packages/grid/frontend/package.json<br>version: {current_version}"]
        H["packages/grid/helm/syft/Chart.yaml<br>version: {current_version}<br>appVersion: {current_version}"]
        I["packages/syftcli/manifest.yml<br>syftVersion: {current_version}<br>dockerTag: {current_version}"]
    end

    A --> |"propagated to"| B
    A --> |"propagated to"| C
    A --> |"propagated to"| D
    A --> |"propagated to"| E
    A --> |"used in"| F
    A --> |"used in"| G
    A --> |"used in"| H
    A --> |"used in"| I

    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
```

The application version is accessed through the `__version__` attribute in the `syft` module:

```python
import syft as sy
print(sy.__version__)  # Outputs the current version, e.g., "0.9.6-beta.6"
```

Sources:
[packages/syft/src/syft/__init__.py:1-1]()
[packages/syft/setup.cfg:1-3]()
[packages/syft/src/syft/VERSION:1-3]()
[packages/grid/VERSION:1-3]()
[VERSION:1-3]()
[packages/grid/devspace.yaml:31-31]()
[packages/grid/frontend/package.json:2-4]()
[packages/grid/helm/syft/Chart.yaml:5-6]()
[packages/syftcli/manifest.yml:3-4]()

## Version Management

PySyft uses `bumpversion` to manage version updates across all files. The configuration file `.bumpversion.cfg` defines:

1. The version format and parsing rules
2. The list of files to update when versions change
3. Pre-release stage progression (alpha → beta → rc → release)

```mermaid
flowchart LR
    subgraph "Version Update Process"
        A["Run bumpversion command"]
        B["Parse current version"]
        C["Update version in .bumpversion.cfg"]
        D["Update version in all tracked files"]
        E["Commit changes"]
    end
    
    A --> B --> C --> D --> E
    
    subgraph "Version Part Updates"
        F["bumpversion major<br>1.0.0 → 2.0.0"]
        G["bumpversion minor<br>1.0.0 → 1.1.0"]
        H["bumpversion patch<br>1.0.0 → 1.0.1"]
        I["bumpversion pre<br>1.0.0-alpha.1 → 1.0.0-beta.1"]
        J["bumpversion prenum<br>1.0.0-beta.1 → 1.0.0-beta.2"]
    end
    
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
```

The tracked files include:
- Main version files (`VERSION`, `packages/syft/src/syft/__init__.py`, etc.)
- Package configuration files (`setup.cfg`, `package.json`)
- Deployment configurations (`.yaml` files, manifests)

Sources:
[.bumpversion.cfg:1-49]()
[packages/syft/src/syft/__init__.py:1-1]()

## Protocol Versioning

PySyft implements a separate versioning system for its communication protocol to maintain compatibility between clients and servers, especially when they might be running different application versions.

Protocol versions are defined in `protocol_version.json` and are represented as integers mapped to release names:

```json
{
  "1": { "release_name": "0.9.1.json" },
  "2": { "release_name": "0.9.2.json" },
  "3": { "release_name": "0.9.3.json" },
  "4": { "release_name": "0.9.5.json" }
}
```

Each client connection includes the protocol version being used, and the server handles compatibility and translation between different protocol versions.

```mermaid
sequenceDiagram
    participant Client as "Syft Client"
    participant Server as "Syft Server"
    
    Client->>+Server: Connect with protocol version X
    Server-->>-Client: Confirm compatibility
    
    alt Protocol version matches
        Client->>Server: Continue with normal communication
    else Protocol version differs but compatible
        Client->>Server: Send request
        Note over Server: Translate from protocol version X to server version
        Server->>Server: Process request
        Note over Server: Translate response back to protocol version X
        Server->>Client: Return compatible response
    else Protocol version incompatible
        Server->>Client: Return error indicating incompatible version
    end
```

The protocol version facilitates:
- Backward compatibility for older clients connecting to newer servers
- Migration of data between different protocol versions
- Versioned serialization formats for network communication

Protocol versioning functions are provided in the `data_protocol` module:
- `bump_protocol_version` - Increment the protocol version
- `check_or_stage_protocol` - Verify protocol compatibility
- `get_data_protocol` - Retrieve protocol definition for a specific version
- `stage_protocol_changes` - Prepare changes for a new protocol version

Sources:
[packages/syft/src/syft/protocol/protocol_version.json:1-14]()
[packages/syft/src/syft/__init__.py:34-37]()
[packages/syft/src/syft/client/client.py:347-364]()

## Object Versioning

PySyft implements a sophisticated object versioning system that enables backward compatibility and migration between different versions of serializable objects.

### SyftObject Versioning

Every `SyftObject` class in PySyft includes:
- A `__canonical_name__` attribute identifying the logical entity
- A `__version__` attribute storing the object schema version

```mermaid
classDiagram
    class SyftBaseObject {
        +__canonical_name__: str
        +__version__: int
    }
    
    class SyftObject {
        Inherits SyftBaseObject
    }
    
    class UserCodeStatusCollection {
        +__canonical_name__ = "UserCodeStatusCollection"
        +__version__ = SYFT_OBJECT_VERSION_2
    }
    
    class ActionObject {
        +__canonical_name__ = "ActionObject"
        +__version__ = SYFT_OBJECT_VERSION_1
    }
    
    class Request {
        +__canonical_name__ = "Request"
        +__version__ = SYFT_OBJECT_VERSION_1
    }
    
    SyftBaseObject <|-- SyftObject
    SyftObject <|-- UserCodeStatusCollection
    SyftObject <|-- ActionObject
    SyftObject <|-- Request
```

The system supports up to 6 versions, defined by constants:
- `SYFT_OBJECT_VERSION_1` through `SYFT_OBJECT_VERSION_6`

These versioned objects enable compatibility across different PySyft versions and provide a migration path for data.

Sources:
[packages/syft/src/syft/types/syft_object.py:73-90]()
[packages/syft/src/syft/service/code/user_code.py:166-179]()
[packages/syft/src/syft/service/action/action_object.py:683-690]()

### Migration System

PySyft implements a migration system to convert objects between different versions. The `SyftMigrationRegistry` maintains mappings between object versions and handles migrations.

```mermaid
flowchart TD
    A["SyftMigrationRegistry"] -- "register_version()" --> B["Version Registry"]
    A -- "register_migration_function()" --> C["Migration Functions"]
    
    D["UserCodeStatusCollectionV1"]
    E["UserCodeStatusCollection (V2)"]
    
    F["migrate()"] --> G["Transform Functions"]
    G --> H["update_statusdict()"]
    G --> I["set_user_verify_key()"]
    
    D -- "migration" --> E
    F -- "applies to" --> D
    H -- "transforms" --> D
    I -- "transforms" --> D
```

Key components:
1. **Migration Registration**: Objects register their versions and migration functions
2. **Migration Functions**: Transform objects from one version to another
3. **Transform Context**: Carries context information during migration

Example migration (from UserCodeStatusCollectionV1 to UserCodeStatusCollection):
```python
@migrate(UserCodeStatusCollectionV1, UserCodeStatusCollection)
def migrate_user_code_status_to_v2() -> list[Callable]:
    def update_statusdict(context: TransformContext) -> TransformContext:
        # Transform implementation...
        return context
        
    def set_user_verify_key(context: TransformContext) -> TransformContext:
        # Transform implementation...
        return context
        
    return [
        make_set_default("was_requested_on_lowside", False),
        make_set_default("_has_readable_outputs_cache", None),
        update_statusdict,
        set_user_verify_key,
    ]
```

This system ensures that even as object schemas evolve, older versions can be migrated to newer ones, maintaining compatibility throughout the system.

Sources:
[packages/syft/src/syft/types/syft_object.py:192-333]()
[packages/syft/src/syft/service/code/user_code.py:379-409]()

## Version Compatibility Checks

PySyft implements version compatibility checks to ensure components work together properly:

```mermaid
flowchart TD
    A["Client Connection"] --> B["Version Check"]
    B --> C{"Versions Compatible?"}
    C -->|"Yes"| D["Continue Communication"]
    C -->|"No"| E["Raise Error"]
    
    F["requires = make_requires(LATEST_STABLE_SYFT, __version__)"] --> G["Version Requirements"]
    
    H["Object Deserialization"] --> I["Check Object Version"]
    I --> J{"Version Supported?"}
    J -->|"Yes"| K["Deserialize Directly"]
    J -->|"No"| L["Apply Migration"]
    L --> K
```

The system uses:
1. **Version comparison functions** to check compatibility between versions
2. **Requirements generation** to specify version dependencies
3. **Protocol version negotiation** between clients and servers

The version requirements are created in the `__init__.py` file:
```python
requires = make_requires(LATEST_STABLE_SYFT, __version__)
```

This ensures that when components interact, they can detect version mismatches and either:
1. Adapt through migrations and protocol versioning, or
2. Raise appropriate errors when compatibility cannot be maintained

Sources:
[packages/syft/src/syft/__init__.py:100-100]()
[packages/syft/src/syft/client/client.py:347-374]()

## Versioning for Docker Images and Deployment

PySyft uses consistent versioning across its Docker images and deployment configurations:

```mermaid
flowchart TD
    A["Application Version<br>0.9.6-beta.6"] --> B["Docker Image Tags"]
    A --> C["Helm Chart Version"]
    A --> D["Package Dependencies"]
    
    B --> E["openmined/syft-backend:0.9.6-beta.6"]
    B --> F["openmined/syft-frontend:0.9.6-beta.6"]
    B --> G["openmined/syft-seaweedfs:0.9.6-beta.6"]
    
    C --> H["helm/syft/Chart.yaml<br>version: 0.9.6-beta.6<br>appVersion: 0.9.6-beta.6"]
    
    D --> I["manifest.yml<br>syftVersion: 0.9.6-beta.6<br>dockerTag: 0.9.6-beta.6"]
```

The version is propagated to:
1. **Docker image tags** for all PySyft containers
2. **Helm chart versions** for Kubernetes deployments
3. **Configuration files** across the system

This ensures that all components in a deployment use compatible versions and can work together correctly.

Sources:
[packages/grid/devspace.yaml:25-32]()
[packages/grid/helm/syft/Chart.yaml:5-6]()
[packages/syftcli/manifest.yml:3-9]()
[packages/grid/helm/repo/index.yaml:5-16]()

## Conclusion

The versioning system in PySyft serves several critical functions:

1. **Compatibility Management**: Ensuring components can work together correctly
2. **Migration Path**: Providing clear paths for data migration between versions
3. **Release Management**: Supporting the development lifecycle from alpha to stable releases
4. **Deployment Consistency**: Maintaining version alignment across all deployment artifacts

Understanding PySyft's versioning systems is essential for developers contributing to the project, as well as for operators deploying and maintaining PySyft installations.