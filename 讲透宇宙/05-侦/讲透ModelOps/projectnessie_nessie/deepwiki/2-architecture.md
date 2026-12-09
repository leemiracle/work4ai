<!-- source: DeepWiki mcp.deepwiki.com · repo projectnessie/nessie · page 2 Architecture · fetched 2026-11-28 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/NESSIE-SPEC-2-0.md](api/NESSIE-SPEC-2-0.md)
- [api/model/src/main/java/org/projectnessie/error/ReferenceConflicts.java](api/model/src/main/java/org/projectnessie/error/ReferenceConflicts.java)
- [bom/build.gradle.kts](bom/build.gradle.kts)
- [events/quarkus/src/test/resources/application.properties](events/quarkus/src/test/resources/application.properties)
- [events/ri/build.gradle.kts](events/ri/build.gradle.kts)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/avro/KafkaAvroEventSubscriber.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/avro/KafkaAvroEventSubscriber.java)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/json/KafkaJsonEventSubscriber.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/json/KafkaJsonEventSubscriber.java)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/AbstractNatsEventSubscriber.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/AbstractNatsEventSubscriber.java)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/json/NatsJsonEventSubscriber.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/json/NatsJsonEventSubscriber.java)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/json/ViewAwareJsonPayloadMapper.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/json/ViewAwareJsonPayloadMapper.java)
- [events/ri/src/main/resources/application.properties](events/ri/src/main/resources/application.properties)
- [events/ri/src/test/java/org/projectnessie/events/ri/messaging/AbstractMessagingEventSubscriberTests.java](events/ri/src/test/java/org/projectnessie/events/ri/messaging/AbstractMessagingEventSubscriberTests.java)
- [events/ri/src/test/java/org/projectnessie/events/ri/messaging/kafka/avro/TestKafkaAvroEventSubscriber.java](events/ri/src/test/java/org/projectnessie/events/ri/messaging/kafka/avro/TestKafkaAvroEventSubscriber.java)
- [events/ri/src/test/java/org/projectnessie/events/ri/messaging/kafka/json/TestKafkaJsonEventSubscriber.java](events/ri/src/test/java/org/projectnessie/events/ri/messaging/kafka/json/TestKafkaJsonEventSubscriber.java)
- [events/ri/src/test/java/org/projectnessie/events/ri/messaging/nats/json/TestNatsJsonEventSubscriber.java](events/ri/src/test/java/org/projectnessie/events/ri/messaging/nats/json/TestNatsJsonEventSubscriber.java)
- [gradle/projects.main.properties](gradle/projects.main.properties)
- [helm/nessie/ci/rocksdb-values.yaml](helm/nessie/ci/rocksdb-values.yaml)
- [nessie-iceberg/settings.gradle.kts](nessie-iceberg/settings.gradle.kts)
- [servers/quarkus-common/build.gradle.kts](servers/quarkus-common/build.gradle.kts)
- [servers/quarkus-secrets/build.gradle.kts](servers/quarkus-secrets/build.gradle.kts)
- [servers/quarkus-server/build.gradle.kts](servers/quarkus-server/build.gradle.kts)
- [servers/quarkus-server/src/main/resources/application.properties](servers/quarkus-server/src/main/resources/application.properties)
- [servers/quarkus-tests/build.gradle.kts](servers/quarkus-tests/build.gradle.kts)
- [servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java)
- [settings.gradle.kts](settings.gradle.kts)
- [tools/server-admin/build.gradle.kts](tools/server-admin/build.gradle.kts)
- [tools/server-admin/src/main/resources/application.properties](tools/server-admin/src/main/resources/application.properties)
- [versioned/spi/src/main/java/org/projectnessie/versioned/ReferenceAlreadyExistsException.java](versioned/spi/src/main/java/org/projectnessie/versioned/ReferenceAlreadyExistsException.java)
- [versioned/spi/src/main/java/org/projectnessie/versioned/ReferenceConflictException.java](versioned/spi/src/main/java/org/projectnessie/versioned/ReferenceConflictException.java)
- [versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java](versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java)
- [versioned/storage/common-tests/src/main/java/org/projectnessie/versioned/storage/commontests/AbstractCommitLogicTests.java](versioned/storage/common-tests/src/main/java/org/projectnessie/versioned/storage/commontests/AbstractCommitLogicTests.java)
- [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogic.java](versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogic.java)
- [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogicImpl.java](versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogicImpl.java)
- [versioned/storage/common/src/test/java/org/projectnessie/versioned/storage/common/logic/TestCommitConflicts.java](versioned/storage/common/src/test/java/org/projectnessie/versioned/storage/common/logic/TestCommitConflicts.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseCommitHelper.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseCommitHelper.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseMergeTransplantSquash.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseMergeTransplantSquash.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/Merge.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/Merge.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/MergeBehaviors.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/MergeBehaviors.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/MergeSquashImpl.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/MergeSquashImpl.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/RefMapping.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/RefMapping.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/Transplant.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/Transplant.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/TransplantIndividualImpl.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/TransplantIndividualImpl.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/VersionStoreImpl.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/VersionStoreImpl.java)
- [versioned/storage/store/src/test/java/org/projectnessie/versioned/storage/versionstore/TestRefMapping.java](versioned/storage/store/src/test/java/org/projectnessie/versioned/storage/versionstore/TestRefMapping.java)
- [versioned/storage/store/src/test/java/org/projectnessie/versioned/storage/versionstore/TestVersionStoreImpl.java](versioned/storage/store/src/test/java/org/projectnessie/versioned/storage/versionstore/TestVersionStoreImpl.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractAssign.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractAssign.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommitLog.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommitLog.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommits.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommits.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractContents.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractContents.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractDiff.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractDiff.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractEntries.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractEntries.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractMerge.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractMerge.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNamespaceValidation.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNamespaceValidation.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNestedVersionStore.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNestedVersionStore.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractReferenceNotFound.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractReferenceNotFound.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractReferences.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractReferences.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractTransplant.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractTransplant.java)

</details>



This document provides a comprehensive overview of Project Nessie's architecture, explaining how its major components interact to provide Git-like versioning semantics for data lakes. It covers the core architectural components, storage backends, and integration points that form Nessie's distributed system architecture.

For specific information about individual components, please refer to the dedicated pages: [Version Control System](#2.1), [Storage Backends](#2.2), [Catalog Service](#2.3), [Events System](#2.4), and [Authentication & Authorization](#2.5).

## High-Level Architecture

The following diagram illustrates the high-level architecture of Project Nessie:

```mermaid
flowchart TD
    subgraph "Client Layer"
        CLI["CLI Client"]
        JavaClient["Java Client"]
        SparkExt["Spark Extensions"]
        IcebergCatalog["Iceberg API Catalog"]
        PythonClient["Python Client"]
    end
    
    subgraph "API Layer"
        RESTLayer["REST API Layer"]
        RESTLayer --> TreeAPI["TreeApiImpl"]
        RESTLayer --> CatalogAPI["Catalog API"]
    end
    
    subgraph "Core Services"
        TreeAPI --> VersionStore["VersionStore"]
        CatalogAPI --> CatalogService["Catalog Service"]
        
        AuthLayer["Authentication & Authorization"]
        RESTLayer <--> AuthLayer
        
        EventsSystem["Events System"]
        VersionStore --> EventsSystem
    end
    
    subgraph "Storage Layer"
        VersionStore --> CommitLogic["CommitLogic"]
        CommitLogic --> Storage["Storage Backend"]
        
        Storage --> InMemory["In-Memory"]
        Storage --> RocksDB["RocksDB"]
        Storage --> JDBC2["JDBC/PostgreSQL"]
        Storage --> MongoDB2["MongoDB"]
        Storage --> DynamoDB2["DynamoDB"]
        Storage --> Cassandra2["Cassandra"]
        Storage --> BigTable["BigTable"]
        
        CatalogService --> ObjectStorage["Object Storage"]
        ObjectStorage --> S3["S3"]
        ObjectStorage --> GCS["GCS"]
        ObjectStorage --> ADLS["ADLS"]
    end
    
    EventsSystem --> Kafka["Kafka/NATS"]
    
    CLI --> RESTLayer
    JavaClient --> RESTLayer
    SparkExt --> RESTLayer
    IcebergCatalog --> RESTLayer
    PythonClient --> RESTLayer
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:1-500](), [settings.gradle.kts:1-234](), [servers/quarkus-server/build.gradle.kts:1-314](), [servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:1-146]()

## Core Components

### Version Control System Architecture

The Version Control System is the core of Nessie, providing Git-like versioning semantics for data lake assets:

```mermaid
flowchart TB
    subgraph "Version Control Model"
        References["References<br>(Branches & Tags)"]
        Commits["Commits"]
        Contents["Contents"]
        
        References --> Commits
        Commits --> Contents
        
        Operations["Operations"]
        Operations -->|"Apply"| Commits
        Operations --> Put["Put"]
        Operations --> Delete["Delete"]
        Operations --> Unchanged["Unchanged"]
        
        Contents --> ContentKeys["Content Keys"]
        Contents --> ContentValues["Content Values"]
        
        CommonAncestor["Common Ancestor"]
        
        Merge["Merge"] -->|"Creates"| MergeCommit["Merge Commit"]
        Transplant["Transplant"] -->|"Creates"| TransplantCommit["Transplant Commit"]
        
        ConflictResolution["Conflict Resolution"]
        MergeBehavior["Merge Behaviors<br>(NORMAL, DROP, FORCE)"]
        ConflictResolution --> MergeBehavior
    end
```

Sources: [versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java:1-399](), [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractMerge.java:1-120](), [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractTransplant.java:1-115]()

### VersionStore Implementation

The VersionStore is the central interface for all version control operations. It uses a pluggable backend storage system and provides these key operations:

```mermaid
flowchart LR
    subgraph "VersionStore Interface"
        direction TB
        
        CreateRef["create(ref, hash)"]
        AssignRef["assign(ref, expectedHash, targetHash)"]
        DeleteRef["delete(ref, hash)"]
        
        CommitOp["commit(branch, referenceHash, metadata, operations)"]
        MergeOp["merge(MergeOp)"]
        TransplantOp["transplant(TransplantOp)"]
        
        GetValues["getValues(ref, keys, withValue)"]
        GetKeys["getKeys(ref, pagingToken, withContent)"]
        GetCommits["getCommits(ref, fetchAdditionalInfo)"]
        GetDiff["getDiffs(fromRef, toRef, pagingToken)"]
    end
    
    subgraph "VersionStoreImpl"
        CommitImpl["CommitImpl"]
        MergeImpl["MergeImpl"]
        TransplantImpl["TransplantImpl"]
        ContentMapping["ContentMapping"]
        RefMapping["RefMapping"]
    end
    
    subgraph "Storage Logic"
        CommitLogic["CommitLogic"]
        IndexesLogic["IndexesLogic"]
        ReferenceLogic["ReferenceLogic"]
        RepositoryLogic["RepositoryLogic"]
    end
    
    CommitOp --> CommitImpl
    MergeOp --> MergeImpl
    TransplantOp --> TransplantImpl
    
    CommitImpl --> CommitLogic
    MergeImpl --> CommitLogic
    TransplantImpl --> CommitLogic
    
    CommitLogic --> Persist["Persist Interface"]
    IndexesLogic --> Persist
    ReferenceLogic --> Persist
    RepositoryLogic --> Persist
```

Sources: [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/VersionStoreImpl.java:1-249](), [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java:1-155](), [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogicImpl.java:1-109]()

### Storage Backend Architecture

Nessie supports multiple storage backends through a pluggable architecture:

```mermaid
flowchart TB
    subgraph "Persist Interface"
        PutObj["putObj(Obj)"]
        GetObj["getObj(ObjId, ObjType)"]
        DeleteObj["deleteObj(ObjId)"]
        
        PutReference["putReference(Reference, expected)"]
        GetReference["getReference(name)"]
        DeleteReference["deleteReference(name, expected)"]
        
        ListReferences["listReferences(prefix)"]
        ListObjIds["listObjIds(objType)"]
    end
    
    subgraph "Storage Implementations"
        InMemory["InMemoryPersist"]
        RocksDB["RocksDBPersist"]
        JDBC["JDBCPersist"]
        JDBC2["JDBC2Persist"]
        MongoDB["MongoDBPersist"]
        MongoDB2["MongoDB2Persist"]
        DynamoDB["DynamoDBPersist"]
        DynamoDB2["DynamoDB2Persist"]
        Cassandra["CassandraPersist"]
        Cassandra2["Cassandra2Persist"]
        BigTable["BigTablePersist"]
    end
    
    subgraph "Storage Objects"
        CommitObj["CommitObj"]
        ContentValueObj["ContentValueObj"]
        IndexStripe["IndexStripe"]
        UniqueIdObj["UniqueIdObj"]
    end
    
    Persist["Persist Interface"] --> InMemory
    Persist --> RocksDB
    Persist --> JDBC
    Persist --> JDBC2
    Persist --> MongoDB
    Persist --> MongoDB2
    Persist --> DynamoDB
    Persist --> DynamoDB2
    Persist --> Cassandra
    Persist --> Cassandra2
    Persist --> BigTable
```

Sources: [servers/quarkus-common/build.gradle.kts:1-105](), [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseCommitHelper.java:1-125](), [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogic.java:1-20]()

### Catalog Service Architecture

The Catalog Service connects Nessie's version control with cloud object storage systems:

```mermaid
flowchart TB
    subgraph "Catalog Service"
        CatalogService["CatalogService"]
        
        CatalogService --> Warehouses["Warehouses"]
        Warehouses --> Warehouse1["Warehouse 1"]
        Warehouses --> Warehouse2["Warehouse 2"]
        
        CatalogService --> SecretsManager["Secrets Manager"]
        SecretsManager --> Vault["HashiCorp Vault"]
        SecretsManager --> AWSSecrets["AWS Secrets Manager"]
        SecretsManager --> GCPSecrets["GCP Secret Manager"]
        SecretsManager --> AzureKeyVault["Azure Key Vault"]
        
        CatalogService --> ObjectStoreService["Object Store Service"]
    end
    
    subgraph "Object Store Implementations"
        S3Service["S3 Service"]
        GCSService["GCS Service"]
        ADLSService["ADLS Service"]
        
        ObjectStoreService --> S3Service
        ObjectStoreService --> GCSService
        ObjectStoreService --> ADLSService
    end
    
    subgraph "Iceberg Integration"
        IcebergFormat["Iceberg Format"]
        IcebergConfig["Iceberg Configuration"]
        
        CatalogService --> IcebergFormat
        CatalogService --> IcebergConfig
    end
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:67-133](), [bom/build.gradle.kts:120-138]()

### Events System Architecture

The Events System provides asynchronous processing capabilities:

```mermaid
flowchart LR
    subgraph "Events System"
        EventsAPI["Events API"]
        EventsSPI["Events SPI"]
        EventsService["Events Service"]
        EventsQuarkus["Events Quarkus Integration"]
        EventsRI["Reference Implementation"]
        
        EventsAPI --> EventsSPI
        EventsSPI --> EventsService
        EventsService --> EventsQuarkus
        EventsQuarkus --> EventsRI
    end
    
    subgraph "Event Producers"
        VersionStore["VersionStore"] -->|"Generates Events"| EventsService
    end
    
    subgraph "Event Serialization"
        JSONSerializer["JSON Serializer"]
        AvroSerializer["Avro Serializer"]
        
        EventsRI --> JSONSerializer
        EventsRI --> AvroSerializer
    end
    
    subgraph "Messaging Transports"
        KafkaTransport["Kafka Transport"]
        NATSTransport["NATS Transport"]
        
        EventsRI --> KafkaTransport
        EventsRI --> NATSTransport
    end
    
    subgraph "Event Consumers"
        ExternalConsumers["External Consumers"]
        
        KafkaTransport --> ExternalConsumers
        NATSTransport --> ExternalConsumers
    end
```

Sources: [events/ri/build.gradle.kts:1-86](), [events/ri/src/main/resources/application.properties:1-50](), [events/ri/src/test/java/org/projectnessie/events/ri/messaging/nats/json/TestNatsJsonEventSubscriber.java:1-20]()

## Server Architecture

Nessie is implemented as a Quarkus-based server with a modular architecture:

```mermaid
flowchart TB
    subgraph "Nessie Quarkus Server"
        REST["REST Layer"]
        TreeService["Tree Service"]
        CatalogService["Catalog Service"]
        Auth["Authentication & Authorization"]
        Config["Configuration Service"]
        Metrics["Metrics & Telemetry"]
    end
    
    subgraph "Core Libraries"
        VersionStore["Version Store"]
        VersionedStorage["Versioned Storage"]
        CatalogAPI["Catalog API"]
        EventsAPI["Events API"]
        Model["Data Model"]
    end
    
    subgraph "Framework Integration"
        Quarkus["Quarkus"]
        OpenTelemetry["OpenTelemetry"]
        OIDC["OpenID Connect"]
        Micrometer["Micrometer"]
    end
    
    REST --> TreeService
    REST --> CatalogService
    REST --> Auth
    
    TreeService --> VersionStore
    CatalogService --> CatalogAPI
    
    VersionStore --> VersionedStorage
    
    Auth --> OIDC
    Metrics --> OpenTelemetry
    Metrics --> Micrometer
    
    Quarkus --> REST
```

Sources: [servers/quarkus-server/build.gradle.kts:1-314](), [servers/quarkus-server/src/main/resources/application.properties:1-500]()

## Security Architecture

The authentication and authorization flow in Nessie:

```mermaid
sequenceDiagram
    participant Client
    participant NessieAPI as "Nessie API"
    participant Auth as "Authorization Layer"
    participant OIDC as "OIDC Provider"
    participant TreeService as "Tree Service"
    participant VersionStore as "Version Store"
    
    Client->>OIDC: 1. Request token
    OIDC-->>Client: 2. Return token
    Client->>NessieAPI: 3. API request with bearer token
    NessieAPI->>Auth: 4. Validate token
    Auth->>OIDC: 5. Verify token (if needed)
    OIDC-->>Auth: 6. Token validation result
    
    alt Valid Token
        Auth->>Auth: 7. Apply authorization rules<br>using CEL expressions
        alt Authorized
            Auth-->>NessieAPI: 8. Access granted
            NessieAPI->>TreeService: 9. Execute operation
            TreeService->>VersionStore: 10. Perform operation
            VersionStore-->>TreeService: 11. Operation result
            TreeService-->>NessieAPI: 12. Process result
            NessieAPI-->>Client: 13. Success response
        else Not Authorized
            Auth-->>NessieAPI: 8. Access denied
            NessieAPI-->>Client: 9. 403 Forbidden
        end
    else Invalid Token
        Auth-->>NessieAPI: 7. Authentication failed
        NessieAPI-->>Client: 8. 401 Unauthorized
    end
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:137-178](), [servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:147-456]()

## Storage Implementation Details

Nessie's storage backends implement a common versioning model. The following diagram shows the core storage objects and their relationships:

```mermaid
flowchart TB
    subgraph "Storage Object Model"
        Ref["Reference"]
        Ref -->|"points to"| CommitObj["CommitObj"]
        
        CommitObj -->|"parent"| ParentCommit["CommitObj"]
        CommitObj -->|"contains"| CommitOps["CommitOp[]"]
        CommitObj -->|"contains"| CommitMeta["Commit Metadata"]
        
        CommitOps -->|"references"| ContentValueObj["ContentValueObj"]
        CommitOps -->|"has"| StoreKey["StoreKey"]
        
        IndexStripe["IndexStripe"] -->|"indexes"| StoreKey
    end
    
    subgraph "Commit Operations"
        Add["Add Operation"]
        Remove["Remove Operation"]
        Unchanged["Unchanged Operation"]
        
        CommitOps --> Add
        CommitOps --> Remove
        CommitOps --> Unchanged
    end
    
    subgraph "Object Store"
        PersistImpl["Persist Implementation"]
        PersistImpl -->|"stores"| CommitObj
        PersistImpl -->|"stores"| ContentValueObj
        PersistImpl -->|"stores"| Ref
        PersistImpl -->|"stores"| IndexStripe
    end
```

Sources: [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java:1-155](), [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseCommitHelper.java:1-125](), [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogicImpl.java:1-109]()

## Key Operations

The following sections illustrate the core operations in Nessie.

### Commit Operation Flow

```mermaid
sequenceDiagram
    participant Client
    participant TreeAPI as "TreeApiImpl"
    participant CommitImpl as "CommitImpl"
    participant CommitLogic as "CommitLogic"
    participant Persist as "Persist"
    
    Client->>TreeAPI: commit(branch, hash, meta, operations)
    TreeAPI->>TreeAPI: Validate operations
    TreeAPI->>TreeAPI: Check authorization
    
    TreeAPI->>CommitImpl: commit(retryState, meta, operations)
    
    CommitImpl->>CommitImpl: Build CreateCommit with operations
    CommitImpl->>CommitImpl: Generate content IDs for new contents
    CommitImpl->>CommitImpl: Run commit validator
    
    CommitImpl->>CommitLogic: buildCommitObj(createCommit)
    CommitLogic-->>CommitImpl: New commit object
    
    CommitImpl->>CommitLogic: storeCommit(newHead, objectsToStore)
    CommitLogic->>Persist: putObj(contentValueObj)
    Persist-->>CommitLogic: Content stored
    CommitLogic->>Persist: putObj(commitObj)
    Persist-->>CommitLogic: Commit stored
    CommitLogic-->>CommitImpl: Storage result
    
    CommitImpl->>Persist: putReference(reference, expectedValue)
    Persist-->>CommitImpl: Reference updated
    
    CommitImpl-->>TreeAPI: CommitResult
    TreeAPI-->>Client: CommitResponse
```

Sources: [servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:457-784](), [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java:155-272](), [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommits.java:1-168]()

### Merge Operation Flow

```mermaid
sequenceDiagram
    participant Client
    participant TreeAPI as "TreeApiImpl"
    participant MergeImpl as "MergeImpl"
    participant CommitLogic as "CommitLogic"
    participant Persist as "Persist"
    
    Client->>TreeAPI: merge(MergeOp)
    TreeAPI->>TreeAPI: Validate operation
    TreeAPI->>TreeAPI: Check authorization
    
    TreeAPI->>MergeImpl: merge(retryState, mergeOp)
    
    MergeImpl->>CommitLogic: findMergeBase(source, target)
    CommitLogic-->>MergeImpl: Common ancestor
    
    MergeImpl->>CommitLogic: buildIndex(source)
    CommitLogic-->>MergeImpl: Source index
    MergeImpl->>CommitLogic: buildIndex(target)
    CommitLogic-->>MergeImpl: Target index
    MergeImpl->>CommitLogic: buildIndex(commonAncestor)
    CommitLogic-->>MergeImpl: Ancestor index
    
    MergeImpl->>MergeImpl: Compute content changes
    
    alt Has conflicts
        MergeImpl->>MergeImpl: Process merge key behaviors
        MergeImpl->>MergeImpl: Resolve conflicts
    end
    
    alt No conflicts or all resolved
        MergeImpl->>CommitLogic: buildCommitObj(createCommit)
        CommitLogic-->>MergeImpl: Merge commit object
        
        MergeImpl->>CommitLogic: storeCommit(mergeCommit, objectsToStore)
        CommitLogic-->>MergeImpl: Storage result
        
        MergeImpl->>Persist: putReference(reference, expectedValue)
        Persist-->>MergeImpl: Reference updated
        
        MergeImpl-->>TreeAPI: MergeResult(success=true)
    else Unresolved conflicts
        MergeImpl-->>TreeAPI: MergeResult(success=false, conflicts)
    end
    
    TreeAPI-->>Client: MergeResponse
```

Sources: [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractMerge.java:120-469](), [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseMergeTransplantSquash.java:1-40]()

## Deployment Architecture

Nessie can be deployed in various configurations:

```mermaid
flowchart TB
    subgraph "Deployment Options"
        direction TB
        
        Docker["Docker Images"]
        Docker --> Server["Nessie Server"]
        Docker --> GCTool["Garbage Collection Tool"]
        Docker --> AdminTool["Server Admin Tool"]
        Docker --> CLI["Nessie CLI"]
        
        Kubernetes["Kubernetes"]
        Kubernetes --> HelmChart["Helm Chart"]
        
        CICD["CI/CD"]
        CICD --> MavenCentral["Maven Central"]
        CICD --> DockerHub["Docker Hub"]
        CICD --> QuarkusJars["Quarkus JARs"]
    end
    
    subgraph "Scaling Pattern"
        StatelessServers["Stateless Server Instances"]
        SharedBackend["Shared Backend Storage"]
        
        StatelessServers --> SharedBackend
    end
    
    subgraph "Integration Pattern"
        DataEngineering["Data Engineering"]
        DataEngineering --> Spark["Apache Spark"]
        DataEngineering --> Flink["Apache Flink"]
        
        DataScience["Data Science"]
        DataScience --> Notebooks["Jupyter Notebooks"]
        DataScience --> Python["Python Libraries"]
        
        DataOps["DataOps"]
        DataOps --> CI["CI/CD Pipelines"]
        DataOps --> GitOps["GitOps Tools"]
    end
```

Sources: [tools/server-admin/build.gradle.kts:1-197](), [servers/quarkus-tests/build.gradle.kts:1-64](), [helm/nessie/ci/rocksdb-values.yaml:1-3]()

## Integration Architecture

Nessie integrates with various systems in the data ecosystem:

```mermaid
flowchart TB
    subgraph "Nessie Core"
        NessieServer["Nessie Server"]
    end
    
    subgraph "Data Formats"
        IcebergFormat["Apache Iceberg"]
        DeltaFormat["Delta Lake"]
        HudiFormat["Apache Hudi"]
    end
    
    subgraph "Processing Engines"
        SparkEngine["Apache Spark"]
        FlinkEngine["Apache Flink"]
        TrinoEngine["Trino"]
    end
    
    subgraph "Object Storage"
        S3Storage["Amazon S3"]
        GCSStorage["Google Cloud Storage"]
        ADLSStorage["Azure Data Lake Storage"]
    end
    
    subgraph "Client Tools"
        PythonClient["Python Client"]
        JavaClient["Java Client"]
        CLITool["CLI"]
        SparkExtensions["Spark Extensions"]
    end
    
    NessieServer <-->|"Tables"| IcebergFormat
    NessieServer <-->|"Tables"| DeltaFormat
    NessieServer <-->|"Tables"| HudiFormat
    
    IcebergFormat <-->|"Read/Write"| SparkEngine
    IcebergFormat <-->|"Read/Write"| FlinkEngine
    IcebergFormat <-->|"Read/Write"| TrinoEngine
    
    IcebergFormat <-->|"Store Files"| S3Storage
    IcebergFormat <-->|"Store Files"| GCSStorage
    IcebergFormat <-->|"Store Files"| ADLSStorage
    
    PythonClient -->|"API Calls"| NessieServer
    JavaClient -->|"API Calls"| NessieServer
    CLITool -->|"API Calls"| NessieServer
    SparkExtensions -->|"API Calls"| NessieServer
```

Sources: [nessie-iceberg/settings.gradle.kts:1-115](), [bom/build.gradle.kts:1-173]()

## Conclusion

Nessie's architecture provides a flexible, scalable, and extensible system for version control of data in data lakes. The modular design allows for customization and integration with various storage backends and client systems, making it adaptable to different deployment scenarios and requirements.

The separation between the version control metadata (stored in the VersionStore) and the actual data files (stored in object storage systems) enables efficient management of data assets while maintaining the versioning semantics similar to Git.

---

