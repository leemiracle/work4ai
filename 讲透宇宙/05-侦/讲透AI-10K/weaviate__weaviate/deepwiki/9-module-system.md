<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · page 9 Module System · fetched 2026-11-19 -->

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entities/modulecapabilities/backup.go](entities/modulecapabilities/backup.go)
- [modules/backup-azure/client.go](modules/backup-azure/client.go)
- [modules/backup-azure/module.go](modules/backup-azure/module.go)
- [modules/backup-filesystem/backup.go](modules/backup-filesystem/backup.go)
- [modules/backup-filesystem/backup_test.go](modules/backup-filesystem/backup_test.go)
- [modules/backup-filesystem/module.go](modules/backup-filesystem/module.go)
- [modules/backup-gcs/client.go](modules/backup-gcs/client.go)
- [modules/backup-gcs/client_test.go](modules/backup-gcs/client_test.go)
- [modules/backup-gcs/module.go](modules/backup-gcs/module.go)
- [modules/backup-s3/client.go](modules/backup-s3/client.go)
- [modules/backup-s3/client_test.go](modules/backup-s3/client_test.go)
- [modules/backup-s3/config.go](modules/backup-s3/config.go)
- [modules/backup-s3/module.go](modules/backup-s3/module.go)
- [usecases/modules/modules.go](usecases/modules/modules.go)
- [usecases/modules/modules_test.go](usecases/modules/modules_test.go)
- [usecases/modules/searchers_test.go](usecases/modules/searchers_test.go)

</details>



Weaviate is designed as a modular system where core database functionality is extended by specialized modules. These modules handle complex tasks such as vectorization, generative AI, reranking, and cloud-native backup operations. This architecture allows Weaviate to remain "AI-native" by offloading model-specific logic to dedicated components while maintaining a high-performance core.

## Overview of the Module System

The module system is managed by the `modules.Provider`, which acts as a central registry for all enabled modules. It handles the lifecycle management of modules from registration to initialization and shutdown, and validates capabilities for GraphQL and REST integration [usecases/modules/modules.go:12-210]().

### Module Types and Categories

Modules are categorized by the `ModuleType` enum, which determines their primary role in the system. Typical module types include:

| Module Type | Description | Examples |
| :--- | :--- | :--- |
| `Text2Vec` | Transforms text into single vectors (1:1) | `text2vec-transformers` |
| `Text2ManyVec` | Transforms text into multiple vectors (1:N or batch optimized) | `text2vec-openai`, `text2vec-cohere` |
| `Multi2Vec` | Transforms multiple modalities (image, text, etc.) | `multi2vec-clip` |
| `Img2Vec` | Transforms images into vectors | `img2vec-neural` |
| `Text2TextGenerative` | Performs Retrieval-Augmented Generation (RAG) and generative AI tasks | `generative-openai`, `generative-anthropic` |
| `Backup` | Provides storage backends for backups and offloading | `backup-s3`, `backup-gcs`, `backup-azure`, `backup-filesystem` |

Each module interfaces with the system through standardized capability interfaces such as vectorizers, searchers, and backup backends, enabling seamless integration [entities/modulecapabilities/module.go:24-43](), [usecases/modules/modules.go:70-95]().

### Code Entity Relationship

The diagram below illustrates the relationship between natural language concepts and their implemented code entities in Weaviate’s module system.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        MODULES["Module Registration and Discovery"]
        LIFECYCLE["Module Lifecycle and Initialization"]
        GRAPHQL["GraphQL Argument and Property Extensions"]
        VECTOR["Vectorization and Search Capabilities"]
        BACKUP["Backup and Offload Management"]
    end

    subgraph "Code Entity Space"
        PROVIDER["Provider (usecases/modules/modules.go)"]
        MODULE["Module Interface (entities/modulecapabilities/module.go)"]
        GRAPHQL_ARG["GraphQLArguments Interface"]
        VECTOR_CAP["Vectorizer[T] Interface (generic)"]
        SEARCHER_CAP["Searcher Interface"]
        BACKUP_BACKEND["BackupBackend Interface (entities/modulecapabilities/backup.go)"]
        MODULE_EXT["ModuleExtension Interface"]
        MODULE_DEP["ModuleDependency Interface"]
    end

    MODULES -->|Register(mod Module)| PROVIDER
    LIFECYCLE -->|Init(ctx, params)| MODULE
    GRAPHQL -->|Arguments() map[string]GraphQLArgument| GRAPHQL_ARG
    VECTOR -->|VectorizeBatch(ctx, objs, skip, cfg)| VECTOR_CAP
    VECTOR -->|Search()| SEARCHER_CAP
    BACKUP -->|Backup backend implementation| BACKUP_BACKEND
    PROVIDER --> MODULE
    MODULE_EXT --> MODULE
    MODULE_DEP --> MODULE
```

Sources:  
[usecases/modules/modules.go:40-210](),  
[entities/modulecapabilities/module.go:24-43](),  
[entities/modulecapabilities/backup.go]()

## Module Lifecycle

Modules undergo a structured lifecycle controlled by the `Provider.Init` method. The lifecycle has multiple phases to ensure clean initialization and integration consistency:

1. **Registration**: Modules are registered in the `Provider` during server startup via the `Register` method [usecases/modules/modules.go:70-77]().
2. **Base Initialization**: The `Init` method on each module sets up local state, loggers, and external clients or model containers [usecases/modules/modules.go:134-145](). For example, vectorizer modules will initialize API clients or containers during this phase.
3. **Extension Initialization**: Modules implementing `ModuleExtension` receive the list of other modules (excluding themselves) and can coordinate functionality, for example, by injecting generative AI support into vectorizer modules [usecases/modules/modules.go:146-155]().
4. **Dependency Initialization**: Modules implementing `ModuleDependency` resolve dependencies on other modules, allowing a layered dependency graph among modules [usecases/modules/modules.go:157-167]().
5. **Validation**: The provider validates that GraphQL argument names, additional properties, and search parameters do not conflict between modules or clash with internal Weaviate features [usecases/modules/modules.go:177-209]().

The provider also detects if multiple vectorizers are present for the same class, which has operational implications in GraphQL and REST APIs (e.g., disabling some parameters) [usecases/modules/modules.go:170-176]().

For interface definitions and capability details, see the child page [Module Architecture and Capabilities](#9.1).

Sources:  
[usecases/modules/modules.go:134-176](),  
[usecases/modules/modules.go:177-210]()

## Vectorizer Modules

Vectorizer modules are responsible for transforming data objects into numerical vectors that power similarity search inside Weaviate.

- **Capability Interfaces**: They implement the generic `Vectorizer` interface and optionally the `Searcher` interface to enable custom vector retrieval [entities/modulecapabilities/vectorizer.go](), [usecases/modules/modules.go:30-75]().
- **Batching Support**: To minimize API calls and optimize throughput, many vectorizers support batch vectorization. For example, modules like `text2vec-openai` and `text2vec-cohere` use batching configurations to group multiple objects in a single external API request [modules/text2vec-openai/module.go:30-50]().
- **Class and Property Configuration**: The provider and vectorizers obtain default configurations from class moduleConfig and merge them with user overrides. Properties configured as vectorable are mapped accordingly, e.g., `multi2vec-clip` inspects media fields in the schema [modules/multi2vec-clip/module.go:154-160]().
- **Cross-Class Vectorization**: Vectorizers can provide cross-class vectorization methods for Explore API use cases [usecases/modules/searchers_test.go:30-140]().

For thorough details on vectorizer implementations and API clients, see the child page [Vectorizer Modules](#9.2).

Sources:  
[usecases/modules/modules.go:30-75](),  
[usecases/modules/searchers_test.go:30-140]()  

## Generative and Reranker Modules

Generative modules add retrieval-augmented generation (RAG) and other generative AI capabilities on top of Weaviate searches:

- **GraphQL Integration**: They extend GraphQL arguments and results to support generative queries, often providing functionality through `InitExtension` to inject parameters into vectorizer modules (e.g., providing the `nearText` generative enhancement) [modules/text2vec-contextionary/module.go:130-155]().
- **Rerankers**: Reranker modules implement second-stage re-ranking over initial search results to improve ranking quality.
- **API Clients**: Support for OpenAI, Anthropic, AWS, Google, and other providers is typical, wrapping API interactions and configuration management [modules/generative-openai/module.go, modules/generative-anthropic/module.go](not shown here).

These modules form a layer extending retrieval with advanced AI-generated content or better ranking.

For detailed module behavior and configuration, see the child page [Generative and Reranker Modules](#9.3).

Sources:  
[modules/text2vec-contextionary/module.go:130-155]()

## Backup and Offload Modules

Backup modules provide cloud-native and local filesystem storage backends for Weaviate's backup and restore functionality:

- **Supported Backends**: Provided modules include `backup-s3` (AWS-compatible S3) [modules/backup-s3/module.go](), `backup-gcs` (Google Cloud Storage) [modules/backup-gcs/module.go:10-144](), `backup-azure` (Azure Blob Storage) [modules/backup-azure/module.go](), and `backup-filesystem` (local filesystem) [modules/backup-filesystem/module.go]() and [modules/backup-filesystem/backup.go]() for file operations.
- **Initialization**: Each backend reads environment variables for credentials and bucket/container configuration and initializes relevant clients (e.g., MinIO for S3, official Azure and GCS SDKs) during `Init` [modules/backup-s3/module.go](), [modules/backup-gcs/module.go](), [modules/backup-azure/module.go]().
- **Export Backend Support**: They expose export backends with no default bucket/path, allowing export scheduler supply during data export workflows [modules/backup-gcs/module.go:128-147](), [modules/backup-azure/module.go:120-135](), [modules/backup-filesystem/module.go:125-131]().
- **Offload Module**: Additionally, the `offload-s3` module enables tenant-level cold data offloading to S3 storage while still tracking schema registration.

The diagram below illustrates the backup modules and their integration with the `Provider`.

```mermaid
graph LR
    subgraph "Core System"
        PROVIDER["Provider (usecases/modules/modules.go)"]
        SCHEMA["SchemaManager (usecases/modules/module_config_init_and_validate.go)"]
    end

    subgraph "Backup Modules"
        BACKUP_S3["backup-s3"]
        BACKUP_GCS["backup-gcs"]
        BACKUP_AZURE["backup-azure"]
        BACKUP_FS["backup-filesystem"]
        OFFLOAD_S3["offload-s3"]
    end

    subgraph "Capabilities"
        BACKEND_CAP["BackupBackend Interface"]
        OFFLOAD_CAP["OffloadHandler Interface"]
    end

    PROVIDER -->|Register| BACKUP_S3
    PROVIDER -->|Register| BACKUP_GCS
    PROVIDER -->|Register| BACKUP_AZURE
    PROVIDER -->|Register| BACKUP_FS
    PROVIDER -->|Register| OFFLOAD_S3

    BACKUP_S3 --> BACKEND_CAP
    BACKUP_GCS --> BACKEND_CAP
    BACKUP_AZURE --> BACKEND_CAP
    BACKUP_FS --> BACKEND_CAP
    OFFLOAD_S3 --> OFFLOAD_CAP

    SCHEMA -->|SetClassDefaults| PROVIDER
```

For detailed storage and offload implementations including environment config and tenant lifecycle, see the child page [Backup and Offload Modules](#9.4).

Sources:  
[modules/backup-s3/module.go](), [modules/backup-gcs/module.go](), [modules/backup-azure/module.go](), [modules/backup-filesystem/module.go](), [usecases/modules/modules.go:70-80]()  

## REST and GraphQL API Extensions

Modules integrate deeply with Weaviate's APIs:

- **REST API**: Modules can add custom HTTP handlers by implementing the `ModuleWithHTTPHandlers` interface. The `Provider` exposes all modules that support HTTP handlers for registration in the server routing [usecases/modules/modules.go:110-120]().
- **GraphQL API**: Modules extend GraphQL schema definitions via:
  - Adding new GraphQL Arguments (e.g., `nearText`, `nearImage`) implemented by `GraphQLArguments`
  - Adding Additional Result Properties (e.g., "interpretation") implemented by `AdditionalProperties`
  The provider validates these extensions for conflicts against internal search parameters such as `nearVector`, `limit`, and `group` [usecases/modules/modules.go:180-210]().
  
This design allows the Weaviate API to grow naturally with added AI-native capabilities from external modules.

Sources:  
[usecases/modules/modules.go:110-129](), [usecases/modules/modules.go:177-210](), [modules/text2vec-contextionary/module.go:189-196]()

---

For an in-depth exploration of these topics, please consult the dedicated subpages:

- [Module Architecture and Capabilities](#9.1) — Module interface definitions, types, and lifecycle  
- [Vectorizer Modules](#9.2) — Detailed vectorizer module implementations and batching  
- [Generative and Reranker Modules](#9.3) — Generative AI and reranker capabilities with API integration  
- [Backup and Offload Modules](#9.4) — Cloud and filesystem backup modules, offloading, and usage reporting  

These provide comprehensive implementation details, configuration options, and sample code references.

---

### Summary

The Weaviate module system is a flexible and extensible framework enabling integration of diverse capabilities such as vectorization, generative AI, reranking, and backup solutions. The `Provider` orchestrates module registration and lifecycle while enforcing naming and capability consistency. The architecture supports multiple module types categorized by their domain, integrates with core API layers (REST and GraphQL), and offers specialized backends for backup and offload scenarios. This modular approach facilitates Weaviate's position as an AI-native vector database optimized for continuous evolution in the AI application landscape.

Sources:  
[usecases/modules/modules.go:12-210](),  
[usecases/modules/searchers_test.go:30-140](),  
[modules/backup-gcs/module.go:10-148](),  
[modules/backup-azure/module.go:10-141](),  
[modules/backup-filesystem/module.go:10-140](),  
[modules/backup-s3/module.go](),  
[entities/modulecapabilities/module.go:24-43]()

---

