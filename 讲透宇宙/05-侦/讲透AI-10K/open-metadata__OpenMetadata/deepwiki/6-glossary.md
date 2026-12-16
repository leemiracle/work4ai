<!-- source: DeepWiki mcp.deepwiki.com · repo open-metadata/OpenMetadata · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-openmetadata-test-environment/action.yml](.github/actions/setup-openmetadata-test-environment/action.yml)
- [.gitignore](.gitignore)
- [conf/openmetadata.yaml](conf/openmetadata.yaml)
- [docker/development/docker-compose-gcp.yml](docker/development/docker-compose-gcp.yml)
- [docker/development/docker-compose-postgres.yml](docker/development/docker-compose-postgres.yml)
- [docker/development/docker-compose.yml](docker/development/docker-compose.yml)
- [docker/docker-compose-ingestion/docker-compose-ingestion.yml](docker/docker-compose-ingestion/docker-compose-ingestion.yml)
- [docker/docker-compose-ingestion/env-mysql](docker/docker-compose-ingestion/env-mysql)
- [docker/docker-compose-ingestion/env-postgres](docker/docker-compose-ingestion/env-postgres)
- [docker/docker-compose-openmetadata/docker-compose-openmetadata.yml](docker/docker-compose-openmetadata/docker-compose-openmetadata.yml)
- [docker/docker-compose-openmetadata/env-mysql](docker/docker-compose-openmetadata/env-mysql)
- [docker/docker-compose-openmetadata/env-postgres](docker/docker-compose-openmetadata/env-postgres)
- [docker/docker-compose-quickstart/docker-compose-postgres.yml](docker/docker-compose-quickstart/docker-compose-postgres.yml)
- [docker/docker-compose-quickstart/docker-compose.yml](docker/docker-compose-quickstart/docker-compose.yml)
- [docker/run_local_docker.sh](docker/run_local_docker.sh)
- [docker/validate_compose.py](docker/validate_compose.py)
- [ingestion/.basedpyright/baseline.json](ingestion/.basedpyright/baseline.json)
- [ingestion/Dockerfile](ingestion/Dockerfile)
- [ingestion/Dockerfile.ci](ingestion/Dockerfile.ci)
- [ingestion/Makefile](ingestion/Makefile)
- [ingestion/airflow-constraints-3.2.1.txt](ingestion/airflow-constraints-3.2.1.txt)
- [ingestion/examples/sample_data/datasets/tables.json](ingestion/examples/sample_data/datasets/tables.json)
- [ingestion/ingestion_dependency.sh](ingestion/ingestion_dependency.sh)
- [ingestion/noxfile.py](ingestion/noxfile.py)
- [ingestion/operators/docker/Dockerfile](ingestion/operators/docker/Dockerfile)
- [ingestion/operators/docker/Dockerfile.ci](ingestion/operators/docker/Dockerfile.ci)
- [ingestion/pyproject.toml](ingestion/pyproject.toml)
- [ingestion/setup.py](ingestion/setup.py)
- [ingestion/src/airflow_provider_openmetadata/lineage/operator.py](ingestion/src/airflow_provider_openmetadata/lineage/operator.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py)
- [ingestion/src/metadata/readers/dataframe/avro.py](ingestion/src/metadata/readers/dataframe/avro.py)
- [ingestion/src/metadata/readers/dataframe/mf4.py](ingestion/src/metadata/readers/dataframe/mf4.py)
- [ingestion/tests/unit/airflow/test_airflow_metadata.py](ingestion/tests/unit/airflow/test_airflow_metadata.py)
- [ingestion/tests/unit/test_mf4_reader.py](ingestion/tests/unit/test_mf4_reader.py)
- [ingestion/tests/unit/topology/pipeline/test_airflow.py](ingestion/tests/unit/topology/pipeline/test_airflow.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py](openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py)
- [openmetadata-airflow-apis/pyproject.toml](openmetadata-airflow-apis/pyproject.toml)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DataProductResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DataProductResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DatabaseServiceResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DatabaseServiceResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryTermResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryTermResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TableCertificationPropagationIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TableCertificationPropagationIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TagResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TagResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TeamResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TeamResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestCaseResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestCaseResourceIT.java)
- [openmetadata-service/src/main/java/org/openmetadata/csv/EntityCsv.java](openmetadata-service/src/main/java/org/openmetadata/csv/EntityCsv.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/Entity.java](openmetadata-service/src/main/java/org/openmetadata/service/Entity.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java](openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java](openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ClassificationRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ClassificationRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DataProductRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DataProductRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseSchemaRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseSchemaRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseServiceRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseServiceRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DomainRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DomainRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityDAO.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityDAO.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/FeedRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/FeedRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ListFilter.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ListFilter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TagRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TagRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TeamRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TeamRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestSuiteResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestSuiteResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/search/SearchResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/search/SearchResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/PropagationDescriptor.java](openmetadata-service/src/main/java/org/openmetadata/service/search/PropagationDescriptor.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchSourceBuilderFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchSourceBuilderFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchSourceBuilderFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchSourceBuilderFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/APIEndpointIndex.java](openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/APIEndpointIndex.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/SearchIndex.java](openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/SearchIndex.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchSourceBuilderFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchSourceBuilderFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/BedrockEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/BedrockEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/DjlEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/DjlEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/EmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/EmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/EntityUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/EntityUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/FullyQualifiedName.java](openmetadata-service/src/main/java/org/openmetadata/service/util/FullyQualifiedName.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/LineageUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/LineageUtil.java)
- [openmetadata-service/src/main/resources/json/data/settings/searchSettings.json](openmetadata-service/src/main/resources/json/data/settings/searchSettings.json)
- [openmetadata-service/src/test/java/org/openmetadata/csv/EntityCsvTest.java](openmetadata-service/src/test/java/org/openmetadata/csv/EntityCsvTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/EntityRepositoryCertificationTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/EntityRepositoryCertificationTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/ListFilterTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/ListFilterTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/TestCaseRepositoryTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/TestCaseRepositoryTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/resources/teams/TeamResourceTest.java](openmetadata-service/src/test/java/org/openmetadata/service/resources/teams/TeamResourceTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/SearchRepositoryBehaviorTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/SearchRepositoryBehaviorTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/indexes/SearchIndexTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/indexes/SearchIndexTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/vector/EmbeddingClientTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/vector/EmbeddingClientTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClientTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClientTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClientTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClientTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/util/FullyQualifiedNameTest.java](openmetadata-service/src/test/java/org/openmetadata/service/util/FullyQualifiedNameTest.java)
- [openmetadata-spec/src/main/resources/json/schema/configuration/adminOpsConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/adminOpsConfiguration.json)
- [openmetadata-spec/src/main/resources/json/schema/configuration/elasticSearchConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/elasticSearchConfiguration.json)
- [openmetadata-spec/src/main/resources/json/schema/configuration/searchSettings.json](openmetadata-spec/src/main/resources/json/schema/configuration/searchSettings.json)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Glossary/GlossaryRelationsGraphPerf.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Glossary/GlossaryRelationsGraphPerf.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/searchSettingUtils.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/searchSettingUtils.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/adminOpsConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/adminOpsConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/elasticSearchConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/elasticSearchConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/searchSettings.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/searchSettings.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts](openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/de-de.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/de-de.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/es-es.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/es-es.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/fr-fr.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/fr-fr.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/he-he.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/he-he.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/ja-jp.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/ja-jp.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/nl-nl.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/nl-nl.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/pr-pr.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/pr-pr.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/pt-br.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/pt-br.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/ru-ru.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/ru-ru.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/zh-cn.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/zh-cn.json)

</details>



This page provides definitions and technical implementation details for codebase-specific terms, jargon, and domain concepts used throughout the OpenMetadata project. It serves as a reference for onboarding engineers to understand the vocabulary used across the backend, ingestion framework, and UI layers.

---

## Core Domain Entities

### Entity
The fundamental unit of metadata in OpenMetadata. Every data asset (Table, Dashboard, Pipeline) and governance concept (Glossary, Tag, Role) is an `Entity`.
- **Implementation**: Entities are defined as JSON Schemas and generated as Java classes. In the backend, they are managed by an `EntityRepository` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:141]().
- **Persistence**: Entities are stored in the `entity_extension` table as JSON blobs, while their relationships are stored in the `entity_relationship` table [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:291-300]().

### Fully Qualified Name (FQN)
A unique string identifier for an entity that encodes its hierarchy.
- **Structure**: For a table, it usually follows `serviceName.databaseName.schemaName.tableName`.
- **Logic**: Generated via `EntityInterfaceUtil.quoteName` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:28]().

### Glossary and GlossaryTerm
Governance entities used to define business concepts.
- **Glossary**: A collection of terms [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryRepository.java]().
- **GlossaryTerm**: Specific definitions that can be associated with data assets. They support hierarchical relationships (parent/child) [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java]().

**Entity Relationship Diagram: Governance to Assets**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Business Term" --> "Data Asset"
    end

    subgraph "Code Entity Space"
        GT["GlossaryTerm (Entity)"] -- "Relationship.GLOSSARY_TERM_TO_ASSET" --> T["Table (Entity)"]
        G["Glossary (Entity)"] -- "Relationship.CONTAINS" --> GT
        T -- "CollectionDAO.tableDAO()" --> DB["MySQL/PostgreSQL"]
    end

    GT -.-> |"defined in"| GTR["GlossaryTermRepository.java"]
    T -.-> |"defined in"| ER["EntityRepository.java"]
```
Sources: [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:17-20](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java]()

---

## Backend Infrastructure

### CollectionDAO
The primary JDBI3 interface for database access. It contains nested interfaces (e.g., `TableDAO`, `EntityRelationshipDAO`) that map SQL queries to Java methods [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:50-62]().

### EntityRepository
The base class for all entity-specific CRUD logic. It handles:
- **Change Events**: Creating `ChangeDescription` objects for audit logs [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:77]().
- **Versioning**: Managing entity versions (e.g., `0.1` to `0.2`) when metadata changes [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:79-80]().
- **Relationships**: Using `EntityRelationshipDAO` to link entities [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:291]().

### SearchClient
An abstraction layer for search engine interactions.
- **Implementations**: `ElasticSearchClient` [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java:78]() and `OpenSearchClient` [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java:82]().
- **Responsibility**: Indexing entities, performing complex aggregations, and building lineage graphs for the UI.

---

## Ingestion Framework

### Connector / Source
A Python module responsible for connecting to an external system (e.g., Snowflake, Tableau) and extracting metadata.
- **Base Class**: `Source` interface in the ingestion framework.
- **Database Logic**: Uses SQLAlchemy dialects to fetch metadata [ingestion/setup.py:167]().

### Profiler
A workflow that calculates data quality metrics (min, max, mean, null count) and runs data quality tests.
- **Metrics**: Computed via SQLAlchemy or Pandas [ingestion/setup.py:148]().
- **Test Case**: An entity representing a specific validation rule (e.g., `column_values_to_be_between`) [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java]().

---

## User Interface & Localization

### i18n (Internationalization)
The system used to provide multi-language support.
- **Structure**: Language files are stored as JSON in `openmetadata-ui/src/main/resources/ui/src/locale/languages/`.
- **Supported Languages**: Includes `en-us` [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json](), `fr-fr` [openmetadata-ui/src/main/resources/ui/src/locale/languages/fr-fr.json](), `zh-cn` [openmetadata-ui/src/main/resources/ui/src/locale/languages/zh-cn.json](), `es-es` [openmetadata-ui/src/main/resources/ui/src/locale/languages/es-es.json](), `ja-jp` [openmetadata-ui/src/main/resources/ui/src/locale/languages/ja-jp.json](), `pt-br` [openmetadata-ui/src/main/resources/ui/src/locale/languages/pt-br.json](), `ru-ru` [openmetadata-ui/src/main/resources/ui/src/locale/languages/ru-ru.json](), and others.

### Activity Feed
A real-time stream of changes and conversations related to data assets.
- **Logic**: Powered by `ChangeEvents` generated in the backend `EntityRepository` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:18-24]().

---

## Native Applications

### App (NativeApplication)
Internal workflows packaged as "Apps" that run within the OpenMetadata ecosystem.
- **AppScheduler**: Uses Quartz to trigger app execution [openmetadata-service/src/main/java/org/openmetadata/service/apps/scheduler/AppScheduler.java]().
- **SearchIndexApp**: A native app responsible for reindexing data from the database into Elasticsearch/OpenSearch [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/SearchIndexApp.java]().

**System Data Flow: Metadata Ingestion to Search**
```mermaid
sequenceDiagram
    participant S as External Source (Snowflake/Glue)
    participant I as Ingestion Framework (Python)
    participant API as OpenMetadata REST API (Java)
    participant DB as MySQL/PostgreSQL (JDBI3)
    participant E as Search Engine (ES/OS)

    I->>S: Fetch Metadata (SQLAlchemy)
    I->>API: POST /api/v1/tables
    API->>DB: CollectionDAO.tableDAO().insert()
    API->>E: SearchClient.updateEntity()
    E-->>API: Acknowledge Indexing
    API-->>I: 201 Created
```
Sources: [ingestion/setup.py:167](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:59](), [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java](), [openmetadata-service/src/main/java/org/openmetadata/service/resources/databases/TableResource.java]()

---

## Summary Table of Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **DAO** | Data Access Object | Backend JDBI3 interfaces for SQL [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java]() |
| **FQN** | Fully Qualified Name | Unique entity identifier [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:28]() |
| **ES / OS** | Elasticsearch / OpenSearch | Search and Indexing layer [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java]() |
| **JDBI** | Java Database Interface | Library used for SQL persistence [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:47]() |
| **DQ** | Data Quality | Profiler and Test Case management [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java]() |
| **i18n** | Internationalization | Multi-language UI support [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json]() |

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java](), [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java](), [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json]()