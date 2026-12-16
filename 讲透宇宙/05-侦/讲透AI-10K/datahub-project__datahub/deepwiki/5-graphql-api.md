<!-- source: DeepWiki mcp.deepwiki.com · repo datahub-project/datahub · page 5 GraphQL API · fetched 2026-11-19 -->

# GraphQL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngine.java](datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngine.java)
- [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngineArgs.java](datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngineArgs.java)
- [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/resolvers/config/AppConfigResolver.java](datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/resolvers/config/AppConfigResolver.java)
- [datahub-graphql-core/src/main/resources/app.graphql](datahub-graphql-core/src/main/resources/app.graphql)
- [datahub-graphql-core/src/main/resources/entity.graphql](datahub-graphql-core/src/main/resources/entity.graphql)
- [datahub-graphql-core/src/test/java/com/linkedin/datahub/graphql/resolvers/config/AppConfigResolverTest.java](datahub-graphql-core/src/test/java/com/linkedin/datahub/graphql/resolvers/config/AppConfigResolverTest.java)
- [datahub-web-react/src/Mocks.tsx](datahub-web-react/src/Mocks.tsx)
- [datahub-web-react/src/app/entity/shared/siblingUtils.ts](datahub-web-react/src/app/entity/shared/siblingUtils.ts)
- [datahub-web-react/src/app/entity/shared/types.ts](datahub-web-react/src/app/entity/shared/types.ts)
- [datahub-web-react/src/appConfigContext.tsx](datahub-web-react/src/appConfigContext.tsx)
- [datahub-web-react/src/graphql/app.graphql](datahub-web-react/src/graphql/app.graphql)
- [datahub-web-react/src/graphql/chart.graphql](datahub-web-react/src/graphql/chart.graphql)
- [datahub-web-react/src/graphql/dashboard.graphql](datahub-web-react/src/graphql/dashboard.graphql)
- [datahub-web-react/src/graphql/dataFlow.graphql](datahub-web-react/src/graphql/dataFlow.graphql)
- [datahub-web-react/src/graphql/dataJob.graphql](datahub-web-react/src/graphql/dataJob.graphql)
- [datahub-web-react/src/graphql/dataset.graphql](datahub-web-react/src/graphql/dataset.graphql)
- [datahub-web-react/src/graphql/fragments.graphql](datahub-web-react/src/graphql/fragments.graphql)
- [datahub-web-react/src/graphql/mlFeature.graphql](datahub-web-react/src/graphql/mlFeature.graphql)
- [datahub-web-react/src/graphql/mlFeatureTable.graphql](datahub-web-react/src/graphql/mlFeatureTable.graphql)
- [datahub-web-react/src/graphql/mlModel.graphql](datahub-web-react/src/graphql/mlModel.graphql)
- [datahub-web-react/src/graphql/mlModelGroup.graphql](datahub-web-react/src/graphql/mlModelGroup.graphql)
- [datahub-web-react/src/graphql/mlPrimaryKey.graphql](datahub-web-react/src/graphql/mlPrimaryKey.graphql)
- [datahub-web-react/src/graphql/search.graphql](datahub-web-react/src/graphql/search.graphql)
- [datahub-web-react/src/graphql/user.graphql](datahub-web-react/src/graphql/user.graphql)
- [docs/api/datahub-apis.md](docs/api/datahub-apis.md)
- [docs/api/restli/restli-overview.md](docs/api/restli/restli-overview.md)
- [docs/api/tutorials/deprecation.md](docs/api/tutorials/deprecation.md)
- [docs/api/tutorials/descriptions.md](docs/api/tutorials/descriptions.md)
- [docs/api/tutorials/owners.md](docs/api/tutorials/owners.md)
- [docs/api/tutorials/structured-properties.md](docs/api/tutorials/structured-properties.md)
- [docs/api/tutorials/terms.md](docs/api/tutorials/terms.md)
- [docs/dataproducts.md](docs/dataproducts.md)
- [docs/features/feature-guides/logical-models/centralized-management.md](docs/features/feature-guides/logical-models/centralized-management.md)
- [docs/features/feature-guides/logical-models/overview.md](docs/features/feature-guides/logical-models/overview.md)
- [docs/managed-datahub/observe/data-contract.md](docs/managed-datahub/observe/data-contract.md)
- [li-utils/src/main/pegasus/com/linkedin/common/FabricType.pdl](li-utils/src/main/pegasus/com/linkedin/common/FabricType.pdl)
- [metadata-ingestion/examples/library/create_data_contract.yml](metadata-ingestion/examples/library/create_data_contract.yml)
- [metadata-ingestion/src/datahub/cli/exists_cli.py](metadata-ingestion/src/datahub/cli/exists_cli.py)
- [metadata-ingestion/src/datahub/cli/specific/assertions_cli.py](metadata-ingestion/src/datahub/cli/specific/assertions_cli.py)
- [metadata-ingestion/src/datahub/cli/specific/datacontract_cli.py](metadata-ingestion/src/datahub/cli/specific/datacontract_cli.py)
- [metadata-ingestion/src/datahub/cli/specific/forms_cli.py](metadata-ingestion/src/datahub/cli/specific/forms_cli.py)
- [metadata-io/src/test/java/com/linkedin/metadata/system_info/collectors/PropertiesCollectorConfigurationTest.java](metadata-io/src/test/java/com/linkedin/metadata/system_info/collectors/PropertiesCollectorConfigurationTest.java)
- [metadata-models/docs/entities/dataProduct.md](metadata-models/docs/entities/dataProduct.md)
- [metadata-models/src/main/pegasus/com/linkedin/logical/LogicalParent.pdl](metadata-models/src/main/pegasus/com/linkedin/logical/LogicalParent.pdl)
- [metadata-models/src/main/resources/entity-registry.yml](metadata-models/src/main/resources/entity-registry.yml)
- [metadata-service/configuration/src/main/java/com/linkedin/datahub/graphql/featureflags/FeatureFlags.java](metadata-service/configuration/src/main/java/com/linkedin/datahub/graphql/featureflags/FeatureFlags.java)
- [metadata-service/configuration/src/main/resources/application.yaml](metadata-service/configuration/src/main/resources/application.yaml)
- [metadata-service/factories/src/main/java/com/linkedin/gms/factory/config/ConfigurationProvider.java](metadata-service/factories/src/main/java/com/linkedin/gms/factory/config/ConfigurationProvider.java)
- [metadata-service/factories/src/main/java/com/linkedin/gms/factory/config/HealthCheckConfiguration.java](metadata-service/factories/src/main/java/com/linkedin/gms/factory/config/HealthCheckConfiguration.java)
- [metadata-service/factories/src/main/java/com/linkedin/gms/factory/graphql/GraphQLEngineFactory.java](metadata-service/factories/src/main/java/com/linkedin/gms/factory/graphql/GraphQLEngineFactory.java)
- [metadata-service/openapi-analytics-servlet/build.gradle](metadata-service/openapi-analytics-servlet/build.gradle)
- [metadata-service/openapi-entity-servlet/build.gradle](metadata-service/openapi-entity-servlet/build.gradle)
- [metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/models/GenericEntity.java](metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/models/GenericEntity.java)
- [metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/models/GenericEntityScrollResult.java](metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/models/GenericEntityScrollResult.java)
- [metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v2/models/GenericEntityScrollResultV2.java](metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v2/models/GenericEntityScrollResultV2.java)
- [metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v2/models/GenericEntityV2.java](metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v2/models/GenericEntityV2.java)
- [metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/ConjunctiveCriterion.java](metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/ConjunctiveCriterion.java)
- [metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/Criterion.java](metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/Criterion.java)
- [metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/FacetMetadata.java](metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/FacetMetadata.java)
- [metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/Filter.java](metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/Filter.java)
- [metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/GenericEntityAspectsBodyV3.java](metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/GenericEntityAspectsBodyV3.java)
- [metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/GenericEntityScrollResultV3.java](metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/GenericEntityScrollResultV3.java)
- [metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/GenericEntityV3.java](metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/GenericEntityV3.java)
- [metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/SortCriterion.java](metadata-service/openapi-servlet/models/src/main/java/io/datahubproject/openapi/v3/models/SortCriterion.java)
- [metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/config/SpringWebConfig.java](metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/config/SpringWebConfig.java)
- [metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/controller/GenericEntitiesController.java](metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/controller/GenericEntitiesController.java)
- [metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/util/RequestInputUtil.java](metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/util/RequestInputUtil.java)
- [metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v2/controller/EntityController.java](metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v2/controller/EntityController.java)
- [metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v2/controller/RelationshipController.java](metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v2/controller/RelationshipController.java)
- [metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v2/controller/TimeseriesController.java](metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v2/controller/TimeseriesController.java)
- [metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v3/OpenAPIV3Generator.java](metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v3/OpenAPIV3Generator.java)
- [metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v3/controller/EntityController.java](metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v3/controller/EntityController.java)
- [metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v3/controller/RelationshipController.java](metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v3/controller/RelationshipController.java)
- [metadata-service/openapi-servlet/src/test/java/io/datahubproject/openapi/v3/OpenAPIV3GeneratorTest.java](metadata-service/openapi-servlet/src/test/java/io/datahubproject/openapi/v3/OpenAPIV3GeneratorTest.java)
- [metadata-service/openapi-servlet/src/test/java/io/datahubproject/openapi/v3/controller/EntityControllerTest.java](metadata-service/openapi-servlet/src/test/java/io/datahubproject/openapi/v3/controller/EntityControllerTest.java)
- [metadata-service/restli-api/src/main/snapshot/com.linkedin.entity.aspects.snapshot.json](metadata-service/restli-api/src/main/snapshot/com.linkedin.entity.aspects.snapshot.json)
- [metadata-service/restli-api/src/main/snapshot/com.linkedin.entity.entities.snapshot.json](metadata-service/restli-api/src/main/snapshot/com.linkedin.entity.entities.snapshot.json)
- [metadata-service/restli-api/src/main/snapshot/com.linkedin.entity.runs.snapshot.json](metadata-service/restli-api/src/main/snapshot/com.linkedin.entity.runs.snapshot.json)
- [metadata-service/restli-api/src/main/snapshot/com.linkedin.operations.operations.snapshot.json](metadata-service/restli-api/src/main/snapshot/com.linkedin.operations.operations.snapshot.json)
- [metadata-service/restli-api/src/main/snapshot/com.linkedin.platform.platform.snapshot.json](metadata-service/restli-api/src/main/snapshot/com.linkedin.platform.platform.snapshot.json)
- [smoke-test/tests/openapi/v3/entities.json](smoke-test/tests/openapi/v3/entities.json)
- [smoke-test/tests/openapi/v3/generic_entities.json](smoke-test/tests/openapi/v3/generic_entities.json)

</details>



This page documents the GraphQL API, which serves as the interface between DataHub's frontend and backend services. It provides a robust query language for accessing and modifying metadata about entities within DataHub.

## Overview

DataHub's GraphQL API allows clients to query and manipulate metadata through a strongly-typed interface. It enables flexible data retrieval and supports complex mutations for modifying metadata. The API serves as the primary communication layer between `datahub-web-react` and the backend `datahub-gms` service.

A complementary REST-style OpenAPI v3 interface is also available at `/openapi/v3`, generated from the entity registry.

**Request path diagram: web client to storage**

```mermaid
graph TD
    WebApp["datahub-web-react"] --> GraphQLEndpoint["/api/graphql<br>(GmsGraphQLEngine)"]
    WebApp --> OpenAPIEndpoint["/openapi/v3<br>(EntityController)"]
    GraphQLEndpoint --> EntityClient["EntityClient / SystemEntityClient"]
    OpenAPIEndpoint --> EntityClient
    EntityClient --> GMS["datahub-gms (EntityService)"]
    GMS --> DB[("MySQL/PostgreSQL<br>Ebean ORM")]
    GMS --> ES[("Elasticsearch / OpenSearch")]
    GMS --> GraphStore[("Graph Service<br>Neo4j or ES-backed)")]
    GMS --> Kafka[("Kafka")]
```

Sources: [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngine.java:1-100](), [metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v3/controller/EntityController.java:1-50]()

## Architecture

The GraphQL API is implemented through several core components:

**Internal GraphQL API component relationships**

```mermaid
graph TD
    GmsGraphQLEngine["GmsGraphQLEngine"] --> SchemaFiles["GraphQL Schema Files<br>entity.graphql, app.graphql,<br>search.graphql, analytics.graphql"]
    GmsGraphQLEngine --> EntityTypes["Entity Type Classes<br>DatasetType, CorpUserType,<br>DashboardType, TagType, ..."]
    GmsGraphQLEngine --> Resolvers["Resolvers<br>SearchAcrossEntitiesResolver,<br>AppConfigResolver,<br>EntityLineageResultResolver, ..."]
    GmsGraphQLEngine --> DataLoaders["DataLoaders<br>batch loading via LoadableType"]
    GmsGraphQLEngine --> FeatureFlags["FeatureFlags"]
    Resolvers --> EntityClient["EntityClient"]
    Resolvers --> SystemEntityClient["SystemEntityClient"]
    Resolvers --> GraphClient["GraphClient"]
    EntityTypes --> EntityClient
```

The main components are:

| Component | Class/File | Role |
|---|---|---|
| Schema | `entity.graphql`, `app.graphql`, etc. | GraphQL type/operation definitions |
| Engine | `GmsGraphQLEngine` | Wires schema, resolvers, data loaders |
| Entity Types | `DatasetType`, `CorpUserType`, etc. | Maps entity aspects to GraphQL fields |
| Resolvers | `SearchAcrossEntitiesResolver`, etc. | Implements business logic per operation |
| Authorization | `AuthorizationUtils` | Enforces privileges per operation |
| Data Loaders | via `LoadableType` | Batches entity fetches to reduce N+1 queries |
| Feature Flags | `FeatureFlags` | Controls conditional API behavior |

Sources: [datahub-graphql-core/src/main/resources/entity.graphql:1-20](), [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngine.java:1-335]()

## Schema Definition

The GraphQL schema is split across multiple `.graphql` files, all loaded by `GmsGraphQLEngine`. The schema uses `extend type Query` and `extend type Mutation` in supplementary files.

### Schema Files

| File | Purpose |
|---|---|
| `entity.graphql` | Core entity types, root `Query` and `Mutation` types, lineage, relationships |
| `app.graphql` | `AppConfig`, `FeatureFlags`, `AuthenticatedUser`, UI-specific settings |
| `search.graphql` | `search`, `searchAcrossEntities`, `searchAcrossLineage`, `autoComplete`, `browse` |
| `analytics.graphql` | Analytics chart/highlight queries |
| `ingestion.graphql` | Ingestion source, execution request operations |
| `auth.graphql` | Access token, policy management |

Sources: [datahub-graphql-core/src/main/resources/entity.graphql:1-20](), [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngine.java:500-600]()

### Root Types

```mermaid
graph TD
    subgraph "Root Types"
        Query["Query"]
        Mutation["Mutation"]
    end
    
    Query --> EntityQueries["Entity Queries<br>dataset, corpUser, tag, etc."]
    Query --> ListQueries["List Queries<br>listUsers, listPolicies, etc."]
    Query --> SearchQueries["Search Queries<br>search, autoComplete, etc."]
    
    Mutation --> UpdateMutations["Update Mutations<br>updateDataset, updateChart, etc."]
    Mutation --> AssociationMutations["Association Mutations<br>addTag, addOwner, etc."]
    Mutation --> CreateMutations["Create Mutations<br>createTag, createPolicy, etc."]
    Mutation --> DeleteMutations["Delete Mutations<br>deleteTag, removeUser, etc."]
```

The schema defines two main root types:

1. **Query**: For reading data [datahub-graphql-core/src/main/resources/entity.graphql:16-289]()
2. **Mutation**: For modifying data [datahub-graphql-core/src/main/resources/entity.graphql:400-983]()

## Entity and Search APIs

The GraphQL API provides comprehensive coverage for the DataHub metadata graph. For details on how specific entities (like Datasets or Lineage) are queried and mutated, see [Entity and Search APIs](#5.1).

### Entity Queries
Fetch specific entities by URN using resolvers like `dataset`, `dashboard`, or generic `entity` and `entities` queries. [datahub-graphql-core/src/main/resources/entity.graphql:16-289]()

### Search and Lineage
Search across entities or explore lineage relationships using `searchAcrossEntities` and `searchAcrossLineage`. [datahub-graphql-core/src/main/resources/entity.graphql:294-350]()

## AppConfig and Feature Flags

DataHub uses a unified configuration system to bridge backend settings with frontend behavior. For details on how `application.yaml` drives the UI via the `AppConfigResolver`, see [AppConfig and Feature Flags](#5.2).

### System Configuration
The `AppConfigResolver` collects settings from various sources, including `AuthenticationConfiguration` and `VisualConfiguration`, to serve the `appConfig` GraphQL query. [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/resolvers/config/AppConfigResolver.java:25-89]()

### Feature Flags
Boolean toggles defined in the `FeatureFlags` class allow the backend to signal the availability of features like semantic search or entity versioning. [metadata-service/configuration/src/main/java/com/linkedin/datahub/graphql/featureflags/FeatureFlags.java:1-50]()

## GmsGraphQLEngine Initialization

`GmsGraphQLEngine` is the central class that assembles the GraphQL API. It is instantiated with backend service dependencies and registers all entity types, resolvers, and data loaders.

**GmsGraphQLEngine dependency and registration structure**

```mermaid
graph TD
    GmsGraphQLEngine["GmsGraphQLEngine"] --> Services["Backend Services<br>EntityClient, SystemEntityClient,<br>GraphClient, SearchService, ..."]
    GmsGraphQLEngine --> Config["Configuration Objects<br>FeatureFlags, IngestionConfiguration,<br>AuthenticationConfiguration, ..."]
    GmsGraphQLEngine --> EntityTypeRegistry["Entity Type Instances<br>DatasetType, CorpUserType,<br>DashboardType, TagType, ..."]
    GmsGraphQLEngine --> ResolverRegistry["Resolver Registrations<br>per Query/Mutation/Field"]
    GmsGraphQLEngine --> DataLoaderRegistry["DataLoader Registry<br>batch loads via LoadableType"]
```

Sources: [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngine.java:270-500]()

## OpenAPI Endpoints

In addition to GraphQL, DataHub exposes a REST-style OpenAPI v3 interface. The spec is dynamically generated at startup from the entity registry by `OpenAPIV3Generator`.

### Path Structure
All endpoints are prefixed at `/openapi/v3`. The `EntityController` handles HTTP requests for entity-level operations, supporting search, batch GET, and JSON Patch updates. [metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v3/controller/EntityController.java:1-80]()

### Schema Generation
`OpenAPIV3Generator` iterates all entity and aspect specs to produce the OpenAPI document, ensuring the REST API remains in sync with the metadata model. [metadata-service/openapi-servlet/src/main/java/io/datahubproject/openapi/v3/OpenAPIV3Generator.java:96-125]()

## Semantic Search Configuration

Semantic (vector) search enables embedding-based similarity search. It is configured in `application.yaml` under `elasticsearch.entityIndex.semanticSearch`.

```yaml
elasticsearch:
  entityIndex:
    semanticSearch:
      enabled: ${ELASTICSEARCH_SEMANTIC_SEARCH_ENABLED:false}
      embeddingProvider:
        type: ${EMBEDDING_PROVIDER_TYPE:openai}
```

When enabled, the `SemanticSearchPlugin` is activated, allowing the system to use k-NN retrieval against indexed vector fields. [metadata-service/configuration/src/main/resources/application.yaml:386-438](), [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngine.java:28-30]()

## Working with the API

Clients typically interact with the API via the `/api/graphql` endpoint. The frontend uses code-generated hooks from `.graphql` files to ensure type safety.

- **Queries**: Used for fetching the metadata graph (e.g., `dataset`, `search`). [datahub-web-react/src/graphql/fragments.graphql:1-251]()
- **Mutations**: Used for updates (e.g., `addTag`, `updateDataset`). [datahub-graphql-core/src/main/resources/entity.graphql:419-499]()

Sources: [datahub-graphql-core/src/main/resources/entity.graphql:1-1260](), [datahub-web-react/src/graphql/search.graphql:1-420]()

---

