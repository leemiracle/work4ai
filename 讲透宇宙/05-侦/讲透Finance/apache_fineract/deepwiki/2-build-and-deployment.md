<!-- source: DeepWiki mcp.deepwiki.com · repo apache/fineract · page 2 Build and Deployment · fetched 2026-11-12 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.atr-rat-excludes-bin.txt](.atr-rat-excludes-bin.txt)
- [.atr-rat-excludes-src.txt](.atr-rat-excludes-src.txt)
- [.github/workflows/build-cucumber.yml](.github/workflows/build-cucumber.yml)
- [.github/workflows/build-docker.yml](.github/workflows/build-docker.yml)
- [.github/workflows/build-documentation.yml](.github/workflows/build-documentation.yml)
- [.github/workflows/build-e2e-tests.yml](.github/workflows/build-e2e-tests.yml)
- [.github/workflows/build-mariadb.yml](.github/workflows/build-mariadb.yml)
- [.github/workflows/build-mysql.yml](.github/workflows/build-mysql.yml)
- [.github/workflows/build-postgresql.yml](.github/workflows/build-postgresql.yml)
- [.github/workflows/liquibase-only-postgresql.yml](.github/workflows/liquibase-only-postgresql.yml)
- [.github/workflows/publish-dockerhub.yml](.github/workflows/publish-dockerhub.yml)
- [.github/workflows/run-integration-test-sequentially-postgresql.yml](.github/workflows/run-integration-test-sequentially-postgresql.yml)
- [.github/workflows/smoke-messaging.yml](.github/workflows/smoke-messaging.yml)
- [.github/workflows/sonarqube.yml](.github/workflows/sonarqube.yml)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [buildSrc/build.gradle](buildSrc/build.gradle)
- [buildSrc/src/main/groovy/org.apache.fineract.dependencies.gradle](buildSrc/src/main/groovy/org.apache.fineract.dependencies.gradle)
- [config/docker/env/kafka-server.env](config/docker/env/kafka-server.env)
- [custom/docker/build.gradle](custom/docker/build.gradle)
- [docker-compose-postgresql-kafka.yml](docker-compose-postgresql-kafka.yml)
- [docker-compose-postgresql.yml](docker-compose-postgresql.yml)
- [docker-compose.yml](docker-compose.yml)
- [fineract-client-feign/dependencies.gradle](fineract-client-feign/dependencies.gradle)
- [fineract-client/dependencies.gradle](fineract-client/dependencies.gradle)
- [fineract-e2e-tests-core/build.gradle](fineract-e2e-tests-core/build.gradle)
- [fineract-e2e-tests-runner/build.gradle](fineract-e2e-tests-runner/build.gradle)
- [fineract-provider/build.gradle](fineract-provider/build.gradle)
- [fineract-provider/dependencies.gradle](fineract-provider/dependencies.gradle)
- [fineract-war/build.gradle](fineract-war/build.gradle)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [integration-tests/build.gradle](integration-tests/build.gradle)
- [integration-tests/dependencies.gradle](integration-tests/dependencies.gradle)
- [oauth2-tests/build.gradle](oauth2-tests/build.gradle)
- [oauth2-tests/dependencies.gradle](oauth2-tests/dependencies.gradle)
- [settings.gradle](settings.gradle)
- [twofactor-tests/build.gradle](twofactor-tests/build.gradle)
- [twofactor-tests/dependencies.gradle](twofactor-tests/dependencies.gradle)

</details>



Apache Fineract utilizes a sophisticated build and deployment pipeline centered around a multi-module Gradle architecture, GitHub Actions CI/CD workflows, and Docker containerization. The system is designed for enterprise-grade scalability, supporting multiple database backends (MariaDB, MySQL, PostgreSQL) and a distributed deployment model.

This page provides a high-level overview of the build system, testing infrastructure, and deployment strategies.

## Build System Architecture

The Fineract build system is managed via Gradle, organized into over 30 functional modules. This modularity allows for clear separation between core infrastructure, specific financial domains (loans, savings), and testing frameworks.

### Code Entity to System Mapping

The following diagram associates the logical system components with their specific Gradle project identifiers and file paths within the repository.

Title: "Fineract Module to Code Entity Mapping"
```mermaid
graph LR
    subgraph "Infrastructure & Core"
        CORE["fineract-core"] --- F_CORE["/fineract-core"]
        SEC["fineract-security"] --- F_SEC["/fineract-security"]
        CMD["fineract-command"] --- F_CMD["/fineract-command"]
        VAL["fineract-validation"] --- F_VAL["/fineract-validation"]
    end
    
    subgraph "Business Domains"
        LOAN["fineract-loan"] --- F_LOAN["/fineract-loan"]
        SAV["fineract-savings"] --- F_SAV["/fineract-savings"]
        ACC["fineract-accounting"] --- F_ACC["/fineract-accounting"]
        PROG["fineract-progressive-loan"] --- F_PROG["/fineract-progressive-loan"]
    end
    
    subgraph "Execution Layer"
        PROV["fineract-provider"] --- F_PROV["/fineract-provider"]
        COB["fineract-cob"] --- F_COB["/fineract-cob"]
    end

    PROV -.-> CORE
    PROV -.-> LOAN
    PROV -.-> SAV
    PROV -.-> ACC
    PROV -.-> COB
```

The root `build.gradle` defines primary project groupings: `fineractJavaProjects` for all functional code and `fineractPublishProjects` for modules intended for distribution (e.g., Avro schemas and clients).

For details, see [Gradle Build System and Module Structure](#2.1).

**Sources:** [build.gradle:26-63](), [build.gradle:64-93](), [fineract-provider/dependencies.gradle:27-47](), [settings.gradle:1-50]()

## CI/CD Pipeline and Testing Infrastructure

Fineract employs a robust CI/CD pipeline hosted on GitHub Actions. To manage the large volume of tests, the system utilizes parallel execution across a significant number of "shards."

### Pipeline Components

Title: "GitHub Actions Workflow Pipeline"
```mermaid
graph TD
    TRIGGER["GitHub Push / PR"] --> WORKSPACE["setup-and-build-fineract<br/>(Action)"]
    
    WORKSPACE --> DOCS["build-documentation.yml<br/>(Asciidoctor)"]
    WORKSPACE --> SONAR["sonarqube.yml<br/>(Quality Gate)"]
    
    subgraph "Parallel Test Sharding"
        WORKSPACE --> PG_TEST["build-postgresql.yml<br/>(15 Shards)"]
        WORKSPACE --> MY_TEST["build-mysql.yml<br/>(15 Shards)"]
        WORKSPACE --> MA_TEST["build-mariadb.yml<br/>(15 Shards)"]
    end
    
    PG_TEST --> DOCKER["publish-dockerhub.yml<br/>(Jib Build)"]
```

### Quality Gates and Verification
The pipeline enforces strict quality standards through several automated checks:
*   **Static Analysis:** Uses `SonarQube`, `SpotBugs`, `Checkstyle`, and `Modernizer` to ensure code quality and security. [build.gradle:127-129]()
*   **API Compatibility:** Employs `swagger-brake` to detect breaking changes in the REST API against a baseline. [fineract-provider/build.gradle:32-39]()
*   **Database Verification:** Tests migrations across MariaDB, MySQL, and PostgreSQL. Note that MariaDB and MySQL are now deprecated in favor of PostgreSQL. [README.md:33-33]()

### Parallel Test Execution
To maintain fast feedback loops, tests are sharded using the `split-tests.sh` script:
*   **Database Integration Tests:** Split into 15 shards for each database type (PostgreSQL, MariaDB, MySQL). [.github/workflows/build-postgresql.yml:22-23]()
*   **E2E Cucumber Tests:** Executed via `se.thinkcode.cucumber-runner` to validate complex business scenarios. [fineract-provider/build.gradle:29-29]()

For details, see [CI/CD Pipeline and Testing Infrastructure](#2.2).

**Sources:** [.github/workflows/build-postgresql.yml:14-23](), [.github/workflows/sonarqube.yml:74-75](), [fineract-provider/build.gradle:32-39](), [build.gradle:127-129]()

## Docker and Kubernetes Deployment

Fineract is container-native, using Google's Jib tool to build optimized Docker images without requiring a local Docker daemon.

### Deployment Models
1.  **Monolithic Deployment:** The `fineract-provider` runs as a single Spring Boot executable (WAR/JAR). [README.md:36-37]()
2.  **Manager/Worker Split:** For high-volume Batch/COB (Close of Business) processing, Fineract can be deployed in a split model where `fineract-manager` nodes coordinate tasks for `fineract-worker` nodes via Spring Batch remote partitioning.

### Container Orchestration
The project provides `docker-compose` configurations for local development including:
*   **Databases:** `docker-compose-postgresql.yml` is the recommended environment.
*   **Middleware:** Support for Apache Kafka and ActiveMQ for event-driven architecture. [fineract-provider/dependencies.gradle:75-76]()
*   **S3 Mocking:** LocalStack for testing document management and S3-based reporting. [.github/workflows/build-postgresql.yml:83-87]()

For details, see [Docker and Kubernetes Deployment](#2.3).

**Sources:** [fineract-provider/build.gradle:27-27](), [.github/workflows/publish-dockerhub.yml:86-91](), [.github/workflows/build-postgresql.yml:79-81]()

## Development Workflow

The development environment is optimized for productivity through specific Gradle tasks. Fineract requires Java 21 and PostgreSQL 18+ for local development. [README.md:33-34]()

| Task | Purpose |
| :--- | :--- |
| `gradlew devRun` | Runs the application locally with development settings. [README.md:76-76]() |
| `gradlew bootJar` | Builds a self-contained executable JAR file. [README.md:127-127]() |
| `gradlew createPGDB -PdbName=...` | Automates the creation of PostgreSQL databases. [README.md:72-73]() |
| `gradlew cucumber` | Executes BDD tests using the Cucumber runner. [fineract-provider/build.gradle:55-55]() |
| `gradlew doc` | Builds the technical documentation using Asciidoctor. [.github/workflows/build-documentation.yml:69-69]() |

**Sources:** [README.md:66-77](), [README.md:127-128](), [build.gradle:141-143](), [.github/workflows/build-documentation.yml:68-69]()

---

### Child Pages
*   [Gradle Build System and Module Structure](#2.1)
*   [CI/CD Pipeline and Testing Infrastructure](#2.2)
*   [Docker and Kubernetes Deployment](#2.3)

---

