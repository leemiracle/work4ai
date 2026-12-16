<!-- source: DeepWiki mcp.deepwiki.com · repo pnoker/iot-dc3 · page 9 Development and CI/CD · fetched 2026-11-16 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/codeql/codeql-config.yml](.github/codeql/codeql-config.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci-backend.yml](.github/workflows/ci-backend.yml)
- [.github/workflows/ci-web.yml](.github/workflows/ci-web.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/deploy-ghpages.yml](.github/workflows/deploy-ghpages.yml)
- [.github/workflows/docker-ci.yml](.github/workflows/docker-ci.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/MqttContainer.java](dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/MqttContainer.java)
- [dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/PgTimescaleContainer.java](dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/PgTimescaleContainer.java)
- [dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/RabbitContainer.java](dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/RabbitContainer.java)
- [dc3-coverage/pom.xml](dc3-coverage/pom.xml)
- [dc3-e2e/pom.xml](dc3-e2e/pom.xml)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/HarnessSmokeIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/HarnessSmokeIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/MqttVendorNeutralityIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/MqttVendorNeutralityIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/PostgresHypertableIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/PostgresHypertableIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/RabbitDeliveryIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/RabbitDeliveryIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/RestAssuredHarnessIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/RestAssuredHarnessIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/BaseE2eIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/BaseE2eIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/E2eStack.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/E2eStack.java)
- [dc3-web/public/CNAME](dc3-web/public/CNAME)
- [dc3-web/src/mock/handlers/fallback.ts](dc3-web/src/mock/handlers/fallback.ts)
- [dc3/bin/check_documentation.py](dc3/bin/check_documentation.py)
- [dc3/bin/tag.sh](dc3/bin/tag.sh)
- [docs/mq-brokers.md](docs/mq-brokers.md)

</details>



This page provides an overview of the development lifecycle, automation pipelines, and quality assurance strategies used in the IoT-DC3 platform. The project utilizes a comprehensive GitHub Actions suite to manage multi-module builds, security scanning, and containerized deployments.

## Development Workflow

The development process follows a standardized microservice pattern using Java 21 and Maven for the backend, and Vue 3 with pnpm for the frontend.

### Build and Compilation
The backend is a multi-module Maven project. The primary build artifact for each service is an executable JAR file [pom.xml:1-26](). 
- **Backend Compilation**: Managed via standard Maven phases. The CI validates compilation and Javadoc integrity [ .github/workflows/ci-backend.yml:46-58]().
- **Frontend Build**: Uses Vite for bundling the `dc3-web` application [ .github/workflows/ci-web.yml:75-76]().

### Release Tagging
Releases are initiated by creating a git tag matching the version defined in the root `pom.xml`. A helper script, `dc3/bin/tag.sh`, automates this by verifying a clean working tree on the `main` branch before pushing the tag to origin [dc3/bin/tag.sh:35-76]().

## CI/CD Pipelines

The platform uses GitHub Actions to enforce quality gates and automate artifact delivery.

### Automated Workflows
*   **Backend CI**: Triggered on pushes to `develop` and `main` (excluding frontend paths). It audits controller permissions, validates database schemas, and runs the Java compilation [ .github/workflows/ci-backend.yml:3-50]().
*   **Web CI**: Validates the `dc3-web` module, including linting, type checking, and unit testing with coverage [ .github/workflows/ci-web.yml:63-74]().
*   **Docker CI**: Triggered by version tags (e.g., `v2026.5.22`). It performs a multi-platform build (linux/amd64, linux/arm64) using BuildKit and pushes images to DockerHub and Aliyun Registry [ .github/workflows/docker-ci.yml:1-179]().
*   **Security Scanning**: 
    *   **CodeQL**: Performs static analysis for security vulnerabilities in Java and TypeScript [ .github/workflows/codeql.yml:1-70]().
    *   **Dependency Review**: Scans Pull Requests for vulnerable third-party libraries [ .github/workflows/security.yml:20-36]().
    *   **Scorecard**: Assesses the repository against OSSF security best practices [ .github/workflows/security.yml:37-63]().

For details, see [CI/CD Pipelines](#9.1).

### CI to Code Entity Mapping

The following diagram illustrates how GitHub Actions interact with specific codebase validation scripts and build tools.

**CI Validation Map**
```mermaid
graph TD
    subgraph "GitHub Actions Workflow"
        [ci-backend.yml] --> [Audit_Step]
        [ci-backend.yml] --> [Doc_Check_Step]
        [docker-ci.yml] --> [Build_Step]
    end

    subgraph "Codebase Scripts & Tools"
        [Audit_Step] -- "executes" --> [audit_controller_permissions.py]
        [Doc_Check_Step] -- "executes" --> [check_documentation.py]
        [Build_Step] -- "targets" --> [Dockerfile]
        [Dockerfile] -- "binary" --> [dc3-gateway.jar]
        [Dockerfile] -- "binary" --> [dc3-center-auth.jar]
    end
```
**Sources:** [ .github/workflows/ci-backend.yml:37-45](), [ .github/workflows/docker-ci.yml:103-146](), [dc3/bin/check_documentation.py]()

## Testing Strategy

IoT-DC3 employs a three-tier testing hierarchy to ensure platform stability across its pluggable infrastructure.

### Test Tiers
1.  **Unit Tests**: Focused on isolated logic, skipping integration requirements [ .github/workflows/test.yml:19-39]().
2.  **Integration Tests**: Utilizes **Testcontainers** to spin up real instances of PostgreSQL, RabbitMQ, and MQTT brokers during the Maven `verify` phase [ .github/workflows/test.yml:58-85]().
3.  **End-to-End (E2E) Tests**: A dedicated module (`dc3-e2e`) that boots the full infrastructure stack and uses **RestAssured** to validate high-level API flows [dc3-e2e/pom.xml:31-37]().

### Coverage and TCKs
*   **Coverage Aggregation**: The `dc3-coverage` module uses JaCoCo to merge execution data from all microservices into a single report, enforcing a minimum line coverage gate (currently ~24%) [dc3-coverage/pom.xml:31-48]().
*   **Technology Compatibility Kits (TCK)**: Infrastructure abstractions for MQ [docs/mq-brokers.md:37-40]() and TSDB include TCK suites. These ensure that any new adapter (e.g., Kafka or Pulsar) satisfies the platform's behavioral requirements.

For details, see [Testing Strategy](#9.2).

### Testing Logic to Infrastructure Mapping

This diagram shows how the test harness maps to specific infrastructure containers defined in the `dc3-common-test` utility.

**Infrastructure Test Mapping**
```mermaid
graph LR
    subgraph "Test Harness"
        [BaseE2eIT]
        [MqttVendorNeutralityIT]
        [PostgresHypertableIT]
    end

    subgraph "Testcontainers Helpers"
        [RabbitContainer]
        [MqttContainer]
        [PgTimescaleContainer]
    end

    [BaseE2eIT] -- "uses" --> [RabbitContainer]
    [MqttVendorNeutralityIT] -- "uses" --> [MqttContainer]
    [PostgresHypertableIT] -- "uses" --> [PgTimescaleContainer]
```
**Sources:** [dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/BaseE2eIT.java](), [dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/PgTimescaleContainer.java](), [dc3-e2e/src/test/java/io/github/pnoker/e2e/MqttVendorNeutralityIT.java]()

## Tooling

| Tool | Purpose | Configuration |
| :--- | :--- | :--- |
| **Maven** | Backend build and dependency management | `pom.xml` |
| **pnpm** | Frontend package management | `dc3-web/pnpm-lock.yaml` |
| **Testcontainers** | Ephemeral infrastructure for integration testing | `dc3-common-test` |
| **BuildKit** | Multi-platform Docker builds with caching | `Dockerfile`, `docker-ci.yml` |
| **CheckDocumentation** | Enforces sync between code and wiki docs | `dc3/bin/check_documentation.py` |

**Sources:** [ .github/workflows/docker-ci.yml:85-87](), [ .github/workflows/ci-web.yml:48-52](), [dc3-coverage/pom.xml:18-36]()

---

