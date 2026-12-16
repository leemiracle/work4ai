<!-- source: DeepWiki mcp.deepwiki.com · repo datahub-project/datahub · page 9 Build and CI/CD Pipeline · fetched 2026-11-19 -->

# Build and CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/pr-labeler-config.yml](.github/pr-labeler-config.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/collect_workflow_metrics.py](.github/scripts/collect_workflow_metrics.py)
- [.github/scripts/fetch_workflow_details.py](.github/scripts/fetch_workflow_details.py)
- [.github/scripts/generate_pre_commit.py](.github/scripts/generate_pre_commit.py)
- [.github/scripts/notify_workflow_status_slack.py](.github/scripts/notify_workflow_status_slack.py)
- [.github/scripts/pre-commit-override.yaml](.github/scripts/pre-commit-override.yaml)
- [.github/scripts/publish_to_posthog.py](.github/scripts/publish_to_posthog.py)
- [.github/scripts/utils/datetime_utils.py](.github/scripts/utils/datetime_utils.py)
- [.github/scripts/utils/github/gh_client.py](.github/scripts/utils/github/gh_client.py)
- [.github/scripts/utils/github/workflow_metrics.py](.github/scripts/utils/github/workflow_metrics.py)
- [.github/scripts/utils/posthog/ci_reporter.py](.github/scripts/utils/posthog/ci_reporter.py)
- [.github/scripts/utils/slack_notifier/__init__.py](.github/scripts/utils/slack_notifier/__init__.py)
- [.github/scripts/utils/slack_notifier/blockkit.py](.github/scripts/utils/slack_notifier/blockkit.py)
- [.github/scripts/utils/slack_notifier/slack_client.py](.github/scripts/utils/slack_notifier/slack_client.py)
- [.github/scripts/validate_post_workflow_list.py](.github/scripts/validate_post_workflow_list.py)
- [.github/workflows/airflow-plugin.yml](.github/workflows/airflow-plugin.yml)
- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [.github/workflows/check-datahub-jars.yml](.github/workflows/check-datahub-jars.yml)
- [.github/workflows/dagster-plugin.yml](.github/workflows/dagster-plugin.yml)
- [.github/workflows/delete-artifacts.yaml](.github/workflows/delete-artifacts.yaml)
- [.github/workflows/docker-ingestion-smoke.yml](.github/workflows/docker-ingestion-smoke.yml)
- [.github/workflows/docker-unified.yml](.github/workflows/docker-unified.yml)
- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/gx-plugin.yml](.github/workflows/gx-plugin.yml)
- [.github/workflows/linear-assignment-notify.yml](.github/workflows/linear-assignment-notify.yml)
- [.github/workflows/metadata-ingestion.yml](.github/workflows/metadata-ingestion.yml)
- [.github/workflows/metadata-io.yml](.github/workflows/metadata-io.yml)
- [.github/workflows/metadata-model.yml](.github/workflows/metadata-model.yml)
- [.github/workflows/notify-slack-status.yml](.github/workflows/notify-slack-status.yml)
- [.github/workflows/post-workflow-actions.yml](.github/workflows/post-workflow-actions.yml)
- [.github/workflows/pr-labeler.yml](.github/workflows/pr-labeler.yml)
- [.github/workflows/pr-title-check.yml](.github/workflows/pr-title-check.yml)
- [.github/workflows/pr-to-linear.yml](.github/workflows/pr-to-linear.yml)
- [.github/workflows/prefect-plugin.yml](.github/workflows/prefect-plugin.yml)
- [.github/workflows/publish-datahub-jars.yml](.github/workflows/publish-datahub-jars.yml)
- [.github/workflows/spark-smoke-test.yml](.github/workflows/spark-smoke-test.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [build.gradle](build.gradle)
- [datahub-frontend/build.gradle](datahub-frontend/build.gradle)
- [datahub-frontend/play.gradle](datahub-frontend/play.gradle)
- [datahub-upgrade/build.gradle](datahub-upgrade/build.gradle)
- [datahub-web-react/src/alchemy-components/components/Checkbox/Checkbox.stories.tsx](datahub-web-react/src/alchemy-components/components/Checkbox/Checkbox.stories.tsx)
- [datahub-web-react/src/alchemy-components/components/Checkbox/Checkbox.tsx](datahub-web-react/src/alchemy-components/components/Checkbox/Checkbox.tsx)
- [datahub-web-react/src/alchemy-components/components/Checkbox/components.ts](datahub-web-react/src/alchemy-components/components/Checkbox/components.ts)
- [datahub-web-react/src/alchemy-components/components/Checkbox/types.ts](datahub-web-react/src/alchemy-components/components/Checkbox/types.ts)
- [datahub-web-react/src/alchemy-components/components/Checkbox/utils.ts](datahub-web-react/src/alchemy-components/components/Checkbox/utils.ts)
- [datahub-web-react/src/app/domainV2/DomainListColumns.tsx](datahub-web-react/src/app/domainV2/DomainListColumns.tsx)
- [datahub-web-react/src/app/domainV2/ManageDomainsPage.tsx](datahub-web-react/src/app/domainV2/ManageDomainsPage.tsx)
- [datahub-web-react/src/app/domainV2/nestedDomains/DomainsSidebarHeader.tsx](datahub-web-react/src/app/domainV2/nestedDomains/DomainsSidebarHeader.tsx)
- [datahub-web-react/src/app/domainV2/nestedDomains/ManageDomainsSidebar.tsx](datahub-web-react/src/app/domainV2/nestedDomains/ManageDomainsSidebar.tsx)
- [datahub-web-react/src/app/entityV2/shared/sidebarSection/SidebarStructuredProperties.tsx](datahub-web-react/src/app/entityV2/shared/sidebarSection/SidebarStructuredProperties.tsx)
- [datahub-web-react/src/app/entityV2/view/builder/ViewBuilderForm.tsx](datahub-web-react/src/app/entityV2/view/builder/ViewBuilderForm.tsx)
- [datahub-web-react/src/app/entityV2/view/select/ViewSelect.tsx](datahub-web-react/src/app/entityV2/view/select/ViewSelect.tsx)
- [datahub-web-react/src/app/entityV2/view/select/ViewSelectDropdown.tsx](datahub-web-react/src/app/entityV2/view/select/ViewSelectDropdown.tsx)
- [datahub-web-react/src/app/entityV2/view/select/components/CreateViewButton.tsx](datahub-web-react/src/app/entityV2/view/select/components/CreateViewButton.tsx)
- [datahub-web-react/src/app/entityV2/view/select/renderSelectedView.tsx](datahub-web-react/src/app/entityV2/view/select/renderSelectedView.tsx)
- [datahub-web-react/src/app/glossaryV2/GlossarySidebar.tsx](datahub-web-react/src/app/glossaryV2/GlossarySidebar.tsx)
- [datahub-web-react/src/app/govern/structuredProperties/DisplayPreferences.tsx](datahub-web-react/src/app/govern/structuredProperties/DisplayPreferences.tsx)
- [datahub-web-react/src/app/govern/structuredProperties/ViewDisplayPreferences.tsx](datahub-web-react/src/app/govern/structuredProperties/ViewDisplayPreferences.tsx)
- [datahub-web-react/src/app/govern/structuredProperties/__tests__/cacheUtils.test.ts](datahub-web-react/src/app/govern/structuredProperties/__tests__/cacheUtils.test.ts)
- [datahub-web-react/src/app/govern/structuredProperties/cacheUtils.ts](datahub-web-react/src/app/govern/structuredProperties/cacheUtils.ts)
- [datahub-web-react/src/app/searchV2/sidebar/BrowseSidebar.tsx](datahub-web-react/src/app/searchV2/sidebar/BrowseSidebar.tsx)
- [docker/datahub-frontend/Dockerfile](docker/datahub-frontend/Dockerfile)
- [docker/datahub-gms/Dockerfile](docker/datahub-gms/Dockerfile)
- [docker/datahub-mae-consumer/Dockerfile](docker/datahub-mae-consumer/Dockerfile)
- [docker/datahub-mce-consumer/Dockerfile](docker/datahub-mce-consumer/Dockerfile)
- [docker/datahub-upgrade/Dockerfile](docker/datahub-upgrade/Dockerfile)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [e2e-test/ui/playwright/build.gradle](e2e-test/ui/playwright/build.gradle)
- [e2e-test/ui/playwright/pages/views/manage-views.page.ts](e2e-test/ui/playwright/pages/views/manage-views.page.ts)
- [e2e-test/ui/playwright/pages/views/view-select.page.ts](e2e-test/ui/playwright/pages/views/view-select.page.ts)
- [metadata-events/mxe-schemas/build.gradle](metadata-events/mxe-schemas/build.gradle)
- [metadata-events/mxe-utils-avro/build.gradle](metadata-events/mxe-utils-avro/build.gradle)
- [metadata-integration/java/acryl-spark-lineage/gradle.lockfile](metadata-integration/java/acryl-spark-lineage/gradle.lockfile)
- [metadata-integration/java/datahub-client/gradle.lockfile](metadata-integration/java/datahub-client/gradle.lockfile)
- [metadata-io/build.gradle](metadata-io/build.gradle)
- [metadata-io/src/main/java/com/linkedin/metadata/entity/cassandra/CassandraRetentionService.java](metadata-io/src/main/java/com/linkedin/metadata/entity/cassandra/CassandraRetentionService.java)
- [metadata-io/src/main/java/com/linkedin/metadata/entity/ebean/EbeanRetentionService.java](metadata-io/src/main/java/com/linkedin/metadata/entity/ebean/EbeanRetentionService.java)
- [metadata-jobs/common/build.gradle](metadata-jobs/common/build.gradle)
- [metadata-jobs/common/src/main/java/io/datahubproject/metadata/jobs/common/health/kafka/KafkaHealthIndicator.java](metadata-jobs/common/src/main/java/io/datahubproject/metadata/jobs/common/health/kafka/KafkaHealthIndicator.java)
- [metadata-jobs/mae-consumer-job/build.gradle](metadata-jobs/mae-consumer-job/build.gradle)
- [metadata-jobs/mae-consumer-job/src/test/java/com/linkedin/metadata/kafka/MaeConsumerApplicationTest.java](metadata-jobs/mae-consumer-job/src/test/java/com/linkedin/metadata/kafka/MaeConsumerApplicationTest.java)
- [metadata-jobs/mae-consumer/build.gradle](metadata-jobs/mae-consumer/build.gradle)
- [metadata-jobs/mce-consumer-job/build.gradle](metadata-jobs/mce-consumer-job/build.gradle)
- [metadata-jobs/mce-consumer/build.gradle](metadata-jobs/mce-consumer/build.gradle)
- [metadata-jobs/pe-consumer/build.gradle](metadata-jobs/pe-consumer/build.gradle)
- [metadata-service/factories/build.gradle](metadata-service/factories/build.gradle)
- [metadata-service/factories/src/main/java/com/linkedin/metadata/boot/BootstrapStep.java](metadata-service/factories/src/main/java/com/linkedin/metadata/boot/BootstrapStep.java)
- [metadata-service/restli-api/build.gradle](metadata-service/restli-api/build.gradle)
- [metadata-service/schema-registry-servlet/build.gradle](metadata-service/schema-registry-servlet/build.gradle)
- [metadata-service/war/build.gradle](metadata-service/war/build.gradle)
- [metadata-service/war/src/main/java/com/linkedin/gms/CommonApplicationConfig.java](metadata-service/war/src/main/java/com/linkedin/gms/CommonApplicationConfig.java)
- [metadata-service/war/src/test/java/com/linkedin/gms/CommonApplicationConfigTest.java](metadata-service/war/src/test/java/com/linkedin/gms/CommonApplicationConfigTest.java)
- [metadata-service/war/src/test/java/com/linkedin/gms/SpringTest.java](metadata-service/war/src/test/java/com/linkedin/gms/SpringTest.java)
- [mock-entity-registry/build.gradle](mock-entity-registry/build.gradle)
- [mock-entity-registry/src/main/java/mock/MockAspectSpec.java](mock-entity-registry/src/main/java/mock/MockAspectSpec.java)
- [mock-entity-registry/src/main/java/mock/MockEntityRegistry.java](mock-entity-registry/src/main/java/mock/MockEntityRegistry.java)
- [mock-entity-registry/src/main/java/mock/MockEntitySpec.java](mock-entity-registry/src/main/java/mock/MockEntitySpec.java)
- [settings.gradle](settings.gradle)
- [smoke-test/tests/cypress/cypress/e2e/structured_properties/structured_properties.js](smoke-test/tests/cypress/cypress/e2e/structured_properties/structured_properties.js)

</details>



This page describes the Gradle-based build system that compiles all Java and frontend components, and the GitHub Actions CI/CD pipelines that run tests, build Docker images, and publish artifacts. For information about running DataHub locally using Docker Compose, see [Docker Deployment](#4.1). For information about how to set up a development environment and run tests manually, see [Build and CI/CD Pipeline](#9).

---

## Gradle Build System

The root [build.gradle]() file configures all subprojects in the monorepo. Gradle `8.14.3` is declared via `ext.versionGradle` [[build.gradle:28]]().

### Java Toolchain Selection

The build uses a dynamic JDK selection strategy defined via two closures in the `buildscript` block:

- `ext.jdkVersion` — selects the JDK used to compile source files [[build.gradle:11-15]]().
- `ext.javaClassVersion` — selects the bytecode target compatibility level [[build.gradle:18-22]]().

The default values are set to JDK 21 [[build.gradle:6-7]](). The Gradle `java.toolchain` and `tasks.withType(JavaCompile)` blocks apply this selection to all subprojects automatically.

### Key Version Constants

All shared dependency versions are declared as `ext` properties in the root `buildscript` block.

| Property | Version | File Reference |
|---|---|---|
| `pegasusVersion` | 29.74.2 | [[build.gradle:26]]() |
| `springBootVersion` | 4.0.6 | [[build.gradle:32]]() |
| `springVersion` | 7.0.7 | [[build.gradle:30]]() |
| `elasticsearchVersion` | 2.19.4 | [[build.gradle:42]]() |
| `neo4jVersion` | 5.20.0 | [[build.gradle:39]]() |
| `jacksonVersion` | 2.21.3 | [[build.gradle:130]]() |
| `kafkaVersion` | 8.1.0 | [[build.gradle:73]]() |
| `ebeanVersion` | 15.5.2 | [[build.gradle:78]]() |
| `junitJupiterVersion` | 5.12.2 | [[build.gradle:24]]() |
| `nettyVersion` | 4.2.15.Final | [[build.gradle:87]]() |

### Global Dependency Rules

The `configure(subprojects)` block applies exclusions and resolution strategies to all subprojects. For example, it enforces version alignment for Jetty 12 modules [[build.gradle:45]]() and addresses various CVEs through pinned versions, such as `aircompressor` for buffer reuse leaks [[build.gradle:51]]() and `logback-core` for security fixes [[build.gradle:66]]().

### Dependency Locking

All subproject configurations have dependency locking enabled via the `dependencyLocking` block [[build.gradle:586-588]](). This ensures reproducible builds by locking versions in `gradle.lockfile` files found in subprojects like `datahub-client` [[metadata-integration/java/datahub-client/gradle.lockfile]]().

### Test Parallelism and Optimization

Test tasks are optimized for environment constraints. The `metadata-io` subproject auto-detects system RAM to configure JVM heap and Docker container memory for its integration tests [[metadata-io/build.gradle:13-94]]().

For more details on the build configuration, see [Gradle Build System](#9.1).

---

## Frontend Build (datahub-web-react)

The React frontend uses a Gradle-wrapped Node.js build managed by the `com.github.node-gradle.node` plugin [[build.gradle:106]]().

| Setting | Value | File Reference |
|---|---|---|
| Node version | 22.16.0 | [[build.gradle:97]]() |
| Yarn version | 1.22.22 | [[build.gradle:98]]() |

The `datahub-frontend` Play module depends on `:datahub-web-react` as an implementation project, ensuring the React bundle is included in the frontend service [[datahub-frontend/play.gradle:17]]().

---

## Subproject Build Graph

The following diagram illustrates the high-level dependency flow between major Java modules.

**Diagram: Key Gradle subproject dependency relationships**

```mermaid
graph TD
    DW["datahub-web-react\n(Vite/Yarn)"] --> DF["datahub-frontend\n(play.gradle)"]
    MI["metadata-io"] --> GMS["metadata-service:war\n(datahub-gms)"]
    MM["metadata-models\n(Pegasus PDL)"] --> MI
    MS_REST["metadata-service:restli-client-api"] --> DU["datahub-upgrade"]
    MI --> DU
    MS_FACT["metadata-service:factories"] --> DU
    MS_SERV["metadata-service:services"] --> DU
    MS_CONF["metadata-service:configuration"] --> DU
    MDAO_KAFKA["metadata-dao-impl:kafka-producer"] --> DU
    MUTILS["metadata-utils"] --> DU
```

Sources: [[datahub-upgrade/build.gradle:17-23]](), [[datahub-frontend/play.gradle:17-22]](), [[metadata-service/war/build.gradle]]()

---

## GitHub Actions CI/CD Pipelines

### Workflow Overview

DataHub uses a suite of GitHub Actions to automate testing and deployment.

**Diagram: GitHub Actions workflows and their triggers**

```mermaid
graph LR
    PR["Pull Request"] --> BT["build-and-test.yml"]
    PR --> DU["docker-unified.yml"]
    PR --> MI["metadata-ingestion.yml"]
    PR --> MIO["metadata-io.yml"]
    PR --> AP["airflow-plugin.yml"]
    PUSH_MASTER["Push to master"] --> BT
    PUSH_MASTER --> DU
    PUSH_MASTER --> PJ["publish-datahub-jars.yml"]
    RELEASE["GitHub Release"] --> DU
    RELEASE --> PJ
    SCHED["Nightly Schedule"] --> BT
```

Sources: [[.github/workflows/docker-unified.yml:15-37]](), [[.github/workflows/build-and-test.yml:3-30]](), [[.github/workflows/metadata-ingestion.yml:2-21]](), [[.github/workflows/publish-datahub-jars.yml:3-17]]()

### `docker-unified.yml` — Primary Integration Pipeline

This is the central workflow for building Docker images, running smoke tests, and publishing to registries.

**Diagram: docker-unified.yml job orchestration**

```mermaid
graph TD
    SETUP["setup\n(tags, runner type, CI optimization)"]
    BASE_BUILD["base_build\n(:docker:buildImagesAll)"]
    SCAN["scan_images\n(Trivy Scan)"]
    SMOKE["smoke_test\n(pytest / Cypress batches)"]
    PUBLISH["publish_images\n(to acryldata)"]

    SETUP --> BASE_BUILD
    BASE_BUILD --> SCAN
    BASE_BUILD --> SMOKE
    SMOKE --> PUBLISH
```

Sources: [[.github/workflows/docker-unified.yml:61-984]]()

#### CI Optimization
The workflow uses a `ci-optimization` action [[.github/workflows/docker-unified.yml:78-89]]() to detect which components (frontend, backend, ingestion) have changed. This allows skipping unnecessary jobs; for example, `backend_change` gates the `build-except-metadata-ingestion` job in `build-and-test.yml` [[.github/workflows/build-and-test.yml:71]]().

#### Docker Image Builds
Images are built using **Depot** for optimized multi-platform builds [[.github/workflows/docker-unified.yml:49-53]](). The pipeline computes various tags (slim, full, unique) via `.github/scripts/docker_helpers.sh` [[.github/workflows/docker-unified.yml:118-130]]().

### `build-and-test.yml` — Unit Testing
This workflow handles the standard Gradle `build` and `test` tasks. It excludes specific modules like `metadata-ingestion` and `docs-website` to parallelize work across other workflows [[.github/workflows/build-and-test.yml:103-120]]().

### `metadata-ingestion.yml` — Python Ingestion CI
Specifically targets the Python framework. It dynamically builds a CI matrix [[.github/workflows/metadata-ingestion.yml:68-108]]() based on which connectors were modified, running integration tests in batches (e.g., `testIntegrationBatch0`) [[.github/workflows/metadata-ingestion.yml:79-87]]().

### Publishing JARs
The `publish-datahub-jars.yml` workflow publishes Java integration libraries (e.g., `datahub-client`, `acryl-spark-lineage`, `datahub-protobuf`) to Maven Central [[.github/workflows/publish-datahub-jars.yml:93-148]]().

---

## Testing Infrastructure

DataHub employs several testing layers:
- **Unit Tests**: Gradle-based JUnit tests for Java and Vitest for React.
- **Integration Tests**: Testcontainers-based tests in `metadata-io` [[.github/workflows/metadata-io.yml:69]]().
- **Smoke Tests**: End-to-end validation using `pytest` and `Cypress` orchestrated by `docker-unified.yml`.
- **Plugin Tests**: Dedicated workflows for Airflow [[.github/workflows/airflow-plugin.yml]](), Dagster, and Prefect.

For details on test execution and local setup, see [Testing Infrastructure](#9.2).

Sources: [[.github/workflows/docker-unified.yml]](), [[.github/workflows/build-and-test.yml]](), [[.github/workflows/metadata-ingestion.yml]](), [[build.gradle]](), [[datahub-upgrade/build.gradle]]()

---

